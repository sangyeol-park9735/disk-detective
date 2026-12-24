"""Second version: the tools of v1, word for word. Only the clock is gone from the system prompt."""
from disk import HOME
from tools_v1 import TOOLS

def system():
    return ("You are Disk Detective. You answer questions about what is stored on a disk.\n"
            f"The home folder is {HOME}.\n"
            "Use the tools to look before you answer. When you know the answer, reply with one short sentence.")
