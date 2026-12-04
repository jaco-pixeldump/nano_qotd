#!/usr/bin/env python3
"""
Convert stuff/initial_screen-nologo.png and stuff/mfai_logo.png to C headers for Arduino Nano.
- initial_screen-nologo: RLE compressed at (22, 50)
- mfai_logo: Row-span encoded (exact real capsule shape, zero pixels touched outside the badge)
Target: include/initial_screen.h
"""

from pathlib import Path
from PIL import Image
import numpy as np

def encode_rle(pixels_rgb565):
    unique = sorted(list(set(pixels_rgb565)))
    if 0 in unique:
        unique.remove(0)
    palette = [0] + unique
    color_to_idx = {c: i for i, c in enumerate(palette)}
    indices = [color_to_idx[c] for c in pixels_rgb565]

    rle = []
    i = 0
    n = len(indices)
    while i < n:
        idx = indices[i]
        count = 1
        while i + 1 < n and indices[i + 1] == idx and count < 255:
            count += 1
            i += 1
        rle.append((count, idx))
        i += 1
    return palette, rle

def main():
    tools_dir = Path(__file__).resolve().parent
    nologo_path = tools_dir / "initial_screen-nologo.png"
    logo_candidates = [
        tools_dir / "mfai_logo.png",
        tools_dir.parent / "stuff" / "mfai_logo.png",
        tools_dir.parent.parent / "webapp" / "world" / "misc" / "imgs" / "mfai_logo.png",
    ]
    logo_path = next((p for p in logo_candidates if p.is_file()), logo_candidates[-1])
    out_path = tools_dir.parent / "include" / "initial_screen.h"

    # 1. Process initial_screen-nologo (193x136)
    im_nl = Image.open(nologo_path).convert("RGB")
    w_nl, h_nl = im_nl.size
    pixels_nl = list(im_nl.getdata())
    rgb565_nl = [((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3) for r, g, b in pixels_nl]
    pal_nl, rle_nl = encode_rle(rgb565_nl)

    # 2. Process mfai_logo (52x32) with EXACT row spans (real shape, zero outer black box)
    im_lg = Image.open(logo_path).convert("RGBA")
    arr_lg = np.array(im_lg)
    h_lg, w_lg, _ = arr_lg.shape

    threshold = 64
    row_xstart = []
    row_len = []
    visible_pixels_565 = []

    for y in range(h_lg):
        row = arr_lg[y]
        vis = np.where(row[:, 3] >= threshold)[0]
        if len(vis) > 0:
            xs = int(vis.min())
            xe = int(vis.max())
            span = xe - xs + 1
            row_xstart.append(xs)
            row_len.append(span)
            for x in range(xs, xe + 1):
                r, g, b, _ = row[x]
                c = ((int(r) & 0xF8) << 8) | ((int(g) & 0xFC) << 3) | (int(b) >> 3)
                visible_pixels_565.append(c)
        else:
            row_xstart.append(0)
            row_len.append(0)

    unique_lg = sorted(list(set(visible_pixels_565)))
    color_to_idx_lg = {c: i for i, c in enumerate(unique_lg)}
    pixel_indices_lg = [color_to_idx_lg[c] for c in visible_pixels_565]

    lines = []
    lines.append("// Auto-generated initial screen & logo bitmaps for Arduino Nano Flash memory")
    lines.append("// Sources: stuff/initial_screen-nologo.png (193x136) & stuff/mfai_logo.png (52x32)")
    lines.append("#pragma once")
    lines.append("#include <Arduino.h>")
    lines.append("#if defined(__AVR__)")
    lines.append("#include <avr/pgmspace.h>")
    lines.append("#endif\n")

    lines.append("// Initial Screen Nologo placement (top-left 22, 50)")
    lines.append(f"#define INITIAL_NOLOGO_X {22}")
    lines.append(f"#define INITIAL_NOLOGO_Y {50}")
    lines.append(f"#define INITIAL_NOLOGO_W {w_nl}")
    lines.append(f"#define INITIAL_NOLOGO_H {h_nl}")
    lines.append(f"#define INITIAL_NOLOGO_PAL_SIZE {len(pal_nl)}")
    lines.append(f"#define INITIAL_NOLOGO_RUNS_SIZE {len(rle_nl) * 2}\n")

    lines.append("// Logo Overlay placement (centered horizontally at X=94, Y=197)")
    lines.append(f"#define LOGO_OVERLAY_X {94}")
    lines.append(f"#define LOGO_OVERLAY_Y {197}")
    lines.append(f"#define LOGO_OVERLAY_W {w_lg}")
    lines.append(f"#define LOGO_OVERLAY_H {h_lg}")
    lines.append(f"#define LOGO_OVERLAY_PAL_SIZE {len(unique_lg)}")
    lines.append(f"#define LOGO_OVERLAY_PIXEL_COUNT {len(pixel_indices_lg)}\n")

    # Nologo palette & runs
    lines.append(f"const uint16_t PROGMEM initial_nologo_palette[{len(pal_nl)}] = {{")
    cur = "    "
    for idx, c in enumerate(pal_nl):
        cur += f"0x{c:04X}, "
        if (idx + 1) % 12 == 0:
            lines.append(cur.rstrip())
            cur = "    "
    if cur.strip():
        lines.append(cur.rstrip())
    lines.append("};\n")

    lines.append(f"const uint8_t PROGMEM initial_nologo_runs[{len(rle_nl) * 2}] = {{")
    cur = "    "
    for idx, (cnt, c_idx) in enumerate(rle_nl):
        cur += f"{cnt}, {c_idx}, "
        if (idx + 1) % 8 == 0:
            lines.append(cur.rstrip())
            cur = "    "
    if cur.strip():
        lines.append(cur.rstrip())
    lines.append("};\n")

    # Logo row span metadata (exact real shape, zero pixels touched outside badge)
    lines.append(f"const uint8_t PROGMEM logo_row_xstart[{h_lg}] = {{")
    cur = "    "
    for idx, xs in enumerate(row_xstart):
        cur += f"{xs}, "
        if (idx + 1) % 16 == 0:
            lines.append(cur.rstrip())
            cur = "    "
    if cur.strip():
        lines.append(cur.rstrip())
    lines.append("};\n")

    lines.append(f"const uint8_t PROGMEM logo_row_len[{h_lg}] = {{")
    cur = "    "
    for idx, sl in enumerate(row_len):
        cur += f"{sl}, "
        if (idx + 1) % 16 == 0:
            lines.append(cur.rstrip())
            cur = "    "
    if cur.strip():
        lines.append(cur.rstrip())
    lines.append("};\n")

    # Logo palette
    lines.append(f"const uint16_t PROGMEM logo_overlay_palette[{len(unique_lg)}] = {{")
    cur = "    "
    for idx, c in enumerate(unique_lg):
        cur += f"0x{c:04X}, "
        if (idx + 1) % 12 == 0:
            lines.append(cur.rstrip())
            cur = "    "
    if cur.strip():
        lines.append(cur.rstrip())
    lines.append("};\n")

    # Logo visible pixel data (sequential indices into palette)
    lines.append(f"const uint8_t PROGMEM logo_overlay_pixels[{len(pixel_indices_lg)}] = {{")
    cur = "    "
    for idx, p_idx in enumerate(pixel_indices_lg):
        cur += f"{p_idx}, "
        if (idx + 1) % 16 == 0:
            lines.append(cur.rstrip())
            cur = "    "
    if cur.strip():
        lines.append(cur.rstrip())
    lines.append("};\n")

    out_path.write_text("\n".join(lines))
    total_bytes = (len(pal_nl) * 2 + len(rle_nl) * 2 + 
                   len(row_xstart) + len(row_len) + 
                   len(unique_lg) * 2 + len(pixel_indices_lg))
    print(f"Generated {out_path} ({total_bytes} bytes in Flash)")

if __name__ == "__main__":
    main()
