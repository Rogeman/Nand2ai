"""Reference versions of the chips in modules 2 to 5, in Python.

Like the module 1 reference chips in builtins.py, these are behavioural
models, not lesson solutions. The grader uses them to produce expected
outputs, as a safety net when a student's earlier chip is broken, and (from
module 4 on) to simulate earlier chips quickly.
"""

from __future__ import annotations

from . import reference as R
from .hdl import Chip, Instance

M16, M32 = 0xFFFF, 0xFFFFFFFF
NODEPS = frozenset()


def _split(v):
    return [(v >> 16) & M16, v & M16]


def _join(hi, lo):
    return (hi << 16) | lo


def comb(name, ins, outs, fn) -> Chip:
    return Chip(name, ins, outs, fn)


def seq(name, ins, outs, cls, deps=None) -> Chip:
    if deps is None:
        deps = [NODEPS] * len(outs)
    return Chip(name, ins, outs, factory=cls, deps=deps)


# ---------------------------------------------------------------- module 2

class Register32I(Instance):
    def __init__(self):
        self.v = 0

    def eval(self, a):
        return _split(self.v)

    def clock(self, a):
        if a[2]:
            self.v = _join(a[0], a[1])


class MACI(Instance):
    """acc <- (clear ? 0 : acc) + (en ? a*b : 0); out = round(acc)."""

    def __init__(self):
        self.acc = 0

    def eval(self, a):
        return _split(self.acc) + [R.round32to16(self.acc)]

    def clock(self, a):
        x, y, en, clear = a
        acc = 0 if clear else self.acc
        if en:
            acc += R.smul16(x, y)
        self.acc = acc & M32


class Neuron4I(Instance):
    """Streams 4 (x, w) pairs starting on the clock where start=1.

    count: 0 idle, 1..3 accumulating, 4 done (holds until the next start).
    out = ReLU(round(acc + bias)), combinational from acc and bias.
    """

    def __init__(self):
        self.acc, self.count = 0, 0

    def eval(self, a):
        bias = a[2]
        total = (self.acc + R.q16_from_q8(bias)) & M32
        return [R.relu(R.round32to16(total)), int(self.count == 4)]

    def clock(self, a):
        x, w, bias, start = a
        if start:
            self.acc, self.count = R.smul16(x, w), 1
        elif 1 <= self.count <= 3:
            self.acc = (self.acc + R.smul16(x, w)) & M32
            self.count += 1


NEURON_DEPS = [frozenset({2}), NODEPS]

# ---------------------------------------------------------------- module 3

class LFSR16I(Instance):
    def __init__(self):
        self.v = 0

    def eval(self, a):
        return [self.v]

    def clock(self, a):
        seed, load, nxt = a
        if load:
            self.v = seed
        elif nxt:
            self.v = R.lfsr_next(self.v)


def rom_chip(name, table, bits=8) -> Chip:
    return comb(name, [("address", bits)], [("out", 16)], lambda a: [table[a[0]]])


# ---------------------------------------------------------------- module 4

class PEI(Instance):
    def __init__(self):
        self.a = self.b = self.acc = 0

    def eval(self, x):
        return [self.a, self.b, R.round32to16(self.acc)]

    def clock(self, x):
        aIn, bIn, clear = x
        self.acc = ((0 if clear else self.acc) + R.smul16(aIn, bIn)) & M32
        self.a, self.b = aIn, bIn


class GridI(Instance):
    """An n x n systolic grid fed with already-skewed inputs."""

    def __init__(self, n):
        self.n = n
        self.pe = [[PEI() for _ in range(n)] for _ in range(n)]

    def eval(self, x):
        n = self.n
        return [self.pe[i][j].eval(None)[2] for i in range(n) for j in range(n)]

    def clock(self, x):
        n = self.n
        a, b, clear = x[:n], x[n:2 * n], x[2 * n]
        ins = {}
        for i in range(n):
            for j in range(n):
                ai = a[i] if j == 0 else self.pe[i][j - 1].a
                bi = b[j] if i == 0 else self.pe[i - 1][j].b
                ins[i, j] = (ai, bi)
        for (i, j), (ai, bi) in ins.items():
            self.pe[i][j].clock([ai, bi, clear])


class Skew4I(Instance):
    """s_i is r_i delayed by i clocks (s0 = r0, no delay)."""

    def __init__(self):
        self.d = [[0] * i for i in range(4)]  # d[i] = last i inputs, oldest first

    def eval(self, x):
        return [x[0]] + [self.d[i][0] for i in range(1, 4)]

    def clock(self, x):
        for i in range(1, 4):
            self.d[i] = self.d[i][1:] + [x[i]]


SKEW_DEPS = [frozenset({0}), NODEPS, NODEPS, NODEPS]


class Array4I(Instance):
    """SystolicArray4x4: two Skew4s feeding a 4 x 4 grid."""

    def __init__(self):
        self.sa, self.sb, self.g = Skew4I(), Skew4I(), GridI(4)

    def eval(self, x):
        return self.g.eval(None)

    def clock(self, x):
        a = self.sa.eval(x[0:4])
        b = self.sb.eval(x[4:8])
        self.g.clock(a + b + [x[8]])
        self.sa.clock(x[0:4])
        self.sb.clock(x[4:8])


def matmul_tile(A, B):
    """What the MXU computes: Q16.16 sums of exact products, rounded once."""
    n = len(A)
    return [[R.round32to16(sum(R.smul16(A[i][k], B[k][j]) for k in range(n)) & M32)
             for j in range(n)] for i in range(n)]


class MXUI(Instance):
    """Memory-like MXU: addresses 0-15 A, 16-31 B, 32-47 C (read only), 48 control.

    Writing address 48 starts a multiply (when idle): writing a value with bit 1
    clear (such as 1) starts a fresh product; a value with bit 1 set (such as
    2) adds the new product to the accumulators. done reads 1 when idle.
    The start clock plus 9 more clocks compute the tile; done rises after the
    10th clock. Reading 48 returns done.
    """

    def __init__(self):
        self.A = [0] * 16
        self.B = [0] * 16
        self.arr = Array4I()
        self.cnt = 0  # clocks remaining after the start clock

    def _outs(self, addr):
        if addr < 16:
            v = self.A[addr]
        elif addr < 32:
            v = self.B[addr - 16]
        elif addr < 48:
            v = self.arr.eval(None)[addr - 32]
        elif addr == 48:
            v = int(self.cnt == 0)
        else:
            v = 0
        return [v, int(self.cnt == 0)]

    def eval(self, x):
        return self._outs(x[2])

    def clock(self, x):
        inp, load, addr = x
        start = load and addr == 48 and self.cnt == 0
        if start:
            t = 0
        elif self.cnt > 0:
            t = 10 - self.cnt
        else:
            t = None
        if t is not None and t < 4:
            a = [self.A[4 * i + t] for i in range(4)]
            b = [self.B[4 * t + j] for j in range(4)]
        else:
            a, b = [0] * 4, [0] * 4
        self.arr.clock(a + b + [int(start and not (inp & 2))])
        if start:
            self.cnt = 9
        elif self.cnt > 0:
            self.cnt -= 1
        if load and addr < 16:
            self.A[addr] = inp
        elif load and addr < 32:
            self.B[addr - 16] = inp


MXU_DEPS = [frozenset({2}), NODEPS]

# ---------------------------------------------------------------- module 5

AI_OPS = ["fmul", "relu", "exp", "recip", "rsqrt", "rand"]


def ai_decode(ins: int) -> dict[str, int]:
    isA = int(not (ins >> 15) & 1)
    top = (ins >> 13) & 7
    isC = int(top == 7)
    isAI = int(top == 6)
    op = (ins >> 6) & 7
    d = {"isA": isA, "isC": isC, "isAI": isAI}
    for i, n in enumerate(AI_OPS):
        d[n] = int(isAI and op == i)
    d["srcD"] = int(isAI and (ins >> 9) & 1)
    return d


DECODE_OUTS = ["isA", "isC", "isAI"] + AI_OPS + ["srcD"]


def alu_ai(x, y, zx, nx, zy, ny, f, no, ai, op, srcD, rnd):
    if not ai:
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
    else:
        u = x if srcD else y
        out = [lambda: R.fmul(x, y), lambda: R.relu(u), lambda: R.exp_q(u),
               lambda: R.recip_q(u), lambda: R.rsqrt_q(u), lambda: rnd,
               lambda: 0, lambda: 0][op]()
    return [out, int(out == 0), (out >> 15) & 1]


# Memory map of Hack-AI
KBD = 24576
RNG = 24577     # write: seed the random number generator
WADDR = 24578   # weight ROM address register
WDATA = 24579   # read: WeightROM[WADDR]
MXU_BASE = 24640  # 64 addresses: A 0-15, B 16-31, C 32-47, control 48
RESET_SEED = 0xACE1


def cpu_step(st: dict, inM: int, ins: int, reset: int):
    """Outputs of the Hack-AI CPU for state st = {A, D, PC, rng}."""
    A, D = st["A"], st["D"]
    if not (ins >> 15) & 1:
        return {"outM": 0, "writeM": 0, "addressM": A & 0x7FFF, "pc": st["PC"] & 0x7FFF}, None
    top = (ins >> 13) & 7
    if top not in (6, 7):  # reserved 10x: no operation
        return {"outM": 0, "writeM": 0, "addressM": A & 0x7FFF, "pc": st["PC"] & 0x7FFF}, None
    y = inM if (ins >> 12) & 1 else A
    c = [(ins >> b) & 1 for b in (11, 10, 9, 8, 7, 6)]
    out, zr, ng = alu_ai(D, y, *c, int(top == 6), (ins >> 6) & 7, (ins >> 9) & 1, st["rng"])
    return {"outM": out, "writeM": (ins >> 3) & 1, "addressM": A & 0x7FFF,
            "pc": st["PC"] & 0x7FFF}, (out, zr, ng)


class CPUAII(Instance):
    def __init__(self):
        self.st = {"A": 0, "D": 0, "PC": 0, "rng": 0}

    def eval(self, a):
        inM, ins, reset = a
        o, _ = cpu_step(self.st, inM, ins, reset)
        return [o["outM"], o["writeM"], o["addressM"], o["pc"]]

    def clock(self, a):
        inM, ins, reset = a
        st = self.st
        o, alu = cpu_step(st, inM, ins, reset)
        A = st["A"]
        jump = False
        if not (ins >> 15) & 1:
            st["A"] = ins
        elif alu is not None:
            out, zr, ng = alu
            j = ins & 7
            pos = not zr and not ng
            jump = bool((j & 4 and ng) or (j & 2 and zr) or (j & 1 and pos))
            if (ins >> 5) & 1:
                st["A"] = out
            if (ins >> 4) & 1:
                st["D"] = out
        # random number generator
        if reset:
            st["rng"] = RESET_SEED
        elif o["writeM"] and o["addressM"] == RNG:
            st["rng"] = o["outM"]
        elif alu is not None and (ins >> 13) & 7 == 6 and (ins >> 6) & 7 == 5:
            st["rng"] = R.lfsr_next(st["rng"])
        if reset:
            st["PC"] = 0
        elif jump:
            st["PC"] = A
        else:
            st["PC"] = (st["PC"] + 1) & M16


CPU_DEPS = [frozenset({0, 1}), frozenset({1}), NODEPS, NODEPS]


class WeightROMI(Instance):
    def eval(self, a):
        mem = DEVICES_REF()["weights"]
        return [mem[a[0]] if a[0] < len(mem) else 0]


def DEVICES_REF():
    from .builtins import DEVICES
    return DEVICES


class MemoryAII(Instance):
    def __init__(self):
        from .builtins import LAST
        self.ram = [0] * 16384
        self.screen = [0] * 8192
        self.waddr = 0
        self.mxu = MXUI()
        LAST["RAM16K"] = self
        LAST["Screen"] = self
        LAST["MXU"] = self.mxu

    @property
    def mem(self):
        return self.ram

    def read(self, addr):
        if addr < 16384:
            return self.ram[addr]
        if addr < 24576:
            return self.screen[addr - 16384]
        if addr == KBD:
            return DEVICES_REF()["keyboard"]
        if addr == WADDR:
            return self.waddr
        if addr == WDATA:
            w = DEVICES_REF()["weights"]
            i = self.waddr & 0xFFF
            return w[i] if i < len(w) else 0
        if MXU_BASE <= addr < MXU_BASE + 64:
            return self.mxu.eval([0, 0, addr - MXU_BASE])[0]
        return 0

    def eval(self, a):
        return [self.read(a[2])]

    def clock(self, a):
        inp, load, addr = a
        mx = addr - MXU_BASE if MXU_BASE <= addr < MXU_BASE + 64 else 0
        self.mxu.clock([inp, int(load and MXU_BASE <= addr < MXU_BASE + 64), mx])
        if not load:
            return
        if addr < 16384:
            self.ram[addr] = inp
        elif addr < 24576:
            self.screen[addr - 16384] = inp
        elif addr == WADDR:
            self.waddr = inp


class ComputerAII(Instance):
    def __init__(self):
        self.cpu, self.mem = CPUAII(), MemoryAII()

    def eval(self, a):
        return []

    def clock(self, a):
        rom = DEVICES_REF()["rom"]
        st = self.cpu.st
        pc = st["PC"] & 0x7FFF
        ins = rom[pc] if pc < len(rom) else 0
        inM = self.mem.read(st["A"] & 0x7FFF)
        outM, writeM, addressM, _ = self.cpu.eval([inM, ins, a[0]])
        self.mem.clock([outM, writeM, addressM])
        self.cpu.clock([inM, ins, a[0]])


def chips() -> dict[str, Chip]:
    c: dict[str, Chip] = {}
    W = 16
    pair_in = [("inHi", W), ("inLo", W)]
    c["ReLU16"] = comb("ReLU16", [("in", W)], [("out", W)], lambda a: [R.relu(a[0])])
    c["Register32"] = seq("Register32", pair_in + [("load", 1)], [("outHi", W), ("outLo", W)],
                          Register32I)
    c["Round32to16"] = comb("Round32to16", pair_in, [("out", W)],
                            lambda a: [R.round32to16(_join(a[0], a[1]))])
    c["MAC"] = seq("MAC", [("a", W), ("b", W), ("en", 1), ("clear", 1)],
                   [("accHi", W), ("accLo", W), ("out", W)], MACI)
    c["Neuron4"] = seq("Neuron4", [("x", W), ("w", W), ("bias", W), ("start", 1)],
                       [("out", W), ("done", 1)], Neuron4I, NEURON_DEPS)

    c["SquareLUT"] = rom_chip("SquareLUT", [i * i for i in range(16)], 4)
    c["ExpROM"] = rom_chip("ExpROM", R.EXP_T)
    c["RecipROM"] = rom_chip("RecipROM", R.RECIP_T)
    c["RSqrtROM"] = rom_chip("RSqrtROM", R.RSQRT_T)
    c["ExpLUT"] = comb("ExpLUT", [("in", W)], [("out", W)], lambda a: [R.exp_q(a[0])])
    c["RecipLUT"] = comb("RecipLUT", [("in", W)], [("out", W)], lambda a: [R.recip_q(a[0])])
    c["RSqrtLUT"] = comb("RSqrtLUT", [("in", W)], [("out", W)], lambda a: [R.rsqrt_q(a[0])])
    c["LFSR16"] = seq("LFSR16", [("seed", W), ("load", 1), ("next", 1)], [("out", W)], LFSR16I)

    c["PE"] = seq("PE", [("aIn", W), ("bIn", W), ("clear", 1)],
                  [("aOut", W), ("bOut", W), ("out", W)], PEI)
    c["Systolic2x2"] = seq("Systolic2x2", [("a0", W), ("a1", W), ("b0", W), ("b1", W), ("clear", 1)],
                           [(f"c{i}{j}", W) for i in range(2) for j in range(2)],
                           lambda: GridI(2))
    c["Skew4"] = seq("Skew4", [(f"r{i}", W) for i in range(4)], [(f"s{i}", W) for i in range(4)],
                     Skew4I, SKEW_DEPS)
    c["SystolicArray4x4"] = seq(
        "SystolicArray4x4",
        [(f"a{i}", W) for i in range(4)] + [(f"b{i}", W) for i in range(4)] + [("clear", 1)],
        [(f"c{i}{j}", W) for i in range(4) for j in range(4)], Array4I)
    c["MXU"] = seq("MXU", [("in", W), ("load", 1), ("address", 6)], [("out", W), ("done", 1)],
                   MXUI, MXU_DEPS)

    c["AIDecode"] = comb("AIDecode", [("instruction", W)], [(n, 1) for n in DECODE_OUTS],
                         lambda a: [ai_decode(a[0])[n] for n in DECODE_OUTS])
    c["ALUAI"] = comb(
        "ALUAI",
        [("x", W), ("y", W), ("zx", 1), ("nx", 1), ("zy", 1), ("ny", 1), ("f", 1), ("no", 1),
         ("ai", 1), ("op", 3), ("srcD", 1), ("rnd", W)],
        [("out", W), ("zr", 1), ("ng", 1)], lambda a: alu_ai(*a))
    c["CPUAI"] = seq("CPUAI", [("inM", W), ("instruction", W), ("reset", 1)],
                     [("outM", W), ("writeM", 1), ("addressM", 15), ("pc", 15)], CPUAII, CPU_DEPS)
    c["WeightROM"] = seq("WeightROM", [("address", 12)], [("out", W)], WeightROMI,
                         [frozenset({0})])
    c["MemoryAI"] = seq("MemoryAI", [("in", W), ("load", 1), ("address", 15)], [("out", W)],
                        MemoryAII, [frozenset({2})])
    c["ComputerAI"] = seq("ComputerAI", [("reset", 1)], [], ComputerAII)
    return c
