# Lesson 10.4: The model

**Turn in:** `Model.jack` in [`lessons/jack/`](../../jack/Model.jack).

## The idea

The last piece turns the block's output back into a prediction. After a final RMSNorm (gains gf), each row is compared with every token's embedding: logits = h · tokᵀ, one score per token, 32 per position. This re-use of the embedding table as the output layer is called **weight tying**. It saves 512 parameters, and it means "the next character looks like this vector" in both directions.

**Weights from the ROM.** `Model.new()` reads all 3,968 parameters from the weight ROM that module 5 put in Hack-AI. Write an address to `WADDR` (24578) and read the word at `WDATA` (24579):

```
do Memory.poke(24578, a);
let w = Memory.peek(24579);
```

| Tensor | Shape | Address | | Tensor | Shape | Address |
| --- | --- | --- | --- | --- | --- | --- |
| tok | 32 × 16 | 0 | | g2 | 1 × 16 | 1808 |
| pos | 16 × 16 | 512 | | w1 | 16 × 64 | 1824 |
| g1 | 1 × 16 | 768 | | b1 | 1 × 64 | 2848 |
| wq | 16 × 16 | 784 | | w2 | 64 × 16 | 2912 |
| wk | 16 × 16 | 1040 | | b2 | 1 × 16 | 3936 |
| wv | 16 × 16 | 1296 | | gf | 1 × 16 | 3952 |
| wo | 16 × 16 | 1552 | | | | |

Every matrix is stored row by row. This layout is the contract between your model and the weights file you'll make in module 11.

| Method | Does |
| --- | --- |
| `Model.new()` | loads the weights, builds the block, computes `tokT` once |
| `forward(tokens, n)` | logits for n tokens: an n × 32 tensor |
| `reset()` | starts a new sequence |
| `step(token)` | logits for the next position only (1 × 32), using the KV cache |

The tests load a course-made ROM of random weights (a different one for the hidden tests), then check the logits of whole sequences and of the same sequences fed one token at a time.

## Test it

```
python3 -m grader 10.4
```
