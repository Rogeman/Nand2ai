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


def soft_lessons() -> list[Lesson]:
    M6 = "06-assembler-and-vm"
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
    ]
