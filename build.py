"""Build index.html from the editable template view.html and the two CSV files.

The output is deterministic: the same inputs always give the same bytes.
Run `python build.py`; the tests call `render()` and compare it with index.html.
"""

import csv
import json

from audit import ROOT, results


def render():
    template = (ROOT / "view.html").read_text(encoding="utf-8")
    for token in ("TABLES", "APPENDIX"):
        # Each placeholder must appear exactly once, or the replacement would also change page text.
        if template.count(token) != 1:
            raise SystemExit(f"view.html must contain {token} exactly once")
    with (ROOT / "data/appendix.csv").open(encoding="utf-8", newline="") as f:
        log = list(csv.DictReader(f))
    rows = results()
    if len(rows) != 144 or len(log) != 16:
        raise SystemExit("unexpected number of rows in data/kitti.csv or data/appendix.csv")
    return template.replace("TABLES", json.dumps(rows)).replace("APPENDIX", json.dumps(log))


if __name__ == "__main__":
    (ROOT / "index.html").write_bytes(render().encode("utf-8"))
