"""Read-only offline verification. Run python verify.py from a clean checkout."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from gate import audit, history, independent
from geometry import verify as geometry
from textual import verify as textual

ROOT = Path(__file__).resolve().parent


def compare(name, actual):
    expected = json.loads((ROOT / "gate" / name).read_text(encoding="utf-8"))
    if actual != expected:
        raise ValueError(f"Mismatch in gate/{name}")


def check_files():
    paths = set()
    for line in (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        expected, name = line.split("  ", 1)
        if name in paths or sha256((ROOT / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Duplicate entry or digest mismatch for {name}")
        paths.add(name)
    if not {"gate/policy_v2_3_1920b.lut", "textual/scores.csv.gz",
            "gate/history.json", "gate/results.json", "geometry/results.json",
            "textual/results.json"} <= paths:
        raise ValueError("Missing pinned inputs or outputs")
    print(f"PASS  {len(paths)} file checksums")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Optional local pinned MorphGNT checkout")
    args = parser.parse_args()
    check_files()
    a = audit.audit()
    compare("results.json", a)
    print(f"PASS  {a['swaps_replayed']:,} swaps replayed, {a['swaps_accepted']} accepted")
    print(f"PASS  {a['nonidentity_permutations_counted_by_proof']:,} reorderings excluded by proof")
    h = history.history()
    compare("history.json", h)
    for name, row in independent.verify().items():
        print(f"PASS  {name:<23} {row['correct']:>6,} / {row['traces']:,}  ({row['best_percent']:.2f}%)")
    print(f"PASS  Exact history from four fields  {h['distinct_summaries']:,} / "
          f"{h['valid_paths']:,}  ({h['best_exact_history_percent']:.2f}%)")
    print(f"PASS  One-byte round trip on {h['round_trips_per_labeling']:,} histories per labeling")
    g = geometry.verify()
    print(f"PASS  {g['placements']:,} placements across {g['frames']} odd frames")
    t = textual.verify(args.source)
    print(f"PASS  {t['verses']:,} verses in {t['chapters']} chapters")
    for k in ["iota_counted", "iota_omitted"]:
        print(f"      {k}   joint chapters = {', '.join(t[k]['joint_chapters']) or 'none'}")
    if args.source:
        print("PASS  Rebuilt word scores from 27 pinned source files")
    sys.stdout.flush()
    subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"],
                   cwd=ROOT, check=True)
    print("PASS  All reference results reproduced.")


if __name__ == "__main__":
    main()
