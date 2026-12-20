# Lesson 12.2: Sampling

**Turn in:** `Sample.pick` in [`lessons/jack/Sample.jack`](../../jack/Sample.jack).

## The idea

To get variety, draw the next token at random with the probabilities the model gives: softmax of the logits. **Temperature** T reshapes them first. Dividing the logits by T < 1 sharpens the distribution towards greedy; T > 1 flattens it towards uniform. In Q8.8, multiply by invT = 1/T: 256 is T = 1.0, 512 is T = 0.5.

The draw uses Hack-AI's `RAND`: take one random number, keep its low 8 bits as u (0 to 255, a fraction of 1.0 in Q8.8), and walk along the probabilities until their running sum passes u:

```
pick(logits, invT):
    u = Fixed.rand() & 255
    p = softmax(logits.scale(invT))
    c = 0
    for i = 0, 1, ...:
        c = c + p[i]
        if u < c: return i
    return argmax of p          (the probabilities can add up to a little under 1.0)
```

Call `Fixed.rand()` exactly once per pick, so your machine and the reference stay in step. That's the whole secret of "creativity": a random number and a division.

The tests seed the generator (`Memory.poke(24577, seed)`) and check a series of picks for hidden logits, seeds and temperatures.

## Test it

```
python3 -m grader 12.2
```
