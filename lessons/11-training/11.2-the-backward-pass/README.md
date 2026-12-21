# Lesson 11.2: The backward pass

**Turn in:** `loss_and_grads` in [`lessons/python/grads.py`](../../python/grads.py).

## Background

**Cross-entropy: measuring surprise.** The loss −log p(correct) has a nice reading: it's how *surprised* the model is by the right answer, in nats (or bits, with log₂). Probability 1 costs nothing; probability 0.5 costs 0.69; probability 0.01 costs 4.6. Averaged over a text, it's the number every LLM paper reports, often as *perplexity* = e^loss: a loss of 2.2 means the model is, on average, as unsure as if it were choosing uniformly among e^2.2 ≈ 9 characters.

**Why this loss.** Cross-entropy is what you get from maximum likelihood: making the training text as probable as possible under the model. It also has a famously clean gradient when combined with softmax, the probabilities minus the one-hot target, which is why every framework fuses the two into one operation.

**Backprop with matrices.** Module 8 built backpropagation one scalar at a time. Here every node is a whole matrix, but the logic is identical: walk the forward pass in reverse, and at each operation turn the output's gradient into its inputs' gradients. The matrix rules come from the scalar ones; for Y = A·B each Y[i][j] sums A[i][k]·B[k][j], so each A[i][k] collects contributions from a whole row of dY, which is what dY·Bᵀ computes. A handy check: every gradient has exactly the same shape as the thing it's the gradient of.

```
 forward:   tokens → x → rms → q,k,v → attn → +x → rms → ffn → +h → rms → logits → loss
 backward:  d tok  ← dx ← ... ← ... ← ... ← dh ← ... ← ... ← dh' ← ... ← dlogits ← 1
```

**Shared parameters add up.** When one tensor is used in two places, its gradient is the sum of the gradients from both, exactly the `+=` rule from Module 8. Weight tying (tok used for input and output) and residual connections are the two cases here.

**Gradient checking.** A numerical derivative, (L(p+ε) − L(p−ε)) / 2ε, needs two forward passes per parameter, far too slow for training but perfect for testing. Every framework's test suite does this (PyTorch calls it `gradcheck`). If your analytic gradient and the numerical one agree to several digits for every parameter, your backward pass is right.

**What frameworks automate.** This lesson is what `loss.backward()` does in PyTorch. Writing it once by hand shows why training needs memory for all the forward activations (each backward rule needs them), and why a model's backward pass costs about twice as many FLOPs as its forward pass.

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
