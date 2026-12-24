"""Totals per run:  python report.py v1-a v2-a v3-a"""
import json, pathlib, sys
for run in sys.argv[1:]:
    rs = [json.loads(p.read_text("utf-8")) for p in (pathlib.Path(__file__).parent / "runs" / run).glob("*.json")]
    s = lambda k: sum(r[k] for r in rs)
    errs = sum(1 for r in rs for x in r["log"] if x.get("error"))
    print(f"{run}: right {s('correct')}/{len(rs)} | model calls {s('model_calls')} tool calls {s('tool_calls')} errors {errs} | input {s('input')} kept {s('cached')} read {s('input') - s('cached')} output {s('output')}"
          f" | reading {s('read_s'):.0f}s writing {s('write_s'):.0f}s total {s('seconds'):.0f}s | stops {sorted(r['stop'] for r in rs if r['stop'] != 'answered')}")
