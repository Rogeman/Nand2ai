"""Reading and writing nand2tetris .tst / .cmp files.

The format matches the official nand2tetris simulators: column headers are
centred, %D values are right-aligned, and each column is
lpad + len + rpad characters wide (%D1.6.1 -> 8).
"""

from __future__ import annotations

from pathlib import Path

from .reference import signed

LPAD, LEN, RPAD = 1, 6, 1
WIDTH = LPAD + LEN + RPAD


def _center(name: str) -> str:
    left = (WIDTH - len(name)) // 2
    return " " * left + name + " " * (WIDTH - left - len(name))


def _value(v: int, bits: int) -> str:
    text = str(signed(v, bits)) if bits > 1 else str(v)
    return " " * LPAD + text.rjust(LEN) + " " * RPAD


def cmp_text(pins: list[tuple[str, int]], rows: list[dict[str, int]]) -> str:
    lines = ["|" + "|".join(_center(n) for n, _ in pins) + "|"]
    for r in rows:
        lines.append("|" + "|".join(_value(r[n], w) for n, w in pins) + "|")
    return "\n".join(lines) + "\n"


def tst_text(chip: str, inputs: list[tuple[str, int]], pins: list[tuple[str, int]],
             rows: list[dict[str, int]]) -> str:
    out = [
        f"// Public test for {chip}.hdl (nand2AI). Generated from the course reference model.",
        f"// Run it in the nand2tetris Hardware Simulator, or run the course grader.",
        "",
        f"load {chip}.hdl,",
        f"output-file {chip}.out,",
        f"compare-to {chip}.cmp,",
        "output-list " + " ".join(f"{n}%D{LPAD}.{LEN}.{RPAD}" for n, _ in pins) + ";",
        "",
    ]
    for r in rows:
        sets = ", ".join(f"set {n} {signed(r[n], w) if w > 1 else r[n]}" for n, w in inputs)
        out.append(f"{sets},\neval,\noutput;\n")
    return "\n".join(out)


TIME_W = 6


def seq_cmp_text(pins, rows) -> str:
    lines = ["|" + "time".center(TIME_W) + "|" + "|".join(_center(n) for n, _ in pins) + "|"]
    for t, r in enumerate(rows, start=1):
        lines.append("| " + str(t).ljust(TIME_W - 1) + "|" + "|".join(_value(r[n], w) for n, w in pins) + "|")
    return "\n".join(lines) + "\n"


def seq_tst_text(chip, inputs, pins, rows) -> str:
    out = [
        f"// Public test for {chip}.hdl (nand2AI). Generated from the course reference model.",
        f"// Each step sets the inputs, runs one clock cycle (tick, tock) and records the outputs.",
        "",
        f"load {chip}.hdl,",
        f"output-file {chip}.out,",
        f"compare-to {chip}.cmp,",
        "output-list time%S1.4.1 " + " ".join(f"{n}%D{LPAD}.{LEN}.{RPAD}" for n, _ in pins) + ";",
        "",
    ]
    for r in rows:
        sets = ", ".join(f"set {n} {signed(r[n], w) if w > 1 else r[n]}" for n, w in inputs)
        out.append((sets + ",\n" if sets else "") + "tick,\ntock,\noutput;\n")
    return "\n".join(out)


def parse_cmp(path: Path) -> tuple[list[str], list[list[str]]]:
    """Returns (column names, rows of cell strings). '*' cells mean 'don't care'."""
    lines = [l for l in path.read_text().splitlines() if l.strip()]
    if not lines:
        raise ValueError(f"{path.name} is empty")

    def cells(line: str) -> list[str]:
        parts = line.strip().split("|")
        return [p.strip() for p in parts[1:-1]]

    header = cells(lines[0])
    rows = [cells(l) for l in lines[1:]]
    return header, rows


def cell_to_int(text: str, bits: int) -> int | None:
    if text.startswith("*"):
        return None
    return int(text) & ((1 << bits) - 1)
