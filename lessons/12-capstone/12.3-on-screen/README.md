# Lesson 12.3: On screen

**Turn in:** `Generate.words` and `Generate.run` in [`lessons/jack/Generate.jack`](../../jack/Generate.jack).

## The idea

`words(m, count, invT)` writes count words. Each one starts from a reset model and the token '.', and samples one character at a time with `Sample.pick` until it draws '.' (or the context is full after 16 steps), then writes a '.':

```
for each word:
    m.reset();  t = 0
    loop:
        logits = m.step(t);  t = Sample.pick(logits, invT)
        if t = 0: stop
        write Embed.char(t)
        if that was the 16th step: stop
    write '.'
```

**Writing** a character means two things: print it with `Output.printChar`, and store its code in the **RAM log**, RAM[24480 + k] for the k-th character since `words` was called (k < 96). The log sits in the last rows of screen memory, so it shows as a thin line of dots at the bottom of the screen. In lesson 12.4 the grader reads your machine's words from there.

`run(count)` is the program a user sees: build the model (this takes a while: 3,968 weights to read), wait for a key press, use the key's code as the random seed, and write count words at temperature 1.0 (invT = 256). Each key gives different words.

The tests run `words` with a hidden seed and temperature, and `run` with a key held down, and compare both the printed text and the RAM log with the reference.

## Test it

```
python3 -m grader 12.3
```
