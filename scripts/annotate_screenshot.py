#!/usr/bin/env python3
"""Annotate a UI screenshot with crisp numbered callouts and optional bounding boxes.

Usage:
    python3 annotate_screenshot.py <input_image> <callouts_json> <output_image>

Callouts JSON format (list of objects):
[
  {"id": 1, "box": [20, 40, 320, 100], "label": "Header Bar"},
  {"id": 2, "point": [180, 220], "label": "Primary CTA"}
]

Coordinates may be pixel ints (> 1) or normalized floats in [0.0, 1.0].
"""

import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


BADGE_FILL = (220, 38, 38, 245)      # High-contrast crimson
BADGE_OUTLINE = (255, 255, 255, 255)
BOX_COLOR = (220, 38, 38, 220)
TEXT_COLOR = (255, 255, 255, 255)


def load_font(size: int) -> ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def to_px(val: float, limit: int) -> int:
    if isinstance(val, float) and 0.0 <= val <= 1.0:
        return int(round(val * limit))
    return int(round(val))


def draw_badge(draw: ImageDraw.ImageDraw, cx: int, cy: int, radius: int, text: str, font: ImageFont.ImageFont) -> None:
    draw.ellipse(
        (cx - radius, cy - radius, cx + radius, cy + radius),
        fill=BADGE_FILL,
        outline=BADGE_OUTLINE,
        width=max(2, radius // 8),
    )
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = cx - tw / 2 - bbox[0]
    ty = cy - th / 2 - bbox[1]
    draw.text((tx, ty), text, fill=TEXT_COLOR, font=font)


def annotate(input_path: Path, callouts_path: Path, output_path: Path) -> None:
    if not input_path.exists():
        print(f"Error: input image not found: {input_path}", file=sys.stderr)
        sys.exit(1)
    if not callouts_path.exists():
        print(f"Error: callouts JSON not found: {callouts_path}", file=sys.stderr)
        sys.exit(1)

    with callouts_path.open("r", encoding="utf-8") as f:
        callouts = json.load(f)

    if not isinstance(callouts, list) or not callouts:
        print("Error: callouts JSON must be a non-empty list.", file=sys.stderr)
        sys.exit(1)

    base = Image.open(input_path).convert("RGBA")
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    w, h = base.size
    radius = max(14, min(26, int(min(w, h) * 0.025)))
    line_width = max(2, radius // 6)
    font = load_font(int(radius * 1.15))

    for idx, item in enumerate(callouts, start=1):
        cid = str(item.get("id", idx))
        if "box" in item and len(item["box"]) == 4:
            x1 = to_px(item["box"][0], w)
            y1 = to_px(item["box"][1], h)
            x2 = to_px(item["box"][2], w)
            y2 = to_px(item["box"][3], h)
            draw.rectangle((x1, y1, x2, y2), outline=BOX_COLOR, width=line_width)
            cx = max(radius + 2, min(w - radius - 2, x1))
            cy = max(radius + 2, min(h - radius - 2, y1))
            draw_badge(draw, cx, cy, radius, cid, font)
        elif "point" in item and len(item["point"]) == 2:
            cx = max(radius + 2, min(w - radius - 2, to_px(item["point"][0], w)))
            cy = max(radius + 2, min(h - radius - 2, to_px(item["point"][1], h)))
            draw_badge(draw, cx, cy, radius, cid, font)
        else:
            print(f"Warning: skipping callout {cid} (requires 'box' [x1,y1,x2,y2] or 'point' [x,y]).", file=sys.stderr)

    result = Image.alpha_composite(base, overlay).convert("RGB")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.save(output_path)
    print(f"Annotated {len(callouts)} callouts -> {output_path}")


def main() -> None:
    if len(sys.argv) != 4:
        print("Usage: python3 annotate_screenshot.py <input_image> <callouts_json> <output_image>", file=sys.stderr)
        sys.exit(2)
    annotate(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))


if __name__ == "__main__":
    main()
