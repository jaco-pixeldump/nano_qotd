# Nano QOTD — Quote of the Day on a 1.28" GC9A01 Circular Display

<p align="center">
  <a href="https://youtu.be/PjOVo-DDfP4">
    <img src="nano_qotd_thumb-prod.png" alt="Nano QOTD — Quote of the Day on Steroids (From Idea to Running Device)" width="100%" />
  </a>
</p>
<p align="center">
  <a href="https://youtu.be/PjOVo-DDfP4">
    <img src="https://img.shields.io/badge/YouTube-From%20Idea%20to%20Running%20Device-FF0000?style=for-the-badge&logo=youtube&logoColor=white" alt="Nano QOTD: From Idea to Running Device on YouTube" />
  </a>
  <a href="https://youtu.be/bKNyBEH1BVg">
    <img src="https://img.shields.io/badge/YouTube-Build%20Up%20Walkthrough-FF0000?style=for-the-badge&logo=youtube&logoColor=white" alt="Nano QOTD Build Up on YouTube" />
  </a>
  <a href="https://etlabora.info/lab/nano_qotd_ui/">
    <img src="https://img.shields.io/badge/Online%20Web%20UI-etlabora.info-FF6600?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Nano QOTD Online Web UI" />
  </a>
  <a href="https://www.printables.com/app/5ZpKOR1">
    <img src="https://img.shields.io/badge/Printables-Nano%20QOTD%20App-FA6831?style=for-the-badge&logo=printables&logoColor=white" alt="Nano QOTD on Printables" />
  </a>
</p>
<p align="center">
  🎬 <b>Project Video (From Idea to Running Device):</b> <a href="https://youtu.be/PjOVo-DDfP4">https://youtu.be/PjOVo-DDfP4</a><br />
  🔧 <b>Build Up Video:</b> <a href="https://youtu.be/bKNyBEH1BVg">https://youtu.be/bKNyBEH1BVg</a><br />
  🌐 <b>Online Web UI:</b> <a href="https://etlabora.info/lab/nano_qotd_ui/">https://etlabora.info/lab/nano_qotd_ui/</a><br />
  🖨️ <b>Printables App:</b> <a href="https://www.printables.com/app/5ZpKOR1">https://www.printables.com/app/5ZpKOR1</a>
</p>

A complete embedded firmware (**PlatformIO / pioarduino**), **3D-printable enclosure** (`3d/`), and cross-platform host ecosystem (**Web Serial Studio + Headless Python Daemon**) that streams 4× supersampled **Quote of the Day** cards with full-color author portraits, Playfair Display typography, and historic engraved damask overlays to a **240×240 circular GC9A01 SPI TFT LCD** driven by a classic **Arduino Nano (ATmega328P — 2 KB RAM)**.

## Rendering Previews (`240×240` Circular Output)

<p align="center">
  <img src="nano_qotd/tools/preview_render_1_da_vinci_damask.png" alt="Leonardo da Vinci — Emerald + Venetian Damask" width="220" />
  &nbsp;&nbsp;&nbsp;
  <img src="nano_qotd/tools/preview_render_2_shakespeare_damask.png" alt="William Shakespeare — Scarlet + Victorian Damask" width="220" />
  &nbsp;&nbsp;&nbsp;
  <img src="nano_qotd/tools/preview_render_3_dante_plain.png" alt="Dante Alighieri — Cobalt Plain Gradient" width="220" />
</p>
<p align="center">
  <sub><b>Left:</b> Leonardo da Vinci (IT, Emerald + Venetian Damask) &nbsp;•&nbsp; <b>Center:</b> William Shakespeare (EN, Scarlet + Victorian Damask) &nbsp;•&nbsp; <b>Right:</b> Dante Alighieri (IT, Cobalt Plain Gradient)</sub>
</p>

---

## WebApp Studio Screenshots

> **Online Web UI (no local install required):** [https://etlabora.info/lab/nano_qotd_ui/](https://etlabora.info/lab/nano_qotd_ui/)

<p align="center">
  <img src="webapp/screenshots/webapp_studio_main.png" alt="Nano QOTD WebApp Studio — Main Interface" width="100%" />
</p>
<p align="center">
  <sub><b>Nano QOTD Studio:</b> Live 240×240 circular GC9A01 simulator, Web Serial connection bar, damask &amp; background selector, and searchable 1,488-quote / 658-author browser.</sub>
</p>

<p align="center">
  <img src="webapp/screenshots/webapp_studio_config.png" alt="Nano QOTD WebApp Studio — Configuration Manager" width="92%" />
</p>
<p align="center">
  <sub><b>Configuration Manager:</b> Toggle any of the 5 quote collections, auto-refresh timer, no-repeat window, language, damask overlay mode, and serial defaults (saved to <code>webapp/res/config.json</code>).</sub>
</p>

---

## Hardware Wiring Schematic

<p align="center">
  <a href="nano_qotd/tools/schematic.svg">
    <img src="nano_qotd/tools/schematic.png" alt="Nano QOTD Hardware Wiring Schematic" width="100%" />
  </a>
</p>

*Editable vector schematic: [`nano_qotd/tools/schematic.svg`](nano_qotd/tools/schematic.svg)*

### Pinout Reference (`GC9A01 1.28" TFT V1.0` — Front View, Left → Right)

| # | GC9A01 Pin | Arduino Nano Pin | Function |
| :-: | :--- | :--- | :--- |
| 1 | **GND** *(square pad)* | **GND** | Common Ground |
| 2 | **VCC** | **5V** or **3.3V** | Power (use **3V3** if board lacks an onboard 3.3V LDO) |
| 3 | **SCL** | **D13** | Hardware SPI Clock (`SCK`) |
| 4 | **SDA** | **D11** | Hardware SPI Data (`MOSI`) |
| 5 | **RES** | **D8** | Hardware Reset (`TFT_RST`, active LOW) |
| 6 | **DC** | **D9** | Data / Command Select |
| 7 | **CS** | **D10** | Chip Select (active LOW) |
| 8 | **BLK** | **D7** *(or 3.3V)* | Backlight Control (defaults ON) |
| — | **Push Button** | **D2 ↔ GND** | Next Quote Trigger (`INPUT_PULLUP`, active LOW, no external resistor) |
| — | **USB Serial** | **Mini-USB** | Framed RGB565 streaming (`115200` / `250000` / `500000` baud) |

Pin assignments and `DISPLAY_ROTATE_180` are configurable in [`nano_qotd/include/config.h`](nano_qotd/include/config.h).

---

## Key Features

- **Ultra-Low-RAM Chunk Streaming (ATmega328P Safe):**
  - Streams `240×240` RGB565 frames (`115,200` bytes) as **480 × 240-byte** framed blocks (`[0xAA, 0x55][Idx][Len][Payload][Checksum]`) with per-block `ACK`.
  - **Compiled Footprint (`nanoatmega328old`):** **RAM `22.8%` (`466 / 2,048` bytes)** — **Flash `51.4%` (`15,800 / 30,720` bytes)**, including on-device boot splash, `{mf}` logo overlay, `REBOOT`, and persistent dynamic `BAUD:` negotiation (`115200` / `250000` / `500000` baud).
- **1,488 Curated Bilingual Quotes (Italian & English) Across 5 Collections:**
  1. **Historical Masters** (`400` quotes, IDs `1–400`)
  2. **Cinema World** (`248` quotes, IDs `401–648`)
  3. **Art & Jazz Music** (`220` quotes, IDs `649–868`)
  4. **Mainstream Music** (`220` quotes, IDs `869–1088`)
  5. **World Literature & Poetry** (`400` quotes, IDs `1089–1488`)
- **4× Supersampled Circular Renderer:**
  - Bundled **Playfair Display** typography, enlarged `84 px` circular portrait with gold/white rim, pixel-perfect `1 px × 56 px` 50% divider, and **20 radial gradient backgrounds × 12 historically authentic engraved damask textile overlays** (`always` / `randomly` / `never`).
- **Dual Host Modes (Windows, Linux & macOS):**
  - **WebApp Studio** (`webapp/`): Browser-based Web Serial UI (Chrome / Edge) with live circular bezel preview, author selector, config dialog, and live serial terminal.
  - **Headless Python Daemon** (`webapp/res/headless_bridge.py`): Auto-detects USB-UART ports (`COMx`, `/dev/ttyUSB*`, `/dev/ttyACM*`, `/dev/cu.usb*`), sends `REBOOT` on connect, handles hardware button presses (`BTN:PRESS`) and timed auto-refresh, and gracefully exits on disconnect with a single keypress.
- **3D-Printing-Ready Enclosure (`3d/`):**
  - Complete editable **Autodesk Fusion** CAD project (`3d/nano_qotdv2.f3d`) plus all **6 single enclosure parts ready to slice** in both **STL** (`3d/stl/`) and **STEP** (`3d/step/`) formats.

---

## 3D-Printable Enclosure (`3d/`)

> **Build Up Video:** [https://youtu.be/bKNyBEH1BVg](https://youtu.be/bKNyBEH1BVg)  
> **Printables App:** [https://www.printables.com/app/5ZpKOR1](https://www.printables.com/app/5ZpKOR1)

Everything needed to print the desktop circular housing shown in the banner above is included in [`3d/`](3d/):

- **Complete CAD Project:** [`3d/nano_qotdv2.f3d`](3d/nano_qotdv2.f3d) — full Autodesk Fusion assembly ready for inspection, remixes, or tolerance adjustments.
- **Individual Parts Ready to Slice** — provided as both **STL** ([`3d/stl/`](3d/stl/)) and **STEP** ([`3d/step/`](3d/step/)) for direct slicing in OrcaSlicer, PrusaSlicer, Bambu Studio, or Cura:

| Part | STL (Mesh) | STEP (CAD) |
| :--- | :--- | :--- |
| **Main Body Pipe** | [`body_pipe_short.stl`](3d/stl/body_pipe_short.stl) | [`body_pipe_short.step`](3d/step/body_pipe_short.step) |
| **Front Push Ring / Bezel** | [`front_push.stl`](3d/stl/front_push.stl) | [`front_push.step`](3d/step/front_push.step) |
| **Front Spacer** | [`front_spacer.stl`](3d/stl/front_spacer.stl) | [`front_spacer.step`](3d/step/front_spacer.step) |
| **Button Plate** | [`button_plate.stl`](3d/stl/button_plate.stl) | [`button_plate.step`](3d/step/button_plate.step) |
| **Push Plate** | [`push_plate.stl`](3d/stl/push_plate.stl) | [`push_plate.step`](3d/step/push_plate.step) |
| **Floor Cap / Base** | [`floor_cap.stl`](3d/stl/floor_cap.stl) | [`floor_cap.step`](3d/step/floor_cap.step) |

---

## Project Structure

```text
nano_qotd/
├── 3d/                                 # 3D-printing-ready enclosure project & single parts
│   ├── nano_qotdv2.f3d                 # Complete Autodesk Fusion CAD assembly
│   ├── stl/                            # 6 individual STL parts ready to slice
│   └── step/                           # 6 individual STEP CAD parts for slicing/remixing
│
├── nano_qotd/                          # PlatformIO / pioarduino firmware project
│   ├── platformio.ini                  # Environments: nanoatmega328old, nanoatmega328new, ESP32, Every
│   ├── include/
│   │   ├── config.h                    # Pinout, display rotation & block streaming config
│   │   ├── gc9a01.h                    # Direct low-RAM GC9A01 SPI driver
│   │   └── initial_screen.h            # PROGMEM RLE boot splash & {mf} badge bitmap
│   ├── src/
│   │   └── main.cpp                    # Firmware loop, button debounce & binary block receiver
│   └── tools/
│       ├── generate_header.py          # Regenerates include/initial_screen.h from PNG assets
│       ├── initial_screen*.{png,svg}   # Boot splash source artwork
│       ├── schematic.{svg,png}         # Hardware wiring schematic (light theme)
│       └── preview_render_*.png        # Hardware-accurate 240×240 rendering previews
│
└── webapp/                             # Web Serial Studio & Headless Python Daemon
    ├── index.html                      # Redirects to world/index.html
    ├── README.md                       # Detailed WebApp & Headless documentation
    ├── screenshots/                    # WebApp Studio & Configuration Manager screenshots
    ├── world/                          # Standalone static frontend (CSS, JS, Playfair fonts, backgrounds, damask & 653 portraits)
    └── res/                            # Python server, headless bridge, launchers & 5 QOTD JSON databases
```

---

## Quick Start

### 1. Build & Flash Firmware (PlatformIO / pioarduino)

```bash
cd nano_qotd

# Build & verify memory footprint
pio run

# Upload to Arduino Nano (Old Bootloader — default)
pio run -t upload

# Or New Bootloader / Nano ESP32 / Nano Every
pio run -e nanoatmega328new -t upload
pio run -e arduino_nano_esp32 -t upload
pio run -e nano_every -t upload
```

### 2. Run WebApp Studio (Zero Extra Python Packages)

- **Windows:** Double-click `webapp\res\start_webapp.bat`
- **macOS:** Double-click `webapp/res/start_webapp.command` (or run `./start_webapp.sh`)
- **Linux:**
  ```bash
  cd webapp/res
  ./start_webapp.sh
  ```
Open `http://localhost:8080/world/index.html` in Chrome or Edge, click **Connect Nano**, and press **Send QOTD** (or the hardware button on `D2`).

### 3. Run Headless Daemon (CLI / Background Service)

```bash
cd webapp/res
pip install -r requirements.txt

# Linux / macOS
./start_headless.sh --lang it --damask-mode always

# Windows
start_headless.bat --lang en --damask-mode randomly
```

### 4. Offline Portraits (Bundled Out-of-the-Box)

All **653 deduplicated author portraits** and `manifest.json` are bundled in `webapp/world/misc/imgs/portraits/` for instant offline use. If you add new custom authors to the JSON collections, re-run:

```bash
cd webapp/res
python3 cache_all_portraits.py
```

---

For full WebApp, protocol, and CLI documentation, see [`webapp/README.md`](webapp/README.md).

---

*Proudly baked for free use by Marco Fusetti (`@jacopixeldump`) — [etlabora.info](https://etlabora.info)*
