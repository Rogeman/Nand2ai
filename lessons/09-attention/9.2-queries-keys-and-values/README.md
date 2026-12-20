# Lesson 9.2: Queries, keys and values

**Turn in:** `Attention.new`, `qkv`, `q`, `k` and `v` in [`lessons/jack/Attention.jack`](../../jack/Attention.jack).

## The idea

Attention gives every position three new vectors, each a matrix product of its input row with a learned D × D weight matrix:

- the **query** q = x·W_Q: what this position is looking for;
- the **key** k = x·W_K: what this position offers to the others;
- the **value** v = x·W_V: what it hands over if someone attends to it.

For a whole n × D input that's three calls to `Tensor.matmul`, giving three n × D tensors Q, K and V.

`Attention.new(wq, wk, wv, wo)` keeps the four weight tensors (W_O is used in lesson 9.4), sets q, k and v to null and makes the KV cache for lesson 9.5: two 16 × D tensors `kc` and `vc`, with `t = 0`. Keep the fields exactly as the stub lists them: the course's reference methods work on your object when one of yours is unfinished.

`qkv(x)` computes Q, K and V into the fields, disposing the ones from the previous call. `q()`, `k()` and `v()` return them (not copies).

The test makes one head and calls `qkv` on several hidden inputs in a row, checking all three results each time.

## Test it

```
python3 -m grader 9.2
```
