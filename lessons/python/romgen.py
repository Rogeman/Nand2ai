"""nand2AI lesson 11.5: burning the ROM.

Run it with  python3 romgen.py  from this folder. It must write weights.rom
next to this file: one word per line as 16 binary digits, like a .hack file.
"""
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def rom_words(q):
    """The 3968 ROM words, as a list of ints, for a dict of quantized parameters
    (quantize()'s result), in the layout Model.jack reads (lesson 10.4)."""
    raise NotImplementedError("TODO lesson 11.5")


if __name__ == "__main__":
    raise NotImplementedError("TODO lesson 11.5: load weights.npz, quantize, write weights.rom")
