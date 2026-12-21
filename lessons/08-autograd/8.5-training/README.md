# Lesson 8.5: Training

**Turn in:** `TrainXOR.run` in [`lessons/jack/TrainXOR.jack`](../../jack/TrainXOR.jack).

## Background

**Gradient descent.** Training is an optimisation problem: find the parameters that make the loss smallest. Gradient descent solves it by repeatedly taking a small step downhill:

```
 p ← p − lr × ∂L/∂p          for every parameter p
```

Picture the loss as a landscape over all possible parameter values; the gradient points uphill, so you step the other way. The **learning rate** (lr) sets the step size: too small and training crawls, too large and it overshoots the valley and bounces around or blows up. Choosing it is one of the most important practical decisions in training any model.

```
  loss
   │╲
   │ ╲         ╱
   │  ╲  •    ╱
   │   ╲  •  ╱       each step moves downhill
   │    ╲__•╱        by lr × slope
   └──────────────── parameter
```

**Epochs, batches and real optimisers.** One pass through the training data is an *epoch*. Here the whole dataset is four examples, so every step uses all of them. Real datasets are huge, so each step uses a random *mini-batch* (stochastic gradient descent). Modern training uses smarter update rules too, such as Adam, which keeps a running average of past gradients for each parameter. All of them are refinements of the same simple update.

**Precision: why training is harder than inference.** Inference can run in 8 or even 4 bits, but training is usually done in 32-bit or mixed precision. The reason shows up clearly in Q8.8: the update lr × grad is often much smaller than one step of the number format (1/256), and rounds to zero, so the parameter never moves. Real systems handle this with higher-precision "master weights", loss scaling, and the stochastic rounding mentioned in lesson 2.3. Watching your network train in 16-bit fixed point, and noticing where it stalls, is the clearest way to understand why.

**Learning on your own chip.** When this lesson passes, a network you designed, running on a computer you built from NAND gates, will have learned a function nobody programmed into it. That's the core idea of machine learning, at the smallest scale where it's still real. The rest of the course scales it up: the transformer in Modules 9–10 is trained the same way (on a PC, in Module 11), and then runs on your chip.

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
