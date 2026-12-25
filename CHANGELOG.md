# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.3.0] - 2026-12-25 (this revision)

### Added
- `docs/evidence.md`: evidence register, SHA-256 of the original files, data findings and the contradictions register with the resolution of each item.
- `docs/decisions.md`: decision records, including the title, the GitHub description and the reduced scope.
- `docs/pipeline.md`: stage table with tensor shapes for `configs/combined.py`, formulas, MMDetection3D v1.4.0 source paths, the legacy `PillarFeatureNet` behaviour and the differences from the paper.
- `test_audit.py`, which checks:
  - each run against its own control (pp and %);
  - the exact combined values, their precision bounds and the rounded values in the README subtitle;
  - the four table-11 mismatches, the five truncations and the 44 cells that agree within 0.01;
  - the class means, and the 3D ≤ BEV and AOS ≤ 2D flags;
  - the additive prediction from runs 8 and 10;
  - the confounders, the config values and shapes quoted in the README, the 0.40 m grid and the worked example.
- `test_repository.py`, which checks:
  - the hashes of the original files;
  - that `index.html` is reproducible and loads nothing from the network;
  - that every relative link exists;
  - the GIF limits and the README headline numbers;
  - the page title, the README title and subtitle, the CI badge, the titles, description and topics in the decision records, and the line-ending rules.
- `.gitattributes`: text files are checked out with their stored LF line endings on every platform, `data/*.csv` keep their exact bytes, and PNG and GIF files are binary. On a Windows clone with Git's default `core.autocrlf=true`, the hash and rebuild checks would otherwise fail. No stored bytes change.
- `audit.py` gains `relative()`, `time_change()`, `logged()` and `table11_vs_log()`. The report now lists the table-11 cells that differ from the log.
- `tools/capture_media.mjs` and `tools/make_gif.py` (optional) record the README media from the shipped `index.html`.
- `.github/workflows/ci.yml`: unit tests, build reproducibility and the MMEngine config check.

### Changed
- Title and repository name (owner request, for search). The README H1 is now "PointPillars LiDAR 3D object detection on KITTI: six single-run ablations", with a one-line subtitle. The viewer title is "PointPillars KITTI ablations | 3D AP40 vs training-step time". The repository was renamed from `pointpillars-study` to `pointpillars-kitti-ablation`; GitHub redirects the old URLs, and the CI badge uses the new name. See `docs/decisions.md`, records 1 and 2.
- `README.md` was rewritten:
  - question, result, limit and how to try it;
  - every run against its own control, with absolute (pp) and relative (%) changes labelled;
  - the hand-calculable example, labelled illustrative;
  - the four table-11 mismatches, the suspect cells of tables 6 and 7, limitations and references.
- `docs/study.md`: removed references to material that is not in the repository and corrected the statements about "160e", the log precision and the viewer source.
- Viewer (`view.html`, rebuilt `index.html`): text fixes only.
  - Point-cap wording, and the run 10 label "L1 loss (weight 0.25)".
  - "Accuracy versus training-step time", axis-order labels, the exact FPN shape and the anchor/class wording.
  - "Logged AP40 (ap40.png)" instead of "Appendix B log".
  - A note listing the table-11 mismatches when the printed table is selected.
  - A larger synthetic-scene label, U+2212 minus signs in displayed values, and CSV columns `delta_rel_pct`, `baseline_ms` and `run_source`.
- `audit.py` prints "delta time" = 100 × (run / control − 1) instead of "time saved" with the opposite sign.
- `build.py` reads and writes UTF-8 explicitly, checks that each placeholder occurs exactly once, exposes `render()` for the tests, and produces the same bytes as before for the same template.
- `analysis.ipynb`: text corrected ("supports" instead of "resolves"; the log screenshot is named explicitly). It still stores no outputs.
- `docs/tour.gif` and `docs/detail.png` were regenerated from the shipped viewer.
- `.gitignore`: removed entries that do not apply to this repository; added `.media/`, `.browser-check/` and `node_modules/`.

### Removed
- `README.html`. GitHub renders `README.md`, and the HTML copy was not generated and would go stale.
- `docs/preview.png`. It was not referenced, and the GIF now shows the same view from the shipped page.

## [0.2.0] - 2026-12-25 (local extension, not released on its own; first published together with 0.3.0)

### Added
- Offline 3D explorer in `view.html` / `index.html`, with a synthetic scene, five pipeline stages, a results explorer, a ledger and CSV export.
- `README.html`, `docs/tour.gif`, `docs/detail.png`, and a new `docs/preview.png`.
- `test_evidence.py`.

### Changed
- `README.md` was extended with results, the cyclist discrepancy and the pipeline table.

## [0.1.0] - 2026-12-25 (published version)

### Added
- Data: `data/kitti.csv` (printed tables 6–11) and `data/appendix.csv` (logged AP40 of the combined run).
- Configs: `configs/combined.py` (recovered), `configs/baseline.py` and `configs/l1.py` (reconstructions).
- Log screenshots: `docs/ap40.png` and `docs/ap11.png`.
- `audit.py`, `build.py`, a first `view.html` / `index.html`, `inspect_config.py`, `analysis.ipynb`, `test_project.py`, `docs/study.md` and `docs/preview.png`.
