"""First version: the two tools I would write without thinking about it."""
import fnmatch, time
from disk import FILES, HOME, children

def list_dir(path):
    rows = []
    for name, is_dir in children(path):
        if is_dir: rows.append(f"{'<DIR>':>14}  {'':10}  {name}")
        else:
            size, day = FILES[f"{path.rstrip('/')}/{name}"]
            rows.append(f"{size:>14}  {day}  {name}")
    return "\n".join(rows)

def find_files(pattern):
    hits = [f for f in FILES if fnmatch.fnmatch(f.rsplit("/", 1)[1], pattern)]
    return "\n".join(hits) or "no matches"

TOOLS = {
    "list_dir": (list_dir, "List a folder. Shows size in bytes, date and name.", {"path": "Absolute folder path"}),
    "find_files": (find_files, "Find files anywhere on the disk by name pattern, such as *.pdf.", {"pattern": "File name pattern"}),
}

def system():
    return ("You are Disk Detective. You answer questions about what is stored on a disk.\n"
            f"Current time: {time.strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"The home folder is {HOME}.\n"
            "Use the tools to look before you answer. When you know the answer, reply with one short sentence.")
