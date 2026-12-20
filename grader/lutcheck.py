"""Lesson 3.1: test the student's ROM generator on hidden tables."""

from __future__ import annotations

import importlib.util
import random
import tempfile
from pathlib import Path

from .builtins import N2T
from .hdl import HDLError, Library, parse_file


def load_lutgen(path: Path):
    spec = importlib.util.spec_from_file_location("student_lutgen", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check_rom_text(text: str, name: str, values: list[int]) -> tuple[bool, str]:
    tmp = Path(tempfile.mkdtemp())
    f = tmp / f"{name}.hdl"
    f.write_text(text)
    decl = parse_file(f)
    bits = (len(values) - 1).bit_length()
    if decl.name != name or decl.inputs != [("address", bits)] or decl.outputs != [("out", 16)]:
        return False, (f"expected CHIP {name} with IN address[{bits}] and OUT out[16]; found CHIP "
                       f"{decl.name} with IN {decl.inputs} and OUT {decl.outputs}")
    bad = sorted({p.chip for p in decl.parts if p.chip not in N2T})
    if bad:
        return False, f"{name}: generated HDL uses chips that are not nand2tetris chips: {', '.join(bad)}"
    chip = Library(lambda n: f if n == name else N2T.get(n)).get(name)
    for a, want in enumerate(values):
        got = chip.run({"address": a})["out"]
        if got != want & 0xFFFF:
            return False, f"{name}: address {a} gives {got}, expected {want & 0xFFFF}"
    return True, ""


def grade_lutgen(lesson, lessons_dir: Path, seed: int):
    from .runner import ChipResult, FAIL, NOT_STARTED, PASS

    res = ChipResult("lutgen.py")
    path = lessons_dir / lesson.path / "lutgen.py"
    if not path.exists():
        res.checks.append(("file", False, "lutgen.py not found"))
        return res
    try:
        mod = load_lutgen(path)
        fn = getattr(mod, "rom_hdl")
    except Exception as e:  # student code
        res.status = FAIL
        res.checks.append(("import", False, f"{type(e).__name__}: {e}"))
        return res
    rng = random.Random(f"{seed}-lutgen")
    tables = [("Tiny", [5, 0xFFFF]), ("Ramp8", list(range(8)))]
    for i in range(5):
        n = 1 << rng.randint(2, 8)
        tables.append((f"Hidden{i}", [rng.getrandbits(16) for _ in range(n)]))
    try:
        first = fn(*tables[0])
    except NotImplementedError:
        return res  # still the stub
    except Exception as e:
        res.status = FAIL
        res.checks.append(("hidden tables", False, f"rom_hdl raised {type(e).__name__}: {e}"))
        return res
    res.status = FAIL
    for name, values in tables:
        try:
            text = first if name == "Tiny" else fn(name, values)
            ok, detail = check_rom_text(text, name, values)
        except HDLError as e:
            ok, detail = False, f"{name}: the generated HDL doesn't build: {e}"
        except Exception as e:
            ok, detail = False, f"rom_hdl({name!r}, {len(values)} values) raised {type(e).__name__}: {e}"
        if not ok:
            res.checks.append(("hidden tables", False, detail))
            return res
    res.checks.append(("hidden tables", True, f"{len(tables)}/{len(tables)} generated ROMs correct"))
    res.status = PASS
    return res
