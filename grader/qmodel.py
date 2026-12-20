"""Bit-exact Q8.8 reference of the Part III model (modules 9, 10 and 12).

Everything works on lists of rows of 16-bit words, like qops. The model:

    x = tok[tokens] + pos[0..n)                         (9.1)
    h = x + Attention(RMSNorm(x, g1))                   (9.4, 10.1, 10.3)
    h = h + FeedForward(RMSNorm(h, g2))                 (10.2, 10.3)
    logits = RMSNorm(h, gf) x tok^T                     (10.4)

One causal attention head of width D = 16, a context of N = 16 positions and
a vocabulary of V = 32 tokens (30 used).
"""

from __future__ import annotations

from . import qops as Q
from . import reference as R

M16 = 0xFFFF
D, N, V, H = 16, 16, 32, 64
QUARTER = 64           # 0.25 in Q8.8: 1/sqrt(D)
MASKED = Q.NEG_INF     # 0x8000, the value of a masked score

# ---------------------------------------------------------------- vocabulary (9.1)

CHARS = ".abcdefghijklmnopqrstuvwxyz -'"


def token(c: int) -> int:
    """Token of a character code: '.' 0, a-z 1-26 (A-Z too), space 27, '-' 28, apostrophe 29, else 0."""
    if 97 <= c <= 122:
        return c - 96
    if 65 <= c <= 90:
        return c - 64
    return {32: 27, 45: 28, 39: 29}.get(c, 0)


def char(t: int) -> int:
    """Character code of a token; tokens 30 and 31 (unused) print as '?'."""
    return ord(CHARS[t]) if 0 <= t < len(CHARS) else 63


# ---------------------------------------------------------------- embedding (9.1)

def embed(tokens, tok, pos):
    return [[(a + b) & M16 for a, b in zip(tok[t], pos[i])] for i, t in enumerate(tokens)]


# ---------------------------------------------------------------- attention (9.2-9.5)

def qkv(x, wq, wk, wv):
    return Q.matmul(x, wq), Q.matmul(x, wk), Q.matmul(x, wv)


def scores(q, k):
    s = Q.scale(Q.matmul(q, Q.transpose(k)), QUARTER)
    return [[v if j <= i else MASKED for j, v in enumerate(row)] for i, row in enumerate(s)]


def causal_softmax(s):
    """Row i is the softmax of its first i + 1 entries; the masked ones are exactly 0."""
    return [Q.softmax_row(row[:i + 1]) + [0] * (len(row) - i - 1) for i, row in enumerate(s)]


def attention(x, wq, wk, wv, wo):
    q, k, v = qkv(x, wq, wk, wv)
    p = causal_softmax(scores(q, k))
    return Q.matmul(Q.matmul(p, v), wo)


def attention_step(xrow, kc, vc, wq, wk, wv, wo):
    """One position: appends this row's key and value to the caches (lists of rows)."""
    q, k, v = qkv([xrow], wq, wk, wv)
    kc.append(k[0])
    vc.append(v[0])
    s = Q.scale(Q.matmul(q, Q.transpose(kc)), QUARTER)
    p = [Q.softmax_row(s[0])]
    return Q.matmul(Q.matmul(p, vc), wo)[0]


# ---------------------------------------------------------------- block (10.1-10.3)

def feedforward(x, w1, b1, w2, b2):
    return Q.add(Q.matmul(Q.relu(Q.add(Q.matmul(x, w1), b1)), w2), b2)


def block(x, P):
    a = attention(Q.rmsnorm(x, P["g1"]), P["wq"], P["wk"], P["wv"], P["wo"])
    h = Q.add(x, a)
    f = feedforward(Q.rmsnorm(h, P["g2"]), P["w1"], P["b1"], P["w2"], P["b2"])
    return Q.add(h, f)


# ---------------------------------------------------------------- the weight ROM (10.4)

# name: (address, rows, cols)
LAYOUT = {
    "tok": (0, V, D), "pos": (512, N, D), "g1": (768, 1, D),
    "wq": (784, D, D), "wk": (1040, D, D), "wv": (1296, D, D), "wo": (1552, D, D),
    "g2": (1808, 1, D), "w1": (1824, D, H), "b1": (2848, 1, H),
    "w2": (2912, H, D), "b2": (3936, 1, D), "gf": (3952, 1, D),
}
ROM_WORDS = 3968


def unpack(rom):
    """The parameter dict from a list of ROM words."""
    out = {}
    for name, (a, r, c) in LAYOUT.items():
        out[name] = [[(rom[a + i * c + j] if a + i * c + j < len(rom) else 0) & M16 for j in range(c)]
                     for i in range(r)]
    return out


def pack(P):
    rom = [0] * ROM_WORDS
    for name, (a, r, c) in LAYOUT.items():
        for i in range(r):
            for j in range(c):
                rom[a + i * c + j] = P[name][i][j] & M16
    return rom


def forward(P, tokens):
    x = embed(tokens, P["tok"], P["pos"])
    h = block(x, P)
    return Q.matmul(Q.rmsnorm(h, P["gf"]), Q.transpose(P["tok"]))


class Stepper:
    """The model one token at a time, with a KV cache (10.4 Model.step)."""

    def __init__(self, P):
        self.P = P
        self.reset()

    def reset(self):
        self.kc, self.vc, self.t = [], [], 0

    def step(self, t):
        P = self.P
        x = [(a + b) & M16 for a, b in zip(P["tok"][t], P["pos"][self.t])]
        a = attention_step(Q.rmsnorm([x], P["g1"])[0], self.kc, self.vc, P["wq"], P["wk"], P["wv"], P["wo"])
        h = [(p + q) & M16 for p, q in zip(x, a)]
        f = feedforward(Q.rmsnorm([h], P["g2"]), P["w1"], P["b1"], P["w2"], P["b2"])[0]
        h = [(p + q) & M16 for p, q in zip(h, f)]
        self.t += 1
        return Q.matmul(Q.rmsnorm([h], P["gf"]), Q.transpose(P["tok"]))[0]


# ---------------------------------------------------------------- decoding (12.1-12.3)

def sample(logits, inv_temp, u):
    """Token drawn from logits: softmax(logits * invT), then the first i whose running
    sum exceeds u (0..255); if none does (rounding), the argmax."""
    p = Q.softmax_row([R.fmul(x, inv_temp) for x in logits])
    c = 0
    for i, x in enumerate(p):
        c = (c + x) & M16
        if u < R.signed(c):
            return i
    return Q.argmax_row(p)


def complete(P, prompt):
    """Greedy completion (12.1): feed '.' and the prompt tokens, then append the argmax
    token until '.' or the context is full. Returns the generated tokens (the final '.' too)."""
    st = Stepper(P)
    seq = [0] + list(prompt)
    out = []
    logits = None
    for t in seq:
        logits = st.step(t)
    while True:
        t = Q.argmax_row(logits)
        out.append(t)
        if t == 0 or st.t == N:
            return out
        logits = st.step(t)


def words(P, count, inv_temp, seed):
    """Sampled text (12.2, 12.3): `count` words, each started from '.', sampled with the
    LFSR seeded with `seed` (u = rand & 255 per token). Returns the character codes; every
    word ends with '.', also one cut off by the full context."""
    st = Stepper(P)
    rng = seed
    out = []
    for _ in range(count):
        st.reset()
        t = 0
        while True:
            logits = st.step(t)
            u = rng & 255
            rng = R.lfsr_next(rng)
            t = sample(logits, inv_temp, u)
            if t == 0:
                break
            out.append(char(t))
            if st.t == N:
                break
        out.append(char(0))
    return out
