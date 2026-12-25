# PointPillars LiDAR 3D object detection on KITTI: six single-run ablations

Six single runs vs their own controls. Combined run: 3-class 3D AP40 Moderate 60.71 → 61.31 (+0.60 pp); training-step time 128.1 → 110.5 ms (−13.7 %).

![CI](https://github.com/Fabrent/pointpillars-kitti-ablation/actions/workflows/ci.yml/badge.svg)

- **Question.** Six historical PointPillars runs (MMDetection3D, KITTI validation split) each changed one or more settings. What does each run change in 3D AP40 and in mean training-iteration time, measured against its own control?
- **Result.** The combined run (cap of 64 points per pillar, L1 box loss with weight 0.25) moved three-class 3D AP40 Moderate from **60.71 to 61.3079**: **+0.60 pp** absolute (exactly +0.5979 pp, but the printed control has only 2 decimals) or **+0.98 %** relative. Mean training-iteration time went from **128.1 to 110.5 ms**: **−17.6 ms** or **−13.7 %** (−13.74 % before rounding).
- **Limit.** There is one run per condition and no recorded seed. The combined run changes three settings at once. So the gain cannot be called significant, and it cannot be assigned to any single parameter. The timing is training-step time, not inference latency. Printed table 11 also disagrees with the log in four cells.
- **Try it.** Download the repository (**Code → Download ZIP**) and unzip it. Then double-click `index.html`: the page runs offline in a browser, with no server, GPU or network. GitHub shows only the HTML source. To check the numbers, run `python -m unittest -v` from the repository root (Python 3.10 or later, standard library only).

![Shipped viewer: a synthetic point cloud stepped through the five stages, then the recorded-results panel](docs/tour.gif)

*Recorded from the shipped `index.html`. The 3D street scene is **synthetic** (not KITTI, no inference) and the boxes are placed by hand. Only the headline numbers and the results panel at the end are recorded results (KITTI AP40 evaluations and training-step times).*

## One-minute walkthrough

1. Open `index.html`. Under **Follow a point through the network**, click **01 Points** to **05 3D boxes**, or use the **←** and **→** buttons. Each stage shows the MMDetection3D module, the tensor shape for `configs/combined.py`, and a synthetic picture in the scene above.
2. Drag the scene to orbit it. When the scene has keyboard focus, the arrow keys rotate it. **−** and **+** zoom, and **Reset view** restores the camera.
3. Go to **Accuracy versus training-step time** and keep *64 points + L1 · Overall · 3D AP40 · Moderate · Logged AP40 (ap40.png)*. The bars compare the control (60.71) with the run (shown as 61.31). The sentence below gives +0.60 pp absolute, +0.98 % relative and 128.1 → 110.5 ms (−13.74 %).
4. Change the class dropdown (*Overall*) to *Cyclist* and the source dropdown (*Logged AP40 (ap40.png)*) to *Printed table*. Moderate jumps to 69.45, and a note with an orange bar lists the four cells where printed table 11 differs from the log.
5. Click a dot in the scatter plot, or a row of the ledger, to select another run. Each point is one run against its own control. Click **Export comparison ↓** to download `kitti-comparison.csv` with the six rows for the selected metric and difficulty.

![Results explorer and ledger of the shipped viewer, default selection](docs/detail.png)

## Architecture: inputs and outputs

The detector stages follow MMDetection3D v1.4.0 with `configs/combined.py`, batch 1. P is the number of non-empty pillars (at most 16,000 when training and 40,000 when testing). Shapes are C × H × W, with H along y and W along x. Formulas and source citations are in [docs/pipeline.md](docs/pipeline.md).

| Stage | MMDetection3D module | Input → output for this configuration |
|---|---|---|
| Points | `LoadPointsFromFile`, `PointsRangeFilter` | KITTI `.bin` scan (not distributed) → N × 4 (x, y, z in m, intensity); points outside x 0–69.12, y ±39.68, z −3–1 m are removed |
| Pillars | `Det3DDataPreprocessor` (hard voxelization) | N × 4 → voxels P × 64 × 4 (zero-padded), coordinates P × 4 as (batch, z, y, x), on a 432 × 496 × 1 grid of 0.16 × 0.16 × 4 m cells |
| Pillar features | `PillarFeatureNet` | P × 64 × 10 decorated points → Linear 10→64, BN, ReLU, max over the 64 point slots → P × 64 |
| Scatter | `PointPillarsScatter` | P × 64 → 64 × 496 × 432 canvas, flat index y·432 + x |
| Backbone | `SECOND` | 64 × 496 × 432 → 64 × 248 × 216, 128 × 124 × 108, 256 × 62 × 54 |
| Neck | `SECONDFPN` | three maps → deconvolutions with strides 1, 2 and 4 → 3 × 128 channels concatenated: 384 × 248 × 216 |
| Head | `Anchor3DHead` | 384 × 248 × 216 → class 18, box 42 and direction 12 channels (6 anchors per cell × 3 classes, 7 box values, 2 direction bins) |
| Boxes | anchors, `DeltaXYZWLHRBBoxCoder`, rotated NMS | 321,408 anchors → top 100 → per-class rotated BEV NMS (score > 0.1, IoU 0.01) → at most 50 boxes (x, y, z_bottom, dx, dy, dz, yaw), scores and labels |

The study tooling has its own inputs and outputs:

| Tool | Inputs | Outputs |
|---|---|---|
| `audit.py` | `data/kitti.csv`, `data/appendix.csv` | Terminal report: each run against its own control (Δ pp, Δ %, Δ time %), the class-mean check, and table 11 against the log |
| `build.py` | `view.html`, both CSV files | `index.html` (deterministic; the tests rebuild it in memory) |
| `index.html` | the embedded data | Charts, ledger and `kitti-comparison.csv` |
| `inspect_config.py` (optional, MMEngine) | `configs/*.py` | Three lines: point cap and box-loss type of each config |
| `tools/capture_media.mjs`, `tools/make_gif.py` (optional) | `index.html` | `docs/tour.gif`, `docs/detail.png` |

## Results

Each run is compared with its own control. Runs 6–9 are car-only detectors evaluated on Car (control 76.15, 93.1 ms per iteration). Runs 10 and 11 are three-class detectors evaluated on Overall, the mean of the three classes (control 60.71, 128.1 ms). Raw scores must not be compared across the two groups.

The formulas are: **Δ pp = run − control** (absolute change, AP points on the 0–100 scale), **Δ % = 100 × (run / control − 1)** (relative change), and the same two formulas for milliseconds. Negative time changes mean shorter training iterations. Source: `data/kitti.csv` (printed tables 6–11). The run 11 log row comes from `data/appendix.csv`, which transcribes [docs/ap40.png](docs/ap40.png). `python audit.py` prints the printed-table rows (Δ pp, Δ %, Δ time %); the log row and Δ ms are checked by `test_audit.py`.

**3D AP40 Moderate**

| Run | Setting | Scope | Control → run | Δ pp (absolute) | Δ % (relative) | ms per iteration, control → run | Δ ms | Δ time % |
|---|---|---|---|---:|---:|---|---:|---:|
| 6 | 0.40 m pillars | Car | 76.15 → 75.40 | −0.75 | −0.98 % | 93.1 → 53.0 | −40.1 | −43.07 % |
| 7 | 0.08 m pillars | Car | 76.15 → 62.37 | −13.78 | −18.10 % | 93.1 → 273.5 | +180.4 | +193.77 % |
| 8 | 64 points per pillar | Car | 76.15 → 76.01 | −0.14 | −0.18 % | 93.1 → 239.1 | +146.0 | +156.82 % |
| 9 | 128 encoder channels | Car | 76.15 → 57.39 | −18.76 | −24.64 % | 93.1 → 101.6 | +8.5 | +9.13 % |
| 10 | L1 loss, weight 0.25 | Overall | 60.71 → 60.38 | −0.33 | −0.54 % | 128.1 → 103.0 | −25.1 | −19.59 % |
| 11 | 64 points + L1, printed table | Overall | 60.71 → 61.31 | +0.60 | +0.99 % | 128.1 → 110.5 | −17.6 | −13.74 % |
| 11 | 64 points + L1, log | Overall | 60.71 → 61.3079 | +0.5979 | +0.98 % | 128.1 → 110.5 | −17.6 | −13.74 % |

The setting labels of runs 6–9 are those of the original report (not included); their configs were not recovered. Run 10's weight 0.25 is taken from the reconstructed config: `configs/l1.py` sets no loss and inherits it from `combined.py`.

**Run 11 by class, 3D AP40 Moderate** (log value against the printed control)

| Class | Control | Run (log) | Δ pp | Δ % |
|---|---:|---:|---:|---:|
| Pedestrian | 46.72 | 48.0751 | +1.3551 | +2.90 % |
| Cyclist | 59.69 | 60.5718 | +0.8818 | +1.48 % |
| Car | 75.74 | 75.2768 | −0.4632 | −0.61 % |
| Overall | 60.71 | 61.3079 | +0.5979 | +0.98 % |

In the log, Overall Easy, Moderate and Hard 3D AP40 are 72.9158, 61.3079 and 57.1220. Against run 10 (L1 loss, weight 0.25, with 32 points), run 11 takes 7.5 ms more per iteration and scores 0.93 pp more. These are single runs, so the differences are observations, not estimated effects.

**Precision.** The control is printed with 2 decimals, so +0.5979 pp is only meaningful as +0.60 pp: the true value lies between +0.588 and +0.603 pp. Times printed to 0.1 ms support −13.7 % (between −13.67 % and −13.81 %).

## A hand-calculable example

The point (10.02, −1.04, 0.30) m with intensity 0.5 is **illustrative**: it is not a KITTI return. Every step uses the numbers in `configs/combined.py`, and `test_audit.py` repeats the calculation.

1. **Range filter.** 0 < 10.02 < 69.12, −39.68 < −1.04 < 39.68 and −3 < 0.30 < 1, so the point is kept.
2. **Pillar indices.**
   - Column = ⌊(10.02 − 0) / 0.16⌋ = ⌊62.625⌋ = **62**.
   - Row = ⌊(−1.04 + 39.68) / 0.16⌋ = ⌊241.5⌋ = **241**.
   - Layer = ⌊(0.30 + 3) / 4⌋ = 0.
   - The coordinate row is (batch 0, z 0, y 241, x 62). Float32 arithmetic gives the same indices.
3. **Pillar centre.** (0.16 × 62 + 0.08, 0.16 × 241 − 39.60, −1.00) = **(10.00, −1.04, −1.00) m**. The pillar spans x 9.92–10.08 m and y −1.12 to −0.96 m. The point's offsets from the centre, (+0.02, 0.00, +1.30) m, are PFN input channels 0–2. The offsets from the pillar mean need the other points of the pillar.
4. **Scatter.** Flat index = 241 × 432 + 62 = **104,174**, so the 64 features of this pillar go to `canvas[:, 241, 62]` of the 64 × 496 × 432 canvas.
5. **Backbone and neck.** Each SECOND stage halves the indices: (241, 62) → (120, 31) → (60, 15) → (30, 7). The point therefore lands in FPN cell **(120, 31)** of the 384 × 248 × 216 map.
6. **Anchors at that cell.**
   - Centre: x = 0.16 + 0.32 × 31 = 10.08 m and y = −39.52 + 0.32 × 120 = −1.12 m.
   - The cell holds six anchors, rows 155,706–155,711 of the 321,408 × 7 anchor matrix.
   - For example, the car anchor is 3.9 × 1.6 × 1.56 m, with bottom z −1.78 m and yaw 0 or 1.57 rad.
7. **Combined-run arithmetic.**
   - Absolute change: 61.3079 − 60.71 = **+0.5979 pp**.
   - Relative change: 0.5979 / 60.71 = **+0.98 %**.
   - Time: 110.5 − 128.1 = −17.6 ms, and 110.5 / 128.1 − 1 = **−13.74 %**.

## What the evidence shows and what it does not

**What it shows**

- The logged 3D AP40 Moderate of the combined run is 61.3079, against a printed control of 60.71.
- The printed mean training-iteration time drops from 128.1 to 110.5 ms.
- In the log, Pedestrian and Cyclist gain and Car loses about half a point.

**What it does not show**

- **No significance, no attribution.** Run 10 changes the box-loss family (Smooth L1 with β = 1/9 becomes L1) and its weight (2.0 becomes 0.25) at the same time. Run 11 also doubles the point cap. No run separates these factors. With one run per condition, run-to-run variation is unknown.
- **Runs do not add up.** Run 8 (64 points) is a car-only detector with a different control, so it cannot be added to run 10. Adding them anyway would predict −0.47 pp and 249.0 ms, against the +0.5979 pp and 110.5 ms observed.
- **Cyclist 69.45 against 60.5718.** Printed table 11 gives 69.45 for Cyclist 3D Moderate. The log gives 60.5718, and 69.45 is the log's Cyclist orientation (AOS) Moderate value. Three checks are consistent with 60.5718 being the 3D value:
  - (48.0751 + 60.5718 + 75.2768) / 3 = 61.3079, which equals the logged Overall. The printed classes average 64.2667, against a printed Overall of 61.31.
  - 3D AP cannot exceed BEV AP at the same IoU threshold, and the printed 69.45 is above the printed BEV 65.77.
  - The printed Easy and Hard values agree with the log.

  A copy error while preparing the table is a hypothesis; the source table is not included. Both values stay in the data. `kitti.csv` keeps 69.45, the viewer defaults to the log for run 11, and `audit.py` prints both.
- **Four cells of table 11 differ from the log, not one.**

  | Cell | Printed | Log |
  |---|---:|---:|
  | Cyclist 3D Moderate | 69.45 | 60.5718 |
  | Cyclist BEV Moderate | 65.77 | 65.7220 |
  | Cyclist AOS Moderate | 68.89 | 69.45 |
  | Overall AOS Moderate | 68.12 | 68.78 |

  The two printed AOS values equal table 10 exactly. Five more cells differ by less than 0.01, consistent with truncation instead of rounding. Because of this, the viewer shows Overall 3D Easy as 72.92 (log) or 72.91 (printed).
- **Suspect cells without a log.**
  - Table 7, Car Hard: AOS 69.67 exceeds 2D AP 69.15. The KITTI evaluator divides AOS by the same denominator as 2D AP and weights each match by a term of at most 1, so AOS cannot exceed 2D AP within one evaluation. At least one of the two printed cells is therefore wrong, or the two come from different evaluations.
  - Table 6, Car: 3D Easy equals BEV Easy (93.83), and 3D AP exceeds 2D AP at all three difficulties. This is atypical.

  Runs 6–10 have no log in this repository, so these cells cannot be checked.
- **The log screenshot has no run identifier.** [docs/ap40.png](docs/ap40.png) is attributed to run 11 because 44 of its 48 cells agree with printed table 11 within 0.01.
- **The timing method is not recorded.** It is not stated whether data loading is included or what window the mean covers. Run 10 is 25.1 ms per iteration faster than its control, although its reconstructed config changes only the box loss. A loss change alone is unlikely to explain that much, so the timing differences should be read with caution.

The complete register, with the resolution of each item, is in [docs/evidence.md](docs/evidence.md).

## Reproduce

From the repository root (Python 3.10 or later; the first three commands use only the standard library):

```sh
python audit.py                              # each run vs its own control, table 11 vs log
python -m unittest -v                        # all checks below
python build.py && git diff --exit-code      # git clone: rebuild index.html; no diff expected
```

In a ZIP copy, which has no git history, compare the SHA-256 of `index.html` before and after `python build.py` instead (`shasum -a 256 index.html`, or `certutil -hashfile index.html SHA256` on Windows).

Optional configuration check in a separate environment. It parses the configs with MMEngine and does not build a model:

```sh
python -m pip install mmengine==0.10.7
python inspect_config.py                     # prints three lines:
# baseline 32 SmoothL1Loss / l1 32 L1Loss / combined 64 L1Loss
```

Optional media regeneration. This needs Node 18 or later, `playwright-core` with a Chromium build, and Pillow. The capture opens `index.html` through `file://` in an offline browser context and fails on any network request or console error. `.media/` is git-ignored.

```sh
PLAYWRIGHT_CORE="$(npm root -g)/playwright-core/index.mjs" CHROMIUM_PATH=/path/to/chromium \
  node tools/capture_media.mjs .media        # frames + docs/detail.png
python tools/make_gif.py .media docs/tour.gif
```

New training runs need MMDetection3D, PyTorch and the KITTI dataset. The commands are in [docs/study.md](docs/study.md). No model was retrained, and no checkpoint was evaluated, for this revision.

## Tests

`python -m unittest -v` runs four offline files in about a second:

- `test_project.py` checks the matrix integrity (144 unique rows), the logged class means and the key settings of `combined.py`.
- `test_evidence.py` checks the time change of run 11, that the two cyclist sources stay distinct, and the per-class changes.
- `test_audit.py` checks the README's key numbers:
  - each run against its own control (Δ pp, Δ %, Δ ms, Δ time %), the shared controls, the exact combined values, their precision bounds and the rounded values in the subtitle;
  - the two cyclist sources, the class means and the 3D ≤ BEV argument;
  - the four table-11 mismatches, the five truncations, the 44 cells that agree within 0.01, and 72.92 against 72.91;
  - the class-mean consistency of printed tables 10 and 11;
  - the physical-consistency flags in tables 6, 7 and 11;
  - the additive prediction from runs 8 and 10 (−0.47 pp, 249.0 ms);
  - the confounders in the three configs, the config values and tensor shapes quoted here, the 0.40 m grid, and the worked example in float32 (indices, pillar span, offsets, scatter index, FPN cell and anchor rows).
- `test_repository.py` checks the SHA-256 of the original data, log images and configs, and that `index.html` is identical to a fresh in-memory build. It also checks that the page loads no network resource, that every relative link and image in the Markdown files exists, the size and width of the GIF, the README headline numbers, the page title, the README title and subtitle, the CI badge, the titles, description and topics recorded in `docs/decisions.md` and `CHANGELOG.md`, and the line-ending rules in `.gitattributes`.

CI (`.github/workflows/ci.yml`) runs the tests, the rebuild with `git diff --exit-code`, and `inspect_config.py` with MMEngine 0.10.7.

## Limitations

- The printed tables and the expanded configuration listing come from an original report that is not included. No training logs are available. Tables 6–10 can only be checked against themselves.
- `configs/combined.py` is a recovered config. `baseline.py` and `l1.py` are reconstructions that inherit everything else from it, including batch size 2 and `use_ground_plane=False`, which differ from the upstream recipe. Whether the historical controls used these values is unknown.
- The four car-only configs were not recovered:
  - A 0.40 m pillar does not divide the recovered x and y ranges (172.8 × 198.4 cells). With the grid rounded to 173 × 198, the SECONDFPN maps would not align (99 × 87 against 100 × 88), so run 6 most likely used a different range or canvas (an inference; its config was not recovered).
  - "128 encoder channels" does not say which module changed.
- There are no seeds, repeats, checkpoints or record of the historical software versions.
- The scene in the viewer is synthetic. No neural network runs in the page (no inference).

## Code structure

| Path | Purpose |
|---|---|
| `audit.py` | Loads the CSV files; `results()`, `compare()`, `relative()`, `time_change()`, `logged()`, `table11_vs_log()`; `audit()` prints the report |
| `build.py` | Renders `index.html` from `view.html` and the CSV files (deterministic) |
| `view.html` | Editable template of the viewer |
| `index.html` | Built offline viewer (committed so it can be opened directly) |
| `inspect_config.py` | Optional MMEngine 0.10.7 check of the three configs |
| `analysis.ipynb` | Notebook walk-through of `audit.py` (stores no outputs) |
| `configs/combined.py` | Recovered three-class config of run 11 |
| `configs/baseline.py`, `configs/l1.py` | Reconstructed control and run-10 configs |
| `data/kitti.csv` | 144 rows transcribed from printed tables 6–11, each with its control value, run value and both timings |
| `data/appendix.csv` | 48 AP40 values of the combined run, transcribed from `docs/ap40.png` |
| `docs/ap40.png`, `docs/ap11.png` | Screenshots of the AP40 and AP11 evaluation output |
| `docs/tour.gif`, `docs/detail.png` | Media recorded from `index.html` |
| `docs/study.md` | Experiment design and the training path |
| `docs/pipeline.md` | Stage table with shapes, formulas and MMDetection3D v1.4.0 source citations |
| `docs/evidence.md` | Evidence register, file hashes and the contradictions register |
| `docs/decisions.md` | Decision records |
| `tools/capture_media.mjs`, `tools/make_gif.py` | Optional media tools |
| `test_*.py` | Unit tests (standard library) |
| `.github/workflows/ci.yml` | Continuous integration |
| `.gitattributes` | Keeps the stored line endings on every platform, so the hash and rebuild checks also pass on Windows clones |
| `CHANGELOG.md` | Version history |

## Next experiments

1. **Separate the factors.** Run a three-class factorial: point cap (32 or 64) × box-loss family (Smooth L1 or L1) × loss weight (2.0 or 0.25), with at least three seeds per cell. Report the mean and spread.
2. **Separate the timings.** Measure inference latency apart from training-step time, on fixed hardware with warm-up, and record how the training-step time is averaged.
3. **Keep the logs.** Save the evaluation log of every run with its config hash. This would let tables 6–10, including the table 7 cell where AOS exceeds 2D AP, be checked as table 11 was.
4. **Recover the car-only configs.** This includes the point-cloud range of the 0.40 m run and the module behind "128 channels".

## References and attribution

- Lang et al., [PointPillars: Fast Encoders for Object Detection From Point Clouds](https://openaccess.thecvf.com/content_CVPR_2019/papers/Lang_PointPillars_Fast_Encoders_for_Object_Detection_From_Point_Clouds_CVPR_2019_paper.pdf), CVPR 2019.
- OpenMMLab, [MMDetection3D](https://github.com/open-mmlab/mmdetection3d), Apache-2.0.
  - `configs/combined.py` follows the MMDetection3D config `pointpillars_hv_secfpn_8xb6-160e_kitti-3d-3class.py`.
  - The pipeline facts in `docs/pipeline.md` cite the v1.4.0 source.
  - `inspect_config.py` uses OpenMMLab MMEngine.
- Geiger et al., [KITTI Vision Benchmark Suite](https://www.cvlibs.net/datasets/kitti/). KITTI is distributed under its own terms of use. No KITTI point clouds, images or model weights are redistributed here.
- The viewer uses no third-party JavaScript libraries.
