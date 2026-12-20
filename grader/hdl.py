"""A small simulator for nand2tetris-style HDL.

It parses .hdl files in the nand2tetris dialect, checks them (unknown parts,
pin widths, loops, unconnected internal pins) and evaluates combinational
chips. Builtin chips are implemented behaviourally in builtins.py, the same
way the official Hardware Simulator implements its builtin chips in Java.

Values are plain Python ints holding the unsigned bit pattern of a bus.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable


class HDLError(Exception):
    """A problem in an HDL file, reported to the student."""

    def __init__(self, msg: str, file: str | None = None, line: int | None = None):
        where = ""
        if file:
            where = f"{file}"
            if line:
                where += f", line {line}"
            where += ": "
        super().__init__(where + msg)


# --------------------------------------------------------------------------
# Tokenizer and parser
# --------------------------------------------------------------------------

_TOKEN = re.compile(
    r"\s+|//[^\n]*|/\*.*?\*/"          # whitespace and comments (skipped)
    r"|(\.\.)"                         # range
    r"|([A-Za-z_][A-Za-z0-9_.]*)"      # identifier
    r"|(\d+)"                          # number
    r"|([{}()\[\];:,=])",              # symbols
    re.S,
)


@dataclass
class Tok:
    kind: str  # 'id', 'num', 'sym'
    text: str
    line: int


def tokenize(src: str, file: str) -> list[Tok]:
    toks: list[Tok] = []
    pos, line = 0, 1
    while pos < len(src):
        m = _TOKEN.match(src, pos)
        if not m:
            raise HDLError(f"unexpected character {src[pos]!r}", file, line)
        text = m.group(0)
        if m.group(1):
            toks.append(Tok("sym", "..", line))
        elif m.group(2):
            toks.append(Tok("id", text, line))
        elif m.group(3):
            toks.append(Tok("num", text, line))
        elif m.group(4):
            toks.append(Tok("sym", text, line))
        line += text.count("\n")
        pos = m.end()
    return toks


@dataclass
class Ref:
    """A pin or signal name with an optional [i] or [i..j] subscript."""

    name: str
    lo: int | None = None
    hi: int | None = None
    line: int = 0

    @property
    def subscripted(self) -> bool:
        return self.lo is not None

    def text(self) -> str:
        if self.lo is None:
            return self.name
        if self.lo == self.hi:
            return f"{self.name}[{self.lo}]"
        return f"{self.name}[{self.lo}..{self.hi}]"


@dataclass
class PartDecl:
    chip: str
    conns: list[tuple[Ref, Ref]]
    line: int


@dataclass
class ChipDecl:
    name: str
    inputs: list[tuple[str, int]]
    outputs: list[tuple[str, int]]
    parts: list[PartDecl]
    file: str


class _Parser:
    def __init__(self, toks: list[Tok], file: str):
        self.toks, self.i, self.file = toks, 0, file

    def peek(self) -> Tok | None:
        return self.toks[self.i] if self.i < len(self.toks) else None

    def next(self) -> Tok:
        t = self.peek()
        if t is None:
            last = self.toks[-1].line if self.toks else 1
            raise HDLError("unexpected end of file", self.file, last)
        self.i += 1
        return t

    def expect(self, text: str) -> Tok:
        t = self.next()
        if t.text != text:
            raise HDLError(f"expected '{text}' but found '{t.text}'", self.file, t.line)
        return t

    def ident(self) -> Tok:
        t = self.next()
        if t.kind != "id":
            raise HDLError(f"expected a name but found '{t.text}'", self.file, t.line)
        return t

    def number(self) -> int:
        t = self.next()
        if t.kind != "num":
            raise HDLError(f"expected a number but found '{t.text}'", self.file, t.line)
        return int(t.text)

    def chip(self) -> ChipDecl:
        self.expect("CHIP")
        name = self.ident().text
        self.expect("{")
        inputs: list[tuple[str, int]] = []
        outputs: list[tuple[str, int]] = []
        t = self.peek()
        if t and t.text == "IN":
            self.next()
            inputs = self.pin_list()
        t = self.peek()
        if t and t.text == "OUT":
            self.next()
            outputs = self.pin_list()
        t = self.next()
        if t.text == "BUILTIN":
            raise HDLError("BUILTIN chips are not allowed in a submission", self.file, t.line)
        if t.text != "PARTS":
            raise HDLError(f"expected 'PARTS:' but found '{t.text}'", self.file, t.line)
        self.expect(":")
        parts: list[PartDecl] = []
        while True:
            t = self.peek()
            if t is None:
                raise HDLError("missing closing '}'", self.file, self.toks[-1].line)
            if t.text == "}":
                self.next()
                break
            parts.append(self.part())
        if self.peek() is not None:
            t = self.peek()
            raise HDLError(f"unexpected '{t.text}' after the chip", self.file, t.line)
        return ChipDecl(name, inputs, outputs, parts, self.file)

    def pin_list(self) -> list[tuple[str, int]]:
        pins = []
        while True:
            name = self.ident()
            width = 1
            if self.peek() and self.peek().text == "[":
                self.next()
                width = self.number()
                self.expect("]")
                if not 1 <= width <= 16:
                    raise HDLError(
                        f"pin '{name.text}' has width {width}; widths must be 1 to 16 "
                        "(the nand2tetris simulator's limit)", self.file, name.line)
            pins.append((name.text, width))
            t = self.next()
            if t.text == ";":
                return pins
            if t.text != ",":
                raise HDLError(f"expected ',' or ';' but found '{t.text}'", self.file, t.line)

    def ref(self) -> Ref:
        t = self.ident()
        r = Ref(t.text, line=t.line)
        if self.peek() and self.peek().text == "[":
            self.next()
            lo = self.number()
            hi = lo
            if self.peek() and self.peek().text == "..":
                self.next()
                hi = self.number()
            self.expect("]")
            if hi < lo:
                raise HDLError(f"bad range [{lo}..{hi}]", self.file, t.line)
            r.lo, r.hi = lo, hi
        return r

    def part(self) -> PartDecl:
        name = self.ident()
        self.expect("(")
        conns = []
        while True:
            left = self.ref()
            self.expect("=")
            right = self.ref()
            conns.append((left, right))
            t = self.next()
            if t.text == ")":
                break
            if t.text != ",":
                raise HDLError(f"expected ',' or ')' but found '{t.text}'", self.file, t.line)
        self.expect(";")
        return PartDecl(name.text, conns, name.line)


def parse_file(path: Path) -> ChipDecl:
    src = path.read_text()
    toks = tokenize(src, path.name)
    if not toks:
        raise HDLError("the file is empty", path.name)
    return _Parser(toks, path.name).chip()


# --------------------------------------------------------------------------
# Chip model
# --------------------------------------------------------------------------


@dataclass
class Chip:
    """Anything that can be evaluated: a builtin or a compiled HDL chip."""

    name: str
    inputs: list[tuple[str, int]]
    outputs: list[tuple[str, int]]
    evaluate: Callable[[list[int]], list[int]]  # input values in order -> output values in order
    source: str = "builtin"

    def run(self, values: dict[str, int]) -> dict[str, int]:
        args = [values.get(n, 0) & ((1 << w) - 1) for n, w in self.inputs]
        outs = self.evaluate(args)
        return {n: v for (n, _), v in zip(self.outputs, outs)}


@dataclass
class _Seg:
    sig: int       # signal index, or -1 for a constant
    sig_lo: int    # first bit in the signal (or the constant value)
    width: int
    pin_lo: int    # first bit in the part pin


@dataclass
class _Step:
    chip: Chip
    in_segs: list[list[_Seg]]   # per part input pin
    out_segs: list[list[_Seg]]  # per part output pin
    line: int


class Library:
    """Resolves chip names to Chip objects.

    `resolver(name)` returns a Path to an .hdl file, a builtin Chip, or None.
    Compiled chips are cached.
    """

    def __init__(self, resolver: Callable[[str], "Path | Chip | None"]):
        self.resolver = resolver
        self.cache: dict[str, Chip] = {}
        self.loading: set[str] = set()

    def get(self, name: str, file: str | None = None, line: int | None = None) -> Chip:
        if name in self.cache:
            return self.cache[name]
        if name in self.loading:
            raise HDLError(f"chip '{name}' uses itself (directly or through other chips)", file, line)
        found = self.resolver(name)
        if found is None:
            raise HDLError(f"unknown chip '{name}'", file, line)
        if isinstance(found, Chip):
            chip = found
        else:
            self.loading.add(name)
            try:
                chip = compile_chip(parse_file(found), self)
            finally:
                self.loading.discard(name)
        self.cache[name] = chip
        return chip


def compile_chip(decl: ChipDecl, lib: Library) -> Chip:
    f = decl.file
    if not decl.parts:
        raise HDLError(f"chip '{decl.name}' has no parts yet (it is still the stub)", f)

    widths: dict[str, int] = {}
    kind: dict[str, str] = {}
    index: dict[str, int] = {}

    def add_signal(name: str, width: int, k: str) -> int:
        widths[name] = width
        kind[name] = k
        index[name] = len(index)
        return index[name]

    for n, w in decl.inputs:
        if n in index:
            raise HDLError(f"pin '{n}' is declared twice", f)
        add_signal(n, w, "in")
    for n, w in decl.outputs:
        if n in index:
            raise HDLError(f"pin '{n}' is declared twice", f)
        add_signal(n, w, "out")

    # First pass: create internal signals from part outputs, so order of parts doesn't matter.
    resolved = []
    for p in decl.parts:
        chip = lib.get(p.chip, f, p.line)
        pin_w = {n: w for n, w in chip.inputs + chip.outputs}
        is_out = {n for n, _ in chip.outputs}
        seen_pins: dict[str, set[int]] = {}
        for left, right in p.conns:
            if left.name not in pin_w:
                raise HDLError(f"chip '{p.chip}' has no pin named '{left.name}'", f, left.line)
            pw = pin_w[left.name]
            lo = left.lo if left.subscripted else 0
            hi = left.hi if left.subscripted else pw - 1
            if hi >= pw:
                raise HDLError(f"'{left.text()}' is outside pin '{left.name}' of width {pw}", f, left.line)
            bits = set(range(lo, hi + 1))
            if left.name not in is_out:  # an output may fan out; an input has one source
                if bits & seen_pins.setdefault(left.name, set()):
                    raise HDLError(f"pin '{left.text()}' of '{p.chip}' is connected twice", f, left.line)
                seen_pins[left.name] |= bits
            if left.name in is_out and right.name not in ("true", "false"):
                if right.name not in index:
                    if right.subscripted:
                        raise HDLError(
                            f"'{right.text()}': an internal pin can't be subscripted where it is created",
                            f, right.line)
                    add_signal(right.name, hi - lo + 1, "internal")
        resolved.append((p, chip, pin_w, is_out))

    writers: dict[int, set[int]] = {}       # signal -> steps writing it
    written_bits: dict[int, set[int]] = {}  # signal -> bits written
    readers: dict[int, set[int]] = {}       # signal -> steps reading it
    steps: list[_Step] = []

    for si, (p, chip, pin_w, is_out) in enumerate(resolved):
        in_segs: list[list[_Seg]] = [[] for _ in chip.inputs]
        out_segs: list[list[_Seg]] = [[] for _ in chip.outputs]
        in_pos = {n: i for i, (n, _) in enumerate(chip.inputs)}
        out_pos = {n: i for i, (n, _) in enumerate(chip.outputs)}
        for left, right in p.conns:
            pw = pin_w[left.name]
            plo = left.lo if left.subscripted else 0
            phi = left.hi if left.subscripted else pw - 1
            width = phi - plo + 1

            if right.name in ("true", "false"):
                if right.subscripted:
                    raise HDLError(f"'{right.name}' can't be subscripted", f, right.line)
                if left.name in is_out:
                    raise HDLError(f"output pin '{left.name}' can't be connected to '{right.name}'", f, right.line)
                value = ((1 << width) - 1) if right.name == "true" else 0
                in_segs[in_pos[left.name]].append(_Seg(-1, value, width, plo))
                continue

            if right.name not in index:
                raise HDLError(
                    f"'{right.name}' is not an input pin, and no part output creates it", f, right.line)
            if right.subscripted and kind[right.name] == "internal":
                raise HDLError(
                    f"'{right.text()}': internal pins can't be subscripted (as in nand2tetris). "
                    f"Split the bus where it is created instead, e.g. out[0..7]=low, out[8..15]=high",
                    f, right.line)
            sid = index[right.name]
            sw = widths[right.name]
            slo = right.lo if right.subscripted else 0
            shi = right.hi if right.subscripted else sw - 1
            if shi >= sw:
                raise HDLError(f"'{right.text()}' is outside '{right.name}' of width {sw}", f, right.line)
            if shi - slo + 1 != width:
                raise HDLError(
                    f"width mismatch: '{left.text()}' is {width} bit(s) but '{right.text()}' is "
                    f"{shi - slo + 1}", f, right.line)

            if left.name in is_out:
                if kind[right.name] == "in":
                    raise HDLError(f"a part output can't drive the chip's input pin '{right.name}'", f, right.line)
                bits = set(range(slo, shi + 1))
                prev = written_bits.setdefault(sid, set())
                if bits & prev:
                    raise HDLError(f"'{right.text()}' is driven by more than one part output", f, right.line)
                prev |= bits
                writers.setdefault(sid, set()).add(si)
                out_segs[out_pos[left.name]].append(_Seg(sid, slo, width, plo))
            else:
                if kind[right.name] == "out":
                    raise HDLError(
                        f"'{right.name}' is an output pin of this chip and can't be read inside it; "
                        "use an internal pin as well", f, right.line)
                readers.setdefault(sid, set()).add(si)
                in_segs[in_pos[left.name]].append(_Seg(sid, slo, width, plo))
        steps.append(_Step(chip, in_segs, out_segs, p.line))

    # Every internal pin that is read must be written.
    for name, sid in index.items():
        if kind[name] == "internal" and sid in readers and sid not in writers:
            raise HDLError(f"internal pin '{name}' is read but nothing drives it", f)

    # Topological order of steps.
    deps: list[set[int]] = [set() for _ in steps]
    for sid, rs in readers.items():
        for r in rs:
            deps[r] |= writers.get(sid, set())
    order: list[int] = []
    state = [0] * len(steps)  # 0 new, 1 visiting, 2 done

    def visit(s: int):
        if state[s] == 2:
            return
        if state[s] == 1:
            raise HDLError(
                f"combinational loop through part '{steps[s].chip.name}' (line {steps[s].line}): "
                "a part's output feeds back into its own input without a clocked chip in between", f)
        state[s] = 1
        for d in deps[s]:
            visit(d)
        state[s] = 2
        order.append(s)

    for s in range(len(steps)):
        visit(s)
    ordered = [steps[s] for s in order]

    n_in = len(decl.inputs)
    n_sig = len(index)
    out_idx = [index[n] for n, _ in decl.outputs]

    def evaluate(args: list[int]) -> list[int]:
        sig = [0] * n_sig
        sig[:n_in] = args
        for st in ordered:
            vals = []
            for segs in st.in_segs:
                v = 0
                for s in segs:
                    if s.sig < 0:
                        v |= s.sig_lo << s.pin_lo
                    else:
                        v |= ((sig[s.sig] >> s.sig_lo) & ((1 << s.width) - 1)) << s.pin_lo
                vals.append(v)
            outs = st.chip.evaluate(vals)
            for segs, v in zip(st.out_segs, outs):
                for s in segs:
                    sig[s.sig] |= ((v >> s.pin_lo) & ((1 << s.width) - 1)) << s.sig_lo
        return [sig[i] for i in out_idx]

    return Chip(decl.name, decl.inputs, decl.outputs, evaluate, source=f)


def part_names(path: Path) -> list[tuple[str, int]]:
    """The chip names used in PARTS, with line numbers (for the allowlist check)."""
    decl = parse_file(path)
    return [(p.chip, p.line) for p in decl.parts]


def is_stub(path: Path) -> bool:
    try:
        return len(parse_file(path).parts) == 0
    except HDLError:
        return False
