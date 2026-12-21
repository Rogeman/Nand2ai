# Lesson 2.2: A wide register

**Turn in:** `Register32.hdl`.

**Allowed parts:** nand2tetris chips, including the clocked ones (`DFF`, `Bit`, `Register`).

## Background

**State.** Everything you built in Module 1 is *combinational*: the outputs are a pure function of the inputs right now. A neuron that adds up its inputs one at a time has to *remember* its running total from one step to the next. Memory in digital hardware means a clock and flip-flops, exactly as in nand2tetris project 3.

```
         ┌──────────────┐
  in ───►│              │
 load ──►│  Register32  ├───► out
         │              │
         └──────▲───────┘
              clock
```

On every clock edge the register either keeps its value or takes a new one. Between edges its output is rock steady, no matter how the inputs wobble. This is what makes it safe to build loops in hardware: the output of an adder can feed back into its own input *through a register*, because the register breaks the loop into one step per clock.

**Registers in AI chips.** An AI accelerator is mostly multipliers, but right behind every multiplier sits a register. In Module 4's systolic array every processing element is a multiplier, an adder and a few registers, and the whole chip marches forward one step per clock. Real chips also have *pipeline registers* that split long calculations into stages, so the clock can run fast: each stage only has to finish its small piece of work before the next edge.

**Why wide?** The register holds the *accumulator*, the running sum of a neuron. That sum is built from exact Q16.16 products, so it is 32 bits wide. In real accelerators the accumulator is almost always wider than the inputs: 8-bit inputs feed 32-bit accumulators. The width is chosen so that adding up hundreds or thousands of products cannot overflow along the way. Lesson 2.4 shows a concrete example.

**Reading clocked tests.** The new skill in this lesson is reading a test that moves through time. Each row of the `.cmp` file is a snapshot taken right after a clock edge. If you think "inputs during cycle t → outputs at the start of cycle t+1", the tables will make sense.

## The idea

A Q8.8 product is a 32-bit Q16.16 number, and a sum of products must stay 32 bits until the very end (lesson 2.4 shows why). So the accumulator needs a 32-bit register. Pins are at most 16 bits wide, so the value travels on two buses, `Hi` and `Lo`, as in Module 1.

```
if load(t) then out(t+1) = in(t)
           else out(t+1) = out(t)
```

This is a short lesson: two `Register`s sharing one `load`. Its real job is to get you comfortable with clocked tests before the MAC. Read the [module README](../README.md) on how a clocked test steps through time, then look at `Register32.cmp`: the `time` column counts clock cycles, and each row shows the outputs right after that cycle's clock edge.

## Test it

```
python3 -m grader 2.2
```
