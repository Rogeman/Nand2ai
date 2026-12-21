# Lesson 7.1: Compiler intrinsics

**Turn in:** your Jack compiler, extended, set as `"jack_compiler"` in `toolchain.json` (see [Module 6](../../06-assembler-and-vm/README.md)).

## Background

**Why climb to a high-level language?** You could write a transformer in Hack assembly, but it would be tens of thousands of lines, nearly impossible to debug, and tied to one machine forever. Every real AI system is written in a high-level language and relies on compilers and libraries to reach the hardware. The trick is getting the high-level code to use special instructions without losing their speed.

**Intrinsics.** An *intrinsic* is a function that looks like an ordinary call in the source language, but that the compiler recognises by name and replaces with one or a few machine instructions. C and C++ programmers use them constantly: `_mm256_fmadd_ps` on x86 becomes a single vector fused multiply-add instruction, and Arm's `vdotq_s32` becomes a single 8-bit dot-product instruction. The programmer gets readable code and the hardware gets exactly the instruction it was built for.

```
 source:     let y = Fixed.mul(a, b);
                         │
     ordinary call       │        intrinsic
 ┌───────────────────────┴──────────────────────────┐
 │ push a; push b;                push a; push b;   │
 │ call Fixed.mul 2               fmul              │
 │ (save frame, jump, run body,                     │
 │  restore frame, return)                          │
 └──────────────────────────────────────────────────┘
       ~60 VM commands                1 VM command
```

**Why it matters so much.** The cost of a function call (saving the return address and frame, jumping, restoring, returning) is fixed, and it doesn't depend on how little work the function does. For a one-instruction operation like a fixed-point multiply, the call overhead is almost all of the cost. In the inner loop of a matrix product, run hundreds of thousands of times, removing it is the difference between a program that finishes and one that doesn't. Real compilers go further and *inline* small functions of all kinds for the same reason.

**The stack of layers, completed.** After this lesson, a single line of Jack reaches all the way down to the multiplier you built in Module 1:

```
 Jack ──► compiler ──► VM ──► VM translator ──► assembly ──► assembler ──► machine code ──► FMul chip
```

That's the whole point of Part II: each layer was extended just enough to pass the new operation through, and nothing else had to change.

**Machine-learning compilers.** Modern AI frameworks have their own compilers (XLA for TPUs and JAX, TorchInductor in PyTorch, TVM, MLIR) that do this pattern-matching on a much grander scale: they recognise whole subgraphs, like "matrix multiply, add bias, apply ReLU", and replace them with a single fused kernel for the target accelerator.

## The idea

In Jack, an AI operation looks like a function call: `let y = Fixed.mul(a, b);`. Compiled the ordinary way, that is a `call Fixed.mul 2` and a whole function that can only be written in assembly. Real compilers treat such functions as **intrinsics**: they recognise the name and emit the single instruction instead. Make yours do that for six calls:

| Jack | VM |
| --- | --- |
| `Fixed.mul(a, b)` | push a, push b, `fmul` |
| `Fixed.relu(x)` | push x, `relu` |
| `Fixed.exp(x)` | push x, `exp` |
| `Fixed.recip(x)` | push x, `recip` |
| `Fixed.rsqrt(x)` | push x, `rsqrt` |
| `Fixed.rand()` | `rand` |

The change is small: where your compiler handles a subroutine call `ClassName.name(...)`, check for class `Fixed` and these names, compile the arguments as usual, and write the command instead of `call`.

A call costs about 30 VM commands of overhead each way; the intrinsic costs one. In an inner loop that runs a hundred thousand times, that is the difference between seconds and minutes.

## Test it

The grader compiles [the test program](../../../grader/harness/7.1/Main.jack) with your compiler, checks that `Main.vm` contains the six commands and no `call Fixed.…`, then runs it and compares its results with the course's.

```
python3 -m grader 7.1
```

The course's VM emulator also accepts `call Fixed.mul 2` and the others, so if you'd rather use the official nand2tetris Jack compiler for the rest of the course, everything except this lesson still works.
