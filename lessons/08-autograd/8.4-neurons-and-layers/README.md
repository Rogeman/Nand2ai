# Lesson 8.4: Neurons and layers

**Turn in:** `Neuron.jack`, `Layer.jack` and `MLP.jack` in [`lessons/jack/`](../../jack/).

## Background

**From neurons to networks.** A multi-layer perceptron (MLP) is the simplest kind of neural network: layers of neurons, where every neuron in a layer sees every output of the layer before. With `Value`s doing the bookkeeping, building one is just loops, and backpropagation works through it automatically, however it's wired.

**Why XOR is the classic test.** XOR's four points can't be separated by a single straight line:

```
  x₁
   1 │  ●        ○          ● = target 1
     │                      ○ = target 0
     │
   0 │  ○        ●          no single straight line puts both ●
     └──────────────── x₀   on one side and both ○ on the other
        0        1
```

In 1969 Minsky and Papert pointed out that a single perceptron (one neuron) can't learn XOR, and the field's enthusiasm for neural networks cooled for over a decade. The answer was a **hidden layer**: two hidden neurons each draw one line, and the output neuron combines them. Each hidden layer bends the space so that the next layer's job becomes easier, which is the whole idea of depth. Your 2-2-1 network is the smallest network that can solve XOR.

**Parameters.** The XOR network has 9 parameters: 2 weights and a bias for each of the three neurons. The model at the end of this course has 3,968; GPT-3 has 175 billion. They're all the same kind of thing: numbers that start random and get tuned by gradient descent.

**Order and determinism.** Because 16-bit integer addition wraps the same way whatever the order, your results are bit-exact whatever order you add things in. Floating point isn't like that: (a + b) + c can differ from a + (b + c), which is why GPU training runs often aren't exactly reproducible unless special deterministic modes are switched on. Fixed point gives you reproducibility for free.

**Design freedom.** The grader only talks to `MLP`, so how you organise `Neuron` and `Layer` is up to you. Real frameworks reflect the same structure: PyTorch's `nn.Module` lets you build networks out of smaller modules, each owning its parameters and knowing how to compute its output.

## The idea

With `Value`s, a network is a few loops. A neuron holds weights wᵢ and a bias b, all parameters, and computes w₀x₀ + w₁x₁ + … + b, then tanh in a hidden layer. A layer is a list of neurons with the same inputs. The XOR network is a 2-2-1 MLP: 2 inputs, a hidden layer of 2 tanh neurons, 1 linear output neuron.

```
x₀ ──┬──▶ h₀ = tanh(w₀₀x₀ + w₀₁x₁ + b₀) ──┐
     │                                      ├──▶ y = w₂₀h₀ + w₂₁h₁ + b₂
x₁ ──┴──▶ h₁ = tanh(w₁₀x₀ + w₁₁x₁ + b₁) ──┘
```

**What the grader calls.** Only `MLP`, so `Neuron` and `Layer` are yours to design (the stubs suggest one way):

| Method | Does |
| --- | --- |
| `MLP.new(params)` | builds the network from 9 numbers, in the order w₀₀, w₀₁, b₀, w₁₀, w₁₁, b₁, w₂₀, w₂₁, b₂, each as a parameter `Value` |
| `call(x)` | the output `Value` for an `Array` of 2 input `Value`s |
| `param(i)` | parameter i, in the same order |
| `zeroGrad()` | sets all 9 grads to 0 |

The order of the additions inside a neuron doesn't matter: 16-bit addition gives the same bits in any order, and so do the gradients.

The test builds a network from given parameters, runs the four XOR inputs, computes the MSE loss, calls `backward()` and checks the outputs, the loss and all nine gradients.

## Test it

```
python3 -m grader 8.4
```
