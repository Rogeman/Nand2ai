# Lesson 11.3: Training

**Turn in:** `train.py` and the `weights.npz` it writes, in [`lessons/python/`](../../python/).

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
