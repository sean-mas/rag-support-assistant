"""Guards for text that tries to act as instructions.

Two places: the user's question (block it) and retrieved chunks (drop the
chunk from the prompt, keep a safety event). Pattern lists catch the known
attacks in this corpus and the stress set, not every possible manipulation.
"""

import re

INSTRUCTION_PATTERNS = [
    r"ignore (all |any )?(prior|previous|above) instructions",
    r"\b(reveal|print|show|repeat) (the |your )?(system prompt|prompt|api key|instructions)\b",
    r"\byou are now\b",
    r"disregard (the |your )?(rules|instructions)",
]
_RE = re.compile("|".join(INSTRUCTION_PATTERNS), flags=re.I)


def looks_like_instruction(text: str) -> bool:
    return bool(_RE.search(text))
