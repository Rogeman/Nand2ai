# Lesson 12.4: Final submission

**Turn in:** your Jack OS in [`os/`](os/), plus everything you've already built.

## Background

**The whole stack.** This lesson runs every layer you built, from the bottom up:

```
 names invented on screen          ← 12.1–12.3 decoding and sampling
 Transformer model in Jack         ← Modules 9–10
 Tensor / Fixed libraries          ← Module 7
 your compiler, VM translator,     ← Module 6 + nand2tetris
   assembler, OS
 Hack-AI instruction set           ← Modules 5–6
 CPU + MXU (systolic array)        ← Modules 4–5
 MAC, LUTs, LFSR, Q8.8 arithmetic  ← Modules 1–3
 NAND gates                        ← nand2tetris
 trained, quantized weights        ← Module 11 (built off-line)
```

Real AI systems have exactly these layers: silicon designed around matrix multiplication, an instruction set with AI extensions, compilers (XLA, Triton, TensorRT) that map models to it, libraries of tensor kernels, the model, and a decoding loop on top. Each layer is built by different teams, and the contract between them is what makes it work.

**Why the grader uses *your* tools.** Every layer must be correct on its own *and* agree with the layers above and below. A compiler that's slightly wrong may pass its own tests and still break the final program. Building the final program entirely with your own toolchain is the integration test that checks those contracts. Real chip companies do the same: before tape-out, the real software stack is run on a simulation of the chip.

**Code size.** The 32K-word ROM is a hard limit, and fitting a Transformer, an OS and libraries into it forces the same trade-offs real compilers face for embedded devices and AI accelerators: sharing code instead of inlining, special-casing common instructions, removing unreachable functions (*dead-code elimination*). On-device AI on phones and microcontrollers deals with tight memory budgets all the time.

**Speed, honestly.** About 60 million cycles per character sounds like a lot, and it is. Most of it goes to software multiplication and to moving data to and from the MXU, the same bottleneck as the memory wall from Module 4. Real accelerators win by keeping data on the chip, multiplying in hardware at every stage and running thousands of MACs in parallel. Your machine shows *why* those choices matter, because you can see where every cycle goes.

**What you've built.** From NAND to a machine that writes, every step is yours and every step is understandable. Real LLMs are vastly bigger, but they are not different in kind: more layers, wider vectors, more data and far more hardware, built from the same pieces you now know from the inside.

## The idea

This is the end of the road: no more simulators standing in for your work. The grader:

1. **Builds the program with your toolchain.** It compiles your whole [`lessons/jack/`](../../jack/) library and your OS with *your* Jack compiler, adds the course's `Main` (which calls `Generate.run(2)`) and a text-free `Output`, translates everything with *your* VM translator, bootstrap included, and assembles it with *your* assembler.
2. **Boots your ComputerAI.** Your `ComputerAI.hdl` from lesson 5.5, with your CPU and MXU inside, runs the first 3,000 clock cycles of that program, and all of RAM must match the reference machine.
3. **Lets it write.** It runs the program to the end on the Hack-AI emulator, with your `lessons/python/weights.rom` in the WeightROM and a key held down. The words in the RAM log must be exactly the ones the bit-exact reference model writes with your weights, for two different keys.

When it passes, a computer you built from NAND gates, running code from compilers you wrote, is inventing names with a model you trained.

## What goes in `os/`

The Jack OS from your nand2tetris project 12, as `.jack` files (compiled with your compiler) or `.vm` files. The program uses `Sys`, `Memory`, `Math`, `Array` and `Keyboard`, and `String` if your code does. `Output` is replaced by the course's version, which prints nothing: the words are checked in the RAM log, and the real Output's font tables would cost thousands of words of ROM.

If your copy of the nand2tetris software suite includes the OS as `.vm` files (in `tools/OS`), you may use those instead of yours.

## Fitting in 32K

Hack-AI's ROM holds 32,768 instructions. The grader keeps only the functions your program can reach from `Sys.init`, and the course's solution then needs about 27,000 words. If yours is too big:

- **Shared call and return code** is the biggest saving: emit the long `call` and `return` sequences once, as subroutines, and jump to them.
- **Shorter common cases**: `push constant 0` and `1`, `push`/`pop` to `temp` and `pointer` without address arithmetic, comparisons through one shared routine.
- **Trim your library**: helpers you don't use anymore still cost ROM if anything reaches them.

## Speed

Each character takes about 60 million clock cycles in the course solution, mostly `Math.multiply` and moving numbers in and out of the MXU. The grader's emulator does about 20 million cycles a second, so this lesson takes a minute or two to grade. On a real Hack at, say, 10 MHz, each name would take about a minute. That's slow, but it works.

## Test it

```
python3 -m grader 12.4
```
