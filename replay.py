"""Regenerate the numeric columns of the supplementary Table_1.xlsx (table_1.csv) from one
NumPy legacy random stream, seed 42, and compare every cell with the published value.

Only NumPy is needed. The stream is drawn once, in the order below, as one program
(`np.random.seed(42)` followed by the calls shown). Draws that are not reproduced cell by cell
(binary and symptom columns, ICU stay, mRS) are consumed as blocks of uniforms so that the
stream position of every later block is right; checks.py tests those columns separately.

Writes compare.csv (published, generated, diff for each reproduced column) and exits non-zero
unless every claimed cell equals round(generated, printed decimals).
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 84

with open(HERE / "table_1.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == N


def col(name, cast=float):
    return [None if r[name] == "" else cast(r[name]) for r in rows]


imm = np.array(col("Immature_teratoma"))          # conditioning columns are read as published
poor = np.array(col("Poor_outcome_12m"))
kcat = [r["Ki67_category"] for r in rows]

rs = np.random.RandomState(42)
U = rs.random_sample                              # one uniform per call, 53-bit double

# --- the program ------------------------------------------------------------------------------
age = rs.normal(14.1, 2, N)                       # Age_years                   (draws 0-107)
U(N)                                              # Sex_Female                  threshold ~0.95
U(N)                                              # Post_pubertal               threshold ~0.86
U(9 * N)                                          # symptom columns             (not reproduced)
U(N)                                              # CSF_pleocytosis
U(N)                                              # CSF_protein_elevated
U(N)                                              # MRI_abnormal
U(5 * N)                                          # MRI site columns            (not reproduced)
U(N)                                              # EEG_background_slowing
U(N)                                              # EEG_epileptiform
U(N)                                              # EEG_extreme_delta_brush
U(N)                                              # Immature_teratoma           threshold ~0.27
U(N)                                              # Tumor_right
z = rs.standard_normal(N)
tumor = 6.8 + 1.0 * imm + 2.0 * z                 # Tumor_max_diameter_cm, +1.0 cm if immature
u_cat = U(N)                                      # Ki67_category (cut points in checks.py)
u_ki = U(N)
lo = {"<20": 5.0, "20-40": 21.0, ">40": 41.0}
hi = {"<20": 19.0, "20-40": 39.0, ">40": 70.0}
ki67 = np.array([lo[c] + (hi[c] - lo[c]) * u for c, u in zip(kcat, u_ki)])   # uniform(lo, hi)
U(N)                                              # AFP_elevated
U(N)                                              # LDH_elevated
U(570)                                            # Severe_disease ... mRS, ICU (not reproduced)
time_to = rs.normal(7.4, 2, 64)                   # Time_to_mRS_leq2_months (the 64 good outcomes)
U(N)                                              # Relapse
U(N)                                              # Death
z = rs.standard_normal(N)
resection = np.where(poor == 1, 31.6, 18.4) + np.where(poor == 1, 10.0, 7.0) * z
z = rs.standard_normal(N)
immuno = np.where(poor == 1, 16.4, 9.3) + np.where(poor == 1, 6.0, 4.0) * z

# --- compare ----------------------------------------------------------------------------------
good = [i for i in range(N) if poor[i] == 0]
COLS = [  # name, generated per row (None where the cell is empty), decimals
    ("Age_years", list(age), 2),
    ("Tumor_max_diameter_cm", list(tumor), 2),
    ("Ki67_percent", list(ki67), 2),
    ("Time_to_mRS_leq2_months", [time_to[good.index(i)] if i in good else None for i in range(N)], 2),
    ("Onset_to_resection_days", list(resection), 1),
    ("Onset_to_first_immunotherapy_days", list(immuno), 1),
]
out = [{"ID": r["ID"]} for r in rows]
failures = 0
summary = []
for name, gen, dec in COLS:
    pub = col(name)
    tol = 0.5 * 10 ** -dec + 1e-9
    ok = n = 0
    for i, (p, g) in enumerate(zip(pub, gen)):
        if p is None and g is None:
            out[i].update({f"{name}_published": "", f"{name}_generated": "", f"{name}_diff": ""})
            continue
        n += 1
        d = p - g
        ok += abs(d) <= tol
        out[i].update({f"{name}_published": rows[i][name], f"{name}_generated": repr(float(g)),
                       f"{name}_diff": "0" if d == 0 else f"{d:.2e}"})
    failures += n - ok
    summary.append(f"{name}: {ok} of {n} cells reproduced")
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print("\n".join(summary))
total = sum(int(s.split(": ")[1].split(" of ")[1].split()[0]) for s in summary)
print(f"{total - failures} of {total} cells reproduced.")
sys.exit(1 if failures else 0)
