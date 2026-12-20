"""Lessons of Part II and Part III (software)."""

from __future__ import annotations

from . import reference as R
from .model import Lesson
from .refchips import matmul_tile
from .soft import SoftTest


def _small(rng):
    return rng.randint(-2048, 2047) & 0xFFFF


def dot4_cases(rng, public):
    if public:
        vecs = [([256, 512, 768, 1024], [128, 128, 128, 128]),
                ([R.to_q88(1.5), R.to_q88(-2), R.to_q88(0.25), 0], [R.to_q88(2), R.to_q88(0.5), R.to_q88(-4), 999])]
    else:
        vecs = [([_small(rng) for _ in range(4)], [_small(rng) for _ in range(4)]) for _ in range(8)]
    out = []
    for x, w in vecs:
        init = {100 + i: x[i] for i in range(4)}
        init.update({104 + i: w[i] for i in range(4)})
        total = 0
        for a, b in zip(x, w):
            total = (total + R.fmul(a, b)) & 0xFFFF
        out.append((init, {108: total}))
    return out


def mattile_cases(rng, public):
    if public:
        A = [[R.to_q88(1.0) if i == j else 0 for j in range(4)] for i in range(4)]
        B = [[R.to_q88((4 * i + j) / 4) for j in range(4)] for i in range(4)]
        tiles = [(A, B), (B, B)]
    else:
        tiles = [([[_small(rng) for _ in range(4)] for _ in range(4)],
                  [[_small(rng) for _ in range(4)] for _ in range(4)]) for _ in range(4)]
    out = []
    for A, B in tiles:
        init = {200 + 4 * i + j: A[i][j] & 0xFFFF for i in range(4) for j in range(4)}
        init.update({216 + 4 * i + j: B[i][j] & 0xFFFF for i in range(4) for j in range(4)})
        C = matmul_tile([[v & 0xFFFF for v in r] for r in A], [[v & 0xFFFF for v in r] for r in B])
        out.append((init, {232 + 4 * i + j: C[i][j] for i in range(4) for j in range(4)}))
    return out


def _mxu_used(m):
    return None if m.busy_until > 0 else "the program never started the MXU"


def qv(rng, lo=-2048, hi=2047):
    return rng.randint(lo, hi) & 0xFFFF


def tensor_in(rows):
    out = [len(rows), len(rows[0])]
    for r in rows:
        out += [v & 0xFFFF for v in r]
    return out


def rand_t(rng, r, c, lo=-2048, hi=2047):
    return [[qv(rng, lo, hi) for _ in range(c)] for _ in range(r)]


def c71(rng, public):
    pairs = [(R.to_q88(1.5), R.to_q88(2)), (R.to_q88(-3), R.to_q88(4)), (0, 256)] if public else \
        [(qv(rng, -32768, 32767), qv(rng, 1, 32767)) for _ in range(20)]
    inp = [len(pairs)]
    for a, b in pairs:
        inp += [a, b]
    return [inp]


def c72(rng, public):
    rows = [(1, 256, 1, 3, 384), (-2, -1, -1, 2, -128), (200, 32767, 127, 1, 32767), (-128, -32768, -5, 7, -32768)] \
        if public else [(rng.randint(-200, 200), qv(rng, -32768, 32767), rng.randint(-127, 127), rng.randint(1, 127),
                         qv(rng, -32768, 32767)) for _ in range(30)]
    inp = [len(rows)]
    for r in rows:
        inp += [v & 0xFFFF for v in r]
    return [inp]


def c73(rng, public):
    cases = []
    shapes = [(2, 3, 2), (1, 4, 1), (3, 1, 3)] if public else \
        [(rng.randint(1, 8), rng.randint(1, 8), None) for _ in range(6)]
    for r, c, br in shapes:
        br = br if br is not None else rng.choice([r, 1])
        cases.append(tensor_in(rand_t(rng, r, c)) + tensor_in(rand_t(rng, br, c)) + [qv(rng)])
    return [[len(cases)] + sum(cases, [])]


def c74(rng, public):
    shapes = [(1, 1, 1), (2, 3, 2), (4, 4, 4), (3, 5, 2)] if public else \
        [(rng.randint(1, 16), rng.randint(1, 20), rng.randint(1, 16)) for _ in range(5)] + [(16, 64, 16)]
    cases = []
    for m, k, n in shapes:
        cases.append(tensor_in(rand_t(rng, m, k)) + tensor_in(rand_t(rng, k, n)))
    return [[len(cases)] + sum(cases, [])]


def c75(rng, public):
    return [[1] + tensor_in(rand_t(rng, 16, 64)) + tensor_in(rand_t(rng, 64, 16))]


BUDGET_75 = 1_200_000


def check75(got, want, inp, label):
    if got.count > BUDGET_75:
        return (f"the 16x64 by 64x16 product took {got.count:,} VM commands; the budget is {BUDGET_75:,}. "
                f"Use the MXU (it was started {got.mxu_starts} times).")
    return None


def c76(rng, public):
    if public:
        rows = [[[0, 256, 512, -256 & 0xFFFF]], [[256] * 5], [[0x8000, 0x7FFF, 0, 0x8000]],
                [[R.to_q88(-100)] * 3 + [R.to_q88(-101)]]]
    else:
        rows = [rand_t(rng, rng.randint(1, 6), rng.randint(1, 16)) for _ in range(5)]
        rows.append([[qv(rng, -32768, -30000) for _ in range(8)]])
        rows.append([[rng.choice([0x8000, 0x7FFF, 0]) for _ in range(6)] for _ in range(3)])
    return [[len(rows)] + sum((tensor_in(t) for t in rows), [])]


TENSOR_73 = ["Tensor.new", "Tensor.dispose", "Tensor.rows", "Tensor.cols", "Tensor.get", "Tensor.set",
             "Tensor.add", "Tensor.scale", "Tensor.transpose"]


def soft_lessons() -> list[Lesson]:
    M6 = "06-assembler-and-vm"
    M7 = "07-fixed-and-tensor"
    return [
        Lesson("6.1", "New mnemonics", f"{M6}/6.1-new-mnemonics", "soft",
               soft=SoftTest("assembler", ["AITest.asm", "AITest.hack"])),
        Lesson("6.2", "Hand-written AI code", f"{M6}/6.2-hand-written-ai-code", "soft",
               soft=SoftTest("asm", ["Dot4.asm"], {"cases": dot4_cases, "cycles": 2000})),
        Lesson("6.3", "Driving the MXU", f"{M6}/6.3-driving-the-mxu", "soft",
               soft=SoftTest("asm", ["MatTile.asm"], {"cases": mattile_cases, "cycles": 3000,
                                                      "check": _mxu_used})),
        Lesson("6.4", "VM commands", f"{M6}/6.4-vm-commands", "soft",
               soft=SoftTest("vmtranslator", ["AIStack.vm"])),
    ] + [
        Lesson("7.1", "Compiler intrinsics", f"{M7}/7.1-compiler-intrinsics", "soft",
               soft=SoftTest("jackcompiler", [], {"cases": c71})),
        Lesson("7.2", "Fixed-point numbers in Jack", f"{M7}/7.2-fixed-point-numbers-in-jack", "soft",
               soft=SoftTest("jack", [], {"owns": ["Fixed.fromInt", "Fixed.toInt", "Fixed.fromRatio",
                                                   "Fixed.print"], "cases": c72})),
        Lesson("7.3", "Tensors", f"{M7}/7.3-tensors", "soft",
               soft=SoftTest("jack", [], {"owns": TENSOR_73, "cases": c73})),
        Lesson("7.4", "Matrix product in software", f"{M7}/7.4-matrix-product-in-software", "soft",
               soft=SoftTest("jack", [], {"owns": ["Tensor.matmul"], "cases": c74})),
        Lesson("7.5", "Matrix product on the MXU", f"{M7}/7.5-matrix-product-on-the-mxu", "soft",
               soft=SoftTest("jack", [], {"owns": [], "needs": ["Tensor.matmul"], "cases": c75,
                                          "check": check75, "name": "Tensor.jack (speed)", "noblame": True})),
        Lesson("7.6", "Row operations", f"{M7}/7.6-row-operations", "soft",
               soft=SoftTest("jack", [], {"owns": ["Tensor.softmax", "Tensor.argmax"], "cases": c76})),
    ]
