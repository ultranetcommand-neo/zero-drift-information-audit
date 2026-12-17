# Zero Drift Information Audit

**Can an execution log tell you how a system got the right answer?**

Give the decoder four facts about a run of the Crimson OS Zero Drift Gate. The starting state was 24. There were eight operations, their codes summed to 821, and the final state was 44. **Twenty-one different histories fit all four facts.** Here are two.

| Operations in order | Sum | Final state | Branch byte |
| --- | ---: | ---: | ---: |
| `23 44 71 88 108 133 156 198` | 821 | 44 | `0f` |
| `23 44 71 89 112 128 156 198` | 821 | 44 | `1b` |

[See all 21 histories](gate/history.json) · [Read the analysis](docs/analysis.md) · [Test the gate](gate/README.md) · [Explore the triangle](geometry/README.md) · [Check 1 Peter 2](textual/README.md)

## Run everything offline

Clone this repository or extract its ZIP. From the project root, run the following with Python 3.9 or newer. On Windows, `py -3 verify.py` also works.

```sh
python verify.py
```

No package installation, service account, or network access is required. A successful run ends with **PASS  All reference results reproduced.** Any mismatch exits with a nonzero status. The command checks pinned file digests, computes each result in memory, compares it with the archived outputs and runs 13 regression tests. The gate has a second implementation that counts paths by dynamic programming.

## What the gate preserves

The [pinned 1,920-byte policy](https://github.com/ultranetcommand-neo/Crimson_OS_Zero_Drift_Gate/blob/e1118f72fb4e641c6adc48b6bfaf66be2ab6246f/artifacts/policy_v2_3_1920b.lut) admits 24,384 traces of length 2–8 across 48 starting states in a single frame. For the table below, the decoder knows the start and length. Every valid trace carries equal weight.

| Question | Additional information | Maximum correct | Rate |
| --- | --- | ---: | ---: |
| Which state did it reach? | Sum of operation codes | 21,015 | 86.18% |
| Which state did it reach? | Sum after invertibly renaming the codes | 22,436 | 92.01% |
| Which path did it take? | Sum of operation codes | 10,987 | 45.06% |
| Which path did it take? | Sum and correct final state | 13,687 | 56.13% |
| Which path did it take? | Full unordered collection of codes | 24,384 | 100% |
| Which path did it take? | One byte of branch choices | 24,384 | 100% |

The last two results assume a valid path. The unordered collection can reconstruct its unique permitted order because each symbol belongs to only one position. It cannot establish the order that arrived. From state 0, `50 56` reaches 18 and `56 50` is rejected.

- **Replayed.** All 540,480 two-position swaps were rejected.
- **Proved by disjoint position sets.** Every one of the 528,810,816 nonidentity reorderings must fail. The count includes the swaps.
- **Round-tripped.** The branch codec recovered every trace under the original numbering and under the bijection `c → (3c) mod 200`. It needs the same table with the same branch columns, start and length. A valid byte by itself cannot prove execution or consent.

## Choose a result to challenge

| Check | Method | Reference data |
| --- | --- | --- |
| [Gate and permutation proof](gate/README.md) | `python gate/audit.py` prints a new report | [Results by length](gate/results.json) |
| [One-byte codec](gate/history.py) | `python gate/history.py` prints the collision groups and witnesses | [History counts](gate/history.json) |
| [Separate implementation](gate/independent.py) | `python gate/independent.py` checks the reports directly from bytes | [Policy](gate/policy_v2_3_1920b.lut) |
| [Which joint stops the rocking?](geometry/README.md) | `python geometry/verify.py` checks 49 odd-sized frames | [Exact ranks and repairs](geometry/results.json) |
| [Which chapter contains both sums?](textual/README.md) | `python textual/verify.py` compares two Greek scoring rules | [All matching references](textual/results.json) |

In the planar framework, only two of the 666 missing joints individually stop the rocking. The same two-corner rule holds for every tested odd row count from 5 through 101. Open [geometry/rocking.html](geometry/rocking.html) locally to play the motion and restore either corner.

The corpus study uses 7,927 verses. Counting iota subscripts, 1 Peter 2 is the only chapter with a proper opening totaling 2,701 and a whole verse totaling 6,328. Omitting them removes that intersection. The question arose after observing the matches. This finding depends on the scoring and boundary rules. The [source instructions](textual/README.md) let you rebuild the numeric data from the 27 source books.

These studies share a question about which distinctions survive a transformation. Each has its own assumptions, verification method and scope. The tests exercise a finite transition table, an ideal planar framework and a specified text. They do not establish biological mechanisms, real-world authorization or intentional textual encoding.

## Research and reuse

Matthew Scott Gibson · Crimson Symphony Media LLC · [ORCID](https://orcid.org/0009-0001-4167-201X) · [Research site](https://www.mattgibson.net)

See [the research note](docs/analysis.md) for the link to *The Agapē Invariant*, *Inside the Logos Invariant* and related work. Cite the repository version or commit alongside the original sources. [Code license](LICENSE) · [Data, figures and credits](RIGHTS.md) · [Contributing a counterexample](CONTRIBUTING.md)
