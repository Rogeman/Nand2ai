# Lesson 8.1: One operation, both ways

**Turn in:** `Value.new`, `const`, `data`, `grad`, `setData`, `setGrad`, `add`, `mul` and `step` in [`lessons/jack/Value.jack`](../../jack/Value.jack).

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
