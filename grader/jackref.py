"""Reference versions of the course's Jack classes, as VM-emulator builtins.

They work on the same objects as the student's code, so the course fixes the
field layout of the classes that several lessons share:

    Tensor     fields: rows, cols, data   (data: an Array of rows*cols words, row by row)
    Value      fields: data, grad, a, b, op, mark
    Attention  fields: wq, wk, wv, wo, q, k, v, kc, vc, t  (and the rest in jackref3)

The grader uses these to compute expected results, and in place of a
student's earlier function when that function is unfinished or broken.
"""

from __future__ import annotations

from fractions import Fraction
import math

from . import qops as Q
from . import reference as R

M16 = 0xFFFF


# ---------------------------------------------------------------- helpers

def t_read(vm, t):
    m = vm.mem
    r, c, d = m[t], m[t + 1], m[t + 2]
    return [m[d + i * c: d + i * c + c] for i in range(r)]


def t_new(vm, rows, cols=None):
    """Allocate a tensor; rows is a list of rows (or an int row count with cols)."""
    if isinstance(rows, int):
        r, c, vals = rows, cols, None
    else:
        r, c, vals = len(rows), len(rows[0]) if rows else 0, rows
    t = vm.alloc(3)
    d = vm.alloc(max(r * c, 1))
    m = vm.mem
    m[t], m[t + 1], m[t + 2] = r, c, d
    if vals:
        for i, row in enumerate(vals):
            m[d + i * c: d + i * c + c] = [v & M16 for v in row]
    return t


def _shape_err(vm, what):
    from .vm import VMError
    raise VMError(what)


# ---------------------------------------------------------------- Fixed (7.2)

def fixed_from_int(i):
    return R.unsigned(max(-32768, min(32767, R.signed(i) * 256)))


def fixed_to_int(x):
    return R.unsigned(R.signed(x) >> 8)


def fixed_from_ratio(n, d):
    n, d = R.signed(n), R.signed(d)
    q = math.floor(Fraction(n * 256, d) + Fraction(1, 2))
    return R.unsigned(max(-32768, min(32767, q)))


def fixed_str(x):
    v = R.signed(x)
    a = abs(v)
    return ("-" if v < 0 else "") + f"{a >> 8}.{(a & 255) * 100 // 256:02d}"


def _fixed_print(vm, x):
    vm.text.append(fixed_str(x))
    return 0


# ---------------------------------------------------------------- Tensor (7.3-7.6)

def _t_new(vm, r, c):
    r, c = R.signed(r), R.signed(c)
    if r <= 0 or c <= 0:
        _shape_err(vm, f"Tensor.new({r}, {c}): sizes must be positive")
    return t_new(vm, r, c)


def _t_dispose(vm, t):
    vm.dealloc(vm.mem[t + 2])
    vm.dealloc(t)
    return 0


def _t_get(vm, t, i, j):
    m = vm.mem
    return m[m[t + 2] + R.signed(i) * m[t + 1] + R.signed(j)]


def _t_set(vm, t, i, j, v):
    m = vm.mem
    m[m[t + 2] + R.signed(i) * m[t + 1] + R.signed(j)] = v
    return 0


def _t_add(vm, a, b):
    A, B = t_read(vm, a), t_read(vm, b)
    if len(A[0]) != len(B[0]) or (len(B) != len(A) and len(B) != 1):
        _shape_err(vm, "Tensor.add: shapes don't match")
    return t_new(vm, Q.add(A, B))


def _t_matmul(vm, a, b):
    A, B = t_read(vm, a), t_read(vm, b)
    if len(A[0]) != len(B):
        _shape_err(vm, f"Tensor.matmul: {len(A)}x{len(A[0])} times {len(B)}x{len(B[0])}")
    return t_new(vm, Q.matmul(A, B))


def tensor_builtins():
    return {
        "Tensor.new": _t_new,
        "Tensor.dispose": _t_dispose,
        "Tensor.rows": lambda vm, t: vm.mem[t],
        "Tensor.cols": lambda vm, t: vm.mem[t + 1],
        "Tensor.get": _t_get,
        "Tensor.set": _t_set,
        "Tensor.add": _t_add,
        "Tensor.scale": lambda vm, a, s: t_new(vm, Q.scale(t_read(vm, a), s)),
        "Tensor.transpose": lambda vm, a: t_new(vm, Q.transpose(t_read(vm, a))),
        "Tensor.matmul": _t_matmul,
        "Tensor.softmax": lambda vm, a: t_new(vm, Q.softmax(t_read(vm, a))),
        "Tensor.argmax": lambda vm, a, i: Q.argmax_row(t_read(vm, a)[R.signed(i)]),
    }


def fixed_builtins():
    return {
        "Fixed.fromInt": lambda vm, i: fixed_from_int(i),
        "Fixed.toInt": lambda vm, x: fixed_to_int(x),
        "Fixed.fromRatio": lambda vm, n, d: fixed_from_ratio(n, d),
        "Fixed.print": _fixed_print,
    }


def all_builtins():
    out = {}
    out.update(fixed_builtins())
    out.update(tensor_builtins())
    from .jackref2 import more_builtins
    out.update(more_builtins())
    from .jackref3 import more_builtins as model_builtins
    out.update(model_builtins())
    return out
