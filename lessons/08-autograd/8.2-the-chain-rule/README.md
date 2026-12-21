# Lesson 8.2: The chain rule

**Turn in:** `Value.backward` and `Value.freeGraph` in [`lessons/jack/Value.jack`](../../jack/Value.jack).

## Background

**The chain rule, in pictures.** If L depends on c and c depends on a, then a nudge to a reaches L through c: ∂L/∂a = ∂L/∂c · ∂c/∂a. In a graph, that means gradients flow **backwards**, from the output toward the inputs, each node multiplying by its local derivative and passing the result on.

```
 forward:   a ──► c ──► L        values flow right
 backward:  a ◄── c ◄── L        gradients flow left
          ∂L/∂a  ∂L/∂c  1.0
```

This is **backpropagation**, popularised for neural networks by Rumelhart, Hinton and Williams in 1986. It computes the gradient of the loss with respect to *every* parameter in roughly the same time as one forward pass, whether there are ten parameters or a trillion. Without it, deep learning would be impossible: computing each gradient separately would cost one full pass per parameter.

**Order matters.** A node can only pass its gradient down once it has received contributions from *every* node that uses it. A topological sort (each node after all of its inputs), walked backwards, guarantees that. It's the same algorithm build systems like `make` use to decide what to compile first, run in reverse.

**Reverse mode versus forward mode.** There are two ways to apply the chain rule. *Forward mode* pushes derivatives along with values from inputs to outputs, which is efficient when there are few inputs. *Reverse mode*, the one you're building, pulls derivatives back from the output, which is efficient when there's one output (the loss) and many inputs (the parameters). Neural networks are the extreme case of the second, which is why every framework uses reverse mode.

**Memory: the hidden cost of training.** To run the backward pass, every intermediate value from the forward pass has to be kept until its gradient has been computed. That's why training uses far more memory than inference: the whole graph has to be stored. Large models use tricks like *gradient checkpointing* (recomputing some values instead of storing them) to fit. Your `freeGraph()` deals with the other side of the problem: once a step is done, the graph must go, or the heap fills up within a few steps.

**Parameters live on.** Parameters are the only nodes that survive from one training step to the next; everything else is rebuilt every time. PyTorch makes the same distinction between "leaf" tensors that require gradients (parameters) and the temporary graph built on top of them.

## The idea

`step()` handles one node. `backward()` handles the whole graph below a value L: set L.grad = 1.0 (256), then call `step()` on every node, **each one only after every node that uses it has already passed its gradient down**. That order is a reversed topological sort:

```
visit(v):
    if v is marked: return
    mark v
    for each input of v: visit(input)
    append v to the list
backward():  visit(this); grad = 1.0; call step() on the list from the end to the start
```

Parameters and constants have no inputs. Use the `mark` field as the "visited" flag, and set it back to 0 afterwards, so the next `backward()` (in training, there's one per step) starts clean. The list needs storage: an `Array` big enough for your largest graph (a few hundred nodes is plenty here), disposed at the end.

Gradients **accumulate**: `backward()` doesn't zero anything except by setting L.grad. Before each training step, set the parameters' grads to 0 yourself (lesson 8.4's `zeroGrad`).

**Freeing a graph.** Every operation allocated a new `Value`; a training loop builds thousands of them. `freeGraph()` frees this node and every node below it, **except parameters** (op 0), which must survive to the next step. Constants (op 6) are freed. Free each node exactly once, even if it is used twice.

The tests build random graphs with shared nodes, call `backward()` on the last node and compare every gradient with the reference, then check that `freeGraph()` gave back the memory.

## Test it

```
python3 -m grader 8.2
```
