# Decision records

## 1. Title

- **Context.** The title should state the question that the evidence can answer, without claiming significance, inference speed or retraining.
- **Options.**
  1. What do six PointPillars runs on KITTI really show? Accuracy versus training-step time, audited against the log
  2. PointPillars ablations on KITTI: six single runs, matched controls and an audited 3D AP40 log
  3. From LiDAR points to oriented boxes: tracing PointPillars in MMDetection3D and auditing six KITTI runs
- **First decision.** Option 1. It asks the question directly, names both measured quantities (3D AP40 and training-step time) and says that the numbers were audited against the log.
- **Revised 2026-12-25: search-friendly title (owner request).**
  - **Reason.** Keyword-first: the terms people search for (PointPillars, LiDAR, 3D object detection, KITTI) lead the title. MMDetection3D is named in the description and the topics. GitHub topic counts measured on 2026-12-25: lidar 4,037, point-cloud 3,297, 3d-object-detection 328, kitti 271, pointpillars 41.
  - **README H1.** "PointPillars LiDAR 3D object detection on KITTI: six single-run ablations".
  - **Subtitle** (the first line under the H1). "Six single runs vs their own controls. Combined run: 3-class 3D AP40 Moderate 60.71 → 61.31 (+0.60 pp); training-step time 128.1 → 110.5 ms (−13.7 %)."
  - **Viewer title** (`<title>` of `view.html` and `index.html`). "PointPillars KITTI ablations | 3D AP40 vs training-step time".
  - **Repository name.** `pointpillars-study` was renamed to `pointpillars-kitti-ablation` (same owner). GitHub redirects the old URLs with HTTP 301. The CI badge uses the new name.
  - **Topics** (19). pointpillars, kitti, kitti-dataset, 3d-object-detection, 3d-detection, object-detection, lidar, lidar-point-cloud, lidar-object-detection, point-cloud, birds-eye-view, mmdetection3d, openmmlab, ablation-study, autonomous-driving, deep-learning, computer-vision, data-visualization, python.
- **Consequences.** The question of the first title is now the README's **Question** line. The subtitle gives the result at the precision the inputs support (+0.60 pp, −13.7 %), and the README states the exact values and their limits right below it. `test_repository.py` checks the H1, the subtitle, the viewer title and the badge URL, and that this record and `CHANGELOG.md` quote the same values.

## 2. GitHub description

- **First decision.** "Six single-run PointPillars ablations on KITTI (MMDetection3D): 3D AP40 vs training-step time against matched controls, with an offline explorer." (145 characters)
- **Alternative.** Mentioning the +0.60 pp gain was rejected: without context it reads as an established improvement.
- **Revised 2026-12-25 (owner request; set on GitHub).** "LiDAR 3D object detection with PointPillars on KITTI (MMDetection3D): six single-run ablations, AP40 vs training-step time, table-vs-log audit, offline explorer" (160 characters). "Table-vs-log audit" is the cell-by-cell comparison of printed table 11 with the logged AP40 output (`docs/ap40.png`, transcribed in `data/appendix.csv`).

## 3. Reduced scope for this revision

- **Context.** The goal of this revision is that the repository reads correctly on GitHub.
- **Decision.** Rewrite the README and docs, fix wrong or misleading statements wherever they appear, extend the tests, add CI and regenerate the media. The viewer layout, features and data stay as they were; only strings shown to be wrong or misleading change.
- **Alternatives.** A full viewer redesign (CSP, keyboard help, per-stage calculator and a browser test suite) was deferred.
- **Consequences.** The viewer still has no Content-Security-Policy and no automated browser test in the repository. The media capture script is the only browser automation.

## 4. Remove `README.html`

- **Context.** `README.html` was a hand-made copy of the README. GitHub renders `README.md`, and nothing regenerated the copy.
- **Decision.** Delete it.
- **Consequences.** There is one source of truth. Readers who work offline can open `README.md` in any Markdown viewer.

## 5. Regenerate the media from the shipped viewer

- **Context.** The previous `docs/tour.gif` was not recorded from the shipped page: its overlay text differed from `view.html`. `docs/preview.png` was no longer referenced.
- **Decision.**
  - `tools/capture_media.mjs` records frames from `index.html` through `file://`, in an offline browser context that aborts and fails on any network request.
  - `tools/make_gif.py` assembles them deterministically, with one adaptive palette, a loop, 6–10 s, 960–1100 px width and at most 3 MB.
  - `docs/detail.png` comes from the same run.
  - `docs/preview.png` was removed.
  - The synthetic-scene label was made larger and framed so that it stays legible in the GIF.
- **Consequences.** The media now match the page. Regenerating them needs Node, `playwright-core` with Chromium, and Pillow. These tools are optional.

## 6. Keep both cyclist values

- **Context.** Printed table 11 gives 69.45 for Cyclist 3D Moderate, while the log gives 60.5718.
- **Decision.** `data/kitti.csv` is not edited. The viewer defaults to the log for run 11 and offers the printed table. `audit.py` prints both, and the tests check both.
- **Consequences.** Every derived number names its source. The four mismatches are listed wherever the printed table is shown.

## 7. Exact values plus a precision statement

- **Decision.** Report the exact arithmetic (+0.5979 pp, +0.98 %, −13.74 %) so that it can be reproduced. Add the precision supported by the inputs: about +0.60 pp and −13.7 %.
- **Alternative.** Rounding everything to the supported precision was rejected: it would hide the exact reproduction the study asks for.

## 8. One sign convention

- **Decision.** Δ = run − control, and Δ % = 100 × (run / control − 1), for accuracy and time alike. `audit.py` was changed from "time saved" (opposite sign) to "delta time". The `results()`, `compare()` and `audit()` functions keep their names and return values.

## 9. Continuous integration

- **Decision.** `.github/workflows/ci.yml` runs on push and pull request with `contents: read`, on `ubuntu-latest` with Python 3.12. The actions are pinned by commit SHA. It runs four steps: the unit tests, a rebuild of `index.html` followed by `git diff --exit-code`, `pip install mmengine==0.10.7`, and `python inspect_config.py`.
- **Consequences.** The README badge shows the status of the latest run on GitHub.

## 10. CSV columns

- **Decision.** Add `delta_rel_pct` and `baseline_ms`, and rename `source` to `run_source`. With these columns every change in the CSV can be recomputed from the file itself.
- **Consequences.** Readers of older exports should map `source` to `run_source`.

## 11. Pin the line endings

- **Context.** The tests compare SHA-256 hashes and rebuild `index.html` byte for byte. On a Windows clone with Git's default `core.autocrlf=true`, text files stored with LF would be checked out with CRLF, and these checks would fail.
- **Decision.** `.gitattributes` sets `* text=auto eol=lf`, keeps `data/*.csv` byte-exact with `-text` (`data/kitti.csv` is stored with CRLF line endings), and marks PNG and GIF files as binary.
- **Consequences.** No stored bytes change. Every clone checks out the stored bytes, so the hash and rebuild checks give the same result on every platform.
