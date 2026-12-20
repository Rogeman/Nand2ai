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
