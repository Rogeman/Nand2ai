"""Reading the student's Jack sources: which subroutines are still TODO."""

from __future__ import annotations

import re
from pathlib import Path

_SUB = re.compile(r"\b(constructor|function|method)\s+[A-Za-z_]\w*\s+([A-Za-z_]\w*)\s*\(")


def _strip_strings(src):
    return re.sub(r'"[^"\n]*"', '""', src)


def subroutines(src: str) -> dict[str, str]:
    """name -> body text (including comments) for every subroutine in a class."""
    src = _strip_strings(src)
    out = {}
    for m in _SUB.finditer(src):
        i = src.find("{", m.end())
        if i < 0:
            continue
        depth, j = 0, i
        while j < len(src):
            if src[j] == "{":
                depth += 1
            elif src[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        out[m.group(2)] = src[i:j + 1]
    return out


def todo_functions(jack_dir: Path) -> set[str]:
    """'Class.name' of every subroutine whose body still contains TODO."""
    todo = set()
    for f in jack_dir.glob("*.jack"):
        for name, body in subroutines(f.read_text()).items():
            if "TODO" in body:
                todo.add(f"{f.stem}.{name}")
    return todo


def defined_functions(jack_dir: Path) -> set[str]:
    out = set()
    for f in jack_dir.glob("*.jack"):
        out |= {f"{f.stem}.{n}" for n in subroutines(f.read_text())}
    return out
