# Lesson 3.1: Generating a ROM

**Turn in:** `lutgen.py` and the `SquareLUT.hdl` it generates.

**Allowed parts in generated chips:** nand2tetris chips.

## Background

**Not everything is multiply and add.** A neural network is mostly dot products, but a few steps need functions that are hard to build from adders: eˣ for softmax, 1/x to divide by a sum, 1/√x for normalisation. Computing them exactly takes many cycles (think of the long division you learned at school, or a series like eˣ = 1 + x + x²/2 + …). Hardware designers have a much older trick: **compute the answers in advance and store them**.

**A ROM is a frozen function.** A read-only memory takes an address and returns the word stored there. If entry i holds f(i), then reading the ROM *is* evaluating f, in one step, with no arithmetic at all. Mathematicians did the same thing for centuries with printed tables of logarithms and sines.

```
 address (n bits) ──► ┌───────────────┐
                      │ entry 0: f(0) │
                      │ entry 1: f(1) │──► out = f(address)
                      │     ...       │
                      └───────────────┘
```

Inside, a ROM is just a multiplexer tree: the address bits steer the choice and the leaves are constants wired to `true` and `false`. A real chip burns those constants into silicon (a *mask ROM*) or into a small memory that is loaded at start-up.

**The cost is size.** A table with n address bits has 2ⁿ entries, so every extra bit of input precision doubles the table. A 16-bit input would need 65,536 entries; an 8-bit one needs 256. Much of the cleverness in this module is about getting accurate answers from small tables, by shrinking the input range first (lessons 3.2 and 3.3).

**Generators, not hand wiring.** No one types 256 constants into HDL by hand. Real hardware teams write scripts that generate repetitive hardware: ROM contents, multiplier trees, register files. Hardware description languages like Verilog and Chisel have whole generator features for this. Your `lutgen.py` is the same idea in miniature, and it is a good habit: the table formula lives in one readable place, and the HDL is a by-product.

**Where real AI chips use tables.** GPUs have special function units that use small tables plus a little interpolation for exp, log, sin and reciprocal square root. Many NPUs implement activation functions such as GELU or sigmoid with lookup tables, because they are cheap and fast. You'll build three of them in the next two lessons.

## The idea

A ROM with 2ⁿ entries is a multiplexer tree whose leaves are constants. For 8 entries it is one `Mux8Way16`; for 64 entries, eight `Mux8Way16`s feeding a ninth; and so on. The address bits choose the path: the low bits pick within the first level of multiplexers, the next bits pick among their outputs.

A constant word goes straight into a pin, as a list of bit ranges:

```
// 0x00F1 = 0000 0000 1111 0001
a[0]=true, a[1..3]=false, a[4..7]=true, a[8..15]=false
```

## What to write

In `lutgen.py`, implement

```python
def rom_hdl(name: str, values: list[int]) -> str
```

It returns the full HDL text of a chip called `name` with

```
IN address[n];
OUT out[16];
```

where `len(values)` = 2ⁿ, between 2 and 256, and `out` = `values[address]`. Values are 16-bit unsigned words (0 to 65535).

Then run

```
python3 lutgen.py
```

It writes `SquareLUT.hdl` (entry i = i², 16 entries) into this folder. In lessons 3.2 and 3.3 you add three more tables to the same script.

The grader checks the `SquareLUT.hdl` you generated, and it also calls your `rom_hdl` with hidden tables of other sizes and checks every entry of the chips it returns. So the generator must work for any size, not just 16.

<details>
<summary>Hint</summary>

Build the tree level by level. Start with a list of 2ⁿ leaves (constants). While more than one item is left, group them by 8 (`Mux8Way16`, 3 address bits), by 4 (`Mux4Way16`, 2 bits) or by 2 (`Mux16`, 1 bit), give each group's output a fresh internal name, and move up to the next address bits. The last multiplexer drives `out`.
</details>

## Test it

```
python3 lutgen.py
python3 -m grader 3.1
```
