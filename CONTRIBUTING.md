# Reproduce or challenge a claim

Start with `python verify.py`. Report the commit, Python version, command, expected result and observed output. Avoid attaching credentials, private logs, or personal data.

- For the gate, give a starting state, the **ordered** codes, and the outcome. A counterexample to the order claim must pass the original table after a nonidentity permutation in one frame.
- For the geometry, give the row count, removed region, base constraints and coordinates of the restored joint. A different support or bar rule is a useful new experiment. Identify the change.
- For the text, state the edition, verse boundaries, scoring rule and search universe. Record any new prediction before looking for a match. Include negative controls and report failed predictions.

Keep reference outputs immutable while investigating discrepancies. For a new version, include the data provenance, a diff of old and new results, and the reason for each change. Regenerate the checksum file only after checking the change.

After review, use `python checksums.py` to print the replacement manifest in UTF-8. Keep LF endings. Run `python verify.py` again before submitting.
