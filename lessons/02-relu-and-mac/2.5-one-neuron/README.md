# Lesson 2.5: One neuron

**Turn in:** `Neuron4.hdl`.

**Allowed parts:** nand2tetris chips, your Module 1 chips and your other Module 2 chips.

## Background

**Hardware that follows a script.** A MAC on its own just adds whatever it is given. To compute a neuron, something has to say "start a new sum now", "feed in pair 1, 2, 3", "now the result is ready". That something is a tiny **controller**: a counter plus a little logic that turns the count into control signals. It is the same idea as the CPU's program counter in nand2tetris, in miniature.

```
            ┌──────────┐ clear, en  ┌───────┐  acc  ┌─────────┐   ┌──────┐
 start ────►│ counter  ├───────────►│  MAC  ├──────►│ + bias  ├──►│ ReLU ├──► out
            │ 0..4     ├──► done    └───────┘       │ round   │   └──────┘
            └──────────┘                            └─────────┘
```

Splitting a design into a **datapath** (the parts that compute: multiplier, adder, register) and a **control unit** (the parts that decide what the datapath does each cycle) is the standard way hardware is organised, from this neuron up to a full GPU.

**The bias.** The bias lets a neuron shift its threshold: with a large negative bias it only fires when the weighted inputs are strongly positive. Geometrically, weights tilt the neuron's dividing line and the bias moves it away from the origin. It is learned just like the weights.

**Handshakes.** The `done` signal is a simple *handshake*: the circuit tells whoever is waiting that the output is valid. Real accelerators are full of these valid/ready signals, because different parts of a chip work at different speeds and need to know when data is actually there.

**Where this goes.** You now have a complete neuron in hardware, and it is honestly what real neurons in a chip boil down to. Everything after this is about doing more of them at once (Module 4), controlling them from software (Modules 5 and 6), and finding good weights (Modules 8 and 11). A model with 3,968 parameters, like the one at the end of this course, is a few hundred of these neurons, wired together in a particular pattern.

## The idea

A neuron with four inputs computes

```
y = ReLU(x₀w₀ + x₁w₁ + x₂w₂ + x₃w₃ + bias)
```

With one MAC you feed the pairs in one per clock, add the bias at the end, round once and apply ReLU. A small counter tracks where you are and raises `done` when the result is ready.

**Protocol.**

| clock | inputs | after the clock |
| --- | --- | --- |
| 1 | `start=1`, x₀, w₀ | acc = x₀w₀, done = 0 |
| 2 | x₁, w₁ | acc += x₁w₁ |
| 3 | x₂, w₂ | acc += x₂w₂ |
| 4 | x₃, w₃ | acc += x₃w₃, **done = 1** |
| 5… | anything, `start=0` | acc holds, done stays 1 |

- `start=1` always begins a new computation with that clock's pair, even in the middle of one.
- `out = ReLU(Round32to16(acc + bias))`, where the Q8.8 `bias` is widened to Q16.16 (sign-extend the high half, shift left 8). `out` is combinational: it uses the current `bias` input, so keep `bias` steady.
- Before the first `start`, `done` is 0.

Worked example (the first neuron in the public test): x = (1, 2, 3, 4), w = (0.5, 0.5, 0.5, 0.5), bias = −1. The sum is 5, plus bias 4, so `out` = 4.0 (1024) and `done` = 1 after the fourth clock.

<details>
<summary>Hint</summary>

Keep a count in a `Register`: 0 idle, 1 to 3 while accumulating, 4 when done. `count ∈ {1, 2, 3}` is "bit 2 is 0 and (bit 0 or bit 1)", and `done` is just bit 2. The MAC's `clear` is `start`, and its `en` is `start` or counting. To widen the bias, wire `bHi[0..7]=bias[8..15]`, `bHi[8]=bias[15]` … `bHi[15]=bias[15]`, `bLo[8..15]=bias[0..7]`, `bLo[0..7]=false`.
</details>

## Test it

```
python3 -m grader 2.5
```
