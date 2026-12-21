# Lesson 9.1: From characters to vectors

**Turn in:** `Embed.jack` in [`lessons/jack/`](../../jack/Embed.jack).

## Background

**From hand-built nets to language.** Module 8 trained small networks on numbers. Language models do the same thing on text: given the characters so far, predict the next one. To do arithmetic on text, the text has to become numbers first, in two steps.

**Tokenization.** First, cut the text into pieces from a fixed vocabulary and number them. Your model uses single characters, so the vocabulary is tiny (V = 32). Real LLMs use *subword* tokens learned with algorithms like byte-pair encoding (BPE): common words become one token, rare words split into pieces, and the vocabulary has 30,000 to 200,000 entries. GPT-2's tokenizer has 50,257. The trade-off is the same one you see here: a bigger vocabulary makes sequences shorter but the tables bigger.

**Embeddings: a learned lookup table.** A token number like 5 carries no meaning on its own: "e" is not "five times" anything. So each token gets a row of D learned numbers, its **embedding**. During training, tokens that behave alike drift towards similar vectors. In word-level models this is famous for producing geometry like *king − man + woman ≈ queen*. Note that the lookup is not a matrix product at all, just reading a row; that's why embedding tables in real models can be huge (GPT-3's is 50,257 × 12,288) and still cheap to use.

```
 token 3 ─► tok ┌─────────────┐
                │ row 0       │
                │ row 1       │
                │ row 2       │
                │ row 3  ◄────┼── this row is the vector
                │ ...         │
                └─────────────┘
```

**Why position must be added.** The attention you'll build next compares every position with every other, and it treats them as a *set*: shuffle the inputs and you get the same results, shuffled. Without help, "dog" and "god" would be the same bag of letters. The fix is to give every position its own vector and add it in. The original Transformer (Vaswani et al., 2017) used fixed sine and cosine waves of different frequencies; GPT-2 used a learned table like yours; most modern LLMs use *rotary* position embeddings (RoPE), which rotate the query and key vectors by an angle that depends on the position. All three answer the same question: how does the model know where each token is?

**Why adding is enough.** Adding two vectors seems to mix them up beyond recovery, but in 16 (or 12,288) dimensions there's plenty of room: training learns to keep "which character" and "which position" in largely separate directions, and later layers can read either one out.

**The context window.** Your position table has N = 16 rows, so the model can't look at more than 16 characters. That limit is the **context window**, and it's the same idea as the "128K context" figures quoted for real models.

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
