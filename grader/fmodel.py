"""Floating-point reference of the Part III model (module 11), in NumPy.

The same architecture as qmodel, in float64:

    rms(x, g) = x / sqrt(mean(x^2) + 1/256) * g
    x = tok[tokens] + pos[:n]
    h = x + softmax(mask(q k^T / 4)) v wo,  with q, k, v = rms(x, g1) wq, wk, wv
    h = h + relu(rms(h, g2) w1 + b1) w2 + b2
    logits = rms(h, gf) tok^T

A word w is the sequence [0] + tokens(w) + [0]; its loss is the mean cross
entropy of predicting each token after the first from the ones before it.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from . import qmodel as M

EPS = 1 / 256
DATA = Path(__file__).resolve().parent.parent / "data"
NAMES = list(M.LAYOUT)


def shapes():
    return {k: (r, c) for k, (_, r, c) in M.LAYOUT.items()}


def random_params(rng: np.random.Generator, scale=0.3):
    P = {k: rng.normal(0, scale, s) for k, s in shapes().items()}
    for g in ("g1", "g2", "gf"):
        P[g] = 1 + rng.normal(0, 0.1, (1, M.D))
    return P


def rms(x, g):
    return x / np.sqrt((x * x).mean(-1, keepdims=True) + EPS) * g


def forward(P, tokens):
    tokens = list(tokens)
    n = len(tokens)
    x = P["tok"][tokens] + P["pos"][:n]
    a = rms(x, P["g1"])
    q, k, v = a @ P["wq"], a @ P["wk"], a @ P["wv"]
    s = q @ k.T / 4
    s = np.where(np.tril(np.ones((n, n), bool)), s, -np.inf)
    p = np.exp(s - s.max(-1, keepdims=True))
    p /= p.sum(-1, keepdims=True)
    h = x + p @ v @ P["wo"]
    f = np.maximum(rms(h, P["g2"]) @ P["w1"] + P["b1"], 0) @ P["w2"] + P["b2"]
    h = h + f
    return rms(h, P["gf"]) @ P["tok"].T


def encode(word: str) -> list[int]:
    return [0] + [M.token(ord(c)) for c in word] + [0]


def seq_loss(logits, targets):
    z = logits - logits.max(-1, keepdims=True)
    lp = z - np.log(np.exp(z).sum(-1, keepdims=True))
    return -lp[np.arange(len(targets)), targets]


def loss(P, tokens):
    """Mean cross entropy of one sequence (with its start and end tokens)."""
    return float(seq_loss(forward(P, tokens[:-1]), tokens[1:]).mean())


def words(name="valid"):
    return [w for w in (DATA / f"names-{name}.txt").read_text().split() if w]


def dataset_loss(logits_fn, ws):
    """Mean cross entropy per predicted token over a word list; logits_fn(tokens) gives n x V floats."""
    total, count = 0.0, 0
    for w in ws:
        t = encode(w)
        ls = seq_loss(np.asarray(logits_fn(t[:-1]), float), t[1:])
        total += ls.sum()
        count += len(ls)
    return total / count


def quantized_logits_fn(rom):
    """Logits of the bit-exact Q8.8 model for a list of ROM words, as floats."""
    from . import reference as R
    P = M.unpack(rom)

    def fn(tokens):
        return [[R.signed(v) / 256 for v in row] for row in M.forward(P, tokens)]
    return fn


def load_npz(path):
    with np.load(path) as z:
        return {k: np.asarray(z[k], float) for k in z.files}


def check_params(P):
    """An error message if P doesn't have exactly the model's tensors and shapes, else None."""
    want = shapes()
    missing = [k for k in want if k not in P]
    if missing:
        return "missing parameter(s): " + ", ".join(missing)
    for k, s in want.items():
        if tuple(np.shape(P[k])) != s:
            return f"{k} has shape {tuple(np.shape(P[k]))}, expected {s}"
    return None
