# Reconstructed three-class control. Replace the whole loss to remove reduction.
_base_ = "./combined.py"
model = dict(
    data_preprocessor=dict(voxel_layer=dict(max_num_points=32)),
    bbox_head=dict(
        loss_bbox=dict(
            _delete_=True, type="mmdet.SmoothL1Loss", beta=1 / 9, loss_weight=2.0
        )
    ),
)
work_dir = "./work_dirs/baseline"
