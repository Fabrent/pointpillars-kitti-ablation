# From a point to an oriented box: the MMDetection3D pipeline for `configs/combined.py`

This page traces one LiDAR point (x, y, z, intensity) to an oriented 3D box, as MMDetection3D **v1.4.0** implements it for the recovered three-class configuration `configs/combined.py`.

- **What it is.** Every shape below is derived from the config. `test_audit.py` recomputes the grid, the scatter canvas, the SECOND and SECONDFPN shapes, the anchor count and the head channels.
- **What it is not.** Behaviour is cited from the upstream source files, which were read but not executed. No model was built or trained, and no checkpoint is included, so learned values (the 64 pillar features, the scores) cannot be computed here.

**Source paths.** Paths are relative to `https://github.com/open-mmlab/mmdetection3d/blob/v1.4.0/`, except the voxelization kernels, which are in mmcv 2.1.0 (`https://github.com/open-mmlab/mmcv/blob/v2.1.0/`). mmcv 2.1.0 is the newest version that mmdet3d 1.4.0 accepts. The historical runs may have used other versions; these are not recorded.

## Stage table

Batch 1. P = number of non-empty pillars kept: P ≤ 16,000 in training mode and P ≤ 40,000 in test mode (`max_voxels`). Shapes are C × H × W, with H along y and W along x.

| # | Stage (registry type) | Input → output | Formula or behaviour | Source |
|---|---|---|---|---|
| 0 | Points and range filter: `LoadPointsFromFile` (load_dim 4, use_dim 4), `PointsRangeFilter` | `.bin` float32 → (N, 4) = x, y, z [m], intensity → (N′, 4) | A point is kept only if 0 < x < 69.12, −39.68 < y < 39.68 and −3 < z < 1 (strict on both sides) | `mmdet3d/datasets/transforms/loading.py`, `mmdet3d/datasets/transforms/transforms_3d.py`, `mmdet3d/structures/points/base_points.py` |
| 1 | Pillar formation: `Det3DDataPreprocessor` (voxel=True, hard voxelization) → `VoxelizationByGridShape` → mmcv `hard_voxelize_forward` | (N′, 4) → voxels (P, 64, 4) float32, zero-padded; coors (P, 4) int32 = (batch, z, y, x); num_points (P,) | grid = round((max − min) / size) = 432 × 496 × 1 (x, y, z). c_k = ⌊(p_k − min_k) / size_k⌋. A point is dropped if its pillar already holds 64 points, or if its pillar is new and P already equals `max_voxels` (first come, first kept, in point order) | `mmdet3d/models/data_preprocessors/data_preprocessor.py`, `mmdet3d/models/data_preprocessors/voxelize.py`; mmcv `mmcv/ops/csrc/common/cuda/voxelization_cuda_kernel.cuh`, `mmcv/ops/csrc/pytorch/cpu/voxelization.cpp` |
| 2 | `PillarFeatureNet` (in_channels 4, feat_channels [64], with_distance False; defaults with_cluster_center=True, with_voxel_center=True, legacy=True) | (P, 64, 4) → decorated (P, 64, 10) → Linear 10→64 (no bias), BN1d, ReLU → max over the 64 point slots → (P, 64) | Ten input channels (legacy behaviour, below): [x − x_p, y − y_p, z − z_p, r, x − x̄, y − ȳ, z − z̄, x − x_p, y − y_p, z − z_p], with x_p = 0.16·i_x + 0.08, y_p = 0.16·i_y − 39.60, z_p = −1.0, and x̄ the mean over the pillar's kept points. Padded slots are zeroed before the Linear layer | `mmdet3d/models/voxel_encoders/pillar_encoder.py`, `mmdet3d/models/voxel_encoders/utils.py` |
| 3 | `PointPillarsScatter` (in_channels 64, output_shape [496, 432] = [ny, nx]) | (P, 64) + coors → (1, 64, 496, 432) | flat = y·432 + x; `canvas[:, flat] = features.T`, then viewed as (B, 64, 496, 432). Empty cells stay 0 | `mmdet3d/models/middle_encoders/pillar_scatter.py` |
| 4 | `SECOND` (layer_nums [3, 5, 5], layer_strides [2, 2, 2], out_channels [64, 128, 256]) | (1, 64, 496, 432) → (1, 64, 248, 216), (1, 128, 124, 108), (1, 256, 62, 54) | Each stage: Conv3×3 with stride 2 and padding 1, then layer_num × Conv3×3 with stride 1; each conv is followed by BN2d and ReLU. out = ⌊(H + 2 − 3) / 2⌋ + 1 | `mmdet3d/models/backbones/second.py` |
| 5 | `SECONDFPN` (upsample_strides [1, 2, 4], out_channels [128, 128, 128]) | 3 maps → each (1, 128, 248, 216) → concatenated (1, 384, 248, 216) | Each branch is a ConvTranspose2d with kernel = stride (1, 2 or 4), followed by BN2d and ReLU. The stride-1 branch is a deconvolution too. out = (H − 1)·s + k. The shape is exact for this config, because 432 and 496 are divisible by 8 | `mmdet3d/models/necks/second_fpn.py` |
| 6 | `Anchor3DHead` (num_classes 3, feat_channels 384, direction classifier) | (1, 384, 248, 216) → class (1, 18, 248, 216), box (1, 42, 248, 216), direction (1, 12, 248, 216) | Three 1×1 convolutions: 6 anchors × 3 classes (sigmoid, no background channel), 6 × 7 box values, 6 × 2 direction bins | `mmdet3d/models/dense_heads/anchor3d_head.py` |
| 7 | Anchors: `AlignedAnchor3DRangeGenerator` | feature map (248, 216) → (321,408, 7) | x_i = 0.16 + 0.32·i, y_j = −39.52 + 0.32·j (cell centres). Bottom z = −0.6 (pedestrian, cyclist) and −1.78 (car). Sizes (x, y, z) = (0.8, 0.6, 1.73), (1.76, 0.6, 1.73), (3.9, 1.6, 1.56) m; yaw 0 or 1.57 rad. 248 · 216 · 6 = 321,408 | `mmdet3d/models/task_modules/anchor/anchor_3d_generator.py` |
| 8 | Flatten and pre-NMS (`Base3DDenseHead`) | scores (321,408, 3), deltas (321,408, 7), direction (321,408,) → 100 rows | Row = (j·216 + i)·6 + a, where a = 2·size_index + rotation_index. The top 100 rows (`nms_pre`) are kept by the maximum score over the three classes, jointly | `mmdet3d/models/dense_heads/base_3d_dense_head.py` |
| 9 | Decode: `DeltaXYZWLHRBBoxCoder` | anchors (100, 7) + deltas (100, 7) → boxes (100, 7) | d = √(dx_a² + dy_a²); x = Δx·d + x_a; y = Δy·d + y_a; z_c = Δz·h_a + (z_a + h_a/2); size = exp(Δ)·size_a; yaw = Δθ + yaw_a; z = z_c − h/2 (bottom) | `mmdet3d/models/task_modules/coders/delta_xyzwhlr_bbox_coder.py` |
| 10 | Multi-class rotated NMS: `box3d_multiclass_nms` → `nms_bev` → mmcv `nms_rotated` | boxes (100, 7) → (K, 7), K ≤ 50 | For each class: keep score > 0.1, run rotated BEV NMS with IoU 0.01, assign the label. Concatenate and keep the top 50 (`max_num`) | `mmdet3d/models/layers/box3d_nms.py`; mmcv `mmcv/ops/nms.py` |
| 11 | Direction and output | → `bboxes_3d` (K, 7), `scores_3d` (K,), `labels_3d` (K,): 0 Pedestrian, 1 Cyclist, 2 Car | yaw ← limit_period(yaw + π/2, 0, π) − π/2 + π·dir, so yaw ∈ [−π/2, 3π/2). The box is (x, y, z_bottom, dx, dy, dz, yaw); yaw 0 points along +x | `mmdet3d/models/dense_heads/base_3d_dense_head.py`, `mmdet3d/structures/bbox_3d/lidar_box3d.py` |

## The legacy behaviour of `PillarFeatureNet`

`legacy=True` is the default, and this config does not change it. In that branch, `f_center = features[:, :, :3]` is a view of the input tensor, and the following assignments `f_center[:, :, k] = f_center[:, :, k] − centre_k` overwrite columns 0–2 in place (`pillar_encoder.py`). Consequences and comparisons:

- The ten PFN input channels are [x − x_p, y − y_p, z − z_p, r, x − x̄, y − ȳ, z − z̄, x − x_p, y − y_p, z − z_p].
- The absolute x and y are not given to the network, and the pillar-centre offsets appear twice.
- With `legacy=False`, a separate tensor is used and channels 0–2 are the raw x, y and z.
- The paper describes nine channels (x, y, z, r, x_c, y_c, z_c, x_p, y_p). MMDetection3D adds z − z_p, giving ten.

This was established by reading the code together with PyTorch view semantics. It was not executed here.

**Padded slots still take part in the max.** The mask zeroes the inputs of empty slots. After the bias-free Linear layer, BN then maps each zero to a constant, and ReLU of that constant enters the max of every pillar with fewer than 64 points. In training, the padded slots also enter the BN statistics. This is an inference from the code; nothing was measured.

## Worked example (illustrative point)

The point (10.02, −1.04, 0.30) m with intensity 0.5 is illustrative, not a KITTI return.

| Step | Value |
|---|---|
| Range filter | kept |
| Pillar indices | column ⌊10.02 / 0.16⌋ = 62, row ⌊(−1.04 + 39.68) / 0.16⌋ = 241, layer 0; coors (0, 0, 241, 62) |
| Pillar bounds and centre | x 9.92–10.08 m, y −1.12 to −0.96 m; centre (10.00, −1.04, −1.00) m |
| PFN channels that depend only on the point and its pillar | 0–2 and 7–9: (+0.02, 0.00, +1.30); channel 3: 0.5. Channels 4–6 need the other kept points of the pillar (all 0 if the point is alone) |
| Scatter | flat index 241 × 432 + 62 = 104,174 → `canvas[:, 241, 62]` |
| SECOND cells | (120, 31) of 248 × 216, (60, 15) of 124 × 108, (30, 7) of 62 × 54 |
| FPN cell | (120, 31) of 384 × 248 × 216 |
| Anchors at that cell | centre (10.08, −1.12) m, which is the shared corner of four pillars, not a pillar centre. Rows 155,706–155,711. Pedestrian 0.8 × 0.6 × 1.73 m and cyclist 1.76 × 0.6 × 1.73 m at bottom z −0.6 m; car 3.9 × 1.6 × 1.56 m at bottom z −1.78 m; each at yaw 0 and 1.57 rad |
| Head channels at that cell | class 18 (3 per anchor), box 42 (7 per anchor), direction 12 (2 per anchor) |
| NMS settings | top 100 anchors, score > 0.1, rotated BEV IoU 0.01, at most 50 boxes |

Whether this point would really be kept depends on two unknowns: whether it is among the first 64 points of its pillar, and whether its pillar opens before the 16,000 or 40,000 cap. Neither can be checked without a real scan.

## Where this implementation differs from the paper

| Topic | Paper (Lang et al., CVPR 2019) | MMDetection3D v1.4.0 with `combined.py` |
|---|---|---|
| PFN input | 9 channels | 10 channels; with legacy=True, raw x and y are replaced by pillar offsets |
| Pillar and point limits | P = 12,000 pillars, N = 100 points | P ≤ 16,000 (train) / 40,000 (test); N = 64 here, 32 upstream |
| Overflow | random sampling | deterministic first-come truncation; the training pipeline shuffles points (`PointShuffle`) |
| Ranges | separate car and pedestrian/cyclist ranges and networks | one three-class range, x 0–69.12, y ±39.68, z −3–1 m; first-block stride 2 for all classes |
| Anchor z | car centre −1 m; pedestrian/cyclist centre −0.6 m | z is the box bottom: car −1.78 (centre −1.00); pedestrian and cyclist −0.6 (centre +0.265 m) |
| Box loss | Smooth L1, weight 2 | upstream Smooth L1 (β = 1/9) × 2.0; `combined.py` L1 × 0.25 |
| Inference NMS | axis-aligned, IoU 0.5 | rotated BEV NMS, IoU 0.01, per class, at most 50 boxes |

## Differences between `combined.py` and the upstream config

Compared with the upstream `configs/pointpillars/pointpillars_hv_secfpn_8xb6-160e_kitti-3d-3class.py` (v1.4.0), `combined.py` changes four settings:

- the point cap: 64, against 32 upstream;
- the box loss: L1 with weight 0.25, against Smooth L1 with β = 1/9 and weight 2.0;
- `ObjectSample.use_ground_plane`: False, against True;
- the training batch size and workers: 2 and 2, against 6 and 4.

"160e" in the folder name means 80 configured epochs × `RepeatDataset(times=2)`. "8xb6" is the upstream name and does not describe batch size 2.
