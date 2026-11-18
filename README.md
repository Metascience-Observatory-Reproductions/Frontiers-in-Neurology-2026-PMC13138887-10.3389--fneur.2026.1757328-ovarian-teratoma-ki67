# Reproducing data in "Utility of Ki-67 index combined with alpha-fetoprotein and lactate dehydrogenase in distinguishing mature from immature ovarian teratomas in children" with a random number generator

**Summary**

- **484 cells of the supplementary spreadsheet** `Table_1.xlsx` (the paper's only supplementary file) are reproduced exactly from NumPy's legacy generator, `np.random.seed(42)`: Age_years, Tumor_max_diameter_cm, Ki67_percent (84 each), Time_to_mRS_leq2_months (64), Onset_to_resection_days and Onset_to_first_immunotherapy_days (84 each).
- The six columns are consecutive blocks of one stream, in one program. Fourteen binary columns (including Immature_teratoma) and the Ki-67 categories are cut points of the blocks in between.
- The paper presents the spreadsheet as its data ("The original contributions presented in the study are included in the article/Supplementary material"). It never mentions simulated or random values.
- The sheet does not match the paper's cohort. It has 84 rows (the paper: 82 patients), 28 immature rows (37), a mean age near 14 (about 10), and EEG, CSF, seizure and mRS columns that the article never mentions.

## Paper

Xiazhe Li, Zhiyong Zhong, Yanwei Qi, Yingxin Gong. "Utility of Ki-67 index combined with alpha-fetoprotein and lactate dehydrogenase in distinguishing mature from immature ovarian teratomas in children." *Frontiers in Neurology* 2026; 17: 1757328, published 21 April 2026. [doi:10.3389/fneur.2026.1757328](https://doi.org/10.3389/fneur.2026.1757328) · [Europe PMC](https://europepmc.org/article/PMC/PMC13138887).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

`Table_1.xlsx` has one sheet of 84 rows (ID 1-84) and 43 columns: age, sex, symptom flags, CSF, MRI and EEG flags, `Immature_teratoma`, tumour size, Ki-67, AFP and LDH flags, ICU stay, mRS scores, delays to resection and immunotherapy. `table_1.csv` is the whole sheet, transcribed with the paper's own column names (`python checks.py` confirms it equals the workbook when the workbook is in `sources/`).

What the paper says about its data:

- Data availability statement: "The original contributions presented in the study are included in the article/Supplementary material, further inquiries can be directed to the corresponding author."
- Methods, Study design and population: "All clinical, laboratory, and pathological data were obtained from the hospital's electronic medical record system."
- The cohort: "A total of 82 patients met the inclusion criteria, comprising 45 cases of mature teratoma and 37 cases of immature teratoma confirmed by postoperative histopathology."

Searching the article body for simulat-, random, synthetic, seed, hypothetical and example finds nothing. Nothing in it says the spreadsheet is simulated.

## Finding

```python
import numpy as np

N = 84
rs = np.random.RandomState(42)         # legacy Mersenne Twister, seeded once
U = rs.random_sample                   # one uniform per call (53-bit double)

age = rs.normal(14.1, 2, N)            # Age_years, draws 0-107
U(N)                                   # Sex_Female block (cut point near 0.95)
U(N)                                   # Post_pubertal block (cut point near 0.86)
U(9 * N)                               # symptom columns, 9 blocks
U(N)                                   # CSF_pleocytosis block
U(N)                                   # CSF_protein_elevated block
U(N)                                   # MRI_abnormal block
U(5 * N)                               # MRI site columns, 5 blocks
U(N)                                   # EEG_background_slowing block
U(N)                                   # EEG_epileptiform block
U(N)                                   # EEG_extreme_delta_brush block
immature = U(N) < 0.27                 # Immature_teratoma, draws 1956-2039 (cut point 0.262-0.272)
U(N)                                   # Tumor_right block
z = rs.standard_normal(N)              # draws 2124 onward
tumor = 6.8 + 1.0 * immature + 2.0 * z # Tumor_max_diameter_cm, +1.0 cm if immature

u_cat = U(N)                           # Ki67_category block, draws 2218-2301
category = np.where(u_cat < 0.37, 0, np.where(u_cat < 0.76, 1, 2))   # <20, 20-40, >40
lo = np.array([5.0, 21.0, 41.0])       # lower end of each category's uniform range
hi = np.array([19.0, 39.0, 70.0])      # upper end of each category's uniform range
ki67 = lo[category] + (hi[category] - lo[category]) * U(N)           # Ki67_percent

U(N)                                   # AFP_elevated block
U(N)                                   # LDH_elevated block
U(570)                                 # Severe_disease, ICU stay, mRS and other blocks

# Poor_outcome_12m = 1 for these 20 patient IDs (a conditioning column, not generated here)
poor = np.zeros(N, dtype=bool)
poor[np.array([2, 3, 6, 7, 8, 10, 11, 17, 30, 36, 37, 45, 48, 55, 68, 71, 74, 75, 81, 83]) - 1] = True

time_to = np.full(N, np.nan)
time_to[~poor] = rs.normal(7.4, 2, int((~poor).sum()))    # Time_to_mRS_leq2_months, 64 good outcomes
U(N)                                   # Relapse block
U(N)                                   # Death block
z = rs.standard_normal(N)
resection = np.where(poor, 31.6, 18.4) + np.where(poor, 10.0, 7.0) * z   # Onset_to_resection_days
z = rs.standard_normal(N)
immuno = np.where(poor, 16.4, 9.3) + np.where(poor, 6.0, 4.0) * z        # Onset_to_first_immunotherapy_days

np.set_printoptions(precision=2, suppress=True, linewidth=100)
for name, v in (("Age_years", age), ("Tumor_max_diameter_cm", tumor), ("Ki67_percent", ki67),
                ("Time_to_mRS_leq2_months", time_to), ("Onset_to_resection_days", resection),
                ("Onset_to_first_immunotherapy_days", immuno)):
    print(name, v)
```

- **Normal columns.** Age is `normal(14.1, 2)`; Time_to_mRS is `normal(7.4, 2)` and exists only for the 64 patients with Poor_outcome_12m = 0. The two delay columns use one set of parameters for good outcomes and another for poor outcomes (20 rows).
- **Tumour size** is `normal(6.8, 2)` plus 1.0 cm when Immature_teratoma = 1.
- **Ki-67 percent** is uniform within the row's Ki67_category (<20, 20-40, >40), with the ranges shown above.
- **Stream positions.** Age takes draws 0-107, the Tumor_max_diameter_cm block starts at 2124, Ki-67 at 2218, Time_to_mRS at 3124, Onset_to_resection at 3364 and Onset_to_first_immunotherapy at 3476. `replay.py` is a single program in this order.
- **Conditioning columns** (Immature_teratoma, Poor_outcome_12m, Ki67_category) are read from the sheet as published.
- **The paper never says** the values were simulated.

Run `python replay.py` (NumPy only). It regenerates every cell, writes `compare.csv` and exits non-zero on any mismatch. It prints:

    Age_years: 84 of 84 cells reproduced
    Tumor_max_diameter_cm: 84 of 84 cells reproduced
    Ki67_percent: 84 of 84 cells reproduced
    Time_to_mRS_leq2_months: 64 of 64 cells reproduced
    Onset_to_resection_days: 84 of 84 cells reproduced
    Onset_to_first_immunotherapy_days: 84 of 84 cells reproduced
    484 of 484 cells reproduced.

## Published vs generated values

Rounded as printed in the sheet; `compare.csv` has every cell, with the exact generated value and the difference. The largest difference between a published value and the exact generated one is 0.0499, under half a unit of the last printed digit.

<table>
<tr><th rowspan="2">ID</th><th colspan="2">Age_years</th><th colspan="2">Tumor_max_diameter_cm</th><th colspan="2">Ki67_percent</th><th colspan="2">Time_to_mRS_leq2_months</th><th colspan="2">Onset_to_resection_days</th><th colspan="2">Onset_to_first_immunotherapy_days</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>15.09</td><td>15.09</td><td>4.68</td><td>4.68</td><td>55.87</td><td>55.87</td><td>8.76</td><td>8.76</td><td>19.6</td><td>19.6</td><td>9.5</td><td>9.5</td></tr>
<tr><td>2</td><td>13.82</td><td>13.82</td><td>7.66</td><td>7.66</td><td>9.11</td><td>9.11</td><td></td><td></td><td>37.1</td><td>37.1</td><td>19.7</td><td>19.7</td></tr>
<tr><td>4</td><td>17.15</td><td>17.15</td><td>8.77</td><td>8.77</td><td>28.15</td><td>28.15</td><td>10.37</td><td>10.37</td><td>12.1</td><td>12.1</td><td>8.1</td><td>8.1</td></tr>
<tr><td>83</td><td>17.06</td><td>17.06</td><td>6.73</td><td>6.73</td><td>50.25</td><td>50.25</td><td></td><td></td><td>35.7</td><td>35.7</td><td>16.1</td><td>16.1</td></tr>
<tr><td>84</td><td>13.06</td><td>13.06</td><td>9.42</td><td>9.42</td><td>31.48</td><td>31.48</td><td>2.96</td><td>2.96</td><td>21.6</td><td>21.6</td><td>16.1</td><td>16.1</td></tr>
</table>

Rows 2 and 83 are poor-outcome rows, so Time_to_mRS_leq2_months is empty (no draw is spent on them).

## Supporting observations (`python checks.py`)

1. **Binary columns are cut points of consecutive 84-draw blocks.** In 12 of 12 columns, one threshold on the uniforms separates the ones from the zeros at the block the program implies. Examples: CSF_pleocytosis (42 ones, block starts at draw 1032, p between 0.480 and 0.513), EEG_epileptiform (38 ones, 1788), Immature_teratoma (28 ones, 1956, p between 0.262 and 0.272) and Tumor_right (46 ones, 2040). The chance that a single window separates at random is about 1 in 10^17 to 10^24 for the larger columns; for Sex_Female (3 zeros) and Death (2 ones) it is only 1 in 10^5.0 and 10^3.5.
2. **AFP_elevated and LDH_elevated** use one cut point per Immature_teratoma group (blocks at 2386 and 2470): AFP p between 0.270 and 0.289 for mature and 0.543 and 0.554 for immature rows.
3. **Ki67_category** is two cut points of the block at 2218 (34, 34 and 16 rows), and Ki67_percent lies inside uniform(5, 19), uniform(21, 39) and uniform(41, 70) for all 84 rows.
4. **Derived columns agree with their inputs.** Symptom_category_count is the sum of the 8 symptom columns (84 of 84 rows); Resection_delay_gt21d equals Onset_to_resection_days > 21 (84 of 84); Poor_outcome_12m equals mRS_12m > 2 (84 of 84); Time_to_mRS_leq2_months is empty exactly for the 20 poor outcomes.
5. **The sheet does not match the paper's Table 1.**
   - Rows: 84 against 82 patients. Immature rows: 28 (33.3%) against 37 (45.1%).
   - Age (mature / immature): 14.14 ± 1.76 / 13.39 ± 2.11 against 9.82 ± 2.94 / 10.36 ± 3.08. No row is younger than 8.86 years.
   - Tumour diameter: 7.14 ± 1.89 / 8.20 ± 1.49 against 5.18 ± 2.06 / 8.62 ± 2.77.
   - Ki-67: 27.55 ± 16.50 / 27.01 ± 17.05 against 8.42 ± 5.58 / 35.17 ± 12.06. The two groups are indistinguishable in the sheet.
   - Right ovary: 46 rows against 41 of 82.
6. **Columns on each side that the other lacks.** The sheet has EEG, CSF, seizure, psychiatric, mRS and ICU columns; none of EEG, mRS, seizure, CSF, psychiatric, immunotherapy, relapse or sleep occurs in the article body. The paper reports Norris grade, serum AFP and LDH values and follow-up times that the sheet does not contain.
7. **Outcomes.** The sheet has 7 relapses and 2 deaths, the latter with mRS_12m of 1 and 2 (the sheet's highest mRS is 5). The paper reports 8 recurrences (10.3%) in its Abstract, 2 (2.6%) in the Results ("During this period, 2 patients (2.6%) experienced tumor recurrence") and no deaths. Both rates are out of 78 followed patients.

## Not explained

- **Symptom, MRI-site and outcome columns.** The 8 symptom columns, the 5 MRI site columns, Severe_disease, ICU_stay_days, Second_line_immunotherapy, Poor_outcome_12m, mRS_12m and mRS_6m are not reproduced. The symptom columns are not single cut points of any block tested, and ICU_stay_days differs by severity (mean 11.6 days if severe, 2.8 otherwise; `checks.py`). They may depend on other columns in ways not found. The 756 draws before CSF_pleocytosis and the 570 before Time_to_mRS belong to them.
- **Cut points are fitted.** The probabilities p in observations 1-3 are read from the data, so those columns are consistent with the stream but are not counted as reproduced cells.
- **Why the sheet and paper differ.** The file may be a placeholder, or belong to another manuscript, or the paper's analysis may use data not deposited. Nothing here distinguishes these.

## Open checks

- A dissertation, preprint or conference version by the same authors was not searched for.
- The workbook is the PMC Open Access copy; the publisher's copy was not compared.
- The paper's own statistics (AUCs, odds ratios, hazard ratios) cannot be recomputed: the sheet has no AFP or LDH values and no follow-up times.

## Technical notes

- Stream positions are in raw 53-bit doubles of the legacy Mersenne Twister. A normal draw uses polar pairs of doubles, with rejected pairs skipped (Age uses 84 normals in draws 0-107; the Tumor_max_diameter_cm block starts with one rejected pair at 2124). Blocks of 84 uniforms follow each other from draw 108 to 2123, and again from 2218.
- The "Generator details" table below counts standard-normal values instead, as the screen does: its position 2454 for Time_to_mRS_leq2_months is draw 3124 here. The screen's blocks F1B3 and F1B4 are the 12 rows in which the two delay columns happen to follow one fitted line (rows 57-68, all good outcomes in the screen's fit); this repo's two parameter sets cover all 84 rows.
- `Time_to_mRS_leq2_months` is drawn as 64 normals, so it has fewer draws than the other 84-row columns.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-11).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table_1.xlsx [Sheet1], column 'Age_years' | `np.random.seed(42)`, then `np.random.normal(14.1, 2, 84)` | — | 0–83 | 84 of 84 |
| F1B2 | Table_1.xlsx [Sheet1], column 'Time_to_mRS_leq2_months' | `np.random.seed(42)`, then `np.random.normal(7.4, 2, 2518)` | — | 2454–2517 | 64 of 64 |
| F1B3 | Table_1.xlsx [Sheet1], column 'Onset_to_resection_days' | `np.random.seed(42)`, then `np.random.normal(18.4, 7, 2725)` | — | 2713–2724 | 12 of 12 |
| F1B4 | Table_1.xlsx [Sheet1], column 'Onset_to_first_immunotherapy_days' | `np.random.seed(42)`, then `np.random.normal(9.3, 4, 2809)` | — | 2797–2808 | 12 of 12 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `table_1.csv` | the supplementary sheet, transcribed (84 rows, 43 columns) |
| `replay.py` | regenerates the 484 cells with NumPy only; writes `compare.csv` |
| `compare.csv` | published, generated and diff for each reproduced cell |
| `checks.py` | cut-point tests, derived columns, comparison with the paper |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "The author(s) declared that financial support was received for this work and/or its publication. This work was supported by Hebei Provincial Health Commission Research Project (NO: 20242273)."
