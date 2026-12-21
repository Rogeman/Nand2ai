# Lesson 5.4: Memory map and weights

**Turn in:** `MemoryAI.hdl`.

**Allowed parts:** nand2tetris chips (including `RAM16K`, `Screen`, `Keyboard`), your Module 4 chips and the course's `WeightROM`.

## Background

**Where do the weights live?** A trained model is mostly its weights: our final model has 3,968 of them. They are fixed once training is over, they are read again and again while the model runs, and they don't fit comfortably in Hack's data RAM alongside the program's own variables and the screen. Real systems face the same problem at a much larger scale: a large language model has billions of weights, and *where they live and how fast they can be read* is often the main factor deciding how fast the model runs.

**The memory hierarchy.** Real computers have layers of memory, from tiny and fast to huge and slow:

```
 registers        a few words        1 cycle
 on-chip SRAM     kB to MB           a few cycles
 HBM / DRAM       GB                 hundreds of cycles
 SSD / disk       TB                 far slower
```

AI accelerators are designed around this hierarchy. A data-centre GPU pairs its compute with high-bandwidth memory (HBM) stacked right next to the chip, because the speed of generating each word of text is often limited by how fast the weights can be streamed in, not by arithmetic. Your `WeightROM` is a small separate memory just for weights, like the weight memory of an embedded AI chip.

**Ports instead of address space.** Hack has only 15 address bits, and most of them are taken. Rather than steal 4,096 addresses for the weights, the ROM is reached through a *port*: write an address into one register, read the data from another. Real hardware uses this indirect style for many devices (the classic VGA graphics card registers worked this way). It costs an extra instruction per access, a small example of the price of moving data between components that this module is about.

**Address decoding.** The memory chip's job is to look at an address and decide which device should answer. This *address decoding* is the same logic you wrote for nand2tetris's `Memory`, with more cases. In real systems it's done by an interconnect or "bus fabric" that routes every load and store to the right RAM bank or device.

**ROMs are read-only for a reason.** Putting weights in read-only memory means a bug in the program can't corrupt the model. Phones and embedded devices often store models in flash memory for the same reason: they rarely change, and they must survive a power cycle.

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
