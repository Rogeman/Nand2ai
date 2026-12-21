# Lesson 12.2: Sampling

**Turn in:** `Sample.pick` in [`lessons/jack/Sample.jack`](../../jack/Sample.jack).

## Background

**Sampling.** Instead of always taking the top token, draw one at random with the probabilities the model gives. If 'a' has probability 0.4 and 'i' 0.18, then 'a' comes out 40% of the time and 'i' 18%. Different runs give different words, and the variety follows what the model learned: likely names are common, unlikely ones rare but possible.

**Temperature.** Dividing the logits by T before softmax reshapes the distribution without changing its order. The name comes from statistical physics, where the Boltzmann distribution e^(−E/kT) has exactly this form: at low temperature the system settles in its lowest-energy state, at high temperature every state becomes equally likely.

```
 logits:        2.0   1.0   0.0
 T = 0.5:       0.87  0.12  0.02    sharp, almost greedy
 T = 1.0:       0.67  0.24  0.09    the model's own beliefs
 T = 2.0:       0.51  0.31  0.19    flat, more surprising
```

That's the "temperature" slider in LLM APIs. Low values give focused, repeatable answers; high values give more varied, sometimes stranger ones.

**Other tricks.** Real systems usually also cut off the long tail of unlikely tokens before sampling: *top-k* keeps only the k most likely, and *top-p* (nucleus sampling) keeps the smallest set whose probabilities add up to p, say 0.9. Both stop a rare bad token from slipping through. They're the same idea as your loop with a shorter list.

**Inverse transform sampling.** Your algorithm is the standard way to draw from any discrete distribution: lay the probabilities end to end on a line from 0 to 1, pick a uniform random point, and see which segment it falls in.

```
 0       0.4      0.58  0.69          1.0
 |── a ───|── i ──|─ o ─|── others ────|
                ▲ u = 0.5 → 'i'
```

**Pseudo-random numbers.** Hack-AI's `RAND` comes from the LFSR you built in Module 3: a deterministic sequence that only looks random. That's a feature: with the same seed you get the same "random" text, which is how the grader can check your output exactly. Real LLM sampling also uses seeded pseudo-random generators, and many APIs let you pass a seed for reproducible results.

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
