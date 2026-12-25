import csv, json
from audit import ROOT, results

with (ROOT / "data/appendix.csv").open() as f:
    log = list(csv.DictReader(f))
page = (
    (ROOT / "view.html")
    .read_text()
    .replace("TABLES", json.dumps(results()))
    .replace("APPENDIX", json.dumps(log))
)
(ROOT / "index.html").write_text(page)
