# Lesson 6.3: Driving the MXU

**Turn in:** `MatTile.asm`.

## Background

**The accelerator programming model.** Every program that uses an accelerator, from a CUDA kernel launch on a GPU to a TPU running a model, follows the same four steps:

```
   host memory                    device
  ┌───────────┐   1. copy in    ┌───────────┐
  │  A, B     │ ──────────────► │  buffers  │
  │           │   2. start      │           │
  │           │ ──────────────► │  compute  │
  │           │   3. wait       │           │
  │           │ ◄────────────── │  done?    │
  │  C        │   4. copy out   │           │
  │           │ ◄────────────── │  result   │
  └───────────┘                 └───────────┘
```

In CUDA these steps have names: `cudaMemcpy` to the device, a kernel launch, `cudaDeviceSynchronize`, `cudaMemcpy` back. Your program is the bare-metal version of that sequence.

**Where the time goes.** This lesson makes a point that dominates real AI systems engineering: the arithmetic is fast and the data movement is slow. Your MXU finishes 64 multiplications in 10 cycles, but moving 48 words through the CPU takes about 200 instructions. That's a 20× overhead. In real systems the ratio can be just as bad: a GPU can multiply far faster than data can cross the PCIe bus from the CPU, which is why models are loaded onto the GPU once and kept there.

**Ways real systems fight it.**

- **DMA (direct memory access):** a small engine that copies blocks of memory to and from the device without the CPU executing an instruction per word.
- **Keeping data on the device:** if the output of one matrix product is the input of the next, leave it in the accelerator's memory instead of copying it back and forth.
- **Overlapping:** copy the next tile in while the current one is computing (double buffering).
- **Bigger local memories:** the TPU's 24 MB of on-chip buffer exists so that intermediate results rarely leave the chip.

Your machine has none of these, which makes the cost visible. Lesson 7.5 uses the second trick in software.

**Busy-waiting.** Step 3 is a loop that reads the control word until it says "done". This *busy-wait* or *polling loop* wastes cycles but is simple and predictable. Operating systems usually prefer interrupts, which let the CPU do something else, but for very short waits, like the MXU's 10 cycles, polling is actually the faster choice, and real drivers use it too.

## The idea

Your first program for the accelerator. It does what every AI library does underneath: copy operands to the device, start it, wait, copy the result back.

```
A in RAM[200..215]   A[i][k] at 200 + 4i + k
B in RAM[216..231]   B[k][j] at 216 + 4k + j
C to RAM[232..247]   C[i][j] at 232 + 4i + j
```

1. Copy the 16 words of A to `MXU` … `MXU+15` and the 16 words of B to `MXU_B` … `MXU_B+15`.
2. Write 1 to `MXU_CTRL` (a fresh product).
3. Loop until `MXU_CTRL` reads 1 (done).
4. Copy `MXU_C` … `MXU_C+15` to RAM\[232..247\].

Results must match the MXU exactly (exact products summed in 32 bits, rounded once), so computing C with `FMUL` instead won't pass. Reading C before `done` gives 0.

Count where the time goes: the MXU needs 10 cycles for 64 multiplications, but moving 48 words in and out costs about 200 instructions. Moving data, not arithmetic, is the bottleneck, which is why real accelerators have big local memories and why lesson 7.5 keeps data on the device as long as it can.

## Test it

```
python3 -m grader 6.3
```
