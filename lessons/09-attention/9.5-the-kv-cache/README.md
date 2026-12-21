# Lesson 9.5: The KV cache

**Turn in:** `Attention.reset` and `Attention.step` in [`lessons/jack/Attention.jack`](../../jack/Attention.jack).

## Background

**How LLMs generate text.** A language model only ever predicts *one* next token. To write a word, it predicts a character, appends it to the input and runs again, over and over until it predicts the end marker. That loop is called **autoregressive decoding**, and it's what happens behind every chatbot reply, one token at a time.

**The waste in the naive loop.** Running the full forward pass at every step recomputes the queries, keys and values of every earlier position, though none of them changed. Because of the causal mask, a past position never looks at newer ones, so its key and value are fixed forever once computed. Only the newest position does new work.

```
 step 1:  [.]                    compute k0 v0
 step 2:  [. a]                  reuse k0 v0, compute k1 v1
 step 3:  [. a n]                reuse k0..k1 v0..v1, compute k2 v2
 step 4:  [. a n a]              reuse k0..k2 v0..v2, compute k3 v3
          └─ KV cache grows by one row per step ─┘
```

**The KV cache.** Store each new key and value as it's computed, and the new position only needs its own query compared against the stored keys. The work per step drops from quadratic in n to linear. Every production LLM server relies on this; without it, generating a long answer would be hopelessly slow.

**Prefill and decode.** Real inference has two phases. *Prefill* runs the whole prompt through at once, like your `forward`, filling the cache; it's compute-bound and keeps matrix hardware busy. *Decode* then produces tokens one by one, like your `step`; each step does little arithmetic but must read all the weights and the whole cache from memory, so it's **memory-bandwidth-bound**. That's why inference hardware is often judged by memory bandwidth as much as by FLOPs, and why "time to first token" and "tokens per second" are measured separately.

**The cost of the cache.** The cache grows with every token: for each layer and head, one key and one value per position. For a large model with a long context it can reach tens of gigabytes per user. A lot of current engineering exists just to shrink or share it: grouped-query attention (several heads share one set of keys and values), quantizing the cache to 8 or 4 bits, and PagedAttention (in vLLM), which manages cache memory in pages like an operating system manages virtual memory.

**Exactness.** In your Q8.8 model, `step` must give bit-identical results to `forward`. That's a strong and useful property: it means the cache is a pure optimization that can never change the model's answers. Real systems with floating-point and different kernel orders for prefill and decode only get *approximately* the same numbers, and that small mismatch is a known source of subtle nondeterminism in LLM outputs.

## The idea

When the model writes text it produces one character, appends it, and runs again. Running `forward` on the whole sequence each time repeats almost all the work: the keys and values of the earlier positions don't change, because of the mask. So keep them. The **KV cache** is the two tensors `kc` and `vc` made by `new()`, with `t` counting the filled rows.

```
step(x):                   x is one 1 × D row, the input at position t
    q, k, v = x·W_Q, x·W_K, x·W_V
    kc[t] = k;  vc[t] = v;  t = t + 1
    s = (q · kc[0..t)ᵀ) × 0.25          a 1 × t row, nothing to mask
    p = softmax(s)
    return (p · vc[0..t)) · W_O
```

`reset()` sets t back to 0 for a new sequence. The result of `step` at position t must be bit-identical to row t of `forward` on all rows so far. That works because every product sums the same exact terms (the masked weights are 0) and rounds once.

Per new character, `forward` costs about n² + n·D² multiplications for n positions; `step` costs about n + D². That's the saving every large language model relies on when it generates text.

The test feeds 16-row and hidden inputs one row at a time after a `reset()` and compares every step with the full forward pass.

## Test it

```
python3 -m grader 9.5
```
