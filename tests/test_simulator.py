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


if __name__ == "__main__":
    unittest.main()
