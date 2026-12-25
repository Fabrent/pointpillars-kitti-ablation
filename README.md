# PointPillars on KITTI

**How much accuracy and training time can be gained by changing the pillar encoder and box regression loss?**

![Interactive comparison of KITTI results](docs/preview.png)

Open [index.html](index.html) locally after downloading the project. It works offline. Select an experiment, object class and metric to compare the three KITTI difficulty levels.

## What changed

This study evaluates a LiDAR-only PointPillars detector in [MMDetection3D](https://github.com/open-mmlab/mmdetection3d). The combined run increased the maximum points per pillar from 32 to 64 and replaced Smooth L1 with L1 for bounding-box regression. The loss weight also changed from 2.0 to 0.25. Focal loss remained the classifier.

| Three-class validation | Baseline | Combined | Change |
|---|---:|---:|---:|
| 3D AP40 · Easy | 71.83 | 72.92 | +1.09 pp |
| 3D AP40 · Moderate | 60.71 | 61.31 | +0.60 pp |
| 3D AP40 · Hard | 56.59 | 57.12 | +0.53 pp |
| Mean training iteration | 128.1 ms | 110.5 ms | −13.74% |

The average hides a trade-off. Moderate pedestrian AP improved by 1.36 points, cyclist AP by 0.88, and car AP fell by 0.46. The separate L1 run was faster still at 103 ms, with a lower Moderate score of 60.38. These are historical validation results from individual runs. The study does not establish significance across seeds or a change in inference latency.

## Reproduce the analysis

From the repository root, with Python 3.10+ and its standard library:

```sh
python audit.py
python -m unittest -v
python build.py
```

The audit prints six paired comparisons. The build embeds both CSVs into the offline explorer. [Study notes](docs/study.md) cover training, provenance and corrections. [Appendix A configuration](configs/combined.py) contains the recovered model, data pipeline, schedule and evaluation settings. No model weights or KITTI samples are bundled.

The configuration follows OpenMMLab's PointPillars implementation. The analysis and explorer were added for this repository. No new license is granted for third-party content.
