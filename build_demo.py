"""Build docs/index.html from recorded runs:  python build_demo.py v1-a v2-a v3-a"""
import json, pathlib, sys
from questions import QUESTIONS
root, text = pathlib.Path(__file__).parent, {q[0]: q[1] for q in QUESTIONS}
rows = []
for run in sys.argv[1:]:
    for q in text:
        r = json.loads((root / "runs" / run / f"{q}.json").read_text("utf-8"))
        r["text"] = text[q]
        for s in r["log"]: s.pop("head", None); s.pop("text", None)
        rows.append(r)
(root / "docs").mkdir(exist_ok=True)
data = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")
(root / "docs/index.html").write_text((root / "demo_template.html").read_text("utf-8").replace("/*DATA*/", data), "utf-8")
print(len(rows), "runs")
