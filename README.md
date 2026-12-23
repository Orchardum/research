# rsi-eval

Computational companion to **Can a Discovery Improve the Next Improver?**  
William Xu · Orchardum · December 2026

**[Read the preprint](paper/Orchardum-Paper-005-Preprint.pdf)** · [Download PDF](https://github.com/Orchardum/rsi-eval/raw/refs/heads/main/paper/Orchardum-Paper-005-Preprint.pdf) (45 pages)

In Study O, two teaching rules pass exactly the same 44 of 48 joint tests. In the paired terminal scores, the full rule wins 23 times and loses 25. What can a reader infer if the pairings are lost? This repository reconstructs that comparison, enumerates possible changes in the verdict, and checks two finite models of inquiry when the underlying law is unknown.

## Reproduce the results

Run this command in the repository root with Python 3.9 or newer. No network, GPU, or third-party Python packages are needed for the numerical checks.

```sh
python3 -B verify.py
```

The command checks the distributed files against `SHA256SUMS`, recomputes the results, and runs nine tests. A successful run ends with `PASS. Three reference outputs matched and all checks completed.` It writes only to `results/`. Keep assertions enabled.

| Command | Output or check |
| --- | --- |
| `python3 -B reproduce.py` | Creates `results/summary.json` and `results/reversals.csv` |
| `python3 -B secondary.py` | Creates `results/secondary.csv` with the exact raw and Holm-adjusted probabilities |
| `python3 -B restart.py` | Checks two forecasts on the same fresh outcome |
| `python3 -B -m unittest discover -s tests -v` | Runs small exact examples, independent finite checks, and invalid-input tests |

The [data dictionary](data/README.md) defines all inputs. The files in `expected/` are comparison targets. The calculations read no scores from them. The verifier checks both CSV outputs byte for byte. It compares integers, labels and exact rational strings in JSON exactly. Decimal summaries allow relative tolerance 1e-12 or absolute tolerance 1e-15. The manifest describes this release. After intentional edits, use the individual commands above to run the calculations independently of the checksum check.

## Map from claims to calculations

| Location | Input | Check |
| --- | --- | --- |
| §2, Table 1 | 48 matched training blocks | Full and restricted rules pass in the same 44 blocks |
| §2.3 | Counts within blocks | 3,678 of 9,216 parents lose terminal score, including 3,324 of 8,448 in passing blocks |
| §2.4, Figure 3 | Two terminal gains per block | Full rule wins 23 and loses 25 |
| §2.4, Table 6 | 18 strict-win counts | 11 tests pass after correction across all 18. Six of the ten required tests pass |
| §3.1, S9–S10 | 96 gains | Best binary reports yield 56 or 53 correct assignments. Perfect ordered reports require 20 or 56 bins with block identity known or hidden, respectively |
| §3.2, Tables 2–3 | Exact marginal lists | 4–43 possible wins without verdicts, 4–41 when matching within verdicts |
| §3.2, S10 | All 17,296 sets of three blocks | 936 permit a reversal of the overall majority while preserving agreement on verdicts |
| §5.1, S22–S23 | Six laws and three starts under a common law | Expected squared loss falls from 17/84 to 47/252 on the same fresh outcome. The expected reduction is 1/63 |
| §5.2, S28 | Finite observation laws and costs | First positive expected surplus at 1,048, 612 and 488 future services |

### Interpreting the archive

The data file is `data/study_o.csv`. Each row is a complete independent training block in the original condition. Zero-based block numbers match the manuscript. There are 192 paired parents and four draws per parent in each block. Inference uses 48 units. The 9,216 parents share fitted components within blocks.

- The three prefixes denote the discard policy (`cold`), retention with both corrections (`full`) and retention with gain compensation and steering disabled (`restricted`). Applying the full set of original margins to restricted versus cold is retrospective. The full versus restricted tests on S and T were prespecified.
- W, S and T are mean scores of fresh pupils of teachers A, B and C. The net column is the sum of eight station means after the study's trial charges. Each pass flag is recomputed by subtracting the matched cold outcome and requiring all four gains to exceed 0.01, 0.001, 0.0001 and 0.08, respectively.
- The final three columns count parents with a higher, lower or equal terminal score under the full policy relative to cold. Those counts are separate from the block-level comparison of the two writers.
- The CSV preserves the archive's decimal strings for each reported mean. It projects the original baseline and two writer arms into one row per block. Counts are carried over from the paired terminal summary. The pass flags are derived from these means. The comparison uses the recorded digits before display rounding.
- In the missing-link analysis, compute the two gains within each row before separating the lists. Remove all linking information, including order, common baseline and identifiers. To reconstruct Table 2, keep the full entries of rows 0, 4 and 6 in order and pair them with restricted entries 4, 6 and 0. Leave the other 45 rows alone. This is a hypothetical reconstruction. The recorded pairing is available and unchanged.
- Each row in `reversals.csv` lists a triple and the observed and largest compatible numbers of wins **inside that triple**. The row records existence. It assigns no probability to data loss or to a permutation.

### How to inspect the calculations

`study` forms paired block gains and the binomial test. Its central interval inverts binomial tails numerically. Descriptive intervals use 2.012 standard errors, as in S3. The fee sensitivity holds behavior fixed.

`ordered` optimizes contiguous partitions of the sorted gains by dynamic programming. Within a bin, the correct count is the number of different blocks when identity is disclosed and the larger writer count when identity is hidden. `stab` checks disjoint intervals and rounding sensitivity.

`win_support` counts permutations with a given number of wins using nonattacking rooks on nested rows. For a row of width w the j-th rook has w − j + 1 available columns after j − 1 earlier rooks. Binomial inversion gives the exact number of matchings with each win total. The code verifies the support separately against the cumulative-count bounds in S10. `matching` checks every possible swap and every triple directly.

### Check the unknown-law example

`restart.py` enumerates all three-start paths under six equally likely laws. The first forecast uses one record and the second uses both records. Both predict whether the first two signs of a third record agree. The calculation first sums over laws to obtain each conditional mean. The hidden law only determines the probabilities in the enumeration and the oracle benchmark.

The script verifies that the two losses average 17/84 and 47/252, that the oracle gap after one record is 1/28, and that agreement accuracy stays at 2/3. The law identification rates are 3/4 and 43/48. The script also prints the probabilities of a positive, zero or negative realized gain. This checks the fixed-record example. A separate test solves the posterior decision tree in S23 at price 0.02. It checks the maximum of three records and expected count of 97/48.

### Check the cost of inquiry

`stopping.py` enumerates 64 complete sign records, 729 partial states under both laws, and fixed batches through 1,049 pairs. It checks the bound for longer batches and computes the best stopping threshold at each tested horizon. The script checks the finite certificates and evaluates the optimality formula. S28 supplies the proof for arbitrary interleaved reading. The 488 services are future deployments. At that horizon the optimal strategy uses about 829 individual historical reads in expectation.

## Rebuild the vector figures

The numerical checks above do not require fonts or third-party packages. To draw the figures, install the optional dependency in a separate environment and provide the four Liberation Serif TTF files (Regular, Italic, Bold, BoldItalic). The script checks common font locations and the local `fonts/` directory. You may also set `LIBERATION_DIR` to their containing directory.

```sh
python3 -m pip install -r requirements-figures.txt
python3 -B figures.py
```

Run `reproduce.py` first. Files in `figures/` have the names used by the LaTeX source. Figures 3 and 4 use the block data and Figure 8 uses the calculated horizons. Figures 1 and 6 use the manuscript's finite examples. Figures 2 and 9 illustrate designs. Figures 5, 7 and 10 plot reported summaries of other studies. Identical PDF bytes depend on the local fonts and software.

## Interpretation and reuse

All scores come from synthetic tasks. Study O estimates the effect of permitting revisions. The data support a teaching benefit across two transfers. They leave the effect of a single discovery on the ability to devise new methods unresolved. The two proposed tests in §6.3 remain unrun.

The release supports aggregate analysis and reconstruction of the figures. It excludes training pipelines, fitted models, individual trajectories, protected evaluation sets and the unverified joint outcomes for Study M. The matching bounds concern the exact scores and information assumptions in this archive. The stopping thresholds concern the stated laws and prices. Testing arbitrary models for recursive self-improvement falls outside this release.

AI assistants contributed to the experimental design, implementation, analysis, proofs, documentation, and internal checks. The manuscript describes the contributions and limitations in S29.

For the calculations, use [CITATION.cff](CITATION.cff). For the research, cite William Xu, *Can a Discovery Improve the Next Improver?*, Orchardum (2026).

Software and documentation are provided under the [MIT license](LICENSE). The numerical files in `data/` and `expected/` have separate [CC BY 4.0 terms](data/LICENSE.md). Neither license applies to the preprint. The repository does not include standalone font files.
