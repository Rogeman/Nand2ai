# Lesson 5.5: The computer

**Turn in:** `ComputerAI.hdl`.

**Allowed parts:** nand2tetris chips (including `ROM32K`), `CPUAI` and `MemoryAI`.

## Background

**The whole machine.** This lesson is short because the hard work is already done: a computer is a CPU, a program ROM and a memory, wired together exactly as in nand2tetris. What's new is what that computer can now do. Count the layers you've built:

```
 NAND ──► gates ──► adders ──► multipliers ──► MAC ──► systolic array ──► MXU
                       │                         │
                       └──► ALU ──► CPU ◄────────┘ (memory-mapped)
                                     │
                         ROM ──► Hack-AI computer ◄── WeightROM
```

**A heterogeneous computer.** Your machine now has two kinds of compute: a general-purpose CPU that runs any program one instruction at a time, and a specialised accelerator that does one thing (4 × 4 matrix products) much faster. This combination, a host processor plus accelerators, is what almost every modern computer looks like: a laptop with a GPU and an NPU, a phone with a neural engine, a server with eight AI accelerators attached to its CPUs. The CPU handles control flow and the odd bits of work; the accelerator handles the heavy arithmetic.

**Driving an accelerator from software.** The hidden test program does, by hand, what every AI framework's runtime does: copy inputs into the device, start it, wait until it's done, and copy results back. In real systems, those copies across the CPU–accelerator boundary are often the bottleneck, which is why frameworks work so hard to keep data on the accelerator for as long as possible. You'll feel this cost directly in Module 6 when you count the instructions spent moving data into the MXU compared with the cycles it spends computing.

**Backward compatibility, proven.** The classic programs (`Add`, `Max`, `Rect`) running unchanged is the proof that the extension respected the original contract. That property is precious in real ISAs: decades of software keep working while new hardware adds new capabilities.

**End of Part I.** From here on, the hardware is fixed and the course moves up the stack, the same way nand2tetris does: an assembler, a VM, a compiler and libraries, until the machine can run a language model written in a high-level language.

## The idea

The top of the hardware: exactly like your nand2tetris `Computer.hdl`, with `CPUAI` and `MemoryAI` in place of `CPU` and `Memory`.

```
CHIP ComputerAI { IN reset; PARTS: … }
```

**What the grader runs.** It loads a program into `ROM32K`, holds `reset` for one clock, runs a fixed number of clocks and then checks RAM and screen words:

- The classic programs, rewritten for this course: `Add` (RAM\[0\] = 2 + 3), `Max` (RAM\[2\] = max(RAM\[0\], RAM\[1\])) and `Rect` (a 16-pixel-wide rectangle, RAM\[0\] rows tall). Their source and machine code are in this folder.
- A hidden program, new every run, that fills the MXU's A and B tiles, starts it, waits for `done`, copies C to RAM, and uses FMUL, EXP, RAND (after seeding) and the weight port. This is the first time your matrix unit is driven by software.

When this lesson passes, the hardware is finished. Part II makes it programmable.

## Test it

```
python3 -m grader 5.5
```
