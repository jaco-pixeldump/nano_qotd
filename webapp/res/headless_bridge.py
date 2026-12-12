#!/usr/bin/env python3
"""
Nano QOTD Headless Bridge & Daemon
----------------------------------
Runs as a headless serial service that communicates with an Arduino Nano
driving a 240x240 circular GC9A01 LCD.

Features:
- Configurable via JSON config file (config.json) or CLI arguments.
- Language parameter (--lang / -l: "it" or "en").
- Listens for physical button presses (BTN:PRESS) from the Arduino Nano.
- Seeks Quote of the Day (400 curated historical deceased thinkers from Renaissance to 20th c.).
- Uses deduplicated portraits in world/misc/imgs/portraits/{wikiTitle}.png (with manifest.json).
- Caches previews in cache/previews/{id}_{lang}.png and cache/previews/preview.png.
- Composes a 240x240 circular UI (4x supersampled with Lanczos anti-aliasing) and converts it to RGB565.
- Transfers the 115,200 bytes image block-by-block (240 bytes/block) strictly complying with Nano's spare RAM.
- Auto-reconnects on USB disconnect/reconnect.
"""

import os
import sys
import time
import json
import math
import random
import argparse
import subprocess
import urllib.request
import urllib.parse
from pathlib import Path
from io import BytesIO

# Ensure UTF-8 console output on Windows (cmd.exe / legacy cp1252 terminals)
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

# Dependencies
try:
    import serial
    import serial.tools.list_ports
except ImportError:
    print("[ERROR] pyserial is required. Install via: pip install pyserial")
    sys.exit(1)

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("[ERROR] Pillow is required. Install via: pip install pillow")
    sys.exit(1)

# Paths & Directories
RES_DIR = Path(__file__).resolve().parent
WEBAPP_DIR = RES_DIR.parent
CACHE_DIR = WEBAPP_DIR / "cache"

PORTRAITS_CACHE = WEBAPP_DIR / "world" / "misc" / "imgs" / "portraits"
PORTRAITS_MANIFEST_PATH = PORTRAITS_CACHE / "manifest.json"
PREVIEWS_CACHE = CACHE_DIR / "previews"
BACKGROUNDS_DIR = CACHE_DIR / "backgrounds"
DAMASK_DIR = CACHE_DIR / "damask"
LOGO_CANDIDATES = [
    WEBAPP_DIR / "world" / "misc" / "imgs" / "mfai_logo.png",
    CACHE_DIR / "logo" / "mfai_logo.png",
    CACHE_DIR / "logo" / "mfai_log.png",
]
LOGO_PATH = next((p for p in LOGO_CANDIDATES if p.is_file() and p.stat().st_size > 128), LOGO_CANDIDATES[0])

PLAYFAIR_DIRS = [
    WEBAPP_DIR / "world" / "misc" / "fonts" / "playfair",
    CACHE_DIR / "fonts" / "playfair",
]

def _resolve_playfair_path(bold=False, italic=False):
    if bold and italic:
        names = ["static/PlayfairDisplay-BoldItalic.ttf", "PlayfairDisplay-Italic-VariableFont_wght.ttf"]
    elif bold:
        names = ["static/PlayfairDisplay-Bold.ttf", "PlayfairDisplay-VariableFont_wght.ttf"]
    elif italic:
        names = ["static/PlayfairDisplay-Italic.ttf", "PlayfairDisplay-Italic-VariableFont_wght.ttf"]
    else:
        names = ["static/PlayfairDisplay-Regular.ttf", "PlayfairDisplay-VariableFont_wght.ttf"]
    for base_dir in PLAYFAIR_DIRS:
        for rel in names:
            p = base_dir / rel
            if p.is_file():
                return p
    return PLAYFAIR_DIRS[0] / "static" / "PlayfairDisplay-Bold.ttf"

PLAYFAIR_FONT_PATH = _resolve_playfair_path(bold=True, italic=False)

PORTRAITS_CACHE.mkdir(parents=True, exist_ok=True)
PREVIEWS_CACHE.mkdir(parents=True, exist_ok=True)
BACKGROUNDS_DIR.mkdir(parents=True, exist_ok=True)

def get_playfair_font(size, bold=True, italic=False):
    font_path = _resolve_playfair_path(bold=bold, italic=italic)
    if font_path.is_file():
        try:
            return ImageFont.truetype(str(font_path), size)
        except Exception as e:
            print(f"[WARN] Failed to load Playfair font {font_path}: {e}")
    return get_font(size, bold=bold, italic=italic, serif=True)

def get_random_background():
    for candidate_dir in (BACKGROUNDS_DIR, WEBAPP_DIR / "world" / "misc" / "imgs" / "backgrounds"):
        if candidate_dir.is_dir():
            bg_files = sorted(list(candidate_dir.glob("bg_*.png")))
            if bg_files:
                chosen = random.choice(bg_files)
                try:
                    return Image.open(chosen).convert("RGB"), chosen.name
                except Exception as e:
                    print(f"[WARN] Failed to open background {chosen}: {e}")
    return None, None

def get_random_damask():
    for candidate_dir in (DAMASK_DIR, WEBAPP_DIR / "world" / "misc" / "imgs" / "damask"):
        if candidate_dir.is_dir():
            damask_files = sorted(list(candidate_dir.glob("damask_*.png")))
            if damask_files:
                chosen = random.choice(damask_files)
                try:
                    return Image.open(chosen).convert("RGBA"), chosen.name
                except Exception as e:
                    print(f"[WARN] Failed to open damask tile {chosen}: {e}")
    return None, None

def get_logo_image():
    if LOGO_PATH.exists():
        try:
            return Image.open(LOGO_PATH).convert("RGBA")
        except Exception as e:
            print(f"[WARN] Failed to load logo {LOGO_PATH}: {e}")
    return None

DEFAULT_CONFIG_PATH = RES_DIR / "config.json"
DEFAULT_QOTD_FOLDER = "qotd"
QOTD_DIR = RES_DIR / DEFAULT_QOTD_FOLDER
HISTORICAL_DB_PATH = QOTD_DIR / "historical_quotes.json"
CINEMA_DB_PATH = QOTD_DIR / "cinema_quotes.json"
MUSIC_ART_DB_PATH = QOTD_DIR / "music_art_quotes.json"
MUSIC_MAINSTREAM_DB_PATH = QOTD_DIR / "music_mainstream_quotes.json"
LITERATURE_DB_PATH = QOTD_DIR / "literature_quotes.json"
RECENT_HISTORY_FILE = CACHE_DIR / "recent_quote_history.json"

def _resolve_qotd_dir(quote_source=None):
    qs = quote_source or {}
    folder = qs.get("qotd_folder", DEFAULT_QOTD_FOLDER)
    p = Path(folder)
    if not p.is_absolute():
        p = RES_DIR / p
    return p

def _load_quote_db(path, default_category):
    items = []
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                items = json.load(f)
                for q in items:
                    q.setdefault("category", default_category)
        except Exception as e:
            print(f"[WARN] Failed to load {path}: {e}")
    return items

def reload_quote_databases(quote_source=None):
    global QOTD_DIR, HISTORICAL_DB_PATH, CINEMA_DB_PATH, MUSIC_ART_DB_PATH, MUSIC_MAINSTREAM_DB_PATH, LITERATURE_DB_PATH
    global HISTORICAL_QUOTES, CINEMA_QUOTES, MUSIC_ART_QUOTES, MUSIC_MAINSTREAM_QUOTES, LITERATURE_QUOTES
    qs = quote_source or {}
    QOTD_DIR = _resolve_qotd_dir(qs)
    HISTORICAL_DB_PATH = QOTD_DIR / qs.get("local_database", "historical_quotes.json")
    CINEMA_DB_PATH = QOTD_DIR / qs.get("cinema_database", "cinema_quotes.json")
    MUSIC_ART_DB_PATH = QOTD_DIR / qs.get("music_art_database", "music_art_quotes.json")
    MUSIC_MAINSTREAM_DB_PATH = QOTD_DIR / qs.get("music_mainstream_database", "music_mainstream_quotes.json")
    LITERATURE_DB_PATH = QOTD_DIR / qs.get("literature_database", "literature_quotes.json")
    HISTORICAL_QUOTES = _load_quote_db(HISTORICAL_DB_PATH, "historical")
    CINEMA_QUOTES = _load_quote_db(CINEMA_DB_PATH, "cinema")
    MUSIC_ART_QUOTES = _load_quote_db(MUSIC_ART_DB_PATH, "music_art")
    MUSIC_MAINSTREAM_QUOTES = _load_quote_db(MUSIC_MAINSTREAM_DB_PATH, "music_mainstream")
    LITERATURE_QUOTES = _load_quote_db(LITERATURE_DB_PATH, "literature")

HISTORICAL_QUOTES = []
CINEMA_QUOTES = []
MUSIC_ART_QUOTES = []
MUSIC_MAINSTREAM_QUOTES = []
LITERATURE_QUOTES = []
reload_quote_databases()

def load_recent_history():
    if RECENT_HISTORY_FILE.exists():
        try:
            with open(RECENT_HISTORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return [int(x) for x in data if isinstance(x, (int, str)) and str(x).isdigit()]
        except Exception as e:
            print(f"[WARN] Failed to load {RECENT_HISTORY_FILE}: {e}")
    return []

def save_recent_history(history):
    try:
        with open(RECENT_HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2)
    except Exception as e:
        print(f"[WARN] Failed to save {RECENT_HISTORY_FILE}: {e}")

def load_config(config_path):
    config = {
        "serial": {
            "port": "/dev/ttyUSB0",
            "baud_rate": 115200,
            "auto_detect": True,
            "timeout_seconds": 2.0
        },
        "timer": {
            "enabled": True,
            "interval_minutes": 60,
            "no_repeat_window": 20
        },
        "behavior": {
            "fetch_on_startup": True,
            "button_trigger_enabled": True,
            "auto_refresh_minutes": 60,
            "retry_attempts": 3,
            "language": "it"
        },
        "display": {
            "width": 240,
            "height": 240,
            "block_size": 240
        },
        "quote_source": {
            "qotd_folder": "qotd",
            "include_historical": True,
            "include_cinema": True,
            "include_music_art": True,
            "include_music_mainstream": True,
            "include_literature": True,
            "overall_random": True,
            "historical_mode": True,
            "era": "renaissance_to_20th_century",
            "only_deceased": True,
            "language": "it",
            "local_database": "historical_quotes.json",
            "cinema_database": "cinema_quotes.json",
            "music_art_database": "music_art_quotes.json",
            "music_mainstream_database": "music_mainstream_quotes.json",
            "literature_database": "literature_quotes.json",
            "use_fallback_if_offline": True
        }
    }
    if os.path.exists(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                user_cfg = json.load(f)
                for section in ["serial", "timer", "behavior", "display", "quote_source"]:
                    if section in user_cfg:
                        if section not in config:
                            config[section] = {}
                        config[section].update(user_cfg[section])
        except Exception as e:
            print(f"[WARN] Failed to parse config file {config_path}: {e}")
    return config

# -----------------------------------------------------------------------------
# Quote & Portrait Fetchers (with Local Cache & Multi-Language)
# -----------------------------------------------------------------------------
def get_active_quote_pool(quote_source=None):
    qs = quote_source or {}
    include_hist = bool(qs.get("include_historical", qs.get("historical_mode", True)))
    include_cinema = bool(qs.get("include_cinema", True))
    include_music_art = bool(qs.get("include_music_art", True))
    include_music_mainstream = bool(qs.get("include_music_mainstream", True))
    include_literature = bool(qs.get("include_literature", True))
    overall_random = bool(qs.get("overall_random", True))

    enabled_buckets = []
    if include_hist and HISTORICAL_QUOTES:
        enabled_buckets.append(("historical", HISTORICAL_QUOTES))
    if include_cinema and CINEMA_QUOTES:
        enabled_buckets.append(("cinema", CINEMA_QUOTES))
    if include_music_art and MUSIC_ART_QUOTES:
        enabled_buckets.append(("music_art", MUSIC_ART_QUOTES))
    if include_music_mainstream and MUSIC_MAINSTREAM_QUOTES:
        enabled_buckets.append(("music_mainstream", MUSIC_MAINSTREAM_QUOTES))
    if include_literature and LITERATURE_QUOTES:
        enabled_buckets.append(("literature", LITERATURE_QUOTES))

    # Graceful fallback if all disabled or missing
    if not enabled_buckets:
        for cat_name, items in [
            ("historical", HISTORICAL_QUOTES),
            ("cinema", CINEMA_QUOTES),
            ("music_art", MUSIC_ART_QUOTES),
            ("music_mainstream", MUSIC_MAINSTREAM_QUOTES),
            ("literature", LITERATURE_QUOTES),
        ]:
            if items:
                enabled_buckets.append((cat_name, items))

    pool = []
    for _, items in enabled_buckets:
        pool.extend(items)

    flags = {
        "historical": include_hist,
        "cinema": include_cinema,
        "music_art": include_music_art,
        "music_mainstream": include_music_mainstream,
        "literature": include_literature,
        "overall_random": overall_random,
    }
    return pool, enabled_buckets, flags

def fetch_quote(lang="it", specific_id=None, no_repeat_window=20, quote_source=None):
    all_quotes = (
        list(HISTORICAL_QUOTES)
        + list(CINEMA_QUOTES)
        + list(MUSIC_ART_QUOTES)
        + list(MUSIC_MAINSTREAM_QUOTES)
        + list(LITERATURE_QUOTES)
    )
    if not all_quotes:
        return {
            "id": 1,
            "quote": "Simplicity is the ultimate sophistication.",
            "author": "Leonardo da Vinci",
            "years": "1452–1519",
            "era": "Rinascimento" if lang == "it" else "Renaissance",
            "category": "historical",
            "wikiTitle": "Leonardo_da_Vinci",
            "portrait_file": "Leonardo_da_Vinci.png",
            "preview_file": "1.png"
        }

    pool, enabled_buckets, flags = get_active_quote_pool(quote_source)
    overall_random = flags["overall_random"]
    recent_history = load_recent_history()

    if specific_id is not None:
        matched = [q for q in all_quotes if q.get("id") == specific_id]
        if matched:
            item = matched[0]
        else:
            item = random.choice(pool)
    else:
        # When multiple sources are enabled and overall_random is False, weight enabled categories equally
        selection_pool = pool
        if len(enabled_buckets) > 1 and not overall_random:
            _, selection_pool = random.choice(enabled_buckets)

        # Avoid repetitions before no_repeat_window shots (default 20)
        candidates = [q for q in selection_pool if q.get("id") not in recent_history]
        if not candidates:
            # If all quotes in selection_pool were visited, try full active pool or recycle oldest half
            candidates = [q for q in pool if q.get("id") not in recent_history]
            if not candidates:
                recent_history = recent_history[len(recent_history)//2:]
                candidates = [q for q in pool if q.get("id") not in recent_history]
                if not candidates:
                    candidates = pool
        item = random.choice(candidates)
        mode_tag = "overall random" if overall_random else "balanced category"
        print(f"[HISTORY] Random selection ({mode_tag}, pool={len(pool)}) avoiding last {len(recent_history)} quotes: {recent_history[-10:]}{'...' if len(recent_history)>10 else ''}")

    # Record chosen quote into history
    quote_id = item.get("id", 1)
    if quote_id in recent_history:
        recent_history.remove(quote_id)
    recent_history.append(quote_id)
    while len(recent_history) > no_repeat_window:
        recent_history.pop(0)
    save_recent_history(recent_history)

    quote_id = item.get("id", 1)
    author = item.get("author", "Unknown")
    years = item.get("years", "")
    wiki = item.get("wikiTitle", author.replace(" ", "_"))
    portrait_filename = resolve_portrait_filename(quote_id=quote_id, author=author, wiki=wiki, fallback=item.get("portrait_file"))

    if lang == "it":
        quote_text = item.get("quote_it") or item.get("quote", "")
        era_text = item.get("era_it") or item.get("era", "")
    else:
        quote_text = item.get("quote", "")
        era_text = item.get("era", "")

    return {
        "id": quote_id,
        "quote": quote_text,
        "author": author,
        "years": years,
        "era": era_text,
        "category": item.get("category", "historical"),
        "role": item.get("role", ""),
        "wikiTitle": wiki,
        "portrait_file": portrait_filename,
        "preview_file": f"{quote_id}.png"
    }

PORTRAITS_MANIFEST = {"by_id": {}, "by_author": {}, "by_wiki": {}}

def load_portraits_manifest():
    global PORTRAITS_MANIFEST
    if PORTRAITS_MANIFEST_PATH.exists():
        try:
            with open(PORTRAITS_MANIFEST_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    PORTRAITS_MANIFEST = {
                        "by_id": data.get("by_id", {}),
                        "by_author": data.get("by_author", {}),
                        "by_wiki": data.get("by_wiki", {}),
                    }
        except Exception as e:
            print(f"[WARN] Failed to load portrait manifest {PORTRAITS_MANIFEST_PATH}: {e}")
    return PORTRAITS_MANIFEST

load_portraits_manifest()

def resolve_portrait_filename(quote_id=None, author="", wiki="", fallback=None):
    by_id = PORTRAITS_MANIFEST.get("by_id", {})
    by_wiki = PORTRAITS_MANIFEST.get("by_wiki", {})
    by_author = PORTRAITS_MANIFEST.get("by_author", {})

    if quote_id is not None and str(quote_id) in by_id:
        return by_id[str(quote_id)]
    if wiki and wiki in by_wiki:
        return by_wiki[wiki]
    if author and author in by_author:
        return by_author[author]
    if wiki:
        return f"{wiki}.png"
    if fallback:
        return fallback
    return f"{author.replace(' ', '_')}.png" if author else "Leonardo_da_Vinci.png"

def get_author_portrait(quote_entry):
    """
    Retrieves deduplicated portrait via world/misc/imgs/portraits/manifest.json ({wikiTitle}.png).
    If absent, queries Wikipedia REST API, caches canonically to disk, and returns the Image.
    """
    quote_id = quote_entry.get("id")
    author_name = quote_entry.get("author", "")
    wiki_title = quote_entry.get("wikiTitle", author_name.replace(" ", "_"))
    portrait_filename = resolve_portrait_filename(
        quote_id=quote_id,
        author=author_name,
        wiki=wiki_title,
        fallback=quote_entry.get("portrait_file")
    )

    cached_file = PORTRAITS_CACHE / portrait_filename
    if cached_file.exists():
        try:
            return Image.open(cached_file).convert("RGB")
        except Exception as e:
            print(f"[WARN] Failed to read cached portrait {cached_file}: {e}")

    # Fallback canonical filename {wikiTitle}.png
    canonical_file = PORTRAITS_CACHE / f"{wiki_title}.png"
    if canonical_file.exists():
        try:
            return Image.open(canonical_file).convert("RGB")
        except Exception as e:
            print(f"[WARN] Failed to read cached portrait {canonical_file}: {e}")

    # Not cached: fetch online from Wikipedia REST API and store canonically as {wikiTitle}.png
    img_url = None
    ua_headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    }

    try:
        wiki_api = f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(wiki_title)}"
        req = urllib.request.Request(wiki_api, headers=ua_headers)
        with urllib.request.urlopen(req, timeout=4) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if "thumbnail" in data and "source" in data["thumbnail"]:
                img_url = data["thumbnail"]["source"]
    except Exception:
        pass

    if img_url:
        try:
            req = urllib.request.Request(img_url, headers=ua_headers)
            with urllib.request.urlopen(req, timeout=5) as resp:
                img_data = resp.read()
                img = Image.open(BytesIO(img_data)).convert("RGB")
                # Save canonically as {wikiTitle}.png (never duplicate per quote ID)
                img.save(canonical_file)
                print(f"[CACHE] Saved canonical portrait to {canonical_file.name}")
                return img
        except Exception as e:
            print(f"[WARN] Could not download portrait ({img_url}): {e}")

    return None

# -----------------------------------------------------------------------------
# 240x240 Circular Renderer (Pillow) with 4x Antialiasing
# -----------------------------------------------------------------------------
def get_font(size, bold=False, italic=False, serif=False):
    """Cross-platform TrueType font resolver (Windows, Linux, macOS)."""
    win_fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    if serif:
        candidates = [
            # Linux (DejaVu / Liberation)
            Path("/usr/share/fonts/truetype/dejavu") / ("DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf"),
            Path("/usr/share/fonts/TTF") / ("DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf"),
            Path("/usr/share/fonts/truetype/liberation") / ("LiberationSerif-Bold.ttf" if bold else "LiberationSerif-Regular.ttf"),
            # Windows
            win_fonts / ("georgiab.ttf" if bold else "georgia.ttf"),
            win_fonts / ("timesbd.ttf" if bold else "times.ttf"),
            # macOS
            Path("/System/Library/Fonts/Supplemental") / ("Georgia Bold.ttf" if bold else "Georgia.ttf"),
            Path("/Library/Fonts") / ("Georgia Bold.ttf" if bold else "Georgia.ttf"),
        ]
    elif bold:
        candidates = [
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
            Path("/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"),
            Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
            win_fonts / "segoeuib.ttf",
            win_fonts / "arialbd.ttf",
            win_fonts / "calibrib.ttf",
            Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
            Path("/Library/Fonts/Arial Bold.ttf"),
        ]
    elif italic:
        candidates = [
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"),
            Path("/usr/share/fonts/TTF/DejaVuSerif-Italic.ttf"),
            Path("/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"),
            win_fonts / "georgiai.ttf",
            win_fonts / "timesi.ttf",
            win_fonts / "ariali.ttf",
            Path("/System/Library/Fonts/Supplemental/Georgia Italic.ttf"),
            Path("/Library/Fonts/Georgia Italic.ttf"),
        ]
    else:
        candidates = [
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
            Path("/usr/share/fonts/TTF/DejaVuSans.ttf"),
            Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
            win_fonts / "segoeui.ttf",
            win_fonts / "arial.ttf",
            win_fonts / "calibri.ttf",
            Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
            Path("/Library/Fonts/Arial.ttf"),
        ]

    for font_path in candidates:
        if font_path.is_file():
            try:
                return ImageFont.truetype(str(font_path), size)
            except Exception:
                continue

    # Pillow 10+ supports sized default font fallback
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()

def render_circular_screen(quote_text, author_name, portrait_img, lang="it", bg_img=None, damask_img=None, damask_opacity=0.09):
    # 4x Supersampling for ultra-smooth antialiased circles, borders, and typography
    scale = 4
    w, h = 240 * scale, 240 * scale
    cx, cy = 120 * scale, 120 * scale

    # High-resolution canvas with dark background
    im = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    circle_mask = Image.new("L", (w, h), 0)
    cmask_draw = ImageDraw.Draw(circle_mask)
    cmask_draw.ellipse([(2 * scale, 2 * scale), ((240 - 2) * scale, (240 - 2) * scale)], fill=255)

    if bg_img:
        bg_scaled = bg_img.resize((w, h), Image.Resampling.LANCZOS).convert("RGBA")
    else:
        bg_scaled = Image.new("RGBA", (w, h), (10, 14, 24, 255))

    # Overlay authentic tiled damask pattern on top of radial gradient
    if damask_img is not None and damask_opacity > 0:
        damask_layer = damask_img.convert("RGBA")
        if damask_layer.size != (w, h):
            damask_layer = damask_layer.resize((w, h), Image.Resampling.LANCZOS)
        r_ch, g_ch, b_ch, a_ch = damask_layer.split()
        alpha_scale = max(0.0, min(1.0, float(damask_opacity)))
        a_ch = a_ch.point(lambda p: int(p * alpha_scale))
        damask_layer = Image.merge("RGBA", (r_ch, g_ch, b_ch, a_ch))
        bg_scaled = Image.alpha_composite(bg_scaled, damask_layer)

    im.paste(bg_scaled, (0, 0), circle_mask)

    draw = ImageDraw.Draw(im)

    # 1. Antialiased Outer Accent Rings (Gold outer + White inner rim)
    draw.ellipse([
        (2 * scale, 2 * scale),
        ((240 - 2) * scale, (240 - 2) * scale)
    ], outline=(245, 176, 65, 255), width=int(1.8 * scale))

    draw.ellipse([
        (5 * scale, 5 * scale),
        ((240 - 5) * scale, (240 - 5) * scale)
    ], outline=(255, 255, 255, 140), width=int(1.0 * scale))

    # 2. Enlarged Author Portrait Vignette (Radius 42px, Diameter 84px, moved +2px down to Y=56)
    portrait_cx = cx
    portrait_cy = int(56 * scale)
    portrait_r = int(42 * scale)

    if portrait_img:
        pw, ph = portrait_img.size
        min_dim = min(pw, ph)
        left = (pw - min_dim) // 2
        top = (ph - min_dim) // 2
        cropped = portrait_img.crop((left, top, left + min_dim, top + min_dim))
        resized = cropped.resize((portrait_r * 2, portrait_r * 2), Image.Resampling.LANCZOS)

        # Smooth antialiased circular mask
        mask = Image.new("L", (portrait_r * 2, portrait_r * 2), 0)
        mask_draw = ImageDraw.Draw(mask)
        mask_draw.ellipse([(0, 0), (portrait_r * 2 - 1, portrait_r * 2 - 1)], fill=255)

        im.paste(resized, (portrait_cx - portrait_r, portrait_cy - portrait_r), mask)
    else:
        # Monogram circle
        draw.ellipse([
            (portrait_cx - portrait_r, portrait_cy - portrait_r),
            (portrait_cx + portrait_r, portrait_cy + portrait_r)
        ], fill=(44, 62, 80, 255))
        initial = author_name.strip()[:1].upper() or "Q"
        mono_font = get_playfair_font(30 * scale, bold=True, italic=False)
        draw.text((portrait_cx, portrait_cy), initial, fill=(255, 255, 255, 255), font=mono_font, anchor="mm")

    # Antialiased border ring around author portrait (Dual-layer Gold + White rim)
    draw.ellipse([
        (portrait_cx - portrait_r - int(2 * scale), portrait_cy - portrait_r - int(2 * scale)),
        (portrait_cx + portrait_r + int(2 * scale), portrait_cy + portrait_r + int(2 * scale))
    ], outline=(245, 176, 65, 255), width=int(2.2 * scale))

    draw.ellipse([
        (portrait_cx - portrait_r - int(4 * scale), portrait_cy - portrait_r - int(4 * scale)),
        (portrait_cx + portrait_r + int(4 * scale), portrait_cy + portrait_r + int(4 * scale))
    ], outline=(255, 255, 255, 120), width=int(1.0 * scale))

    # 3. Author Name (+5px spacing below portrait, Y=111) - White Playfair Display Bold
    name_font = get_playfair_font(int(12.5 * scale), bold=True, italic=False)
    draw.text((cx, int(111 * scale)), author_name, fill=(255, 255, 255, 255), font=name_font, anchor="mm")
    # Crisp 1px white divider line is drawn after 240x240 downsampling below to avoid Lanczos thickening

    # 4. Multi-line Word-Wrapped Quote (Enlarged for high readability on 1.28" display)
    max_safe_width = int(158 * scale)
    q_len = len(quote_text)
    if q_len <= 60:
        base_fs = 14.0
    elif q_len <= 95:
        base_fs = 13.0
    elif q_len <= 130:
        base_fs = 12.0
    else:
        base_fs = 11.0

    lines = []
    chosen_fs = base_fs
    quote_font = None
    for fs_step in [base_fs, base_fs - 0.5, base_fs - 1.0, 10.5]:
        fs_scaled = int(fs_step * scale)
        quote_font = get_playfair_font(fs_scaled, bold=False, italic=True)
        words = quote_text.split(" ")
        lines = []
        current_line = ""
        for word in words:
            test_line = f"{current_line} {word}".strip()
            bbox = draw.textbbox((0, 0), test_line, font=quote_font)
            if (bbox[2] - bbox[0]) > max_safe_width and current_line:
                lines.append(current_line)
                current_line = word
            else:
                current_line = test_line
        if current_line:
            lines.append(current_line)
        if len(lines) <= 5:
            chosen_fs = fs_step
            break

    if len(lines) > 5:
        lines = lines[:5]
        lines[-1] += "..."

    line_height = int((chosen_fs + 3.5) * scale)
    total_text_height = len(lines) * line_height
    start_y = int(123 * scale) + (int(80 * scale) - total_text_height) // 2

    # Tripled-size English double quotes in Playfair font (logo orange #ff6600, graphical watermark behind text)
    # Optical vertical center of Playfair Display “ and ” sits ~8px above anchor='mm' (ink spans [-15px, -1.5px]).
    # - Single-row quote: left & right quotes share the EXACT same Y (optically centered on the line).
    # - Multi-row quote: opening quote frames top-left of first line, closing quote frames bottom-right of last line.
    # - X placement: snug beside first char of first row & last char of last row with spacing, strictly clamped to [minX, maxX].
    qmark_font = get_playfair_font(int(48 * scale))
    r_ring = 115 * scale
    glyph_half_w = 9.25 * scale
    ring_margin = 5.0 * scale
    text_gap = 5.5 * scale

    if len(lines) == 1:
        y_open = start_y + int(8.0 * scale)
        y_close = y_open
    else:
        y_open = start_y + int(5.5 * scale)
        y_close = start_y + ((len(lines) - 1) * line_height) + int(10.5 * scale)

    # Measure exact widths of first and last rendered quote lines
    first_bbox = draw.textbbox((0, 0), lines[0], font=quote_font) if lines else (0, 0, 0, 0)
    last_bbox = draw.textbbox((0, 0), lines[-1], font=quote_font) if lines else (0, 0, 0, 0)
    first_line_w = first_bbox[2] - first_bbox[0]
    last_line_w = last_bbox[2] - last_bbox[0]

    # Compute circular ring compliance bounds [min_open_x, max_close_x] across glyph ink span [-15px, -1.5px]
    dy_open = max(abs((y_open - 15.0 * scale) - cy), abs((y_open - 1.5 * scale) - cy))
    x_ring_left = cx - math.sqrt(max(0.0, r_ring**2 - dy_open**2))
    min_open_x = x_ring_left + ring_margin + glyph_half_w
    desired_open_x = (cx - first_line_w / 2.0) - text_gap - glyph_half_w
    x_open_center = max(min_open_x, desired_open_x)

    dy_close = max(abs((y_close - 15.0 * scale) - cy), abs((y_close - 1.5 * scale) - cy))
    x_ring_right = cx + math.sqrt(max(0.0, r_ring**2 - dy_close**2))
    max_close_x = x_ring_right - ring_margin - glyph_half_w
    desired_close_x = (cx + last_line_w / 2.0) + text_gap + glyph_half_w
    x_close_center = min(max_close_x, desired_close_x)

    draw.text((x_open_center, y_open), "“", fill=(255, 102, 0, 215), font=qmark_font, anchor="mm")
    draw.text((x_close_center, y_close), "”", fill=(255, 102, 0, 215), font=qmark_font, anchor="mm")

    # Draw Quote Lines on top (overlapping quotes)
    for idx, line in enumerate(lines):
        y = start_y + (idx * line_height)
        draw.text((cx, y), line, fill=(240, 246, 252, 255), font=quote_font, anchor="mm")

    # Downsample from 960x960 to target 240x240 using high-quality Lanczos resampling
    # Note: Bottom logo badge is NOT rendered on server; it is overlaid on-device from MCU Flash memory
    final_im = im.resize((240, 240), Image.Resampling.LANCZOS).convert("RGB")
    # Crisp 1px 50%-opacity white divider under author name (half length: 56px centered x=92..147, y=120)
    final_draw = ImageDraw.Draw(final_im, "RGBA")
    final_draw.line([(92, 120), (147, 120)], fill=(255, 255, 255, 128), width=1)
    return final_im

BAYER8_PATTERN = [
    [ 0, 32,  8, 40,  2, 34, 10, 42],
    [48, 16, 56, 24, 50, 18, 58, 26],
    [12, 44,  4, 36, 14, 46,  6, 38],
    [60, 28, 52, 20, 62, 30, 54, 22],
    [ 3, 35, 11, 43,  1, 33,  9, 41],
    [51, 19, 59, 27, 49, 17, 57, 25],
    [15, 47,  7, 39, 13, 45,  5, 37],
    [63, 31, 55, 23, 61, 29, 53, 21]
]

def image_to_rgb565(im):
    """Converts 240x240 RGB image to RGB565 bytearray with spatial dithering for GC9A01."""
    w, h = im.size
    pixels = im.load()
    raw = bytearray(w * h * 2)
    idx = 0
    step_rb = 255.0 / 31.0
    step_g = 255.0 / 63.0

    for y in range(h):
        row_bayer = BAYER8_PATTERN[y & 7]
        for x in range(w):
            dither = (row_bayer[x & 7] / 64.0) - 0.5
            r, g, b = pixels[x, y]

            # Dithered quantization to 5-6-5 bits to eliminate banding
            r5 = min(max(int(round((r + dither * step_rb) / step_rb)), 0), 31)
            g6 = min(max(int(round((g + dither * step_g) / step_g)), 0), 63)
            b5 = min(max(int(round((b + dither * step_rb) / step_rb)), 0), 31)

            val = (r5 << 11) | (g6 << 5) | b5
            raw[idx] = (val >> 8) & 0xFF
            raw[idx + 1] = val & 0xFF
            idx += 2
    return raw

# -----------------------------------------------------------------------------
# Serial Streamer with ACK Handshake
# -----------------------------------------------------------------------------
def stream_to_nano(ser, rgb565_data, block_size=240, max_retries=3):
    total_bytes = len(rgb565_data)
    total_blocks = total_bytes // block_size

    # Flush buffers
    ser.reset_input_buffer()
    ser.reset_output_buffer()

    print(f"\n[INFO] Starting transfer: {total_blocks} blocks ({block_size} bytes/block)...")
    ser.write(b"\nSTART\n")
    ser.flush()

    # Await ACK:START with retry
    start_time = time.time()
    ack_start = False
    while time.time() - start_time < 3.5:
        if ser.in_waiting:
            line = ser.readline().decode("utf-8", errors="ignore").strip()
            if line == "ACK:START":
                ack_start = True
                break
            elif "READY" in line:
                ser.write(b"START\n")
        time.sleep(0.02)

    if not ack_start:
        print("[ERROR] Timeout waiting for ACK:START from Nano.")
        return False

    transfer_start = time.time()
    for block_idx in range(total_blocks):
        offset = block_idx * block_size
        payload = rgb565_data[offset:offset + block_size]
        checksum = sum(payload) & 0xFF

        # Packet: [0xAA, 0x55, idxH, idxL, lenH, lenL, payload, checksum]
        packet = bytearray()
        packet.append(0xAA)
        packet.append(0x55)
        packet.append((block_idx >> 8) & 0xFF)
        packet.append(block_idx & 0xFF)
        packet.append((block_size >> 8) & 0xFF)
        packet.append(block_size & 0xFF)
        packet.extend(payload)
        packet.append(checksum)

        ack_received = False
        retries = max_retries
        while retries > 0 and not ack_received:
            ser.write(packet)
            block_wait = time.time()
            while time.time() - block_wait < 1.5:
                if ser.in_waiting:
                    resp = ser.readline().decode("utf-8", errors="ignore").strip()
                    if resp == f"ACK:{block_idx}":
                        ack_received = True
                        break
                    elif resp == f"NACK:{block_idx}":
                        break
            if not ack_received:
                retries -= 1
                if retries == 0:
                    print(f"\n[ERROR] Failed block {block_idx} after retries.")
                    return False

        # Progress bar
        percent = int(((block_idx + 1) / total_blocks) * 100)
        elapsed = time.time() - transfer_start
        kbps = ((block_idx + 1) * block_size / 1024) / max(elapsed, 0.001)
        bar_len = 25
        filled = int(bar_len * (block_idx + 1) // total_blocks)
        bar = "█" * filled + "░" * (bar_len - filled)
        sys.stdout.write(f"\r[{bar}] {percent}% | Block {block_idx + 1}/{total_blocks} | {kbps:.1f} KB/s ")
        sys.stdout.flush()

    total_time = time.time() - transfer_start
    print(f"\n[SUCCESS] Transferred 240x240 screen in {total_time:.2f}s!")
    return True

SUPPORTED_BAUD_RATES = (115200, 250000, 500000)

def _probe_pong(ser, wait_ready=False):
    ser.reset_input_buffer()
    ser.write(b"\nPING\n")
    ser.flush()
    t0 = time.time()
    while time.time() - t0 < (0.6 if not wait_ready else 2.2):
        line = ser.readline().decode("utf-8", errors="ignore").strip()
        if line == "PONG":
            return True
        if "READY" in line and wait_ready:
            ser.reset_input_buffer()
            ser.write(b"PING\n")
            ser.flush()
            if ser.readline().decode("utf-8", errors="ignore").strip() == "PONG":
                return True
    return False

def open_serial_connection(port, baud, timeout=2.0):
    """
    Opens serial connection with dsrdtr=True and cleared HUPCL to prevent spurious DTR resets.
    Supports dynamic baud negotiation (115200 / 250000 / 500000) via BAUD:<rate>.
    """
    target_baud = 250000 if baud == 230400 else (baud if baud in SUPPORTED_BAUD_RATES else 115200)
    if baud == 230400:
        print("[SERIAL] Note: 230400 has -3.5% clock error on 16 MHz ATmega328P; using 250000 (0.0% error).")

    ser = serial.Serial()
    ser.port = str(port)
    ser.baudrate = target_baud
    ser.timeout = 0.35
    ser.dsrdtr = True
    ser.rtscts = False
    ser.open()

    if os.name == "posix":
        try:
            import termios
            attrs = termios.tcgetattr(ser.fd)
            attrs[2] &= ~termios.HUPCL  # Clear HUPCL to prevent DTR drop on close
            termios.tcsetattr(ser.fd, termios.TCSANOW, attrs)
        except Exception:
            pass

    # Step 1: Check if Nano is already responding at target_baud (hot connection or freshly booted)
    if _probe_pong(ser, wait_ready=False) or _probe_pong(ser, wait_ready=True):
        print(f"[SERIAL] Connected & verified with Nano at {target_baud} baud (PONG confirmed).")
        ser.timeout = timeout
        return ser

    # Step 2: Auto-detect active Nano baud rate and dynamically negotiate switch to target_baud
    fallback_bauds = [b for b in SUPPORTED_BAUD_RATES if b != target_baud]
    print(f"[SERIAL] No PONG at {target_baud} baud — probing {fallback_bauds} to negotiate speed...")
    for probe_baud in fallback_bauds:
        ser.baudrate = probe_baud
        time.sleep(0.05)
        if _probe_pong(ser, wait_ready=False):
            print(f"[SERIAL] Detected Nano at {probe_baud} baud — negotiating switch to {target_baud} baud...")
            ser.reset_input_buffer()
            ser.write(f"\nBAUD:{target_baud}\n".encode("ascii"))
            ser.flush()
            acked = False
            t0 = time.time()
            while time.time() - t0 < 1.0:
                line = ser.readline().decode("utf-8", errors="ignore").strip()
                if line == f"ACK:BAUD:{target_baud}":
                    acked = True
                    break
            if acked:
                time.sleep(0.05)
                ser.baudrate = target_baud
                time.sleep(0.05)
                if _probe_pong(ser, wait_ready=True):
                    print(f"[SERIAL] High-speed link active at {target_baud} baud (PONG confirmed)!")
                    ser.timeout = timeout
                    return ser
            else:
                print(f"[SERIAL] Firmware did not ACK BAUD:{target_baud}; staying at {probe_baud} baud.")
                ser.timeout = timeout
                return ser

    ser.baudrate = target_baud
    print(f"[SERIAL] Connected at {target_baud} baud (waiting for events).")
    ser.timeout = timeout
    return ser

# Known Arduino Nano / USB-UART adapter USB Vendor IDs
ARDUINO_USB_VIDS = {
    0x1A86,  # QinHeng CH340 / CH341
    0x0403,  # FTDI FT232R
    0x2341,  # Arduino LLC
    0x2A03,  # Arduino.org
    0x10C4,  # Silicon Labs CP210x
}


def detect_serial_port(configured_port, auto_detect=True):
    """
    Resolves the serial port cross-platform (Windows COMx, Linux /dev/ttyUSBx, macOS /dev/cu.*).
    Uses configured_port if present; otherwise scans serial.tools.list_ports when auto_detect=True.
    """
    ports = list(serial.tools.list_ports.comports())

    # Check if configured_port already exists on this OS
    if configured_port:
        if os.name == "nt":
            for p in ports:
                if p.device.upper() == configured_port.upper():
                    return p.device, False
        else:
            if os.path.exists(configured_port):
                return configured_port, False

    if not auto_detect:
        return configured_port, False

    if not ports:
        return configured_port, False

    # Score candidate ports (prefer CH340 / FTDI / Arduino USB-UART devices)
    scored = []
    for p in ports:
        score = 0
        desc = f"{p.description or ''} {p.manufacturer or ''} {p.hwid or ''}".lower()
        if p.vid in ARDUINO_USB_VIDS:
            score += 100
        for kw in ("ch340", "ch341", "ftdi", "arduino", "usb-serial", "usb serial", "cp210"):
            if kw in desc:
                score += 50
                break
        if os.name == "nt":
            if p.device.upper().startswith("COM") and "bluetooth" not in desc:
                score += 10
        else:
            if any(tok in p.device for tok in ("ttyUSB", "ttyACM", "cu.usb", "cu.wchusb")):
                score += 10
        scored.append((score, p))

    scored.sort(key=lambda item: item[0], reverse=True)
    best_score, best_port = scored[0]
    if best_score > 0:
        return best_port.device, True

    return configured_port, False


try:
    import termios as _termios
    SERIAL_DISCONNECT_ERRORS = (serial.SerialException, OSError, ValueError, TypeError, _termios.error)
except ImportError:
    SERIAL_DISCONNECT_ERRORS = (serial.SerialException, OSError, ValueError, TypeError)


def _safe_close_serial(ser):
    """Closes a pyserial handle without raising if the USB device was already unplugged."""
    if ser is None:
        return
    try:
        if getattr(ser, "is_open", False):
            ser.close()
    except Exception:
        pass


def _wait_or_key_exit(seconds=3.0):
    """
    Waits up to `seconds` while watching for ANY single keypress on interactive terminals
    (cross-platform: Windows msvcrt, POSIX termios+select).
    Returns True if a key was pressed (caller should exit), False if timeout elapsed.
    Falls back to plain time.sleep() when running non-interactively (e.g. systemd / pipe).
    """
    deadline = time.time() + seconds
    try:
        is_tty = bool(sys.stdin and sys.stdin.isatty())
    except Exception:
        is_tty = False

    if not is_tty:
        time.sleep(seconds)
        return False

    if os.name == "nt":
        import msvcrt
        while time.time() < deadline:
            if msvcrt.kbhit():
                try:
                    msvcrt.getch()
                except Exception:
                    pass
                return True
            time.sleep(0.05)
        return False

    # POSIX (Linux / macOS): cbreak mode detects any single key immediately without Enter
    import select
    import tty
    fd = sys.stdin.fileno()
    old_attrs = _termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        while True:
            remaining = deadline - time.time()
            if remaining <= 0:
                return False
            rlist, _, _ = select.select([fd], [], [], min(0.05, remaining))
            if rlist:
                try:
                    os.read(fd, 1)
                except Exception:
                    pass
                return True
    finally:
        try:
            _termios.tcsetattr(fd, _termios.TCSADRAIN, old_attrs)
        except Exception:
            pass


def reboot_nano_display(ser, ack_timeout=1.5, ready_timeout=4.5):
    """
    Sends REBOOT to the Arduino Nano so the firmware performs a full hardware
    GC9A01 re-initialization (display.begin() + drawBootSplash()) before any
    pixel stream is sent, preventing a black screen on connect/reconnect.
    """
    print("[SERIAL] Sending REBOOT to re-initialize GC9A01 display before streaming...")
    ser.reset_input_buffer()
    ser.reset_output_buffer()
    ser.write(b"\nREBOOT\n")
    ser.flush()

    ack_seen = False
    ready_seen = False
    t0 = time.time()
    prev_timeout = ser.timeout
    ser.timeout = 0.2
    try:
        while True:
            elapsed = time.time() - t0
            if not ack_seen and elapsed >= ack_timeout:
                print("[WARN] No ACK:REBOOT received (older firmware?); continuing...")
                break
            if elapsed >= ready_timeout:
                print("[WARN] Timed out waiting for NANO_QOTD:READY after REBOOT; continuing...")
                break
            line = ser.readline().decode("utf-8", errors="ignore").strip()
            if not line:
                continue
            if line == "ACK:REBOOT":
                ack_seen = True
                print("[NANO] ACK:REBOOT received — hardware GC9A01 re-initializing...")
            elif line == "QOTD:REQ_CURRENT":
                ack_seen = True
            elif line == "NANO_QOTD:READY":
                ready_seen = True
                print("[NANO] Display initialized & READY!")
                break
    finally:
        try:
            ser.timeout = prev_timeout
        except SERIAL_DISCONNECT_ERRORS:
            pass

    time.sleep(0.05)
    try:
        ser.reset_input_buffer()
    except SERIAL_DISCONNECT_ERRORS:
        pass
    return ready_seen or ack_seen


def get_port_hardware_info(port_device):
    """Returns a human-readable USB adapter description + VID:PID for a serial device if available."""
    try:
        for p in serial.tools.list_ports.comports():
            if (os.name == "nt" and p.device.upper() == str(port_device).upper()) or p.device == port_device:
                vid_pid = f" [{p.vid:04X}:{p.pid:04X}]" if (p.vid is not None and p.pid is not None) else ""
                desc = p.description or p.manufacturer or ""
                if desc and desc.lower() != "n/a":
                    return f"{desc}{vid_pid}"
                return vid_pid.strip()
    except Exception:
        pass
    return ""


def print_connection_feedback(
    *,
    config_path,
    port,
    detected,
    requested_baud,
    active_baud,
    timeout_sec,
    reboot_ok,
    lang,
    source_parts,
    mode_label,
    pool_count,
    damask_mode,
    damask_opacity,
    display_w,
    display_h,
    block_size,
    refresh_interval,
    interval_min,
    no_repeat_window,
    fetch_on_startup,
    button_enabled,
    dry_run=False,
):
    hw_info = get_port_hardware_info(port) if not dry_run else "Simulated (dry-run)"
    hw_suffix = f" — {hw_info}" if hw_info else ""
    port_mode = "auto-detected" if detected else "configured"
    baud_note = f"{active_baud} baud"
    if active_baud != requested_baud:
        baud_note += f" (requested {requested_baud}, fallback active)"
    reboot_str = "Hardware re-initialized (ACK + READY)" if reboot_ok else ("Skipped (dry-run)" if dry_run else "Sent (no ACK — legacy firmware)")
    damask_labels = {
        "always": f"Always ({int(round(damask_opacity * 100))}% opacity, 12 overlays)",
        "randomly": f"Randomly 50/50 ({int(round(damask_opacity * 100))}% opacity, 12 overlays)",
        "never": "Never (plain radial gradients)",
    }
    timer_str = (
        f"Every {interval_min} min ({interval_min / 60:.1f}h) • No-repeat: {no_repeat_window} shots"
        if refresh_interval > 0
        else f"Disabled • No-repeat: {no_repeat_window} shots"
    )

    print("\n" + "=" * 68)
    print(f"✅ {'DRY-RUN' if dry_run else 'CONNECTED'} — ACTIVE HEADLESS CONFIGURATION")
    print("=" * 68)
    print(f"   Config File : {config_path}")
    print(f"   Serial Port : {port} ({port_mode}){hw_suffix}")
    print(f"   Serial Link : {baud_note} • Timeout: {timeout_sec}s")
    print(f"   Display     : {display_w}x{display_h} RGB565 ({block_size}B/block) • Reboot: {reboot_str}")
    print(f"   Damask Tile : {damask_labels.get(damask_mode, damask_mode)}")
    print(f"   Language    : {lang.upper()} ({'Italiano' if lang == 'it' else 'English'})")
    print(f"   Quote Pool  : {' + '.join(source_parts) or 'All'}")
    print(f"   Selection   : {mode_label} ({pool_count} quotes)")
    print(f"   Timer       : {timer_str}")
    print(f"   Triggers    : Startup={'ON' if fetch_on_startup else 'OFF'} • Hardware Button (D2)={'ON' if button_enabled else 'OFF'}")
    print("=" * 68 + "\n")


# -----------------------------------------------------------------------------
# Main Loop & Button Handler
# -----------------------------------------------------------------------------
def run_headless_bridge(config, args):
    explicit_port = bool(args.port)
    configured_port = args.port or config["serial"]["port"]
    auto_detect = (not explicit_port) and bool(config["serial"].get("auto_detect", True))
    port, was_auto = detect_serial_port(configured_port, auto_detect=auto_detect)
    baud = args.baud or config["serial"]["baud_rate"]
    block_size = config["display"]["block_size"]
    lang = args.lang or config.get("behavior", {}).get("language") or config.get("quote_source", {}).get("language", "it")

    timer_cfg = config.get("timer", {})
    timer_enabled = timer_cfg.get("enabled", True)
    interval_min = timer_cfg.get("interval_minutes", config.get("behavior", {}).get("auto_refresh_minutes", 60))
    no_repeat_window = timer_cfg.get("no_repeat_window", 20)
    refresh_interval = interval_min * 60 if (timer_enabled and interval_min > 0) else 0

    quote_source = dict(config.get("quote_source", {}))
    reload_quote_databases(quote_source)
    src_arg = getattr(args, "source", None)
    if src_arg == "historical":
        quote_source.update({"include_historical": True, "include_cinema": False, "include_music_art": False, "include_music_mainstream": False, "include_literature": False})
    elif src_arg == "cinema":
        quote_source.update({"include_historical": False, "include_cinema": True, "include_music_art": False, "include_music_mainstream": False, "include_literature": False})
    elif src_arg == "music_art":
        quote_source.update({"include_historical": False, "include_cinema": False, "include_music_art": True, "include_music_mainstream": False, "include_literature": False})
    elif src_arg == "music_mainstream":
        quote_source.update({"include_historical": False, "include_cinema": False, "include_music_art": False, "include_music_mainstream": True, "include_literature": False})
    elif src_arg == "literature":
        quote_source.update({"include_historical": False, "include_cinema": False, "include_music_art": False, "include_music_mainstream": False, "include_literature": True})
    elif src_arg == "all":
        quote_source.update({"include_historical": True, "include_cinema": True, "include_music_art": True, "include_music_mainstream": True, "include_literature": True, "overall_random": True})

    active_pool, _, flags = get_active_quote_pool(quote_source)
    source_parts = []
    if flags["historical"]:
        source_parts.append(f"📚 Historical ({len(HISTORICAL_QUOTES)})")
    if flags["cinema"]:
        source_parts.append(f"🎬 Cinema ({len(CINEMA_QUOTES)})")
    if flags["music_art"]:
        source_parts.append(f"🎼 Art/Jazz Music ({len(MUSIC_ART_QUOTES)})")
    if flags["music_mainstream"]:
        source_parts.append(f"🎸 Mainstream ({len(MUSIC_MAINSTREAM_QUOTES)})")
    if flags["literature"]:
        source_parts.append(f"✒️ Literature ({len(LITERATURE_QUOTES)})")
    mode_label = "Overall Random" if flags["overall_random"] else "Balanced Category"

    print("=" * 60)
    print("📜 Nano QOTD Headless Bridge Active")
    port_note = " (auto-detected)" if was_auto else (" (auto-detect enabled)" if auto_detect else "")
    print(f"   Target Port: {port}{port_note} @ {baud} baud")
    print(f"   Language: {lang.upper()} ({'Italiano' if lang == 'it' else 'English'})")
    print(f"   Sources: {' + '.join(source_parts) or 'All'} • {mode_label} ({len(active_pool)} quotes)")
    display_cfg = config.get("display", {})
    cli_mode = getattr(args, "damask_mode", None)
    if cli_mode in ("always", "randomly", "never"):
        damask_mode = cli_mode
    elif isinstance(display_cfg.get("damask_mode"), str) and display_cfg["damask_mode"] in ("always", "randomly", "never"):
        damask_mode = display_cfg["damask_mode"]
    elif isinstance(display_cfg.get("damask_overlay"), bool):
        damask_mode = "always" if display_cfg["damask_overlay"] else "never"
    else:
        damask_mode = "always"

    damask_banner_labels = {
        "always": "🏛️  Always (12 historic overlays)",
        "randomly": "🎲 Randomly (50/50 damask or plain gradient)",
        "never": "🎨 Never (plain radial gradients)",
    }
    print(f"   Damask: {damask_banner_labels[damask_mode]}")
    if refresh_interval > 0:
        print(f"   Timer: ⏱️  Every {interval_min} min ({interval_min / 60:.1f}h random) • No-repeat: {no_repeat_window} shots")
    else:
        print("   Timer: ⏸️  Disabled")
    print("=" * 60)

    cat_icons = {
        "historical": "📚",
        "cinema": "🎬",
        "music_art": "🎼",
        "music_mainstream": "🎸",
        "literature": "✒️",
    }

    last_rendered_rgb = None

    def do_fetch_and_stream(ser):
        nonlocal last_rendered_rgb
        print(f"\n[EVENT] Fetching Quote of the Day [{lang.upper()}]...")
        entry = fetch_quote(lang=lang, specific_id=args.quote_id, no_repeat_window=no_repeat_window, quote_source=quote_source)
        cat_icon = cat_icons.get(entry.get("category"), "📚")
        info_str = f" ({entry['years']}, {entry['era']})" if entry['years'] else ""
        print(f"[QUOTE #{entry['id']} {cat_icon}] \"{entry['quote']}\" — {entry['author']}{info_str}")

        portrait = get_author_portrait(entry)
        bg_img, bg_name = get_random_background()
        damask_opacity = float(display_cfg.get("damask_opacity", 0.09))
        if damask_mode == "always":
            use_damask = True
        elif damask_mode == "never":
            use_damask = False
        else:
            use_damask = random.random() < 0.5
        damask_img, damask_name = get_random_damask() if use_damask else (None, None)
        if bg_name and damask_name:
            print(f"[BG] Applied random background: {bg_name} + {damask_name} (mode={damask_mode})")
        elif bg_name:
            print(f"[BG] Applied random background: {bg_name} (plain gradient, mode={damask_mode})")

        im = render_circular_screen(
            entry['quote'], entry['author'], portrait,
            lang=lang, bg_img=bg_img, damask_img=damask_img, damask_opacity=damask_opacity
        )

        # Cache previews: both by reference ID/language and default preview.png (overwriting previous rendering)
        preview_id_path = PREVIEWS_CACHE / f"{entry['id']}_{lang}.png"
        preview_default_path = PREVIEWS_CACHE / "preview.png"
        im.save(preview_id_path)
        im.save(preview_default_path)
        print(f"[CACHE] Overwrote preview at {preview_id_path.name} & preview.png")

        if args.save_preview:
            im.save(args.save_preview)
            print(f"[PREVIEW] Saved rendered image to {args.save_preview}")

        if ser:
            rgb_data = image_to_rgb565(im)
            last_rendered_rgb = rgb_data
            stream_to_nano(ser, rgb_data, block_size=block_size)

    damask_opacity_cfg = float(display_cfg.get("damask_opacity", 0.09))
    display_w = int(display_cfg.get("width", 240))
    display_h = int(display_cfg.get("height", 240))
    fetch_on_startup = bool(config["behavior"].get("fetch_on_startup", False)) and not args.no_startup
    button_enabled = bool(config["behavior"].get("button_trigger_enabled", True))
    timeout_sec = config["serial"]["timeout_seconds"]

    if args.dry_run:
        print_connection_feedback(
            config_path=args.config,
            port=port,
            detected=was_auto,
            requested_baud=baud,
            active_baud=baud,
            timeout_sec=timeout_sec,
            reboot_ok=False,
            lang=lang,
            source_parts=source_parts,
            mode_label=mode_label,
            pool_count=len(active_pool),
            damask_mode=damask_mode,
            damask_opacity=damask_opacity_cfg,
            display_w=display_w,
            display_h=display_h,
            block_size=block_size,
            refresh_interval=refresh_interval,
            interval_min=interval_min,
            no_repeat_window=no_repeat_window,
            fetch_on_startup=fetch_on_startup,
            button_enabled=button_enabled,
            dry_run=True,
        )
        print("[DRY-RUN] Simulating fetch & render without serial connection...")
        do_fetch_and_stream(None)
        return

    # Serial Connection Loop (clean reconnect with zero raw tracebacks on USB unplug)
    waiting_logged = False
    while True:
        ser = None
        was_connected = False
        try:
            active_port, detected = detect_serial_port(configured_port, auto_detect=auto_detect)
            if not active_port or (os.name != "nt" and not os.path.exists(active_port)):
                if not waiting_logged:
                    print(f"[SERIAL] Waiting for Arduino Nano on {active_port or configured_port} (auto-detect={'ON' if auto_detect else 'OFF'})...")
                    print("         Press any key to exit.")
                    waiting_logged = True
                if _wait_or_key_exit(3.0):
                    print("\n[INFO] Key pressed — exiting Nano QOTD Headless Bridge.")
                    break
                continue
            if detected and active_port != port:
                print(f"[SERIAL] Auto-detected Arduino Nano on {active_port}")
            port = active_port
            waiting_logged = False
            print(f"[SERIAL] Connecting to {port}...")
            ser = open_serial_connection(port, baud, timeout=timeout_sec)
            was_connected = True

            # Always send REBOOT on connect/reconnect so GC9A01 is hardware-initialized (prevents black screen)
            reboot_ok = reboot_nano_display(ser)

            # Print full live connection & configuration feedback block
            print_connection_feedback(
                config_path=args.config,
                port=port,
                detected=detected,
                requested_baud=baud,
                active_baud=ser.baudrate,
                timeout_sec=timeout_sec,
                reboot_ok=reboot_ok,
                lang=lang,
                source_parts=source_parts,
                mode_label=mode_label,
                pool_count=len(active_pool),
                damask_mode=damask_mode,
                damask_opacity=damask_opacity_cfg,
                display_w=display_w,
                display_h=display_h,
                block_size=block_size,
                refresh_interval=refresh_interval,
                interval_min=interval_min,
                no_repeat_window=no_repeat_window,
                fetch_on_startup=fetch_on_startup,
                button_enabled=button_enabled,
                dry_run=False,
            )
            print(f"[SERIAL] Listening on {port} @ {ser.baudrate} baud for button events (BTN:PRESS)...")

            last_refresh = time.time()
            last_status_log = time.time()

            if fetch_on_startup:
                do_fetch_and_stream(ser)
                last_refresh = time.time()
                last_status_log = time.time()

            while True:
                if ser.in_waiting:
                    line = ser.readline().decode("utf-8", errors="ignore").strip()
                    if line:
                        if line == "BTN:PRESS":
                            print("\n👉 [BUTTON EVENT] Physical button pressed on Arduino Nano!")
                            do_fetch_and_stream(ser)
                            last_refresh = time.time()
                            last_status_log = time.time()
                        elif line == "QOTD:REQ_CURRENT":
                            print("\n📺 [NANO] Display re-initialized — re-streaming current QOTD...")
                            if last_rendered_rgb is not None:
                                stream_to_nano(ser, last_rendered_rgb, block_size=block_size)
                            else:
                                do_fetch_and_stream(ser)
                                last_refresh = time.time()
                                last_status_log = time.time()
                        elif line == "NANO_QOTD:READY":
                            print("[NANO] Board signaled READY.")
                        elif line == "PING":
                            ser.write(b"PONG\n")
                        else:
                            print(f"[NANO] {line}")

                # Auto-refresh timer: random quote every interval_minutes (e.g. 60 min)
                now = time.time()
                if refresh_interval > 0 and (now - last_refresh) >= refresh_interval:
                    print(f"\n⏱️  [TIMER] {interval_min}-minute interval elapsed. Auto-refreshing Quote of the Day...")
                    do_fetch_and_stream(ser)
                    last_refresh = time.time()
                    last_status_log = time.time()

                # Periodic timer countdown logging
                status_gap = 300 if interval_min <= 15 else 900
                if refresh_interval > 0 and (now - last_status_log) >= status_gap:
                    rem_min = (refresh_interval - (now - last_refresh)) / 60
                    if rem_min > 0:
                        print(f"[TIMER] ⏱️  Next automatic quote in {rem_min:.0f} minutes...")
                    last_status_log = time.time()

                time.sleep(0.02)

        except SERIAL_DISCONNECT_ERRORS as e:
            _safe_close_serial(ser)
            reason = str(e).strip() or type(e).__name__
            if was_connected:
                print(f"\n⚠️  [SERIAL] Connection lost on {port} ({reason}).")
                print("    Waiting to reconnect... Press any key to exit.")
                waiting_logged = True
            elif not waiting_logged:
                print(f"⚠️  [SERIAL] Cannot connect to {port} ({reason}).")
                print("    Retrying every 3s... Press any key to exit.")
                waiting_logged = True
            try:
                if _wait_or_key_exit(3.0):
                    print("\n[INFO] Key pressed — exiting Nano QOTD Headless Bridge.")
                    break
            except KeyboardInterrupt:
                print("\n[INFO] Exiting Nano QOTD Headless Bridge.")
                break
        except KeyboardInterrupt:
            _safe_close_serial(ser)
            print("\n[INFO] Exiting Nano QOTD Headless Bridge.")
            break
        finally:
            _safe_close_serial(ser)

# -----------------------------------------------------------------------------
# CLI Entry Point
# -----------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Nano QOTD Headless Serial Bridge")
    parser.add_argument("--config", "-c", default=str(DEFAULT_CONFIG_PATH), help="Path to config.json")
    parser.add_argument("--port", "-p", help="Serial port (e.g. /dev/ttyUSB0 or COM3)")
    parser.add_argument("--baud", "-b", type=int, help="Baud rate (default: 115200)")
    parser.add_argument("--lang", "-l", choices=["en", "it"], help="Language: 'it' (Italiano) or 'en' (English)")
    parser.add_argument("--source", "-s", choices=["all", "historical", "cinema", "music_art", "music_mainstream", "literature"], help="Override quote source pool")
    parser.add_argument("--quote-id", type=int, help="Specific quote ID (1 to 1488)")
    parser.add_argument("--no-startup", action="store_true", help="Do not fetch/stream on initial startup")
    damask_grp = parser.add_mutually_exclusive_group()
    damask_grp.add_argument("--damask-mode", choices=["always", "randomly", "never"], default=None, help="Damask tile overlay mode: always, randomly (50/50), or never")
    damask_grp.add_argument("--damask", dest="damask_mode", action="store_const", const="always", help="Shortcut for --damask-mode always")
    damask_grp.add_argument("--no-damask", dest="damask_mode", action="store_const", const="never", help="Shortcut for --damask-mode never")
    parser.add_argument("--save-preview", metavar="FILE", help="Save the rendered 240x240 image to PNG")
    parser.add_argument("--dry-run", action="store_true", help="Test fetch and image render without serial connection")
    args = parser.parse_args()

    cfg = load_config(args.config)
    try:
        run_headless_bridge(cfg, args)
    except KeyboardInterrupt:
        print("\n[INFO] Exiting Nano QOTD Headless Bridge.")

if __name__ == "__main__":
    main()
