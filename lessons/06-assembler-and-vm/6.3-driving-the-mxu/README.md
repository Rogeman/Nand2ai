# Lesson 6.3: Driving the MXU

**Turn in:** `MatTile.asm`.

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
