# Module 8: Autograd, and training XOR on-chip

**Goal:** prove learning can happen on your own hardware, with backpropagation written by hand.

So far every weight came from outside. This module makes Hack-AI learn. You build a tiny automatic-differentiation engine in Jack, in the style of Andrej Karpathy's [micrograd](https://github.com/karpathy/micrograd): every number remembers how it was computed, and one call to `backward()` works out how the final loss depends on every parameter. Then a 2-2-1 network learns XOR, the classic problem a single neuron can't solve, entirely on your computer.

| Lesson | You build | Turn in |
| --- | --- | --- |
| [8.1 One operation, both ways](8.1-one-operation-both-ways/) | `add` and `mul`, forward and backward | `Value.jack` |
| [8.2 The chain rule](8.2-the-chain-rule/) | `backward()` over a whole graph | `Value.backward`, `Value.freeGraph` |
| [8.3 Activation and loss](8.3-activation-and-loss/) | ReLU, tanh, mean squared error | `Value.relu`, `Value.tanh`, `Value.mse` |
| [8.4 Neurons and layers](8.4-neurons-and-layers/) | A 2-2-1 network | `Neuron.jack`, `Layer.jack`, `MLP.jack` |
| [8.5 Training](8.5-training/) | Gradient descent | `TrainXOR.jack` |

**You'll understand:** backpropagation as plain bookkeeping, and why training needs more precision than inference.

Your classes go in [`lessons/jack/`](../jack/).
