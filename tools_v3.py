"""Third version: the prompt of v2, and tools that do the arithmetic."""
import fnmatch
from disk import FILES, children, total, under
from tools_v2 import system

SHOW = 12

def size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1000 or unit == "GB": return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1000

def list_dir(path):
    p, rows = path.rstrip("/"), []
    for name, is_dir in children(path):
        if is_dir: rows.append((total(f"{p}/{name}"), f"{name}/ (folder, {len(under(f'{p}/{name}'))} files inside)"))
        else: rows.append((FILES[f"{p}/{name}"][0], f"{name} (file, {FILES[f'{p}/{name}'][1]})"))
    rows.sort(reverse=True)
    more = [f"... and {len(rows) - SHOW} smaller entries"] if len(rows) > SHOW else []
    return "\n".join([f"{p}: {len(under(p))} files, {size(total(p))} in total. Biggest first:"] + [f"{size(s)}  {n}" for s, n in rows[:SHOW]] + more)

ORDER = {"largest": lambda f: -FILES[f][0], "oldest": lambda f: FILES[f][1], "newest": lambda f: "".join(chr(255 - ord(c)) for c in FILES[f][1])}

def find_files(pattern, folder, order):
    hits = sorted((f for f in under(folder) if fnmatch.fnmatch(f.rsplit("/", 1)[1], pattern)), key=ORDER[order])
    more = [f"... and {len(hits) - SHOW} more"] if len(hits) > SHOW else []
    return "\n".join([f"{len(hits)} files match, {size(sum(FILES[f][0] for f in hits))} in total. {order.capitalize()} first:"]
                     + [f"{size(FILES[f][0])}  {FILES[f][1]}  {f}" for f in hits[:SHOW]] + more)

TOOLS = {
    "list_dir": (list_dir, "Show one folder: how many files it holds, its total size, and its biggest entries with their sizes. Hidden folders are included.", {"path": "Absolute folder path"}),
    "find_files": (find_files, "Search a folder and all its subfolders for files. Gives the number of matches, their total size, and the first few with size, date and full path.",
                   {"pattern": "File name pattern, such as *.pdf, or * for every file", "folder": "Absolute folder path to search in", "order": "largest, oldest or newest"}),
}
