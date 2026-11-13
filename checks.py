"""Consistency checks for table_1.csv (the supplementary Table_1.xlsx of the paper).

Needs only NumPy (and openpyxl, if you want check 0 to compare the CSV with the workbook placed in
sources/). Prints numbered observations; every number in README.md comes from this output or from
compare.csv.
"""
import csv
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
with open(HERE / "table_1.csv", newline="", encoding="utf-8") as f:
    ROWS = list(csv.DictReader(f))
N = len(ROWS)


def col(name):
    return np.array([float(r[name]) if r[name] != "" else np.nan for r in ROWS])


def lcomb(n, k):
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def log10_inv_comb(n, k):
    """-log10 of the chance that k ones all rank above (or below) the n - k zeros at random"""
    return lcomb(n, k) / math.log(10)


print("0. the CSV against the workbook")
xlsx = HERE / "sources" / "Table_1.xlsx"
try:
    import openpyxl
    ws = openpyxl.load_workbook(xlsx).active
    cells = [["" if v is None else (repr(v) if isinstance(v, float) else str(v)) for v in r]
             for r in ws.iter_rows(values_only=True)]
    mine = [list(ROWS[0].keys())] + [list(r.values()) for r in ROWS]
    print("   table_1.csv equals sources/Table_1.xlsx cell by cell:", cells == mine)
except Exception as e:                                         # no workbook or no openpyxl
    print("   not run (needs sources/Table_1.xlsx and openpyxl):", type(e).__name__)

# ---------------------------------------------------------------------------------------------
rs = np.random.RandomState(42)
U = rs.random_sample(8000)          # the first 8,000 doubles of the stream (offsets are in doubles)
imm = col("Immature_teratoma")


def separation(v, base=0):
    """offsets (in doubles) of every 84-draw window of the stream in which a single threshold on
    the uniforms separates v == 1 from v == 0, searched over the first 8,000 draws"""
    hits = []
    for s in range(0, len(U) - N + 1):
        u = U[s:s + N]
        one, zero = u[v == 1], u[v == 0]
        if one.max() < zero.min():
            hits.append((s, "u < p", one.max(), zero.min()))
        elif zero.max() < one.min():
            hits.append((s, "u > p", zero.max(), one.min()))
    return hits


print("\n1. Binary columns are cut points of consecutive 84-draw blocks of the same stream")
print("   (column, block start in draws, ones, p must lie in, chance of the separation per window)")
EXPECT = {  # column: block start implied by the replay program (draws used by Age_years end at 108)
    "Sex_Female": 108, "Post_pubertal": 192, "CSF_pleocytosis": 1032, "CSF_protein_elevated": 1116,
    "MRI_abnormal": 1200, "EEG_background_slowing": 1704, "EEG_epileptiform": 1788,
    "EEG_extreme_delta_brush": 1872, "Immature_teratoma": 1956, "Tumor_right": 2040,
    "Relapse": 3196, "Death": 3280}
n_ok = 0
for name, start in EXPECT.items():
    v = col(name)
    hits = [h for h in separation(v) if h[0] == start]
    k = int(v.sum())
    if hits:
        n_ok += 1
        _, kind, a, b = hits[0]
        lo, hi = (a, b) if kind == "u < p" else (1 - b, 1 - a)
        print(f"   {name:24s} start {start:5d}  ones {k:2d}  p in ({lo:.4f}, {hi:.4f})  "
              f"chance 1 in 10^{log10_inv_comb(N, k):.1f}")
    else:
        print(f"   {name:24s} start {start:5d}  NOT separated")
print(f"   {n_ok} of {len(EXPECT)} columns are separated by one cut point at the block the program implies")

print("\n2. AFP_elevated and LDH_elevated use one cut point per Immature_teratoma group")
for name, start in (("AFP_elevated", 2386), ("LDH_elevated", 2470)):
    v, u = col(name), U[start:start + N]
    parts, chance = [], 0.0
    for g, label in ((0, "mature"), (1, "immature")):
        m = imm == g
        one, zero = u[m & (v == 1)], u[m & (v == 0)]
        assert one.max() < zero.min()
        parts.append(f"{label} (n={int(m.sum())}) p in ({one.max():.3f}, {zero.min():.3f})")
        chance += log10_inv_comb(int(m.sum()), int(v[m].sum()))
    print(f"   {name:13s} start {start}: " + "; ".join(parts) + f"; chance 1 in 10^{chance:.1f}")

print("\n3. Ki67_category is two cut points of one block; Ki67_percent is uniform within the category")
cat = np.array([r["Ki67_category"] for r in ROWS])
u0 = U[2218:2302]
cnt = {c: int((cat == c).sum()) for c in ("<20", "20-40", ">40")}
ordered = (u0[cat == "<20"].max() < u0[cat == "20-40"].min()
           and u0[cat == "20-40"].max() < u0[cat == ">40"].min())
print(f"   block 2218-2301 orders the categories: {ordered}; counts {cnt}")
print(f"   cut point 1 in ({u0[cat == '<20'].max():.3f}, {u0[cat == '20-40'].min():.3f}), "
      f"cut point 2 in ({u0[cat == '20-40'].max():.3f}, {u0[cat == '>40'].min():.3f}); "
      f"chance 1 in 10^{(lcomb(84, 34) + lcomb(50, 34)) / math.log(10):.1f}")
pct = col("Ki67_percent")
print("   Ki67_percent range by category:",
      {c: (float(pct[cat == c].min()), float(pct[cat == c].max())) for c in cnt})
inside = all(5 <= p < 19 for p in pct[cat == "<20"]) and all(21 <= p < 39 for p in pct[cat == "20-40"]) \
    and all(41 <= p < 70 for p in pct[cat == ">40"])
print("   all values inside uniform(5, 19), uniform(21, 39), uniform(41, 70):", inside)

print("\n4. Derived columns that need no generator")
sym = sum(col(n) for n in ("Psychiatric", "Seizures", "Movement_disorder", "Speech_dysfunction",
                           "Autonomic_dysfunction", "Central_hypoventilation",
                           "Altered_consciousness", "Sleep_disturbance"))
print("   Symptom_category_count = sum of the 8 symptom columns, rows:",
      int((sym == col("Symptom_category_count")).sum()), "of", N)
res = col("Onset_to_resection_days")
print("   Resection_delay_gt21d = (Onset_to_resection_days > 21), rows:",
      int(((res > 21).astype(float) == col("Resection_delay_gt21d")).sum()), "of", N)
tm, poor = col("Time_to_mRS_leq2_months"), col("Poor_outcome_12m")
print("   Time_to_mRS_leq2_months empty exactly when Poor_outcome_12m = 1:",
      bool((np.isnan(tm) == (poor == 1)).all()), f"({int(np.isnan(tm).sum())} empty, {int(poor.sum())} poor)")
m12 = col("mRS_12m")
print("   Poor_outcome_12m = (mRS_12m > 2), rows:", int(((m12 > 2).astype(float) == poor).sum()), "of", N)
print("   Death = 1 rows:", int(col("Death").sum()), "with mRS_12m =", sorted(int(x) for x in m12[col("Death") == 1]),
      "(highest mRS_12m in the sheet:", int(np.nanmax(m12)), ")")
mri = col("MRI_abnormal")
sites = sum(col(n) for n in ("MRI_Frontal", "MRI_Temporal", "MRI_Hippocampus", "MRI_Brainstem", "MRI_multifocal"))
print("   rows with an MRI site flag but MRI_abnormal = 0:", int(((sites > 0) & (mri == 0)).sum()))

sev, icu = col("Severe_disease"), col("ICU_stay_days")
print(f"   ICU_stay_days: severe mean {icu[sev == 1].mean():.1f}, not severe mean {icu[sev == 0].mean():.1f}")
print("\n5. How the delays depend on outcome (the replay uses these two parameter sets)")
imm_d = col("Onset_to_first_immunotherapy_days")
for name, v in (("Onset_to_resection_days", res), ("Onset_to_first_immunotherapy_days", imm_d)):
    print(f"   {name}: good outcome mean {v[poor == 0].mean():.2f} SD {v[poor == 0].std(ddof=1):.2f};"
          f" poor outcome mean {v[poor == 1].mean():.2f} SD {v[poor == 1].std(ddof=1):.2f}")

print("\n6. The workbook against the paper's own Table 1 and text")
age = col("Age_years")
tum = col("Tumor_max_diameter_cm")


def ms(v, m):
    return f"{v[m].mean():.2f} ± {v[m].std(ddof=1):.2f}"


print(f"   rows: {N} (paper: 82 patients, 45 mature + 37 immature)")
print(f"   Immature_teratoma = 1: {int(imm.sum())} rows, {100 * imm.mean():.1f}% (paper: 37 of 82, 45.1%)")
print(f"   age, mature / immature: {ms(age, imm == 0)} / {ms(age, imm == 1)} (paper: 9.82 ± 2.94 / 10.36 ± 3.08)")
print(f"   age range {age.min()}-{age.max()}; all rows are >= 8 years: {bool((age >= 8).all())}")
print(f"   tumour diameter, mature / immature: {ms(tum, imm == 0)} / {ms(tum, imm == 1)} (paper: 5.18 ± 2.06 / 8.62 ± 2.77)")
print(f"   Ki67_percent, mature / immature: {ms(pct, imm == 0)} / {ms(pct, imm == 1)} (paper: 8.42 ± 5.58 / 35.17 ± 12.06)")
print(f"   Ki67 > 30 %: mature {int((pct[imm == 0] > 30).sum())} of {int((imm == 0).sum())}, "
      f"immature {int((pct[imm == 1] > 30).sum())} of {int((imm == 1).sum())}")
tr = col("Tumor_right")
print(f"   right ovary: {int(tr.sum())} rows (paper: 19 + 22 = 41 of 82)")
print(f"   AFP_elevated: mature {int(col('AFP_elevated')[imm == 0].sum())}, immature {int(col('AFP_elevated')[imm == 1].sum())};"
      f" LDH_elevated: mature {int(col('LDH_elevated')[imm == 0].sum())}, immature {int(col('LDH_elevated')[imm == 1].sum())}")
print(f"   Relapse = 1: {int(col('Relapse').sum())} rows; Death = 1: {int(col('Death').sum())} rows"
      " (paper: 8 recurrences in the abstract, 2 in the Results, no deaths)")
print(f"   paper's recurrence rates on 78 followed patients: 8/78 = {100 * 8 / 78:.1f}%, 2/78 = {100 * 2 / 78:.1f}%")
print("   columns the sheet has that name a neurological clinical course:")
print("     " + ", ".join(c for c in ROWS[0].keys()
                         if c.startswith(("EEG_", "mRS", "CSF_", "Central_", "Seizures", "Psychiatric", "ICU_"))))
print("   columns the paper's text and tables report that the sheet does not have: Norris grade (G1-G3),")
print("     serum AFP in ng/mL, serum LDH in U/L, follow-up time, recurrence-free survival time")
xmls = sorted((HERE / "sources").glob("*.xml"))
if xmls:
    import re
    import xml.etree.ElementTree as ET
    root = ET.parse(xmls[0]).getroot()
    body = " ".join(root.find(".//body").itertext())
    terms = ("EEG", "mRS", "Rankin", "seizure", "cerebrospinal", "CSF", "psychiatric", "delta brush",
             "encephalitis", "NMDA", "hypoventilation", "immunotherapy", "relapse", "pubert", "sleep")
    print("   occurrences in the article body (not its reference list) of: " +
          ", ".join(f"{t} {len(re.findall(t, body, re.I))}" for t in terms))
else:
    print("   (article XML not in sources/, term search skipped)")
