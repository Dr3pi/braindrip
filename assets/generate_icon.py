#!/usr/bin/env python3
"""
Renders BrainDrip's app icon (app-icon.svg) to a 1024x1024 PNG using pure
Pillow -- no native Cairo/GTK dependency required, since that's not
available on this machine. Reproduces the SVG's exact geometry (same
bezier control points, same ellipse) rather than approximating the design
by eye, so the SVG and PNG match.

Usage:
    python generate_icon.py
"""

from pathlib import Path

from PIL import Image, ImageDraw

CANVAS = 1024
BG_COLOR = (11, 14, 23)  # #0b0e17
ACCENT = (242, 184, 75)  # #f2b84b

# Same control points as the "M ... C ... C ... C ... C ... Z" path in
# app-icon.svg -- kept in sync by hand; if the SVG changes, update here too.
DROPLET_SEGMENTS = [
    ((512, 180), (640, 320), (742, 440), (742, 560)),
    ((742, 560), (742, 730), (620, 860), (512, 860)),
    ((512, 860), (404, 860), (282, 730), (282, 560)),
    ((282, 560), (282, 440), (384, 320), (512, 180)),
]

RING_BBOX = (512 - 420, 512 - 130, 512 + 420, 512 + 130)
RING_ROTATION_DEGREES = -18
RING_STROKE_WIDTH = 16
RING_ALPHA = 128  # ~50%, matches stroke-opacity="0.5" in the SVG


def cubic_bezier_points(p0, p1, p2, p3, steps=60):
    points = []
    for i in range(steps):
        t = i / steps
        x = ((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0]
             + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0])
        y = ((1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1]
             + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1])
        points.append((x, y))
    return points


def build_droplet_polygon():
    polygon = []
    for p0, p1, p2, p3 in DROPLET_SEGMENTS:
        polygon.extend(cubic_bezier_points(p0, p1, p2, p3))
    return polygon


def main():
    base = Image.new("RGB", (CANVAS, CANVAS), BG_COLOR)

    # Ring: drawn on its own transparent layer, then rotated as a whole so
    # the ellipse rotates about its own center, then composited onto base.
    ring_layer = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    ring_draw = ImageDraw.Draw(ring_layer)
    ring_draw.ellipse(RING_BBOX, outline=(*ACCENT, RING_ALPHA), width=RING_STROKE_WIDTH)
    ring_layer = ring_layer.rotate(RING_ROTATION_DEGREES, resample=Image.BICUBIC, center=(512, 512))
    base.paste(ring_layer, (0, 0), ring_layer)

    # Droplet: solid fill, drawn on top of the ring.
    droplet_draw = ImageDraw.Draw(base)
    droplet_draw.polygon(build_droplet_polygon(), fill=ACCENT)

    out_path = Path(__file__).resolve().parent / "app-icon-1024.png"
    base.save(out_path, "PNG")
    print(f"Saved {out_path} ({base.size[0]}x{base.size[1]})")


if __name__ == "__main__":
    main()
