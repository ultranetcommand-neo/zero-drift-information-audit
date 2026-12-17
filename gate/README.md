# What can a trace summary tell you?

An offline replication and extension of Matthew Scott Gibson's operation-order example in The Agapē Invariant, revision 2, p. 14. This tests the transition table in isolation. It does not exercise a deployed agent, verify a person's consent, or test a physical or theological claim.

## Reproduce

From this directory run `python audit.py` with Python 3.9 or newer. No installation, network connection or service credentials are needed. The JSON printed should match the supplied results.json. A null result for a replay means rejection. The program checks the input digest before running.

## Population and order

Each of 48 starting states admits two distinct choices per step. A trace starts at position zero and ends after 2 through 8 steps. Each of the 24,384 valid (start, trace) pairs has equal weight. In particular, a length with more valid traces receives more weight. The numbers below are exact for this population.

The program read 48 rows of 32 bytes. Each of eight successive groups of four bytes holds two pairs (opcode, next state). The remaining bytes of the pinned file are covered by the digest but unused in this lookup. All 200 opcodes belong to exactly one of eight disjoint sets of 25 codes. Each set corresponds to one position, across all states. Every moved code must therefore be rejected at its new position, unless rejection already occurred earlier. All codes in any single trace are distinct.

- The program replayed every individual two-position swap. Of 540,480 swaps, zero passed.
- The proof covers the sum of 48 × 2^k × (k! − 1) over k = 2 through 8, or 528,810,816 nonidentity reorderings counted per starting trace. This count includes the swaps. No exhaustive permutation replay is claimed.
- Given a valid trace, ordering its bag of codes by position restores its unique valid order. The bag alone cannot tell whether the order received was valid. From state 0 the pair (50, 56) ends in 18. The reverse pair is rejected.

## Best possible final-state recovery under this weighting

For each summary, group the valid traces by starting state, length and summary. In each group select a most frequent destination. No decoder using only those inputs can recover more destinations correctly under the specified weighting. Add the counts of the winning destinations across groups and divide by 24,384. This is an exact in-population limit with a known table, independent of training.

| Summary | Correct | Fraction correct |
| --- | ---: | ---: |
| Sum of original codes | 21,015 | 86.18% |
| Sum after renaming each code c to 3c modulo 200 | 22,436 | 92.01% |
| Unordered collection of all codes | 24,384 | 100% |

The control renames both policy and input with the same invertible map. The inverse is multiplication by 67 modulo 200. Each new code is reduced modulo 200 *before* ordinary addition. Every transition is preserved, so every corresponding trace has the same verdict and, if accepted, the same destination. One example suffices to show label dependence. No claim about typical or optimal renumbering is intended.

For the original sum, 2,332 of 10,987 groups contain more than one destination. The maximum is four. At state 1, eight operations and sum 785 admit destinations 17, 19, 21 and 23. A fixed-width side label must therefore carry at least two bits in the worst case. Two suffice if an encoder knows the actual destination and a decoder has the same table of sorted destinations for each group. Those two bits record an index. The table, starting state, length and total are assumed available. The label provides no independent evidence of execution or permission.

## Source and licensing

The unmodified policy_v2_3_1920b.lut is from Matthew Gibson's Crimson OS Zero Drift Gate, revision e1118f72. The upstream Apache 2.0 license is included at the repository root. The accompanying audit script is also licensed under Apache 2.0.

https://github.com/ultranetcommand-neo/Crimson_OS_Zero_Drift_Gate/blob/e1118f72fb4e641c6adc48b6bfaf66be2ab6246f/artifacts/policy_v2_3_1920b.lut

SHA-256 24c980c1ba077cd4d710da6439c33c29b033528d7ae84aa3063451dee61e09ab

## Can a known outcome reveal its history?

Run `python history.py` in this directory. The program enumerates valid paths and prints [history.json](history.json), including every member of the largest group. The table below uses the same uniform distribution over paths as the endpoint test. The target in both rows is now the **entire ordered history**.

| Fields available to the decoder | Distinct summaries | Best exact recovery |
| --- | ---: | ---: |
| Start, length, sum | 10,987 | 45.06% |
| Start, length, sum, destination | 13,687 | 56.13% |

A deterministic decoder can recover one history per occupied group. Uniform weighting gives that decoder exactly one correct answer per group, regardless of which representative it picks. Randomization cannot improve this limit.

Twenty-two histories from state 24 have length eight and sum 821. Exactly 21 of them end in state 44. The remaining path `23 44 71 89 111 125 172 186` ends in 42. The 21-way tie is the unique largest group after conditioning on destination. Four bits distinguish at most sixteen cases. Five distinguish up to 32, enough for the index of any member of any group if both parties share the group table.

Renumbering the symbols changes the number of four-field summaries to 16,053 and the maximum group size to 19. Branch records stay the same because each transition stays in its original table column.

### A one-byte path record

Starting from a known state, read each step in the **original table order**. The first listed transition has bit 0 and the second has bit 1. Read the chosen bits most significant first, padding unused high bits with zero. The caller supplies the length. For eight choices, all 256 bytes occur exactly once per start. Fewer than eight bits cannot distinguish all 256 histories. This is a fixed-width bound for this particular two-branch table.

Run this example from the repository root.

```python
from gate.audit import read_policy
from gate.history import decode, encode

table, _ = read_policy()
ops = (23, 44, 71, 88, 108, 133, 156, 198)
record = encode(table, 24, ops)
print(record.hex())                 # 0f
print(decode(table, 24, 8, record)) # ((23, 44, 71, 88, 108, 133, 156, 198), 44)
```

The codec records admissible choices only. Every eight-bit pattern decodes successfully. A bit error may silently replace the entire tail of the path. A trustworthy audit log must separately bind the record to its source, table version and column order, start, length, authorization and evidence of execution. The one-byte claim excludes those costs.

## Two ways to check the answer

`audit.py` replays traces and swaps, and `history.py` exercises the codec. [independent.py](independent.py) unpacks the original bytes separately. For each start and depth, it propagates the number of paths at each pair of current state and accumulated score. Equal pairs merge by addition. It calculates multiplicities without storing full paths, checks the 21 witnesses independently and uses the disjoint phase sets to derive the swap and permutation counts. Its unordered-set check gives each opcode a separate binary place. Because a code cannot repeat, addition of these weights is injective on sets.
