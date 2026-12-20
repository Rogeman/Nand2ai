# Lesson 10.2: The feed-forward network

**Turn in:** `FeedForward.jack` in [`lessons/jack/`](../../jack/FeedForward.jack).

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
