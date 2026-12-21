# Lesson 10.4: The model

**Turn in:** `Model.jack` in [`lessons/jack/`](../../jack/Model.jack).

## Background

**From vectors back to characters.** After the last block, each position holds a D-dimensional vector that should encode "what comes next". To turn it into a prediction, it's compared with every token's embedding by a dot product, giving one **logit** per token. Softmax over the logits gives probabilities; training (Module 11) will push the probability of the correct next character up.

```
 h (1 × 16) · tokᵀ (16 × 32) = logits (1 × 32)
                                 '.'  a   b  ...  '
                               [ 0.1 2.3 -0.4 ... -1.2 ]
                                      ▲ most likely next: 'a'
```

**Weight tying.** Using the input embedding table as the output layer was proposed by Press and Wolf (2017) and used in GPT-2 and many others. Besides saving parameters (a lot of them when the vocabulary has 50,000 tokens), it makes sense: a token that's easy to predict in some context should look like that context's vector. Some larger models untie the two again, trading memory for flexibility.

**Weights as a separate memory.** Your model reads its 3,968 parameters from a weight ROM, separate from data RAM. Real accelerators make the same split: weights are loaded once into high-bandwidth memory (HBM) or on-chip SRAM, and a large part of chip design is about moving them to the matrix units fast enough. A model file like `.safetensors` or GGUF is exactly what your address table is: a contract saying which tensor sits where, in what shape and order.

**Counting parameters.** Your model: embeddings 512 + 256, attention 4 × 256, FFN 1,024 + 64 + 1,024 + 16, gains 3 × 16, for 3,968. GPT-2 small has 124 million, Llama 3 8B has 8 billion, built from exactly the same kinds of pieces. The jump from your model to theirs is mostly more blocks, wider vectors, more heads and a bigger vocabulary.

**Two ways to run.** `forward` processes a whole sequence at once (what training and prompt prefill use); `step` adds one token using the KV cache (what generation uses). Requiring both to agree bit for bit is how you know the cache is correct, the same check inference engines run when they test a new kernel.

**What's missing: learning.** With random weights, this model produces gibberish. Everything you built is the *inference* path. Module 11 trains the weights off-line in NumPy, and Module 12 brings them back to Hack-AI.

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
