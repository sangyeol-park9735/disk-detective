"""Send recorded envelopes to Sentry with their original times.

    set SENTRY_DSN=...
    python send_spool.py v1-a v2-a v3-a

Only the address and the sending time in the envelope header change. Spans, times and token counts are sent as recorded. A sent file moves to spool/<run>/sent.
"""
import datetime, json, os, pathlib, sys
import httpx
from sentry_sdk.utils import Dsn

dsn = Dsn(os.environ["SENTRY_DSN"])
auth = dsn.to_auth("disk-detective/1.0")
for run in sys.argv[1:]:
    folder = pathlib.Path(__file__).parent / "spool" / run
    (folder / "sent").mkdir(exist_ok=True)
    for f in sorted(folder.glob("*.envelope")):
        head, _, body = f.read_bytes().partition(b"\n")
        h = json.loads(head)
        if "trace" in h: h["trace"]["public_key"] = dsn.public_key
        h["sent_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()   # an old value would look like a wrong clock
        r = httpx.post(auth.get_api_url(), content=json.dumps(h).encode() + b"\n" + body, timeout=30,
                       headers={"X-Sentry-Auth": auth.to_header(), "Content-Type": "application/x-sentry-envelope"})
        print(run, f.name, r.status_code)
        r.raise_for_status()
        f.rename(folder / "sent" / f.name)
