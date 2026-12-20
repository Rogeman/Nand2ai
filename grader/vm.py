"""A Hack-AI VM emulator with a builtin Jack OS.

Like the nand2tetris VM Emulator, it runs .vm files directly and provides the
OS classes (Math, Memory, Array, String, Output, Screen, Keyboard, Sys) as
builtins, unless the program defines them itself. It adds the Hack-AI VM
commands (fmul, relu, exp, recip, rsqrt, rand), the Hack-AI devices (RNG,
weight port, MXU) and a `Test` class that course test programs use for input
and output. Each VM function is translated to a Python function, so programs
run fast enough to generate text with a transformer.

`count` is the number of VM commands executed: the "cycles" that budgets in
lessons such as 7.5 are measured in. A builtin call counts as one command.
"""

from __future__ import annotations

import sys
from pathlib import Path

from . import reference as R
from .refchips import KBD, MXU_BASE, RESET_SEED, RNG, WADDR, WDATA

M16 = 0xFFFF
HEAP_BASE, HEAP_END = 2048, 16384
SEGS = {"local", "argument", "this", "that", "pointer", "temp", "constant", "static"}
ARITH = {"add", "sub", "neg", "eq", "gt", "lt", "and", "or", "not"}
AI = {"fmul", "relu", "exp", "recip", "rsqrt", "rand"}


class VMError(Exception):
    pass


class Halt(Exception):
    pass


class TooLong(VMError):
    def __init__(self, limit):
        super().__init__(f"the program ran more than {limit:,} VM commands (an endless loop, or far too slow)")


def parse_vm(files: dict[str, str]):
    """files: class name -> VM text. Returns {function name: (class, [commands])}."""
    funcs = {}
    for cls, text in files.items():
        cur = None
        for n, raw in enumerate(text.splitlines(), start=1):
            parts = raw.split("//")[0].split()
            if not parts:
                continue
            c = parts[0]
            ok = ((c in ARITH or c in AI or c == "return") and len(parts) == 1) or \
                 (c in ("push", "pop") and len(parts) == 3 and parts[1] in SEGS and parts[2].isdigit()) or \
                 (c in ("label", "goto", "if-goto") and len(parts) == 2) or \
                 (c in ("function", "call") and len(parts) == 3 and parts[2].isdigit())
            if not ok:
                raise VMError(f"{cls}.vm, line {n}: can't read {raw.strip()!r}")
            if c == "pop" and parts[1] == "constant":
                raise VMError(f"{cls}.vm, line {n}: pop constant")
            if c == "function":
                cur = parts[1]
                if cur in funcs:
                    raise VMError(f"function {cur} is defined twice")
                funcs[cur] = (cls, int(parts[2]), [])
            elif cur is None:
                raise VMError(f"{cls}.vm, line {n}: command outside a function")
            else:
                funcs[cur][2].append(parts)
    return funcs


def _codegen(name, nlocals, cmds, static_base):
    """Python source for one VM function."""
    # split into blocks at labels
    labels = {}
    blocks = [[]]
    for p in cmds:
        if p[0] == "label":
            if blocks[-1]:
                blocks.append([])
            labels[p[1]] = len(blocks) - 1
        else:
            blocks[-1].append(p)
    for p in cmds:
        if p[0] in ("goto", "if-goto") and p[1] not in labels:
            raise VMError(f"{name}: unknown label {p[1]}")
    L = ["def F(vm):", " mem = vm.mem; sp = mem[0]; lcl = mem[1]; arg = mem[2]"]
    for _ in range(nlocals):
        L.append(" mem[sp] = 0; sp += 1")
    L.append(" b = 0")
    L.append(" while True:")
    ind = "   "
    for bi, blk in enumerate(blocks):
        L.append(f"  {'if' if bi == 0 else 'elif'} b == {bi}:")
        L.append(f"{ind}vm.count += {len(blk) + 1}")
        L.append(f"{ind}if vm.count > vm.limit: raise TooLong(vm.limit)")
        ended = False
        for p in blk:
            c = p[0]
            if c == "push":
                s, i = p[1], int(p[2])
                if s == "constant":
                    if i > 32767:
                        raise VMError(f"{name}: push constant {i} is out of range")
                    L.append(f"{ind}mem[sp] = {i}; sp += 1")
                elif s == "local":
                    L.append(f"{ind}mem[sp] = mem[lcl + {i}]; sp += 1")
                elif s == "argument":
                    L.append(f"{ind}mem[sp] = mem[arg + {i}]; sp += 1")
                elif s in ("this", "that"):
                    L.append(f"{ind}a = mem[{3 if s == 'this' else 4}] + {i}")
                    L.append(f"{ind}mem[sp] = mem[a] if a < 24576 else vm.dev_read(a); sp += 1")
                elif s == "pointer":
                    L.append(f"{ind}mem[sp] = mem[{3 + i}]; sp += 1")
                elif s == "temp":
                    L.append(f"{ind}mem[sp] = mem[{5 + i}]; sp += 1")
                elif s == "static":
                    L.append(f"{ind}mem[sp] = mem[{static_base + i}]; sp += 1")
            elif c == "pop":
                s, i = p[1], int(p[2])
                L.append(f"{ind}sp -= 1")
                if s == "local":
                    L.append(f"{ind}mem[lcl + {i}] = mem[sp]")
                elif s == "argument":
                    L.append(f"{ind}mem[arg + {i}] = mem[sp]")
                elif s in ("this", "that"):
                    L.append(f"{ind}a = mem[{3 if s == 'this' else 4}] + {i}")
                    L.append(f"{ind}if a < 24576: mem[a] = mem[sp]")
                    L.append(f"{ind}else: vm.dev_write(a, mem[sp])")
                elif s == "pointer":
                    L.append(f"{ind}mem[{3 + i}] = mem[sp]")
                elif s == "temp":
                    L.append(f"{ind}mem[{5 + i}] = mem[sp]")
                elif s == "static":
                    L.append(f"{ind}mem[{static_base + i}] = mem[sp]")
            elif c in ("add", "sub", "and", "or"):
                op = {"add": "(x + y) & 0xFFFF", "sub": "(x - y) & 0xFFFF", "and": "x & y", "or": "x | y"}[c]
                L.append(f"{ind}sp -= 1; x = mem[sp - 1]; y = mem[sp]; mem[sp - 1] = {op}")
            elif c == "neg":
                L.append(f"{ind}mem[sp - 1] = -mem[sp - 1] & 0xFFFF")
            elif c == "not":
                L.append(f"{ind}mem[sp - 1] = ~mem[sp - 1] & 0xFFFF")
            elif c in ("eq", "gt", "lt"):
                cmp = {"eq": "x == y", "gt": "(x ^ 0x8000) > (y ^ 0x8000)", "lt": "(x ^ 0x8000) < (y ^ 0x8000)"}[c]
                L.append(f"{ind}sp -= 1; x = mem[sp - 1]; y = mem[sp]; mem[sp - 1] = 0xFFFF if {cmp} else 0")
            elif c == "fmul":
                L.append(f"{ind}sp -= 1; mem[sp - 1] = _fmul(mem[sp - 1], mem[sp])")
            elif c in ("relu", "exp", "recip", "rsqrt"):
                L.append(f"{ind}mem[sp - 1] = _{c}(mem[sp - 1])")
            elif c == "rand":
                L.append(f"{ind}mem[sp] = vm.rng; vm.rng = _lfsr(vm.rng); sp += 1")
            elif c == "goto":
                L.append(f"{ind}b = {labels[p[1]]}; continue")
                ended = True
                break
            elif c == "if-goto":
                L.append(f"{ind}sp -= 1")
                L.append(f"{ind}if mem[sp]: b = {labels[p[1]]}; continue")
            elif c == "call":
                L.append(f"{ind}mem[0] = sp; vm.call({p[1]!r}, {int(p[2])}); sp = mem[0]")
            elif c == "return":
                L.append(f"{ind}return mem[sp - 1]")
                ended = True
                break
        if not ended:
            if bi + 1 < len(blocks):
                L.append(f"{ind}b = {bi + 1}")
            else:
                L.append(f"{ind}raise VMError('{name}: reached the end of the function without return')")
    return "\n".join(L)


class VM:
    def __init__(self, files: dict[str, str], builtins: dict | None = None,
                 overrides: set[str] = frozenset(), limit: int = 50_000_000,
                 weights: list[int] | None = None, inputs: list[int] | None = None):
        from .vmos import os_builtins
        self.mem = [0] * 24576
        self.count = 0
        self.limit = limit
        self.rng = RESET_SEED
        self.keyboard = 0
        self.weights = weights or []
        self.waddr = 0
        self.mxA, self.mxB, self.acc = [0] * 16, [0] * 16, [0] * 16
        self.busy_until = 0
        self.mxu_starts = 0
        self.inputs = list(inputs or [])
        self.in_pos = 0
        self.outputs: list[int] = []
        self.text: list[str] = []      # characters printed by Output
        self.heap: dict[int, int] = {}  # block address -> size
        self.free = [(HEAP_BASE, HEAP_END - HEAP_BASE)]
        self.vm_funcs = parse_vm(files)
        self.builtins = {**os_builtins(), **(builtins or {})}
        self.overrides = set(overrides)
        self.compiled = {}
        statics, nxt = {}, 16
        for cls, text in files.items():
            mx = -1
            for raw in text.splitlines():
                p = raw.split("//")[0].split()
                if len(p) == 3 and p[1] == "static":
                    mx = max(mx, int(p[2]))
            statics[cls] = nxt
            nxt += mx + 1
        if nxt > 256:
            raise VMError(f"the program has {nxt - 16} static variables; at most 240 fit")
        self.static_base = statics
        self.mem[0] = 256
        self.mem[1] = 256
        self.mem[2] = 256

    # ------------------------------------------------------------- functions
    def has(self, name):
        return name in self.vm_funcs and name not in self.overrides

    def _get(self, name):
        f = self.compiled.get(name)
        if f is None:
            cls, nl, cmds = self.vm_funcs[name]
            src = _codegen(name, nl, cmds, self.static_base[cls])
            env = {"TooLong": TooLong, "VMError": VMError, "_fmul": R.fmul, "_relu": R.relu,
                   "_exp": R.exp_q, "_recip": R.recip_q, "_rsqrt": R.rsqrt_q, "_lfsr": R.lfsr_next}
            exec(compile(src, f"<vm {name}>", "exec"), env)
            f = self.compiled[name] = env["F"]
        return f

    def call(self, name, nargs):
        mem = self.mem
        sp = mem[0]
        argp = sp - nargs
        if self.has(name):
            saved = mem[1], mem[2], mem[3], mem[4]
            sp += 5
            if sp > 2040:
                raise VMError(f"stack overflow in {name} (too deep a recursion?)")
            mem[0] = sp
            mem[1] = sp
            mem[2] = argp
            ret = self._get(name)(self)
            mem[argp] = ret
            mem[0] = argp + 1
            mem[1], mem[2], mem[3], mem[4] = saved
            return
        fn = self.builtins.get(name)
        if fn is None:
            raise VMError(f"call to unknown function {name}")
        self.count += 1
        ret = fn(self, *mem[argp:sp])
        mem[argp] = (ret or 0) & M16
        mem[0] = argp + 1

    def run(self, entry="Main.main", args=()):
        """Call entry (default Main.main) and return its value."""
        old = sys.getrecursionlimit()
        sys.setrecursionlimit(max(old, 20000))
        try:
            mem = self.mem
            for a in args:
                mem[mem[0]] = a & M16
                mem[0] += 1
            self.call(entry, len(args))
            return mem[mem[0] - 1]
        except Halt:
            return None
        except RecursionError:
            raise VMError("recursion too deep")
        finally:
            sys.setrecursionlimit(old)

    def call_function(self, name, *args):
        """Call any function (VM or builtin) from Python, e.g. from a reference builtin."""
        mem = self.mem
        for a in args:
            mem[mem[0]] = a & M16
            mem[0] += 1
        self.call(name, len(args))
        mem[0] -= 1
        return mem[mem[0]]

    # ------------------------------------------------------------- devices
    def dev_read(self, a):
        if a < 24576:
            return self.mem[a]
        if a == KBD:
            return self.keyboard
        if a == WADDR:
            return self.waddr
        if a == WDATA:
            k = self.waddr & 0xFFF
            return self.weights[k] if k < len(self.weights) else 0
        if MXU_BASE <= a < MXU_BASE + 64:
            k = a - MXU_BASE
            busy = self.count < self.busy_until
            if k < 16:
                return self.mxA[k]
            if k < 32:
                return self.mxB[k - 16]
            if k < 48:
                return 0 if busy else R.round32to16(self.acc[k - 32] & 0xFFFFFFFF)
            if k == 48:
                return 0 if busy else 1
        return 0

    def dev_write(self, a, v):
        if a < 24576:
            self.mem[a] = v
        elif a == RNG:
            self.rng = v
        elif a == WADDR:
            self.waddr = v
        elif MXU_BASE <= a < MXU_BASE + 64:
            k = a - MXU_BASE
            if k < 16:
                self.mxA[k] = v
            elif k < 32:
                self.mxB[k - 16] = v
            elif k == 48 and self.count >= self.busy_until:
                A, B = self.mxA, self.mxB
                accum = bool(v & 2)
                for i in range(4):
                    for j in range(4):
                        s = sum(R.smul16(A[4 * i + k2], B[4 * k2 + j]) for k2 in range(4))
                        self.acc[4 * i + j] = ((self.acc[4 * i + j] if accum else 0) + s) & 0xFFFFFFFF
                self.busy_until = self.count + 10
                self.mxu_starts += 1

    def peek(self, a):
        return self.dev_read(a & M16)

    def poke(self, a, v):
        self.dev_write(a & M16, v & M16)

    # ------------------------------------------------------------- heap
    def alloc(self, size):
        if size <= 0:
            raise VMError(f"Memory.alloc({R.signed(size)}): the size must be positive")
        for i, (a, n) in enumerate(self.free):
            if n >= size:
                if n == size:
                    del self.free[i]
                else:
                    self.free[i] = (a + size, n - size)
                self.heap[a] = size
                for k in range(a, a + size):
                    self.mem[k] = 0
                return a
        raise VMError(f"out of heap memory (asked for {size} words, {self.heap_used()} in use)")

    def dealloc(self, a):
        size = self.heap.pop(a, None)
        if size is None:
            raise VMError(f"Memory.deAlloc({a}): not the address of a block that is in use")
        self.free.append((a, size))
        self.free.sort()
        merged = []
        for b, n in self.free:
            if merged and merged[-1][0] + merged[-1][1] == b:
                merged[-1] = (merged[-1][0], merged[-1][1] + n)
            else:
                merged.append((b, n))
        self.free = merged

    def heap_used(self):
        return sum(self.heap.values())
