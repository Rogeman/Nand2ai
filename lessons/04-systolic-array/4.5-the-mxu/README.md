# Lesson 4.5: The MXU

**Turn in:** `MXU.hdl`.

**Allowed parts:** nand2tetris chips and your Module 4 chips.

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
