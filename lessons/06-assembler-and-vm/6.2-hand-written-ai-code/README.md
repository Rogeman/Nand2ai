# Lesson 6.2: Hand-written AI code

**Turn in:** `Dot4.asm`.

## Background

**Your first AI program.** A dot product is the inner loop of every neural network. Writing it by hand in assembly makes you feel, instruction by instruction, what the machine actually does: load an input, load a weight, multiply, add to a running sum, move on.

```
 sum ← 0
 for k in 0..3:
     sum ← sum + FMUL(x[k], w[k])
```

**Unrolling.** With only four terms you don't need a loop at all: you can write the four multiply-adds one after another. Compilers do this automatically and call it *loop unrolling*. It removes the counter, the comparison and the jump, at the cost of longer code. High-performance AI kernels unroll aggressively, because in the inner loop of a matrix product even one wasted instruction per iteration is expensive.

**Precision, again.** This program rounds each product separately and adds in 16 bits, which is exactly what lesson 2.3 warned about: errors that could have cancelled in a wide accumulator are baked in one by one, and a large intermediate sum could overflow. Real hand-written kernels for CPUs without a fused multiply-add face the same choice. The fix, accumulating at higher precision and rounding once, is what the MXU does in the next lesson.

**Counting cycles.** Hack executes one instruction per clock, so the length of your program is its running time. A 20-instruction dot product of 4 terms is about 5 instructions per multiply-add. Compare that with the MXU's 64 multiply-adds in 10 cycles, and you see why specialised hardware exists. Real performance engineers count instructions per useful operation in exactly this way, and it's a good habit to start now.

**Hand-written assembly in real AI.** Most AI code is written in Python, but the innermost kernels of libraries like BLAS, oneDNN or the CUDA math libraries are often written in assembly or close to it, by people who count every cycle. The small program you write here is the same kind of code, at toy scale.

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
