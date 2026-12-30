"""Check runtime tools and find fonts without assuming any installation paths."""
import importlib
import os
import shutil
import subprocess
import sys
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=None)
def font_path(role="light"):
    from PIL import ImageFont
    override = os.getenv("LIGHTUP_CJK_FONT" if role == "cjk" else "LIGHTUP_FONT")
    if override:
        ImageFont.truetype(override, 22)
        return override

    light = ["Lato-Light.ttf", "segoeuil.ttf", "seguili.ttf", "segoeui.ttf",
             "HelveticaNeue.ttc", "Avenir Next.ttc", "NotoSans-Light.ttf",
             "Roboto-Light.ttf", "DejaVuSans-ExtraLight.ttf", "DejaVuSans.ttf",
             "LiberationSans-Regular.ttf", "Arial.ttf", "arial.ttf"]
    cjk = ["msyh.ttc", "msyhl.ttc", "PingFang.ttc", "Hiragino Sans GB.ttc",
           "NotoSansCJK-Regular.ttc", "NotoSansSC-Regular.otf", "SourceHanSansSC-Regular.otf",
           "DroidSansFallback.ttf", "simhei.ttf", "simsun.ttc"]
    names = cjk if role == "cjk" else light
    if shutil.which("fc-match"):
        pattern = "sans-serif:lang=zh" if role == "cjk" else "sans-serif:weight=light"
        found = subprocess.run(["fc-match", "-f", "%{file}", pattern],
                               capture_output=True, text=True, errors="replace").stdout.strip()
        if found:
            names.append(found)
    for name in names:
        try:
            f = ImageFont.truetype(name, 24)
            if role == "cjk" and bytes(f.getmask("江")) == bytes(f.getmask("楼")):
                continue
            return f.path
        except (OSError, ValueError):
            continue
    if role == "cjk":
        return None
    raise RuntimeError("No usable text font. Set LIGHTUP_FONT to a readable TTF/OTF file.")


def label_font(text, size):
    from PIL import ImageFont
    if not text.isascii():
        face = font_path("cjk")
        if face:
            return ImageFont.truetype(face, size)
    return ImageFont.truetype(font_path(), size)


def main():
    failures = []
    def check(label, test):
        try:
            info = test()
            print("PASS", label, info)
        except Exception as exc:
            print("FAIL", label, str(exc))
            failures.append(label)

    if sys.version_info < (3, 10):
        raise SystemExit("FAIL Python 3.10 or newer is needed")
    print("PASS Python", sys.version.split()[0])
    for name in ("numpy", "scipy.signal", "cv2", "PIL.ImageFont"):
        def load(package=name):
            importlib.import_module(package)
            return importlib.import_module(package.split(".")[0]).__version__
        check(name, load)

    def encoder():
        result = subprocess.check_output(["ffmpeg", "-hide_banner", "-encoders"], text=True, errors="replace")
        for required in ("libx264", "aac"):
            if required not in result.split():
                raise RuntimeError("Missing encoder " + required)
        return "libx264 + AAC"

    check("ffmpeg", encoder)
    check("ffprobe", lambda: subprocess.check_output(["ffprobe", "-version"],
          text=True, errors="replace").splitlines()[0].split()[2])
    check("title font", lambda: Path(font_path()).name)
    check("labels", lambda: Path(font_path("cjk")).name if font_path("cjk")
          else "Latin only. Install a CJK font or set LIGHTUP_CJK_FONT for Chinese captions.")
    if failures:
        raise SystemExit("Missing dependencies. Check requirements.txt and the FFmpeg installation.")
    print("PASS environment")


if __name__ == "__main__":
    main()
