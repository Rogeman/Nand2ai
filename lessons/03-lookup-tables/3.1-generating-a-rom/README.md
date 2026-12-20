# Lesson 3.1: Generating a ROM

**Turn in:** `lutgen.py` and the `SquareLUT.hdl` it generates.

**Allowed parts in generated chips:** nand2tetris chips.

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
