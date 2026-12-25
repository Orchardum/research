# Orchardum Research

Research papers, data, and reproducible analyses from [Orchardum](https://orchardum.com). Each paper has its own branch with instructions for checking the results.

## The Value of Verification Depends on the Cost of Acting

William Xu · December 2026

[Explore the Section 9 experiments](https://github.com/Orchardum/research/tree/the-value-of-verification-depends-on-the-cost-of-acting) · [Download the cited snapshot](https://github.com/Orchardum/research/archive/ea85d698d06d208198f25a5ba1369faea0df8fb2.zip)

How much of a fixed budget can an AI system spend checking answers and still afford to correct them? The replication package covers the prospective Sudoku and digit recognition tests in Section 9. The cited snapshot retains the working title *Which Searches Pay Off?*

To reproduce Tables 10 and 11, extract the snapshot and run `python3 -B verify.py` with Python 3.12 and NumPy. Add `--figure` with ReportLab installed to rebuild Figure 8.

## Can a Discovery Improve the Next Improver?

William Xu · December 2026 · Preprint

[Read the paper](https://github.com/Orchardum/rsi-eval/blob/136275a2e09d760011c153290908c0019ca04efb/paper/Orchardum-Paper-005-Preprint.pdf) · [Explore the code and data](https://github.com/Orchardum/research/tree/rsi-eval) · [Download the snapshot](https://github.com/Orchardum/research/archive/83f36507d0c4b814f0abf92a86f324fe60f252b7.zip)

When one learner teaches another, what evidence would show that the second learner became better at discovering new methods?

In a synthetic teaching experiment, two rules met all four criteria in the same 44 of 48 training blocks. Yet the full rule scored higher in 23 blocks and lower in 25. The companion lets you reconstruct the paired comparison and see how much the conclusion can change if the pairings are lost.

### Reproduce the results

Download and extract the snapshot above. From the extracted directory, run the following command with Python 3.9 or later.

```sh
python3 -B verify.py
```

The numerical checks run offline with the Python standard library. They verify the file checksums, regenerate three reference outputs, and run nine tests. The [data dictionary](https://github.com/Orchardum/research/blob/83f36507d0c4b814f0abf92a86f324fe60f252b7/data/README.md) describes the released inputs and their limits.

### Cite and reuse

- **Paper** · William Xu. *Can a Discovery Improve the Next Improver?* Orchardum, 2026.
- **Software** · [Citation file](https://github.com/Orchardum/research/blob/83f36507d0c4b814f0abf92a86f324fe60f252b7/CITATION.cff) · [MIT license](https://github.com/Orchardum/research/blob/83f36507d0c4b814f0abf92a86f324fe60f252b7/LICENSE)
- **Data** · [CC BY 4.0 terms](https://github.com/Orchardum/research/blob/83f36507d0c4b814f0abf92a86f324fe60f252b7/data/LICENSE.md)

This [archived version](https://github.com/Orchardum/research/tree/83f36507d0c4b814f0abf92a86f324fe60f252b7) contains the same files as the [original companion](https://github.com/Orchardum/rsi-eval/tree/136275a2e09d760011c153290908c0019ca04efb) cited in the paper. The software and data licenses do not cover the preprint.
