# Lesson 12.1: Greedy decoding

**Turn in:** `Generate.complete` in [`lessons/jack/Generate.jack`](../../jack/Generate.jack).

## The idea

A language model writes by predicting one token, appending it, and predicting again. The simplest rule for picking the token is **greedy**: always take the one with the highest score.

```
complete(m, prompt):
    m.reset()
    logits = m.step(0)                         the start token '.'
    for each character c of prompt:
        logits = m.step(Embed.token(c))
    loop:
        t = argmax of logits
        print Embed.char(t)
        if t = 0 (a '.') or the context is full: stop
        logits = m.step(t)
```

The context is full after 16 steps (positions 0 to 15): print the character the last step predicted, then stop. Prompts have at most 15 characters. Use `Model.step`, with its KV cache, not `forward`; each new character then costs one step, not a whole sequence. Dispose of every logits tensor you're done with.

Greedy decoding is deterministic: the same prompt always gives the same completion. With your trained weights, try "ma" or "jo" and you'll see the most typical name the model knows. From an empty prompt, it writes the same word every time. That's why 12.2 adds randomness.

The tests load a course-made random-weight ROM (so the words are nonsense) and compare the printed text for hidden prompts with the reference.

## Test it

```
python3 -m grader 12.1
```
