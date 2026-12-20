# Lesson 9.3: Attention scores

**Turn in:** `Attention.scores` in [`lessons/jack/Attention.jack`](../../jack/Attention.jack).

## The idea

How much should position i attend to position j? Attention's answer is the dot product of i's query and j's key: large when they point the same way. For all pairs at once that's one matrix product, S = Q·Kᵀ, an n × n tensor.

**Scaling.** A dot product of D numbers grows with D, and big scores make softmax pick one position and ignore the rest, which makes learning slow. Dividing by √D keeps the scores in a useful range. With D = 16 that's a multiplication by 0.25, which is `scale(64)` in Q8.8.

**The mask.** The model predicts the next character, so position i must not see positions after it, or it could just read the answer. Every score with j > i is set to the smallest Q8.8 number, -128.0 (the word -32768, 0x8000):

```
scores = (Q · Kᵀ) × 0.25, then  S[i][j] = -128.0  for every j > i
```

```
      j=0   j=1   j=2
i=0 [ s00   -128  -128 ]
i=1 [ s10   s11   -128 ]
i=2 [ s20   s21   s22  ]
```

In floating point, the mask is -∞ and softmax turns it into exactly 0. In Q8.8, -128 is not infinitely small: if a row's real scores were all near -128, e^(-128 - max) would not be 0. So lesson 9.4 never feeds masked entries to softmax at all. Here they mark which entries to skip.

`scores()` uses the q and k from the last `qkv` call and returns a new tensor.

## Test it

```
python3 -m grader 9.3
```
