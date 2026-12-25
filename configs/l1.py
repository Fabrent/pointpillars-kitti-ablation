# Reconstructed three-class L1 experiment (table 10).
_base_ = "./combined.py"
model = dict(data_preprocessor=dict(voxel_layer=dict(max_num_points=32)))
work_dir = "./work_dirs/l1"
