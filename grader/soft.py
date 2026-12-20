"""Grading software lessons (Part II and Part III)."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from . import reference as R
from .toolchain import ToolError, command


@dataclass
class SoftTest:
    kind: str                      # see GRADERS below
    starters: list[str] = field(default_factory=list)
    params: dict = field(default_factory=dict)


def _result(name):
    from .runner import ChipResult
    return ChipResult(name)


def grade_soft(lesson, lessons_dir: Path, seed: int):
    from .runner import FAIL
    fn = GRADERS[lesson.soft.kind]
    root = lessons_dir.resolve().parent
    rng = random.Random(f"{seed}-{lesson.id}")
    try:
        return fn(lesson, lessons_dir / lesson.path, root, rng)
    except ToolError as e:
        r = _result(lesson.soft.starters[0] if lesson.soft.starters else f"lesson {lesson.id}")
        r.status = FAIL
        r.checks.append(("toolchain", False, str(e)))
        return [r]


def is_asm_stub(text: str) -> bool:
    return not any(l.split("//")[0].strip() for l in text.splitlines())


# ------------------------------------------------------------------ module 6

def _first_diff(got: list[str], want: list[int]) -> str:
    for i, w in enumerate(want):
        g = got[i] if i < len(got) else "(missing)"
        if g != f"{w:016b}":
            return f"word {i}: expected {w:016b}, got {g}"
    return f"expected {len(want)} words, got {len(got)}"


def grade_assembler(lesson, here: Path, root: Path, rng):
    from .asmgen import gen_program, render
    from .runner import FAIL, PASS
    from .toolchain import assemble
    res = _result("assembler")
    if not command("assembler", root):
        return [res]
    res.status = FAIL
    asm = (here / "AITest.asm").read_text()
    want = [int(l, 2) for l in (here / "AITest.hack").read_text().split()]
    got = assemble(asm, "AITest", root).split()
    if got != [f"{w:016b}" for w in want]:
        res.checks.append(("public test", False, "AITest.hack differs: " + _first_diff(got, want)))
        return [res]
    res.checks.append(("public test", True, f"AITest.asm: {len(want)} words match"))
    for k in range(4):
        text, words = render(gen_program(rng, 150, ai_only=(k == 0)), rng)
        got = assemble(text, f"Hidden{k}", root).split()
        if got != [f"{w:016b}" for w in words]:
            res.checks.append(("hidden tests", False, f"hidden program {k + 1}: " + _first_diff(got, words)
                               + "\n      (rerun with the same --seed to reproduce)"))
            return [res]
    res.checks.append(("hidden tests", True, "4/4 generated programs assemble correctly"))
    res.status = PASS
    return [res]


def _run_asm(text, root, ram_init, cycles, name, weights=None):
    from .hackemu import Machine, load_hack
    from .toolchain import assemble
    prog = load_hack(assemble(text, name, root))
    m = Machine(prog, weights)
    for a, v in ram_init.items():
        m.mem[a] = v & 0xFFFF
    m.run(cycles)
    return m


def grade_asm_program(lesson, here: Path, root: Path, rng):
    from .runner import FAIL, PASS
    p = lesson.soft.params
    fname = lesson.soft.starters[0]
    res = _result(fname)
    f = here / fname
    if not f.exists():
        res.checks.append(("file", False, f"{fname} not found"))
        return [res]
    text = f.read_text()
    if is_asm_stub(text):
        return [res]
    res.status = FAIL
    cases = p["cases"](random.Random(1), True) 
    hidden = p["cases"](rng, False)
    for label, group in (("public tests", cases), ("hidden tests", hidden)):
        for i, (init, expect) in enumerate(group):
            m = _run_asm(text, root, init, p["cycles"], fname[:-4])
            for a, v in expect.items():
                if m.mem[a] != v & 0xFFFF:
                    shown = ", ".join(f"RAM[{k}]={R.signed(x)}" for k, x in init.items())
                    res.checks.append((label, False,
                                       f"test {i + 1}: RAM[{a}] is {R.signed(m.mem[a])}, expected {R.signed(v)}"
                                       f"\n      inputs: {shown}\n      ran {m.cycles} cycles"
                                       + ("" if m.halted else f" (limit {p['cycles']}: did it reach the end loop?)")))
                    return [res]
            if p.get("check"):
                msg = p["check"](m)
                if msg:
                    res.checks.append((label, False, f"test {i + 1}: {msg}"))
                    return [res]
        res.checks.append((label, True, f"{len(group)}/{len(group)} passed"))
    res.status = PASS
    return [res]


def gen_vm_program(rng, n=60):
    cmds, depth = [], 0
    for _ in range(n):
        r = rng.random()
        if depth < 2 or r < 0.35:
            cmds.append(["push", "constant", str(rng.choice([rng.randint(0, 32767), rng.randint(0, 3000), 256, 0]))])
            depth += 1
        elif r < 0.45:
            cmds.append([rng.choice(["neg", "not"])])
        elif r < 0.6:
            cmds.append([rng.choice(["relu", "exp", "recip", "rsqrt"])])
        elif r < 0.7:
            cmds.append(["fmul"])
            depth -= 1
        elif r < 0.85:
            cmds.append([rng.choice(["add", "sub", "and", "or", "eq", "gt", "lt"])])
            depth -= 1
        elif r < 0.9:
            cmds.append(["rand"])
            depth += 1
        else:
            cmds.append(["pop", "temp", str(rng.randint(0, 7))])
            depth -= 1
            if rng.random() < 0.5:
                cmds.append(["push", "temp", str(rng.randint(0, 7))])
                depth += 1
    return cmds


def expected_vm(cmds):
    """Expected (stack, temp segment) of a straight-line VM program, SP starting at 256.

    The random-number generator starts at the reset seed, as after booting."""
    from .refchips import RESET_SEED
    rng = RESET_SEED
    st, temp = [], [0] * 8
    for p in cmds:
        c = p[0]
        if c == "rand":
            st.append(rng)
            rng = R.lfsr_next(rng)
        elif c == "push":
            st.append(int(p[2]) if p[1] == "constant" else temp[int(p[2])])
        elif c == "pop":
            temp[int(p[2])] = st.pop()
        else:
            k = 2 if c in ("add", "sub", "and", "or", "eq", "gt", "lt", "fmul") else 1
            args = st[-k:]
            del st[-k:]
            st.append(_apply(c, args))
    return st, temp


def _apply(c, args):
    if len(args) == 2:
        x, y = args
        sx, sy = R.signed(x), R.signed(y)
        return {"add": (x + y) & 0xFFFF, "sub": (x - y) & 0xFFFF, "and": x & y, "or": x | y,
                "eq": 0xFFFF * (x == y), "gt": 0xFFFF * (sx > sy), "lt": 0xFFFF * (sx < sy),
                "fmul": R.fmul(x, y)}[c]
    x = args[0]
    return {"neg": -x & 0xFFFF, "not": ~x & 0xFFFF, "relu": R.relu(x), "exp": R.exp_q(x),
            "recip": R.recip_q(x), "rsqrt": R.rsqrt_q(x)}[c]


def grade_vm_translator(lesson, here: Path, root: Path, rng):
    from .hackemu import Machine, load_hack
    from .runner import FAIL, PASS
    from .toolchain import assemble, translate_vm
    res = _result("VM translator")
    if not command("vm_translator", root):
        return [res]
    res.status = FAIL
    progs = []
    for f in sorted(here.glob("*.vm")):
        progs.append(("public", f.stem, [l.split("//")[0].split() for l in f.read_text().splitlines()
                                        if l.split("//")[0].strip()]))
    cmp = []
    for x, y in ((30000, -30000), (-30000, 30000), (32767, -32768), (-32768, 1), (5, 5), (-1, 0), (20000, -20000)):
        for op in ("lt", "gt"):
            for v in (x, y):
                cmp += [["push", "constant", str(abs(v) if v != -32768 else 32767)]]
                if v < 0:
                    cmp += [["neg"]] if v != -32768 else [["neg"], ["push", "constant", "1"], ["sub"]]
            cmp += [[op]]
    progs.append(("hidden", "Compare", cmp))
    for k in range(5):
        progs.append(("hidden", f"Hidden{k}", gen_vm_program(rng)))
    counts = {"public": 0, "hidden": 0}
    for label, name, cmds in progs:
        text = "\n".join(" ".join(p) for p in cmds) + "\n"
        prog = load_hack(assemble(translate_vm(text, name, root), name, root))
        m = Machine(prog)
        m.mem[0] = 256
        m.run(100_000)
        st, temp = expected_vm(cmds)
        got_sp = m.mem[0]
        want = {0: 256 + len(st), **{256 + i: v for i, v in enumerate(st)}, **{5 + i: v for i, v in enumerate(temp)}}
        for a, v in want.items():
            if m.mem[a] != v:
                where = "SP (RAM[0])" if a == 0 else f"temp {a - 5} (RAM[{a}])" if a < 13 else f"stack RAM[{a}]"
                res.checks.append((f"{label} tests", False, f"{name}: {where} is {R.signed(m.mem[a])}, "
                                   f"expected {R.signed(v)}" + ("\n      (rerun with the same --seed to reproduce)"
                                                               if label == "hidden" else "")))
                return [res]
        counts[label] += 1
    res.checks.append(("public tests", True, f"{counts['public']} program(s) passed"))
    res.checks.append(("hidden tests", True, f"{counts['hidden']} programs passed (comparisons and generated ones)"))
    res.status = PASS
    return [res]


GRADERS: dict[str, Callable] = {
    "assembler": grade_assembler,
    "asm": grade_asm_program,
    "vmtranslator": grade_vm_translator,
}


# ------------------------------------------------------------------ Jack lessons

HARNESS = Path(__file__).resolve().parent / "harness"
_COMPILED: dict = {}


def harness_vm(lesson_id: str) -> dict[str, str]:
    d = HARNESS / lesson_id
    return {f.stem: f.read_text() for f in sorted(d.glob("*.vm"))}


def student_vm(jack_dir: Path, root: Path) -> dict[str, str]:
    """Compile every class in lessons/jack with the student's compiler (cached per run)."""
    from .toolchain import compile_jack
    srcs = {f.stem: f.read_text() for f in sorted(jack_dir.glob("*.jack"))}
    key = (str(root), tuple(sorted(srcs.items())))
    if key not in _COMPILED:
        _COMPILED[key] = compile_jack(srcs, root)
    return _COMPILED[key]


def func_owner() -> dict[str, str]:
    from .specs import LESSONS
    out = {}
    for l in LESSONS:
        if l.soft is not None:
            for f in l.soft.params.get("owns", ()):
                out[f] = l.id
    return out


def _lid(x):
    return tuple(int(p) for p in x.split("."))


def run_harness(lesson_id, student: dict | None, inputs, overrides=(), limit=50_000_000, weights=None,
                keyboard=0, harness=None):
    """Run a lesson's test program. student=None runs it on the course references only."""
    from .jackref import all_builtins
    from .vm import VM
    files = dict(harness or harness_vm(lesson_id))
    if student:
        for k, v in student.items():
            if k not in files:
                files[k] = v
    vm = VM(files, builtins=all_builtins(), overrides=set(overrides), limit=limit,
            weights=weights, inputs=inputs)
    vm.keyboard = keyboard
    vm.run()
    return vm


def _show(v):
    return f"{R.signed(v)} ({R.from_q88(v):g} as Q8.8)"


def compare_runs(want, got) -> str | None:
    if got.outputs != want.outputs:
        for i, (w, g) in enumerate(zip(want.outputs, got.outputs)):
            if w != g:
                ctx = ", ".join(str(R.signed(x)) for x in want.outputs[max(0, i - 3):i])
                return (f"output number {i + 1}: expected {_show(w)}, got {_show(g)}"
                        + (f"\n      (the outputs before it: {ctx})" if ctx else ""))
        return f"expected {len(want.outputs)} outputs, got {len(got.outputs)}"
    wt, gt = "".join(want.text), "".join(got.text)
    if wt != gt:
        return f"printed text differs:\n      expected: {wt[:200]!r}\n      got:      {gt[:200]!r}"
    return None


def grade_jack(lesson, here: Path, root: Path, rng):
    from .jacksrc import defined_functions, todo_functions
    from .runner import FAIL, PASS
    from .vm import VMError
    p = lesson.soft.params
    jack_dir = here.parent.parent / "jack"
    res = _result(p.get("name") or ", ".join(sorted({f.split(".")[0] + ".jack" for f in p["owns"]})))
    todo = todo_functions(jack_dir)
    defined = defined_functions(jack_dir)
    owns = p["owns"] or p.get("needs", [])
    unfinished = [f for f in owns if f in todo or f not in defined]
    if owns and len(unfinished) == len(owns):
        return [res]
    res.status = FAIL
    if unfinished:
        res.checks.append(("finished", False, "still TODO: " + ", ".join(unfinished)))
        return [res]
    student = student_vm(jack_dir, root)
    owner = func_owner()
    earlier = {f for f, l in owner.items() if _lid(l) < _lid(lesson.id)}
    base_over = {f for f in todo if f in owner}  # unfinished course functions use the reference
    used_ref = sorted(f for f in base_over if f in earlier)
    cases_pub = p["cases"](random.Random(1), True)
    cases_hid = p["cases"](rng, False)

    def attempt(over):
        for label, cases in (("public tests", cases_pub), ("hidden tests", cases_hid)):
            for i, case in enumerate(cases):
                # a case is a list of inputs, or a dict with "inputs" and optional "weights", "keyboard"
                if isinstance(case, dict):
                    inp, kw = case["inputs"], {"weights": case.get("weights", p.get("weights")),
                                               "keyboard": case.get("keyboard", 0)}
                else:
                    inp, kw = case, {"weights": p.get("weights")}
                want = None
                if p.get("compare", True):
                    want = run_harness(lesson.id, None, inp, limit=p.get("limit", 50_000_000), **kw)
                try:
                    got = run_harness(lesson.id, student, inp, over, limit=p.get("limit", 50_000_000), **kw)
                except VMError as e:
                    return label, f"test {i + 1}: {e}"
                msg = compare_runs(want, got) if want is not None else None
                if not msg and p.get("check"):
                    msg = p["check"](got, want, inp, label)
                if msg:
                    return label, f"test {i + 1} of {len(cases)}: {msg}"
        return None

    fail = attempt(base_over)
    if fail is None:
        res.checks.append(("public tests", True, f"{len(cases_pub)} passed"))
        res.checks.append(("hidden tests", True, f"{len(cases_hid)} passed"))
        res.status = PASS
    else:
        res.checks.append((fail[0], False, fail[1]))
        mine_earlier = sorted(f for f in earlier if f in defined and f not in todo)
        if mine_earlier and not p.get("noblame") and attempt(base_over | set(mine_earlier)) is None:
            lessons = sorted({owner[f] for f in mine_earlier}, key=_lid)
            guilty = [l for l in lessons
                      if attempt(base_over | {f for f in mine_earlier if owner[f] == l}) is None]
            res.blame = [f"your lesson {l} functions" for l in (guilty or lessons)]
    if used_ref:
        res.used_reference = used_ref
    return [res]


def grade_jack_compiler(lesson, here: Path, root: Path, rng):
    from .runner import FAIL, PASS
    from .toolchain import compile_jack
    from .vm import VMError
    res = _result("Jack compiler")
    if not command("jack_compiler", root):
        return [res]
    res.status = FAIL
    src = (HARNESS / lesson.id / "Main.jack").read_text()
    vm_text = compile_jack({"Main": src}, root)["Main"]
    cmds = {l.split("//")[0].strip() for l in vm_text.splitlines()}
    missing = [c for c in ("fmul", "relu", "exp", "recip", "rsqrt", "rand") if c not in cmds]
    calls = sorted({c for c in cmds if c.startswith("call Fixed.")})
    if missing or calls:
        res.checks.append(("intrinsics", False, (f"Main.vm has no {', '.join(missing)} command. " if missing else "")
                           + (f"It still has {', '.join(calls)}" if calls else "")))
        return [res]
    res.checks.append(("intrinsics", True, "all six Fixed calls compile to single VM commands"))
    for label, cases in (("public tests", lesson.soft.params["cases"](random.Random(1), True)),
                         ("hidden tests", lesson.soft.params["cases"](rng, False))):
        for i, inp in enumerate(cases):
            want = run_harness(lesson.id, None, inp)
            try:
                got = run_harness(lesson.id, None, inp, harness={"Main": vm_text})
            except VMError as e:
                res.checks.append((label, False, f"test {i + 1}: {e}"))
                return [res]
            msg = compare_runs(want, got)
            if msg:
                res.checks.append((label, False, f"test {i + 1}: {msg}"))
                return [res]
        res.checks.append((label, True, f"{len(cases)} passed"))
    res.status = PASS
    return [res]


GRADERS["jack"] = grade_jack
GRADERS["jackcompiler"] = grade_jack_compiler


def _register_python():
    from .capstone import grade_capstone
    from .pygrade import GRADERS as PY, grade_python
    for k in PY:
        GRADERS[k] = grade_python
    GRADERS["capstone"] = grade_capstone


_register_python()
