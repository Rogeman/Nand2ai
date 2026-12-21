# Lesson 11.3: Training

**Turn in:** `train.py` and the `weights.npz` it writes, in [`lessons/python/`](../../python/).

## Background

**The training loop.** Every model, from your 3,968 parameters to the trillion-parameter frontier, trains with the same loop: sample a batch, run forward, compute the loss, run backward, update the parameters. What changes at scale is the batch size, the number of steps, the hardware and a lot of engineering to keep thousands of chips busy.

**Initialisation matters.** Start with all weights equal and every unit computes the same thing forever: symmetry never breaks. Start too large and activations explode; too small and the signal fades through the layers. Scaling random weights by 1/√(fan-in) keeps the variance of each layer's output roughly equal to its input's. That's the idea behind Xavier/Glorot (2010) and He (2015) initialisation.

**Mini-batches.** The true gradient is the average over all training words, but computing it every step is wasteful. A random batch gives a noisy estimate at a fraction of the cost, and the noise even helps escape poor regions. That's *stochastic* gradient descent. Bigger batches give smoother estimates and keep parallel hardware busy, which is why LLM training uses batches of millions of tokens.

**Adam.** Plain gradient descent uses the same step size for every parameter. Adam (Kingma and Ba, 2014) keeps, per parameter, a running average of the gradient (momentum: keep going in a consistent direction) and of its square (scale: take smaller steps where gradients are large or noisy). It's robust enough that a variant, AdamW, is still the default for training almost every LLM. The cost: two extra numbers stored per parameter, which for big models means the optimiser state takes more memory than the weights.

**Learning-rate schedules.** Large steps make fast early progress; small steps settle into a good minimum. So the learning rate is decayed over training, often after a short warm-up. Real LLM runs typically use warm-up followed by cosine decay.

**Validation and overfitting.** A model can memorise its training words without learning the patterns of names. The held-out file measures what matters: performance on names it has never seen. If training loss keeps falling while validation loss rises, the model is overfitting.

```
 loss
 3.5 ┤●  uniform guessing (ln 32)
     │ ●
 2.5 ┤   ●●  ─ ─ ─ previous-letter model (2.34)
     │      ●●●●  ─ ─ target (2.20)
 2.0 ┤          ●●●●●●●●●●
     └──────────────────────► steps
```

**Baselines.** Comparing with uniform guessing and a previous-letter model shows whether attention is actually doing something: beating 2.34 means the model uses more than one character of context.

## The idea

Training repeats one step thousands of times: take a few words, compute the loss and the gradients, and move every parameter a little against its gradient. Some choices that work well for this model:

- **Initialisation.** Small random weights (normal, standard deviation about 1/√(fan-in)), tok about 0.5, pos about 0.1, biases 0, gains 1.
- **Batches.** Average the gradients of 32 to 64 random words per step. For speed, pad the words to the same length and add a mask to your `grads.py`, so one call handles a whole batch. Causal attention means padding at the end never changes the earlier positions.
- **Adam.** Plain gradient descent works but is slow. Adam keeps a running mean m and mean square s of each gradient and steps by lr · m / (√s + 10⁻⁸). A learning rate around 0.01, decaying towards the end, and a few thousand steps are enough: about half a minute in NumPy.

Watch the loss on `names-valid.txt` from time to time. It should fall well below the 3.47 of uniform guessing and the 2.34 of a model that only looks at the previous letter.

**Passing:** the course's float model, loaded with your `weights.npz`, scores below **2.20 nats per character** on the held-out names. The grader only reads `weights.npz` and doesn't run your training.

## Test it

```
python3 train.py
python3 -m grader 11.3
```
