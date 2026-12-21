# Lesson 10.2: The feed-forward network

**Turn in:** `FeedForward.jack` in [`lessons/jack/`](../../jack/FeedForward.jack).

## Background

**Two kinds of work.** A Transformer block alternates two jobs. Attention *mixes across positions*: it moves information from one character to another. The feed-forward network (FFN, also called the MLP) *thinks within a position*: it takes each position's vector on its own and transforms it, with no access to the others. Every position uses the same weights, so the FFN is really one small network applied to each row.

```
              position 0  position 1  position 2
 attention:      ◄──────────┼──────────►            (rows talk)
 feed-forward:   [ MLP ]     [ MLP ]     [ MLP ]     (each row alone)
```

**Widen, bend, narrow.** The FFN expands each vector to a wider hidden layer (4 × D is the classic ratio, here 16 → 64), applies a non-linearity, and projects back. The wide middle gives the model room to compute many features at once; the non-linearity is what makes them more than one big linear map, exactly as you saw with XOR in Module 8.

**Where knowledge lives.** In large models the FFN layers hold about two thirds of the parameters. Interpretability research suggests they work like key-value memories: rows of the first matrix detect patterns in the input ("the previous words were 'the capital of France is'"), and the matching rows of the second matrix push the output toward associated facts ("Paris"). In your model, they'll learn things like which letters tend to follow which.

**Activation choices.** You're using ReLU, as the original Transformer did. GPT-2 used GELU, a smooth version. Most current LLMs use *SwiGLU*, which multiplies two parallel projections, one passed through a smooth gate; it costs a third matrix but trains slightly better. The idea, widen, bend, narrow, is the same in all of them.

**Mixture of experts.** Many frontier models replace the single FFN with several "experts" and a small router that sends each token to only one or two of them. The model can then have many more parameters while each token pays for only a fraction. It's still the same block you're building, just chosen per token.

**The biggest products.** With x of n × 16, the two products here are n × 16 × 64 and n × 64 × 16 multiplications, the largest in your model. That's typical: in real LLMs the FFN is where most of the FLOPs go, so it's where systolic arrays and tiling earn their keep.

## The idea

Attention moves information between positions. The feed-forward network then works on each position on its own: a two-layer MLP, the same as module 8's but on whole tensors, widening D = 16 to 64 hidden units and back:

```
forward(x) = relu(x · w1 + b1) · w2 + b2
```

w1 is 16 × 64, b1 is 1 × 64, w2 is 64 × 16 and b2 is 1 × 16. `Tensor.add` already adds a one-row tensor to every row, which is exactly what a bias needs. For the ReLU, loop over the elements with `Fixed.relu` (or add a `relu` method to `Tensor`).

Keep the four fields in the order the stub gives: the course's reference `forward` works on your object if yours is unfinished.

These are the biggest products in the model, so this is where your lesson 7.5 speed-up pays off.

## Test it

```
python3 -m grader 10.2
```
