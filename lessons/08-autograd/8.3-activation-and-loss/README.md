# Lesson 8.3: Activation and loss

**Turn in:** `Value.relu`, `Value.tanh` and `Value.mse` in [`lessons/jack/Value.jack`](../../jack/Value.jack), and the two new cases in `step`.

## Background

**Activations, from the backward side.** Module 2 chose ReLU for its cheap hardware. Here you see the other half of the story: every activation needs a derivative for training, and its shape decides how well gradients flow.

| | Value | Derivative |
| --- | --- | --- |
| ReLU | max(0, x) | 1 if x > 0, else 0 |
| tanh | an S-curve from −1 to 1 | 1 − tanh²(x): 1 at x = 0, almost 0 once \|x\| > 3 |

ReLU's derivative is 1 for positive inputs and 0 otherwise: gradients pass through untouched or are blocked. tanh's derivative is 1 at zero and shrinks towards 0 for large inputs. In a deep stack of tanh layers those small factors multiply together and the gradient fades to nothing: the **vanishing gradient problem**, which held deep learning back until ReLU-style activations (and later normalisation and residual connections, Module 10) fixed it.

**Why tanh here?** For a tiny 2-2-1 network learning XOR, a smooth, symmetric activation trains more reliably than ReLU, whose neurons can get stuck outputting 0 forever (a "dead ReLU"). Real networks choose activations by the same kind of practical trade-off.

**Building functions from what the hardware has.** Hack-AI has no tanh instruction, so you build it from eˣ, a reciprocal and a multiply, using the identity tanh x = (1 − e^(−2x)) / (1 + e^(−2x)) and symmetry to stay inside the table's range. Real math libraries implement transcendental functions exactly this way: reduce the input to a small range using identities, then use a table or polynomial for the small range.

**The loss function.** The loss turns "how wrong is the network" into a single number that training can minimise. **Mean squared error** averages the squared differences between predictions and targets:

```
 MSE = (1/n) · Σ (predᵢ − targetᵢ)²
```

Squaring makes all errors positive and punishes big mistakes much more than small ones. MSE is the standard loss for predicting numbers (regression). For choosing between categories, like the next character of a name, models use **cross-entropy** instead, which you'll meet in Module 11. Building the loss out of `Value` operations means its gradient comes for free: there's nothing new to differentiate.

## The idea

**ReLU** (op 3): c = `Fixed.relu`(a). Local rule: a.grad += c.grad if c.data > 0, else nothing.

**tanh** (op 4). The hidden layer of the XOR network needs a smooth activation. Hack-AI has no tanh instruction, but tanh x = (1 − e^(−2x)) / (1 + e^(−2x)), and for x ≥ 0 the exponent is ≤ 0, which is exactly what `Fixed.exp` covers. Compute it **exactly** like this:

1. m = |x|. (|−32768| would overflow: use 32767.)
2. s = m + m, but 32767 if that overflows.
3. e = `Fixed.exp`(−s).
4. t = `Fixed.mul`(256 − e, `Fixed.recip`(256 + e)).
5. If x < 0, t = −t.

Local rule: a.grad += `Fixed.mul`(256 − `Fixed.mul`(c.data, c.data), c.grad), since d tanh/dx = 1 − tanh².

**Mean squared error.** `Value.mse(preds, targets, n)` measures how wrong n predictions are. Build it from Values, so `backward()` can go through it:

```
dᵢ = predsᵢ.add(Value.const(−targetsᵢ))
sqᵢ = dᵢ.mul(dᵢ)
total = sq₀.add(sq₁).add(sq₂) …           (in this order)
loss = total.mul(Value.const(Fixed.recip(Fixed.fromInt(n))))
```

For the 4 XOR cases, 1/n = 0.25 exactly. Gradients flow through every step automatically.

## Test it

```
python3 -m grader 8.3
```
