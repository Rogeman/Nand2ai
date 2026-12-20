"""Behavioural implementations of chips.

Two groups:

* N2T: the nand2tetris combinational chips (projects 1-2), which every
  nand2AI lesson may use as parts. They behave like the official simulator's
  builtin chips.
* REFERENCE: nand2AI chips, used only as a safety net when a student's
  earlier chip is broken, and for the grader's self-test. They are Python,
  not HDL, so they are not lesson solutions.
"""

from __future__ import annotations

from typing import Callable

from .hdl import Chip, Instance

M16 = 0xFFFF


def _chip(name, ins, outs, fn: Callable) -> Chip:
    return Chip(name, ins, outs, fn)


def _bit(v, i):
    return (v >> i) & 1


def _alu(args):
    x, y, zx, nx, zy, ny, f, no = args
    if zx:
        x = 0
    if nx:
        x = ~x & M16
    if zy:
        y = 0
    if ny:
        y = ~y & M16
    out = (x + y) & M16 if f else x & y
    if no:
        out = ~out & M16
    return [out, int(out == 0), _bit(out, 15)]


def _n2t() -> dict[str, Chip]:
    c = {}
    c["Nand"] = _chip("Nand", [("a", 1), ("b", 1)], [("out", 1)], lambda a: [1 - (a[0] & a[1])])
    c["Not"] = _chip("Not", [("in", 1)], [("out", 1)], lambda a: [1 - a[0]])
    c["And"] = _chip("And", [("a", 1), ("b", 1)], [("out", 1)], lambda a: [a[0] & a[1]])
    c["Or"] = _chip("Or", [("a", 1), ("b", 1)], [("out", 1)], lambda a: [a[0] | a[1]])
    c["Xor"] = _chip("Xor", [("a", 1), ("b", 1)], [("out", 1)], lambda a: [a[0] ^ a[1]])
    c["Mux"] = _chip("Mux", [("a", 1), ("b", 1), ("sel", 1)], [("out", 1)],
                     lambda a: [a[1] if a[2] else a[0]])
    c["DMux"] = _chip("DMux", [("in", 1), ("sel", 1)], [("a", 1), ("b", 1)],
                      lambda a: [0, a[0]] if a[1] else [a[0], 0])
    c["Not16"] = _chip("Not16", [("in", 16)], [("out", 16)], lambda a: [~a[0] & M16])
    c["And16"] = _chip("And16", [("a", 16), ("b", 16)], [("out", 16)], lambda a: [a[0] & a[1]])
    c["Or16"] = _chip("Or16", [("a", 16), ("b", 16)], [("out", 16)], lambda a: [a[0] | a[1]])
    c["Mux16"] = _chip("Mux16", [("a", 16), ("b", 16), ("sel", 1)], [("out", 16)],
                       lambda a: [a[1] if a[2] else a[0]])
    c["Or8Way"] = _chip("Or8Way", [("in", 8)], [("out", 1)], lambda a: [int(a[0] != 0)])
    c["Mux4Way16"] = _chip(
        "Mux4Way16", [("a", 16), ("b", 16), ("c", 16), ("d", 16), ("sel", 2)], [("out", 16)],
        lambda a: [a[a[4]]])
    c["Mux8Way16"] = _chip(
        "Mux8Way16",
        [(n, 16) for n in "abcdefgh"] + [("sel", 3)], [("out", 16)],
        lambda a: [a[a[8]]])
    c["DMux4Way"] = _chip(
        "DMux4Way", [("in", 1), ("sel", 2)], [(n, 1) for n in "abcd"],
        lambda a: [a[0] if i == a[1] else 0 for i in range(4)])
    c["DMux8Way"] = _chip(
        "DMux8Way", [("in", 1), ("sel", 3)], [(n, 1) for n in "abcdefgh"],
        lambda a: [a[0] if i == a[1] else 0 for i in range(8)])
    c["HalfAdder"] = _chip("HalfAdder", [("a", 1), ("b", 1)], [("sum", 1), ("carry", 1)],
                           lambda a: [a[0] ^ a[1], a[0] & a[1]])
    c["FullAdder"] = _chip(
        "FullAdder", [("a", 1), ("b", 1), ("c", 1)], [("sum", 1), ("carry", 1)],
        lambda a: [(a[0] + a[1] + a[2]) & 1, (a[0] + a[1] + a[2]) >> 1])
    c["Add16"] = _chip("Add16", [("a", 16), ("b", 16)], [("out", 16)],
                       lambda a: [(a[0] + a[1]) & M16])
    c["Inc16"] = _chip("Inc16", [("in", 16)], [("out", 16)], lambda a: [(a[0] + 1) & M16])
    c["ALU"] = _chip(
        "ALU",
        [("x", 16), ("y", 16), ("zx", 1), ("nx", 1), ("zy", 1), ("ny", 1), ("f", 1), ("no", 1)],
        [("out", 16), ("zr", 1), ("ng", 1)], _alu)
    return c


# --------------------------------------------------------------------------
# Clocked nand2tetris chips (project 3 and 5 builtins)
# --------------------------------------------------------------------------
#
# Devices that the outside world drives (keyboard, instruction ROM, weight
# ROM) read from DEVICES, which the grader sets before a run. Every new
# instance of a memory chip is recorded in LAST, so the grader can inspect
# RAM and screen contents after a run.

DEVICES: dict = {"keyboard": 0, "rom": [], "weights": []}
LAST: dict = {}

NODEPS = frozenset()


class _Reg(Instance):
    def __init__(self, width):
        self.mask, self.v = (1 << width) - 1, 0

    def eval(self, a):
        return [self.v]

    def clock(self, a):
        if a[1]:
            self.v = a[0] & self.mask


class _DFF(Instance):
    def __init__(self):
        self.v = 0

    def eval(self, a):
        return [self.v]

    def clock(self, a):
        self.v = a[0]


class _PC(Instance):
    def __init__(self):
        self.v = 0

    def eval(self, a):
        return [self.v]

    def clock(self, a):
        inp, load, inc, reset = a
        if reset:
            self.v = 0
        elif load:
            self.v = inp
        elif inc:
            self.v = (self.v + 1) & M16


class _RAM(Instance):
    def __init__(self, name, size):
        self.mem = [0] * size
        LAST[name] = self

    def eval(self, a):
        return [self.mem[a[2]]]

    def clock(self, a):
        if a[1]:
            self.mem[a[2]] = a[0]


class _ROM(Instance):
    def __init__(self, key):
        self.key = key

    def eval(self, a):
        mem = DEVICES[self.key]
        return [mem[a[0]] if a[0] < len(mem) else 0]


class _Keyboard(Instance):
    def eval(self, a):
        return [DEVICES["keyboard"]]


def _n2t_seq() -> dict[str, Chip]:
    c = {}
    c["DFF"] = Chip("DFF", [("in", 1)], [("out", 1)], factory=_DFF, deps=[NODEPS])
    c["Bit"] = Chip("Bit", [("in", 1), ("load", 1)], [("out", 1)],
                    factory=lambda: _Reg(1), deps=[NODEPS])
    for n in ("Register", "ARegister", "DRegister"):
        c[n] = Chip(n, [("in", 16), ("load", 1)], [("out", 16)],
                    factory=lambda: _Reg(16), deps=[NODEPS])
    c["PC"] = Chip("PC", [("in", 16), ("load", 1), ("inc", 1), ("reset", 1)], [("out", 16)],
                   factory=_PC, deps=[NODEPS])
    for n, bits in (("RAM8", 3), ("RAM64", 6), ("RAM512", 9), ("RAM4K", 12), ("RAM16K", 14),
                    ("Screen", 13)):
        c[n] = Chip(n, [("in", 16), ("load", 1), ("address", bits)], [("out", 16)],
                    factory=(lambda n=n, bits=bits: _RAM(n, 1 << bits)),
                    deps=[frozenset({2})])
    c["ROM32K"] = Chip("ROM32K", [("address", 15)], [("out", 16)],
                       factory=lambda: _ROM("rom"), deps=[frozenset({0})])
    c["Keyboard"] = Chip("Keyboard", [], [("out", 16)], factory=_Keyboard, deps=[NODEPS])
    return c


N2T: dict[str, Chip] = {**_n2t(), **_n2t_seq()}
N2T_NAMES = frozenset(N2T)


def _reference() -> dict[str, Chip]:
    from . import reference as R

    def split(v):
        return [(v >> 16) & M16, v & M16]

    def join(hi, lo):
        return (hi << 16) | lo

    c = {}
    pair_in = [("aHi", 16), ("aLo", 16), ("bHi", 16), ("bLo", 16)]
    pair_out = [("outHi", 16), ("outLo", 16)]
    c["Add32"] = _chip("Add32", pair_in, pair_out,
                       lambda a: split((join(a[0], a[1]) + join(a[2], a[3])) & 0xFFFFFFFF))
    c["Inc32"] = _chip("Inc32", [("inHi", 16), ("inLo", 16)], pair_out,
                       lambda a: split((join(a[0], a[1]) + 1) & 0xFFFFFFFF))
    c["Mul8"] = _chip("Mul8", [("a", 8), ("b", 8)], [("out", 16)], lambda a: [a[0] * a[1]])
    c["Mul16"] = _chip("Mul16", [("a", 16), ("b", 16)], pair_out, lambda a: split(a[0] * a[1]))
    c["SMul16"] = _chip("SMul16", [("a", 16), ("b", 16)], pair_out,
                        lambda a: split(R.smul16(a[0], a[1])))
    c["Sat32to16"] = _chip("Sat32to16", [("inHi", 16), ("inLo", 16)], [("out", 16)],
                           lambda a: [R.sat32to16(join(a[0], a[1]))])
    c["FMul"] = _chip("FMul", [("a", 16), ("b", 16)], [("out", 16)],
                      lambda a: [R.fmul(a[0], a[1])])
    return c


REFERENCE: dict[str, Chip] = _reference()


def _more():
    from .refchips import chips
    REFERENCE.update(chips())


_more()

# Course chips that are always builtin (like ROM32K in nand2tetris): the
# weight ROM's contents come from a file, so it can't be written in HDL.
COURSE_BUILTIN = {"WeightROM": REFERENCE["WeightROM"]}
