# Lesson 4.4: The full array

**Turn in:** `SystolicArray4x4.hdl`.

**Allowed parts:** nand2tetris chips, `PE`, `Skew4` and `Systolic2x2`.

## Background

**From 4 to 16 multiplications per clock.** Wire sixteen PEs into a grid, put a delay line on two of its edges, and you have the computational core of a TPU at toy scale. Count the work: a 4 × 4 by 4 × 4 product needs 4³ = 64 multiplications. One MAC would need 64 clocks. The array needs 10, and if products are streamed back to back, a new one can start every 4 clocks, which is 16 multiplications per clock: one per PE.

**Scaling.** The beauty of a systolic array is that it scales by copy and paste. Real arrays are 128 × 128 (16,384 MACs) or 256 × 256 (65,536 MACs). An n × n array:

| | Grows like | For n = 4 | For n = 256 |
| --- | --- | --- | --- |
| MACs (work per clock) | n² | 16 | 65,536 |
| Inputs per clock (memory traffic) | 2n | 8 | 512 |
| Reuse of each fetched number | n | 4 | 256 |

The work grows as n² while the data that has to come in from memory grows only as 2n. That ratio, called **arithmetic intensity**, is the whole point: bigger arrays do more computation per byte fetched, which is how they climb over the memory wall.

**Why everything becomes a matrix product.** Because this hardware is so efficient, the whole field reshapes its problems to fit it. A fully connected layer is a matrix product. Attention is two matrix products. A convolution can be rewritten as one (the "im2col" trick). Even processing one input at a time is wasteful on a big array, which is why models are run on *batches* of inputs: stacking inputs turns many vector products into one matrix product. When people say AI is "matrix multiplication at scale", this array is what they mean.

**Large matrices.** Real models have matrices with thousands of rows. They don't fit in the array, so software cuts them into array-sized *tiles* and feeds them through one after another, adding partial results together. The next lesson adds exactly the feature that makes this tiling work.

## The idea

Sixteen PEs in a 4 × 4 grid, with a `Skew4` on the left edge (for A) and one on the top edge (for B). Now the array takes plain, unskewed input:

| clock | a0 … a3 | b0 … b3 | clear |
| --- | --- | --- | --- |
| 1 | column 0 of A | row 0 of B | 1 |
| 2 | column 1 of A | row 1 of B | 0 |
| 3 | column 2 of A | row 2 of B | 0 |
| 4 | column 3 of A | row 3 of B | 0 |
| 5 … 10 | 0 | 0 | 0 |

After the 10th clock (3 × 4 − 2), output `cij` holds (A × B)\[i\]\[j\], computed as a Q16.16 sum of exact products and rounded once to Q8.8. It stays there as long as zeros keep flowing in.

**Why column t of A at clock t?** Row i of the array needs A\[i\]\[0\], A\[i\]\[1\], … in order. At clock t every row gets its t-th element, and that is column t. B is the mirror image: column j needs B\[0\]\[j\], B\[1\]\[j\], …, so at clock t the array gets row t.

The array does 64 multiplications in 10 clocks. A single MAC would need 64. As the arrays grow (a TPU's is 128 × 128 or larger) the speed-up approaches n².

<details>
<summary>Hint</summary>

`Systolic2x2` doesn't help here: the PEs at the edges of each 2 × 2 block must pass data into the next block, and `Systolic2x2` doesn't expose `aOut` and `bOut`. Write out the 16 PEs; name the wires by position (for example `a12` = `aOut` of PE(1, 2)) and the HDL almost writes itself.
</details>

## Test it

```
python3 -m grader 4.4
```
