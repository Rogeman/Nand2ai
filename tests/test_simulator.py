"""Tests for the HDL simulator, using small chips that aren't lesson answers."""

import tempfile
import unittest
from pathlib import Path

from grader.builtins import N2T
from grader.hdl import HDLError, Library


def build(sources: dict[str, str], name: str):
    tmp = Path(tempfile.mkdtemp())
    for chip, src in sources.items():
        (tmp / f"{chip}.hdl").write_text(src)

    def resolve(n):
        p = tmp / f"{n}.hdl"
        return p if p.exists() else N2T.get(n)

    return Library(resolve).get(name)


SWAP = """
// Swap the two bytes of a word.
CHIP Swap { IN in[16]; OUT out[16];
  PARTS:
  Or16(a[0..7]=in[8..15], a[8..15]=in[0..7], b=false, out=out);
}"""

TWICE = """
CHIP Twice { IN in[16]; OUT out[16], top;
  PARTS:
  Swap(in=in, out=s);              // parts may be listed in any order
  Swap(in=s, out=out, out[15]=top);
}"""


class SimulatorTest(unittest.TestCase):
    def test_subbuses_and_constants(self):
        chip = build({"Swap": SWAP}, "Swap")
        self.assertEqual(chip.run({"in": 0x12AB})["out"], 0xAB12)

    def test_nested_chips_and_fanout(self):
        chip = build({"Swap": SWAP, "Twice": TWICE}, "Twice")
        self.assertEqual(chip.run({"in": 0x8001}), {"out": 0x8001, "top": 1})

    def assertHDLError(self, src, fragment):
        with self.assertRaises(HDLError) as cm:
            build({"Bad": src}, "Bad")
        self.assertIn(fragment, str(cm.exception))

    def test_errors(self):
        self.assertHDLError("CHIP Bad { IN a; OUT out; PARTS: Nope(a=a, out=out); }", "unknown chip")
        self.assertHDLError("CHIP Bad { IN a[16]; OUT out; PARTS: Not(in=a, out=out); }", "width mismatch")
        self.assertHDLError("CHIP Bad { IN a; OUT out; PARTS: Not(in=x, out=out); }", "no part output creates it")
        self.assertHDLError("CHIP Bad { IN a; OUT out; PARTS: Not(in=out, out=out); }", "can't be read")
        self.assertHDLError("CHIP Bad { IN a; OUT out; PARTS: And(a=a, b=y, out=x); Not(in=x, out=y, out=out); }",
                            "combinational loop")
        self.assertHDLError("CHIP Bad { IN a[16]; OUT out[8]; PARTS: Not16(in=a, out=x); Or8Way(in=x[0..7], out=out); }",
                            "can't be subscripted")
        self.assertHDLError("CHIP Bad { IN a[32]; OUT out; PARTS: }", "widths must be 1 to 16")
        self.assertHDLError("CHIP Bad { IN a; OUT out; PARTS: Not(in=a out=out); }", "expected ',' or ')'")


COUNTER = """
// Counts clocks: out = number of clocks so far (feedback through a Register).
CHIP Counter { IN en; OUT out[16];
  PARTS:
  Inc16(in=r, out=n);
  Register(in=n, load=en, out=r, out=out);
}"""

# out of A depends on its input only through a register, while B's output
# depends combinationally on A: a cycle at the part level, not at the pin level.
LOOPY_A = """
CHIP LoopyA { IN in[16], sel; OUT reg[16], comb[16];
  PARTS:
  Register(in=in, load=true, out=reg);
  Mux16(a=in, b=false, sel=sel, out=comb);
}"""
LOOPY = """
CHIP Loopy { IN x[16]; OUT out[16];
  PARTS:
  LoopyA(in=fb, sel=false, reg=r, comb=out);
  Inc16(in=r, out=fb);
}"""


class SequentialTest(unittest.TestCase):
    def test_counter(self):
        chip = build({"Counter": COUNTER}, "Counter")
        outs = chip.run_sequence([{"en": 1}, {"en": 1}, {"en": 0}, {"en": 1}])
        self.assertEqual([o["out"] for o in outs], [1, 2, 2, 3])

    def test_pin_level_loop_is_allowed(self):
        chip = build({"LoopyA": LOOPY_A, "Loopy": LOOPY}, "Loopy")
        outs = chip.run_sequence([{}, {}, {}])
        self.assertEqual([o["out"] for o in outs], [2, 3, 4])

    def test_reference_mxu_matches_tile_product(self):
        import random
        from grader.builtins import REFERENCE
        from grader.refchips import matmul_tile
        from grader.specs_hw import mxu_tile
        rng = random.Random(5)
        A = [[rng.randint(-2048, 2047) & 0xFFFF for _ in range(4)] for _ in range(4)]
        B = [[rng.randint(-2048, 2047) & 0xFFFF for _ in range(4)] for _ in range(4)]
        outs = REFERENCE["MXU"].run_sequence(mxu_tile(A, B))
        self.assertEqual([o["out"] for o in outs[-16:]], [v for row in matmul_tile(A, B) for v in row])
        self.assertEqual([o["done"] for o in outs[32:42]], [0] * 9 + [1])


if __name__ == "__main__":
    unittest.main()
