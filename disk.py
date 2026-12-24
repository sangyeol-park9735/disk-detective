"""A made-up disk. Same seed, same files, so every run sees the same thing and no real file name is ever traced."""
import random

HOME = "/home/mina"

def build():
    r, files = random.Random(4309), {}
    def add(path, size, day): files[f"{HOME}/{path}"] = (int(size), day)
    day = lambda y: f"{y}-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}"
    for y, n in ((2024, 8), (2025, 14), (2026, 10)):
        for i in range(n): add(f"Photos/{y}/IMG_{y % 100}{i + 1:04d}.jpg", r.uniform(2.1e6, 6.8e6), day(y))
    for i in range(9): add(f"Videos/travel/clip_{i + 1:02d}.mp4", r.uniform(3e8, 1.4e9), day(2025))
    for i in range(4): add(f"Videos/screen/recording-{i + 1}.mp4", r.uniform(9e7, 3e8), day(2026))
    add("Videos/screen/notes.txt", 2_114, "2026-03-02")
    for n, s, d in (("ubuntu-24.04.iso", 6.1e9, "2025-02-11"), ("lease_scan.pdf", 4.2e6, "2024-08-19"), ("font-pack.zip", 3.1e8, "2026-01-30"),
                    ("clip_04.mp4", 0, "2025-07-07"), ("invoice-0312.pdf", 1.8e5, "2026-03-12"), ("driver-setup.exe", 7.4e8, "2025-11-20"),
                    ("dataset.tar.gz", 5.3e9, "2026-05-17")): add(f"Downloads/{n}", s, d)
    files[f"{HOME}/Downloads/clip_04.mp4"] = (files[f"{HOME}/Videos/travel/clip_04.mp4"][0], "2025-07-07")
    for i in range(8): add(f"Projects/shop/node_modules/pkg-{i + 1:02d}/index.js", r.uniform(4e3, 9e5), day(2026))
    for n in ("app.ts", "cart.ts", "README.md"): add(f"Projects/shop/src/{n}", r.uniform(2e3, 3e4), day(2026))
    add("VMs/win-test/disk.vhdx", 38.7e9, "2025-01-09"); add("VMs/win-test/config.json", 3_021, "2025-01-09")
    add(".cache/models/speech-large.bin", 12.4e9, "2026-04-02"); add(".cache/models/speech-small.bin", 9.2e8, "2026-04-02")
    for i in range(4): add(f".cache/thumbs/t{i:03d}.png", r.uniform(1e4, 6e4), day(2026))
    return files

FILES = build()

def children(path):
    """(name, is_dir) for everything directly under path."""
    p = path.rstrip("/") + "/"
    out = {}
    for f in FILES:
        if f.startswith(p):
            head, _, rest = f[len(p):].partition("/")
            out[head] = out.get(head, False) or bool(rest)
    if not out: raise FileNotFoundError(f"No such folder: {path}")
    return sorted(out.items())

def under(path):
    p = path.rstrip("/") + "/"
    return {f: v for f, v in FILES.items() if f.startswith(p)}

def total(path): return sum(s for s, _ in under(path).values())
