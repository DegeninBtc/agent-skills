#!/usr/bin/env python3
"""Prepare a CAD plan, build the Blender scene, and optionally render an MP4."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def run(command):
    subprocess.run([str(part) for part in command], check=True)


def make_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Supported DXF or reviewed plan JSON")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--build-only", action="store_true", help="Save the editable Blender scene")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--duration", type=float, default=28)
    parser.add_argument("--samples", type=int, default=12)
    parser.add_argument("--threads", type=int, default=8)
    parser.add_argument("--demo-furniture", action="store_true")
    parser.add_argument("--audio", type=Path, help="Optional audio track for the MP4")
    parser.add_argument("--font", type=Path, help="Optional TTF, OTF or TTC font for CAD labels")
    scale = parser.add_mutually_exclusive_group()
    scale.add_argument("--units", help="Override DXF units, for example mm or m")
    scale.add_argument("--meters-per-unit", type=float, help="Calibrated scale for a DXF drawing unit")
    parser.add_argument("--wall-height", type=float, help="Wall height in meters for a DXF input")
    parser.add_argument("--encoding", help="Text encoding for ASCII DXF, for example gbk")
    return parser


def main():
    parser = make_parser()
    args = parser.parse_args()
    if not args.input.is_file() or args.input.suffix.lower() not in (".dxf", ".json"):
        parser.error("Provide an existing DXF or plan JSON file.")
    if any(value < 16 or value % 2 for value in (args.width, args.height)):
        parser.error("Width and height must be even integers of at least 16 pixels.")
    if not 1 <= args.fps <= 60 or not 1 <= args.duration <= 120:
        parser.error("Use a frame rate from 1 to 60 and a duration from 1 to 120 seconds.")
    if args.samples < 1 or args.threads < 1:
        parser.error("Samples and threads must be positive integers.")
    if args.audio and (args.build_only or not args.audio.is_file()):
        parser.error("Audio requires an existing file and a full render.")
    if args.font and not args.font.is_file():
        parser.error("Provide an existing font file.")
    dxf_options = {"--units": args.units, "--meters-per-unit": args.meters_per_unit,
                   "--wall-height": args.wall_height, "--encoding": args.encoding}
    if args.input.suffix.lower() == ".json" and any(value is not None for value in dxf_options.values()):
        parser.error("Set the scale and wall height in the plan JSON itself.")

    blender = shutil.which("blender")
    ffmpeg = shutil.which("ffmpeg")
    if not blender or (not args.build_only and not ffmpeg):
        parser.error("Blender is required. Full rendering also requires FFmpeg.")

    scripts = Path(__file__).resolve().parent
    output = args.output_dir.resolve()
    try:
        output.mkdir(parents=True)
    except FileExistsError:
        parser.error("Choose a new output directory to preserve existing results.")

    source = args.input.resolve()
    plan = output / "plan.json"
    if source.suffix.lower() == ".dxf":
        command = [sys.executable, scripts / "prepare_plan.py", source, "--output", plan]
        for option, value in dxf_options.items():
            if value is not None:
                command.extend([option, value])
        run(command)
    else:
        shutil.copyfile(source, plan)

    frames = output / "frames"
    frames.mkdir()
    blend = output / "film.blend"
    command = [
        blender, "-b", "-t", args.threads, "--python-exit-code", 1,
        "--python", scripts / "build_film.py", "--", plan,
        "--output", blend, "--frames", frames, "--width", args.width,
        "--height", args.height, "--fps", args.fps, "--duration", args.duration,
        "--samples", args.samples,
    ]
    if args.demo_furniture:
        command.append("--demo-furniture")
    if args.font:
        command.extend(["--font", args.font.resolve()])
    run(command)
    if args.build_only:
        print(blend)
        return

    # Restart EEVEE between batches to bound memory use on a long sequence.
    frame_count = round(args.duration * args.fps)
    batch_size = 96
    for first in range(1, frame_count + 1, batch_size):
        last = min(first + batch_size - 1, frame_count)
        run([blender, "-b", blend, "-t", args.threads, "-s", first, "-e", last, "-a"])
    missing = next((n for n in range(1, frame_count + 1)
                    if not (frames / f"frame_{n:04d}.png").is_file()), None)
    if missing is not None:
        sys.exit(f"Missing frame {missing} in {frames}. Check the Blender render log.")
    film = output / "film.mp4"
    command = [ffmpeg, "-nostdin", "-n", "-framerate", args.fps, "-start_number", 1,
               "-i", frames / "frame_%04d.png"]
    if args.audio:
        command.extend(["-i", args.audio.resolve(), "-map", "0:v:0", "-map", "1:a:0",
                        "-af", "apad", "-shortest", "-c:a", "aac", "-b:a", "160k"])
    run([*command, "-c:v", "libx264", "-crf", 18, "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", film])
    print(film)


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Rendering stopped. Intermediate files are in the output directory. {error}")
