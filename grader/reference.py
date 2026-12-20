"""The nand2AI reference model: bit-exact Q8.8 arithmetic.

Every function works on unsigned bit patterns (what the hardware sees) and
returns unsigned bit patterns. Helpers convert to and from real numbers.

Q8.8: a 16-bit two's complement word whose value is (signed integer) / 256.
"""

from __future__ import annotations

M16 = 0xFFFF
M32 = 0xFFFFFFFF
Q_MAX = 0x7FFF   # +127.99609375
Q_MIN = 0x8000   # -128.0


def signed(v: int, bits: int = 16) -> int:
    """Read an unsigned bit pattern as a two's complement number."""
    v &= (1 << bits) - 1
    return v - (1 << bits) if v >> (bits - 1) else v


def unsigned(v: int, bits: int = 16) -> int:
    """Store a (possibly negative) integer as an unsigned bit pattern."""
    return v & ((1 << bits) - 1)


def to_q88(x: float) -> int:
    """Encode a real number as a Q8.8 word: round to nearest, saturate."""
    n = round(x * 256)
    n = max(-32768, min(32767, n))
    return unsigned(n)


def from_q88(w: int) -> float:
    """Decode a Q8.8 word to a real number (exact)."""
    return signed(w) / 256


def smul16(a: int, b: int) -> int:
    """Signed 16 x 16 -> 32-bit product, as a 32-bit pattern."""
    return unsigned(signed(a) * signed(b), 32)


def sat32to16(v: int) -> int:
    """Q16.16 (32-bit pattern) -> Q8.8: keep bits 8..23, clamp if it doesn't fit.

    It fits exactly when bits 23..31 are all equal (all 0 or all 1).
    Keeping bits 8..23 is an arithmetic shift right by 8, i.e. rounding down.
    """
    s = signed(v, 32)
    q = s >> 8
    if q > 32767:
        return Q_MAX
    if q < -32768:
        return Q_MIN
    return unsigned(q)


def fmul(a: int, b: int) -> int:
    """Q8.8 x Q8.8 -> Q8.8, rounding down, saturating."""
    return sat32to16(smul16(a, b))


# --------------------------------------------------------------------------
# Module 2: ReLU and rounding
# --------------------------------------------------------------------------


def relu(a: int) -> int:
    """ReLU on a Q8.8 word: negative values become 0."""
    return 0 if a & 0x8000 else a & M16


def round32to16(v: int) -> int:
    """Q16.16 (32-bit pattern) -> Q8.8, round half up (floor(x + 1/2)), saturate.

    Computed on the exact value, so the largest positive inputs saturate
    instead of wrapping when 128 is added.
    """
    q = (signed(v, 32) + 128) >> 8
    if q > 32767:
        return Q_MAX
    if q < -32768:
        return Q_MIN
    return unsigned(q)


def q16_from_q8(a: int) -> int:
    """Q8.8 word -> Q16.16 32-bit pattern (sign-extend, shift left 8)."""
    return unsigned(signed(a) << 8, 32)


def add32(a: int, b: int) -> int:
    return (a + b) & M32


def add16(a: int, b: int) -> int:
    return (a + b) & M16


# --------------------------------------------------------------------------
# Module 3: lookup tables and the LFSR
# --------------------------------------------------------------------------

import math as _math


def exp_table() -> list[int]:
    """ExpROM: entry i is e^x at x = (i - 256) / 32, rounded to Q8.8."""
    return [round(256 * _math.exp((i - 256) / 32)) for i in range(256)]


def recip_table() -> list[int]:
    """RecipROM: entry i is 32768 / (1 + i/256), rounded (as an unsigned word)."""
    return [round(32768 / (1 + i / 256)) for i in range(256)]


def rsqrt_table() -> list[int]:
    """RSqrtROM: entry i is 32768 / sqrt(i / 128), rounded, for i >= 64; 0 below."""
    return [round(32768 / _math.sqrt(i / 128)) if i >= 64 else 0 for i in range(256)]


EXP_T = exp_table()
RECIP_T = recip_table()
RSQRT_T = rsqrt_table()


def exp_q(a: int) -> int:
    """e^x for a Q8.8 word: 1.0 for x >= 0, 0 for x < -8, else ExpROM[bits 3..10]."""
    s = signed(a)
    if s >= 0:
        return 256
    if s < -2048:
        return 0
    return EXP_T[(a >> 3) & 0xFF]


def recip_q(a: int) -> int:
    """1/x for a Q8.8 word, defined for 1 <= x < 128; 0x7FFF for x < 1.

    Normalise: shift left by s (0..6) until bit 14 is 1, look up bits 6..13,
    then shift the table entry right by 13 - s.
    """
    w = signed(a)
    if w < 256:
        return Q_MAX
    s = 0
    m = w
    while not (m & 0x4000):
        m <<= 1
        s += 1
    idx = (m >> 6) & 0xFF
    return RECIP_T[idx] >> (13 - s)


def rsqrt_q(a: int) -> int:
    """1/sqrt(x) for a Q8.8 word, defined for x > 0; 0x7FFF for x <= 0.

    Normalise by pairs of bits: shift left by 2s (s = 0..7) until bit 14 or
    bit 13 is 1, look up bits 7..14, then shift the entry right by 10 - s.
    """
    w = signed(a)
    if w <= 0:
        return Q_MAX
    s = 0
    m = w
    while not (m & 0x6000):
        m <<= 2
        s += 1
    idx = (m >> 7) & 0xFF
    return RSQRT_T[idx] >> (10 - s)


def lfsr_next(v: int) -> int:
    """One step of the 16-bit Fibonacci LFSR with taps 16, 14, 13, 11."""
    bit = (v ^ (v >> 2) ^ (v >> 3) ^ (v >> 5)) & 1
    return (v >> 1) | (bit << 15)
