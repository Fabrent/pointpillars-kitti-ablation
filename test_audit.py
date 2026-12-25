"""Check the key numbers that README.md and docs/ quote against the data files and the config.

No detector is run. Decimal arithmetic keeps the transcribed values exact.
"""

import math
import runpy
import struct
import unittest
from decimal import ROUND_HALF_UP, Decimal

from audit import ROOT, compare, logged, relative, results, table11_vs_log, time_change

D = Decimal
CLASSES = ("Pedestrian", "Cyclist", "Car")


def q(value, places="0.01"):
    return value.quantize(D(places), rounding=ROUND_HALF_UP)


def pct(run, control):
    return 100 * (D(run) / D(control) - 1)


def printed(table, category, metric, difficulty):
    return next(
        r
        for r in results()
        if (r["table"], r["category"], r["metric"], r["difficulty"])
        == (str(table), category, metric, difficulty)
    )


def log_value(category, metric, difficulty):
    row = next(r for r in logged() if (r["category"], r["metric"]) == (category, metric))
    return row[difficulty.lower()]


class EachRunAgainstItsOwnControl(unittest.TestCase):
    # table: scope, control, run, delta pp, delta %, control ms, run ms, delta ms, delta time %
    EXPECTED = {
        6: ("Car", "76.15", "75.40", "-0.75", "-0.98", "93.1", "53.0", "-40.1", "-43.07"),
        7: ("Car", "76.15", "62.37", "-13.78", "-18.10", "93.1", "273.5", "180.4", "193.77"),
        8: ("Car", "76.15", "76.01", "-0.14", "-0.18", "93.1", "239.1", "146.0", "156.82"),
        9: ("Car", "76.15", "57.39", "-18.76", "-24.64", "93.1", "101.6", "8.5", "9.13"),
        10: ("Overall", "60.71", "60.38", "-0.33", "-0.54", "128.1", "103.0", "-25.1", "-19.59"),
        11: ("Overall", "60.71", "61.31", "0.60", "0.99", "128.1", "110.5", "-17.6", "-13.74"),
    }

    def test_3d_moderate_per_run(self):
        for table, (scope, c, r, dpp, drel, cms, rms, dms, dtime) in self.EXPECTED.items():
            row = printed(table, scope, "3d", "Moderate")
            self.assertEqual((row["baseline"], row["experiment"]), (c, r), table)
            self.assertEqual((row["baseline_ms"], row["experiment_ms"]), (cms, rms), table)
            self.assertEqual(D(row["experiment"]) - D(row["baseline"]), D(dpp), table)
            self.assertEqual(q(pct(r, c)), D(drel), table)
            self.assertEqual(D(rms) - D(cms), D(dms), table)
            self.assertEqual(q(pct(rms, cms)), D(dtime), table)
            # audit.py uses the same conventions (float version).
            self.assertAlmostEqual(compare(row), float(dpp), places=9)
            self.assertAlmostEqual(round(relative(row), 2), float(drel), places=9)
            self.assertAlmostEqual(round(time_change(row), 2), float(dtime), places=9)

    def test_controls_are_shared_within_each_group(self):
        for group, tables in (("Car", (6, 7, 8, 9)), ("Overall", (10, 11))):
            seen = {
                (
                    tuple(
                        printed(t, c, m, d)["baseline"]
                        for c in ((group,) if group == "Car" else CLASSES + ("Overall",))
                        for m in ("bbox", "bev", "3d", "aos")
                        for d in ("Easy", "Moderate", "Hard")
                    ),
                    printed(t, group, "3d", "Moderate")["baseline_ms"],
                )
                for t in tables
            }
            self.assertEqual(len(seen), 1, group)


class CombinedRun(unittest.TestCase):
    def test_exact_headline(self):
        control = D(printed(11, "Overall", "3d", "Moderate")["baseline"])
        run = D(log_value("Overall", "3d", "Moderate"))
        self.assertEqual((control, run), (D("60.71"), D("61.3079")))
        self.assertEqual(run - control, D("0.5979"))
        self.assertEqual(q(pct(run, control), "0.0001"), D("0.9848"))
        self.assertEqual(q(pct(run, control)), D("0.98"))
        row = printed(11, "Overall", "3d", "Moderate")
        self.assertEqual(D(row["experiment_ms"]) - D(row["baseline_ms"]), D("-17.6"))
        self.assertEqual(q(pct(row["experiment_ms"], row["baseline_ms"]), "0.0001"), D("-13.7393"))
        self.assertEqual(q(pct(row["experiment_ms"], row["baseline_ms"])), D("-13.74"))

    def test_per_class_log_against_printed_control(self):
        expected = {"Pedestrian": "1.3551", "Cyclist": "0.8818", "Car": "-0.4632", "Overall": "0.5979"}
        for category, delta in expected.items():
            control = D(printed(11, category, "3d", "Moderate")["baseline"])
            self.assertEqual(D(log_value(category, "3d", "Moderate")) - control, D(delta), category)

    def test_combined_against_run_10(self):
        run10 = printed(10, "Overall", "3d", "Moderate")
        run11 = printed(11, "Overall", "3d", "Moderate")
        self.assertEqual(D(run11["experiment_ms"]) - D(run10["experiment_ms"]), D("7.5"))
        self.assertEqual(q(D(log_value("Overall", "3d", "Moderate")) - D(run10["experiment"])), D("0.93"))

    def test_precision_bounds(self):
        """README "Precision": the control is printed with 2 decimals and the times to 0.1 ms."""
        run = D(log_value("Overall", "3d", "Moderate"))
        # A rounded control lies in [60.705, 60.715), a truncated one in [60.71, 60.72).
        low, high = run - D("60.72"), run - D("60.705")
        self.assertEqual((q(low, "0.001"), q(high, "0.001")), (D("0.588"), D("0.603")))
        self.assertEqual(q(run - D("60.71")), D("0.60"))
        # Times rounded to 0.1 ms: run in [110.45, 110.55], control in [128.05, 128.15].
        self.assertEqual((q(pct("110.45", "128.15")), q(pct("110.55", "128.05"))), (D("-13.81"), D("-13.67")))
        self.assertEqual(q(pct("110.5", "128.1"), "0.1"), D("-13.7"))

    def test_readme_subtitle_numbers(self):
        """README subtitle: the combined run at the precision the inputs support, derived from the data."""
        row = printed(11, "Overall", "3d", "Moderate")
        control, run = D(row["baseline"]), D(log_value("Overall", "3d", "Moderate"))
        change = q(pct(row["experiment_ms"], row["baseline_ms"]), "0.1")
        subtitle = (ROOT / "README.md").read_text(encoding="utf-8").splitlines()[2]
        self.assertIn(f"3D AP40 Moderate {control} → {q(run)} (+{q(run - control)} pp)", subtitle)
        self.assertIn(f"{row['baseline_ms']} → {row['experiment_ms']} ms (−{-change} %)", subtitle)

    def test_runs_8_and_10_do_not_add_up(self):
        """README: adding run 8 (car-only) to run 10 would predict -0.47 pp and 249.0 ms."""
        run8, run10 = printed(8, "Car", "3d", "Moderate"), printed(10, "Overall", "3d", "Moderate")
        dpp = lambda r: D(r["experiment"]) - D(r["baseline"])
        dms = lambda r: D(r["experiment_ms"]) - D(r["baseline_ms"])
        self.assertEqual(dpp(run8) + dpp(run10), D("-0.47"))
        self.assertEqual(D(run10["baseline_ms"]) + dms(run8) + dms(run10), D("249.0"))
        run11 = printed(11, "Overall", "3d", "Moderate")
        self.assertEqual(D(log_value("Overall", "3d", "Moderate")) - D(run11["baseline"]), D("0.5979"))
        self.assertEqual(D(run11["experiment_ms"]), D("110.5"))


class CyclistDiscrepancy(unittest.TestCase):
    def test_two_sources(self):
        self.assertEqual(printed(11, "Cyclist", "3d", "Moderate")["experiment"], "69.45")
        self.assertEqual(log_value("Cyclist", "3d", "Moderate"), "60.5718")
        self.assertEqual(log_value("Cyclist", "aos", "Moderate"), "69.45")
        self.assertEqual(D("69.45") - D("60.5718"), D("8.8782"))

    def test_class_means(self):
        log_mean = sum(D(log_value(c, "3d", "Moderate")) for c in CLASSES) / 3
        self.assertEqual(log_mean, D("61.3079"))
        self.assertEqual(log_mean, D(log_value("Overall", "3d", "Moderate")))
        printed_mean = sum(D(printed(11, c, "3d", "Moderate")["experiment"]) for c in CLASSES) / 3
        self.assertEqual(q(printed_mean, "0.0001"), D("64.2667"))
        self.assertEqual(q(printed_mean - D("61.31"), "0.0001"), D("2.9567"))

    def test_3d_cannot_exceed_bev(self):
        self.assertGreater(D("69.45"), D(printed(11, "Cyclist", "bev", "Moderate")["experiment"]))
        for row in logged():
            if row["metric"] == "3d":
                bev = next(r for r in logged() if (r["category"], r["metric"]) == (row["category"], "bev"))
                for d in ("easy", "moderate", "hard"):
                    self.assertLessEqual(D(row[d]), D(bev[d]))


class Table11AgainstLog(unittest.TestCase):
    def test_four_mismatches_and_five_truncations(self):
        cells = table11_vs_log()
        self.assertEqual(len(cells), 48)
        kinds = {}
        for category, metric, difficulty, p, v, kind in cells:
            kinds.setdefault(kind, []).append((category, metric, difficulty, p, v))
        self.assertEqual(
            sorted(kinds["mismatch"]),
            sorted(
                [
                    ("Cyclist", "3d", "Moderate", "69.45", "60.5718"),
                    ("Cyclist", "bev", "Moderate", "65.77", "65.7220"),
                    ("Cyclist", "aos", "Moderate", "68.89", "69.45"),
                    ("Overall", "aos", "Moderate", "68.12", "68.78"),
                ]
            ),
        )
        self.assertEqual(
            sorted(kinds["truncation"]),
            sorted(
                [
                    ("Pedestrian", "bev", "Moderate", "55.76", "55.7670"),
                    ("Cyclist", "bbox", "Easy", "88.99", "88.9985"),
                    ("Car", "3d", "Moderate", "75.27", "75.2768"),
                    ("Overall", "bev", "Moderate", "69.95", "69.9561"),
                    ("Overall", "3d", "Easy", "72.91", "72.9158"),
                ]
            ),
        )
        self.assertEqual((len(kinds["exact"]), len(kinds["rounding"])), (10, 29))

    def test_printed_aos_cells_equal_table_10(self):
        for category in ("Cyclist", "Overall"):
            self.assertEqual(
                printed(11, category, "aos", "Moderate")["experiment"],
                printed(10, category, "aos", "Moderate")["experiment"],
            )

    def test_44_cells_agree_and_overall_3d_easy(self):
        """README: 44 of 48 cells agree within 0.01; Overall 3D Easy reads 72.92 (log) or 72.91 (printed)."""
        agree = [cell for cell in table11_vs_log() if abs(D(cell[3]) - D(cell[4])) <= D("0.01")]
        self.assertEqual(len(agree), 44)
        self.assertEqual(
            tuple(log_value("Overall", "3d", d) for d in ("Easy", "Moderate", "Hard")),
            ("72.9158", "61.3079", "57.1220"),
        )
        self.assertEqual(q(D(log_value("Overall", "3d", "Easy"))), D("72.92"))
        self.assertEqual(printed(11, "Overall", "3d", "Easy")["experiment"], "72.91")

    def test_viewer_note_lists_the_mismatches(self):
        page = " ".join((ROOT / "view.html").read_text(encoding="utf-8").split())
        for text in (
            "Cyclist 3D Moderate 69.45 printed vs 60.5718 logged",
            "Cyclist BEV Moderate 65.77 vs 65.7220",
            "Cyclist AOS Moderate 68.89 vs 69.45",
            "Overall AOS Moderate 68.12 vs 68.78",
            "Five further cells differ by less than 0.01",
        ):
            self.assertIn(text, page)


class PrintedTableConsistency(unittest.TestCase):
    def test_class_mean_equals_overall_except_three_table_11_cells(self):
        failing = set()
        for table in (10, 11):
            for column in ("baseline", "experiment"):
                for metric in ("bbox", "bev", "3d", "aos"):
                    for difficulty in ("Easy", "Moderate", "Hard"):
                        mean = sum(D(printed(table, c, metric, difficulty)[column]) for c in CLASSES) / 3
                        overall = D(printed(table, "Overall", metric, difficulty)[column])
                        if abs(mean - overall) > D("0.01"):
                            failing.add((table, column, metric, difficulty))
        self.assertEqual(
            failing,
            {(11, "experiment", m, "Moderate") for m in ("bev", "3d", "aos")},
        )

    def test_log_class_mean_equals_logged_overall(self):
        for metric in ("bbox", "bev", "3d", "aos"):
            tolerance = D("0.007") if metric == "aos" else D("0.0001")
            for d in ("Easy", "Moderate", "Hard"):
                mean = sum(D(log_value(c, metric, d)) for c in CLASSES) / 3
                self.assertLessEqual(abs(mean - D(log_value("Overall", metric, d))), tolerance)

    def test_physical_consistency_flags(self):
        """3D <= BEV and AOS <= 2D must hold for a real evaluator output; 3D > 2D is only atypical."""
        flags = set()
        for r in results():
            if r["metric"] != "bbox":
                continue
            for column in ("baseline", "experiment"):
                key = (r["table"], r["category"], r["difficulty"], column)
                cell = lambda metric: D(printed(r["table"], r["category"], metric, r["difficulty"])[column])
                if cell("3d") > cell("bev"):
                    flags.add(("3D > BEV",) + key)
                if cell("3d") == cell("bev"):
                    flags.add(("3D == BEV",) + key)
                if cell("aos") > cell("bbox"):
                    flags.add(("AOS > 2D",) + key)
                if cell("3d") > cell("bbox"):
                    flags.add(("3D > 2D",) + key)
        self.assertEqual(
            flags,
            {
                ("3D > BEV", "11", "Cyclist", "Moderate", "experiment"),
                ("AOS > 2D", "7", "Car", "Hard", "experiment"),
                ("3D == BEV", "6", "Car", "Easy", "experiment"),
                ("3D > 2D", "6", "Car", "Easy", "experiment"),
                ("3D > 2D", "6", "Car", "Moderate", "experiment"),
                ("3D > 2D", "6", "Car", "Hard", "experiment"),
            },
        )


class ConfigurationFacts(unittest.TestCase):
    def setUp(self):
        self.cfg = runpy.run_path(str(ROOT / "configs/combined.py"))
        self.model = self.cfg["model"]

    def test_confounders(self):
        base = runpy.run_path(str(ROOT / "configs/baseline.py"))["model"]
        l1 = runpy.run_path(str(ROOT / "configs/l1.py"))["model"]
        layer = lambda m: m["data_preprocessor"]["voxel_layer"]["max_num_points"]
        self.assertEqual((layer(base), layer(l1), layer(self.model)), (32, 32, 64))
        loss = base["bbox_head"]["loss_bbox"]
        self.assertEqual((loss["type"], loss["beta"], loss["loss_weight"]), ("mmdet.SmoothL1Loss", 1 / 9, 2.0))
        self.assertNotIn("bbox_head", l1)  # run 10 inherits L1 with weight 0.25 from combined.py
        self.assertEqual(
            self.model["bbox_head"]["loss_bbox"],
            {"type": "mmdet.L1Loss", "reduction": "mean", "loss_weight": 0.25},
        )
        self.assertNotIn("randomness", self.cfg)  # no seed recorded

    def test_pipeline_shapes(self):
        layer = self.model["data_preprocessor"]["voxel_layer"]
        lo, hi, size = layer["point_cloud_range"][:3], layer["point_cloud_range"][3:], layer["voxel_size"]
        grid = [round((D(str(b)) - D(str(a))) / D(str(s))) for a, b, s in zip(lo, hi, size)]
        self.assertEqual(grid, [432, 496, 1])
        self.assertEqual(grid[0] * grid[1], 214272)
        self.assertEqual(self.model["middle_encoder"]["output_shape"], [grid[1], grid[0]])
        h, w, shapes = grid[1], grid[0], []
        for stride, channels in zip(self.model["backbone"]["layer_strides"], self.model["backbone"]["out_channels"]):
            h, w = (h + 2 - 3) // stride + 1, (w + 2 - 3) // stride + 1
            shapes.append((channels, h, w))
        self.assertEqual(shapes, [(64, 248, 216), (128, 124, 108), (256, 62, 54)])
        neck = self.model["neck"]
        ups = {((hh - 1) * s + s, (ww - 1) * s + s) for (_, hh, ww), s in zip(shapes, neck["upsample_strides"])}
        self.assertEqual(ups, {(248, 216)})
        self.assertEqual(sum(neck["out_channels"]), 384)
        anchors = self.model["bbox_head"]["anchor_generator"]
        per_cell = len(anchors["sizes"]) * len(anchors["rotations"])
        self.assertEqual(per_cell, 6)
        self.assertEqual(248 * 216 * per_cell, 321408)
        classes = self.model["bbox_head"]["num_classes"]
        self.assertEqual((per_cell * classes, per_cell * 7, per_cell * 2), (18, 42, 12))
        test_cfg = self.model["test_cfg"]
        self.assertEqual(
            (test_cfg["nms_pre"], test_cfg["score_thr"], test_cfg["nms_thr"], test_cfg["max_num"]),
            (100, 0.1, 0.01, 50),
        )

    def test_config_values_quoted_in_the_readme(self):
        layer = self.model["data_preprocessor"]["voxel_layer"]
        self.assertEqual(layer["point_cloud_range"], [0, -39.68, -3, 69.12, 39.68, 1])
        self.assertEqual(layer["voxel_size"], [0.16, 0.16, 4])
        self.assertEqual(tuple(layer["max_voxels"]), (16000, 40000))
        anchors = self.model["bbox_head"]["anchor_generator"]
        self.assertEqual(anchors["sizes"], [[0.8, 0.6, 1.73], [1.76, 0.6, 1.73], [3.9, 1.6, 1.56]])
        self.assertEqual([r[2] for r in anchors["ranges"]], [-0.6, -0.6, -1.78])  # bottom z of each class
        self.assertEqual(anchors["rotations"], [0, 1.57])

    def test_040_m_pillars_do_not_fit_the_recovered_range(self):
        """README Limitations: 172.8 x 198.4 cells; rounded to 173 x 198 the SECONDFPN maps do not align."""
        x, y = D("69.12") / D("0.40"), D("79.36") / D("0.40")
        self.assertEqual((x, y), (D("172.8"), D("198.4")))
        w, h = round(x), round(y)
        self.assertEqual((w, h), (173, 198))
        upsampled = []
        for stride, up in zip(self.model["backbone"]["layer_strides"], self.model["neck"]["upsample_strides"]):
            h, w = (h + 2 - 3) // stride + 1, (w + 2 - 3) // stride + 1
            upsampled.append((h * up, w * up))
        self.assertEqual(upsampled, [(99, 87), (100, 88), (100, 88)])  # three different-size maps cannot be concatenated

    def test_worked_example(self):
        """README hand example: illustrative point (10.02, -1.04, 0.30), float32 like the voxel kernel."""
        f32 = lambda v: struct.unpack("<f", struct.pack("<f", v))[0]
        x_min, y_min, z_min = 0.0, -39.68, -3.0
        col = math.floor(f32(f32(f32(10.02) - f32(x_min)) / f32(0.16)))
        row = math.floor(f32(f32(f32(-1.04) - f32(y_min)) / f32(0.16)))
        layer = math.floor(f32(f32(f32(0.30) - f32(z_min)) / f32(4.0)))
        self.assertEqual((col, row, layer), (62, 241, 0))
        point = (D("10.02"), D("-1.04"), D("0.30"))
        self.assertTrue(D("0") < point[0] < D("69.12") and D("-39.68") < point[1] < D("39.68") and D("-3") < point[2] < D("1"))
        centre = (D("0.16") * col + D("0.08"), D("0.16") * row + D("-39.68") + D("0.08"), D("-1.00"))
        self.assertEqual(centre, (D("10.00"), D("-1.04"), D("-1.00")))
        span = ((D("0.16") * col, D("0.16") * (col + 1)), (D("-39.68") + D("0.16") * row, D("-39.68") + D("0.16") * (row + 1)))
        self.assertEqual(span, ((D("9.92"), D("10.08")), (D("-1.12"), D("-0.96"))))
        self.assertEqual(tuple(p - c for p, c in zip(point, centre)), (D("0.02"), D("0.00"), D("1.30")))
        self.assertEqual(row * 432 + col, 104174)
        fpn = (row // 2, col // 2)
        self.assertEqual(fpn, (120, 31))
        self.assertEqual((fpn[0] // 2, fpn[1] // 2, fpn[0] // 4, fpn[1] // 4), (60, 15, 30, 7))
        anchor = (D("0.16") + D("0.32") * fpn[1], D("-39.68") + D("0.16") + D("0.32") * fpn[0])
        self.assertEqual(anchor, (D("10.08"), D("-1.12")))
        first = (fpn[0] * 216 + fpn[1]) * 6
        self.assertEqual((first, first + 5), (155706, 155711))  # the six anchors of this cell


if __name__ == "__main__":
    unittest.main()
