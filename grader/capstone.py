"""Lesson 12.4: the whole machine.

The grader builds the program with the student's own toolchain (Jack compiler,
VM translator, assembler) from lessons/jack/, their OS in the lesson's os/
folder, and the course's Main and text-free Output. Then:

1. it boots the student's ComputerAI.hdl (lesson 5.5) on that program for a
   few thousand clock cycles and compares all of RAM with the reference;
2. it runs the program to the end on the Hack-AI emulator, with the student's
   weights.rom in the WeightROM and a key held down, and compares the words in
   the RAM log with the bit-exact reference model running the same weights.
"""

from __future__ import annotations

from pathlib import Path

from . import qmodel as M
from .jackref3 import INV_T, LOG, LOG_SIZE

WORDS = 2                     # words per seed (Main.jack calls Generate.run(2))
BOOT_CYCLES = 3000
MAX_CYCLES = 2_000_000_000    # per seed; the course solution needs about 60 million per character
ROM_LIMIT = 32768
HARNESS = Path(__file__).resolve().parent / "harness" / "12.4"


def _result(name):
    from .runner import ChipResult
    return ChipResult(name)


def prune(files: dict[str, str]) -> tuple[dict[str, str], list[str]]:
    """Keep only the VM functions reachable from Sys.init. Returns (files, missing calls)."""
    funcs: dict[str, list[str]] = {}
    owner: dict[str, str] = {}
    for cls, text in files.items():
        cur = None
        for line in text.splitlines():
            p = line.split("//")[0].split()
            if not p:
                continue
            if p[0] == "function":
                cur = p[1]
                funcs[cur] = []
                owner[cur] = cls
            if cur is not None:
                funcs[cur].append(" ".join(p))
    seen, stack, missing = set(), ["Sys.init"], set()
    while stack:
        n = stack.pop()
        if n in seen:
            continue
        if n not in funcs:
            missing.add(n)
            continue
        seen.add(n)
        for line in funcs[n]:
            if line.startswith("call "):
                stack.append(line.split()[1])
    out: dict[str, list[str]] = {}
    for n in funcs:
        if n in seen:
            out.setdefault(owner[n], []).extend(funcs[n])
    return {c: "\n".join(ls) + "\n" for c, ls in out.items()}, sorted(missing)


def build(lessons_dir: Path, here: Path, root: Path) -> list[int]:
    from .hackemu import load_hack
    from .toolchain import ToolError, assemble, compile_jack, translate_dir
    jack = {f.stem: f.read_text() for f in sorted((lessons_dir / "jack").glob("*.jack"))}
    osdir = here / "os"
    os_jack = {f.stem: f.read_text() for f in sorted(osdir.glob("*.jack"))}
    vm = compile_jack({**jack, **os_jack}, root)
    for f in sorted(osdir.glob("*.vm")):
        if f.stem not in os_jack:
            vm[f.stem] = f.read_text()
    vm["Main"] = (HARNESS / "Main.vm").read_text()
    vm["Output"] = (HARNESS / "Output.vm").read_text()
    files, missing = prune(vm)
    if missing:
        raise ToolError("the program calls functions that no file defines: " + ", ".join(missing[:8])
                        + (" (is your OS in os/?)" if any(m.split(".")[0] in ("Sys", "Memory", "Math", "Array")
                                                            for m in missing) else ""))
    return load_hack(assemble(translate_dir(files, root), "Prog", root))


def _boot_check(lessons_dir: Path, program, weights, key):
    """(ok, detail): the student's ComputerAI against the reference, BOOT_CYCLES cycles."""
    from . import builtins as B
    from .computer import chip_run, ref_run
    from .hdl import HDLError
    from .runner import _make_library
    from .specs import BY_ID
    from .hdl import parse_file
    lesson = BY_ID["5.5"]
    f = lessons_dir / lesson.path / "ComputerAI.hdl"
    if not f.exists() or not parse_file(f).parts:
        return False, "finish lesson 5.5 first: ComputerAI.hdl is still the stub"
    try:
        chip = _make_library(lesson, lessons_dir, False, set()).get("ComputerAI")
    except HDLError as e:
        return False, f"ComputerAI.hdl doesn't build: {e}"
    B.DEVICES["weights"] = weights
    B.DEVICES["keyboard"] = key
    try:
        want, _ = ref_run(program, BOOT_CYCLES)
        got, _ = chip_run(chip, program, BOOT_CYCLES)
    finally:
        B.DEVICES["keyboard"] = 0
    for a in range(16384):
        if got[a] != want[a]:
            return False, (f"after {BOOT_CYCLES} clock cycles of your program, RAM[{a}] is {got[a]} on your "
                           f"ComputerAI and {want[a]} on the reference")
    return True, f"your ComputerAI runs the first {BOOT_CYCLES} cycles exactly like the reference"


def _text(codes):
    return "".join(chr(c) if 32 <= c < 127 else "?" for c in codes)


def run_words(program, weights, key, n_chars):
    from .hackemu import Machine
    m = Machine(program, weights)
    m.keyboard = key
    last = LOG + n_chars - 1
    m.run(MAX_CYCLES, until=lambda mm: mm.mem[last] != 0)
    return m


def grade_capstone(lesson, here: Path, root: Path, rng):
    from .pygrade import read_rom
    from .runner import FAIL, PASS
    res = _result("ComputerAI.hdl, weights.rom and the program")
    lessons_dir = here.parent.parent
    osdir = here / "os"
    if not any(osdir.glob("*.vm")) and not any(osdir.glob("*.jack")):
        return [res]  # not started: no OS yet
    res.status = FAIL
    romf = lessons_dir / "python" / "weights.rom"
    if not romf.exists():
        res.checks.append(("weights", False, "no lessons/python/weights.rom yet (lesson 11.5)"))
        return [res]
    weights = read_rom(romf)
    program = build(lessons_dir, here, root)
    if len(program) > ROM_LIMIT:
        res.checks.append(("program size", False,
                           f"{len(program):,} words; Hack-AI's ROM holds {ROM_LIMIT:,}. See the README for ways "
                           "to make it smaller."))
        return [res]
    res.checks.append(("program size", True, f"{len(program):,} words (the ROM holds {ROM_LIMIT:,})"))
    keys = [("public", 75), ("hidden", rng.randint(32, 126))]
    ok, detail = _boot_check(lessons_dir, program, weights, keys[0][1])
    res.checks.append(("boot", ok, detail))
    if not ok:
        return [res]
    P = M.unpack(weights)
    for label, key in keys:
        want = M.words(P, WORDS, INV_T, key)[:LOG_SIZE]
        m = run_words(program, weights, key, len(want))
        got = m.mem[LOG:LOG + len(want)]
        if got != want:
            why = "the program stopped" if m.halted else f"after {m.cycles:,} cycles"
            res.checks.append((f"{label} key", False,
                               f"key {key} ({chr(key)!r}): {why} the RAM log says {_text(got)!r}, "
                               f"the reference model with your weights says {_text(want)!r}"))
            return [res]
        res.checks.append((f"{label} key", True,
                           f"key {key} ({chr(key)!r}): your machine wrote {_text(want)!r} "
                           f"in {m.cycles / 1e6:,.0f} million cycles"))
    res.status = PASS
    return [res]
