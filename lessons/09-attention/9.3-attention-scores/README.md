# Lesson 9.3: Attention scores

**Turn in:** `Attention.scores` in [`lessons/jack/Attention.jack`](../../jack/Attention.jack).

## Background

**Similarity as a dot product.** The dot product q·k = Σ qᵢkᵢ is large and positive when two vectors point the same way, near zero when they're unrelated and negative when they point opposite ways. It's the cheapest similarity measure there is: one multiply-add per dimension, exactly what your MAC unit does. Computing it for every query and every key is one matrix product, Q·Kᵀ, and that's why attention maps so well onto matrix hardware.

```
         K ᵀ (keys as columns)
          k0  k1  k2
 Q  q0 [  ·   ·   · ]
    q1 [  ·   ·   · ]    S[i][j] = qi · kj
    q2 [  ·   ·   · ]
```

**Why scale by √D.** If the entries of q and k are random with variance 1, their dot product over D dimensions has variance D, so typical scores grow like √D. Fed into softmax, large scores turn into an almost one-hot distribution: one position gets nearly all the weight and the gradients for the others nearly vanish, so learning stalls. Dividing by √D brings the variance back to about 1. That's the "scaled" in the **scaled dot-product attention** of the Transformer paper:

```
 Attention(Q, K, V) = softmax(Q·Kᵀ / √D) · V
```

In fixed point there's a second reason: smaller scores are less likely to overflow Q8.8's ±128 range.

**The causal mask.** A model trained to predict the next character sees whole words during training, all positions at once. If position 2 could attend to position 3, it could simply copy the answer, and the model would learn nothing useful. The **causal mask** hides the future: position i may look at positions 0 … i only. The allowed entries form a lower triangle. Models with this mask are called *decoder-only* or *autoregressive*; GPT, Llama and Claude are all built this way. (Encoder models like BERT, which read a whole sentence to classify or tag it, leave the mask out.)

**Training in parallel.** The mask is what lets one forward pass train on every position at once: a 16-character input gives 16 next-character predictions, each one honestly blind to its future. That parallelism, impossible for RNNs, is a big part of why Transformers took over.

**Quadratic cost.** S has n × n entries. Doubling the context quadruples the work and the memory for scores. For n = 16 that's nothing; for n = 100,000 it's the main obstacle to long contexts, and the reason for techniques like FlashAttention (which never stores all of S at once) and sliding-window or sparse attention.

## The idea

How much should position i attend to position j? Attention's answer is the dot product of i's query and j's key: large when they point the same way. For all pairs at once that's one matrix product, S = Q·Kᵀ, an n × n tensor.

**Scaling.** A dot product of D numbers grows with D, and big scores make softmax pick one position and ignore the rest, which makes learning slow. Dividing by √D keeps the scores in a useful range. With D = 16 that's a multiplication by 0.25, which is `scale(64)` in Q8.8.

**The mask.** The model predicts the next character, so position i must not see positions after it, or it could just read the answer. Every score with j > i is set to the smallest Q8.8 number, -128.0 (the word -32768, 0x8000):

```
scores = (Q · Kᵀ) × 0.25, then  S[i][j] = -128.0  for every j > i
```

```
      j=0   j=1   j=2
i=0 [ s00   -128  -128 ]
i=1 [ s10   s11   -128 ]
i=2 [ s20   s21   s22  ]
```

In floating point, the mask is -∞ and softmax turns it into exactly 0. In Q8.8, -128 is not infinitely small: if a row's real scores were all near -128, e^(-128 - max) would not be 0. So lesson 9.4 never feeds masked entries to softmax at all. Here they mark which entries to skip.

`scores()` uses the q and k from the last `qkv` call and returns a new tensor.

## Test it

```
python3 -m grader 9.3
```
