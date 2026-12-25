# Evidence register

This page lists what each file in the repository is, how much weight it can carry, and how each issue found by an independent review on 2026-12-25 (not included in this repository) was resolved.

## Evidence classes

| Class | Meaning |
|---|---|
| **Experimental evidence** | Recorded output of an evaluation run |
| **Recovered** | Transcribed from historical material that is not in this repository (the original report) |
| **Reconstruction** | Written later to approximate a historical setup |
| **Synthetic / illustrative** | Generated or hand-placed content that is not a measurement |
| **Tooling / documentation** | Code and text that derive or explain the above |

## Files

| File | Class | Notes |
|---|---|---|
| `docs/ap40.png` | Experimental evidence | Cropped screenshot of the AP40 evaluator output. It has no run name, config, date or checkpoint. Its attribution to run 11 is an inference: 44 of 48 cells agree with printed table 11 within 0.01, and its Overall 3D Moderate (61.3079) rounds to the printed 61.31. |
| `docs/ap11.png` | Experimental evidence | Screenshot of an AP11 evaluator output, presumably from the same evaluation as `docs/ap40.png`; it has no run identifier either. It is not used by any calculation. |
| `data/appendix.csv` | Recovered | 48 values, the first (strict) threshold block per class: 0.50 for pedestrians and cyclists, 0.70 for cars, plus Overall. All 48 cells match an independent transcription of `docs/ap40.png` made during that review. AOS has 2 decimals because the evaluator prints it that way. |
| `data/kitti.csv` | Recovered | 144 rows transcribed from printed comparison tables 6–11, each with its control value, run value and both timings. The tables are not in the repository, so they can only be checked for internal consistency. |
| `configs/combined.py` | Recovered | Formatted transcription of the expanded three-class config of run 11. The listing it came from is not included. It parses with MMEngine 0.10.7 and matches the upstream recipe except for four settings (see [pipeline.md](pipeline.md)). |
| `configs/baseline.py` | Reconstruction | Three-class control: 32 points per pillar, Smooth L1 (β = 1/9) with weight 2.0. Everything else is inherited from `combined.py`. |
| `configs/l1.py` | Reconstruction | Run 10: 32 points per pillar. It sets no loss, so it inherits L1 with weight 0.25 from `combined.py`; that weight was not recovered for run 10. |
| Scene in `view.html` / `index.html` | Synthetic / illustrative | Deterministic point cloud (seed 373, 19,460 points) and hand-placed boxes, labelled "SYNTHETIC SCENE · NOT KITTI · NO INFERENCE". The display grid is 0.32 units, not 0.16 m. |
| Charts, ledger and CSV in `index.html` | Tooling over recovered and experimental data | They show only values from `data/kitti.csv` and `data/appendix.csv`. No synthetic value reaches them. |
| `docs/tour.gif` | Mixed, labelled | Recorded from the shipped `index.html` by `tools/capture_media.mjs`. The first 9 frames show the synthetic scene with its label. The last 3 show the recorded-results panel. |
| `docs/detail.png` | Rendering of recorded data | Screenshot of the results panel and ledger in the default state |
| Worked example point (10.02, −1.04, 0.30) | Synthetic / illustrative | Used in the README, in [pipeline.md](pipeline.md) and in `test_audit.py` |
| `audit.py`, `build.py`, `inspect_config.py`, `analysis.ipynb`, `test_*.py`, `tools/*` | Tooling | Deterministic calculations over the files above |
| `README.md`, `CHANGELOG.md`, `docs/*.md`, `.github/workflows/ci.yml`, `.gitattributes`, `.gitignore` | Tooling / documentation | Text and repository configuration. The numbers they quote are checked by `test_audit.py` and `test_repository.py`. |

## SHA-256 of the original files

The tests (`test_repository.py`) fail if any of these files changes.

| File | SHA-256 |
|---|---|
| `data/kitti.csv` | `3c74c7a23a904c239266d33ac1a71ad7c628ec83cf8ecbccd2f8b19b0d10df4c` |
| `data/appendix.csv` | `a1181af184225ba0406cd25996846e45321299cdd23fe92b82c814b28e721216` |
| `docs/ap40.png` | `158344a855db313cbfe9d04523fc02094153ea5bae57942b9d34c987aff90c3d` |
| `docs/ap11.png` | `1cf45b4071cbfda75ad7655a358ac34fe664a67d1bc765078d6d3c50928ebc48` |
| `configs/combined.py` | `a5e14226bb501d6fdc48859762b8af83cfcccf17af7dd086454a865b9a9dddbf` |
| `configs/baseline.py` | `ef3601a225429e1206511b17ef8352276d9d05409d23f7e73e39331775138bdb` |
| `configs/l1.py` | `0a4edcfdb7b9983ddd6312c9042f411d906dd639709ab4759f7bac9c447caf4c` |

## Data findings (kept in the data, documented here)

None of the cells below was edited. Each is checked by `test_audit.py`.

| Finding | Evidence | Status |
|---|---|---|
| Printed table 11 differs from the log in four cells: Cyclist 3D Moderate 69.45 vs 60.5718, Cyclist BEV Moderate 65.77 vs 65.7220, Cyclist AOS Moderate 68.89 vs 69.45, Overall AOS Moderate 68.12 vs 68.78 | `table11_vs_log()` in `audit.py` | Both sources kept. The viewer defaults to the log for run 11 and shows a note when the printed table is selected. |
| 69.45 is the log's Cyclist AOS Moderate value | `docs/ap40.png`, `data/appendix.csv` | A copy error during table preparation is a hypothesis; the printed AOS cells equal table 10. The source table is not included. |
| The printed table-11 class means fail at BEV, 3D and AOS Moderate (69.97 vs 69.95, 64.2667 vs 61.31, 68.5967 vs 68.12) | Class mean against Overall, tolerance 0.01 | These are exactly the cells affected by the four mismatches. Tables 10 and 11 are otherwise consistent. |
| Five table-11 cells differ from the log by less than 0.01 (Pedestrian BEV Moderate, Cyclist bbox Easy, Car 3D Moderate, Overall BEV Moderate, Overall 3D Easy) | The log truncates to the printed value | Consistent with truncation instead of rounding. The printed table mixes both rules. |
| Table 7, Car Hard: AOS 69.67 > 2D AP 69.15 | Within one evaluation, AOS ≤ 2D AP: the same denominator, with each match weighted by at most 1 | At least one of the two cells is wrong, or they come from different evaluations. There is no log to check which. |
| Table 6, Car: 3D Easy = BEV Easy (93.83); 3D AP > 2D AP at Easy, Moderate and Hard | Atypical, not impossible | Unverifiable without a log |

## Contradictions register

Item IDs are that review's identifiers, kept for traceability; each row restates the issue in full: 7.x signs, units, rounding and labels; 8.x contradictions and unverifiable claims; K key findings; F notes from reading the MMDetection3D v1.4.0 source (summarised in [pipeline.md](pipeline.md)); S synthetic-content labelling. Quoted phrases come from earlier versions of this repository (see the git history).

| # | Issue | Resolution |
|---|---|---|
| 7.1 | `audit.py` printed "time saved" = 100·(1 − run/control), the opposite sign to every other file | **Fixed.** `audit.py` now prints "delta time" = 100·(run/control − 1) and offers `time_change()`. The old value is the negative of the new one. |
| 7.2 | One quantity had four labels; the relative AP change was never given; the hero set pp next to % | **Fixed.** "pp" now always means absolute and "%" relative. The README gives both (+0.5979 pp, +0.98 %). The viewer hero is labelled "absolute" and "relative", the ledger says "Δ pp", and the result sentence gives both. |
| 7.3 | −13.74 % and +0.5979 carry more digits than the inputs support | **Qualified.** The exact values are kept so that the arithmetic can be reproduced. The README result line and its "Precision" paragraph also give +0.60 pp (between +0.588 and +0.603) and about −13.7 % (between −13.67 % and −13.81 %). |
| 7.4 | Run 11 Overall 3D Easy shows 72.92 (log) or 72.91 (printed) | **Documented** in the README: the printed table truncates here. |
| 7.5 / 8.17 | The README told readers to switch "from Printed tables to Appendix B log", the reverse of the viewer default | **Fixed.** The walkthrough starts from the default (log) and switches to "Printed table". |
| 7.6 / 8.16 | Run 10 was called "L1 regression" and "L1 alone", which hid that its loss weight also changes (2.0 → 0.25) | **Fixed.** It is now "L1 loss, weight 0.25" in the README and "L1 loss (weight 0.25)" in the viewer and CSV. The weight is the value in the reconstructed `configs/l1.py`. |
| 7.7 | One PNG had four names, and "Appendix B" was never defined | **Fixed.** It is now called "logged AP40 (`docs/ap40.png`)" everywhere; the viewer option reads "Logged AP40 (ap40.png)". |
| 7.8 | "432 × 496 cells" next to "64 × 496 × 432" with no axis order | **Fixed.** The viewer now shows "432 × 496 cells (x × y)" and "Channels × rows (y) × columns (x)". |
| 7.9 | The viewer heading "Accuracy versus training cost" sat over per-iteration time, although total training cost was not measured | **Fixed.** The heading is now "Accuracy versus training-step time". |
| 7.10 / 8.18 | The viewer said "each pillar holds twice as many points", but 64 is a zero-padded cap: the cap doubles, the occupancy does not | **Fixed.** The viewer now says that the cap doubles from 32 to 64, that extra points are dropped and that emptier pillars are zero-padded. |
| 7.11 | The CSV had no control time; `source` described only the run value | **Fixed.** The CSV adds `delta_rel_pct` and `baseline_ms`, and renames `source` to `run_source` (the control is always the printed table). |
| 7.12 | ASCII "-" in computed viewer strings | **Mostly fixed.** Displayed values now use U+2212. The CSV keeps ASCII "-" so that it stays machine readable. The scatter tick labels still use ASCII. |
| 7.13 | The notebook was called the "Results notebook" and an independent check, but it stores no outputs and imports `audit.py` | **Fixed.** The README calls it a "notebook walk-through (stores no outputs)", and its text was corrected (8.19). |
| 8.1 | `docs/study.md` cited "Sections 5.3.1 and 5.3.2" and the "reversed captions" of the original report, which is not included | **Removed.** Which runs tables 6 and 7 hold is now listed as not verifiable; the mapping is consistent with the timing direction only (53.0 vs 273.5 ms). |
| 8.2 | `docs/study.md` said the reconstructed configs implement the "controls described in chapter 4" of the original report, which is not included | **Rephrased.** They are reconstructions that inherit everything else from `combined.py`. |
| 8.3 | `docs/study.md` mentioned "the reported 2.03% figure", whose source is not included | **Removed.** A search over single cells and simple means of tables 6–11 found only table 7 Car AOS Easy at −2.03 pp, an unrelated coincidence. |
| 8.4 | `docs/study.md` said "The expanded configuration in Appendix A was transcribed and formatted", and the README called `combined.py` a "formatted transcription", but that listing is not included | **Rephrased.** `configs/combined.py` is a recovered transcription of a listing in the original report (not included). Its fidelity cannot be verified; it parses and is internally consistent. |
| 8.5 | "Raw evaluation log" / "Appendix B is the logged AP40 output": the screenshot was named after an appendix that is not included and presented as the log of run 11 | **Qualified.** It is a cropped screenshot without a run identifier; attributing it to run 11 is an inference. |
| 8.6 | `docs/study.md` said "Scores in the README use log precision rounded to two decimals", but the README prints 4-decimal log values and runs 6–10 have no log | **Removed.** It was stale. |
| 8.7 | `docs/study.md` said "The explorer uses the log for all combined scores", but the viewer also offers the printed table | **Corrected.** That is only the default; "Printed table" can be selected. |
| 8.8 | `docs/study.md` contrasted the config with "the discussion referring to classification" in the original report, which is not included | **Removed.** |
| 8.9 / F9.5 | "'160e' … the effective schedule specifies 80" presented the folder name as a contradiction | **Corrected.** 80 epochs × `RepeatDataset(times=2)` = 160 passes, so "160e" is consistent. "8xb6" is the part that does not match (batch 2). |
| 8.10 | `docs/study.md` mentioned "earlier SECOND example notebooks", which are not included | **Removed.** |
| 8.11 | "Reconstructed controls based on the recorded settings": the recorded settings are not included | **Rephrased.** The values that `baseline.py` and `l1.py` set explicitly match the upstream MMDetection3D defaults: 32 points per pillar in both, and Smooth L1 (β = 1/9, weight 2.0) in `baseline.py`. `l1.py` sets no loss, so it inherits L1 with weight 0.25 from `combined.py`; that weight was not recovered for run 10. |
| 8.12 / F9.1 | The README said "Starting at the grid origin explains why the tensor stores height 496 before width 432", which gives the wrong reason | **Corrected.** The order comes from the C × H × W layout (H = y = 496, W = x = 432) and the flat index y·432 + x. |
| 8.13 | 69.45 was presented as the only discrepancy | **Fixed.** All four mismatches are listed in the README, in the viewer note and in the tests. |
| 8.14 | The README described "144 paired records transcribed from comparison tables 6–11" without saying that those tables are not included | **Kept and qualified.** The count is right, but the tables are not included and tables 6 and 7 hold suspect cells (see Data findings). |
| 8.15 | The README called `audit.py` and the notebook "Independent checks for paired changes and the logged class mean", but the notebook imports `audit.py`, and neither checked the other table-11 mismatches | **Reworded.** The tests now check the mismatches, the class means and the physical consistency. |
| 8.19 | The notebook said the log "resolves" the cyclist discrepancy | **Fixed.** It now says "supports". |
| 8.20 | The timing was called "mean step" / "mean training iteration time" without saying how it was measured | **Qualified.** The measurement method is not recorded; see the README and the list below. |
| 8.21 | The setting names of tables 6–9 ("0.40 m pillars", "128 encoder channels") were given without their configs | **Qualified.** They are the original report's labels (not included); the car-only configs were not recovered. A 0.40 m pillar does not divide the recovered range, and "128 channels" does not name a module. |
| K9 | Privacy of the published content | **Checked.** Tracked files, images (pixels and metadata), notebook metadata and commit identities contain no personal data. |
| K10 | The GIF did not match the shipped viewer | **Fixed.** `docs/tour.gif` and `docs/detail.png` were regenerated from `index.html` with `tools/capture_media.mjs` and `tools/make_gif.py`. The orphan `docs/preview.png` was removed. |
| F9.2, F9.3 | The README and the viewer called the FPN shape "nominal", and the viewer spoke of "class-specific anchors" | **Fixed.** The shape is exact (384 × 248 × 216), and every anchor scores all three classes. |
| F9.4 | The README described `combined.py` as changing only the point cap and the loss, but against upstream v1.4.0 it changes four settings | **Fixed.** [pipeline.md](pipeline.md) lists all four, including `use_ground_plane=False` and batch size 2. |
| S | Synthetic content was weakly labelled: the GIF had a small, low-contrast overlay and no caption next to it, and the README worked example was not marked as hypothetical | **Fixed.** The in-page badge, which the GIF shows, reads "SYNTHETIC SCENE · NOT KITTI · NO INFERENCE", and the caption under the GIF says the same. The worked example is labelled illustrative. |

## Not verifiable from this repository

- The printed tables 6–11, and which runs tables 6 and 7 hold.
- That `docs/ap40.png` and `docs/ap11.png` belong to run 11.
- The fidelity of `configs/combined.py` to the original listing, and why it sets `use_ground_plane=False`.
- Whether the historical control and run 10 used the reconstructed settings.
- The four car-only configs.
- The evaluation split of runs 6–10 (only the loaders of `configs/combined.py` were recovered).
- How mean training-iteration time was measured: data time, averaging window and hardware.
- Seeds, repeats, checkpoints, and the MMDetection3D, MMCV and PyTorch versions of the historical runs.
