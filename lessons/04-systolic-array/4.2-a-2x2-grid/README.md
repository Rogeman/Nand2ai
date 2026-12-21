# Lesson 4.2: A 2 × 2 grid

**Turn in:** `Systolic2x2.hdl`.

**Allowed parts:** nand2tetris chips and `PE`.

## Background

**Matrix multiplication, as a picture.** Element C\[i\]\[j\] of a product is the dot product of row i of A with column j of B:

```
          B
       ┌─────┐
       │  ┃  │  column j
       │  ┃  │
       └─────┘
  A                C
┌─────┐         ┌─────┐
│━━━━━│ row i → │  ●  │  C[i][j] = Σₖ A[i][k]·B[k][j]
└─────┘         └─────┘
```

The systolic grid lays this picture out in space: PE(i, j) sits exactly where C\[i\]\[j\] belongs, row i of A flows along its row from the left and column j of B flows down its column from the top. Each PE only ever has to compute its own dot product.

**Timing is everything.** The catch is that data takes one clock to hop from a PE to its neighbour. If all rows of A started at the same moment, PE(1, 1) would receive A's k-th element one clock before B's k-th element, and it would multiply the wrong pairs. The fix is to *skew* the inputs: start row i, and column j, a few clocks late, so that matching pairs arrive together. Draw the inputs as a table over time and you get a diagonal wavefront moving through the grid:

```
 clock 1:  ● · ·     clock 2:  ● ● ·     clock 3:  ● ● ●
           · · ·               ● · ·               ● ● ·
           · · ·               · · ·               ● · ·
       (PEs doing useful work, for a 3 × 3 grid)
```

**Pipeline fill and drain.** At the start only the corner PE is busy, and at the end only the opposite corner is: the array *fills* and *drains*, like a pipeline. An n × n array takes 3n − 2 clocks for one product, of which only n carry new data. Real chips hide this by starting the next matrix while the previous one drains, so in steady state every PE does useful work every clock.

**Thinking in time and space at once.** This is the hardest new skill in Module 4: reasoning about where every value is on every clock. Hardware designers draw exactly the kind of table you see in this lesson; it is worth drawing it yourself for the 2 × 2 grid before writing any HDL.

## The idea

Wire four PEs in a square. Row i of A enters from the left on `aᵢ`; column j of B enters from the top on `bⱼ`. PE(i, j) is in row i, column j, and its output is `cij`.

```
        b0        b1
        │         │
a0 ──▶ PE00 ──▶ PE01
        │         │
a1 ──▶ PE10 ──▶ PE11
```

To compute C = A × B, PE(i, j) must see A\[i\]\[k\] and B\[k\]\[j\] **in the same clock**, for k = 0 and 1. A\[1\]\[k\] reaches PE11 after one hop, and B\[k\]\[1\] after one hop from the other side, so row 1 and column 1 have to start one clock late. That's the **skew**:

| clock | a0 | a1 | b0 | b1 | clear |
| --- | --- | --- | --- | --- | --- |
| 1 | A00 | 0 | B00 | 0 | 1 |
| 2 | A01 | A10 | B10 | B01 | 0 |
| 3 | 0 | A11 | 0 | B11 | 0 |
| 4 | 0 | 0 | 0 | 0 | 0 |

PE(i, j) sees its k-th pair at clock i + j + k + 1, so the last PE finishes after clock 4 (3n − 2 clocks for an n × n grid). `clear` pulses on the first clock and reaches every PE at once: the PEs that have no data yet just store 0 × 0.

In this lesson you feed the skewed inputs by hand (the tests do it); lesson 4.3 builds the hardware that skews them for you.

The grader compares all four outputs after every clock, so the timing must match exactly.

## Test it

```
python3 -m grader 4.2
```
