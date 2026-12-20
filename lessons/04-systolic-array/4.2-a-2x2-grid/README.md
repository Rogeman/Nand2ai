# Lesson 4.2: A 2 × 2 grid

**Turn in:** `Systolic2x2.hdl`.

**Allowed parts:** nand2tetris chips and `PE`.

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
