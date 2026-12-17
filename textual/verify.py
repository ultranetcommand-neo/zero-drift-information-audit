"""Verify the 1 Peter 2 chapter intersection, optionally from the source words.
SPDX-License-Identifier: Apache-2.0
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
from functools import lru_cache
from itertools import accumulate
from pathlib import Path
import unicodedata

HERE = Path(__file__).resolve().parent
SCORES_SHA = "4e819995725ee2399a38a72e5bc922f1eb632f3b2e0da5ba904cc65d1b6b7add"
GREEK = dict(zip("αβγδεϛζηθικλμνξοπϟρστυφχψωϡ",
                 [*range(1, 10), *range(10, 100, 10), *range(100, 1000, 100)]))
GREEK["ς"] = 200
T73 = 73 * 74 // 2
T112 = 112 * 113 // 2


def require(condition, message):
    if not condition:
        raise ValueError(message)


@lru_cache(maxsize=None)
def score(token):
    # U+0345 survives decomposition, even when written as part of a single glyph.
    word = unicodedata.normalize("NFD", token).lower()
    letters = [c for c in word if c.isalpha()]
    omitted = sum(GREEK[c] for c in letters)
    count = word.count("\u0345")
    return omitted + 10 * count, omitted, len(letters) + count


def rebuild(folder):
    """Rescore field 5 in all 27 books and rebuild the exact supplement CSV."""
    with (HERE / "source_hashes.csv").open(encoding="utf-8", newline="") as f:
        manifest = list(csv.DictReader(f))
    require(len(manifest) == 27, "Expected 27 books")
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["bcv", "book", "counted", "omitted", "letters"])
    for row in manifest:
        path = folder / row["file"]
        raw = path.read_bytes()
        require(hashlib.sha256(raw).hexdigest() == row["sha256"], "Wrong source " + path.name)
        book = path.name.split("-")[1]
        verses = {}
        for line in raw.decode("utf-8").splitlines():
            key, _, _, _, word, _, _ = line.split()
            verses.setdefault(key, []).append(score(word))
        for key, words in verses.items():
            counted, omitted, lengths = zip(*words)
            writer.writerow([key, book, " ".join(map(str, counted)),
                             " ".join(map(str, omitted)), sum(lengths)])
    return out.getvalue().encode("utf-8")


def scan(rows, mode):
    openings, full, prefix112, examples, whole73 = {}, [], set(), {}, set()
    col_matches = []
    for row in rows:
        key = row["bcv"]
        chapter = row["book"] + " " + str(int(key[2:4]))
        ref = chapter + ":" + str(int(key[4:]))
        values = list(map(int, row[mode].split()))
        totals = list(accumulate(values))
        proper = totals[:-1]
        if T73 in proper:
            openings[ref] = proper.index(T73) + 1
        if T112 in proper:
            prefix112.add(chapter)
        if totals[-1] == T73:
            whole73.add(chapter)
        if totals[-1] == T112:
            full.append(ref)
        if totals[-1] == 6666:
            col_matches.append(ref)
        if ref in ("1Pe 2:3", "1Pe 2:22", "Col 1:17", "Jn 1:1"):
            examples[ref] = {"words": values, "total": totals[-1]}

    first = {ref.split(":")[0] for ref in openings}
    second = {ref.split(":")[0] for ref in full}
    return {
        "prefix_2701_count": len(openings),
        "prefix_2701_word_counts": openings,
        "prefix_2701_chapter_count": len(first),
        "whole_6328": full,
        "joint_chapters": sorted(first & second),
        "whole_6666": col_matches,
        "controls": {
            "whole_2701_chapters": sorted(whole73),
            "both_whole_chapters": sorted(whole73 & second),
            "both_proper_prefix_chapters": sorted(first & prefix112),
        },
        "examples": examples,
    }


def compute(source=None):
    raw = gzip.decompress((HERE / "scores.csv.gz").read_bytes())
    require(hashlib.sha256(raw).hexdigest() == SCORES_SHA, "Unexpected numeric table")
    if source is not None:
        require(rebuild(Path(source)) == raw, "Rebuilt scores differ from supplement")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
    keys = {r["bcv"] for r in rows}
    require(len(rows) == len(keys) == 7927, "Verse count or uniqueness failure")
    report = {
        "scores_sha256": SCORES_SHA,
        "books": len({key[:2] for key in keys}),
        "chapters": len({key[:4] for key in keys}),
        "verses": len(rows),
        "tokens": sum(len(r["counted"].split()) for r in rows),
        "iota_counted": scan(rows, "counted"),
        "iota_omitted": scan(rows, "omitted"),
    }
    return report


def verify(source=None):
    result = compute(source)
    expected = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    require(result == expected, "Summary changed. Use --json to inspect recalculated counts.")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Check all 27 pinned MorphGNT text files")
    parser.add_argument("--json", action="store_true", help="Print recalculation without comparison")
    args = parser.parse_args()
    if args.json:
        print(json.dumps(compute(args.source), indent=2))
    else:
        data = verify(args.source)
        print(f"PASS   {data['verses']:,} verses in {data['chapters']} chapters")
        for key in ("iota_counted", "iota_omitted"):
            result = data[key]
            chapters = ", ".join(result["joint_chapters"]) or "none"
            print(f"{key}   {result['prefix_2701_count']} openings at 2701, "
                  f"{len(result['whole_6328'])} whole verses at 6328, joint chapters = {chapters}")
        if args.source:
            print("PASS   All 27 source hashes and all recomputed word scores match.")
