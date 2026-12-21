# Lesson 8.1: One operation, both ways

**Turn in:** `Value.new`, `const`, `data`, `grad`, `setData`, `setGrad`, `add`, `mul` and `step` in [`lessons/jack/Value.jack`](../../jack/Value.jack).

## Background

**Where weights come from.** Every weight so far was handed to you. In a real network, weights are *learned*: you start with random numbers, measure how wrong the network's answers are with a single number called the **loss**, and nudge every weight in the direction that makes the loss smaller. Repeat thousands or millions of times. That's all training is, and it depends on one piece of information per weight: the **gradient**, how much the loss changes when that weight changes a little.

**Derivatives as sensitivity.** The gradient ∂L/∂w answers a practical question: "if I nudge w by a tiny ε, by how much does L move?" If ∂L/∂w = 2.5, increasing w by 0.01 increases the loss by about 0.025, so we should decrease w. Gradient descent does exactly that for every parameter at once.

**Computation graphs.** Any calculation, however big, is built from small operations. Write it as a graph and you can see how every input flows to the output:

```
   a ──┐
       (×) ── c ──┐
   b ──┘          (+) ── L
   d ─────────────┘
```

**Automatic differentiation.** You could derive the gradient formula for a whole network by hand, but it's error-prone and has to be redone every time the network changes. *Automatic differentiation* (autodiff) does it mechanically: each operation knows its own simple local derivative, and the computer combines them. That's the trick behind every deep-learning framework: PyTorch's `autograd`, TensorFlow's `GradientTape` and JAX's `grad`. Andrej Karpathy's *micrograd* showed that the core of it fits in about a hundred lines, and that's what you're building here, in Jack.

**Local rules.** For addition, nudging either input moves the output by the same amount, so the gradient passes through unchanged. For multiplication, nudging a moves c = a·b by b times as much, so a's gradient is b times c's. These rules are all you need for this lesson. The rest of the module stacks them.

**Why accumulate.** When a value feeds into several places, its effect on the loss is the *sum* of its effects through each path. That's the multivariable chain rule, and it's why every rule uses `+=`. Forgetting to accumulate (or forgetting to reset gradients to zero between steps) is one of the most common bugs in real training code; PyTorch's famous `optimizer.zero_grad()` exists for exactly this reason.

## The idea

A `Value` is a number that remembers where it came from. `c = a.add(b)` makes a new `Value` holding a + b, and records that it was an addition (op 1) of a and b. That record is all backpropagation needs, because every operation has a simple **local** rule for passing a gradient back to its inputs.

If the final result L depends on c, and we already know c.grad = ∂L/∂c, then:

| Operation | Forward | Local rule (`step`) |
| --- | --- | --- |
| add (op 1) | c = a + b | a.grad += c.grad; b.grad += c.grad |
| mul (op 2) | c = a × b | a.grad += b.data × c.grad; b.grad += a.data × c.grad |
| parameter, constant (op 0, 6) | | nothing |

All arithmetic is Q8.8: `+` is plain 16-bit addition, × is `Fixed.mul`.

Worked example: a = 1.5, b = 2.5, c = a.mul(b) = 3.75. Set c.grad = 1.0 and call c.step(): a.grad = 2.5 × 1.0 = 2.5 and b.grad = 1.5 × 1.0 = 1.5. That says: nudge a by ε and c moves by 2.5ε.

Note the `+=`. If a value is used twice, as in c = a.mul(a), both rules add into the same a.grad, and a.grad becomes 2a × c.grad, which is exactly d(a²)/da. Accumulating is what makes shared nodes come out right.

**Fields.** Keep the six fields as given in the stub (`data`, `grad`, `a`, `b`, `op`, `mark`): the course's reference functions work on your objects. `new` makes a parameter (op 0), `const` a constant (op 6); both start with grad 0 and no inputs.

## Test it

```
python3 -m grader 8.1
```
