"""Optional MMEngine smoke test. Does not instantiate or train a model."""

from pathlib import Path
from mmengine import Config

for name, points, loss in (
    ("baseline", 32, "SmoothL1Loss"),
    ("l1", 32, "L1Loss"),
    ("combined", 64, "L1Loss"),
):
    cfg = Config.fromfile(str(Path(__file__).parent / "configs" / (name + ".py")))
    model = cfg.model
    assert model.data_preprocessor.voxel_layer.max_num_points == points
    assert model.bbox_head.loss_bbox.type == "mmdet." + loss
    assert model.bbox_head.loss_cls.type == "mmdet.FocalLoss"
    print(name, points, loss)
