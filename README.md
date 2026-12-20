# nand2AI

**Build an AI computer from first principles.** nand2AI picks up where [nand2tetris](https://www.nand2tetris.org) ends. It extends your Hack computer, gate by gate, into a small AI machine, and finishes with a tiny language model that generates text on hardware you built from NAND gates.

The course is 58 short lessons in 12 modules. Every lesson ends with one deliverable, and an autograder tests it.

> **Status:** all 12 modules are built: every lesson has a README, starter files and automatic tests. The [course outline](docs/course.md) is the overview.

## What you build

| Part | Modules | You end up with |
| --- | --- | --- |
| I: Hardware | 1 to 5 | Fixed-point multiplier, MAC unit, lookup tables, a systolic matrix unit, the Hack-AI CPU |
| II: Software stack | 6 to 8 | Assembler and VM extensions, a tensor library in Jack, autograd that trains XOR on-chip |
| III: Models | 9 to 12 | Attention, a transformer block, offline training and quantization, a tiny GPT that invents names on your Hack-AI |

## Getting started

You need Python 3.10 or newer. The grader has no dependencies until module 11, which needs NumPy (`pip install numpy`).

1. **Make your own copy.** Forks of this repo are public, so to keep your solutions private, create a new private repository and push a clone of this one to it. Please don't publish solutions, for the same reason nand2tetris asks.
2. **Clone it** and see where you are:

   ```
   python3 -m grader
   ```

3. **Start at** [`lessons/01-fixed-point/1.1-q88-by-hand`](lessons/01-fixed-point/1.1-q88-by-hand). Read the lesson's README, fill in the stub, and grade it:

   ```
   python3 -m grader 1.1
   ```

4. **Push.** GitHub Actions runs the same grader on every push and puts a summary on the run's page.

Prerequisite: nand2tetris projects 1 to 12. Part I uses the nand2tetris chips (`And16`, `Add16`, `Mux16`, ...) as builtin parts. Part II extends your own assembler, VM translator and Jack compiler, in any language: tell the grader how to run them in [`toolchain.json`](toolchain.json) (see lesson 6.1). The capstone also uses your Jack OS.

## How grading works

**Chips** (Part I) go through the same checks:

1. **Interface:** chip name and pins match the stub.
2. **Parts:** only the chips the lesson allows. Typically that's the nand2tetris chips plus your own chips from earlier lessons.
3. **Public tests:** the vectors in the lesson's `.tst`/`.cmp` files.
4. **Hidden tests:** fresh random vectors each run (exhaustive where that's cheap), checked against the reference model in [`grader/reference.py`](grader/reference.py). Every result must match bit for bit.

**Software** (Parts II and III) is built with your own toolchain and run in the grader's Hack-AI CPU emulator or VM emulator. Jack lessons run a course test program against your classes in [`lessons/jack/`](lessons/jack/) and compare every output with the same program run on the course's reference classes. Module 11's Python in [`lessons/python/`](lessons/python/) is checked against a float reference, a numerical gradient check and loss targets.

Later lessons use your own earlier work. If an earlier chip or Jack function isn't finished, the grader uses the course's reference version so you aren't blocked. If a lesson fails only because of an earlier piece of yours, the grader names it.

The grader includes its own simulator for nand2tetris HDL ([`grader/hdl.py`](grader/hdl.py)), with the same rules as the official one: buses up to 16 bits, no subscripted internal pins, no combinational loops. The lesson `.tst`/`.cmp` files are in the official format, so you can also step through your chips in the nand2tetris Hardware Simulator. When the two disagree, the course grader is the one that counts.

Each run prints a seed. `python3 -m grader 1.3 --seed 12345` repeats exactly the same hidden tests.

## Repository layout

```
docs/course.md        the full course outline (all 12 modules)
lessons/              one folder per lesson: README, stubs, public tests
  jack/               your Jack library (modules 7 to 12)
  python/             your training code (module 11)
data/                 the word list the model learns from
toolchain.json        how to run your assembler, VM translator and Jack compiler
grader/
  hdl.py              HDL parser and simulator
  builtins.py         nand2tetris chips and reference chips, in Python
  reference.py        bit-exact Q8.8 arithmetic, lookup tables and LFSR
  refchips.py         reference versions of the course's chips
  hackemu.py, vm.py   Hack-AI CPU emulator and VM emulator (with the Jack OS)
  qops.py, qmodel.py  bit-exact Q8.8 tensor operations and the model
  fmodel.py           the model in floating point (NumPy)
  jackref*.py         reference versions of the course's Jack classes
  harness/            the test programs of the Jack lessons
  specs*.py           what each lesson delivers and how it's tested
  runner.py, soft.py, pygrade.py, capstone.py   grading logic
tests/                tests for the grader itself
```

Maintainers: after changing test vectors in `grader/specs_hw.py`, run `python3 -m grader --regen` to rewrite the `.tst`/`.cmp` files, then `python3 -m grader --selftest`. The Jack test programs in `grader/harness/<lesson>/` are shipped as `Main.jack` plus the `Main.vm` it compiles to; after editing a `Main.jack`, recompile it with a working Jack compiler and commit both files.

## Credits

nand2AI builds on *The Elements of Computing Systems* and the nand2tetris course by Noam Nisan and Shimon Schocken. It is an independent project and is not affiliated with or endorsed by them.

Released under the MIT License.
