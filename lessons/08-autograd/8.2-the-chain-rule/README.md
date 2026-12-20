# Lesson 8.2: The chain rule

**Turn in:** `Value.backward` and `Value.freeGraph` in [`lessons/jack/Value.jack`](../../jack/Value.jack).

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
