# Lesson 6.4: VM commands

**Turn in:** your VM translator, extended for Hack-AI, set as `"vm_translator"` in `toolchain.json`.

## Background

**Why a virtual machine?** Nand2tetris compiles Jack in two steps: the compiler turns Jack into VM code for an imaginary stack machine, and the VM translator turns that into Hack assembly. The VM layer means the compiler doesn't need to know anything about Hack registers or memory layout, and porting to a new machine only means writing a new VM translator. Real systems use exactly the same idea: Java bytecode, .NET's CIL, WebAssembly and LLVM's intermediate representation all sit between languages and hardware.

**Adding operations to an intermediate language.** When new hardware appears, the intermediate layer has to learn about it too, or the compiler above can never use it. Here that means six new VM commands that map almost one-to-one onto the new instructions. In real compilers this is called adding an *intrinsic*: an operation the compiler treats as built in, which lowers to a specific hardware instruction. LLVM has hundreds of them, for vector operations, matrix tiles and AI dot products, and machine-learning compilers like XLA and TVM have intermediate languages built entirely from tensor operations.

```
 Jack:       Fixed.mul(a, b)
 VM:         push a / push b / fmul
 Assembly:   @SP / AM=M-1 / D=M / A=A-1 / M=FMUL(D,M)
 Machine:    1101000000001000 ...
```

**Stack machines.** The VM is a stack machine: operations take their inputs from the top of a stack and push their result back. Stack machines make compilers simple, because expressions turn into code by a straightforward walk of the expression tree. Real hardware is usually register-based for speed, so the translator's job is to map stack operations onto registers and memory efficiently.

**The comparison bug.** The note about `lt` and `gt` is a classic. Testing x < y by computing x − y and checking the sign is only correct when the subtraction doesn't overflow. With 16-bit numbers far apart in opposite directions, it does, and the sign flips. Real compilers and CPUs avoid this with dedicated signed-comparison logic (on x86, the overflow flag is combined with the sign flag for exactly this reason). In fixed-point AI code large values are common, so this edge case actually matters here.

## The idea

The VM language gets six new commands, one per AI instruction:

| Command | Stack before → after | Result |
| --- | --- | --- |
| `fmul` | x, y → r | r = FMUL(x, y) (y was on top) |
| `relu` | x → r | ReLU(x) |
| `exp` | x → r | eˣ |
| `recip` | x → r | 1/x |
| `rsqrt` | x → r | 1/√x |
| `rand` | → r | the next random number |

Each one translates to a handful of instructions. For example `relu` works on the top of the stack in place:

```
@SP
A=M-1
M=RELU(M)
```

**Check your `lt` and `gt`.** Many nand2tetris translators compute `x - y` and jump on its sign. That's wrong when x and y have different signs and are far apart: 30000 − (−30000) overflows to a negative number, so `30000 < -30000` comes out true. The VM language means the exact signed comparison, as the VM Emulator does, and from module 7 on your Jack code compares big Q8.8 numbers all the time (a softmax maximum, a 32-bit carry). Compare the signs first, and subtract only when they're the same. The tests include such pairs.

## Test it

The grader translates `AIStack.vm` and freshly generated programs (mixing the new commands with arithmetic and the `temp` segment) with your translator, assembles them with your assembler, runs them with SP = 256 and checks SP, the stack and the `temp` segment. As in the nand2tetris stack tests, a single `.vm` file is translated without bootstrap code. The random-number generator starts from its reset seed, 0xACE1.

```
python3 -m grader 6.4
```
