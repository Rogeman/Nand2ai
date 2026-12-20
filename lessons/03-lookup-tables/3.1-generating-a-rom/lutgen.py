"""nand2AI lessons 3.1 to 3.3: a ROM generator.

    python3 lutgen.py

writes SquareLUT.hdl into this folder, and (once you've written their tables)
ExpROM.hdl into ../3.2-exponential and RecipROM.hdl and RSqrtROM.hdl into
../3.3-division-and-roots.

The grader imports this file and calls rom_hdl() with hidden tables, so keep
the function's name and signature.
"""

from __future__ import annotations

import math  # you'll need it for the tables in lessons 3.2 and 3.3
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rom_hdl(name: str, values: list[int]) -> str:
    """Return the HDL text of a ROM chip.

    The chip is called `name`, has IN address[n] and OUT out[16], where
    len(values) == 2**n (2 to 256 entries), and out = values[address].
    Values are 16-bit unsigned words, 0 to 65535. Use only nand2tetris chips.
    """
    raise NotImplementedError("lesson 3.1: write rom_hdl")


def square_table() -> list[int]:
    """Lesson 3.1: entry i is i * i, 16 entries."""
    return [i * i for i in range(16)]


def exp_table() -> list[int]:
    """Lesson 3.2: entry i is round(256 * e^((i - 256) / 32)), 256 entries."""
    raise NotImplementedError("lesson 3.2")


def recip_table() -> list[int]:
    """Lesson 3.3: entry i is round(32768 / (1 + i / 256)), 256 entries."""
    raise NotImplementedError("lesson 3.3")


def rsqrt_table() -> list[int]:
    """Lesson 3.3: entry i is round(32768 / sqrt(i / 128)) for i >= 64, else 0."""
    raise NotImplementedError("lesson 3.3")


OUTPUTS = [
    ("SquareLUT", square_table, HERE),
    ("ExpROM", exp_table, HERE.parent / "3.2-exponential"),
    ("RecipROM", recip_table, HERE.parent / "3.3-division-and-roots"),
    ("RSqrtROM", rsqrt_table, HERE.parent / "3.3-division-and-roots"),
]


def main():
    for name, table, folder in OUTPUTS:
        try:
            values = table()
            text = rom_hdl(name, values)
        except NotImplementedError as e:
            print(f"skipped {name}: {e}")
            continue
        (folder / f"{name}.hdl").write_text(text)
        print(f"wrote {folder.name}/{name}.hdl")


if __name__ == "__main__":
    main()
