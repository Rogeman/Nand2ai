# Lesson 7.1: Compiler intrinsics

**Turn in:** your Jack compiler, extended, set as `"jack_compiler"` in `toolchain.json` (see [Module 6](../../06-assembler-and-vm/README.md)).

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
