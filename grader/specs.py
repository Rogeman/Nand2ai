"""The lesson catalogue: what each lesson delivers and how it is tested.

Public test vectors live here (and are written to each lesson's .tst/.cmp
files by `python3 -m grader --regen`). The grader always uses the vectors in
this file, so editing a .cmp file can't make a broken chip pass.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from .builtins import N2T_NAMES, REFERENCE
from .reference import to_q88, unsigned

EDGE16 = [0x0000, 0x0001, 0x00FF, 0x0100, 0x7FFF, 0x8000, 0x8001, 0xFF00, 0xFFFF]
EDGE8 = [0x00, 0x01, 0x0F, 0x10, 0x7F, 0x80, 0xFE, 0xFF]


@dataclass
class ChipTest:
    name: str
    allowed: frozenset[str]
    public: list[dict[str, int]]
    random_count: int = 0
    exhaustive: bool = False

    @property
    def ref(self):
        return REFERENCE[self.name]

    @property
    def inputs(self):
        return self.ref.inputs

    @property
    def outputs(self):
        return self.ref.outputs

    def hidden(self, rng: random.Random) -> list[dict[str, int]]:
        if self.exhaustive:
            (a, wa), (b, wb) = self.inputs
            return [{a: x, b: y} for x in range(1 << wa) for y in range(1 << wb)]
        vecs = []
        for _ in range(self.random_count):
            v = {}
            for n, w in self.inputs:
                edges = EDGE16 if w == 16 else EDGE8 if w == 8 else [0, 1]
                if rng.random() < 0.25:
                    v[n] = rng.choice(edges) & ((1 << w) - 1)
                else:
                    v[n] = rng.getrandbits(w)
            vecs.append(v)
        return vecs


@dataclass
class Lesson:
    id: str
    title: str
    path: str          # relative to the lessons directory
    kind: str          # 'hdl' or 'csv'
    chips: list[ChipTest] = field(default_factory=list)
    csv_file: str = ""

    @property
    def files(self) -> list[str]:
        if self.kind == "csv":
            return [self.csv_file]
        return [f"{c.name}.hdl" for c in self.chips]


def q(x: float) -> int:
    return to_q88(x)


def s16(x: int) -> int:
    return unsigned(x, 16)


def pair(v: int) -> tuple[int, int]:
    v &= 0xFFFFFFFF
    return (v >> 16) & 0xFFFF, v & 0xFFFF


def _add32_public():
    cases = [(0, 0), (1, 1), (0xFFFF, 1), (0x0000FFFF, 0x0000FFFF), (0x7FFFFFFF, 1),
             (0xFFFFFFFF, 1), (0xFFFFFFFF, 0xFFFFFFFF), (0x12345678, 0x0FEDCBA9),
             (0x80000000, 0x80000000), (0x00018000, 0x00008000)]
    out = []
    for a, b in cases:
        ah, al = pair(a)
        bh, bl = pair(b)
        out.append({"aHi": ah, "aLo": al, "bHi": bh, "bLo": bl})
    return out


def _inc32_public():
    out = []
    for v in [0, 1, 0xFFFF, 0x0001FFFF, 0x7FFFFFFF, 0xFFFFFFFF, 0x8000FFFF, 0x12345678]:
        h, l = pair(v)
        out.append({"inHi": h, "inLo": l})
    return out


def _sat_public():
    out = []
    for v in [0, 0x100, 0xFFFFFF00, 0x007FFF00, 0x00800000, 0xFF800000, 0xFF7FFFFF,
              0x7FFFFFFF, 0x80000000, 0x000000FF, 0xFFFFFFFF, 0x00012345, 0x123456]:
        h, l = pair(v)
        out.append({"inHi": h, "inLo": l})
    return out


def _fmul_public():
    pairs = [(1.0, 1.0), (1.0, 3.25), (-1.0, 3.25), (-1.0, -1.0), (0.5, 0.5), (2.0, -0.75),
             (1.5, 1.5), (100.0, 2.0), (-100.0, 2.0), (0.0625, 0.0625), (-0.00390625, 0.5),
             (11.25, -11.25), (127.99609375, 1.0), (-128.0, 1.0), (-128.0, -1.0)]
    return [{"a": q(x), "b": q(y)} for x, y in pairs]


N2T = N2T_NAMES
M1_CHIPS = {"Add32", "Inc32", "Mul8", "Mul16", "SMul16", "Sat32to16", "FMul"}

Q88_ROWS = [
    # (value, word): exactly one of the two is given in the starter file.
    ("1.0", None), ("0.5", None), ("-1.0", None), ("3.75", None), ("-0.25", None),
    ("0.00390625", None), ("127.99609375", None), ("-128.0", None), ("0.1", None), ("-2.6", None),
    (None, 512), (None, 128), (None, -256), (None, 1), (None, -1),
    (None, 32767), (None, -32768), (None, 640), (None, -96), (None, 4660),
]

LESSONS: list[Lesson] = [
    Lesson("1.1", "Q8.8 by hand", "01-fixed-point/1.1-q88-by-hand", "csv", csv_file="q88.csv"),
    Lesson("1.2", "Wider adders", "01-fixed-point/1.2-wider-adders", "hdl", [
        ChipTest("Add32", N2T, _add32_public(), random_count=2000),
        ChipTest("Inc32", N2T | {"Add32"}, _inc32_public(), random_count=1000),
    ]),
    Lesson("1.3", "A small multiplier", "01-fixed-point/1.3-a-small-multiplier", "hdl", [
        ChipTest("Mul8", N2T, [
            {"a": a, "b": b} for a, b in
            [(0, 0), (1, 1), (2, 3), (15, 15), (16, 16), (255, 1), (1, 255), (255, 255),
             (128, 2), (170, 85), (13, 200), (99, 101)]
        ], exhaustive=True),
    ]),
    Lesson("1.4", "Scaling up", "01-fixed-point/1.4-scaling-up", "hdl", [
        ChipTest("Mul16", N2T | {"Mul8", "Add32", "Inc32"}, [
            {"a": a, "b": b} for a, b in
            [(0, 0), (1, 1), (256, 256), (255, 255), (0x00FF, 0xFF00), (0xFFFF, 1),
             (0xFFFF, 0xFFFF), (0x8000, 2), (0x1234, 0x5678), (300, 300), (0x7FFF, 0x7FFF)]
        ], random_count=1000),
    ]),
    Lesson("1.5", "Signed numbers", "01-fixed-point/1.5-signed-numbers", "hdl", [
        ChipTest("SMul16", N2T | {"Mul8", "Mul16", "Add32", "Inc32"}, [
            {"a": s16(a), "b": s16(b)} for a, b in
            [(0, 0), (3, 4), (-3, 4), (3, -4), (-3, -4), (-1, -1), (-1, 1), (1, -1),
             (-32768, 1), (-32768, -1), (-32768, -32768), (32767, 32767), (32767, -32768),
             (1000, -1000), (-256, 256)]
        ], random_count=1000),
    ]),
    Lesson("1.6", "Fixed-point multiply", "01-fixed-point/1.6-fixed-point-multiply", "hdl", [
        ChipTest("Sat32to16", N2T, _sat_public(), random_count=2000),
        ChipTest("FMul", N2T | M1_CHIPS - {"FMul"}, _fmul_public(), random_count=1000),
    ]),
]

BY_ID = {l.id: l for l in LESSONS}

# Which lesson produces each chip (to find a student's own earlier chips).
PRODUCER = {c.name: l for l in LESSONS for c in l.chips}
