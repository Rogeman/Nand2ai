"""Programs for testing ComputerAI (lesson 5.5), and a reference run.

Programs are built with a tiny instruction builder (not an assembler: it
doesn't read text) so the grader can make a fresh hidden program each run.
"""

from __future__ import annotations

import random

from . import builtins as B
from .refchips import CPUAII, MemoryAII, MXU_BASE, RNG, WADDR, WDATA, matmul_tile
from . import reference as R

DEST = {"": 0, "M": 1, "D": 2, "MD": 3, "A": 4, "AM": 5, "AD": 6, "AMD": 7}
JUMP = {"": 0, "JGT": 1, "JEQ": 2, "JGE": 3, "JLT": 4, "JNE": 5, "JLE": 6, "JMP": 7}
COMP = {
    "0": 0b0101010, "1": 0b0111111, "-1": 0b0111010, "D": 0b0001100, "A": 0b0110000,
    "!D": 0b0001101, "!A": 0b0110001, "-D": 0b0001111, "-A": 0b0110011, "D+1": 0b0011111,
    "A+1": 0b0110111, "D-1": 0b0001110, "A-1": 0b0110010, "D+A": 0b0000010, "D-A": 0b0010011,
    "A-D": 0b0000111, "D&A": 0b0000000, "D|A": 0b0010101,
}
for _k, _v in list(COMP.items()):
    if "A" in _k:
        COMP[_k.replace("A", "M")] = _v | 0b1000000
AI = {"FMUL(D,A)": (0, 0, 0), "FMUL(D,M)": (0, 0, 1)}
for _i, _n in enumerate(["RELU", "EXP", "RECIP", "RSQRT"], start=1):
    AI[f"{_n}(A)"] = (_i, 0, 0)
    AI[f"{_n}(M)"] = (_i, 0, 1)
    AI[f"{_n}(D)"] = (_i, 1, 0)
AI["RAND"] = (5, 0, 0)


class Prog:
    def __init__(self):
        self.code: list = []
        self.labels: dict[str, int] = {}

    def at(self, v):
        self.code.append(("A", v))

    def c(self, text):
        dest, _, rest = text.rpartition("=") if "=" in text else ("", "", text)
        comp, _, jump = rest.partition(";")
        if comp in AI:
            op, src, a = AI[comp]
            w = (0b110 << 13) | (a << 12) | (src << 9) | (op << 6)
        else:
            w = (0b111 << 13) | (COMP[comp] << 6)
        self.code.append(("W", w | DEST[dest] << 3 | JUMP[jump]))

    def label(self, name):
        self.labels[name] = len(self.code)

    def const(self, v):
        """D = v for any 16-bit value."""
        v &= 0xFFFF
        if v < 0x8000:
            self.at(v)
            self.c("D=A")
        else:
            self.at(~v & 0x7FFF)
            self.c("D=!A")

    def words(self) -> list[int]:
        out = []
        for kind, v in self.code:
            if kind == "A":
                v = self.labels[v] if isinstance(v, str) else v
                out.append(v & 0x7FFF)
            else:
                out.append(v)
        return out


def prog_add():
    p = Prog()
    p.at(2); p.c("D=A"); p.at(3); p.c("D=D+A"); p.at(0); p.c("M=D")
    p.label("END"); p.at("END"); p.c("0;JMP")
    return p.words()


def prog_max():
    p = Prog()
    p.at(0); p.c("D=M"); p.at(1); p.c("D=D-M"); p.at("FIRST"); p.c("D;JGT")
    p.at(1); p.c("D=M"); p.at("STORE"); p.c("0;JMP")
    p.label("FIRST"); p.at(0); p.c("D=M")
    p.label("STORE"); p.at(2); p.c("M=D")
    p.label("END"); p.at("END"); p.c("0;JMP")
    return p.words()


def prog_rect():
    """Draws a 16-pixel-wide rectangle, RAM[0] rows tall, at the top left."""
    p = Prog()
    p.at(0); p.c("D=M"); p.at("END"); p.c("D;JLE")
    p.at(16); p.c("M=D")                 # counter
    p.at(16384); p.c("D=A"); p.at(17); p.c("M=D")  # address
    p.label("LOOP")
    p.at(17); p.c("A=M"); p.c("M=-1")
    p.at(17); p.c("D=M"); p.at(32); p.c("D=D+A"); p.at(17); p.c("M=D")
    p.at(16); p.c("MD=M-1"); p.at("LOOP"); p.c("D;JGT")
    p.label("END"); p.at("END"); p.c("0;JMP")
    return p.words()


def prog_mxu(Am, Bm, x, y, seed, w_addr):
    """Run one MXU tile and a few scalar AI instructions; results go to RAM[100..]."""
    p = Prog()
    for i in range(16):
        p.const(Am[i // 4][i % 4]); p.at(MXU_BASE + i); p.c("M=D")
        p.const(Bm[i // 4][i % 4]); p.at(MXU_BASE + 16 + i); p.c("M=D")
    p.at(MXU_BASE + 48); p.c("M=1")
    p.label("WAIT"); p.at(MXU_BASE + 48); p.c("D=M"); p.at("WAIT"); p.c("D;JEQ")
    for i in range(16):
        p.at(MXU_BASE + 32 + i); p.c("D=M"); p.at(100 + i); p.c("M=D")
    p.const(x); p.at(120); p.c("M=D"); p.const(y); p.at(120); p.c("D=FMUL(D,M)"); p.at(121); p.c("M=D")
    p.at(120); p.c("D=EXP(M)"); p.at(122); p.c("M=D")
    p.const(seed); p.at(RNG); p.c("M=D")
    p.c("D=RAND"); p.at(123); p.c("M=D"); p.c("D=RAND"); p.at(124); p.c("M=D")
    p.const(w_addr); p.at(WADDR); p.c("M=D"); p.at(WDATA); p.c("D=M"); p.at(125); p.c("M=D")
    p.label("END"); p.at("END"); p.c("0;JMP")
    return p.words()


def ref_run(program, cycles, ram_init=None):
    """Run a program on the reference Hack-AI computer. Returns (ram, screen)."""
    B.DEVICES["rom"] = program
    cpu, mem = CPUAII(), MemoryAII()
    for a, v in (ram_init or {}).items():
        mem.ram[a] = v
    for t in range(cycles + 1):
        reset = int(t == 0)
        pc = cpu.st["PC"] & 0x7FFF
        ins = program[pc] if pc < len(program) else 0
        addr = cpu.st["A"] & 0x7FFF
        inM = mem.read(addr)
        outM, writeM, addressM, _ = cpu.eval([inM, ins, reset])
        mem.clock([outM, writeM, addressM])
        cpu.clock([inM, ins, reset])
    return mem.ram, mem.screen


def chip_run(chip, program, cycles, ram_init=None):
    """Run a program on the student's ComputerAI. Returns (ram, screen)."""
    B.DEVICES["rom"] = program
    B.LAST.clear()
    inst = chip.instance()
    inst.clock([1])
    ram = B.LAST.get("RAM16K")
    screen = B.LAST.get("Screen")
    if ram is None or screen is None:
        raise RuntimeError("ComputerAI has no RAM16K and Screen inside it")
    for a, v in (ram_init or {}).items():
        ram.mem[a] = v
    for _ in range(cycles):
        inst.clock([0])
    scr = screen.screen if hasattr(screen, "screen") else screen.mem
    return ram.mem, scr


def _check(chip, name, program, cycles, ram_init, cells, screen_cells=()):
    want_ram, want_scr = ref_run(program, cycles, ram_init)
    got_ram, got_scr = chip_run(chip, program, cycles, ram_init)
    for a in cells:
        if got_ram[a] != want_ram[a]:
            return False, (f"{name}: after {cycles} clock cycles RAM[{a}] is "
                           f"{R.signed(got_ram[a])}, expected {R.signed(want_ram[a])}")
    for a in screen_cells:
        if got_scr[a] != want_scr[a]:
            return False, (f"{name}: after {cycles} clock cycles screen word {a} "
                           f"(RAM[{16384 + a}]) is {R.signed(got_scr[a])}, expected {R.signed(want_scr[a])}")
    return True, ""


def computer_custom(chip, rng: random.Random, public: bool):
    B.DEVICES["weights"] = [rng.getrandbits(16) if not public else (i * 37) & 0xFFFF for i in range(4096)]
    if public:
        runs = [
            ("Add", prog_add(), 20, {}, [0], ()),
            ("Max", prog_max(), 30, {0: 3, 1: 5}, [2], ()),
            ("Max", prog_max(), 30, {0: 23456, 1: 12345}, [2], ()),
            ("Rect", prog_rect(), 200, {0: 4}, [], [0, 32, 64, 96, 128, 1]),
        ]
    else:
        runs = []
        for _ in range(2):
            Am = [[rng.randint(-1024, 1023) & 0xFFFF for _ in range(4)] for _ in range(4)]
            Bm = [[rng.randint(-1024, 1023) & 0xFFFF for _ in range(4)] for _ in range(4)]
            prog = prog_mxu(Am, Bm, rng.getrandbits(16), rng.getrandbits(16), rng.randint(1, 0xFFFF),
                            rng.randint(0, 4095))
            runs.append(("MXU tile program", prog, len(prog) + 80, {}, list(range(100, 126)), ()))
    for name, prog, cycles, init, cells, scr in runs:
        ok, detail = _check(chip, name, prog, cycles, init, cells, scr)
        if not ok:
            return False, detail
    return True, f"{len(runs)}/{len(runs)} programs passed"
