#!/usr/bin/env python3
"""
Generates rich radial gradient backgrounds.
Each background radiates from an outer edge/corner point with a vivid darkened color,
fading smoothly into pure black at the opposite edge (matching the user's sample image).
Saved in world/misc/imgs/backgrounds/ along with manifest.json.
"""

import os
import json
import numpy as np
from PIL import Image
from pathlib import Path

RES_DIR = Path(__file__).resolve().parent
WEBAPP_DIR = RES_DIR.parent
BG_DIR = WEBAPP_DIR / "world" / "misc" / "imgs" / "backgrounds"
BG_DIR.mkdir(parents=True, exist_ok=True)

WIDTH = 480
HEIGHT = 480

BACKGROUND_DEFS = [
    {"name": "bg_01_emerald_bl.png", "color": (14, 160, 65),  "focal": (0.11, 0.91), "title": "Emerald (Bottom-Left)"},
    {"name": "bg_02_forest_br.png",  "color": (18, 140, 90),  "focal": (0.89, 0.89), "title": "Forest (Bottom-Right)"},
    {"name": "bg_03_cyan_tl.png",    "color": (0, 160, 195),  "focal": (0.11, 0.11), "title": "Cyan (Top-Left)"},
    {"name": "bg_04_teal_tr.png",    "color": (0, 145, 140),  "focal": (0.89, 0.11), "title": "Teal (Top-Right)"},
    {"name": "bg_05_sapphire_bl.png","color": (20, 105, 215), "focal": (0.11, 0.89), "title": "Sapphire (Bottom-Left)"},
    {"name": "bg_06_cobalt_bc.png",  "color": (25, 80, 195),  "focal": (0.50, 0.93), "title": "Cobalt (Bottom-Center)"},
    {"name": "bg_07_indigo_br.png",  "color": (70, 50, 195),  "focal": (0.89, 0.89), "title": "Indigo (Bottom-Right)"},
    {"name": "bg_08_purple_tl.png",  "color": (125, 45, 195), "focal": (0.11, 0.11), "title": "Purple (Top-Left)"},
    {"name": "bg_09_amethyst_tr.png","color": (145, 40, 185), "focal": (0.89, 0.11), "title": "Amethyst (Top-Right)"},
    {"name": "bg_10_magenta_bl.png", "color": (195, 30, 110), "focal": (0.11, 0.89), "title": "Magenta (Bottom-Left)"},
    {"name": "bg_11_crimson_br.png", "color": (190, 30, 55),  "focal": (0.89, 0.89), "title": "Crimson (Bottom-Right)"},
    {"name": "bg_12_ruby_tc.png",    "color": (185, 38, 30),  "focal": (0.50, 0.07), "title": "Ruby (Top-Center)"},
    {"name": "bg_13_amber_bl.png",   "color": (205, 95, 15),  "focal": (0.11, 0.89), "title": "Amber (Bottom-Left)"},
    {"name": "bg_14_orange_br.png",  "color": (210, 115, 20), "focal": (0.89, 0.89), "title": "Orange (Bottom-Right)"},
    {"name": "bg_15_gold_tl.png",    "color": (190, 140, 20), "focal": (0.11, 0.11), "title": "Gold (Top-Left)"},
    {"name": "bg_16_bronze_bc.png",  "color": (170, 105, 40), "focal": (0.50, 0.93), "title": "Bronze (Bottom-Center)"},
    {"name": "bg_17_midnight_lc.png","color": (15, 65, 160),  "focal": (0.07, 0.50), "title": "Midnight (Left-Center)"},
    {"name": "bg_18_rose_rc.png",    "color": (185, 45, 85),  "focal": (0.93, 0.50), "title": "Rose (Right-Center)"},
    {"name": "bg_19_jade_tl.png",    "color": (16, 150, 110), "focal": (0.11, 0.11), "title": "Jade (Top-Left)"},
    {"name": "bg_20_scarlet_tr.png", "color": (175, 25, 40),  "focal": (0.89, 0.11), "title": "Scarlet (Top-Right)"}
]

# 8x8 Bayer Matrix normalized [-0.5, 0.5] for smooth RGB565 transitions
BAYER8 = np.array([
    [ 0, 32,  8, 40,  2, 34, 10, 42],
    [48, 16, 56, 24, 50, 18, 58, 26],
    [12, 44,  4, 36, 14, 46,  6, 38],
    [60, 28, 52, 20, 62, 30, 54, 22],
    [ 3, 35, 11, 43,  1, 33,  9, 41],
    [51, 19, 59, 27, 49, 17, 57, 25],
    [15, 47,  7, 39, 13, 45,  5, 37],
    [63, 31, 55, 23, 61, 29, 53, 21]
], dtype=np.float32) / 64.0 - 0.5

def generate_radial_gradient(width, height, focal_norm, color_rgb):
    fx, fy = int(width * focal_norm[0]), int(height * focal_norm[1])
    y_coords, x_coords = np.ogrid[:height, :width]
    dist = np.sqrt((x_coords - fx)**2 + (y_coords - fy)**2)
    max_dist = np.sqrt(width**2 + height**2) * 0.85

    # Normalized distance [0.0, 1.0]
    t = np.clip(dist / max_dist, 0.0, 1.0)
    # Smooth exponential falloff matching reference image
    curve = 1.0 - (t ** 1.3)
    curve = np.clip(curve, 0.0, 1.0)

    r_peak, g_peak, b_peak = color_rgb

    # Tile 8x8 Bayer matrix across canvas
    bayer_tiled = np.tile(BAYER8, (height // 8 + 1, width // 8 + 1))[:height, :width]

    # Quantization steps for GC9A01 16-bit RGB565 color space
    step_r = 255.0 / 31.0
    step_g = 255.0 / 63.0
    step_b = 255.0 / 31.0

    # Apply spatial dithering to mitigate RGB565 banding
    r_float = curve * r_peak + bayer_tiled * step_r * 0.95
    g_float = curve * g_peak + bayer_tiled * step_g * 0.95
    b_float = curve * b_peak + bayer_tiled * step_b * 0.95

    r = np.clip(np.round(r_float), 0, 255).astype(np.uint8)
    g = np.clip(np.round(g_float), 0, 255).astype(np.uint8)
    b = np.clip(np.round(b_float), 0, 255).astype(np.uint8)

    img_arr = np.dstack((r, g, b))
    return Image.fromarray(img_arr, mode="RGB")

def main():
    print(f"Generating {len(BACKGROUND_DEFS)} radial gradient backgrounds in {BG_DIR}...")
    manifest = []
    for item in BACKGROUND_DEFS:
        out_path = BG_DIR / item["name"]
        im = generate_radial_gradient(WIDTH, HEIGHT, item["focal"], item["color"])
        im.save(out_path, optimize=True)
        manifest.append({
            "file": item["name"],
            "title": item["title"],
            "color": item["color"],
            "focal": item["focal"]
        })
        print(f"  ✓ Saved {item['name']} ({item['title']})")

    manifest_path = BG_DIR / "manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"✓ Saved manifest with {len(manifest)} items to {manifest_path}")

if __name__ == "__main__":
    main()
