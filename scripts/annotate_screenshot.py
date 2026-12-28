#!/usr/bin/env python3
"""Annotate a UI screenshot with crisp numbered callouts, leader lines, polygons, or a coordinate grid.

Usage:
    # Step 1: Overlay a 0.0-1.0 reference grid so coordinates can be read accurately (delete after use)
    python3 annotate_screenshot.py --grid <input_image> <output_grid_image>

    # Step 2: Render final annotations onto the clean original screenshot
    python3 annotate_screenshot.py <input_image> <callouts_json> <output_image>

Callouts JSON format (list of objects; coordinates may be normalized floats in [0.0, 1.0] or pixel ints > 1):
[
  {"id": 1, "target": [0.42, 0.65], "badge": [0.18, 0.52], "label": "Rotated Button"},
  {"id": 2, "polygon": [[0.3, 0.2], [0.6, 0.25], [0.55, 0.45], [0.25, 0.4]], "badge": [0.22, 0.22]},
  {"id": 3, "box": [0.05, 0.05, 0.95, 0.18], "label": "Header Bar"},
  {"id": 4, "point": [0.5, 0.85], "label": "Center Dot"}
]
"""

import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


ACCENT = (220, 38, 38, 250)          # High-contrast crimson
ACCENT_FILL = (220, 38, 38, 32)      # Subtle tint for boxes/polygons
WHITE = (255, 255, 255, 255)
WHITE_HALO = (255, 255, 255, 220)
GRID_MAJOR = (0, 180, 255, 160)
GRID_MINOR = (0, 180, 255, 65)
GRID_BG = (15, 23, 42, 210)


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


def clamp(val: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, val))


def draw_badge(draw: ImageDraw.ImageDraw, cx: int, cy: int, radius: int, text: str, font: ImageFont.ImageFont) -> None:
    outline_w = max(2, radius // 7)
    draw.ellipse(
        (cx - radius, cy - radius, cx + radius, cy + radius),
        fill=ACCENT,
        outline=WHITE,
        width=outline_w,
    )
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = cx - tw / 2 - bbox[0]
    ty = cy - th / 2 - bbox[1]
    draw.text((tx, ty), text, fill=WHITE, font=font)


def draw_grid(input_path: Path, output_path: Path) -> None:
    if not input_path.exists():
        print(f"Error: input image not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    base = Image.open(input_path).convert("RGBA")
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    w, h = base.size

    font_size = max(12, min(22, int(min(w, h) * 0.022)))
    font = load_font(font_size)

    # Minor grid lines at 0.05 intervals
    for i in range(1, 20):
        if i % 2 == 0:
            continue
        t = i * 0.05
        x = int(round(t * w))
        y = int(round(t * h))
        draw.line([(x, 0), (x, h)], fill=GRID_MINOR, width=1)
        draw.line([(0, y), (w, y)], fill=GRID_MINOR, width=1)

    # Major grid lines and edge labels at 0.1 intervals
    for i in range(1, 10):
        t = i * 0.1
        label = f"{t:.1f}"
        x = int(round(t * w))
        y = int(round(t * h))
        draw.line([(x, 0), (x, h)], fill=GRID_MAJOR, width=2)
        draw.line([(0, y), (w, y)], fill=GRID_MAJOR, width=2)

        bbox = draw.textbbox((0, 0), label, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        pad = 3

        # Top & bottom X labels
        for ly in (4, h - th - pad * 2 - 4):
            draw.rectangle((x - tw / 2 - pad, ly, x + tw / 2 + pad, ly + th + pad * 2), fill=GRID_BG)
            draw.text((x - tw / 2 - bbox[0], ly + pad - bbox[1]), label, fill=WHITE, font=font)

        # Left & right Y labels
        for lx in (4, w - tw - pad * 2 - 4):
            draw.rectangle((lx, y - th / 2 - pad, lx + tw + pad * 2, y + th / 2 + pad), fill=GRID_BG)
            draw.text((lx + pad - bbox[0], y - th / 2 - bbox[1]), label, fill=WHITE, font=font)

    result = Image.alpha_composite(base, overlay).convert("RGB")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.save(output_path)
    print(f"Generated 0.0-1.0 coordinate grid ({w}x{h}) -> {output_path}")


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
    radius = max(14, min(26, int(min(w, h) * 0.024)))
    line_w = max(2, radius // 6)
    halo_w = line_w + 4
    anchor_r = max(4, radius // 3)
    font = load_font(int(radius * 1.15))

    for idx, item in enumerate(callouts, start=1):
        cid = str(item.get("id", idx))

        # Mode 1: Pointer (leader line from badge to target) - best for rotated/dense/small elements
        if "target" in item and len(item["target"]) == 2:
            tx = clamp(to_px(item["target"][0], w), 2, w - 2)
            ty = clamp(to_px(item["target"][1], h), 2, h - 2)
            if "badge" in item and len(item["badge"]) == 2:
                bx = clamp(to_px(item["badge"][0], w), radius + 2, w - radius - 2)
                by = clamp(to_px(item["badge"][1], h), radius + 2, h - radius - 2)
            else:
                bx = clamp(tx + radius * 3, radius + 2, w - radius - 2)
                by = clamp(ty - radius * 3, radius + 2, h - radius - 2)
            draw.line([(bx, by), (tx, ty)], fill=WHITE_HALO, width=halo_w)
            draw.line([(bx, by), (tx, ty)], fill=ACCENT, width=line_w)
            draw.ellipse((tx - anchor_r, ty - anchor_r, tx + anchor_r, ty + anchor_r), fill=ACCENT, outline=WHITE, width=2)
            draw_badge(draw, bx, by, radius, cid, font)

        # Mode 2: Polygon (angled/rotated container or sector)
        elif "polygon" in item and len(item["polygon"]) >= 3:
            pts = [(to_px(p[0], w), to_px(p[1], h)) for p in item["polygon"]]
            draw.polygon(pts, fill=ACCENT_FILL)
            closed = pts + [pts[0]]
            draw.line(closed, fill=WHITE_HALO, width=halo_w, joint="curve")
            draw.line(closed, fill=ACCENT, width=line_w, joint="curve")
            if "badge" in item and len(item["badge"]) == 2:
                bx = clamp(to_px(item["badge"][0], w), radius + 2, w - radius - 2)
                by = clamp(to_px(item["badge"][1], h), radius + 2, h - radius - 2)
            else:
                bx = clamp(pts[0][0], radius + 2, w - radius - 2)
                by = clamp(pts[0][1], radius + 2, h - radius - 2)
            draw_badge(draw, bx, by, radius, cid, font)

        # Mode 3: Axis-aligned box (standard rectangular regions)
        elif "box" in item and len(item["box"]) == 4:
            x1, y1 = to_px(item["box"][0], w), to_px(item["box"][1], h)
            x2, y2 = to_px(item["box"][2], w), to_px(item["box"][3], h)
            draw.rectangle((x1, y1, x2, y2), fill=ACCENT_FILL)
            draw.rectangle((x1, y1, x2, y2), outline=WHITE_HALO, width=halo_w)
            draw.rectangle((x1, y1, x2, y2), outline=ACCENT, width=line_w)
            if "badge" in item and len(item["badge"]) == 2:
                bx = clamp(to_px(item["badge"][0], w), radius + 2, w - radius - 2)
                by = clamp(to_px(item["badge"][1], h), radius + 2, h - radius - 2)
            else:
                bx = clamp(x1, radius + 2, w - radius - 2)
                by = clamp(y1, radius + 2, h - radius - 2)
            draw_badge(draw, bx, by, radius, cid, font)

        # Mode 4: Point (simple badge at coordinate)
        elif "point" in item and len(item["point"]) == 2:
            cx = clamp(to_px(item["point"][0], w), radius + 2, w - radius - 2)
            cy = clamp(to_px(item["point"][1], h), radius + 2, h - radius - 2)
            draw_badge(draw, cx, cy, radius, cid, font)
        else:
            print(f"Warning: skipping callout {cid} (requires 'target', 'polygon', 'box', or 'point').", file=sys.stderr)

    result = Image.alpha_composite(base, overlay).convert("RGB")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.save(output_path)
    print(f"Annotated {len(callouts)} callouts -> {output_path}")


def main() -> None:
    if len(sys.argv) == 4 and sys.argv[1] == "--grid":
        draw_grid(Path(sys.argv[2]), Path(sys.argv[3]))
        return
    if len(sys.argv) == 4:
        annotate(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
        return
    print(
        "Usage:\n"
        "  python3 annotate_screenshot.py --grid <input_image> <output_grid_image>\n"
        "  python3 annotate_screenshot.py <input_image> <callouts_json> <output_image>",
        file=sys.stderr,
    )
    sys.exit(2)


if __name__ == "__main__":
    main()
