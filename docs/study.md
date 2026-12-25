# Experimental design and reproducibility

## Experiment design

There are six historical runs, each compared with its own control.

- **Runs 6–9** are car-only detectors evaluated on Car. They share one control: 3D AP40 Moderate 76.15, 93.1 ms per training iteration.
- **Runs 10–11** are three-class detectors evaluated on Overall. They share another control: 60.71, 128.1 ms.

The timing column is the printed mean training-iteration time. How it was measured is not recorded: data loading and the averaging window are unknown. The framework evaluated the KITTI validation annotations (`kitti_infos_val.pkl`), which the config also uses in the test loader.

| Table | Change | 3D AP40 Moderate, control → run | Δ pp | Δ % | ms per iteration, control → run | Δ time % |
|---|---|---|---:|---:|---|---:|
| 6 | 0.40 m pillars | 76.15 → 75.40 | −0.75 | −0.98 % | 93.1 → 53.0 | −43.07 % |
| 7 | 0.08 m pillars | 76.15 → 62.37 | −13.78 | −18.10 % | 93.1 → 273.5 | +193.77 % |
| 8 | 64 points per pillar | 76.15 → 76.01 | −0.14 | −0.18 % | 93.1 → 239.1 | +156.82 % |
| 9 | 128 encoder channels | 76.15 → 57.39 | −18.76 | −24.64 % | 93.1 → 101.6 | +9.13 % |
| 10 | L1 loss, weight 0.25 | 60.71 → 60.38 | −0.33 | −0.54 % | 128.1 → 103.0 | −19.59 % |
| 11 | 64 points and L1 (printed) | 60.71 → 61.31 | +0.60 | +0.99 % | 128.1 → 110.5 | −13.74 % |
| 11 | 64 points and L1 (log) | 60.71 → 61.3079 | +0.5979 | +0.98 % | 128.1 → 110.5 | −13.74 % |

Δ pp = run − control, and Δ % = 100 × (run / control − 1). One run per condition and no recorded seeds mean that no change can be called significant.

The change labels of tables 6–9 are those of the original report (not included); their configs were not recovered. Run 10's weight 0.25 is taken from the reconstructed config: `configs/l1.py` sets no loss and inherits it from `combined.py`.

## Reading the evidence

- **The printed tables.** The 144 rows in [kitti.csv](../data/kitti.csv) keep the printed values for 2D boxes, bird's-eye view, 3D and orientation; only the decimal separators were normalised. The tables come from the original report, which is not included. Which run each of tables 6 and 7 holds is consistent with the timing direction (coarser pillars are faster: 53.0 against 273.5 ms), but it cannot be verified here.
- **The log.** [ap40.png](ap40.png) is a cropped screenshot of the AP40 evaluator output, with no run identifier. [appendix.csv](../data/appendix.csv) uses its first threshold block per class: 0.50 for pedestrians and cyclists and 0.70 for cars. The [AP11 output](ap11.png) is separate. Attributing the screenshot to run 11 is an inference: 44 of 48 cells agree with printed table 11 within 0.01.
- **The cyclist cell.** Table 11 puts 69.45 in Cyclist 3D Moderate, but that is the Cyclist orientation score in the log. Averaging 48.0751, 60.5718 and 75.2768 gives 61.3079, the logged Overall 3D score.
  - Three more cells of table 11 differ from the log: Cyclist BEV Moderate, Cyclist AOS Moderate and Overall AOS Moderate.
  - Five more differ by less than 0.01, consistent with truncation.
  - The viewer defaults to the log for run 11 and can show the printed table. `audit.py` prints both.
- **Run 10 changes two things.** Its reconstructed config changes the box-regression loss (`loss_bbox`) from Smooth L1 (β = 1/9) to L1 and its weight from 2.0 to 0.25 at the same time, so the effect of either change alone cannot be isolated. Run 11 also raises the point cap from 32 to 64.

The full register is in [evidence.md](evidence.md).

## Training path

`configs/combined.py` is a formatted transcription of the expanded three-class configuration. The listing it came from is in the original report, which is not included. Its main settings are:

- 0.16 × 0.16 × 4 m pillars over 432 × 496 cells;
- AdamW starting at a learning rate of 0.001;
- 80 epochs with dataset repetition factor 2;
- training batch size 2.

The historical output folder name contains "160e" (from the upstream file name `pointpillars_hv_secfpn_8xb6-160e_kitti-3d-3class`). That matches the schedule: 80 epochs × 2 repeats = 160 passes. The "8xb6" part (8 GPUs × batch 6) does not describe the batch size of 2.

`baseline.py` and `l1.py` are reconstructions of the control and of run 10. They inherit everything else from `combined.py`, including batch size 2 and `use_ground_plane=False`, both of which differ from the upstream recipe. The values these files set explicitly match the upstream MMDetection3D defaults: 32 points per pillar in both, and Smooth L1 (β = 1/9, weight 2.0) in `baseline.py`. `l1.py` sets no loss, so it inherits L1 with weight 0.25 from `combined.py`; that weight was not recovered for run 10. The four car-only configurations were not recovered, so their tensor shapes cannot safely be inferred from the three-class run. For example, a 0.40 m pillar does not divide the recovered range.

To attempt a new training run:

1. Prepare a compatible MMDetection3D checkout with PyTorch, MMEngine, MMCV and MMDetection.
2. Obtain [KITTI](https://www.cvlibs.net/datasets/kitti/) separately.
3. Use the checkout's KITTI conversion workflow to create, under `data/kitti`, `training/velodyne_reduced`, `kitti_infos_train.pkl`, `kitti_infos_val.pkl`, `kitti_dbinfos_train.pkl` and the object database. Use trusted metadata only.
4. From the MMDetection3D root, set `STUDY` to the absolute path of this repository and run:

```sh
python tools/train.py "$STUDY/configs/baseline.py" --work-dir work_dirs/baseline
python tools/train.py "$STUDY/configs/l1.py" --work-dir work_dirs/l1
python tools/train.py "$STUDY/configs/combined.py" --work-dir work_dirs/combined
```

All three configurations parse with MMEngine 0.10.7 (`python inspect_config.py`). Training, GPU compatibility and checkpoint evaluation were not rerun. The historical environment, seed and weights remain unknown.

## References

- Lang et al., *PointPillars: Fast Encoders for Object Detection From Point Clouds*, CVPR 2019.
- OpenMMLab, [MMDetection3D](https://github.com/open-mmlab/mmdetection3d).
- Geiger et al., KITTI Vision Benchmark Suite.
