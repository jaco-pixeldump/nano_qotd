#!/usr/bin/env python3
"""
Deduplicates and pre-caches author portraits for all Nano QOTD collections.
- Stores exactly ONE canonical portrait per unique author: {wikiTitle}.png
- Drops all redundant {id}_{wikiTitle}.png files
- Generates world/misc/imgs/portraits/manifest.json with O(1) lookup tables (by_id, by_author, by_wiki)
"""

import os
import re
import sys
import json
import time
import shutil
import urllib.request
import urllib.parse
from io import BytesIO
from pathlib import Path
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
RES_DIR = SCRIPT_DIR
WEBAPP_DIR = SCRIPT_DIR.parent
CACHE_DIR = WEBAPP_DIR / "world" / "misc" / "imgs" / "portraits"
MANIFEST_PATH = CACHE_DIR / "manifest.json"
CONFIG_PATH = RES_DIR / "config.json"

CACHE_DIR.mkdir(parents=True, exist_ok=True)

USER_AGENT = "NanoQOTD-Portraits/1.0 (https://github.com/arduino_boards; contact: info@local.dev) Python-urllib"

SPECIAL_WIKI_MAP = {
    "François_de_La_Rochefoucauld": "François_de_La_Rochefoucauld_(writer)",
    "Hermann_Hesse": "Hermann_Hesse",
    "John_Locke": "John_Locke",
    "John_Ford": "John_Ford",
    "John_Barry": "John_Barry_(composer)",
    "Suso_Cecchi_D'Amico": "Suso_Cecchi_d'Amico",
}


def get_db_paths():
    qotd_folder = "qotd"
    db_names = [
        "historical_quotes.json",
        "cinema_quotes.json",
        "music_art_quotes.json",
        "music_mainstream_quotes.json",
        "literature_quotes.json",
    ]
    if CONFIG_PATH.exists():
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                qs = json.load(f).get("quote_source", {})
                qotd_folder = qs.get("qotd_folder", qotd_folder)
                db_names = [
                    qs.get("local_database", "historical_quotes.json"),
                    qs.get("cinema_database", "cinema_quotes.json"),
                    qs.get("music_art_database", "music_art_quotes.json"),
                    qs.get("music_mainstream_database", "music_mainstream_quotes.json"),
                    qs.get("literature_database", "literature_quotes.json"),
                ]
        except Exception:
            pass
    qotd_dir = Path(qotd_folder)
    if not qotd_dir.is_absolute():
        qotd_dir = RES_DIR / qotd_dir
    return [qotd_dir / name for name in db_names]


def get_wiki_thumbnail_url(wiki_title, lang="en"):
    target = SPECIAL_WIKI_MAP.get(wiki_title, wiki_title)
    url = f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(target)}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            thumb = data.get("thumbnail", {}).get("source")
            if thumb:
                return thumb
            orig = data.get("originalimage", {}).get("source")
            if orig:
                return orig
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print(f"  [429 Rate limited on {wiki_title}, backing off 3s...]")
            time.sleep(3)
            return get_wiki_thumbnail_url(wiki_title, lang=lang)
        if lang == "en":
            return get_wiki_thumbnail_url(wiki_title, lang="it")
        print(f"  [HTTPError {e.code} for {wiki_title} ({lang})]")
    except Exception as e:
        print(f"  [Error fetching metadata for {wiki_title}: {e}]")
    if lang == "en":
        return get_wiki_thumbnail_url(wiki_title, lang="it")
    return None


def download_image(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = resp.read()
            img = Image.open(BytesIO(data))
            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGB")
            return img
    except Exception as e:
        print(f"  [Error downloading image {url}: {e}]")
        return None


def main():
    print("=" * 70)
    print("  NANO QOTD — DEDUPLICATED PORTRAIT CACHE & MANIFEST BUILDER")
    print("=" * 70)

    quotes = []
    for db_path in get_db_paths():
        if db_path.exists():
            with open(db_path, "r", encoding="utf-8") as f:
                items = json.load(f)
                quotes.extend(items)
                print(f"Loaded {len(items)} quotes from {db_path.name}")
        else:
            print(f"[WARN] Database file not found: {db_path}")

    if not quotes:
        print("[ERROR] No quotes loaded.")
        sys.exit(1)

    # Index existing files in world/misc/imgs/portraits
    existing_pngs = {f.name: f for f in CACHE_DIR.glob("*.png")}
    print(f"Existing PNG files before cleanup: {len(existing_pngs)}")

    # Group quotes by unique wikiTitle
    authors = {}
    for q in quotes:
        wiki = q.get("wikiTitle", q["author"].replace(" ", "_"))
        if wiki not in authors:
            authors[wiki] = {"author": q["author"], "quotes": []}
        authors[wiki]["quotes"].append(q)

    print(f"Identified {len(authors)} unique authors across {len(quotes)} quotes.\n")

    # 1. Ensure canonical {wikiTitle}.png exists for every unique author
    migrated = 0
    missing_authors = []
    canonical_files = set()

    for wiki, info in authors.items():
        canonical_name = f"{wiki}.png"
        canonical_path = CACHE_DIR / canonical_name
        canonical_files.add(canonical_name)

        if canonical_path.exists():
            continue

        # Look for legacy {id}_{wiki}.png to migrate without re-downloading
        legacy_matches = [
            f for name, f in existing_pngs.items()
            if re.match(r"^\d+_" + re.escape(wiki) + r"\.png$", name)
        ]
        if legacy_matches:
            # Copy to a clean unique file (breaks any hardlink to legacy duplicates)
            shutil.copy2(legacy_matches[0], canonical_path)
            migrated += 1
        else:
            missing_authors.append((wiki, info["author"]))

    print(f"Migrated to canonical {{wikiTitle}}.png: {migrated}")
    print(f"Authors requiring Wikipedia download:   {len(missing_authors)}")

    # 2. Download any missing authors
    if missing_authors:
        for idx, (wiki, author_name) in enumerate(missing_authors, 1):
            print(f"[{idx:3d}/{len(missing_authors):3d}] Fetching portrait for: {author_name} ({wiki})...", end="", flush=True)
            thumb_url = get_wiki_thumbnail_url(wiki)
            if not thumb_url:
                clean_name = author_name.replace("Sir ", "").replace("Dr. ", "").replace("Lord ", "").strip()
                thumb_url = get_wiki_thumbnail_url(clean_name.replace(" ", "_"))

            if thumb_url:
                img = download_image(thumb_url)
                if img:
                    target_path = CACHE_DIR / f"{wiki}.png"
                    img.save(target_path, "PNG", optimize=True)
                    print(f" OK ({img.size[0]}x{img.size[1]}px -> {target_path.name})")
                else:
                    print(" FAILED (Download error)")
            else:
                print(" FAILED (No thumbnail found)")
            time.sleep(0.3)

    # 3. Drop redundant {id}_{wikiTitle}.png and orphaned files
    removed = 0
    for f in list(CACHE_DIR.glob("*.png")):
        if f.name not in canonical_files:
            f.unlink()
            removed += 1

    print(f"Removed redundant/legacy PNG files:     {removed}")

    # 4. Build optimized manifest.json
    by_id = {}
    by_author = {}
    by_wiki = {}
    missing_refs = 0

    for q in quotes:
        qid = str(q["id"])
        author = q["author"]
        wiki = q.get("wikiTitle", author.replace(" ", "_"))
        canonical_name = f"{wiki}.png"
        if (CACHE_DIR / canonical_name).exists():
            by_id[qid] = canonical_name
            by_author[author] = canonical_name
            by_wiki[wiki] = canonical_name
        else:
            missing_refs += 1
            print(f"[WARN] Missing canonical portrait for Quote #{qid}: {author} ({canonical_name})")

    manifest = {
        "version": 1,
        "stats": {
            "total_quotes": len(quotes),
            "unique_portraits": len(by_wiki),
            "mapped_ids": len(by_id),
        },
        "by_id": by_id,
        "by_author": dict(sorted(by_author.items())),
        "by_wiki": dict(sorted(by_wiki.items())),
    }

    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"Generated manifest: {MANIFEST_PATH.relative_to(WEBAPP_DIR)} ({len(by_id)} IDs -> {len(by_wiki)} unique PNGs)")

    # 5. Verify integrity of all remaining canonical PNGs
    final_pngs = sorted(CACHE_DIR.glob("*.png"))
    valid = 0
    corrupt = 0
    for f in final_pngs:
        try:
            with Image.open(f) as im:
                im.verify()
            valid += 1
        except Exception:
            corrupt += 1

    print(f"Final files on disk: {len(final_pngs)} unique PNGs (0 duplicates)")
    print(f"Integrity Check:     {valid} valid PNGs, {corrupt} corrupt, {missing_refs} unmapped.")
    print("=" * 70)
    print("  DEDUPLICATION & MANIFEST COMPLETE!")
    print("=" * 70)


if __name__ == "__main__":
    main()
