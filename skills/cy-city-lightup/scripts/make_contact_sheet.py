"""Make an uncropped high-resolution selection board for shots 01–08."""
import argparse
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from PIL import Image, ImageDraw, ImageOps
from check_env import font_path, label_font


def candidates(folder, names):
    rows = {}
    for file in sorted(folder.iterdir()):
        if not file.is_file() or file.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp", ".tiff", ".tif"}:
            continue
        match = re.fullmatch(r"0?([1-8])(?:[_ -]?([a-zA-Z]))?(?:[_ -]+(.+))?", file.stem)
        if not match:
            continue
        number, option, description = match.groups()
        code = f"{int(number):02}{(option or 'A').upper()}"
        if code in rows:
            raise ValueError(f"Duplicate candidate {code}. Use A/B/C suffixes.")
        label = names.get(code) or description or names.get(code[:2]) or "Shot " + code[:2]
        with Image.open(file) as photo:
            w, h = photo.size
            if photo.getexif().get(274, 1) in (5, 6, 7, 8):
                w, h = h, w
        rows[code] = (file, str(label), w, h)
    missing = [f"{i:02}A" for i in range(1, 9) if f"{i:02}A" not in rows]
    if missing:
        raise ValueError("Missing primary candidates: " + ", ".join(missing))
    return rows


def make_sheet(folder, target, names, title, force=False):
    rows = candidates(folder, names)
    if target.suffix.lower() not in (".jpg", ".jpeg", ".png"):
        raise ValueError("Choose a JPEG or PNG output")
    if target.exists() and not force:
        raise FileExistsError(target)
    if any(target.resolve() == r[0].resolve() for r in rows.values()):
        raise ValueError("Output would replace an input photo.")
    if not font_path("cjk") and not (title + "".join(row[1] for row in rows.values())).isascii():
        raise ValueError("Install a CJK font or set LIGHTUP_CJK_FONT for non-Latin labels.")
    groups = [[key for key in rows if key.endswith("A")],
              [key for key in rows if not key.endswith("A")]]
    # Group primary picks first. Fit each pair to a common height without cropping.
    width, margin, gap = 3200, 62, 34
    space = width - 2 * margin - gap
    layout = []
    y = 148
    for group in groups:
        if not group:
            continue
        if not group[0].endswith("A"):
            layout.append((y, None, None))
            y += 108
        for j in range(0, len(group), 2):
            pair = sorted(group)[j:j+2]
            ratios = [rows[k][2] / rows[k][3] for k in pair]
            height = min(1120, round(space / (sum(ratios) if len(pair) == 2 else max(3.2, sum(ratios)))))
            layout.append((y, height, pair))
            y += height + 116
    bg = Image.new("RGB", (width, y + 10), "#0b121b")
    draw = ImageDraw.Draw(bg)

    def text(x, top, value, size, color="#f2f4f8", anchor="lm", max_w=None):
        font = label_font(value, size)
        while max_w and draw.textlength(value, font=font) > max_w and size > 21:
            size -= 2
            font = label_font(value, size)
        if max_w and draw.textlength(value, font=font) > max_w:
            raise ValueError("Shorten this caption: " + value)
        draw.text((x, top), value, fill=color, font=font, anchor=anchor)

    text(margin, 68, title, 63, max_w=2150)
    text(width - margin, 68, f"08 PRIMARY    /    {len(groups[1]):02} ALTERNATES", 38, "#f0c382", "rm")
    for top, height, keys in layout:
        if keys is None:
            text(margin, top + 44, "ALTERNATES", 48, "#f0c382")
            continue
        x = margin
        for code in keys:
            path, label, w, h = rows[code]
            tw = round(height * w / h)
            with Image.open(path) as source:
                tile = ImageOps.exif_transpose(source).convert("RGB")
                bg.paste(tile.resize((tw, height), Image.Resampling.LANCZOS), (x, top))
            warn = w < 1920 or w <= h
            text(x, top + height + 48, code, 49, "#efba70")
            text(x + 125, top + height + 48, label, 41, max_w=tw - 414)
            text(x + tw, top + height + 48, f"{w} x {h}", 39, "#ff966b" if warn else "#afbfce", "rm")
            if warn:
                print("REVIEW", code, "low width or portrait", w, h)
            x += tw + gap
    target.parent.mkdir(parents=True, exist_ok=True)
    bg.save(target, quality=95, subsampling=0)
    print("Gate 1:", target, bg.size, "Review the original photos and wait for approval.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path, help="01.jpg, 01_A.jpg, 01_B_name.jpg ... 08_A.jpg")
    ap.add_argument("--names", type=Path, help='Optional JSON object, for example {"01A":"River Bridge"}')
    ap.add_argument("--title", default="CITY LIGHTS    /    PHOTO SELECTION")
    ap.add_argument("-o", "--output", type=Path, default=Path("selection.jpg"))
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    names = json.loads(args.names.read_text("utf-8-sig")) if args.names else {}
    make_sheet(args.folder, args.output, names, args.title, args.force)


if __name__ == "__main__":
    main()
