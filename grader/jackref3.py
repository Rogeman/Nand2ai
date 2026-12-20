"""Reference builtins for modules 9, 10 and 12 (the model in Jack).

Shared objects keep the field layouts the lessons fix:

    Attention    wq, wk, wv, wo, q, k, v, kc, vc, t
    FeedForward  w1, b1, w2, b2
    Block        g1, att, g2, ff
    Model        tok, pos, block, gf, tokT, t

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


# ---------------------------------------------------------------- module 10

def _rms(vm, x, g):
    X, G = _rows(vm, x), _rows(vm, g)
    n = len(X[0])
    if n & (n - 1) or len(G[0]) != n:
        _err("RMSNorm.apply: the row length must be a power of two and match g")
    return t_new(vm, Q.rmsnorm(X, G))


def ff_new(vm, w1, b1, w2, b2):
    a = vm.alloc(4)
    vm.mem[a:a + 4] = [w1, b1, w2, b2]
    return a


def ff_forward(vm, f, x):
    m = vm.mem
    return t_new(vm, M.feedforward(_rows(vm, x), *(_rows(vm, m[f + i]) for i in range(4))))


def blk_new(vm, g1, att, g2, ff):
    a = vm.alloc(4)
    vm.mem[a:a + 4] = [g1, att, g2, ff]
    return a


def _blk_rest(vm, b, x, a):
    """x + a, then + FeedForward(RMSNorm(.., g2)); x and a are lists of rows."""
    m = vm.mem
    h = Q.add(x, a)
    f = m[b + 3]
    return t_new(vm, Q.add(h, M.feedforward(Q.rmsnorm(h, _rows(vm, m[b + 2])),
                                              *(_rows(vm, m[f + i]) for i in range(4)))))


def blk_forward(vm, b, x):
    m = vm.mem
    X = _rows(vm, x)
    n = t_new(vm, Q.rmsnorm(X, _rows(vm, m[b])))
    at = att_forward(vm, m[b + 1], n)
    A = _rows(vm, at)
    _t_dispose(vm, at)
    _t_dispose(vm, n)
    return _blk_rest(vm, b, X, A)


def blk_step(vm, b, x):
    m = vm.mem
    X = _rows(vm, x)
    n = t_new(vm, Q.rmsnorm(X, _rows(vm, m[b])))
    at = att_step(vm, m[b + 1], n)
    A = _rows(vm, at)
    _t_dispose(vm, at)
    _t_dispose(vm, n)
    return _blk_rest(vm, b, X, A)


MTOK, MPOS, MBLK, MGF, MTOKT, MT = range(6)


def _rom_tensor(vm, name):
    a, r, c = M.LAYOUT[name]
    w = vm.weights
    return t_new(vm, [[(w[a + i * c + j] if a + i * c + j < len(w) else 0) for j in range(c)] for i in range(r)])


def model_new(vm):
    T = {k: _rom_tensor(vm, k) for k in M.LAYOUT}
    att = att_new(vm, T["wq"], T["wk"], T["wv"], T["wo"])
    ff = ff_new(vm, T["w1"], T["b1"], T["w2"], T["b2"])
    blk = blk_new(vm, T["g1"], att, T["g2"], ff)
    a = vm.alloc(6)
    vm.mem[a:a + 6] = [T["tok"], T["pos"], blk, T["gf"], t_new(vm, Q.transpose(_rows(vm, T["tok"]))), 0]
    return a


def _logits(vm, md, h):
    m = vm.mem
    H = _rows(vm, h)
    _t_dispose(vm, h)
    return t_new(vm, Q.matmul(Q.rmsnorm(H, _rows(vm, m[md + MGF])), _rows(vm, m[md + MTOKT])))


def model_forward(vm, md, tokens, n):
    m = vm.mem
    x = _embed_forward(vm, tokens, n, m[md + MTOK], m[md + MPOS])
    h = blk_forward(vm, m[md + MBLK], x)
    _t_dispose(vm, x)
    return _logits(vm, md, h)


def model_reset(vm, md):
    m = vm.mem
    m[md + MT] = 0
    att_reset(vm, m[m[md + MBLK] + 1])
    return 0


def model_step(vm, md, tok):
    m = vm.mem
    t = S(m[md + MT])
    T, P = _rows(vm, m[md + MTOK]), _rows(vm, m[md + MPOS])
    if t >= len(P) or not 0 <= S(tok) < len(T):
        _err(f"Model.step: position {t} or token {S(tok)} out of range")
    x = t_new(vm, M.embed([S(tok)], T, P[t:t + 1]))
    h = blk_step(vm, m[md + MBLK], x)
    _t_dispose(vm, x)
    m[md + MT] = t + 1
    return _logits(vm, md, h)


def module10_builtins():
    return {
        "RMSNorm.apply": _rms,
        "FeedForward.new": ff_new,
        "FeedForward.forward": ff_forward,
        "Block.new": blk_new,
        "Block.forward": blk_forward,
        "Block.step": blk_step,
        "Block.reset": lambda vm, b: att_reset(vm, vm.mem[b + 1]),
        "Model.new": model_new,
        "Model.forward": model_forward,
        "Model.step": model_step,
        "Model.reset": model_reset,
    }


# ---------------------------------------------------------------- module 12

LOG = 24480       # Generate.words writes character k to RAM[LOG + k] ...
LOG_SIZE = 96     # ... for k < LOG_SIZE
INV_T = 256       # Generate.run samples at temperature 1.0


def _row0(vm, t):
    r = _rows(vm, t)[0]
    _t_dispose(vm, t)
    return r


def sample_pick(vm, logits, inv_t):
    u = vm.rng & 255
    vm.rng = R.lfsr_next(vm.rng)
    return M.sample(_rows(vm, logits)[0], inv_t, u)


def gen_complete(vm, md, prompt):
    from .vmos import _print_char, str_value
    model_reset(vm, md)
    logits = model_step(vm, md, 0)
    for ch in str_value(vm, prompt):
        _t_dispose(vm, logits)
        logits = model_step(vm, md, M.token(ord(ch)))
    while True:
        t = Q.argmax_row(_row0(vm, logits))
        _print_char(vm, M.char(t))
        if t == 0 or vm.mem[md + MT] >= M.N:
            return 0
        logits = model_step(vm, md, t)


def _emit(vm, c, k):
    from .vmos import _print_char
    _print_char(vm, c)
    if k < LOG_SIZE:
        vm.mem[LOG + k] = c
    return k + 1


def gen_words(vm, md, count, inv_t):
    k = 0
    for _ in range(S(count)):
        model_reset(vm, md)
        t = 0
        while True:
            lg = model_step(vm, md, t)
            t = sample_pick(vm, lg, inv_t)
            _t_dispose(vm, lg)
            if t == 0:
                break
            k = _emit(vm, M.char(t), k)
            if vm.mem[md + MT] >= M.N:
                break
        k = _emit(vm, M.char(0), k)
    return 0


def gen_run(vm, count):
    if vm.keyboard == 0:  # the VM emulator's keyboard never changes during a run
        _err("Generate.run: waiting for a key that never comes")
    vm.rng = vm.keyboard
    md = model_new(vm)
    gen_words(vm, md, count, INV_T)
    return 0


def module12_builtins():
    return {
        "Sample.pick": sample_pick,
        "Generate.complete": gen_complete,
        "Generate.words": gen_words,
        "Generate.run": gen_run,
    }


def more_builtins():
    out = {}
    out.update(module9_builtins())
    out.update(module10_builtins())
    out.update(module12_builtins())
    return out
