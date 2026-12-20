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

from .hdl import Chip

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


N2T: dict[str, Chip] = _n2t()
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
