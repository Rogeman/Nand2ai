# Module 12: Capstone, generating text on Hack-AI

**Goal:** the full machine, from NAND gates to a computer that writes.

Everything comes together here: your ComputerAI from Part I, your toolchain and libraries from Part II, your model from module 10 and your trained weights from module 11. The model gives 32 scores for the next character. This module turns those scores into text, one character at a time, and then the grader boots your whole machine and lets it write.

| Lesson | You build | Turn in |
| --- | --- | --- |
| [12.1 Greedy decoding](12.1-greedy-decoding/) | Always the most likely character | `Generate.complete` |
| [12.2 Sampling](12.2-sampling/) | A random draw with a temperature | `Sample.jack` |
| [12.3 On screen](12.3-on-screen/) | Words on the screen, a key press for a seed | `Generate.words`, `Generate.run` |
| [12.4 Final submission](12.4-final-submission/) | The whole machine | your OS in `os/`, plus everything before |

**You'll understand:** the whole path from a NAND gate to a machine that writes, and that sampling and "creativity" are a random number and a division.

Your classes go in [`lessons/jack/`](../jack/).
