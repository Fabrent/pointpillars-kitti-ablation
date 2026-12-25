"""Repository checks: original files unchanged, reproducible build, offline page, links, media."""

import hashlib
import re
import unittest

from audit import ROOT
from build import render

# Original evidence and configuration files. They must keep these bytes (see docs/evidence.md).
ORIGINALS = {
    "data/kitti.csv": "3c74c7a23a904c239266d33ac1a71ad7c628ec83cf8ecbccd2f8b19b0d10df4c",
    "data/appendix.csv": "a1181af184225ba0406cd25996846e45321299cdd23fe92b82c814b28e721216",
    "docs/ap40.png": "158344a855db313cbfe9d04523fc02094153ea5bae57942b9d34c987aff90c3d",
    "docs/ap11.png": "1cf45b4071cbfda75ad7655a358ac34fe664a67d1bc765078d6d3c50928ebc48",
    "configs/combined.py": "a5e14226bb501d6fdc48859762b8af83cfcccf17af7dd086454a865b9a9dddbf",
    "configs/baseline.py": "ef3601a225429e1206511b17ef8352276d9d05409d23f7e73e39331775138bdb",
    "configs/l1.py": "0a4edcfdb7b9983ddd6312c9042f411d906dd639709ab4759f7bac9c447caf4c",
}

DOCS = ["README.md", "CHANGELOG.md"] + sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "docs").glob("*.md"))


class Originals(unittest.TestCase):
    def test_hashes(self):
        for name, digest in ORIGINALS.items():
            self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), digest, name)

    def test_evidence_register_lists_the_hashes(self):
        register = (ROOT / "docs/evidence.md").read_text(encoding="utf-8")
        for name, digest in ORIGINALS.items():
            self.assertIn(digest, register, name)


class Build(unittest.TestCase):
    def test_index_is_reproducible(self):
        self.assertEqual(render().encode("utf-8"), (ROOT / "index.html").read_bytes())

    def test_index_uses_no_network(self):
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        for pattern in (
            r"""(?:src|href)\s*=\s*["']?(?:https?:)?//""",
            r"<link\b",
            r"@import",
            r"url\(\s*['\"]?(?:https?:)?//",
            r"\bfetch\s*\(",
            r"XMLHttpRequest",
            r"WebSocket",
            r"EventSource",
            r"sendBeacon",
            r"\bimport\s*\(",
            r"<iframe\b",
        ):
            self.assertIsNone(re.search(pattern, page), pattern)


class Links(unittest.TestCase):
    LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)|<img\s[^>]*src=\"([^\"]+)\"")

    def test_relative_links_and_images_exist(self):
        for doc in DOCS:
            path = ROOT / doc
            text = path.read_text(encoding="utf-8")
            text = re.sub(r"```.*?```", "", text, flags=re.S)
            for match in self.LINK.finditer(text):
                target = match.group(1) or match.group(2)
                if re.match(r"[a-z]+:", target) or target.startswith("#"):
                    continue
                target = target.split("#", 1)[0]
                self.assertTrue((path.parent / target).exists(), f"{doc}: {target}")

    def test_no_dangling_report_references(self):
        for doc in DOCS + ["view.html", "analysis.ipynb"]:
            text = (ROOT / doc).read_text(encoding="utf-8")
            for phrase in ("Appendix A", "Appendix B", "chapter 4", "Sections 5.3", "2.03%", "2.03 %"):
                for line in text.splitlines():
                    if phrase in line:
                        # Allowed only where the register explains what was removed.
                        self.assertIn(doc, ("docs/evidence.md", "docs/decisions.md", "CHANGELOG.md"), (doc, line))


class Media(unittest.TestCase):
    def test_tour_gif_limits(self):
        data = (ROOT / "docs/tour.gif").read_bytes()
        self.assertTrue(data.startswith(b"GIF89a"))
        width = int.from_bytes(data[6:8], "little")
        self.assertTrue(960 <= width <= 1100, width)
        self.assertLessEqual(len(data), 3 * 1024 * 1024)
        self.assertIn(b"NETSCAPE2.0", data[:2048])  # loops

    def test_readme_numbers(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for text in (
            "60.71",
            "61.3079",
            "+0.5979 pp",
            "+0.98 %",
            "128.1",
            "110.5",
            "−13.74 %",
            "69.45",
            "60.5718",
            "104,174",
            "(120, 31)",
            "docs/tour.gif",
            "synthetic",
        ):
            self.assertIn(text, readme)


class Presentation(unittest.TestCase):
    """Title, subtitle, viewer title, description, topics and repository name (docs/decisions.md, records 1 and 2)."""

    H1 = "# PointPillars LiDAR 3D object detection on KITTI: six single-run ablations"
    SUBTITLE = (
        "Six single runs vs their own controls. Combined run: 3-class 3D AP40 Moderate 60.71 → 61.31 (+0.60 pp); "
        "training-step time 128.1 → 110.5 ms (−13.7 %)."
    )
    VIEWER_TITLE = "PointPillars KITTI ablations | 3D AP40 vs training-step time"
    DESCRIPTION = (
        "LiDAR 3D object detection with PointPillars on KITTI (MMDetection3D): six single-run ablations, "
        "AP40 vs training-step time, table-vs-log audit, offline explorer"
    )
    TOPICS = (
        "pointpillars, kitti, kitti-dataset, 3d-object-detection, 3d-detection, object-detection, lidar, "
        "lidar-point-cloud, lidar-object-detection, point-cloud, birds-eye-view, mmdetection3d, openmmlab, "
        "ablation-study, autonomous-driving, deep-learning, computer-vision, data-visualization, python"
    )
    REPOSITORY = "pointpillars-kitti-ablation"
    OLD_NAME = "pointpillars-study"

    def test_readme_title_and_badge(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        lines = readme.splitlines()
        self.assertEqual(lines[0], self.H1)
        self.assertEqual((lines[1], lines[2]), ("", self.SUBTITLE))  # the first line under the H1
        self.assertRegex(readme, r"\]\(https://github\.com/[^/)]+/" + self.REPOSITORY + r"/actions/workflows/ci\.yml/badge\.svg\)")

    def test_viewer_title(self):
        for name in ("view.html", "index.html"):
            page = (ROOT / name).read_text(encoding="utf-8")
            self.assertEqual(re.findall(r"<title>([^<]*)</title>", page)[0], self.VIEWER_TITLE, name)

    def test_records_hold_the_final_values(self):
        topics = self.TOPICS.split(", ")
        self.assertEqual(len(set(topics)), 19)
        decisions = (ROOT / "docs/decisions.md").read_text(encoding="utf-8")
        for text in (
            f'"{self.H1[2:]}"',
            f'"{self.SUBTITLE}"',
            f'"{self.VIEWER_TITLE}"',
            f'"{self.DESCRIPTION}" ({len(self.DESCRIPTION)} characters)',
            f"**Topics** ({len(topics)}). {self.TOPICS}.",
        ):
            self.assertIn(text, decisions)
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        for text in (f'"{self.H1[2:]}"', f'"{self.VIEWER_TITLE}"'):
            self.assertIn(text, changelog)

    def test_old_repository_name_only_in_the_rename_records(self):
        for doc in DOCS + ["view.html", ".github/workflows/ci.yml"]:
            if doc not in ("CHANGELOG.md", "docs/decisions.md"):
                self.assertNotIn(self.OLD_NAME, (ROOT / doc).read_text(encoding="utf-8"), doc)

    def test_line_endings_are_pinned(self):
        """Without these rules a Windows clone (core.autocrlf=true) breaks the hash and rebuild checks."""
        rules = (ROOT / ".gitattributes").read_text(encoding="utf-8").splitlines()
        for rule in ("* text=auto eol=lf", "data/*.csv -text", "*.png binary", "*.gif binary"):
            self.assertIn(rule, rules)


if __name__ == "__main__":
    unittest.main()
