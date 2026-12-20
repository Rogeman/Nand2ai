"""Lessons of modules 2 to 5: clocked chips, lookup tables, the systolic
matrix unit and the Hack-AI CPU. Public vectors are defined here."""

from __future__ import annotations

import random

from . import reference as R
from .builtins import N2T_NAMES as N2T
from .refchips import MXU_BASE, KBD, RNG, WADDR, WDATA, matmul_tile
from .model import ChipTest, Lesson, q, s16, pair, rand_vector, rand_word

M1 = frozenset({"Add32", "Inc32", "Mul8", "Mul16", "SMul16", "Sat32to16", "FMul"})
M2 = frozenset({"ReLU16", "Register32", "Round32to16", "MAC", "Neuron4"})
M3 = frozenset({"SquareLUT", "ExpROM", "ExpLUT", "RecipROM", "RecipLUT", "RSqrtROM",
                "RSqrtLUT", "LFSR16"})
M4 = frozenset({"PE", "Systolic2x2", "Skew4", "SystolicArray4x4", "MXU"})
FAST4 = M1 | {"Round32to16", "Register32"}
FAST5 = M1 | M2 | M3 | M4


def small(rng):
    """A Q8.8 value of moderate size (|x| < 8), the common case in a network."""
    return s16(rng.randint(-2048, 2047))


def qv(rng):
    return small(rng) if rng.random() < 0.7 else rand_word(16, rng)


# ------------------------------------------------------------------ module 2

def _round_public():
    vals = [0, 0x80, 0x7F, 0x81, 0x180, 0xFFFFFF80, 0xFFFFFF7F, 0xFFFFFF81, 0xFFFFFE80,
            0x00010000, 0x00012345, 0x007FFF7F, 0x007FFF80, 0x007FFFFF, 0x00800000,
            0xFF800000, 0xFF7FFF80, 0xFF7FFF7F, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF]
    return [dict(zip(("inHi", "inLo"), pair(v))) for v in vals]


def _round_gen(rng):
    out = []
    for _ in range(3000):
        r = rng.random()
        if r < 0.3:  # near a halfway point
            v = (rng.getrandbits(24) << 8 | 0x80) + rng.choice([-1, 0, 1])
        elif r < 0.5:  # near the saturation edges
            v = rng.choice([0x007FFF80, 0xFF7FFF80, 0x7FFFFF80, 0x80000000]) + rng.randint(-300, 300)
        else:
            v = rng.getrandbits(32)
        out.append(dict(zip(("inHi", "inLo"), pair(v & 0xFFFFFFFF))))
    return out


def _reg32_public():
    seq = [(0, 0, 0), (0x1234, 0x5678, 1), (0, 0, 0), (0xFFFF, 0xFFFF, 0), (0xFFFF, 0xFFFF, 1),
           (0x8000, 0x0001, 0), (0x8000, 0x0001, 1), (0, 0, 0), (0x00FF, 0xFF00, 1), (1, 2, 0)]
    return [{"inHi": h, "inLo": l, "load": ld} for h, l, ld in seq]


def _reg32_gen(rng):
    return [[{"inHi": rng.getrandbits(16), "inLo": rng.getrandbits(16),
              "load": int(rng.random() < 0.4)} for _ in range(40)] for _ in range(10)]


def _mac_public():
    # clear and add 1.5*2, then three more terms; then a sum that overflows 16 bits.
    s = [
        {"a": q(1.5), "b": q(2.0), "en": 1, "clear": 1},
        {"a": q(-0.5), "b": q(4.0), "en": 1, "clear": 0},
        {"a": q(0.25), "b": q(0.25), "en": 1, "clear": 0},
        {"a": q(3.0), "b": q(-1.0), "en": 1, "clear": 0},
        {"a": q(9.0), "b": q(9.0), "en": 0, "clear": 0},   # en = 0: hold
        {"a": 0, "b": 0, "en": 0, "clear": 1},             # clear without adding
        {"a": q(100.0), "b": q(1.0), "en": 1, "clear": 0},
        {"a": q(100.0), "b": q(1.0), "en": 1, "clear": 0},  # 200 > 127.99: past 16 bits
        {"a": q(-90.0), "b": q(1.0), "en": 1, "clear": 0},  # back in range: 110
        {"a": q(-127.0), "b": q(-127.0), "en": 1, "clear": 1},
        {"a": q(-127.0), "b": q(-127.0), "en": 1, "clear": 0},
        {"a": 0, "b": 0, "en": 0, "clear": 0},
    ]
    return s


def _mac_gen(rng):
    seqs = []
    for _ in range(12):
        seqs.append([{"a": qv(rng), "b": qv(rng), "en": int(rng.random() < 0.8),
                      "clear": int(rng.random() < 0.15)} for _ in range(40)])
    return seqs


def _neuron_run(xs, ws, bias, idle=2):
    steps = [{"x": xs[0], "w": ws[0], "bias": bias, "start": 1}]
    for i in range(1, 4):
        steps.append({"x": xs[i], "w": ws[i], "bias": bias, "start": 0})
    for _ in range(idle):
        steps.append({"x": 0, "w": 0, "bias": bias, "start": 0})
    return steps


def _neuron_public():
    s = [{"x": 0, "w": 0, "bias": 0, "start": 0}]
    s += _neuron_run([q(1), q(2), q(3), q(4)], [q(0.5), q(0.5), q(0.5), q(0.5)], q(-1))
    s += _neuron_run([q(1), q(2), q(3), q(4)], [q(-1), q(0.5), q(0.25), q(0)], q(0.25))
    s += _neuron_run([q(0.1), q(-0.7), q(2.2), q(1.3)], [q(1.1), q(0.3), q(-0.6), q(0.9)], q(0.5), 1)
    return s


def _neuron_gen(rng):
    seqs = []
    for _ in range(10):
        s = [{"x": qv(rng), "w": qv(rng), "bias": qv(rng), "start": 0}]
        for _ in range(4):
            s += _neuron_run([small(rng) for _ in range(4)], [small(rng) for _ in range(4)],
                             small(rng), rng.randint(0, 3))
        # a restart in the middle of a computation
        s += _neuron_run([small(rng) for _ in range(4)], [small(rng) for _ in range(4)], small(rng), 0)[:2]
        s += _neuron_run([small(rng) for _ in range(4)], [small(rng) for _ in range(4)], small(rng), 2)
        seqs.append(s)
    return seqs


# ------------------------------------------------------------------ module 3

def _lut_public(xs):
    return [{"in": s16(x)} for x in xs]


def _lut_gen(edges):
    def gen(rng):
        out = [{"in": s16(e)} for e in edges]
        out += [{"in": rng.getrandbits(16)} for _ in range(1500)]
        out += [{"in": s16(rng.randint(-2100, 300))} for _ in range(1500)]
        out += [{"in": s16(rng.randint(1, 8192))} for _ in range(1500)]
        return out
    return gen


EXP_EDGES = [0, 1, 255, 32767, -1, -7, -8, -9, -256, -1000, -2047, -2048, -2049, -2056, -4000, -32768]
RECIP_EDGES = [0, 1, 128, 255, 256, 257, 383, 384, 511, 512, 1000, 4096, 8191, 8192, 16383, 16384,
               32767, -1, -256, -32768]
RSQRT_EDGES = [0, 1, 2, 3, 4, 7, 8, 64, 255, 256, 512, 1024, 4096, 8191, 8192, 16384, 32767, -1, -32768]


def _lfsr_public():
    s = [{"seed": 0xACE1, "load": 1, "next": 0}]
    s += [{"seed": 0, "load": 0, "next": 1} for _ in range(12)]
    s += [{"seed": 0, "load": 0, "next": 0} for _ in range(2)]
    s += [{"seed": 1, "load": 1, "next": 1}]  # load wins over next
    s += [{"seed": 0, "load": 0, "next": 1} for _ in range(8)]
    return s


def _lfsr_gen(rng):
    seqs = []
    for _ in range(2):
        seed = rng.randint(1, 0xFFFF)
        seqs.append([{"seed": seed, "load": 1, "next": 0}] +
                    [{"seed": rng.getrandbits(16), "load": 0, "next": 1} for _ in range(100)])
    seqs.append([{"seed": rng.randint(1, 0xFFFF), "load": int(rng.random() < 0.1),
                  "next": int(rng.random() < 0.7)} for _ in range(100)])
    return seqs


def _lfsr_period(chip):
    inst = chip.instance()
    inst.clock([0xACE1, 1, 0])
    first = inst.eval([0, 0, 1])[0]
    for n in range(1, 65536):
        inst.clock([0, 0, 1])
        if inst.eval([0, 0, 1])[0] == first:
            break
    if n == 65535:
        return True, "period is 65,535"
    return False, f"the sequence from seed 0xACE1 repeats after {n} steps, not 65,535"


# ------------------------------------------------------------------ module 4

def _rand_seq(inputs, rng, n, clear_p=0.1, value=None):
    value = value or qv
    out = []
    for _ in range(n):
        v = {}
        for name, w in inputs:
            v[name] = int(rng.random() < clear_p) if w == 1 else value(rng)
        out.append(v)
    return out


PE_IN = [("aIn", 16), ("bIn", 16), ("clear", 1)]


def _pe_public():
    return [{"aIn": q(1), "bIn": q(2), "clear": 1}, {"aIn": q(3), "bIn": q(0.5), "clear": 0},
            {"aIn": q(-1), "bIn": q(1.25), "clear": 0}, {"aIn": 0, "bIn": 0, "clear": 0},
            {"aIn": q(2), "bIn": q(2), "clear": 1}, {"aIn": 0, "bIn": 0, "clear": 0}]


def skewed2(A, B, extra=2):
    """Hand-skewed inputs for the 2 x 2 grid: row i of A delayed by i, column j of B by j."""
    n = 2
    steps = []
    for t in range(3 * n - 2 + extra):
        st = {"clear": int(t == 0)}
        for i in range(n):
            k = t - i
            st[f"a{i}"] = A[i][k] if 0 <= k < n else 0
            st[f"b{i}"] = B[k][i] if 0 <= k < n else 0
        steps.append(st)
    return steps


def _sys2_public():
    A = [[q(1), q(2)], [q(3), q(4)]]
    B = [[q(0.5), q(-1)], [q(0.25), q(2)]]
    I = [[q(1), 0], [0, q(1)]]
    return skewed2(A, B) + skewed2(I, B)


def _sys2_gen(rng):
    seqs = []
    for _ in range(6):
        s = []
        for _ in range(3):
            A = [[small(rng) for _ in range(2)] for _ in range(2)]
            B = [[small(rng) for _ in range(2)] for _ in range(2)]
            s += skewed2(A, B, rng.randint(0, 2))
        seqs.append(s)
    seqs.append(_rand_seq([("a0", 16), ("a1", 16), ("b0", 16), ("b1", 16), ("clear", 1)], rng, 40))
    return seqs


def _skew_gen(rng):
    return [[{f"r{i}": rng.getrandbits(16) for i in range(4)} for _ in range(20)] for _ in range(4)]


def tile4(A, B, extra=0):
    """Inputs for SystolicArray4x4: column t of A and row t of B at time t, then zeros."""
    steps = []
    for t in range(10 + extra):
        st = {"clear": int(t == 0)}
        for i in range(4):
            st[f"a{i}"] = A[i][t] if t < 4 else 0
            st[f"b{i}"] = B[t][i] if t < 4 else 0
        steps.append(st)
    return steps


def ident4():
    return [[q(1) if i == j else 0 for j in range(4)] for i in range(4)]


def _arr_public():
    B = [[q((i * 4 + j) / 4 - 2) for j in range(4)] for i in range(4)]
    A = [[q((i - j) / 2) for j in range(4)] for i in range(4)]
    return tile4(ident4(), B) + tile4(A, B, 2)


def _arr_gen(rng):
    seqs = []
    for _ in range(4):
        s = []
        for _ in range(2):
            A = [[small(rng) for _ in range(4)] for _ in range(4)]
            B = [[small(rng) for _ in range(4)] for _ in range(4)]
            s += tile4(A, B, rng.randint(0, 1))
        seqs.append(s)
    return seqs


def mxu_tile(A, B, wait=10, read=True, ctrl=1):
    steps = []
    for i in range(16):
        steps.append({"in": A[i // 4][i % 4], "load": 1, "address": i})
    for i in range(16):
        steps.append({"in": B[i // 4][i % 4], "load": 1, "address": 16 + i})
    steps.append({"in": ctrl, "load": 1, "address": 48})
    for _ in range(wait - 1):
        steps.append({"in": 0, "load": 0, "address": 48})
    if read:
        for i in range(16):
            steps.append({"in": 0, "load": 0, "address": 32 + i})
    return steps


def _mxu_public():
    B = [[q((i * 4 + j) / 8) for j in range(4)] for i in range(4)]
    A = [[q(1 - (i + j) / 4) for j in range(4)] for i in range(4)]
    s = [{"in": 0, "load": 0, "address": 48}]
    s += mxu_tile(ident4(), B)
    s += mxu_tile(A, B, wait=12)
    s += mxu_tile(B, A, ctrl=2)          # accumulate: C = A x B + B x A
    s += mxu_tile(ident4(), ident4(), ctrl=3)  # accumulate again
    return s


def _mxu_gen(rng):
    seqs = []
    for _ in range(3):
        s = []
        for _ in range(2):
            A = [[small(rng) for _ in range(4)] for _ in range(4)]
            B = [[small(rng) for _ in range(4)] for _ in range(4)]
            s += mxu_tile(A, B, wait=rng.randint(10, 12), ctrl=rng.choice([1, 1, 2, 3, 0x7FFD]))
        # read back the buffers, and a start while busy (ignored)
        s += [{"in": 0, "load": 0, "address": rng.randint(0, 31)} for _ in range(4)]
        s += mxu_tile(B, A, wait=3, read=False)
        s += [{"in": 1, "load": 1, "address": 48}]
        s += [{"in": 0, "load": 0, "address": 48} for _ in range(8)]
        s += [{"in": 0, "load": 0, "address": 32 + i} for i in range(16)]
        seqs.append(s)
    return seqs


# ------------------------------------------------------------------ module 5

def ai(op, srcD=0, a=0, dest=0, jump=0):
    """Encode a Hack-AI instruction: 110 a 00 u ooo ddd jjj."""
    return (0b110 << 13) | (a << 12) | (srcD << 9) | (op << 6) | (dest << 3) | jump


def cinst(comp, dest=0, jump=0):
    """Encode a Hack C-instruction from its 7 comp bits (a c1..c6)."""
    return (0b111 << 13) | (comp << 6) | (dest << 3) | jump


COMP = {  # a c1 c2 c3 c4 c5 c6
    "0": 0b0101010, "1": 0b0111111, "-1": 0b0111010, "D": 0b0001100, "A": 0b0110000,
    "!D": 0b0001101, "!A": 0b0110001, "-D": 0b0001111, "-A": 0b0110011, "D+1": 0b0011111,
    "A+1": 0b0110111, "D-1": 0b0001110, "A-1": 0b0110010, "D+A": 0b0000010, "D-A": 0b0010011,
    "A-D": 0b0000111, "D&A": 0b0000000, "D|A": 0b0010101,
}
ALU_CODES = [  # zx nx zy ny f no for the 18 Hack computations
    (1, 0, 1, 0, 1, 0), (1, 1, 1, 1, 1, 1), (1, 1, 1, 0, 1, 0), (0, 0, 1, 1, 0, 0),
    (1, 1, 0, 0, 0, 0), (0, 0, 1, 1, 0, 1), (1, 1, 0, 0, 0, 1), (0, 0, 1, 1, 1, 1),
    (1, 1, 0, 0, 1, 1), (0, 1, 1, 1, 1, 1), (1, 1, 0, 1, 1, 1), (0, 0, 1, 1, 1, 0),
    (1, 1, 0, 0, 1, 0), (0, 0, 0, 0, 1, 0), (0, 1, 0, 0, 1, 1), (0, 0, 0, 1, 1, 1),
    (0, 0, 0, 0, 0, 0), (0, 1, 0, 1, 0, 1),
]
ALU_PINS = ["zx", "nx", "zy", "ny", "f", "no"]


def _alu_vec(x, y, code=None, op=None, srcD=0, rnd=0):
    v = {"x": x, "y": y, "rnd": rnd, "srcD": srcD}
    if code is not None:
        v.update(dict(zip(ALU_PINS, code)))
        v["ai"] = 0
        v["op"] = 0
    else:
        v.update({p: 0 for p in ALU_PINS})
        v["ai"] = 1
        v["op"] = op
    return v


def _aluai_public():
    out = []
    for x, y in [(0, 0xFFFF), (17, 3)]:  # the original ALU test's two pairs
        out += [_alu_vec(x, y, c) for c in ALU_CODES]
    for x, y in [(q(1.5), q(2)), (q(-3.25), q(0.5)), (q(100), q(2))]:
        out.append(_alu_vec(x, y, op=0))
    for u in [q(-2), q(0), q(3.5)]:
        out.append(_alu_vec(u, q(9), op=1, srcD=1))
        out.append(_alu_vec(q(9), u, op=1, srcD=0))
    for u in [q(0), q(-1), q(-3.5), q(-10)]:
        out.append(_alu_vec(u, 0, op=2, srcD=1))
    for u in [q(1), q(3), q(0.5)]:
        out.append(_alu_vec(0, u, op=3))
    for u in [q(1), q(2), q(0.25), q(0)]:
        out.append(_alu_vec(u, 0, op=4, srcD=1))
    out.append(_alu_vec(q(1), q(2), op=5, rnd=0xACE1))
    out.append(_alu_vec(q(1), q(2), op=6, rnd=0xACE1))
    return out


def _aluai_gen(rng):
    out = []
    for _ in range(1500):
        out.append(_alu_vec(rng.getrandbits(16), rng.getrandbits(16), rng.choice(ALU_CODES)))
    for _ in range(300):
        v = rand_vector([("x", 16), ("y", 16)] + [(p, 1) for p in ALU_PINS], rng)
        v.update({"ai": 0, "op": rng.getrandbits(3), "srcD": rng.getrandbits(1), "rnd": rng.getrandbits(16)})
        out.append(v)
    for _ in range(2000):
        out.append(_alu_vec(qv(rng), qv(rng), op=rng.randint(0, 7), srcD=rng.getrandbits(1),
                            rnd=rng.getrandbits(16)))
    return out


def _cpu_ignore(want):
    return {"outM"} if not want["writeM"] else set()


def A(v):
    return v & 0x7FFF


def _cpu_public():
    D, M, AM, AD = 0b010, 0b001, 0b101, 0b110
    prog = [
        (0, A(12345), 1), (0, A(12345), 0),
        (0, cinst(COMP["A"], D), 0),            # D=A
        (0, A(23456), 0),
        (0, cinst(COMP["D-A"], D), 0),          # D=D-A
        (0, A(1000), 0),
        (11111, cinst(COMP["D"] , M), 0),       # M=D
        (11111, cinst(COMP["A"] | 0b1000000, D), 0),  # D=M
        (11111, cinst(COMP["D+1"], AM), 0),     # AM=D+1
        (0, A(14), 0),
        (0, cinst(COMP["D"], 0, 0b100), 0),     # D;JLT
        (0, cinst(COMP["D"], 0, 0b111), 0),     # D;JMP
        (0, cinst(COMP["0"], 0, 0b010), 0),     # 0;JEQ
        (0, A(q(1.5)), 0),
        (0, cinst(COMP["A"], D), 0),            # D=A (1.5)
        (0, A(q(2.25)), 0),
        (0, ai(0, 0, 0, D), 0),                 # D=FMUL(D,A)
        (q(-2), ai(0, 0, 1, M), 0),             # M=FMUL(D,M)
        (q(-2), ai(1, 0, 1, D), 0),             # D=RELU(M)
        (0, ai(1, 1, 0, AD), 0),                # AD=RELU(D)
        (0, ai(2, 1, 0, D), 0),                 # D=EXP(D)
        (0, A(q(4)), 0),
        (0, ai(3, 0, 0, D), 0),                 # D=RECIP(A)
        (0, ai(4, 0, 0, D), 0),                 # D=RSQRT(A)
        (0, ai(5, 0, 0, D), 0),                 # D=RAND
        (0, ai(5, 0, 0, D), 0),                 # D=RAND
        (0, A(RNG), 0),
        (0, cinst(COMP["1"], M), 0),            # M=1 at RNG: seed = 1
        (0, ai(5, 0, 0, D), 0),
        (0, ai(5, 0, 0, M, 0b111), 0),          # M=RAND;JMP
        (0, 0b1010000000010000, 0),             # reserved 101...: no operation
        (0, ai(1, 1, 0, 0, 0b011), 0),          # RELU(D);JGE
        (0, A(5), 1),
    ]
    return [{"inM": i, "instruction": ins, "reset": r} for i, ins, r in prog]


def _cpu_gen(rng):
    seqs = []
    for _ in range(8):
        s = [{"inM": 0, "instruction": 0, "reset": 1}]
        for _ in range(80):
            r = rng.random()
            if r < 0.25:
                ins = rng.getrandbits(15)
            elif r < 0.6:
                ins = cinst(rng.getrandbits(7), rng.getrandbits(3), rng.getrandbits(3) if rng.random() < 0.3 else 0)
            elif r < 0.95:
                ins = ai(rng.randint(0, 7), rng.getrandbits(1), rng.getrandbits(1), rng.getrandbits(3),
                         rng.getrandbits(3) if rng.random() < 0.3 else 0)
            else:
                ins = (0b10 << 14) | rng.getrandbits(14)
            if rng.random() < 0.05:
                s.append({"inM": rng.getrandbits(16), "instruction": A(RNG), "reset": 0})
                ins = cinst(COMP["D"], 0b001)
            s.append({"inM": qv(rng), "instruction": ins, "reset": int(rng.random() < 0.02)})
        seqs.append(s)
    return seqs


MEM_ADDRS = [0, 1, 16383, 16384, 16385, 24575, KBD, RNG, WADDR, WDATA, 24580, 24639,
             MXU_BASE, MXU_BASE + 15, MXU_BASE + 16, MXU_BASE + 31, MXU_BASE + 32, MXU_BASE + 47,
             MXU_BASE + 48, MXU_BASE + 49, MXU_BASE + 63, MXU_BASE + 64, 28000, 32767]


def _mem_public():
    s = []
    for i, a in enumerate(MEM_ADDRS):
        s.append({"in": 1000 + i, "load": 1, "address": a})
        s.append({"in": 0, "load": 0, "address": a})
    for wa in [0, 1, 4095]:
        s.append({"in": wa, "load": 1, "address": WADDR})
        s.append({"in": 0, "load": 0, "address": WDATA})
    for a in MEM_ADDRS:
        s.append({"in": 0, "load": 0, "address": a})
    return s


def _mem_gen(rng):
    seqs = []
    for _ in range(4):
        s = []
        for _ in range(150):
            a = rng.choice(MEM_ADDRS) if rng.random() < 0.6 else rng.getrandbits(15)
            s.append({"in": rng.getrandbits(16), "load": int(rng.random() < 0.5), "address": a})
        seqs.append(s)
    return seqs


def _mem_setup():
    from .builtins import DEVICES
    DEVICES["weights"] = MEM_WEIGHTS
    DEVICES["keyboard"] = 75


def _mem_weights():
    r = random.Random(77)
    return [r.getrandbits(16) for _ in range(4096)]


def hw_lessons() -> list[Lesson]:
    from .computer import computer_custom  # the ComputerAI program runs

    L = []
    N = N2T
    L += [
        Lesson("2.1", "The cheapest nonlinearity", "02-relu-and-mac/2.1-the-cheapest-nonlinearity", "hdl", [
            ChipTest("ReLU16", N, _lut_public([0, 1, -1, 256, -256, 32767, -32768, 12345, -12345]),
                     random_count=2000),
        ]),
        Lesson("2.2", "A wide register", "02-relu-and-mac/2.2-a-wide-register", "hdl", [
            ChipTest("Register32", N, _reg32_public(), gen=_reg32_gen),
        ]),
        Lesson("2.3", "Rounding back down", "02-relu-and-mac/2.3-rounding-back-down", "hdl", [
            ChipTest("Round32to16", N | M1, _round_public(), gen=_round_gen),
        ]),
        Lesson("2.4", "Multiply-accumulate", "02-relu-and-mac/2.4-multiply-accumulate", "hdl", [
            ChipTest("MAC", N | M1 | {"Register32", "Round32to16"}, _mac_public(), gen=_mac_gen),
        ]),
        Lesson("2.5", "One neuron", "02-relu-and-mac/2.5-one-neuron", "hdl", [
            ChipTest("Neuron4", N | M1 | M2 - {"Neuron4"}, _neuron_public(), gen=_neuron_gen),
        ]),
        Lesson("3.1", "Generating a ROM", "03-lookup-tables/3.1-generating-a-rom", "lutgen", [
            ChipTest("SquareLUT", N, [{"address": i} for i in range(16)], exhaustive=True),
        ], extra_files=["lutgen.py"]),
        Lesson("3.2", "Exponential", "03-lookup-tables/3.2-exponential", "hdl", [
            ChipTest("ExpROM", N, [{"address": i} for i in (0, 1, 2, 100, 200, 254, 255)], exhaustive=True),
            ChipTest("ExpLUT", N | {"ExpROM"}, _lut_public(EXP_EDGES), gen=_lut_gen(EXP_EDGES)),
        ]),
        Lesson("3.3", "Division and roots", "03-lookup-tables/3.3-division-and-roots", "hdl", [
            ChipTest("RecipROM", N, [{"address": i} for i in (0, 1, 2, 100, 128, 255)], exhaustive=True),
            ChipTest("RecipLUT", N | {"RecipROM"}, _lut_public(RECIP_EDGES), gen=_lut_gen(RECIP_EDGES)),
            ChipTest("RSqrtROM", N, [{"address": i} for i in (0, 63, 64, 100, 128, 255)], exhaustive=True),
            ChipTest("RSqrtLUT", N | {"RSqrtROM"}, _lut_public(RSQRT_EDGES), gen=_lut_gen(RSQRT_EDGES)),
        ]),
        Lesson("3.4", "Pseudo-randomness", "03-lookup-tables/3.4-pseudo-randomness", "hdl", [
            ChipTest("LFSR16", N, _lfsr_public(), gen=_lfsr_gen, extra=_lfsr_period),
        ]),
        Lesson("4.1", "Processing element", "04-systolic-array/4.1-processing-element", "hdl", [
            ChipTest("PE", N | M1 | M2, _pe_public(),
                     gen=lambda rng: [_rand_seq(PE_IN, rng, 30) for _ in range(10)], fast=FAST4),
        ]),
        Lesson("4.2", "A 2 x 2 grid", "04-systolic-array/4.2-a-2x2-grid", "hdl", [
            ChipTest("Systolic2x2", N | {"PE"}, _sys2_public(), gen=_sys2_gen, fast=FAST4),
        ]),
        Lesson("4.3", "Skewing the inputs", "04-systolic-array/4.3-skewing-the-inputs", "hdl", [
            ChipTest("Skew4", N, [{f"r{i}": s16(10 * t + i) for i in range(4)} for t in range(1, 9)],
                     gen=_skew_gen),
        ]),
        Lesson("4.4", "The full array", "04-systolic-array/4.4-the-full-array", "hdl", [
            ChipTest("SystolicArray4x4", N | {"PE", "Skew4", "Systolic2x2"}, _arr_public(), gen=_arr_gen,
                     fast=FAST4),
        ]),
        Lesson("4.5", "The MXU", "04-systolic-array/4.5-the-mxu", "hdl", [
            ChipTest("MXU", N | M4 - {"MXU"}, _mxu_public(), gen=_mxu_gen, fast=FAST4),
        ]),
        Lesson("5.1", "Decoding new instructions", "05-hack-ai-computer/5.1-decoding-new-instructions", "hdl", [
            ChipTest("AIDecode", N,
                     [{"instruction": x} for x in [0, 0x7FFF, cinst(COMP["D+A"], 0b010), ai(0), ai(1, 1),
                                                   ai(2, 0, 1), ai(3), ai(4, 1), ai(5), ai(6), ai(7, 1),
                                                   0b1000000000000000, 0b1011111111111111, 0xFFFF]],
                     exhaustive=True),
        ]),
        Lesson("5.2", "The extended ALU", "05-hack-ai-computer/5.2-the-extended-alu", "hdl", [
            ChipTest("ALUAI", N | M1 | M2 | M3, _aluai_public(), gen=_aluai_gen, fast=FAST5),
        ]),
        Lesson("5.3", "The CPU", "05-hack-ai-computer/5.3-the-cpu", "hdl", [
            ChipTest("CPUAI", N | M1 | M2 | M3 | {"AIDecode", "ALUAI"}, _cpu_public(), gen=_cpu_gen,
                     ignore=_cpu_ignore, fast=FAST5),
        ]),
        Lesson("5.4", "Memory map and weights", "05-hack-ai-computer/5.4-memory-map-and-weights", "hdl", [
            ChipTest("MemoryAI", N | M4 | {"WeightROM"}, _mem_public(), gen=_mem_gen, fast=FAST5,
                     setup=_mem_setup),
        ]),
        Lesson("5.5", "The computer", "05-hack-ai-computer/5.5-the-computer", "hdl", [
            ChipTest("ComputerAI", N | {"CPUAI", "MemoryAI"}, [], custom=computer_custom, fast=FAST5),
        ]),
    ]
    return L


MEM_WEIGHTS = _mem_weights()
