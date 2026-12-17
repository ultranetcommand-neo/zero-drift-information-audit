"""Cross-check results.json from the raw v2.3 table without importing audit.py.

SPDX-License-Identifier: Apache-2.0
Python 3.9+. Only the published examples require replaying individual paths.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from math import factorial
from pathlib import Path
from struct import iter_unpack

HERE = Path(__file__).resolve().parent
DIGEST = "24c980c1ba077cd4d710da6439c33c29b033528d7ae84aa3063451dee61e09ab"
LENGTHS = range(2, 9)


def check(ok, message):
    if not ok:
        raise ValueError(message)


def decode(raw):
    """Build one transition relation per phase and certify disjoint alphabets."""
    check(len(raw) == 1920 and raw[1536:] == bytes([255]) * 384, "Table layout")
    records = list(iter_unpack("4B", raw[:1536]))
    phases = []
    alphabets = []
    for t in range(8):
        rows = []
        for a, x, b, y in records[t::8]:
            check(a != b and x < 48 and y < 48, "Non-deterministic or invalid row")
            rows.append(((a, x), (b, y)))
        phases.append(rows)
        alphabets.append({code for row in rows for code, _ in row})

    # A nonidentity permutation necessarily moves some code to a position
    # whose alphabet excludes it for every reachable (or unreachable) state.
    for i, j in combinations(range(8), 2):
        check(alphabets[i].isdisjoint(alphabets[j]), f"Positions {i} and {j} overlap")
    check(set.union(*alphabets) == set(range(200)), "Unexpected alphabet")
    check([len(a) for a in alphabets] == [25] * 8, "Unexpected alphabet sizes")
    return phases, [len(a) for a in alphabets]


def distribution(phases, weight):
    """Propagate multiplicities through the table, merging equivalent prefixes.

    For one start and depth, each key (state, score) counts all prefixes that
    reach that state with that score. Each outgoing edge adds its multiplicity
    to the next frontier. No list of operation sequences is kept.
    """
    cells = defaultdict(Counter)
    for start in range(48):
        frontier = {(start, 0): 1}
        for depth, relation in enumerate(phases, 1):
            following = Counter()
            for (source, score), count in frontier.items():
                for op, target in relation[source]:
                    following[target, score + weight(op)] += count
            frontier = following
            check(sum(frontier.values()) == 2**depth, "Path count mismatch")
            if depth >= 2:
                for (state, score), count in frontier.items():
                    cells[start, depth, score][state] += count
    return cells


def metrics(cells):
    sizes = [len(cell) for cell in cells]
    total = sum(sum(cell.values()) for cell in cells)
    hits = sum(max(cell.values()) for cell in cells)
    bits = 0
    while 2**bits < max(sizes):
        bits += 1
    return {
        "traces": total, "groups": len(cells),
        "ambiguous_groups": len(cells) - sizes.count(1),
        "correct": hits, "errors": total - hits,
        "best_percent": 100 * hits / total,
        "max_distinct_destinations": max(sizes),
        "fixed_side_bits_for_destination": bits,
    }


def endpoint(phases, state, codes):
    for t, op in enumerate(codes):
        state = dict(phases[t][state]).get(op)
        if state is None:
            return None
    return state


def verify():
    """Raise on any disagreement, including under python -O. Return the counts."""
    raw = (HERE / "policy_v2_3_1920b.lut").read_bytes()
    expected = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    check(sha256(raw).hexdigest() == DIGEST == expected["sha256"], "Policy digest")
    phases, sizes = decode(raw)
    check(expected["phase_set_sizes"] == sizes and expected["starts"] == 48, "Dimensions")

    # One-hot weights record an unordered set because no code can repeat.
    # Relabeling by multiplication by three has inverse multiplication by 67.
    check(all((67 * (3 * op % 200)) % 200 == op for op in range(200)), "Inverse")
    original = distribution(phases, lambda op: op)
    renamed = distribution(phases, lambda op: 3 * op % 200)
    unordered = distribution(phases, lambda op: 1 << op)
    check(all(sum(c.values()) == 1 for c in unordered.values()), "Set ambiguity")
    computed = {
        "original_sum": metrics(original.values()),
        "renamed_sum": metrics(renamed.values()),
        "full_unordered_codes": metrics(unordered.values()),
    }
    check(expected["conditional_on_validity"] == computed, "Recovery statistics")
    by_length = {str(k): metrics([v for (_, n, _), v in original.items() if n == k])
                 for k in LENGTHS}
    check(expected["original_sum_by_length"] == by_length, "Per-length statistics")

    # Counts follow from the disjointness proof. This is independent of the
    # exhaustive two-position replay in audit.py.
    swaps = permutations = 0
    for k in LENGTHS:
        count = by_length[str(k)]["traces"]
        swaps += count * k * (k - 1) // 2
        permutations += count * (factorial(k) - 1)
    check(expected["swaps_replayed"] == swaps and expected["swaps_accepted"] == 0,
          "Swap counts")
    check(expected["nonidentity_permutations_counted_by_proof"] == permutations
          and expected["nonidentity_permutations_accepted_by_proof"] == 0, "Permutation counts")

    check(expected["order_example"] == {
        "start": 0, "ops_50_56": endpoint(phases, 0, [50, 56]),
        "ops_56_50": endpoint(phases, 0, [56, 50]),
    }, "Order example")
    examples = expected["collision_examples"]
    keys = [(e["start"], e["length"], e["total"]) for e in examples]
    check(keys == [(0, 4, 262), (1, 8, 785)], "Missing collision example")
    for key, example in zip(keys, examples):
        start, length, score = key
        observed = Counter()
        seen = set()
        for item in example["paths"]:
            codes = tuple(item["codes"])
            check(len(codes) == length and sum(codes) == score and codes not in seen,
                  "Invalid example sequence")
            seen.add(codes)
            state = endpoint(phases, start, codes)
            check(state is not None and state == item["destination"], "Example destination")
            observed[state] += 1
        check(observed == original[key], "Incomplete collision example")
    # A complete (start, length, total, endpoint) summary identifies a cell
    # of the endpoint distribution. Its multiplicity counts hidden histories.
    hist = json.loads((HERE / "history.json").read_text(encoding="utf-8"))
    sizes = Counter(n for cell in original.values() for n in cell.values())
    check(hist["groups_by_size"] == {str(k): v for k, v in sizes.items()}, "History sizes")
    check(hist["distinct_summaries"] == sum(sizes.values()), "Four-field summaries")
    check(hist["histories_from_start_length_and_sum"] == len(original), "Sum summaries")
    check(hist["renamed_histories_from_start_length_and_sum"] == len(renamed), "Renamed groups")
    check(hist["renamed_histories_when_destination_known"] == sum(map(len, renamed.values())),
          "Renamed four-field summaries")
    check(hist["renamed_max_histories_per_summary"] == max(max(c.values()) for c in renamed.values()),
          "Renamed maximum")
    check(hist["endpoints_for_24_8_821"] == {str(k): v for k,v in original[24,8,821].items()},
          "21-to-1 split")
    example = hist["largest_group"]
    key = example["start"], example["length"], example["sum"]
    check(original[key][example["destination"]] == len(example["paths"]) == max(sizes),
          "Missing largest group")
    codes_seen = set()
    for path in example["paths"]:
        codes = path["ops"]
        check(len(codes) == key[1] and sum(codes) == key[2], "History summary")
        state = key[0]
        bits = ""
        for t, code in enumerate(codes):
            row = phases[t][state]
            matches = [(idx, end) for idx, (op, end) in enumerate(row) if op == code]
            check(len(matches) == 1, "Invalid operation")
            idx, state = matches[0]
            bits += str(idx)
        check(state == example["destination"] and bits not in codes_seen, "Wrong or duplicate history")
        check(format(int(bits, 2), "02x") == path["branch_byte_hex"], "Wrong branch byte")
        codes_seen.add(bits)
    return computed


if __name__ == "__main__":
    for name, summary in verify().items():
        print(f"{name}  {summary['correct']}/{summary['traces']}  "
              f"({summary['best_percent']:.2f}%)")
    print("PASS  Dynamic programming, disjoint phases, counts and witnesses agree.")
