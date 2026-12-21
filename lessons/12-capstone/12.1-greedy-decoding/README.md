# Lesson 12.1: Greedy decoding

**Turn in:** `Generate.complete` in [`lessons/jack/Generate.jack`](../../jack/Generate.jack).

## Background

**From scores to text.** Your model's output is 32 numbers per step. It doesn't "write" anything by itself: some rule, outside the network, has to turn those scores into one chosen token. That rule is called the **decoding strategy**, and the same trained model can behave quite differently depending on which one you use. Every chatbot runs one of these loops around its network.

**Greedy decoding.** The simplest rule takes the highest score every time. It's cheap and deterministic, which makes it useful for testing (the same prompt always gives the same output) and for tasks with one right answer, like translation or code completion at low temperature.

```
 step:     0     1     2     3
 input:   '.'   'm'   'a'   'r'
 top-3:   m .21  a .40  r .33  y .28
          j .12  i .18  x .15  i .22
          a .09  o .11  t .11  . .19
 greedy:   m     a     r     y      → "mary"
```

**Why greedy isn't enough.** Always taking the single most likely token tends to produce bland, repetitive text, and it can't produce anything the model thinks is the second-best option, even when many options are nearly equally good. A sequence of locally best choices isn't necessarily the most likely whole sequence, either: a slightly less likely first letter might lead to a much more likely name.

**Beam search.** One classic fix keeps the k most likely partial sequences at each step instead of one, and picks the best complete one at the end. It's standard in machine translation and speech recognition. For open-ended text, people found beam search still produces dull, repetitive output, which is why chat models mostly use sampling (next lesson).

**The prompt is just a prefix.** "Completing a prompt" means feeding the given characters through the model first, ignoring its predictions for them, and then letting it continue. That's exactly how an LLM handles your question: the prompt is processed (the prefill), then generation starts from its last position. With the KV cache, each prompt character costs one step.

**Stopping.** A model needs a way to say "I'm done". Here it's predicting '.', the same token that started the word. Real LLMs have a special end-of-sequence token for the same purpose, plus a maximum length, the equivalent of your full context, as a safety net.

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
