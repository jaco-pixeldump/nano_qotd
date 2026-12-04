# Nano QOTD (Quote of the Day) with GC9A01 SPI Display

<p align="center">
  <a href="https://youtu.be/PjOVo-DDfP4">
    <img src="../nano_qotd_thumb-prod.png" alt="Nano QOTD — Quote of the Day on Steroids (From Idea to Running Device)" width="100%" />
  </a>
</p>
<p align="center">
  <a href="https://youtu.be/PjOVo-DDfP4">
    <img src="https://img.shields.io/badge/YouTube-From%20Idea%20to%20Running%20Device-FF0000?style=for-the-badge&logo=youtube&logoColor=white" alt="Nano QOTD: From Idea to Running Device on YouTube" />
  </a>
</p>
<p align="center">
  🎬 <b>Project Video (From Idea to Running Device):</b> <a href="https://youtu.be/PjOVo-DDfP4">https://youtu.be/PjOVo-DDfP4</a>
</p>

A complete embedded firmware and software ecosystem that visualizes the **Quote of the Day** with a **color portrait of the author** on a 240x240 circular **GC9A01 SPI TFT LCD**, driven by an **Arduino Nano (ATmega328P / ESP32)** and a **Web Serial Studio / Headless Python Daemon**.

---

## 🖼️ Rendering Previews & WebApp Studio

<p align="center">
  <img src="../nano_qotd/tools/preview_render_1_da_vinci_damask.png" alt="Leonardo da Vinci — Emerald + Venetian Damask" width="210" />
  &nbsp;&nbsp;&nbsp;
  <img src="../nano_qotd/tools/preview_render_2_shakespeare_damask.png" alt="William Shakespeare — Scarlet + Victorian Damask" width="210" />
  &nbsp;&nbsp;&nbsp;
  <img src="../nano_qotd/tools/preview_render_3_dante_plain.png" alt="Dante Alighieri — Cobalt Plain Gradient" width="210" />
</p>
<p align="center">
  <sub><b>240×240 Hardware Previews:</b> Leonardo da Vinci (Emerald + Venetian Damask) &nbsp;•&nbsp; William Shakespeare (Scarlet + Victorian Damask) &nbsp;•&nbsp; Dante Alighieri (Cobalt Plain)</sub>
</p>

<p align="center">
  <img src="screenshots/webapp_studio_main.png" alt="Nano QOTD WebApp Studio — Main Interface" width="100%" />
</p>
<p align="center">
  <sub><b>WebApp Studio Main View:</b> Circular GC9A01 bezel simulator, Web Serial controls, damask/background selectors, and 1,488-quote author browser.</sub>
</p>

<p align="center">
  <img src="screenshots/webapp_studio_config.png" alt="Nano QOTD WebApp Studio — Configuration Manager" width="92%" />
</p>
<p align="center">
  <sub><b>Configuration Manager Dialog:</b> Live control over all 5 quote collections, auto-refresh timer, no-repeat window, damask mode, and serial defaults.</sub>
</p>

---

## 📁 Project Structure

```
nano/nano_qotd/
├── 3d/                             # 3D-printing-ready enclosure (Fusion .f3d + single .stl & .step parts to slice)
│   ├── nano_qotdv2.f3d             # Full editable Autodesk Fusion project
│   ├── stl/                        # 6 ready-to-slice STL parts (body_pipe_short, front_push, front_spacer, button_plate, push_plate, floor_cap)
│   └── step/                       # 6 matching STEP CAD parts
│
├── nano_qotd/                      # PlatformIO firmware project
│   ├── platformio.ini              # Multi-board config (ATmega328P New/Old, ESP32, Every)
│   ├── include/
│   │   ├── config.h                # Pinout, screen specs & block transfer definitions
│   │   └── gc9a01.h                # Ultra-lightweight direct GC9A01 driver
│   └── src/
│       └── main.cpp                # Firmware logic, button debounce & block receiver
│
└── webapp/                         # Web Application & Headless Serial Bridge
    ├── index.html                  # Root entry redirect to world/index.html
    ├── world/                      # Frontend Web App Studio
    │   ├── index.html              # Responsive UI with circular simulator, terminal & language switch
    │   └── misc/
    │       ├── css/
    │       │   └── style.css       # Dark mode styling & realistic GC9A01 circular bezel preview
    │       ├── fonts/
    │       │   └── playfair/       # Playfair Display font family (standalone copy for quotes)
    │       ├── imgs/
    │       │   ├── initial_screen-nologo.svg # Subtle tone-on-tone page background SVG
    │       │   ├── mfai_logo.png   # WebApp header & simulator bottom logo overlay
    │       │   ├── favicon.png     # 64x64 PNG browser favicon
    │       │   ├── favicon.ico     # Multi-size ICO browser favicon
    │       │   ├── backgrounds/    # Standalone copies of 20 radial gradient dial themes
    │       │   └── damask/         # 12 historically authentic engraved damask tile overlays
    │       └── js/
    │           ├── app.js          # Web Serial API, quote renderer, multilingual switch, chunk streamer
    │           └── quotes_fallback.js # 400 verified quotes with Italian translations (ES6 fallback)
    ├── res/                        # Scripts, Launchers & Configuration
    │   ├── config.json             # Serial port, baud, timer, language, and quote source config
    │   ├── qotd/                   # Curated QOTD JSON databases (1,488 quotes total)
    │   │   ├── historical_quotes.json       # 400 Historical Masters quotes (IDs 1..400)
    │   │   ├── cinema_quotes.json           # 248 Cinema World quotes (IDs 401..648)
    │   │   ├── music_art_quotes.json        # 220 Ancient/Classical/Contemporary/Jazz quotes (IDs 649..868)
    │   │   ├── music_mainstream_quotes.json # 220 Pop/Rock/Techno/Hip-Hop quotes (IDs 869..1088)
    │   │   └── literature_quotes.json       # 400 World Literature & Poetry quotes (IDs 1089..1488)
    │   ├── build_italian_quotes.py # Script that builds & synchronizes historical translations
    │   ├── generate_backgrounds.py # Radial gradient background generator
    │   ├── headless_bridge.py      # Cross-platform headless daemon & serial bridge
    │   ├── requirements.txt        # Python dependencies for headless mode (pyserial, pillow)
    │   ├── server.py               # Cross-platform threaded local HTTP server + /api/config
    │   ├── start_headless.sh       # Headless launcher (Linux / macOS terminal)
    │   ├── start_headless.bat      # Headless launcher (Windows double-click / CMD)
    │   ├── start_headless.command  # Headless launcher (macOS Finder double-click)
    │   ├── start_webapp.sh         # WebApp server launcher (Linux / macOS terminal)
    │   ├── start_webapp.bat        # WebApp server launcher (Windows double-click / CMD)
    │   └── start_webapp.command    # WebApp server launcher (macOS Finder double-click)
    └── cache/                      # Persistent asset cache (symlink-free)
        ├── portraits/              # Deduplicated author portraits ({wikiTitle}.png) + manifest.json
        ├── backgrounds/            # Radial gradient backgrounds (20 color themes)
        ├── damask/                 # 12 authentic engraved historic damask overlays
        ├── logo/                   # MFAI logo (mfai_logo.png)
        └── previews/               # Rendered 240x240 previews ({id}_{lang}.png, preview.png)
```

---

## ⚡ Hardware Pinout & Wiring

<p align="center">
  <a href="../nano_qotd/tools/schematic.svg">
    <img src="../nano_qotd/tools/schematic.png" alt="Nano QOTD Hardware Wiring Schematic" width="100%" />
  </a>
</p>

| GC9A01 Pin (Front L→R) | Arduino Nano Pin | Notes |
| :--- | :--- | :--- |
| **1. GND** *(square pad)* | **GND** | Common Ground |
| **2. VCC** | **5V** or **3.3V** | Power (use **3V3** if board lacks onboard 3.3V LDO) |
| **3. SCL** | **D13** | Hardware SPI Clock (`SCK`) |
| **4. SDA** | **D11** | Hardware SPI Data (`MOSI`) |
| **5. RES** | **D8** | Hardware Reset (`TFT_RST`, Active LOW) |
| **6. DC** | **D9** | Data / Command select |
| **7. CS** | **D10** | Chip Select (Active LOW) |
| **8. BLK** | **D7** or **3.3V** | Backlight control (defaults ON) |
| **Button** | **D2 & GND** | Push button triggers new QOTD (`INPUT_PULLUP`) |

---

## 🧠 Spare RAM Compliance Architecture

The classic **Arduino Nano (ATmega328P)** has **only 2,048 bytes of SRAM**:
- A 240×240 RGB565 screen requires **240 × 240 × 2 = 115,200 bytes** of pixel data.
- Storing a full frame buffer in RAM is impossible on the ATmega328P.

### The Block Streaming Solution:
1. The **Webapp / Headless daemon** renders the circular graphic at 4× supersampling (`960 × 960`) and downsamples to `240 × 240` using Lanczos anti-aliasing.
2. The image is converted into RGB565 and split into **480 blocks of 240 bytes** (120 pixels per block).
3. Data is streamed block-by-block with a framed binary packet:
   ```
   [0xAA, 0x55] [Block_Idx (2B)] [Len (2B)] [240B RGB565 Payload] [Checksum (1B)]
   ```
4. The Nano reads the 240-byte block into a small static buffer, writes it directly to the GC9A01 via hardware SPI, and replies:
   ```
   ACK:<Block_Idx>\n
   ```
5. **Memory Footprint on Arduino Nano (ATmega328P)**:
   - Total RAM used: **466 bytes (22.8%)** — **1,582 bytes (77.2%)** spare RAM
   - Flash used: **15,800 bytes (51.4%)** (includes on-device boot splash, MFAI logo overlay, `REBOOT`, and dynamic `BAUD:` negotiation)

---

## 🌐 Features & Multilingual Support

1. **1,488 Curated Bilingual Quotes across 5 Collections (`res/qotd/`)**:
   - **Historical Masters** (`historical_quotes.json`): 400 quotes from Renaissance to 20th-century thinkers, philosophers, writers, and scientists (IDs `1–400`).
   - **Cinema World** (`cinema_quotes.json`): 248 quotes from directors, actors, composers, and screenwriters (IDs `401–648`).
   - **Art & Jazz Music** (`music_art_quotes.json`): 220 quotes from ancient, classical, contemporary, and jazz musicians (IDs `649–868`).
   - **Mainstream Music** (`music_mainstream_quotes.json`): 220 quotes from pop, rock, techno, electronic, punk, metal, reggae, and hip-hop artists (IDs `869–1088`).
   - **World Literature & Poetry** (`literature_quotes.json`): 400 quotes from iconic novelists, poets, and playwrights from antiquity to the 20th century (IDs `1089–1488`).
   - Enable/disable any collection and configure auto-refresh timer & no-repeat window directly from the **⚙️ Config** dialog or `res/config.json`.
2. **Bilingual (Italian & English)**:
   - **Italian**: Native or verified literary Italian translations (`quote_it`, `era_it`).
   - **English**: Original English texts (`quote`, `era`).
   - **Parameter Support**:
     - Headless mode: `--lang it` or `--lang en` (or `-l`).
     - Web UI: Live dropdown switch in header (`🇮🇹 Italiano` / `🇬🇧 English`).
     - Config: `"language": "it"` in `res/config.json`.
3. **Deduplicated Local Portrait & Preview Caching**:
   - All **653 unique author portraits** are cached locally as `cache/portraits/{wikiTitle}.png` with an O(1) `cache/portraits/manifest.json` index for instant offline rendering.
   - Generated 240×240 screen renders are saved to `cache/previews/{id}_{lang}.png` and `cache/previews/preview.png`.
4. **Circular Display Layout, Playfair Display Typography & Damask Overlays**:
   - Enlarged circular portrait (84 px diameter, R = 42 px) centered at Y = 56 px with dual Gold/White rim.
   - Author name at Y = 111 px in **Playfair Display Bold** above a pixel-perfect **1 px × 56 px solid white divider (50% opacity)** at Y = 120 px.
   - Multi-line wrapped quote in **Playfair Display Italic** framed by Playfair Bold orange quotation marks (bundled locally in `world/misc/fonts/playfair/` for identical rendering across Windows, Linux, and macOS).
   - **20 radial gradient themes** (`world/misc/imgs/backgrounds/`) paired with **12 historically authentic engraved damask overlays** (`world/misc/imgs/damask/` — Venetian, Louis XIV, Florentine Medici, Victorian, Rococo, Genoese, Ottoman Bursa, Byzantine, Arts & Crafts) for **240 background combinations**, configurable as **Always**, **Randomly**, or **Never** via **🏛️ Damask Mode**, **⚙️ Config** (`display.damask_mode`), or `--damask-mode {always,randomly,never}`.
   - MFAI bottom logo overlaid from Arduino MCU Flash memory on hardware (and mirrored in the WebApp simulator preview).
5. **High-Speed Serial, Cross-Platform Auto-Detect & Remote Reboot**:
   - Dynamic baud switching (`115200`, `250000`, `500000` baud — 0% AVR/CH340 clock error) persisted across DTR resets.
   - Automatic USB-UART serial port detection across **Windows (`COMx`)**, **Linux (`/dev/ttyUSB*`, `/dev/ttyACM*`)**, and **macOS (`/dev/cu.usb*`)** with zero symlinks required.
   - Hardware `REBOOT` command re-initializes the GC9A01 display, shows the boot splash, and requests the current quote (`QOTD:REQ_CURRENT`).

---

## 🚀 Getting Started

### 1. Flash the Arduino Nano

```bash
cd nano/nano_qotd/nano_qotd

# Build firmware
pio run

# Upload to Arduino Nano (ATmega328P New Bootloader)
pio run -t upload

# Or classic Nano with Old Bootloader:
pio run -e nanoatmega328old -t upload

# Or Arduino Nano ESP32:
pio run -e arduino_nano_esp32 -t upload
```

### 2. Launching Modes (Windows, Linux & macOS)

#### Option A: Browser WebApp Studio (Recommended — Zero Extra Python Packages)
- **Windows**: Double-click `res\start_webapp.bat` (or run `start_webapp.bat` in Command Prompt / PowerShell).
- **macOS**: Double-click `res/start_webapp.command` in Finder (or run `./start_webapp.sh` in Terminal).
- **Linux**:
  ```bash
  cd nano/nano_qotd/webapp/res
  ./start_webapp.sh
  ```
1. Automatically launches `http://localhost:8080/world/index.html` in your browser (use Chrome or Edge for Web Serial).
2. Click **Connect Nano** to pair your Arduino Nano (`COMx` on Windows, `/dev/ttyUSB0` on Linux, `/dev/cu.usb*` on macOS).
3. Toggle between **Italiano** and **English**, adjust collections/timer via **⚙️ Config**, or browse quotes by author.
4. Click **🎲 Pick Random** to preview a quote, **🎨 Random Background** to change dial theme, **🏛️ Damask Mode** (`Always` / `Randomly` / `Never`) to control damask overlays, and **🚀 Send QOTD** (or press the hardware button on pin D2) to stream to the display.

#### Option B: Headless Daemon Mode (CLI / Service)
Install dependencies once (`pip install -r res/requirements.txt`). Runs in the terminal or background, auto-detecting your Arduino Nano (`COMx`, `/dev/ttyUSB*`, or `/dev/cu.usb*`) and listening for hardware button presses & auto-refresh intervals:

- **Windows**:
  ```bat
  cd nano\nano_qotd\webapp\res
  pip install -r requirements.txt
  start_headless.bat --lang it
  start_headless.bat --port COM3 --baud 115200 --damask-mode randomly
  start_headless.bat --dry-run --lang it --damask-mode never
  ```
- **Linux / macOS** *(or double-click `start_headless.command` on macOS)*:
  ```bash
  cd nano/nano_qotd/webapp/res
  pip install -r requirements.txt
  ./start_headless.sh --lang it
  ./start_headless.sh --port /dev/ttyUSB0 --baud 115200 --damask-mode randomly
  ./start_headless.sh --dry-run --lang it --damask-mode never
  ```
