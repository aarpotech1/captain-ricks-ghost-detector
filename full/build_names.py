#!/usr/bin/env python3
"""Build names-given.txt and names-surnames.txt — THE BOOK OF NAMES.

The Book of Names is the SPIRIT BOX's name store (Captain Rick's
order, 2026-12-23): the rolls the Spirit Box — and only the Spirit
Box, plus the word-scan's name draws — speaks names from. No other
tool in the Detector generates names from this bank.

Sources — both United States federal public domain, free to
redistribute, no attribution required (attribution given anyway in
NAMES-CREDITS.txt):

  GIVEN NAMES — "Baby Names from Social Security Card Applications,
  National Data", U.S. Social Security Administration: every distinct
  given name recorded on a Social Security card application, 1880 to
  the present (SSA publishes only names given to at least five babies
  of one sex in a year). Distinct names, sexes merged.

  SURNAMES — "Frequently Occurring Surnames from the Census of
  Population and Housing", U.S. Census Bureau, 2010 Census surname
  file: every surname occurring 100 or more times in the 2010
  Census, with counts (counts are NOT carried into our files — the
  Book stores the names, not the tallies).

Fetch route: ssa.gov and census.gov block this build machine's
address at their CDN edge (verified 2026-12-23 — HTTP 403 from both),
so the identical public-domain data was fetched from public GitHub
mirrors and verified against the publishers' own stated figures
before use:
  - given names: github.com/hackerb9/ssa-baby-names, file
    allnames.txt ("a simple list of every name seen since 1880" —
    100,364 names, Aaban to Zzyzx; matches the file fetched).
  - surnames: github.com/NickLiapin/tdcv2, file
    data/sources/us/person/lastName.csv (162,253 rows built from the
    Census Bureau's Names_2010Census.csv; head of file Smith
    2,442,977 / Johnson 1,932,812 — the Census Bureau's published
    2010 counts).

Cleaning: uppercased; given names kept only if plain A-Z letters;
surnames kept if A-Z letters, apostrophes, hyphens or spaces;
deduped; sorted A-Z. One name per line — the same plain-text shape
as ghost-dictionary.txt, so the files serve both as this builder's
output and as the panel's fallback copy, and build_database.py
stores them as the tables names_given / names_surnames.

Run:  python3 build_names.py [ssa_allnames.txt] [census_lastnames.csv]
(with no arguments it downloads the two mirror files itself).
"""

import csv
import io
import re
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent

SSA_MIRROR = ("https://raw.githubusercontent.com/hackerb9/"
              "ssa-baby-names/master/allnames.txt")
CENSUS_MIRROR = ("https://raw.githubusercontent.com/NickLiapin/tdcv2/"
                 "master/data/sources/us/person/lastName.csv")

GIVEN_OK = re.compile(r"^[A-Z]+$")
SURNAME_OK = re.compile(r"^[A-Z][A-Z' \-]*$")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read().decode("utf-8", "replace")


def main():
    if len(sys.argv) >= 3:
        ssa_text = Path(sys.argv[1]).read_text(encoding="utf-8")
        census_text = Path(sys.argv[2]).read_text(encoding="utf-8")
    else:
        ssa_text = fetch(SSA_MIRROR)
        census_text = fetch(CENSUS_MIRROR)

    given = set()
    for line in ssa_text.splitlines():
        w = line.strip().upper()
        if w and GIVEN_OK.match(w):
            given.add(w)

    surnames = set()
    rows = list(csv.reader(io.StringIO(census_text)))
    if rows and rows[0] and rows[0][0].strip().lower() == "name":
        rows = rows[1:]
    for row in rows:
        if not row:
            continue
        w = row[0].strip().upper()
        if w and SURNAME_OK.match(w):
            surnames.add(w)

    given = sorted(given)
    surnames = sorted(surnames)
    (HERE / "names-given.txt").write_text(
        "\n".join(given) + "\n", encoding="utf-8")
    (HERE / "names-surnames.txt").write_text(
        "\n".join(surnames) + "\n", encoding="utf-8")
    combos = len(given) * len(given) * len(surnames)
    print(f"given names stored: {len(given)}")
    print(f"surnames stored:    {len(surnames)}")
    print(f"full names (FIRST x MIDDLE x LAST): {combos:,}")


if __name__ == "__main__":
    main()
