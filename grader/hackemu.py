"""A fast Hack-AI CPU emulator for running .hack programs.

It behaves like ComputerAI (lesson 5.5) built from the reference chips, but
runs at Python speed by translating straight-line runs of instructions into
Python functions. Used to grade assembly programs and compiled toolchain
output (Part II and the capstone).
"""

from __future__ import annotations

from . import reference as R
from .refchips import KBD, MXU_BASE, RESET_SEED, RNG, WADDR, WDATA

M16 = 0xFFFF
CMP = {  # comp bits (c1..c6) -> Python expression of x (=D) and y (=A or M)
    0b101010: "0", 0b111111: "1", 0b111010: "0xFFFF", 0b001100: "x", 0b110000: "y",
    0b001101: "(~x & 0xFFFF)", 0b110001: "(~y & 0xFFFF)", 0b001111: "(-x & 0xFFFF)",
    0b110011: "(-y & 0xFFFF)", 0b011111: "((x + 1) & 0xFFFF)", 0b110111: "((y + 1) & 0xFFFF)",
    0b001110: "((x - 1) & 0xFFFF)", 0b110010: "((y - 1) & 0xFFFF)", 0b000010: "((x + y) & 0xFFFF)",
    0b010011: "((x - y) & 0xFFFF)", 0b000111: "((y - x) & 0xFFFF)", 0b000000: "(x & y)",
    0b010101: "(x | y)",
}
JMP = {1: "0 < o < 0x8000", 2: "o == 0", 3: "o < 0x8000", 4: "o >= 0x8000", 5: "o != 0",
       6: "o == 0 or o >= 0x8000", 7: "True"}


def _alu(x, y, c):
    zx, nx, zy, ny, f, no = [(c >> b) & 1 for b in (5, 4, 3, 2, 1, 0)]
    if zx: x = 0
    if nx: x = ~x & M16
    if zy: y = 0
    if ny: y = ~y & M16
    o = (x + y) & M16 if f else x & y
    return ~o & M16 if no else o


class Halted(Exception):
    pass


class Machine:
    """The Hack-AI computer. mem holds RAM (0-16383) and screen (16384-24575)."""

    def __init__(self, program: list[int], weights: list[int] | None = None):
        self.rom = list(program)
        self.mem = [0] * 24576
        self.A = self.D = self.PC = 0
        self.rng = RESET_SEED
        self.keyboard = 0
        self.weights = weights or []
        self.waddr = 0
        self.mxA = [0] * 16
        self.mxB = [0] * 16
        self.acc = [0] * 16
        self.busy_until = 0
        self.cycles = 0
        self.blocks: dict[int, object] = {}
        self.halted = False
        self.on_write = None  # optional hook(addr, value) for device writes

    # ---------------------------------------------------------------- devices
    def dev_read(self, a, i):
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
            busy = self.cycles + i < self.busy_until
            if k < 16:
                return self.mxA[k]
            if k < 32:
                return self.mxB[k - 16]
            if k < 48:
                return 0 if busy else R.round32to16(self.acc[k - 32] & 0xFFFFFFFF)
            if k == 48:
                return 0 if busy else 1
        return 0

    def dev_write(self, a, v, i):
        if a < 24576:
            self.mem[a] = v
            return
        if self.on_write:
            self.on_write(a, v)
        if a == RNG:
            self.rng = v
        elif a == WADDR:
            self.waddr = v
        elif MXU_BASE <= a < MXU_BASE + 64:
            k = a - MXU_BASE
            now = self.cycles + i
            if k < 16:
                self.mxA[k] = v
            elif k < 32:
                self.mxB[k - 16] = v
            elif k == 48 and now >= self.busy_until:
                self.mxu_start(bool(v & 2))
                self.busy_until = now + 10

    def mxu_start(self, accumulate):
        A, B = self.mxA, self.mxB
        for i in range(4):
            for j in range(4):
                s = sum(R.smul16(A[4 * i + k], B[4 * k + j]) for k in range(4))
                self.acc[4 * i + j] = (self.acc[4 * i + j] if accumulate else 0) + s
                self.acc[4 * i + j] &= 0xFFFFFFFF

    # ---------------------------------------------------------------- compiler
    def _compile(self, start: int):
        rom = self.rom
        lines = ["def blk(m):", " mem = m.mem; A = m.A; D = m.D"]
        pc, n = start, 0
        end = None
        while pc < len(rom) and n < 200:
            w = rom[pc]
            i = n
            n += 1
            pc += 1
            if not w & 0x8000:
                lines.append(f" A = {w}")
                continue
            top = (w >> 13) & 7
            if top not in (6, 7):
                continue  # reserved prefix: no-op
            a = (w >> 12) & 1
            dest = (w >> 3) & 7
            jump = w & 7
            y = f"(mem[A] if A < 24576 else m.dev_read(A, {i}))" if a else "A"
            if top == 7:
                c = (w >> 6) & 0x3F
                expr = CMP.get(c)
                if expr is None:
                    lines.append(f" o = _alu(D, {y}, {c})")
                else:
                    if "y" in expr and a:
                        lines.append(f" y = {y}")
                        expr = expr.replace("y", "y")
                    elif "y" in expr:
                        expr = expr.replace("y", "A")
                    lines.append(f" x = D; o = {expr}" if "x" in expr else f" o = {expr}")
            else:
                op = (w >> 6) & 7
                srcD = (w >> 9) & 1
                if a:
                    lines.append(f" y = {y}")
                    yv = "y"
                else:
                    yv = "A"
                u = "D" if srcD else yv
                lines.append(" o = " + [f"_fmul(D, {yv})", f"_relu({u})", f"_exp({u})", f"_recip({u})",
                                        f"_rsqrt({u})", "m.rng", "0", "0"][op])
                if op == 5:
                    lines.append(" m.rng = _lfsr(m.rng)")
            if jump:
                lines.append(" t = A")
            if dest & 1:
                lines.append(f" if A < 24576: mem[A] = o\n else: m.A = A; m.D = D; m.dev_write(A, o, {i})")
            if dest & 4:
                lines.append(" A = o")
            if dest & 2:
                lines.append(" D = o")
            if jump:
                cond = JMP[jump]
                if jump == 7:
                    lines.append(f" m.A = A; m.D = D; return t, {n}")
                    end = True
                    break
                lines.append(f" if {cond}: m.A = A; m.D = D; return t, {n}")
        lines.append(f" m.A = A; m.D = D; return {pc}, {n}")
        src = "\n".join(lines)
        env = {"_alu": _alu, "_fmul": R.fmul, "_relu": R.relu, "_exp": R.exp_q, "_recip": R.recip_q,
               "_rsqrt": R.rsqrt_q, "_lfsr": R.lfsr_next}
        exec(compile(src, f"<hack block {start}>", "exec"), env)
        fn = env["blk"]
        # A halt loop: "@k; 0;JMP" at address k.
        if start + 1 < len(rom) and rom[start] == start and rom[start + 1] == 0b1110101010000111:
            fn.halt = True
        return fn

    def run(self, max_cycles: int, until=None) -> int:
        """Run until max_cycles, a halt loop, or until(machine) is true. Returns cycles run."""
        blocks = self.blocks
        pc = self.PC
        start = self.cycles
        while self.cycles - start < max_cycles:
            b = blocks.get(pc)
            if b is None:
                if pc >= len(self.rom):
                    self.halted = True
                    break
                b = blocks[pc] = self._compile(pc)
            if getattr(b, "halt", False):
                self.halted = True
                break
            pc, k = b(self)
            self.cycles += k
            if until is not None and until(self):
                break
        self.PC = pc
        return self.cycles - start


def load_hack(text: str) -> list[int]:
    words = []
    for i, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        if len(line) != 16 or set(line) - {"0", "1"}:
            raise ValueError(f"line {i} is not a 16-bit binary word: {line[:30]!r}")
        words.append(int(line, 2))
    return words
