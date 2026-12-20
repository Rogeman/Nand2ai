# Lesson 8.3: Activation and loss

**Turn in:** `Value.relu`, `Value.tanh` and `Value.mse` in [`lessons/jack/Value.jack`](../../jack/Value.jack), and the two new cases in `step`.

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
