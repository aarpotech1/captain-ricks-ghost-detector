#!/usr/bin/env python3
"""Build ghost-detector.db — the Ghost Detector's one database.

Captain Rick's restructure order (2026-12-23): the data comes OUT of
the panel and into a database; the panel stays lean and queries the
database as needed. This script is the single builder. Sources:

  ghost-dictionary.txt  -> table words
      The 100,000-word dictionary. Source of record: SCOWL
      2020.12.07 (Spell Checker Oriented Word Lists, Kevin Atkinson
      and contributors — see SCOWL-COPYRIGHT.txt, whose notice SCOWL's
      grant requires us to keep). The list was generated from SCOWL's
      final/english-words.* tiers (all levels pooled): 414,306 clean
      lowercase a-z words after dedupe, then an even alphabetical
      spread of exactly 100,000 distinct words — the same selection
      method (and the same verified count) as the earlier dwyl-based
      build, with SCOWL now the source of record.

  kjv-bible.txt         -> tables books, verses
      The complete King James Version (public domain), in the shipped
      text format: BOOK|<name> lines, then <chapter>:<verse>|<text>.

  data/library.json     -> tables word_bank, evp_examples,
                           hunt_shelf, ask_topics, entities
      The categorized quick bank (307 words), the 6 simulated EVP
      examples (syllable scripts), the Verses-for-the-Hunt shelf and
      the 13 Ask-the-Bible topics. library.json is also the panel's
      fallback copy for browsers where the sql.js wasm engine cannot
      run — one source, generated once, read two ways.

  data/library.json     -> table entities  (v1.51, the Ghost &
      Entity Library: 39 folklore entries — name, category, icon
      file, description, story, signs profile, detector notes.
      There is NO official national database of ghosts (checked
      2026-12-23 through our own search engine — only private
      directories exist), so this census was compiled from public
      folklore and written in our own words. Icons: game-icons.net
      CC BY 3.0 + one Tabler icon (MIT) — see ICON-CREDITS.txt.)

  names-given.txt       -> table names_given
  names-surnames.txt    -> table names_surnames
      THE BOOK OF NAMES — the SPIRIT BOX's name store (Rick's
      order, 2026-12-23). The Spirit Box speaks names from these
      rolls, and ONLY the Spirit Box (plus the word-scan's name
      draws) draws names from them; no other tool generates names
      here. Given names: every distinct given name in the U.S.
      Social Security Administration's national baby-name rolls,
      1880-present (100,364). Surnames: every surname in the U.S.
      Census Bureau's 2010 Census surname file (162,253). Both
      U.S. federal public domain — see NAMES-CREDITS.txt and
      build_names.py. A full name is generated FIRST x MIDDLE x
      LAST (middles drawn from the given-name roll):
      100,364 x 100,364 x 162,253 = 1,634,363,516,273,488
      combinations — Rick asked for two million names; the parts
      clear it with room to spare, counted exactly below. The
      deceased themselves are NOT stored (no such database exists
      or could fit) — the panel LINKS OUT to the great public
      records (FamilySearch, Find a Grave, BillionGraves, the
      National Archives Catalog, Chronicling America).

The panel opens this .db in the browser with sql.js
(sql-wasm-inline.js, MIT — see SQLJS-LICENSE.txt) and queries it
directly. Run:  python3 build_database.py
"""

import json
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read_lines(name):
    with open(HERE / name, encoding="utf-8") as f:
        return [ln.rstrip("\n") for ln in f]


def main():
    words = [w for w in read_lines("ghost-dictionary.txt") if w]
    if len(words) != 100000 or len(set(words)) != 100000:
        sys.exit("dictionary must be exactly 100,000 distinct words, "
                 f"got {len(words)} lines / {len(set(words))} distinct")

    books, verses = [], []
    cur = None
    for line in read_lines("kjv-bible.txt"):
        if not line:
            continue
        if line.startswith("BOOK|"):
            cur = line[5:]
            books.append(cur)
            continue
        ref, _, text = line.partition("|")
        c, _, v = ref.partition(":")
        verses.append((cur, int(c), int(v), text))
    if len(books) != 66 or len(verses) != 31102:
        sys.exit(f"KJV must parse to 66 books / 31,102 verses, "
                 f"got {len(books)} / {len(verses)}")

    given_names = [w for w in read_lines("names-given.txt") if w]
    surnames = [w for w in read_lines("names-surnames.txt") if w]
    if len(given_names) != len(set(given_names)) or len(given_names) < 100000:
        sys.exit("Book of Names: given-name roll must hold 100,000+ "
                 f"distinct names, got {len(given_names)} lines / "
                 f"{len(set(given_names))} distinct")
    if len(surnames) != len(set(surnames)) or len(surnames) < 150000:
        sys.exit("Book of Names: surname roll must hold 150,000+ "
                 f"distinct names, got {len(surnames)} lines / "
                 f"{len(set(surnames))} distinct")
    combos = len(given_names) * len(given_names) * len(surnames)
    if combos < 2000000:
        sys.exit(f"Book of Names: FIRST x MIDDLE x LAST combinations "
                 f"must clear Rick's 2,000,000 — got {combos:,}")

    with open(HERE / "data" / "library.json", encoding="utf-8") as f:
        lib = json.load(f)
    bank_rows = [(cat, w) for cat, ws in lib["wordbank"].items() for w in ws]
    if len(bank_rows) != 307:
        sys.exit(f"word bank must hold 307 words, got {len(bank_rows)}")

    db_path = HERE / "ghost-detector.db"
    if db_path.exists():
        db_path.unlink()
    db = sqlite3.connect(str(db_path))
    db.executescript("""
        CREATE TABLE words (word TEXT PRIMARY KEY);
        CREATE TABLE books (name TEXT PRIMARY KEY, ord INTEGER);
        CREATE TABLE verses (book TEXT, chapter INTEGER, verse INTEGER,
                             text TEXT,
                             PRIMARY KEY (book, chapter, verse));
        CREATE TABLE word_bank (category TEXT, word TEXT);
        CREATE TABLE evp_examples (name TEXT, said TEXT, script TEXT);
        CREATE TABLE hunt_shelf (label TEXT, say TEXT, book TEXT,
                                 chapter INTEGER, v1 INTEGER, v2 INTEGER);
        CREATE TABLE ask_topics (topic TEXT, keys TEXT, refs TEXT);
        CREATE TABLE entities (slug TEXT PRIMARY KEY, name TEXT,
                               category TEXT, icon TEXT, aka TEXT,
                               description TEXT, story TEXT,
                               signs TEXT, notes TEXT);
        CREATE TABLE names_given (name TEXT);
        CREATE TABLE names_surnames (name TEXT);
    """)
    db.executemany("INSERT INTO words VALUES (?)", [(w,) for w in words])
    db.executemany("INSERT INTO books VALUES (?, ?)",
                   [(name, i) for i, name in enumerate(books)])
    db.executemany("INSERT INTO verses VALUES (?, ?, ?, ?)", verses)
    db.executemany("INSERT INTO word_bank VALUES (?, ?)", bank_rows)
    db.executemany("INSERT INTO evp_examples VALUES (?, ?, ?)",
                   [(e["name"], e["said"], json.dumps(e["script"]))
                    for e in lib["evp"]])
    db.executemany("INSERT INTO hunt_shelf VALUES (?, ?, ?, ?, ?, ?)",
                   [(h["label"], h["say"], h["book"], h["c"],
                     h["v1"], h["v2"]) for h in lib["hunt"]])
    db.executemany("INSERT INTO ask_topics VALUES (?, ?, ?)",
                   [(t["topic"], json.dumps(t["keys"]),
                     json.dumps(t["refs"])) for t in lib["topics"]])
    ents = lib["entities"]
    if not 30 <= len(ents) <= 50:
        sys.exit(f"entity library must hold 30-50 entries, "
                 f"got {len(ents)}")
    db.executemany("INSERT INTO entities VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                   [(e["id"], e["name"], e["category"], e["icon"],
                     e["aka"], e["description"], e["story"],
                     json.dumps(e["signs"]), e["notes"]) for e in ents])
    db.executemany("INSERT INTO names_given VALUES (?)",
                   [(w,) for w in given_names])
    db.executemany("INSERT INTO names_surnames VALUES (?)",
                   [(w,) for w in surnames])
    db.commit()

    checks = {
        "words": "SELECT COUNT(*), COUNT(DISTINCT word) FROM words",
        "books": "SELECT COUNT(*) FROM books",
        "verses": "SELECT COUNT(*) FROM verses",
        "word_bank": "SELECT COUNT(*) FROM word_bank",
        "evp_examples": "SELECT COUNT(*) FROM evp_examples",
        "hunt_shelf": "SELECT COUNT(*) FROM hunt_shelf",
        "ask_topics": "SELECT COUNT(*) FROM ask_topics",
        "entities": "SELECT COUNT(*) FROM entities",
        "names_given": "SELECT COUNT(*), COUNT(DISTINCT name) FROM names_given",
        "names_surnames": "SELECT COUNT(*), COUNT(DISTINCT name) FROM names_surnames",
    }
    for name, q in checks.items():
        print(f"{name}: {db.execute(q).fetchone()}")
    g = db.execute("SELECT COUNT(*) FROM names_given").fetchone()[0]
    s = db.execute("SELECT COUNT(*) FROM names_surnames").fetchone()[0]
    print(f"THE BOOK OF NAMES: {g} given x {g} middle x {s} surnames "
          f"= {g * g * s:,} full names (Rick's floor: 2,000,000)")
    db.close()
    print(f"ghost-detector.db written: {db_path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
