# Lesson 5.5: The computer

**Turn in:** `ComputerAI.hdl`.

**Allowed parts:** nand2tetris chips (including `ROM32K`), `CPUAI` and `MemoryAI`.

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
