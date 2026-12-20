"""Data model for lessons: what a lesson delivers and how its chips are tested.

Public test vectors live here (and are written to each lesson's .tst/.cmp
files by `python3 -m grader --regen`). The grader always uses the vectors in
this file, so editing a .cmp file can't make a broken chip pass.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Callable

from .builtins import N2T_NAMES, REFERENCE
from .reference import to_q88, unsigned

EDGE16 = [0x0000, 0x0001, 0x00FF, 0x0100, 0x7FFF, 0x8000, 0x8001, 0xFF00, 0xFFFF]
EDGE8 = [0x00, 0x01, 0x0F, 0x10, 0x7F, 0x80, 0xFE, 0xFF]


@dataclass
class ChipTest:
    """How one chip is tested.

    Combinational chips: `public` is a list of input dicts, and hidden tests
    are random vectors. Clocked chips: `public` is one sequence of steps (each
    step sets inputs, clocks once, then reads outputs), and `gen(rng)` returns
    a list of hidden sequences, each run from power-on.
    """

    name: str
    allowed: frozenset[str]
    public: list
    random_count: int = 0
    exhaustive: bool = False
    gen: "Callable | None" = None          # rng -> hidden vectors (or sequences)
    ignore: "Callable | None" = None       # expected outputs -> pins that don't matter
    fast: frozenset[str] = frozenset()     # earlier chips always simulated by the reference
    custom: "Callable | None" = None       # (chip, rng, public: bool) -> (ok, detail) or None
    extra: "Callable | None" = None        # chip -> (ok, detail): one more hidden check
    setup: "Callable | None" = None        # () -> None: set device contents before running

    @property
    def ref(self):
        return REFERENCE[self.name]

    @property
    def sequential(self) -> bool:
        return self.ref.stateful

    @property
    def inputs(self):
        return self.ref.inputs

    @property
    def outputs(self):
        return self.ref.outputs

    def hidden(self, rng: random.Random) -> list:
        if self.gen is not None:
            return self.gen(rng)
        if self.exhaustive:
            if len(self.inputs) == 1:
                (a, wa), = self.inputs
                return [{a: x} for x in range(1 << wa)]
            (a, wa), (b, wb) = self.inputs
            return [{a: x, b: y} for x in range(1 << wa) for y in range(1 << wb)]
        return [rand_vector(self.inputs, rng) for _ in range(self.random_count)]


def rand_word(w: int, rng: random.Random) -> int:
    edges = EDGE16 if w == 16 else EDGE8 if w == 8 else [0, 1]
    if rng.random() < 0.25:
        return rng.choice(edges) & ((1 << w) - 1)
    return rng.getrandbits(w)


def rand_vector(inputs, rng: random.Random) -> dict[str, int]:
    return {n: rand_word(w, rng) for n, w in inputs}


@dataclass
class Lesson:
    id: str
    title: str
    path: str          # relative to the lessons directory
    kind: str          # 'hdl', 'csv', 'lutgen', or one of the software kinds
    chips: list[ChipTest] = field(default_factory=list)
    csv_file: str = ""
    extra_files: list[str] = field(default_factory=list)  # starter files that must exist
    soft: "object | None" = None   # software lessons: a SoftTest (see softspecs.py)

    @property
    def files(self) -> list[str]:
        if self.kind == "csv":
            return [self.csv_file]
        return [f"{c.name}.hdl" for c in self.chips] + self.extra_files


def q(x: float) -> int:
    return to_q88(x)


def s16(x: int) -> int:
    return unsigned(x, 16)


def pair(v: int) -> tuple[int, int]:
    v &= 0xFFFFFFFF
    return (v >> 16) & 0xFFFF, v & 0xFFFF


