"""Print fingerprints of the static audit inputs and outputs. Run after review."""
from pathlib import Path
from hashlib import sha256

ROOT = Path(__file__).resolve().parent
if __name__ == "__main__":
    for name in sorted(["gate/policy_v2_3_1920b.lut", "gate/results.json", "gate/history.json",
                        "geometry/results.json", "geometry/T73_Corner_Joints.png",
                        "textual/scores.csv.gz", "textual/source_hashes.csv", "textual/results.json"]):
        print(sha256((ROOT / name).read_bytes()).hexdigest() + "  " + name)
