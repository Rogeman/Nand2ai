# Lesson 9.2: Queries, keys and values

**Turn in:** `Attention.new`, `qkv`, `q`, `k` and `v` in [`lessons/jack/Attention.jack`](../../jack/Attention.jack).

## Background

**The problem attention solves.** To predict the next character, a position needs information from earlier ones: after "q", a "u" is likely; after a space, a new word begins. Older sequence models (RNNs, LSTMs) passed a single hidden state along the sequence one step at a time, so information from far back had to survive many steps, and the steps couldn't run in parallel. **Attention** lets every position look directly at every earlier position in one go.

**A soft dictionary lookup.** The usual intuition is a dictionary. A normal dictionary has keys and values; you look up a query and get the value whose key matches exactly. Attention does a *soft* version: the query is compared with every key, each comparison gives a score, and the answer is a blend of all the values weighted by those scores.

```
 position:     0      1      2      3
 key:         k0     k1     k2     k3   ◄── "what I contain"
 value:       v0     v1     v2     v3   ◄── "what I'll pass on"
                \     |      |     /
 query q3 ──► compare with each key ──► weights ──► blend of values
 ("what I'm looking for")
```

**Why three separate projections.** Every position's vector x could be used directly as query, key and value, but then "what I'm looking for" and "what I offer" would be forced to be the same thing. Three learned matrices W_Q, W_K and W_V let the model look at the same input three different ways. A vowel might advertise "I'm a vowel" in its key while its query asks "was there a consonant just before me?".

**One head, many heads.** What you're building is one **attention head**. Real Transformers run many heads side by side (GPT-2 small has 12 per layer), each with its own W_Q, W_K, W_V, so different heads can track different relationships: one follows the previous character, another the start of the word. Their outputs are joined and projected together. Your model has one head, which keeps the code small without changing the idea.

**Where the time goes.** These projections are plain matrix products, exactly the kind of work your systolic array from Module 5 was built for, and the same is true at scale: the Q, K, V and output projections (plus the MLP you'll meet in Module 10) are most of the arithmetic in an LLM, which is why accelerators are judged on matrix-multiply throughput.

**Memory you'll need later.** The KV cache made here holds keys and values for up to 16 positions. You won't use it until lesson 9.5, but in real LLM serving this cache is a central concern: for long contexts and many users it can take more memory than the model weights themselves.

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
