# Lesson 4.5: The MXU

**Turn in:** `MXU.hdl`.

**Allowed parts:** nand2tetris chips and your Module 4 chips.

## Background

**An accelerator is more than its array.** The systolic array does the arithmetic, but on its own it is useless: something has to store the input tiles, feed them in at the right time, signal when the result is ready, and let a processor read it back. In a real accelerator this "everything else" takes as much design effort as the array itself. It includes on-chip buffers (the TPU had 24 MB of them), sequencers, and interfaces to the host processor.

```
            ┌──────────────────── MXU ─────────────────────┐
  address ─►│  A buffer ──┐                                │
  in      ─►│  B buffer ──┼─► sequencer ─► Skew ─► 4×4 ─► C │──► out
  load    ─►│  control ───┘    (counter)          array    │
            └──────────────────────────────────────────────┘
```

**Memory-mapped I/O.** The MXU talks to the outside world the way nand2tetris's screen and keyboard do: it looks like a block of memory. Writing to certain addresses fills its buffers, writing to a control address starts it, reading another address tells you whether it's done. This is called *memory-mapped I/O*, and it is how real CPUs talk to most devices, from network cards to GPUs. The advantage is that the CPU needs no new instructions to drive the accelerator; ordinary loads and stores are enough.

**Start, poll, read.** The protocol (write the inputs, write "go", wait until `done`, read the result) is the basic pattern of every accelerator. The CPU waiting by reading `done` again and again is called **polling**. Real systems often use *interrupts* instead, so the CPU can do other work while waiting, but polling is simpler and it's what your software will do in Module 6.

**Accumulate mode and tiling.** The accumulate option is what lets a 4 × 4 array multiply matrices of any size. A product with inner dimension 8 is the sum of two 4 × 4 products:

```
 C = [X₀ X₁] × [Y₀]  =  X₀·Y₀  +  X₁·Y₁
               [Y₁]
```

Run the first one fresh and the second one with accumulate, and the 32-bit accumulators add them up exactly, with a single rounding at the end, just as lesson 2.3 recommended. Real accelerators and their software libraries spend enormous effort on this tiling: choosing tile sizes and orders so that each number is fetched from slow memory as few times as possible. Module 7 does it in Jack.

## The idea

The array needs a controller before a CPU can use it: somewhere to put the two input tiles, a sequencer that feeds them in column by column, a way to start it and a way to know it's finished. Google's TPU calls this whole unit the MXU (matrix multiply unit). Yours has a memory-like interface, so in Module 5 it can sit in the Hack memory map next to the screen and keyboard.

**Interface.** `address` is 6 bits:

| address | meaning |
| --- | --- |
| 0 – 15 | A\[i\]\[k\] at 4i + k (read and write) |
| 16 – 31 | B\[k\]\[j\] at 16 + 4k + j (read and write) |
| 32 – 47 | C\[i\]\[j\] at 32 + 4i + j (read only: the array's outputs) |
| 48 | control. Write: start a multiply (ignored while busy). Read: `done` (1 or 0) |
| 49 – 63 | read 0, writes ignored |

**Fresh or accumulate.** Writing 1 to address 48 starts a fresh product: the PEs are cleared, so C = A × B. Writing 2 starts an **accumulating** product: no clear, so C = (previous sums) + A × B. In general, bit 1 of the written value chooses: 0 fresh, 1 accumulate. Accumulating lets software multiply big matrices tile by tile: for C = X × Y with an inner dimension of 8, multiply the first 4 × 4 slices fresh and the next slices with accumulate, and the 32-bit accumulators add everything up before a single rounding. Module 7 relies on this.

`out` is the value at `address`, combinationally. Writes happen on the clock when `load` = 1. The `done` pin is 1 when the MXU is idle (also before the first multiply).

**Timing.** The clock that writes address 48 is clock 1 of the multiply: on it the array gets column 0 of A, row 0 of B and `clear`. (`clear` only for a fresh product.) On clocks 2, 3 and 4 it gets columns and rows 1, 2 and 3; on clocks 5 to 10 zeros. `done` is 0 after clocks 1 to 9 and becomes 1 after clock 10, at which point C is ready. Software must not write A or B while a multiply is running.

<details>
<summary>Hint</summary>

- **Buffers:** 32 `Register`s. A `DMux4Way` on `address[4..5]` splits `load` into the A, B, C and control areas; a `DMux` and two `DMux8Way`s split each area into 16 load lines.
- **Fresh or accumulate:** the array's `clear` is "start and not `in[1]`".
- **Sequencer:** a `Register` holding a counter u: 0 when idle; the start clock sets it to 1; then it counts 2, 3, …, 9 and goes back to 0. Then u is also the column to feed (t = u, and t = 0 on the start clock), `done` is u = 0, and you feed data while u < 4 and the unit is starting or busy.
- **Feeding:** for each row i, a `Mux4Way16` picks A\[i\]\[t\] with `sel` = the low two bits of u, then a `Mux16` forces 0 when not feeding. Same for B's columns.
- **Reading:** a tree of `Mux8Way16`s per area, then a `Mux4Way16` on `address[4..5]`.
</details>

## Test it

```
python3 -m grader 4.5
```
