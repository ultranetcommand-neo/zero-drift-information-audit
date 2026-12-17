"""Offline analysis of Matthew Gibson's pinned Zero Drift Gate transition table.
SPDX-License-Identifier: Apache-2.0
Python 3.9+ with no third-party dependencies. Run python audit.py.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from math import comb, factorial
from pathlib import Path
import json

SOURCE = "https://github.com/ultranetcommand-neo/Crimson_OS_Zero_Drift_Gate/blob/e1118f72fb4e641c6adc48b6bfaf66be2ab6246f/artifacts/policy_v2_3_1920b.lut"
DIGEST = "24c980c1ba077cd4d710da6439c33c29b033528d7ae84aa3063451dee61e09ab"


def require(test, message):
    if not test:
        raise ValueError(message)


def read_policy():
    raw = Path(__file__).with_name(SOURCE.rsplit("/", 1)[1]).read_bytes()
    require(len(raw) == 1920 and sha256(raw).hexdigest() == DIGEST, "Wrong policy file")
    table, phase = {}, {}
    for start in range(48):
        for t in range(8):
            i = 32 * start + 4 * t
            a, x, b, y = raw[i:i+4]
            require(a != b and max(x, y) < 48, "Malformed transition")
            table[start, t] = {a: x, b: y}
            for c in (a, b):
                require(phase.setdefault(c, t) == t, "A code belongs to two positions")
    require(sorted(phase) == list(range(200)), "Unexpected code space")
    require(set(Counter(phase.values()).values()) == {25}, "Code sets have unexpected sizes")
    return table, phase


def replay(table, state, codes):
    for t, op in enumerate(codes):
        state = table[state, t].get(op)
        if state is None:
            return None
    return state


def paths(table, start, state, ops=()):
    if len(ops) >= 2:
        yield start, ops, state
    if len(ops) < 8:
        for op, dest in table[state, len(ops)].items():
            yield from paths(table, start, dest, ops + (op,))


def counts(groups):
    N = sum(map(len, groups.values()))
    freq = [Counter(d for _, d in group) for group in groups.values()]
    correct = sum(max(c.values()) for c in freq)
    peak = max(map(len, freq))
    return dict(traces=N, groups=len(freq), ambiguous_groups=sum(len(c)>1 for c in freq),
                correct=correct, errors=N-correct, best_percent=100*correct/N,
                max_distinct_destinations=peak, fixed_side_bits_for_destination=(peak-1).bit_length())


def audit():
    T, phase = read_policy()
    # One illustrative bijection on the 200 symbols. Its inverse is c -> 67*c mod 200.
    rename = {c: (3*c) % 200 for c in phase}
    require(len(set(rename.values())) == 200, "Renaming collision")
    U = {k: {rename[c]: dest for c, dest in row.items()} for k, row in T.items()}
    groups, bags, renamed = (defaultdict(list) for _ in range(3))
    swaps = accepted = permutations = 0
    for start in range(48):
        for s, ops, dest in paths(T, start, start):
            n = len(ops)
            require(replay(T, s, ops) == dest, "Replay disagreement")
            labels = tuple(rename[x] for x in ops)
            require(replay(U, s, labels) == dest, "Renaming changed the path")
            groups[s, n, sum(ops)].append((ops, dest))
            renamed[s, n, sum(labels)].append((labels, dest))
            bag = tuple(sorted(ops))
            bags[s, n, bag].append((ops, dest))
            # Retrospective decoding only. Never sort a submitted trace to validate it.
            require(tuple(sorted(bag, key=phase.get)) == ops, "Unable to reconstruct")
            # Disjoint phase sets mean every moved element lands in a forbidden position.
            require([phase[x] for x in ops] == list(range(n)), "Phase mismatch")
            permutations += factorial(n)-1
            for i, j in combinations(range(n), 2):
                changed = list(ops)
                changed[i], changed[j] = changed[j], changed[i]
                swaps += 1
                accepted += replay(T, s, changed) is not None

    lengths = range(2,9)
    require(accepted == 0 and swaps == sum(48*2**k*comb(k,2) for k in lengths), "Swap result")
    require(permutations == sum(48*2**k*(factorial(k)-1) for k in lengths), "Permutation count")
    require(len(bags) == sum(48*2**k for k in lengths), "Valid bag collision")
    for group in groups.values():
        choices = sorted({dest for _, dest in group})
        for _, dest in group:
            # Encoder knows the actual outcome. Decoder knows the bucket and shared choices.
            tag = choices.index(dest)
            require(tag < 4 and choices[tag] == dest, "Side label failed")
    require(counts(groups)["max_distinct_destinations"] == 4, "Expected a four-outcome class")
    examples = []
    for key in [(0,4,262), (1,8,785)]:
        examples.append(dict(start=key[0], length=key[1], total=key[2],
                             paths=[dict(codes=list(ops), destination=d) for ops,d in
                                    sorted(groups[key], key=lambda p:p[1])]))
    return dict(policy=SOURCE, sha256=DIGEST, starts=48,
                phase_set_sizes=[sum(t == i for t in phase.values()) for i in range(8)],
                swaps_replayed=swaps, swaps_accepted=accepted,
                nonidentity_permutations_counted_by_proof=permutations,
                nonidentity_permutations_accepted_by_proof=0,
                conditional_on_validity=dict(original_sum=counts(groups),
                    renamed_sum=counts(renamed), full_unordered_codes=counts(bags)),
                original_sum_by_length={str(k):counts({x:v for x,v in groups.items() if x[1]==k})
                                        for k in lengths},
                order_example=dict(start=0, ops_50_56=replay(T,0,[50,56]),
                                   ops_56_50=replay(T,0,[56,50])),
                collision_examples=examples)


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
