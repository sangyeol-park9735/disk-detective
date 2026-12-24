"""Disk Detective: a small local model that finds out what is filling a disk.

    python agent.py v1                 # all eight questions
    python agent.py v1 largest-file    # one question
"""
import importlib, json, os, pathlib, sys, time
import httpx, sentry_sdk
import trace_spans as trace
from questions import QUESTIONS

URL = os.environ.get("MODEL_URL", "http://127.0.0.1:18431/v1/chat/completions")
MODEL, MAX_CALLS, ROOT = "qwen3.5-2b", 8, pathlib.Path(__file__).parent

def schema(tools):
    return [{"type": "function", "function": {"name": n, "description": d, "parameters": {
        "type": "object", "properties": {k: {"type": "string", "description": v} for k, v in p.items()}, "required": list(p)}}}
        for n, (_, d, p) in tools.items()]

def ask(version, run, qid, question, check):
    v = importlib.import_module(f"tools_{version}")
    tools, msgs, log, t0 = schema(v.TOOLS), [{"role": "user", "content": question}], [], time.time()
    common = {"gen_ai.agent.name": "Disk Detective", "gen_ai.provider.name": "llama.cpp", "gen_ai.request.model": MODEL,
              "gen_ai.conversation.id": f"{run}-{qid}", "app.version": version, "app.run": run, "question.id": qid}
    sentry_sdk.traces.new_trace()
    root = trace.op("invoke_agent", "Disk Detective", common, **{"gen_ai.input.messages": trace.js([{"role": "user", "parts": [{"type": "text", "content": question}]}])})
    answer, why = "", "too many calls"
    for _ in range(MAX_CALLS):
        system, t = v.system(), time.time()
        span = trace.op("chat", MODEL, common, root, **{"gen_ai.system_instructions": system, "gen_ai.tool.definitions": trace.js(tools), "gen_ai.input.messages": trace.otel(msgs)})
        r = httpx.post(URL, timeout=1500, json={"messages": [{"role": "system", "content": system}, *msgs], "tools": tools, "temperature": 0, "max_tokens": 300}).json()
        if "error" in r:
            why = r["error"].get("type", "error")
            span.status = "error"; span.set_attribute("error.type", why); span.set_attribute("sentry.status.message", r["error"].get("message", "")[:300]); span.end()
            log.append(dict(kind="chat", t=round(t - t0, 2), secs=round(time.time() - t, 2), error=why, message=r["error"].get("message")))
            break
        m, u, tm = r["choices"][0]["message"], r["usage"], r["timings"]
        cached = u["prompt_tokens_details"]["cached_tokens"]
        for k, x in {"gen_ai.response.model": MODEL, "gen_ai.response.id": r["id"], "gen_ai.response.finish_reasons": trace.js([r["choices"][0]["finish_reason"]]),
                     "gen_ai.usage.input_tokens": u["prompt_tokens"], "gen_ai.usage.cache_read.input_tokens": cached, "gen_ai.usage.output_tokens": u["completion_tokens"],
                     "gen_ai.usage.total_tokens": u["total_tokens"], "llama.prompt_ms": tm["prompt_ms"], "llama.predicted_ms": tm["predicted_ms"], "llama.reread_tokens": tm["prompt_n"],
                     "gen_ai.output.messages": trace.otel([m])}.items(): span.set_attribute(k, x)
        span.end()
        log.append(dict(kind="chat", t=round(t - t0, 2), secs=round(time.time() - t, 2), input=u["prompt_tokens"], cached=cached, output=u["completion_tokens"],
                        read_s=round(tm["prompt_ms"] / 1000, 2), write_s=round(tm["predicted_ms"] / 1000, 2), text=m.get("content"), calls=[c["function"] for c in m.get("tool_calls") or []]))
        msgs.append(m)
        if not m.get("tool_calls"):
            answer, why = m.get("content") or "", "answered"; break
        for c in m["tool_calls"]:
            name, t, err = c["function"]["name"], time.time(), None
            s = trace.op("execute_tool", name, common, root, **{"gen_ai.tool.name": name, "gen_ai.tool.call.arguments": c["function"]["arguments"]})
            try: out = str(v.TOOLS[name][0](**json.loads(c["function"]["arguments"])))
            except Exception as e:
                out, err = f"{type(e).__name__}: {e}", type(e).__name__
                s.status = "error"; s.set_attribute("error.type", err)
            s.set_attribute("gen_ai.tool.call.result", out[:1500]); s.set_attribute("tool.result_chars", len(out)); s.end()
            log.append(dict(kind="tool", t=round(t - t0, 2), name=name, args=c["function"]["arguments"], chars=len(out), error=err, head=out[:200]))
            msgs.append({"role": "tool", "tool_call_id": c["id"], "content": out})
    ok = bool(answer) and check(answer)
    root.set_attribute("gen_ai.output.messages", trace.js([{"role": "assistant", "parts": [{"type": "text", "content": answer}]}]))
    root.set_attribute("eval.correct", ok); root.set_attribute("run.stop", why); root.end(); sentry_sdk.flush(5)
    chats = [x for x in log if x["kind"] == "chat" and "input" in x]
    rec = dict(question=qid, version=version, run=run, trace_id=root.trace_id, correct=ok, stop=why, answer=answer, seconds=round(time.time() - t0, 1),
               model_calls=len(chats), tool_calls=sum(x["kind"] == "tool" for x in log), input=sum(x["input"] for x in chats), cached=sum(x["cached"] for x in chats),
               output=sum(x["output"] for x in chats), read_s=round(sum(x["read_s"] for x in chats), 1), write_s=round(sum(x["write_s"] for x in chats), 1), log=log)
    d = ROOT / "runs" / run; d.mkdir(parents=True, exist_ok=True)
    (d / f"{qid}.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False), "utf-8")
    print(f"{'OK ' if ok else 'BAD'} {qid:16}{rec['seconds']:6}s calls={len(chats)}/{rec['tool_calls']} in={rec['input']} cached={rec['cached']} out={rec['output']} read={rec['read_s']}s write={rec['write_s']}s [{why}] {answer[:110]!r}", flush=True)

if __name__ == "__main__":
    version, only = sys.argv[1], sys.argv[2:]
    run = os.environ.get("RUN_ID") or f"{version}-{time.strftime('%m%d%H%M')}"
    print("run", run, "|", trace.init(f"disk-detective@{version}", ROOT / "spool" / run))
    for q in QUESTIONS:
        if not only or q[0] in only: ask(version, run, *q)
