# Experimental design and reproducibility

## Experiment design

The four car-only runs use a 93.1 ms baseline. The two three-class runs use a 128.1 ms baseline. The timing column is mean training iteration time. Each comparison uses its own control. The original framework evaluated KITTI validation annotations, including in the test loader.

| Table | Change | 3D Moderate before → after | ms/iter |
|---|---|---|---:|
| 6 | 0.40 m pillars | 76.15 → 75.40 | 53.0 |
| 7 | 0.08 m pillars | 76.15 → 62.37 | 273.5 |
| 8 | 64 points per pillar | 76.15 → 76.01 | 239.1 |
| 9 | 128 encoder channels | 76.15 → 57.39 | 101.6 |
| 10 | L1, weight 0.25 | 60.71 → 60.38 | 103.0 |
| 11 | 64 points and L1 | 60.71 → 61.31 | 110.5 |

## Reading the evidence

- The 144 rows in [kitti.csv](../data/kitti.csv) preserve the printed values for boxes, bird's-eye view, 3D and orientation. Decimal separators are normalized. Sections 5.3.1 and 5.3.2 identify the voxel experiments more clearly than the reversed captions.
- [Appendix B](ap40.png) is the logged AP40 output. [appendix.csv](../data/appendix.csv) uses the first threshold block per class, 0.50 for pedestrians and cyclists and 0.70 for cars. The [AP11 output](ap11.png) is separate. Scores in the README use log precision rounded to two decimals.
- Table 11 places 69.45 in Cyclist 3D Moderate. This is the orientation score in the log. Averaging 48.0751, 60.5718 and 75.2768 gives 61.3079, consistent with the logged overall 3D score. The explorer uses the log for all combined scores. The command-line audit preserves the tables. The reported 2.03% figure has no defined aggregation here and is not used as a 3D AP gain.
- The printed configuration changes loss_bbox, despite the discussion referring to classification. The L1 weight changed too, so its independent effect cannot be isolated.

## Training path

The expanded configuration in Appendix A was transcribed and formatted. Its 0.16 × 0.16 × 4 m pillars span 432 × 496 cells. AdamW starts at 0.001, with 80 epochs, dataset repetition factor 2 and a training batch size of 2. The historical output folder includes “160e” in its name. The effective schedule specifies 80. The derived baseline and L1-only files implement the controls described in chapter 4. The four car-only configurations were not recovered. Their reported tensor shapes cannot safely be inferred from the three-class run.

To attempt a new training run, prepare a compatible MMDetection3D checkout with PyTorch, MMEngine, MMCV and MMDetection, then obtain [KITTI](https://www.cvlibs.net/datasets/kitti/) separately. Use the checkout's KITTI conversion workflow to create training/velodyne_reduced, kitti_infos_train.pkl, kitti_infos_val.pkl, kitti_dbinfos_train.pkl and the object database under data/kitti. Use trusted metadata only. From the MMDetection3D root, set STUDY to the absolute path of this repository:

```sh
python tools/train.py "$STUDY/configs/baseline.py" --work-dir work_dirs/baseline
python tools/train.py "$STUDY/configs/l1.py" --work-dir work_dirs/l1
python tools/train.py "$STUDY/configs/combined.py" --work-dir work_dirs/combined
```

All three configurations were parsed with MMEngine 0.10.7. Training, GPU compatibility and checkpoint evaluation were not rerun. The historical environment, seed and weights remain unknown. The earlier SECOND example notebooks do not represent these runs.

## References

Lang et al., *PointPillars: Fast Encoders for Object Detection from Point Clouds*, CVPR 2019. OpenMMLab, [MMDetection3D](https://github.com/open-mmlab/mmdetection3d). Geiger et al., KITTI Vision Benchmark Suite.
