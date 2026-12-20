# Lesson 8.5: Training

**Turn in:** `TrainXOR.run` in [`lessons/jack/TrainXOR.jack`](../../jack/TrainXOR.jack).

## The idea

Training is a loop around what you've built:

```
repeat for each epoch:
    predictions = the network on the 4 XOR inputs
    loss = mse(predictions, targets)
    zeroGrad(); loss.backward()
    for each parameter p:  p.data = p.data − lr × p.grad
    now and then: print the loss
    loss.freeGraph()
```

| Input | Target |
| --- | --- |
| (0, 0) | 0 |
| (0, 1) | 1 |
| (1, 0) | 1 |
| (1, 1) | 0 |

**Starting point.** Use these parameters (Q8.8 ints, in `MLP.new` order): 128, −102, 26, −154, 179, 51, 205, 230, −26 (that is 0.5, −0.4, 0.1, −0.6, 0.7, 0.2, 0.8, 0.9, −0.1). With a learning rate of 0.25 (64) and 300 epochs, the loss falls from about 0.41 to about 0.01.

`run()` returns the trained `MLP`. Print the loss with `Fixed.print` (for example every 50 epochs, each on its own line).

**Passing.** After `run()`, the test program feeds the four inputs to your network. All four outputs must be on the right side of 0.5, and the first loss you printed must be larger than the last. The run may take up to 200 million VM commands, far more than it needs.

**Precision.** Q8.8 is just enough here. Gradients smaller than 1/256 become 0, so with a much smaller learning rate or a harder problem training stalls. That is why real training uses 32-bit floats while inference runs happily in 8 bits. If you want to explore, a Q4.12 version of `Value` trains more smoothly (12 fraction bits), at the price of a range of ±8.

Memory: each epoch builds a few hundred `Value`s. Without `freeGraph()` the heap runs out after a handful of epochs.

## Test it

```
python3 -m grader 8.5
```
