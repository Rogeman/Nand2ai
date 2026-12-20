# Lesson 4.4: The full array

**Turn in:** `SystolicArray4x4.hdl`.

**Allowed parts:** nand2tetris chips, `PE`, `Skew4` and `Systolic2x2`.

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
