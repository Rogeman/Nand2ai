# Lesson 5.2: The extended ALU

**Turn in:** `ALUAI.hdl`.

**Allowed parts:** nand2tetris chips and your Module 1 to 3 chips.

## Background

**What an ALU is for.** The arithmetic logic unit is the part of the CPU that actually computes. The nand2tetris ALU is famously minimal: six control bits combine a handful of tricks (zero, negate, add, and) into eighteen useful functions. Every other operation, including multiplication, is left to software. That's why multiplying on original Hack is a loop of additions taking hundreds of cycles.

**Hardware or software?** Every ISA designer faces the same question for every operation: put it in hardware (fast, but costs area and power for every chip, whether it's used or not), or leave it to software (free in hardware, but slow). The answer depends on how often programs need it. Early microprocessors had no multiply instruction at all; once multiplication became common enough, every CPU got a hardware multiplier. AI workloads have pushed the same decision for fused multiply-add, exponentials, reciprocal square roots and low-precision dot products, which is why modern CPUs and GPUs have instructions for all of them.

```
          x (D)   y (A or M)
            │        │
     ┌──────┴────────┴──────┐
     │  Hack ALU   AI ops   │  ◄── ai, op, srcD
     │  (+,−,&,|)  (FMUL,   │
     │             RELU,EXP,│
     │             RECIP,...│
     └──────────┬───────────┘
                ▼
          out, zr, ng
```

**Keeping it combinational.** The ALU must give its answer within one clock cycle and hold no state of its own; it's pure combinational logic between registers. That's why the random-number generator, which has state, lives outside it in the CPU and is fed in as an input. Real CPUs make the same split: state lives in registers, computation lives in between.

**Area is the price.** Your new ALU is many times larger than the original, almost all of it in the multiplier and the tables. This is exactly the trade real chip designers weigh. A smartphone processor spends a significant fraction of its die on its AI engine because the workloads justify it. A tiny microcontroller doesn't, and runs its neural networks slowly in software.

**Flags for free.** Because `zr` and `ng` describe every result, the existing Hack jump instructions work on AI results with no extra hardware: "jump if the ReLU output is zero" just works. Reusing existing mechanisms like this is how ISA extensions stay small.

## The idea

The new operations live next to the Hack ALU and share its inputs and outputs. When `ai` = 0, `ALUAI` must be indistinguishable from the Hack ALU (the grader reruns the original ALU tests). When `ai` = 1, `op` picks an AI operation:

| op | out |
| --- | --- |
| 0 | `FMul(x, y)` |
| 1 | `ReLU16(u)` |
| 2 | `ExpLUT(u)` |
| 3 | `RecipLUT(u)` |
| 4 | `RSqrtLUT(u)` |
| 5 | `rnd` |
| 6, 7 | 0 |

where u = x if `srcD` = 1, else y. In the CPU, x is D and y is A or M, as in Hack.

`zr` and `ng` describe `out` in both modes (out = 0, out < 0), so jumps work on AI results too.

`rnd` is an input, not a chip inside the ALU: the random-number generator has state, and an ALU must stay combinational. The CPU (lesson 5.3) owns the `LFSR16` and feeds its output in here.

This is where the cost of the new instructions shows: the original ALU is a few dozen gates; `FMul` alone is several hundred, and the lookup tables add hundreds more.

## Test it

```
python3 -m grader 5.2
```
