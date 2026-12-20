# Lesson 7.5: Matrix product on the MXU

**Turn in:** `Tensor.matmul` in [`lessons/jack/Tensor.jack`](../../jack/Tensor.jack), rewritten to use the MXU.

## The idea

The MXU multiplies 4 × 4 tiles. A bigger product is a grid of tiles: for C = A × B with A m × k and B k × n, output tile (I, J) is

```
C[I][J] = A[I][0] × B[0][J] + A[I][1] × B[1][J] + …     (each a 4 × 4 tile product)
```

The MXU adds those for you, in its 32-bit accumulators, if you start the first product of each output tile **fresh** (write 1 to the control register) and the rest with **accumulate** (write 2). Then C\[I\]\[J\] is rounded only once, so the results are the same as lesson 7.4's, bit for bit.

```
for each output tile (I, J):
    for each K:
        write tile A[I][K] to MXU A (24640..24655), padding with 0 outside the matrix
        write tile B[K][J] to MXU B (24656..24671)
        write 1 (first K) or 2 (later K) to the control register (24688)
        wait until the control register reads 1
    read MXU C (24672..24687) into C, skipping padded rows and columns
```

To reach the device from Jack, use an `Array` whose base is the MXU's address: `let mx = 24640;` then `mx[48]` is the control register and `mx[32 + 4*i + j]` is C\[i\]\[j\]. Writing through `that` goes straight to the device, like `Memory.poke` but cheaper.

**The budget.** The grader multiplies 16 × 64 by 64 × 16 and counts VM commands (a call to an OS function counts as one). Your software loop from 7.4 needs about 4 million; the budget is **1.2 million**, including the test program's own work. A straightforward tiled version fits comfortably; most of its time is spent moving data in and out of the MXU, not waiting for it.

## Test it

The results are checked against the reference as in 7.4, then the budget.

```
python3 -m grader 7.5
```
