# The chapter test in 1 Peter 2

Matthew Scott Gibson’s *Inside the Logos Invariant*, [p. 11](https://doi.org/10.5281/zenodo.25332741), reports the two individual matches. Here we ask which chapters contain both of them. The search covers 137,554 printed word tokens in 7,927 verses, 260 chapters and 27 books of the SBL Greek New Testament as segmented by MorphGNT.

## An exact question

For each verse, test every **proper prefix** of whole words. This means starting with the first word and stopping before the final one. Record the chapter if any such prefix sums to T₇₃ = 2,701. Separately record the chapter of every **complete verse** whose sum is T₁₁₂ = 6,328. Intersect the two chapter sets using book and chapter together. The rule allows either order and does not test subject matter.

| Quantity | Iota subscript counted | Iota subscript omitted |
| --- | --- | --- |
| Verses with a 2,701 opening | 18 in 18 chapters | 18 in 17 chapters |
| Whole verses at 6,328 | Matthew 27:34 and 1 Peter 2:22 | Luke 1:75 |
| Chapters containing both | **1 Peter 2** | None |
| First four words of 1 Peter 2:3 | 2,701 | 2,701 |
| All of 1 Peter 2:22 | 6,328 | 6,318 |
| All of Colossians 1:17 | 6,666 | 6,656 |
| All of John 1:1 | 3,627 | 3,617 |

The six scores in 1 Peter 2:3 are **15 + 828 + 380 + 1,478** followed by **70 + 800**. The opening sums to 2,701 and the entire verse to 3,571. The cut separates an adjective from its subject. In 1 Peter 2:22 the ninth word, *τῷ*, scores 1,110 or 1,100 depending on the iota rule.

The reference to living stones and the cornerstone in 1 Peter 2:4–7 falls between those verses. Readers can assess that connection in context. The computation tests sums and locations only. Colossians 1:17 is one of three entire verses at 6,666 under the primary rule, alongside 1 Corinthians 1:5 and 1 Timothy 3:10.

**Sensitivity to the search rule.** Requiring whole verses for both targets gives no chapter under either spelling rule. Requiring proper prefixes for both gives no chapter with iota counted and Hebrews 7 with iota omitted. Both control runs keep the targets fixed. The original chapter question was formulated after seeing the matches. The intersection is descriptive. It supplies no probability of authorial intent and makes no prediction about the mechanical model.

## Reproduce

From this directory run the following with Python 3.9 or newer. Only the standard library is needed.

```sh
python verify.py
python verify.py --json
```

The first command checks the numeric table digest, recomputes both scans and compares them with [results.json](results.json). The second prints newly calculated results, including the list of opening lengths and the chapter controls. It skips comparison with the expected JSON. Neither command writes files.

To regenerate the numeric input in memory and compare it byte for byte against the included data, obtain the 27 books at the pinned [source revision](https://github.com/morphgnt/sblgnt/tree/aaed91e57c8e4a8dc9a2383e129ca5e75fe6393d). This optional source check needs Git and network access only for the initial download.

```sh
git clone --no-checkout https://github.com/morphgnt/sblgnt.git ../../sblgnt-source
git -C ../../sblgnt-source -c core.autocrlf=false checkout --detach aaed91e57c8e4a8dc9a2383e129ca5e75fe6393d
python verify.py --source ../../sblgnt-source
```

The script checks [all 27 SHA-256 digests](source_hashes.csv). It uses field 5, the printed word without punctuation. It decomposes to Unicode NFD, lowercases and scores alphabetic characters. The primary run counts each combining U+0345 as iota (10). The alternate run drops it. A written ordinary iota counts in both. Final sigma scores 200. The three numeral rows are αβγδεϛζηθ (1–9), ικλμνξοπϟ (10–90 by tens) and ρστυφχψωϡ (100–900 by hundreds).

## Provenance and terms

- `scores.csv.gz` is a losslessly compressed copy of `results/scores.csv` from Matthew Scott Gibson's *Inside the Logos Invariant* research supplement, v1.0 (2026), [10.5281/zenodo.25332741](https://doi.org/10.5281/zenodo.25332741). Its columns are a six-digit book/chapter/verse key, a book label, two ordered lists of word scores and the letter count with iota counted. The source hashes also come from the supplement. The uncompressed CSV has SHA-256 `4e819995725ee2399a38a72e5bc922f1eb632f3b2e0da5ba904cc65d1b6b7add`.
- The original scores, documentation and new numerical analysis are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The new analysis groups by chapter, intersects two hit sets and changes the boundary and iota rules for comparison. The Python script is Apache-2.0.
- Michael W. Holmes, ed., *The Greek New Testament: SBL Edition*, © 2010 Society of Biblical Literature and Logos Bible Software, [CC BY 4.0](https://github.com/Faithlife/SBLGNT). Printed words were normalized and converted to scores. James K. Tauber, ed., [MorphGNT: SBLGNT Edition](https://github.com/morphgnt/sblgnt), supplies the segmentation. The revision above pins the exact files. No complete Greek text, morphological annotations or lemma inventory is bundled here.
