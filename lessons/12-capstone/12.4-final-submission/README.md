# Lesson 12.4: Final submission

**Turn in:** your Jack OS in [`os/`](os/), plus everything you've already built.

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
