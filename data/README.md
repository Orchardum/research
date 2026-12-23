# Study O · data dictionary

All records describe a controlled synthetic experiment. The sampling unit is one fitted training block. The two CSV files contain block means or summaries across blocks. They do not identify human participants.

## `study_o.csv`

One row per independent block, with 192 paired parents per block and four matched classroom draws per parent. Each parent supplies one lifetime net value. Column order and decimal strings follow the archived means. Preserve the strings and the block links before computing differences.

| Field | Meaning |
| --- | --- |
| `block` | Zero-based common key, from 0 through 47 |
| `cold_*` | First teacher A discards personal revisions and incurs no trial fee |
| `full_*` | A may retain validated revisions with gain compensation and steering |
| `restricted_*` | Same opportunities, charges and downstream neural aid, with both corrections disabled in A's own writer |
| `*_W`, `*_S`, `*_T` | Mean fresh-pupil scores for teachers A, B and C. Higher is better. Each score is one minus half the mean summed squared error across two outputs |
| `*_net` | Sum of eight station means less charged trial uses. The charge for a developed path is 1,440 × 0.00001 |
| `full_pass`, `restricted_pass` | All four within-block gains over cold strictly exceed 0.01, 0.001, 0.0001 and 0.08, in that order. The restricted-versus-cold check is retrospective |
| `T_won`, `T_lost`, `T_tie` | Counts of parents whose terminal score under full is above, below or equal to cold. The three counts sum to 192 |

The two gain lists in §3 are formed *after* subtracting the matched cold score. The lists in the thought experiment have lost all links, including ordering. Removing the block column alone does not simulate that loss. Each of the 48 cold terminal scores uniquely identifies its row. The original pairings remain in this CSV.

## `secondary.csv`

One row per prespecified comparison. `contrast` joins the outcome and the comparison policy with a hyphen. `mean_gain` is the mean across blocks of the full outcome minus the comparison outcome. `above_margin` counts blocks in which the difference strictly exceeds `margin`. A `required` value of 1 marks membership in the ten-test subset. Apply Holm correction to all 18 tails together, then check whether all ten designated tests passed.

The S and T outcomes use fresh pupils of B and C. M uses a common start for a further edit by B. Ta also uses the neural aid for the transfer from B to C. The growth outcome is the change in B's pupil score after an additional assisted edit from B's current state.

| Comparator | Change from the full procedure |
| --- | --- |
| cold | Discard personal revisions |
| simple | Use the restricted writer described above |
| oldwriter | Use the initial writer to propose changes to the current state |
| direct | Practice the task directly instead of evaluating proposed changes through teaching |
| copy | Copy the teacher's state into the recipient |
| cut | Leave B at its initial state |
| ridge | Fit a regularized regression to trial records |
| fixed | Fit a command network blind to the first reading |
| phys | Replace the command sent to the instrument only |
| grid | Use an adaptive analytic controller |
| fixedpost | Use a zero command and analytic correction |

The public block table is sufficient to reconstruct the S-simple and T-simple comparisons. The other 16 contrasts supply aggregate counts and means only. Their significance calculations can be checked, but their underlying scores cannot be reconstructed from these files.

## Generated outputs

- `results/secondary.csv` reports exact and adjusted tail probabilities as fractions, a decimal version of the adjusted probability, and the pass and subset flags.
- `results/summary.json` contains the paired analyses, identification bounds, and stopping costs. Decimal intervals are descriptive unless specifically reported as binomial limits.
- `results/reversals.csv` lists each set of three blocks that permits a majority reversal. The two win counts concern those three blocks alone.

See [data attribution and terms](LICENSE.md).
