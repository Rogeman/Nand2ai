# Lesson 11.2: The backward pass

**Turn in:** `loss_and_grads` in [`lessons/python/grads.py`](../../python/grads.py).

## The idea

**The loss.** For the word "ann" the model reads `. a n n` and must predict `a n n .`. At each position, softmax turns the 32 logits into probabilities, and the loss is −log(probability of the right token), averaged over the positions: the **cross entropy**. A model that guesses uniformly scores ln 32 ≈ 3.47; a perfect one scores 0.

**The gradients.** Training needs d loss / d p for all 3,968 parameters. Module 8 did this one scalar at a time; here you do it a matrix at a time, walking the forward pass backwards. The rules you need:

| Forward | Backward (given dY, the gradient of the output) |
| --- | --- |
| Y = A·B | dA = dY·Bᵀ, dB = Aᵀ·dY |
| Y = X + b (b one row) | dX = dY, db = sum of dY's rows |
| Y = relu(Z) | dZ = dY where Z > 0, else 0 |
| P = softmax(S) per row | dS = P × (dP − rowsum(dP × P)) |
| loss = CE(softmax(L)) | dL = (softmax(L) − onehot(target)) / count |
| Y = X / r(X) × g, RMSNorm | with U = X / r: dg = sum of dY × U; dU = dY × g; dX = (dU − U × mean(dU × U)) / r |
| x = tok[t] | add dx to row t of d tok (a token used twice gets both) |

Two parameters are used twice: `tok` (embedding and output layer: add both gradients) and every residual stream (the gradient of h flows both through the + and into the sub-layer).

**Checking.** The grader compares your gradients with numerical ones: nudge one parameter by ±10⁻⁵, rerun the forward pass, and see how the loss moves. Do the same yourself while you debug. It's slow, but it can't be wrong.

## Test it

```
python3 -m grader 11.2
```
