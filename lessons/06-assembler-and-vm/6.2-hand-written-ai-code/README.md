# Lesson 6.2: Hand-written AI code

**Turn in:** `Dot4.asm`.

## The idea

The simplest piece of a neural network, written by hand: a 4-term dot product with the new `FMUL` instruction.

```
RAM[108] = x₀w₀ + x₁w₁ + x₂w₂ + x₃w₃
x in RAM[100..103], w in RAM[104..107], all Q8.8
```

Each product is `FMUL` (rounded down, saturated); the sum is plain 16-bit addition, as on the ALU. End with the usual infinite loop.

Compare this with the MAC from lesson 2.4: there, the products were added in 32 bits and rounded once. Here each product is rounded on its own, so the result can differ from the MAC's in the last bit or two. The next lesson uses the MXU, which works like the MAC.

The whole program is about 20 instructions. Try writing it with one `FMUL` and one `M=D+M` per term.

## Test it

The grader assembles your program with your assembler (lesson 6.1), runs it with hidden inputs and checks RAM\[108\]. The limit is 2,000 clock cycles.

```
python3 -m grader 6.2
```
