"""Running the student's own tools, as configured in toolchain.json."""

from __future__ import annotations

import json
import shlex
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "toolchain.json"
KEYS = ("assembler", "vm_translator", "jack_compiler")


class ToolError(Exception):
    pass


def config(root: Path = ROOT) -> dict:
    f = root / "toolchain.json"
    if not f.exists():
        return {}
    try:
        return json.loads(f.read_text())
    except json.JSONDecodeError as e:
        raise ToolError(f"toolchain.json is not valid JSON: {e}")


def command(key: str, root: Path = ROOT) -> str:
    return (config(root).get(key) or "").strip()


def run_tool(key: str, target: Path, root: Path = ROOT, timeout=120) -> None:
    cmd = command(key, root)
    if not cmd:
        raise ToolError(f'set "{key}" in toolchain.json (see the README of lesson 6.1)')
    args = [a.replace("{file}", str(target)).replace("{dir}", str(target)) for a in shlex.split(cmd)]
    if not any("{file}" in a or "{dir}" in a for a in shlex.split(cmd)):
        args.append(str(target))
    try:
        r = subprocess.run(args, cwd=root, capture_output=True, text=True, timeout=timeout)
    except FileNotFoundError:
        raise ToolError(f"{key}: can't run {args[0]!r}")
    except subprocess.TimeoutExpired:
        raise ToolError(f"{key}: took longer than {timeout} s on {target.name}")
    if r.returncode != 0:
        msg = (r.stderr or r.stdout).strip().splitlines()[-5:]
        raise ToolError(f"{key} failed on {target.name} (exit code {r.returncode}): " + " / ".join(msg))


def assemble(asm_text: str, name="Prog", root: Path = ROOT) -> str:
    d = Path(tempfile.mkdtemp())
    f = d / f"{name}.asm"
    f.write_text(asm_text)
    run_tool("assembler", f, root)
    out = d / f"{name}.hack"
    if not out.exists():
        raise ToolError(f"the assembler didn't write {name}.hack next to {name}.asm")
    text = out.read_text()
    shutil.rmtree(d, ignore_errors=True)
    return text


def translate_vm(vm_text: str, name="Prog", root: Path = ROOT) -> str:
    d = Path(tempfile.mkdtemp())
    f = d / f"{name}.vm"
    f.write_text(vm_text)
    run_tool("vm_translator", f, root)
    out = d / f"{name}.asm"
    if not out.exists():
        raise ToolError(f"the VM translator didn't write {name}.asm next to {name}.vm")
    text = out.read_text()
    shutil.rmtree(d, ignore_errors=True)
    return text


def translate_dir(files: dict[str, str], root: Path = ROOT) -> str:
    """Translate a whole program (class name -> VM text) in directory mode, with bootstrap code."""
    d = Path(tempfile.mkdtemp()) / "Prog"
    d.mkdir()
    for n, text in files.items():
        (d / f"{n}.vm").write_text(text)
    run_tool("vm_translator", d, root, timeout=300)
    out = d / "Prog.asm"
    if not out.exists():
        raise ToolError("the VM translator didn't write Prog.asm inside the Prog directory "
                        "(directory mode, as in nand2tetris project 8)")
    text = out.read_text()
    shutil.rmtree(d.parent, ignore_errors=True)
    return text


def compile_jack(sources: dict[str, str], root: Path = ROOT) -> dict[str, str]:
    """Compile a set of Jack classes (name -> source). Returns name -> VM text."""
    d = Path(tempfile.mkdtemp()) / "Prog"
    d.mkdir()
    for n, src in sources.items():
        (d / f"{n}.jack").write_text(src)
    run_tool("jack_compiler", d, root, timeout=300)
    out = {}
    for n in sources:
        f = d / f"{n}.vm"
        if not f.exists():
            raise ToolError(f"the Jack compiler didn't write {n}.vm")
        out[n] = f.read_text()
    shutil.rmtree(d.parent, ignore_errors=True)
    return out
