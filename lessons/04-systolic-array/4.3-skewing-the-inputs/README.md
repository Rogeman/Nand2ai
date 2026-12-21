# Lesson 4.3: Skewing the inputs

**Turn in:** `Skew4.hdl`.

**Allowed parts:** nand2tetris chips.

## Background

**Delay lines.** A chain of registers is the simplest form of memory over time: whatever goes in at one end comes out k clocks later at the other. Hardware engineers call it a delay line or *shift register* (you built a cousin of it in the LFSR of lesson 3.4). It costs one register per clock of delay and no logic at all.

```
 r0 ─────────────────────────────► s0   (0 clocks)
 r1 ──[R]────────────────────────► s1   (1 clock)
 r2 ──[R]──[R]───────────────────► s2   (2 clocks)
 r3 ──[R]──[R]──[R]──────────────► s3   (3 clocks)
```

**Turning rectangles into diamonds.** The skew from lesson 4.2 turns a matrix, which software thinks of as a rectangle of numbers, into the diagonal stream the systolic array needs. Putting a triangle of registers in front of the array means the rest of the system can stay simple: memory hands over a whole column (or row) per clock, in plain order, and the hardware takes care of the choreography. Real systolic accelerators have exactly this kind of *data setup* logic at their edges, along with similar de-skewing logic on the output side when results flow out of the array.

**Why not let software do it?** Software could write the skewed pattern directly. But that would push timing details of one particular array size into every program that uses it, and the program would have to change whenever the hardware does. Keeping it in hardware is an example of a principle that comes back in Modules 5 and 6: a clean interface hides the messy details, so the layers above can stay simple. The cost is small: six registers here, and n(n−1)/2 per edge for an n × n array.

**Registers as wires in time.** Notice that a register in this chip doesn't compute anything; it only moves a value from one clock to the next. In high-speed chip design, many registers exist only for this reason, to line up signals that travel different distances so that they meet on the same clock edge.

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
