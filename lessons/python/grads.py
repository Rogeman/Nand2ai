"""nand2AI lesson 11.2: the backward pass, by hand.

No autograd libraries: work out every derivative yourself, using model.py's
forward pass as the plan.
"""
import numpy as np

from model import EPS, SHAPES  # noqa: F401


def loss_and_grads(params, tokens):
    """tokens is one whole word: [0, t1, ..., tk, 0]. The model reads tokens[:-1] and
    predicts tokens[1:]. Returns (loss, grads): the mean cross entropy over the k + 1
    predictions, and a dict with d loss / d p for every parameter p, same names and shapes."""
    raise NotImplementedError("TODO lesson 11.2")
