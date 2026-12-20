# Module 9: Embeddings and attention

**Goal:** one causal attention head running on Hack-AI.

Part III builds a small GPT-style language model that writes made-up words one character at a time. This module builds its two most important pieces. An embedding turns each character into a vector of 16 numbers. Attention lets every position look back at the earlier ones and decide which of them matter for predicting the next character.

The sizes stay the same for the rest of the course:

| Name | Value | Meaning |
| --- | --- | --- |
| V | 32 | vocabulary: '.', a–z, space, '-', apostrophe, and 2 unused tokens |
| D | 16 | the width of every vector |
| N | 16 | the context: positions the model can see |

| Lesson | You build | Turn in |
| --- | --- | --- |
| [9.1 From characters to vectors](9.1-from-characters-to-vectors/) | Tokens and embeddings | `Embed.jack` |
| [9.2 Queries, keys and values](9.2-queries-keys-and-values/) | Three projections | `Attention.new`, `qkv` |
| [9.3 Attention scores](9.3-attention-scores/) | Q·Kᵀ, scaled and masked | `Attention.scores` |
| [9.4 The full head](9.4-the-full-head/) | Softmax, mix the values, project | `Attention.forward` |
| [9.5 The KV cache](9.5-the-kv-cache/) | One position at a time | `Attention.reset`, `step` |

**You'll understand:** what attention computes, why the 1/√D scaling and the mask exist, and what a KV cache saves.

Your classes go in [`lessons/jack/`](../jack/). Every number is Q8.8 and every matrix product goes through your `Tensor.matmul`, so the MXU does the heavy lifting.
