# Lesson 12.3: On screen

**Turn in:** `Generate.words` and `Generate.run` in [`lessons/jack/Generate.jack`](../../jack/Generate.jack).

## Background

**A complete program.** Until now, every lesson was a library function called by a test. `Generate.run` is a program a person uses: it starts, waits for input, computes and shows the result. It's the same structure as any interactive AI application, just with one key instead of a chat box.

**Seeding from the user.** A deterministic machine has no natural source of randomness. Using the code of the key the user presses as the seed is the simplest real-world source of entropy you have here. Real computers collect entropy from similar unpredictable events (keystroke timing, mouse movements, hardware noise), and game consoles of the 1980s often seeded their random generators from how long the player waited on the title screen.

**Loading takes time.** Building the model means reading 3,968 weights through the WADDR/WDATA ports and computing tokᵀ. Real LLMs have the same start-up cost at a much larger scale: loading tens of gigabytes of weights into GPU memory can take minutes, which is why inference servers keep models loaded and send many users' requests to the same running copy.

**Memory-mapped output.** Writing a character to the screen and writing it to the RAM log are both just stores to memory: Hack's screen *is* a region of RAM, mapped to pixels. Putting the log in the last rows of screen memory makes it visible (a line of dots) and readable by the grader at the same time. Debuggers and test harnesses on real hardware use the same trick, reserving a memory region where a program leaves a trace.

```
 RAM
 16384 ┌────────────────────────┐
       │ screen pixels          │  ← Output.printChar draws here
       │ ...                    │
 24480 │ log: m a r y . j o ... │  ← one RAM word per character
 24575 └────────────────────────┘
```

**Streaming.** Printing each character as soon as it's chosen, instead of waiting for the whole word, is what LLM chat interfaces call *streaming*: the user sees the answer appear token by token. It doesn't make generation faster, but it makes the wait feel shorter, and it shows clearly that the model really does produce one token at a time.

**What the words tell you.** With your trained weights, the invented names are a direct view of what the model learned: plausible letter combinations, typical endings, realistic lengths. Odd ones show its limits: 3,968 parameters and 16 characters of context.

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
