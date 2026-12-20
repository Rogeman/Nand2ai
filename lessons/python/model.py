"""nand2AI lesson 11.1: the model in NumPy.

The same architecture as your Jack Model (module 10), in floating point.
params is a dict of NumPy float arrays with these names and shapes:

    tok (32, 16)  pos (16, 16)  g1 (1, 16)
    wq, wk, wv, wo (16, 16)     g2 (1, 16)
    w1 (16, 64)   b1 (1, 64)    w2 (64, 16)  b2 (1, 16)  gf (1, 16)
"""
import numpy as np

V, D, N, H = 32, 16, 16, 64
SHAPES = {"tok": (V, D), "pos": (N, D), "g1": (1, D), "wq": (D, D), "wk": (D, D), "wv": (D, D),
          "wo": (D, D), "g2": (1, D), "w1": (D, H), "b1": (1, H), "w2": (H, D), "b2": (1, D), "gf": (1, D)}
EPS = 1 / 256


def rms(x, g):
    """RMSNorm of every row of x: x / sqrt(mean(x**2) + EPS) * g."""
    raise NotImplementedError("TODO lesson 11.1")


def forward(params, tokens):
    """The n x 32 logits for a list of n tokens (1 <= n <= 16)."""
    raise NotImplementedError("TODO lesson 11.1")
