"""Reference builtins for modules 9, 10 and 12 (the model in Jack).

Shared objects keep the field layouts the lessons fix:

    Attention    wq, wk, wv, wo, q, k, v, kc, vc, t
    FeedForward  w1, b1, w2, b2
    Block        g1, att, g2, ff
    Model        tok, pos, block, gf, tokT

kc and vc are N x D tensors allocated by Attention.new; t is the number of
cached positions.
"""

from __future__ import annotations

from . import qmodel as M
from . import qops as Q
from . import reference as R
from .jackref import _t_dispose, t_new, t_read

S = R.signed


def _err(msg):
    from .vm import VMError
    raise VMError(msg)


def _rows(vm, t):
    return t_read(vm, t)


# ---------------------------------------------------------------- Embed (9.1)

def _embed_forward(vm, tokens, n, tok, pos):
    m = vm.mem
    T, P = _rows(vm, tok), _rows(vm, pos)
    ids = [S(m[tokens + i]) for i in range(S(n))]
    if any(not 0 <= t < len(T) for t in ids) or S(n) > len(P):
        _err("Embed.forward: token or position out of range")
    return t_new(vm, M.embed(ids, T, P))


# ---------------------------------------------------------------- Attention (9.2-9.5)

WQ, WK, WV, WO, FQ, FK, FV, KC, VC, FT = range(10)


def att_new(vm, wq, wk, wv, wo):
    m = vm.mem
    a = vm.alloc(10)
    d = m[wq + 1]
    m[a:a + 10] = [wq, wk, wv, wo, 0, 0, 0, t_new(vm, M.N, d), t_new(vm, M.N, d), 0]
    return a


def att_qkv(vm, a, x):
    m = vm.mem
    q, k, v = M.qkv(_rows(vm, x), _rows(vm, m[a + WQ]), _rows(vm, m[a + WK]), _rows(vm, m[a + WV]))
    for f, t in ((FQ, q), (FK, k), (FV, v)):
        if m[a + f]:
            _t_dispose(vm, m[a + f])
        m[a + f] = t_new(vm, t)
    return 0


def att_scores(vm, a):
    m = vm.mem
    return t_new(vm, M.scores(_rows(vm, m[a + FQ]), _rows(vm, m[a + FK])))


def att_forward(vm, a, x):
    m = vm.mem
    att_qkv(vm, a, x)
    p = M.causal_softmax(M.scores(_rows(vm, m[a + FQ]), _rows(vm, m[a + FK])))
    return t_new(vm, Q.matmul(Q.matmul(p, _rows(vm, m[a + FV])), _rows(vm, m[a + WO])))


def att_reset(vm, a):
    vm.mem[a + FT] = 0
    return 0


def att_step(vm, a, x):
    m = vm.mem
    t = S(m[a + FT])
    kct, vct = m[a + KC], m[a + VC]
    if t >= m[kct]:
        _err(f"Attention.step: the cache is full ({t} positions)")
    kc, vc = _rows(vm, kct)[:t], _rows(vm, vct)[:t]
    out = M.attention_step(_rows(vm, x)[0], kc, vc, *(_rows(vm, m[a + f]) for f in (WQ, WK, WV, WO)))
    d = m[kct + 1]
    m[m[kct + 2] + t * d: m[kct + 2] + t * d + d] = kc[t]
    m[m[vct + 2] + t * d: m[vct + 2] + t * d + d] = vc[t]
    m[a + FT] = t + 1
    return t_new(vm, [out])


def module9_builtins():
    return {
        "Embed.token": lambda vm, c: M.token(S(c)),
        "Embed.char": lambda vm, t: M.char(S(t)),
        "Embed.forward": _embed_forward,
        "Attention.new": att_new,
        "Attention.qkv": att_qkv,
        "Attention.q": lambda vm, a: vm.mem[a + FQ],
        "Attention.k": lambda vm, a: vm.mem[a + FK],
        "Attention.v": lambda vm, a: vm.mem[a + FV],
        "Attention.scores": att_scores,
        "Attention.forward": att_forward,
        "Attention.reset": att_reset,
        "Attention.step": att_step,
    }


def more_builtins():
    out = {}
    out.update(module9_builtins())
    return out
