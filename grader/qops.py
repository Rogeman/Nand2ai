"""Bit-exact Q8.8 tensor operations: the reference for Parts II and III.

Tensors are lists of rows of 16-bit words (unsigned bit patterns). Every
function here defines exactly what the matching Jack function must compute.
"""

from __future__ import annotations

from . import reference as R

M16, M32 = 0xFFFF, 0xFFFFFFFF
NEG_INF = 0x8000  # -128.0: the value of a masked attention score


def zeros(r, c):
    return [[0] * c for _ in range(r)]


def add(a, b):
    """Elementwise wrapping add; b may be a single row, added to every row."""
    if len(b) == 1 and len(a) != 1:
        return [[(x + y) & M16 for x, y in zip(row, b[0])] for row in a]
    return [[(x + y) & M16 for x, y in zip(ra, rb)] for ra, rb in zip(a, b)]


def scale(a, s):
    return [[R.fmul(x, s) for x in row] for row in a]


def transpose(a):
    return [list(col) for col in zip(*a)]


def matmul(a, b):
    """Q16.16 sums of exact products, rounded once (what the MXU computes)."""
    bt = transpose(b)
    return [[R.round32to16(sum(R.smul16(x, y) for x, y in zip(row, col)) & M32) for col in bt] for row in a]


def sat_sub(x, m):
    """x - m on Q8.8 words, saturating to the Q8.8 range."""
    d = R.signed(x) - R.signed(m)
    return R.unsigned(max(-32768, min(32767, d)))


def softmax_row(row):
    m = max(row, key=R.signed)
    e = [R.exp_q(sat_sub(x, m)) for x in row]
    s = sum(e) & M16
    r = R.recip_q(s)
    return [R.fmul(x, r) for x in e]


def softmax(a):
    return [softmax_row(row) for row in a]


def argmax_row(row):
    best = 0
    for j, x in enumerate(row):
        if R.signed(x) > R.signed(row[best]):
            best = j
    return best


def rmsnorm_row(row, g):
    n = len(row)
    k = n.bit_length() - 1
    if 1 << k != n:
        raise ValueError("rmsnorm needs a row length that is a power of two")
    acc = sum(R.smul16(x, x) for x in row) & M32
    ms = R.round32to16(R.unsigned(R.signed(acc, 32) >> k, 32))
    r = R.rsqrt_q(min(R.signed(ms) + 1, 32767) & M16)
    return [R.fmul(R.fmul(x, r), gj) for x, gj in zip(row, g)]


def rmsnorm(a, g):
    return [rmsnorm_row(row, g[0]) for row in a]


def relu(a):
    return [[R.relu(x) for x in row] for row in a]
