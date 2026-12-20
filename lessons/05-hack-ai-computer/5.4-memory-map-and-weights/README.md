# Lesson 5.4: Memory map and weights

**Turn in:** `MemoryAI.hdl`.

**Allowed parts:** nand2tetris chips (including `RAM16K`, `Screen`, `Keyboard`), your Module 4 chips and the course's `WeightROM`.

## The idea

A model's weights don't fit in Hack's 16K of data RAM next to everything else, and they never change while the model runs. So, as on a real accelerator, they live in their own read-only memory: a 4K-word `WeightROM`. The CPU reads it through a two-register **port**: write a weight's address to WADDR, then read WDATA.

```
@1234        // weight number 1234
D=A
@24578       // WADDR
M=D
@24579       // WDATA
D=M          // D = WeightROM[1234]
```

The MXU joins the memory map the same way: its 64 addresses sit at 24640 to 24703.

| Address | Device |
| --- | --- |
| 0 – 16383 | `RAM16K` |
| 16384 – 24575 | `Screen` |
| 24576 | `Keyboard` (read only) |
| 24577 | RNG: reads 0 (the CPU handles the write) |
| 24578 | WADDR: a `Register` you add; reads back its value |
| 24579 | WDATA: `WeightROM[WADDR & 4095]` (read only) |
| 24640 – 24703 | `MXU`, with `address[0..5]` as its address |
| any other address from 24576 up | reads 0, writes ignored |

The device area is 24576 + an offset in `address[0..12]`. All the devices have offsets below 128, so for everything else, offset bits 7 to 12 are not all 0 and the read is 0.

**`WeightROM`** is a course builtin chip, like `ROM32K` in nand2tetris: its contents come from a file (in the capstone, your trained model's `weights.rom`), so it can't be written in HDL.

```
CHIP WeightROM { IN address[12]; OUT out[16]; BUILTIN }
```

The nand2tetris Hardware Simulator doesn't know `WeightROM`. To try your chip there, temporarily use a `RAM4K` with `load=false` in its place; the course grader uses the real one.

## Test it

```
python3 -m grader 5.4
```
