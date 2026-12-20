"""Grading one lesson."""

from __future__ import annotations

import csv
import random
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

from .builtins import COURSE_BUILTIN, N2T, REFERENCE
from .hdl import Chip, HDLError, Library, is_stub, parse_file
from .reference import signed, to_q88
from .specs import PRODUCER, Q88_ROWS, ChipTest, Lesson

NOT_STARTED, PASS, FAIL = "not started", "pass", "fail"


@dataclass
class ChipResult:
    name: str
    status: str = NOT_STARTED
    checks: list[tuple[str, bool, str]] = field(default_factory=list)  # (check, ok, detail)
    blame: list[str] = field(default_factory=list)  # earlier chips that caused a failure
    used_reference: list[str] = field(default_factory=list)


@dataclass
class LessonResult:
    lesson: Lesson
    status: str
    chips: list[ChipResult]
    seed: int


def _fmt(vals: dict[str, int], pins) -> str:
    return ", ".join(f"{n}={signed(vals[n], w) if w > 1 else vals[n]}" for n, w in pins)


def _make_library(lesson: Lesson, lessons_dir: Path, force_ref, used: set[str]) -> Library:
    """force_ref: True = reference for every earlier chip; a set = just those; False = none."""
    own = {c.name for c in lesson.chips}
    here = lessons_dir / lesson.path
    fast = set().union(*[c.fast for c in lesson.chips])

    def resolve(name: str):
        if name in own:
            return here / f"{name}.hdl"
        if name in N2T:
            return N2T[name]
        if name in COURSE_BUILTIN:
            return COURSE_BUILTIN[name]
        if name in fast:
            return REFERENCE[name]
        if name in PRODUCER:
            if not (force_ref is True or (force_ref and name in force_ref)):
                p = lessons_dir / PRODUCER[name].path / f"{name}.hdl"
                if p.exists() and not is_stub(p):
                    return p
            used.add(name)
            return REFERENCE[name]
        return None

    return Library(resolve)


def _diff(want, got, ignore) -> bool:
    return any(got[k] != v for k, v in want.items() if k not in ignore)


def _run_vectors(chip: Chip, ct: ChipTest, vectors, label: str) -> tuple[bool, str, int]:
    ref = ct.ref
    if not ct.sequential:
        for i, v in enumerate(vectors):
            want = ref.run(v)
            got = chip.run(v)
            if _diff(want, got, ct.ignore(want) if ct.ignore else ()):
                return False, (
                    f"{label} test {i + 1} of {len(vectors)} failed\n"
                    f"      inputs:   {_fmt(v, ref.inputs)}\n"
                    f"      expected: {_fmt(want, ref.outputs)}\n"
                    f"      got:      {_fmt(got, ref.outputs)}"), len(vectors)
        return True, f"{len(vectors)}/{len(vectors)} passed", len(vectors)
    seqs = [vectors] if label == "public" else vectors
    steps = 0
    for si, seq in enumerate(seqs):
        want_all = ref.run_sequence(seq)
        got_all = chip.run_sequence(seq)
        for t, (v, want, got) in enumerate(zip(seq, want_all, got_all)):
            if _diff(want, got, ct.ignore(want) if ct.ignore else ()):
                where = f"clock {t + 1}" + (f" of sequence {si + 1} of {len(seqs)}" if len(seqs) > 1 else "")
                return False, (
                    f"{label} test failed at {where} (each step: set inputs, tick, tock, read outputs)\n"
                    f"      inputs:   {_fmt(v, ref.inputs)}\n"
                    f"      expected: {_fmt(want, ref.outputs)}\n"
                    f"      got:      {_fmt(got, ref.outputs)}"), steps
        steps += len(seq)
    return True, f"{steps} clock cycles in {len(seqs)} sequence(s) passed", steps


def _grade_chip(ct: ChipTest, lesson: Lesson, lessons_dir: Path, rng_seed: int,
                force_ref=False) -> ChipResult:
    res = ChipResult(ct.name)
    path = lessons_dir / lesson.path / f"{ct.name}.hdl"
    if not path.exists():
        res.checks.append(("file", False, f"{path.name} not found"))
        return res
    try:
        decl = parse_file(path)
    except HDLError as e:
        res.status = FAIL
        res.checks.append(("syntax", False, str(e)))
        return res
    if not decl.parts:
        return res  # still the stub

    res.status = FAIL
    # 1. Interface
    want_in, want_out = dict(ct.inputs), dict(ct.outputs)
    got_in, got_out = dict(decl.inputs), dict(decl.outputs)
    if decl.name != ct.name or got_in != want_in or got_out != want_out:
        res.checks.append(("interface", False,
                           f"expected CHIP {ct.name} with IN {want_in} OUT {want_out}; "
                           f"found CHIP {decl.name} with IN {got_in} OUT {got_out}"))
        return res
    res.checks.append(("interface", True, "pins match the stub"))

    # 2. Parts allowlist
    bad = [(p.chip, p.line) for p in decl.parts if p.chip not in ct.allowed]
    if bad:
        names = ", ".join(f"{n} (line {l})" for n, l in bad)
        res.checks.append(("parts", False,
                           f"not allowed in this lesson: {names}. Allowed: nand2tetris chips"
                           + (" plus " + ", ".join(sorted(ct.allowed - N2T.keys())) if ct.allowed - N2T.keys() else "")))
        return res
    res.checks.append(("parts", True, "only allowed chips used"))

    # 3. Compile
    used: set[str] = set()
    lib = _make_library(lesson, lessons_dir, force_ref, used)
    try:
        chip = lib.get(ct.name)
    except HDLError as e:
        res.checks.append(("build", False, str(e)))
        return res
    res.used_reference = sorted(used)

    # 4. Public and hidden tests
    rng = random.Random(f"{rng_seed}-{ct.name}")
    if ct.setup:
        ct.setup()
    try:
        if ct.custom:
            ok, detail = ct.custom(chip, rng, True)
        else:
            ok, detail, _ = _run_vectors(chip, ct, ct.public, "public")
        res.checks.append(("public tests", ok, detail))
        if ok:
            if ct.custom:
                ok, detail = ct.custom(chip, rng, False)
            else:
                ok, detail, _ = _run_vectors(chip, ct, ct.hidden(rng), "hidden")
            res.checks.append(("hidden tests", ok, detail))
        if ok and ct.extra:
            ok, detail = ct.extra(chip)
            res.checks.append(("extra check", ok, detail))
    except (HDLError, RuntimeError, IndexError) as e:
        ok = False
        res.checks.append(("run", False, str(e)))
    if ok:
        res.status = PASS
    return res


def _grade_csv(lesson: Lesson, lessons_dir: Path) -> ChipResult:
    res = ChipResult(lesson.csv_file)
    path = lessons_dir / lesson.path / lesson.csv_file
    if not path.exists():
        res.checks.append(("file", False, f"{lesson.csv_file} not found"))
        return res
    with path.open(newline="") as f:
        rows = [r for r in csv.reader(f) if r and any(c.strip() for c in r)]
    if not rows or [c.strip().lower() for c in rows[0][:2]] != ["value", "word"]:
        res.status = FAIL
        res.checks.append(("format", False, "first line must be: value,word"))
        return res
    rows = rows[1:]
    if len(rows) != len(Q88_ROWS):
        res.status = FAIL
        res.checks.append(("format", False, f"expected {len(Q88_ROWS)} rows, found {len(rows)}"))
        return res
    filled = 0
    for i, ((val, word), row) in enumerate(zip(Q88_ROWS, rows), start=2):
        row = (row + ["", ""])[:2]
        sv, sw = row[0].strip(), row[1].strip()
        if val is not None:
            if not sw:
                continue
            filled += 1
            want = signed(to_q88(float(val)))
            try:
                got = int(sw)
            except ValueError:
                got = None
            if got != want:
                res.status = FAIL
                res.checks.append(("answers", False,
                                   f"line {i}: value {val} should be stored as {want}, not {sw}"))
                return res
        else:
            if not sv:
                continue
            filled += 1
            try:
                got = Fraction(sv)
            except (ValueError, ZeroDivisionError):
                got = None
            if got != Fraction(word, 256):
                res.status = FAIL
                res.checks.append(("answers", False,
                                   f"line {i}: word {word} means {float(Fraction(word, 256))!r}, not {sv}"))
                return res
    if filled == 0:
        return res
    if filled < len(Q88_ROWS):
        res.status = FAIL
        res.checks.append(("answers", False, f"{len(Q88_ROWS) - filled} rows still empty"))
        return res
    res.status = PASS
    res.checks.append(("answers", True, f"{len(Q88_ROWS)}/{len(Q88_ROWS)} correct"))
    return res


def grade_lesson(lesson: Lesson, lessons_dir: Path, seed: int) -> LessonResult:
    if lesson.kind == "csv":
        chips = [_grade_csv(lesson, lessons_dir)]
    elif lesson.soft is not None:
        from .soft import grade_soft
        chips = grade_soft(lesson, lessons_dir, seed)
    else:
        chips = []
        for ct in lesson.chips:
            r = _grade_chip(ct, lesson, lessons_dir, seed)
            if r.status == FAIL and not any(c[0] in ("interface", "parts", "syntax") and not c[1]
                                            for c in r.checks):
                # Safety net: retry with reference versions of earlier lessons' chips.
                own_deps = _student_deps(ct, lesson, lessons_dir)
                if own_deps:
                    r2 = _grade_chip(ct, lesson, lessons_dir, seed, force_ref=True)
                    if r2.status == PASS:
                        # Find which earlier chip(s) are to blame, one at a time.
                        single = [d for d in own_deps
                                  if _grade_chip(ct, lesson, lessons_dir, seed, force_ref={d}).status == PASS]
                        # Keep the deepest culprits: drop any that only fail because they use another.
                        deepest = [d for d in single
                                   if not set(_deps_of_file(lessons_dir / PRODUCER[d].path / f"{d}.hdl",
                                                            lessons_dir)) & set(single)]
                        r.blame = deepest or single or own_deps
            chips.append(r)
        if lesson.kind == "lutgen":
            from .lutcheck import grade_lutgen
            chips.append(grade_lutgen(lesson, lessons_dir, seed))
    statuses = {c.status for c in chips}
    if statuses == {NOT_STARTED}:
        status = NOT_STARTED
    elif statuses == {PASS}:
        status = PASS
    else:
        status = FAIL
    return LessonResult(lesson, status, chips, seed)


def _student_deps(ct: ChipTest, lesson: Lesson, lessons_dir: Path) -> list[str]:
    """Earlier-lesson chips (written by the student) that this chip uses, transitively."""
    return [d for d in _deps_of_file(lessons_dir / lesson.path / f"{ct.name}.hdl", lessons_dir, ct.fast)
            if PRODUCER[d].id != lesson.id]


def _deps_of_file(start: Path, lessons_dir: Path, fast=frozenset()) -> list[str]:
    """Course chips written by the student that the chip in `start` uses, transitively."""
    found: list[str] = []
    seen: set[str] = set()

    def walk(path: Path):
        try:
            decl = parse_file(path)
        except HDLError:
            return
        for p in decl.parts:
            if p.chip in seen or p.chip in N2T or p.chip not in PRODUCER or p.chip in fast:
                continue
            seen.add(p.chip)
            prod = PRODUCER[p.chip]
            dep = lessons_dir / prod.path / f"{p.chip}.hdl"
            if dep.exists() and not is_stub(dep):
                found.append(p.chip)
                walk(dep)

    walk(start)
    return found
