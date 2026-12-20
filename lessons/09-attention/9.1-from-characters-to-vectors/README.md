# Lesson 9.1: From characters to vectors

**Turn in:** `Embed.jack` in [`lessons/jack/`](../../jack/Embed.jack).

## The idea

A model can't do arithmetic on letters, so each character first becomes a **token**, a small integer:

| Token | 0 | 1 … 26 | 27 | 28 | 29 | 30, 31 |
| --- | --- | --- | --- | --- | --- | --- |
| Character | `.` | `a` … `z` | space | `-` | `'` | unused (`?`) |

Token 0, the full stop, marks both the start and the end of a word: the model is given `.` and asked what comes next, and it says a word is finished by predicting `.` again. Upper-case letters map to the same tokens as lower-case ones, and any other character becomes 0.

Then each token becomes a vector. The model learns a table `tok` with one row of D = 16 numbers per token, and the embedding of a token is just its row. On its own that loses the order of the characters ("dog" and "god" would look the same to attention), so a second table `pos` has one row per position, and the input to the model at position i is

```
x[i] = tok[token i] + pos[i]
```

Both tables are ordinary `Tensor`s: V × D and N × D. Lesson 10.4 reads them from the weight ROM; here the test gives them to you.

| Function | Does |
| --- | --- |
| `Embed.token(c)` | the token of character code c |
| `Embed.char(t)` | the character code of token t |
| `Embed.forward(tokens, n, tok, pos)` | a new n × D tensor, row i = row `tokens[i]` of tok + row i of pos |

The test converts hidden character codes and every token, then embeds hidden token sequences with hidden tables.

## Test it

```
python3 -m grader 9.1
```
