"""Finished RhostMUSH text as SharpMUSH should store it, for the verify scripts."""
import re

CODE = re.compile(r"(?<!%)%{1,2}[cx](?:0x[0-9a-f]{2}|<\s*#?[0-9a-f]{6}\s*>|<\s*\d{1,3}\s+\d{1,3}\s+\d{1,3}\s*>|[nhufixrgybmcw])", re.I)  # %%%cn is somebody showing a code, kept as typed
CHAR = re.compile(r"%<(?:(u)([0-9a-f]{4,6})|(\d{1,3}))>", re.I)
def plain(text):
    """The text as it should be stored: typed character codes as their characters, no colour codes, line ends as here."""
    return CODE.sub("", CHAR.sub(lambda m: chr(int(m[2], 16)) if m[1] else chr(int(m[3])), text)).replace("\r\n", "\n")
