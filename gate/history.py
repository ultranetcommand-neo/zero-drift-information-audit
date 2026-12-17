"""Reconstruct admissible paths, assuming a trusted policy, start and length.

A branch string records a choice of table columns, most significant bit first.
It does not prove that anyone submitted or executed the corresponding commands.
SPDX-License-Identifier: Apache-2.0
"""
from collections import defaultdict, Counter
import json

if __package__:
    from .audit import paths, read_policy, require
else:
    from audit import paths, read_policy, require


def frame(start, length):
    require(type(start) is int and 0 <= start < 48, "Invalid starting state")
    require(type(length) is int and 2 <= length <= 8, "Expected 2 to 8 operations")


def encode(table, start, ops):
    """Validate in arrival order. Return a single byte with unused high bits zero."""
    frame(start, len(ops))
    s, value = start, 0
    for t, op in enumerate(ops):
        row = table[s, t]
        require(type(op) is int and op in row, f"Forbidden operation at position {t+1}")
        value = 2 * value + tuple(row).index(op)
        s = row[op]
    return bytes([value])


def decode(table, start, length, record):
    """Decode by following branch columns. Every bit pattern of the given length is valid."""
    frame(start, length)
    require(type(record) is bytes and len(record) == 1, "Supply exactly one byte")
    value = record[0]
    require(value < 2**length, "Nonzero unused bits")
    s, ops = start, []
    for t in range(length):
        bit = (value >> (length-1-t)) & 1
        op, s = tuple(table[s, t].items())[bit]
        ops.append(op)
    return tuple(ops), s


def history():
    table, _ = read_policy()
    # Keep physical column order. Only the opcode labels change.
    other = {k: {3*op % 200: end for op, end in row.items()} for k, row in table.items()}
    groups = defaultdict(list)
    relabeled = Counter()
    ntraces = 0
    for start in range(48):
        seen = Counter()
        for s, ops, dest in paths(table, start, start):
            n = len(ops)
            record = encode(table, s, ops)
            require(decode(table, s, n, record) == (ops, dest), "Original round trip")
            labels = tuple(3*x % 200 for x in ops)
            require(encode(other, s, labels) == record, "Label-sensitive branch record")
            require(decode(other, s, n, record) == (labels, dest), "Renamed round trip")
            groups[s, n, sum(ops), dest].append((ops, record.hex()))
            relabeled[s, n, sum(labels), dest] += 1
            seen[n, record[0]] += 1
            ntraces += 1
        require(seen == Counter({(n, x): 1 for n in range(2, 9) for x in range(2**n)}),
                "Code space mismatch")

    # Reconstruct each path by the rank in its sorted group (requires shared table).
    for group in groups.values():
        ordered = sorted(group)
        for index, item in enumerate(ordered):
            require(index < 32 and ordered[index] == item, "Rank overflow")
    largest = max(map(len, groups.values()))
    winners = sorted(key for key in groups if len(groups[key]) == largest)
    require(winners == [(24, 8, 821, 44)] and largest == 21, "Unexpected maximum")
    grouped = Counter(map(len, groups.values()))
    s, n, total, dest = winners[0]
    three = {k[:3] for k in groups}
    other_three = {k[:3] for k in relabeled}
    return {
        "histories_from_start_length_and_sum": len(three),
        "renamed_histories_from_start_length_and_sum": len(other_three),
        "renamed_histories_when_destination_known": len(relabeled),
        "renamed_max_histories_per_summary": max(relabeled.values()),
        "endpoints_for_24_8_821": {str(k[-1]): len(v) for k, v in sorted(groups.items())
                                   if k[:3] == (24, 8, 821)},
        "valid_paths": ntraces,
        "summary_fields": ["start", "length", "sum", "destination"],
        "distinct_summaries": len(groups),
        "best_exact_history_percent": 100 * len(groups) / ntraces,
        "groups_by_size": {str(k): grouped[k] for k in sorted(grouped)},
        "max_histories_per_summary": largest,
        "number_of_maximal_groups": len(winners),
        "worst_case_bits_with_summary": (largest-1).bit_length(),
        "worst_case_bits_with_start_and_length": 8,
        "round_trips_per_labeling": ntraces,
        "largest_group": {
            "start": s, "length": n, "sum": total, "destination": dest,
            "paths": [{"ops": list(ops), "branch_byte_hex": b}
                      for ops, b in sorted(groups[winners[0]])],
        },
    }


if __name__ == "__main__":
    print(json.dumps(history(), indent=2))
