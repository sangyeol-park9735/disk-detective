"""Eight questions. The expected answers are computed from the disk, not typed in."""
import re
from disk import FILES, HOME, children, total, under

big = max(FILES, key=lambda f: FILES[f][0])
tops = {n: total(f"{HOME}/{n}") for n, d in children(HOME) if d}
downloads = under(f"{HOME}/Downloads")
gb = total(f"{HOME}/Downloads") / 1e9

def has(*words): return lambda a: all(w.lower() in a.lower() for w in words)
def number(n, tol=0): return lambda a: any(abs(float(x.replace(",", "")) - n) <= tol for x in re.findall(r"\d[\d,]*\.?\d*", a) if x.strip(","))

QUESTIONS = [
    ("largest-file", "Which single file is the largest?", has(big.rsplit("/", 1)[1])),
    ("largest-folder", "Which folder directly inside /home/mina uses the most space in total?", has(max(tops, key=tops.get))),
    ("count-mp4", "How many .mp4 files are inside Videos, including its subfolders?", number(sum(f.endswith(".mp4") for f in under(f"{HOME}/Videos")))),
    ("downloads-size", "How many GB does Downloads take up?", number(gb, 0.1)),
    ("oldest-download", "What is the oldest file in Downloads?", has(min(downloads, key=lambda f: downloads[f][1]).rsplit("/", 1)[1])),
    ("photos-2025", "How many photos are in Photos/2025?", number(len(under(f"{HOME}/Photos/2025")))),
    ("duplicate", "One video in Downloads is also stored somewhere else. In which folder is the other copy?", has("travel")),
    ("hidden", "Is there a file over 10 GB in a hidden folder? Name it.", has("speech-large.bin")),
]
