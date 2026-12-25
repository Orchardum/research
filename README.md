# The Value of Verification Depends on the Cost of Acting

## Section 9 · Prospective tests of verification and retry policies

William Xu · Orchardum · December 24, 2026

This package reproduces Tables 10 and 11 and Figure 8 in Section 9. It includes the prospective protocol in its original archive, the experimental code, generated records, two table bodies and the coverage figure. The manuscript and third-party benchmark inputs are distributed separately. The earlier archive and program-induction studies have separate materials. No test in this package used a new language model response. No paid API, credentials or network connection are needed for the primary replay.

### Version cited in the paper

The [cited snapshot](https://github.com/Orchardum/research/tree/ea85d698d06d208198f25a5ba1369faea0df8fb2) (`paper-004-v1`) and the locked protocol use the working title *Which Searches Pay Off?* The protocol refers to the proposal in Section 8 of that draft. Section 9 of the submitted paper reports the experiments. The code, protocol, trial records and results are unchanged.

### Code license

The original Python and C++ code is available under the [MIT License](LICENSE). The license excludes the paper, protocol text, data, results, figures and third-party materials. The [font license](src/fonts/OFL.txt) applies separately.

### Read the result

The nine primary frontier signs and eight of nine realized signs agreed with their development forecasts. Only one frontier sign and two realized signs transferred to a second puzzle collection. The original 12 decisions comprise three gains, four screens below target and five open results. S2 is borderline. Gains use equal reservation limits. Both successful Sudoku policies used more placements than direct Medium. D1 lost to the nearest-centroid classifier on its own. These routes share data. A predictor that assigns policy wins only to equal-effort retries also matches all nine primary policy signs in hindsight. The stronger evidence for a costly-verification tradeoff is the digit triplet with a hypothetical perfect check. Neither triplet is a direct evaluation of a learned verifier.

- Start with PROTOCOL.md and work/forecast.json. The predictions were saved before test execution. The original lock manifest digest is d87b0ba838c9ad1df95769064439584750e6916543542d4893ef45b0c339018d. This is an internal lock. The hash checks contents and cannot independently establish chronology. The post-lock scripts for analysis, audit and presentation are outside that manifest. The file PROTOCOL.md records the intended transfer separation. Later overlap detection and sensitivity analysis qualify it.
- results/report.csv gives all routes, bills, forecasts and outcome signs. results/estimates.csv gives all paired endpoints and both types of uncertainty. results/results.json includes the estimated coverage ranges. The forecast knot is an integer from 0 to 64. Divide by 64 to get the price per retry.
- Success measures in data files are fractions. Multiply differences by 100 for percentage points. Costs are reservations. S and T denote early and external, L denotes late and D denotes image. The suffix is retry cost divided by direct Medium cost. The filename prefix test always denotes generated outcomes.
- Each trial array has one row per task in split order after filtering by role and 128 columns for test or 64 for development. L, M and H1/H2/H4 denote success. The field alarm is observable from the first answer. Sudoku node arrays count attempted placements. Scores contain predicted L, M, H and net gain conditional on alarm. The first 64 test columns compare policies. The remaining 64 estimate frontiers. Half-samples can differ slightly in direct Medium rates.
- A gain requires contrast.adjusted_lo above 0. A negative route screen requires bound.adjusted_hi below 0. The two columns contain one-sided percentile endpoints at .05/24 and 1−.05/24. Only these two directions across the 12 routes enter decisions. The other columns are descriptive. The two coverage triplets use marginal 95% batch intervals. The trial-column bootstrap is a separate conditional sensitivity. It resamples columns jointly over tasks within a half. The fitted policies are fixed in all evaluation draws.
- A screening result is conditional on the stated action menu, independent fresh attempts, assumed prices and sampled tasks. It cannot rule out caching, continuation, a different verifier or a different alternative. A positive empirical ceiling alone never establishes a gain.

### Why S2 is marked with an asterisk

The original frozen-price upper endpoint is −0.41495 percentage points for S2. Its decision in the original locked analysis remains Below. We added a post hoc stability check in audit/boundary.py for all four negative decisions. Each of 1,000 paired resamples of trial columns 65–128 recomputes taskwise Low, Medium and retry rates and the fixed-price bound. Each bound is aggregated under the original 20,000 batch draws and the same adjusted upper percentile is recalculated. The price, decisions, data and draw schedule are unchanged.

| Route | Original adjusted upper endpoint (points) | Resamples at or above zero |
|---|---:|---:|
| S2 | −0.415 | 75/1,000 |
| S4 | −16.586 | 0/1,000 |
| L4 | −2.746 | 0/1,000 |
| D4 | −6.489 | 0/1,000 |

These are counts under resampling of existing trial outcomes. They cannot quantify an independent replication probability. No new solver seeds are used in this check. The label in results/results.json is the original decision. The star is a presentation note. The code and outputs of this sensitivity analysis are outside the original lock.

### Run offline

Use Python 3.12 with NumPy. Tested with Python 3.12.16 and NumPy 2.3.5. The optional figure rebuild also uses ReportLab 4.4.10 and the included Liberation Serif fonts under the SIL Open Font License. Run from the extracted directory with assertions enabled. No install is needed if the dependencies are present.

~~~sh
python3 -B verify.py
python3 -B verify.py --figure
~~~

The first command checks the distribution manifest and all original lock entries, creates a temporary work tree, regenerates development forecasts from cached scores, reevaluates policies, recomputes 20,000 paired batch draws and 1,000 trial-column draws, reruns post hoc checks and compares numerical results and the typeset table rows. The second also checks the figure bytes in the tested environment. To compare the table bodies against a separately obtained manuscript source, append --tex followed by the path to main.tex. For a shorter direct entry point, run the next command to write primary results into replayed/.

~~~sh
python3 -B src/offline.py
~~~

This offline path starts from generated outcomes and fixed scores. It does not need benchmark inputs. The offline centroid diagnostic uses the supplied correctness vector. The overlap exclusions use the reported mask audit. Obtain the pinned public files below to recompute those inputs. Scores and split membership are reusable records, not a guarantee of custody.

### Rebuild decision inputs and cross-check the results

Use a separate copy. Keep the distributed work arrays for these steps. The three upstream files are not redistributed. src/inputs.py requests the pinned Git blobs, checks their object IDs and selects the eight puzzle windows. src/prepare.py checks SHA-256 for all three prepared files and reconstructs the exact split. The data were obtained via the GitHub connector. The direct HTTP download path was not end-to-end tested here.

~~~sh
python3 -B src/inputs.py
python3 -B src/prepare.py
python3 -B src/cache.py
python3 -B src/analysis.py
python3 -B src/diagnostic.py
python3 -IB audit/replay.py
python3 -IB audit/extras.py
~~~

The second implementation in audit/replay.py reconstructs features, allocations and overlap from the inputs, uses a primal fractional allocation and separately implements the upfront dynamic program. It checks 166 quantities on the same generated runs. It does not independently repeat the trial generator or establish statistical coverage. The additional comparisons in audit/extras.py, src/diagnostic.py and the unit-return and ratio screens in src/tables.py are post hoc. The uniform comparison chooses the same number of retries from every batch and column among all alarms. The centroid comparator can return the checker's answer, which lies outside the original policy class.

Public inputs are pinned in src/inputs.py and identified in paper references 24–26. Use the following files if downloading manually.

- https://github.com/ralli/sudoku/blob/7ebf82d4a1748797c4eeb610da35f2e5c4b7d36d/data/top1465.txt → work/inputs/top.data
- https://github.com/scikit-learn/scikit-learn/blob/d7914e80432c3d0ae44911ab67b4aeb0e3c2d391/sklearn/datasets/data/digits.csv.gz → work/inputs/digits.csv.gz. E. Alpaydin and C. Kaynak, UCI Optical Recognition of Handwritten Digits, https://doi.org/10.24432/C50P49. We resplit this 1,797-image file by pixels.
- https://github.com/simonmar/parconc-examples/blob/5797f67c2832efacd4fec91a366d537079f3a93b/sudoku17.49151.txt → work/inputs/s17.txt. Keep rows with zero-based indices 6144j through 6144j+255 for j from 0 through 7. Use one LF after each of the 2,048 lines.

All input use and redistribution remain subject to their respective terms.

### Rebuild the raw experimental runs from scratch

For exact replication only, make a fresh directory. Copy src/, audit/, LOCK.sha256 and PROTOCOL.md. Create work/ and results/. Copy work/forecast.json and work/split.json from the distributed record into work/. Do not copy any NPZ files. The generator refuses to overwrite trials. Use a C++17 compiler and the same Python environment.

~~~sh
python3 -B src/inputs.py
python3 -B src/prepare.py
c++ -std=c++17 -O3 src/solver.cpp -o work/solver
for s in early late image
do
    python3 -B src/generate.py dev "$s"
done
python3 -B src/plan.py
shasum -a 256 -c LOCK.sha256
for s in early late image external
do
    python3 -B src/generate.py test "$s"
done
python3 -B src/cache.py
python3 -B src/analysis.py
python3 -IB audit/replay.py
python3 -IB audit/extras.py
python3 -IB audit/boundary.py
python3 -B src/diagnostic.py
python3 -B src/tables.py
python3 -B src/figure.py
~~~

Compare individual NumPy arrays with the originals. Platform differences in floating-point ties or archive headers can affect bytes. Never replace the original lock to make a mismatch pass. src/dev.py also contains an optional pilot sweep. Its exploratory grid outputs are not used by the locked forecast algorithm. The first attempt runs and all budget controls use the frozen files.
