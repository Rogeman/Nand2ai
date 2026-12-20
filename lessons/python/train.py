"""nand2AI lesson 11.3: training.

Run it with  python3 train.py  from this folder. It must write weights.npz
(np.savez with the 13 parameter names) next to this file.
"""
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent.parent / "data"


def encode(word):
    """[0] + the tokens of the word's characters + [0]."""
    raise NotImplementedError("TODO lesson 11.3")


def train(words):
    """Trained parameters (a dict of float arrays) for a list of words."""
    raise NotImplementedError("TODO lesson 11.3")


if __name__ == "__main__":
    words = (DATA / "names-train.txt").read_text().split()
    params = train(words)
    np.savez(HERE / "weights.npz", **params)
