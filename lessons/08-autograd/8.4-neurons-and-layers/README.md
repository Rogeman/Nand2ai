# Lesson 8.4: Neurons and layers

**Turn in:** `Neuron.jack`, `Layer.jack` and `MLP.jack` in [`lessons/jack/`](../../jack/).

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
