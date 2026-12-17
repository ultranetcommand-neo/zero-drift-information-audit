# What does a summary let us know?

Matthew Scott Gibson · Crimson Symphony Media LLC

## Three questions about a single run

Imagine a system that records eight commands and their total, then reports that it reached the expected destination. An investigator can ask three different questions.

1. Which destination does the record imply?
2. Which commands ran, and in what order?
3. What evidence establishes that the commands were authorized and executed?

The first two admit exact counting experiments on the compiled gate. The third requires evidence beyond a description of a valid path.

A useful test works for any summary $S$ and question $F$ on a specified domain. A decoder can recover the answer perfectly if and only if

$$
S(x)=S(y) \implies F(x)=F(y).
$$

Necessity follows because one input cannot decode to two different answers. For sufficiency, choose the common answer for each occupied summary. This also explains the role of the domain. Restricting attention to valid histories can make a summary sufficient for reconstruction even when it loses the distinction between accepted and rejected inputs.

## The strongest collision

At start 24 and length eight, the original sum 821 occurs 22 times. Twenty-one paths reach state 44. Only one, `23 44 71 89 111 125 172 186`, reaches 42. Guessing 44 gets 21 of these 22 outcomes right. Once 44 is known, any single guess at the entire history succeeds on only one of the 21 equally weighted candidates. The [complete list](../gate/history.json) lets readers inspect every case.

Over the full population, selecting the most frequent destination per summary gives 21,015 correct endpoints. Selecting a single representative history per four-field summary gives 13,687 correct histories. The two percentages measure different questions. They depend on the table, the distribution of starts and lengths, and the code assignments.

## What needs to be recorded?

| Target | Information already available | Largest choice set | Tight fixed-width side label |
| --- | --- | ---: | ---: |
| Destination | Start, length, original sum | 4 | 2 bits |
| Ordered path | Start, length, original sum, destination | 21 | 5 bits |
| Ordered path | Start and length | 256 | 8 bits |

Distinguishing $k$ possibilities in a fixed-width field takes at least $\lceil\log_2 k\rceil$ bits. For the first two rows, index a shared sorted list of possible answers for the known summary. The encoder must know the correct answer. For the last row the choices themselves give a code, one bit for each of the two outgoing branches. This omits storage for the shared policy, version, start, length and any authentication.

With eight steps, every possible byte decodes to a valid history. Flip a bit and the decoder has no way to detect corruption on its own. The design implication for Crimson OS is to preserve the actual branch record together with the policy version, the evidence of authorization and the execution result. A trace inferred retrospectively should remain visibly identified as an inference.

## The connection to the Logos Invariant

In *The Agapē Invariant*, rev. 2, p. 14, the article accompanies a different noun when the final clause of John 1:1 is rearranged. The two strings still score 816 under the paper's rule. The gate example on the same page exchanges the first two operations. Here we extend the operation test to every pair of positions and separately measure final-state and history reconstruction.

The geometric question is which missing joint reconnects a mobile triangular patch to the fixed supports. The [proof](../geometry/README.md) identifies two possible repairs for every odd size from five upward. In the text study, the [chapter search](../textual/README.md) brings the living-stone discourse in 1 Peter 2:4–7 into view between two numerical matches reported in *Inside the Logos Invariant*, p. 11. The first match ends after four of six words. The second uses an entire verse. Uniform boundary rules and a change of iota convention provide direct checks on that choice.

The author's Christian reading of Christ as the cornerstone and the one in whom all things hold together motivates these questions. The computation can test a choice of representation, its consequences and its limits. It cannot decide authorial intent or establish that the textual and mechanical observations share a cause.

## Related work

- Matthew Scott Gibson, [The Agapē Invariant](https://doi.org/10.5281/zenodo.25204674), revision 2, p. 14, table 7. The first-two-operation experiment.
- Matthew Scott Gibson, [Inside the Logos Invariant](https://doi.org/10.5281/zenodo.25332741), p. 11 and numerical supplement. The word-boundary study and input scores.
- Matthew Scott Gibson, [The Logos Invariant Checksum](https://doi.org/10.5281/zenodo.24849764). Background on the Genesis–John construction.
- [Zero Drift Gate, pinned revision](https://github.com/ultranetcommand-neo/Crimson_OS_Zero_Drift_Gate/tree/e1118f72fb4e641c6adc48b6bfaf66be2ab6246f). Source artifact.
- [A₅ study](https://airr.science/papers/ARR-2026-5JGZHE14MH9V7A3J/), [T112 lattice](https://github.com/ultranetcommand-neo/t112-l2-lattice) and [Crimson OS Seam Dynamics](https://github.com/ultranetcommand-neo/Crimson-OS-Seam-Dynamics). Related research on representation and geometry. Their experiments are outside this replication.
