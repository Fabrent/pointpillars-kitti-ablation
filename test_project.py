import csv, runpy, unittest
from audit import ROOT, results, compare


class Study(unittest.TestCase):
    def test_matrix(self):
        rows = results()
        self.assertEqual(len(rows), 144)
        self.assertEqual(len({tuple(list(r.values())[:5]) for r in rows}), 144)
        for r in rows:
            self.assertTrue(0 <= float(r["experiment"]) <= 100)
            self.assertGreater(float(r["experiment_ms"]), 0)
        overall = next(
            r
            for r in rows
            if (r["table"], r["metric"], r["difficulty"], r["category"])
            == ("11", "3d", "Moderate", "Overall")
        )
        self.assertAlmostEqual(compare(overall), 0.6)

    def test_log(self):
        with open(ROOT / "data/appendix.csv") as f:
            rows = list(csv.DictReader(f))
        for metric in ("3d", "bbox", "bev", "aos"):
            for level in ("easy", "moderate", "hard"):
                a = [float(r[level]) for r in rows if r["metric"] == metric]
                self.assertAlmostEqual(sum(a[:3]) / 3, a[3], delta=0.011)

    def test_config(self):
        cfg = runpy.run_path(str(ROOT / "configs/combined.py"))
        m = cfg["model"]
        self.assertEqual(m["data_preprocessor"]["voxel_layer"]["max_num_points"], 64)
        self.assertEqual(m["bbox_head"]["loss_bbox"]["type"], "mmdet.L1Loss")
        self.assertEqual(m["middle_encoder"]["output_shape"], [496, 432])
        self.assertEqual(cfg["train_cfg"]["max_epochs"], 80)
