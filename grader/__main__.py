"""nand2AI autograder.

    python3 -m grader              grade every lesson you've started, show progress
    python3 -m grader 1.3          grade one lesson (or several: 1.2 1.3)
    python3 -m grader --seed 42    repeat the exact hidden tests of an earlier run

Maintainers:
    python3 -m grader --regen      rewrite every lesson's .tst/.cmp from the specs
    python3 -m grader --selftest   check the specs, reference model and test files agree
"""

from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

from .cmpfile import cmp_text, seq_cmp_text, seq_tst_text, tst_text
from .runner import FAIL, NOT_STARTED, PASS, grade_lesson
from .specs import BY_ID, LESSONS

ROOT = Path(__file__).resolve().parent.parent
MARK = {PASS: "PASS", FAIL: "FAIL", NOT_STARTED: "----"}


def _print_result(res, out):
    l = res.lesson
    out.append(f"\n[{MARK[res.status]}] Lesson {l.id}: {l.title}")
    if res.status == NOT_STARTED:
        out.append("       not started (deliverable is still the stub)")
        return
    for c in res.chips:
        out.append(f"   {c.name}: {c.status}")
        for check, ok, detail in c.checks:
            sym = "ok " if ok else "XX "
            first, *rest = detail.split("\n")
            out.append(f"      {sym}{check}: {first}")
            out.extend("   " + r for r in rest)
        if c.used_reference:
            out.append("      note: used the course's reference version of "
                       + ", ".join(c.used_reference) + " (yours isn't finished yet)")
        if c.blame and c.blame[0].startswith("your lesson"):
            out.append("      >>> This lesson passes when the course's reference versions of "
                       + ", ".join(c.blame) + " are used instead of yours.")
            out.append("      >>> The bug is probably in that earlier code, not in this lesson's.")
        elif c.blame:
            out.append("      >>> This chip passes when the course's reference version of "
                       + ", ".join(c.blame) + " are used instead of yours.")
            out.append("      >>> The bug is probably in your earlier chip, not in this one.")


def _summary_md(results) -> str:
    lines = ["## nand2AI autograder", "", "| Lesson | Title | Result |", "| --- | --- | --- |"]
    for r in results:
        lines.append(f"| {r.lesson.id} | {r.lesson.title} | {r.status} |")
    return "\n".join(lines) + "\n"


def _test_files(ct):
    """The public .tst and .cmp text for a chip, or None if it has no vector tests."""
    if not ct.public:
        return None
    if ct.setup:
        ct.setup()
    pins = ct.inputs + ct.outputs
    if ct.sequential:
        rows = [{**v, **o} for v, o in zip(ct.public, ct.ref.run_sequence(ct.public))]
        return seq_tst_text(ct.name, ct.inputs, pins, rows), seq_cmp_text(pins, rows)
    rows = [{**v, **ct.ref.run(v)} for v in ct.public]
    return tst_text(ct.name, ct.inputs, pins, rows), cmp_text(pins, rows)


def regen(lessons_dir: Path):
    for l in LESSONS:
        for ct in l.chips:
            d = lessons_dir / l.path
            d.mkdir(parents=True, exist_ok=True)
            files = _test_files(ct)
            if files is None:
                continue
            (d / f"{ct.name}.tst").write_text(files[0])
            (d / f"{ct.name}.cmp").write_text(files[1])
            print(f"wrote {l.path}/{ct.name}.tst and .cmp")


def selftest(lessons_dir: Path) -> int:
    problems = 0
    for l in LESSONS:
        for ct in l.chips:
            d = lessons_dir / l.path
            files = _test_files(ct)
            for suffix, text in (((".tst", files[0]), (".cmp", files[1])) if files else ()):
                f = d / f"{ct.name}{suffix}"
                if not f.exists() or f.read_text() != text:
                    print(f"out of date: {f} (run --regen)")
                    problems += 1
            stub = d / f"{ct.name}.hdl"
            if not stub.exists():
                print(f"missing stub: {stub}")
                problems += 1
        starters = ([l.csv_file] if l.kind == "csv" else []) + l.extra_files
        if l.soft is not None:
            starters += l.soft.starters
        for name in starters:
            if not (lessons_dir / l.path / name).exists():
                print(f"missing starter: {l.path}/{name}")
                problems += 1
        if not (lessons_dir / l.path / "README.md").exists() and l.kind != "csv":
            print(f"missing README: {l.path}")
            problems += 1
    print("selftest:", "ok" if problems == 0 else f"{problems} problem(s)")
    return 1 if problems else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m grader", description="nand2AI autograder")
    ap.add_argument("lessons", nargs="*", help="lesson ids, e.g. 1.2 (default: all started lessons)")
    ap.add_argument("--lessons-dir", type=Path, default=ROOT / "lessons")
    ap.add_argument("--seed", type=int, help="seed for the hidden tests (shown after every run)")
    ap.add_argument("--summary", type=Path, help="also write a Markdown summary to this file")
    ap.add_argument("--regen", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--selftest", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)

    if a.regen:
        regen(a.lessons_dir)
        return 0
    if a.selftest:
        return selftest(a.lessons_dir)

    unknown = [x for x in a.lessons if x not in BY_ID]
    if unknown:
        print("unknown lesson(s): " + ", ".join(unknown) + ". Known: " + ", ".join(BY_ID))
        return 2
    chosen = [BY_ID[x] for x in a.lessons] if a.lessons else LESSONS
    seed = a.seed if a.seed is not None else random.randrange(1_000_000)

    results = [grade_lesson(l, a.lessons_dir, seed) for l in chosen]
    out: list[str] = []
    for r in results:
        if a.lessons or r.status != NOT_STARTED:
            _print_result(r, out)

    if not a.lessons:
        nxt = next((r.lesson for r in results if r.status != PASS), None)
        done = sum(r.status == PASS for r in results)
        out.append(f"\nProgress: {done}/{len(results)} lessons passed.")
        out.append(f"Next lesson: {nxt.id} {nxt.title} (lessons/{nxt.path})" if nxt
                   else "All available lessons passed. Well done!")
    out.append(f"Hidden-test seed: {seed}  (rerun with --seed {seed} to repeat exactly)")
    print("\n".join(out))

    if a.summary:
        a.summary.write_text(_summary_md(results))
    return 1 if any(r.status == FAIL for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
