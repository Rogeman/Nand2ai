# Lesson 4.3: Skewing the inputs

**Turn in:** `Skew4.hdl`.

**Allowed parts:** nand2tetris chips.

## The idea

Feeding a systolic array by hand means delaying row i of A by i clocks (and column j of B by j clocks). In hardware that's a delay line: a chain of registers.

```
s0 = r0                 (no delay)
s1 = r1 one clock ago   (1 register)
s2 = r2 two clocks ago  (2 registers)
s3 = r3 three clocks ago (3 registers)
```

Six registers in all. With a `Skew4` in front of each edge of the array, you can feed A one column at a time and B one row at a time, all lanes together, and the skew happens on its own.

<details>
<summary>Hint</summary>

HDL has no plain wire from an input pin to an output pin. For `s0`, pass `r0` through any chip that leaves it unchanged, such as `Or16` with `false`.
</details>

## Test it

```
python3 -m grader 4.3
```
