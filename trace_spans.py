"""gen_ai spans for a plain chat-completions loop, sent live or kept in a spool until there is a DSN.

SENTRY_DSN set   -> spans go straight to Sentry.
SENTRY_DSN unset -> the same envelopes are written to spool/. send_spool.py uploads them later, with their original times.
"""
import json, os, pathlib, time
import sentry_sdk
from sentry_sdk.transport import Transport

class Spool(Transport):
    folder = None
    def capture_envelope(self, envelope):
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / f"{time.time_ns()}.envelope").write_bytes(envelope.serialize())

def init(release, folder):
    dsn = os.environ.get("SENTRY_DSN")
    Spool.folder = pathlib.Path(folder)
    sentry_sdk.init(dsn=dsn or "https://spool@localhost/1", transport=None if dsn else Spool, release=release, environment="lab",
                    traces_sample_rate=1.0, server_name="lab", default_integrations=False, auto_enabling_integrations=False)
    return "live" if dsn else "spool"

js = lambda x: json.dumps(x, ensure_ascii=False)

def otel(history):
    """Chat-completions messages in the shape Sentry reads: a role and a list of parts."""
    out = []
    for m in history:
        if m["role"] == "tool": parts = [{"type": "tool_call_response", "id": m["tool_call_id"], "result": m["content"]}]
        else:
            parts = [{"type": "text", "content": m["content"]}] if m.get("content") else []
            parts += [{"type": "tool_call", "id": c["id"], "name": c["function"]["name"], "arguments": c["function"]["arguments"]} for c in m.get("tool_calls") or []]
        out.append({"role": m["role"], "parts": parts})
    return json.dumps(out, ensure_ascii=False)

def op(kind, name, common, parent=None, **attrs):
    return sentry_sdk.start_span(name=f"{kind} {name}", parent_span=parent, active=False, attributes={
        "sentry.op": f"gen_ai.{kind}", "gen_ai.operation.name": kind, **common, **attrs})
