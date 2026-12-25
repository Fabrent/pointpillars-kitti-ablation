# PointPillars on KITTI | From LiDAR points to 3D boxes

**How much accuracy can a detector gain while spending less time on each training step?** On the three-class KITTI validation split, the combined setting moved Moderate 3D AP40 from **60.71 to 61.31** and cut mean iteration time from **128.1 to 110.5 ms**. Cars lost a fraction of a point. Pedestrians and cyclists gained.

![Synthetic LiDAR returns progressing through pillarization, feature maps and illustrative boxes](docs/tour.gif)

[Open the study files](index.html) · [Results notebook](analysis.ipynb) · [Model configuration](configs/combined.py) · [Study notes](docs/study.md) · [Raw evaluation log](docs/ap40.png)

> **Try it in 60 seconds.** Download and unzip the project, then double-click `index.html`. GitHub displays the source of HTML files. The interactive page runs locally in a browser with no server, GPU or network connection.

1. Choose **Points → Pillars → Features → Backbone → 3D boxes**. Drag the synthetic scene to see how height becomes a feature on a 2D grid.
2. Select **64 points + L1**, **Cyclist**, **3D AP40** and **Moderate**. Switch from **Printed tables** to **Appendix B log** to investigate an 8.88-point discrepancy.
3. Select a dot to inspect its run. Export the six matched comparisons as a CSV. The table follows the selected metric and difficulty. It uses each run's original evaluation scope.

## What the six runs show

**The fastest run is different from the most accurate one.** Among the three-class variants, L1 alone reached 103.0 ms per iteration but lost 0.33 points. The combined run used 7.5 ms more per step than L1 alone and gained 0.93 points relative to it. These are individual historical runs. The comparison does not establish a causal effect for any one parameter.

![KITTI results panel showing paired scores and the change in time for each run](docs/detail.png)

| Run | Setting | Evaluation | Moderate 3D AP40 | Δ vs control | Mean step | Δ time |
|---|---|---|---:|---:|---:|---:|
| 6 | 0.40 m pillars | Car only | 75.40 | −0.75 pp | 53.0 ms | −43.07% |
| 7 | 0.08 m pillars | Car only | 62.37 | −13.78 pp | 273.5 ms | +193.77% |
| 8 | 64 points per pillar | Car only | 76.01 | −0.14 pp | 239.1 ms | +156.82% |
| 9 | 128 encoder channels | Car only | 57.39 | −18.76 pp | 101.6 ms | +9.13% |
| 10 | L1 regression | Three classes | 60.38 | −0.33 pp | 103.0 ms | −19.59% |
| 11 | 64 points + L1 | Three classes | **61.31** | **+0.60 pp** | **110.5 ms** | **−13.74%** |

Runs 6–9 share a car-only control of 76.15 and 93.1 ms. Runs 10–11 share a three-class control of 60.71 and 128.1 ms. Comparing raw scores across those groups would mix two different tasks. Time change is 100 × (run / control − 1). Negative values indicate shorter training iterations. Total training cost, on-road performance and inference latency were not measured here.

### What the average conceals

| Class · Moderate 3D AP40 | Baseline | Combined log | Δ |
|---|---:|---:|---:|
| Pedestrian | 46.72 | 48.0751 | +1.36 pp |
| Cyclist | 59.69 | 60.5718 | +0.88 pp |
| Car | 75.74 | 75.2768 | −0.46 pp |
| Overall | 60.71 | 61.3079 | +0.60 pp |

AP40 summarizes the precision–recall curve over 40 recall positions. A 0.60-point increase is an absolute change on the reported 0–100 scale. In the combined log, the overall Easy, Moderate and Hard scores are 72.9158, 61.3079 and 57.1220. The viewer keeps the 2D box, bird's-eye view (BEV), 3D and orientation metrics separate.

## How MMDetection3D builds the detector

[The recovered configuration](configs/combined.py) uses a VoxelNet wrapper with a pillar encoder and a 2D backbone. The following dimensions come from this configuration. The batch axis is omitted.

| Stage | Operation | Shape or limit |
|---|---|---|
| Input | Load x, y, z and reflectance, then apply the configured range | N × 4 points |
| Voxel layer | Assign points to vertical cells and cap their population | 64 points per cell, up to 16,000 training or 40,000 test cells |
| PillarFeatureNet | Pool learned point features into a fixed-length representation | 64 values per occupied pillar |
| PointPillarsScatter | Place each vector at its x–y location | 64 × 496 × 432 |
| SECOND | Extract features with three stride-two stages | 64, 128 and 256 channels |
| SECONDFPN | Align three scales with strides 1, 2 and 4 and concatenate | 384 × 248 × 216 nominal |
| Anchor3DHead | Score anchors, regress offsets, estimate direction and suppress overlaps | 3 classes, 2 anchor rotations, up to 50 boxes |

**A point you can follow.** A return at (10.02, −1.04, 0.30) m falls in column floor(10.02 / 0.16) = 62 and row floor((−1.04 + 39.68) / 0.16) = 241. The full range spans x from 0 to 69.12 m and y from −39.68 to 39.68 m. The single 4 m vertical bin spans z from −3 to 1 m. The resulting dense grid has 214,272 locations even though most may be empty. Starting at the grid origin explains why the tensor stores height 496 before width 432.

The offline scene illustrates these steps using deterministic synthetic geometry and a coarse display grid. Colours represent illustrative features. The boxes are hand placed. There is no live inference or KITTI imagery in the viewer.

## Evidence and reconstruction

| File | What it establishes |
|---|---|
| [kitti.csv](data/kitti.csv) | 144 paired records transcribed from comparison tables 6–11. Reference scores are repeated alongside each run. |
| [appendix.csv](data/appendix.csv) | Strict-threshold AP40 values transcribed from the [combined log](docs/ap40.png). The [AP11 log](docs/ap11.png) is separate. |
| [combined.py](configs/combined.py) | Formatted transcription of the expanded three-class configuration. |
| [baseline.py](configs/baseline.py) and [l1.py](configs/l1.py) | Reconstructed controls based on the recorded settings. |
| [audit.py](audit.py) and [analysis.ipynb](analysis.ipynb) | Independent checks for paired changes and the logged class mean. |

The printed Cyclist 3D Moderate value of **69.45** matches the orientation row. Replacing it with the logged 60.5718 gives (48.0751 + 60.5718 + 75.2768) / 3 = 61.3079. Both sources remain available. The viewer defaults to the log for run 11, while the command line reports the printed table first.

The combined setting changes the point cap from 32 to 64, switches box regression from Smooth L1 to L1 and reduces its loss weight from 2.0 to 0.25. Classification keeps Focal Loss. A follow-up study should cross the point cap, loss family and loss weight independently, repeat each condition across seeds and time inference separately.

## Reproduce the analysis

From the repository root with Python 3.10 or later, the first three commands use only the standard library.

```sh
python audit.py
python -m unittest -v
python build.py
```

The test suite checks the result matrix, the class arithmetic and the combined configuration. The build regenerates [index.html](index.html) from [view.html](view.html) and both CSV files. Edit the template before rebuilding. To inspect the configuration inheritance in a separate Python environment, run the optional check below.

```sh
python -m pip install mmengine==0.10.7
python inspect_config.py
```

For a new training run, see [dataset layout, training commands and caveats](docs/study.md). The four original car-only configurations, model weights, training seed and exact GPU environment are unavailable. The historical metrics have been audited without retraining the detector.

## References

- Lang et al., [PointPillars: Fast Encoders for Object Detection From Point Clouds](https://openaccess.thecvf.com/content_CVPR_2019/papers/Lang_PointPillars_Fast_Encoders_for_Object_Detection_From_Point_Clouds_CVPR_2019_paper.pdf), CVPR 2019.
- OpenMMLab, [MMDetection3D](https://github.com/open-mmlab/mmdetection3d).
- Geiger et al., [KITTI Vision Benchmark Suite](https://www.cvlibs.net/datasets/kitti/).

Third-party datasets and software retain their respective terms. No KITTI point clouds or model weights are distributed here.
