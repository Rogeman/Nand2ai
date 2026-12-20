# nand2AI: Building an AI computer from first principles

The full course outline. **All 12 modules are built** (see the [main README](../README.md)): each lesson has a README, starter files and an automatic grader. This document is the overview; where a lesson README and this outline differ in detail, the README is the contract.

## What nand2AI is

nand2AI extends the Hack computer from nand2tetris into a small AI machine, and ends with a tiny language model generating text on hardware you built from NAND gates. It is 58 short lessons in 12 modules. Each lesson builds on the one before and ends with a deliverable you submit and the course tests automatically.

The goal is understanding, not performance. Every building block of a modern AI system appears once, in its simplest honest form: fixed-point arithmetic, multiply-accumulate, a systolic matrix unit, lookup-table nonlinearities, a tensor library, automatic differentiation, attention, a transformer block, quantization and sampling.

**Prerequisite:** nand2tetris Parts I and II (projects 1–12). nand2AI starts from your finished Hack computer, assembler, VM translator, Jack compiler and Jack OS.

**The capstone:** a character-level transformer of 3,968 parameters, trained offline on a list of first names, stored in a weight ROM, and run on your Hack-AI computer: the grader boots your own `ComputerAI` and then runs your compiled program to the end. It writes new names one character at a time.

**Course structure**

- **Part I: Hardware (modules 1–5, 25 lessons).** New chips in HDL, built only from nand2tetris chips, ending with the Hack-AI CPU.
- **Part II: Software stack (modules 6–8, 15 lessons).** Extend the toolchain, write a tensor library in Jack, and train a small network entirely on your own hardware.
- **Part III: Models (modules 9–12, 18 lessons).** Attention, a transformer block, offline training with quantization, and the capstone.

## Ground rules

nand2AI keeps the nand2tetris contract: every chip is HDL built from chips you already made, every lesson ships with test scripts, and you move up only when the tests pass.

**Tools**

- The course grader, `python3 -m grader`: an HDL simulator, a Hack-AI CPU emulator and a VM emulator in plain Python, plus a bit-exact reference of every chip and library function.
- The nand2tetris Hardware Simulator, CPU Emulator and VM Emulator, optional, for trying things by hand (the HDL lessons ship `.tst` and `.cmp` files for them).
- Your own toolchain from nand2tetris, written in any language, which you extend here and name in `toolchain.json`.
- Python with NumPy for offline training in module 11.

**Tests**

Every lesson ends with one deliverable that the course grades automatically. Expected outputs come from a Python reference that reproduces Hack-AI’s fixed-point rounding exactly, so results must match bit for bit, not “approximately”. The next section describes the grading.

**One allowed generator.** Lookup-table ROMs (module 3) and the weight ROM (lesson 11.5) have hundreds of constant entries. You write a script that generates their HDL or ROM image, the way a real ROM is burned by a programmer rather than wired by hand. Nothing else is generated. The 4K-word `WeightROM` itself is a course builtin chip, like `ROM32K`, because its contents come from a file.

**Number format: Q8.8 fixed point**

Hack-AI uses 16-bit two’s complement words with 8 integer bits (including the sign) and 8 fraction bits. The value of a word is its integer reading divided by 256.

| Property | Value |
| --- | --- |
| Range | −128.0 to +127.996 |
| Resolution | 1/256 ≈ 0.0039 |
| 1.0 is stored as | 256 (0x0100) |
| −0.5 is stored as | −128 (0xFF80) |
| Addition | Plain Add16, no change |
| Multiplication | 32-bit product, keep bits 8–23, saturate |
| Accumulators | 32 bits (Q16.16), rounded back to Q8.8 at the end |

This choice keeps the hardware buildable from gates. It also turns quantization, the technique that runs today’s models on phones, into something you live with in every module rather than read about.

**Extending the instruction set**

A Hack C-instruction always starts with `111`: bit 15 marks it, and bits 14 and 13 are unused and set to 1. Hack-AI gives meaning to the other patterns, so every original Hack program still runs unchanged.

| Prefix | Meaning |
| --- | --- |
| `0` | A-instruction (unchanged) |
| `111` | C-instruction (unchanged) |
| `110` | Scalar AI op on the ALU path: FMUL, RELU, EXP, RECIP, RSQRT, RAND |
| `10x` | Reserved for later extensions |

The matrix unit is reached through memory-mapped registers, the same way Hack reaches the screen and keyboard. That keeps the instruction format small and makes the accelerator feel like the real thing: a device the CPU feeds and reads.

**Memory budget**

Hack has 32K words of instruction ROM but only 16K words of data RAM, and the Jack heap gets about 14K of that. Model weights therefore live in a separate 4K-word weight ROM behind a read port (write an address to WADDR, read WDATA), as on a real accelerator. The model copies them into the heap once; activations and the KV cache live in RAM too.

The tiny transformer that fits:

| Part | Shape | Parameters |
| --- | --- | --- |
| Token embedding | 32 symbols × 16 | 512 |
| Position embedding | 16 positions × 16 | 256 |
| Attention Q, K, V, O | 4 × 16 × 16 | 1,024 |
| MLP | 16 → 64 → 16, with biases | 2,128 |
| RMSNorm gains | 3 × 16 (two in the block, one final) | 48 |
| Output layer | tied to token embedding | 0 |
| **Total** |  | **3,968** |

The 32K instruction ROM is the other tight limit: the Jack OS plus the inference program must fit. The grader keeps only the functions reachable from `Sys.init` and replaces the OS's `Output` with a text-free one; with a plain nand2tetris VM translator the course solution then takes about 27,000 words.

## How lessons work

The course is 58 lessons in 12 modules. Each lesson takes one to three evenings, ends with exactly one deliverable, and unlocks the next lesson when the autograder passes it.

**Every lesson has the same four parts**

1. **Reading:** one or two pages on the idea, with a worked example.
2. **Starter kit:** stub files with the exact interface (chip pins, function signatures, file names) and a set of public tests you can run locally.
3. **Deliverable:** the file or files named in the lesson table. Nothing else is graded.
4. **Autograder:** `python3 -m grader <lesson>` gives pass or fail per test, plus the first failing value.

**Submitting**

Each student works in their own fork of the course repository. Running `python3 -m grader` grades locally; pushing to the fork runs the same grader in GitHub Actions. You can resubmit as often as you like; the latest push counts.

**What the autograder does**

1. **Interface check.** File names, chip names, IN/OUT pins or function signatures match the stub.
2. **Parts check (HDL only).** The grader reads the `PARTS:` section and rejects chips that are not on the lesson’s allowlist. Typically that is nand2tetris chips plus your own chips from earlier lessons, so nothing can be skipped with a shortcut.
3. **Public tests.** The same tests that came with the starter kit.
4. **Hidden tests.** New test vectors, generated at grading time by the reference model with random inputs, so passing requires a correct design rather than a memorised `.cmp` file.
5. **Limits, where a lesson sets them.** Clock-cycle budgets for performance lessons (such as the MXU matmul), ROM size for programs, loss targets for training.

**How each kind of deliverable is tested**

| Deliverable | Run by | Passes when |
| --- | --- | --- |
| `.hdl` chip | The grader's HDL simulator, with public and hidden test vectors | Every output equals the reference chip's |
| `.asm` program | Your assembler, then the grader's Hack-AI emulator | RAM cells equal expected values |
| Assembler, VM translator or compiler change | Run on public and generated inputs, output run in the Hack-AI or VM emulator | Output identical to the reference, or programs produce the expected values |
| `.jack` class | Your Jack compiler, then the grader's VM emulator with a course test program | Every output equals the same test program run on the course's reference classes |
| `.py` script | Imported by the grader | Numeric checks pass (float reference, gradient check or loss target) |

**Not getting stuck**

Later lessons use your own earlier chips and libraries, as in nand2tetris. If an earlier piece has a bug the hidden tests missed, the grader reruns the failing lesson with the course’s reference version swapped in. It tells you which of your earlier deliverables caused the failure, so you can fix the real cause and keep going.

## Part I: Hardware

Part I turns the Hack computer into Hack-AI in 25 lessons. Every deliverable is an HDL chip built from nand2tetris chips plus your own earlier chips.

### Module 1: Fixed-point arithmetic

Goal: multiply two Q8.8 numbers in hardware, with correct signs and saturation.

| Lesson | Turn in | Auto-test checks |
| --- | --- | --- |
| 1.1 Q8.8 by hand | `q88.csv`: 20 numbers converted to and from Q8.8 words | Every row matches the reference encoding |
| 1.2 Wider adders | `Add32.hdl`, `Inc32.hdl` (from two `Add16`s plus carry) | Carry across bit 15, overflow wrap, hidden random pairs |
| 1.3 A small multiplier | `Mul8.hdl`: 8 × 8 → 16-bit unsigned, shift-and-add array | All 65,536 input pairs (exhaustive) |
| 1.4 Scaling up | `Mul16.hdl`: 16 × 16 → 32-bit from four `Mul8`s and adders | Edge values, 1,000 hidden random pairs |
| 1.5 Signed numbers | `SMul16.hdl`: corrects `Mul16` for two’s complement | All four sign combinations, −32768 edge cases |
| 1.6 Fixed-point multiply | `Sat32to16.hdl`, `FMul.hdl`: keep bits 8–23, clamp on overflow | 1.0 × x = x, underflow to 0, saturation at +127.996 and −128 |

You’ll understand: why multiplication is the expensive operation in AI hardware, and what precision means physically.

### Module 2: ReLU and the MAC unit

Goal: build a neuron, a dot product plus a nonlinearity, as one clocked circuit.

| Lesson | Turn in | Auto-test checks |
| --- | --- | --- |
| 2.1 The cheapest nonlinearity | `ReLU16.hdl`: one `Mux16` on the sign bit | Negative, zero, positive, −128 and +127.996 |
| 2.2 A wide register | `Register32.hdl` | Load, hold and overwrite across clock cycles |
| 2.3 Rounding back down | `Round32to16.hdl`: Q16.16 → Q8.8, round to nearest, saturate | Halfway cases, both overflow directions |
| 2.4 Multiply-accumulate | `MAC.hdl`: `acc ← acc + a × b` when `en`, reset on `clear` | A clocked 4-term dot product; a sum that overflows 16 bits but not 32 |
| 2.5 One neuron | `Neuron4.hdl`: streams 4 inputs and weights, adds a bias, applies ReLU, raises `done` | Output and `done` timing for hidden weight sets |

You’ll understand: that a neuron is one MAC clocked n times plus a ReLU, and why accumulators are wider than the numbers they add.

### Module 3: Lookup tables and randomness

Goal: give the hardware eˣ, 1/x, 1/√x and a random-number source.

| Lesson | Turn in | Auto-test checks |
| --- | --- | --- |
| 3.1 Generating a ROM | `lutgen.py` plus the `SquareLUT.hdl` it generates (16 entries) | Generated chip passes; the script also produces correct tables for hidden functions |
| 3.2 Exponential | `ExpROM.hdl` (generated, 256 entries) and `ExpLUT.hdl`: eˣ for x in \[−8, 0) | All 65,536 inputs against the reference |
| 3.3 Division and roots | `RecipROM.hdl`, `RSqrtROM.hdl` (generated), `RecipLUT.hdl` (1/x), `RSqrtLUT.hdl` (1/√x), normalising the input by powers of two | All 65,536 inputs against the reference |
| 3.4 Pseudo-randomness | `LFSR16.hdl`: shift register with XOR feedback and a `seed` input | First 100 outputs for two seeds; period of 65,535 |

You’ll understand: how chips approximate expensive functions, why softmax subtracts the maximum first, and where a model’s “randomness” comes from.

### Module 4: The systolic matrix unit

Goal: multiply 4 × 4 matrices in hardware the way a TPU does.

| Lesson | Turn in | Auto-test checks |
| --- | --- | --- |
| 4.1 Processing element | `PE.hdl`: a MAC that passes `a` right and `b` down each clock | Accumulation and both pass-through outputs, cycle by cycle |
| 4.2 A 2 × 2 grid | `Systolic2x2.hdl` | 2 × 2 products with hand-skewed inputs; partial sums per cycle |
| 4.3 Skewing the inputs | `Skew4.hdl`: delay lines that stagger row i by i clocks | Output timing for a full 4 × 4 input |
| 4.4 The full array | `SystolicArray4x4.hdl` | Identity × B = B, hidden random tiles, result ready after 10 clocks |
| 4.5 The MXU | `MXU.hdl`: array plus tile registers, a control register (fresh or accumulating product) and `done` | Back-to-back and accumulating tiles; `done` raised on the right cycle |

You’ll understand: why moving data matters as much as arithmetic, and why everything in AI is turned into matrix products.

### Module 5: The Hack-AI CPU and computer

Goal: attach all the new hardware to Hack without breaking a single original program.

| Lesson | Turn in | Auto-test checks |
| --- | --- | --- |
| 5.1 Decoding new instructions | `AIDecode.hdl`: recognises the `110` prefix and its operation bits | Every opcode, plus every original C-instruction passed through unchanged |
| 5.2 The extended ALU | `ALUAI.hdl`: routes inputs to `FMul`, `ReLU16`, the LUTs or the LFSR | Each new operation; the original `ALU.tst` still passes |
| 5.3 The CPU | `CPUAI.hdl` | New `CPUAI.tst`; the original `CPU.tst` still passes |
| 5.4 Memory map and weights | `MemoryAI.hdl`: RNG seed, weight port and MXU registers above 24576, with the course's builtin `WeightROM` | Reads and writes at every range boundary; screen and keyboard unchanged |
| 5.5 The computer | `ComputerAI.hdl` | Original `Add`, `Max` and `Rect` programs, plus a hidden program that runs one MXU tile |

You’ll understand: how an accelerator is attached to a general-purpose CPU, and the cost of moving data between them.

## Part II: Software stack

Part II makes the new hardware usable from assembly and Jack in 15 lessons, and ends with a network that learns XOR entirely on Hack-AI.

### Module 6: Assembler and VM extensions

Goal: make every new instruction reachable from assembly and from the VM language.

| Lesson | Turn in | Auto-test checks |
| --- | --- | --- |
| 6.1 New mnemonics | Your assembler, extended with `FMUL`, `RELU`, `EXP`, `RECIP`, `RSQRT`, `RAND` and the `MXU` and `WROM` symbols | Assembles `AITest.asm` and hidden files; output identical to the reference `.hack` |
| 6.2 Hand-written AI code | `Dot4.asm`: a 4-term Q8.8 dot product using `FMUL` | CPU Emulator: result in RAM for hidden input vectors |
| 6.3 Driving the MXU | `MatTile.asm`: loads two tiles, starts the MXU, waits for `done`, stores the result | CPU Emulator: 16 result cells for hidden tiles |
| 6.4 VM commands | Your VM translator, extended with `fmul`, `relu`, `exp`, `recip`, `rsqrt`, `rand` | Translated test programs leave the expected values on the stack |

You’ll understand: how new hardware becomes reachable from software, layer by layer, without breaking anything above it.

### Module 7: The Jack Fixed and Tensor libraries

Goal: a small NumPy for Hack-AI, with matrix products on the MXU.

| Lesson | Turn in | Auto-test checks |
| --- | --- | --- |
| 7.1 Compiler intrinsics | Your Jack compiler: `Fixed.mul`, `Fixed.relu` and the others compile to single VM commands | Generated VM contains the commands, not calls; test programs give correct results |
| 7.2 Fixed-point numbers in Jack | `Fixed.jack`: `fromInt`, `toInt`, `fromRatio`, `print` | Results and printed decimals match the reference |
| 7.3 Tensors | `Tensor.jack`: `new`, `get`, `set`, `add` (with row broadcast), `scale`, `transpose`, `dispose` | Results bit-exact; heap is back to its start size after `dispose` |
| 7.4 Matrix product in software | `Tensor.matmul` as a plain loop | Hidden shapes up to 16 × 64, bit-exact |
| 7.5 Matrix product on the MXU | `Tensor.matmul` split into 4 × 4 tiles fed to the MXU | Same results as 7.4, within a clock-cycle budget the software loop cannot meet |
| 7.6 Row operations | `Tensor.softmax`, `Tensor.argmax` | Bit-exact on hidden inputs, including all-equal, saturated and very negative rows |

You’ll understand: what a tensor library like NumPy or PyTorch does underneath: memory layout, tiling, and dispatching work to an accelerator.

### Module 8: Autograd, and training XOR on-chip

Goal: prove learning can happen on your own hardware, with backpropagation written by hand.

| Lesson | Turn in | Auto-test checks |
| --- | --- | --- |
| 8.1 One operation, both ways | `Value.jack`: `add` and `mul` with their local gradients | Forward values and gradients of single operations |
| 8.2 The chain rule | `Value.backward()`: reverse topological order over the graph | Gradients of hidden expressions with shared nodes against the reference |
| 8.3 Activation and loss | `Value.relu`, `Value.tanh` (via `EXP`), mean squared error | Gradients and loss values |
| 8.4 Neurons and layers | `Neuron.jack`, `Layer.jack`, `MLP.jack` | Forward pass and parameter gradients of a fixed 2–2–1 network |
| 8.5 Training | `TrainXOR.jack`: the training loop | After the run, all four XOR cases are on the correct side of 0.5; the printed loss falls |

You’ll understand: backpropagation as plain bookkeeping, and why training needs more precision than inference.

## Part III: Models

Part III builds a transformer on Hack-AI one piece at a time in 18 lessons, trains it offline, and runs it as the capstone. Every Jack deliverable here is checked bit for bit against the Python reference fed the same inputs and weights.

### Module 9: Embeddings and attention

Goal: one causal attention head running on Hack-AI.

| Lesson | Turn in | Auto-test checks |
| --- | --- | --- |
| 9.1 From characters to vectors | `Embed.jack`: characters to tokens, token row plus position row | Every token; vectors for hidden sequences and tables |
| 9.2 Queries, keys and values | `Attention.new`, `Attention.qkv`: three `matmul`s against weight tensors | Q, K and V for hidden inputs and weights |
| 9.3 Attention scores | `Attention.scores`: Q · Kᵀ × 1/4, future positions masked | Scores matrix, masked entries exactly −128 |
| 9.4 The full head | `Attention.forward`: causal softmax per row, multiply by V, project with O | Output for a 4-token, a 16-token and a hidden-length sequence |
| 9.5 The KV cache | `Attention.reset`, `Attention.step`: one new position using cached K and V | Step-by-step results equal full recomputation at every position |

You’ll understand: what attention computes, why the 1/√d scaling and the mask exist, and what a KV cache saves.

### Module 10: The transformer block

Goal: the complete model forward pass, reading weights from the weight ROM.

| Lesson | Turn in | Auto-test checks |
| --- | --- | --- |
| 10.1 Normalisation | `RMSNorm.jack` using `RSQRT` | Bit-exact on hidden vectors, including near-zero and huge ones |
| 10.2 The feed-forward network | `FeedForward.jack`: 16 → 64 → 16 with ReLU | Output for hidden inputs and weights |
| 10.3 The block | `Block.jack`: x + Attention(RMSNorm(x)), then x + FeedForward(RMSNorm(x)) | Output, whole and step by step; residual path verified by zeroing W_O |
| 10.4 The model | `Model.jack`: embed, block, final norm, logits via the tied embedding, weights from `WeightROM` | 32 logits for each position, whole and step by step, with course-made random-weight ROMs |

You’ll understand: the architecture behind GPT-style models, at a size where every number can be printed.

### Module 11: Offline training and quantization

Goal: train the model in floating point, then shrink it to Q8.8 without losing what it learned. Python with NumPy, no deep-learning frameworks.

| Lesson | Turn in | Auto-test checks |
| --- | --- | --- |
| 11.1 The model in NumPy | `model.py`: forward pass of the same architecture | Logits match the float reference on random weights (tolerance 1e-5) |
| 11.2 The backward pass | `grads.py`: loss and gradients for every parameter, by hand | Loss equal to the reference; numerical gradient check on random weights |
| 11.3 Training | `train.py` plus `weights.npz`, trained on the course's list of first names | Held-out loss below 2.20 nats per character (a bigram model scores 2.34) |
| 11.4 Quantization | `quantize.py`: float weights to Q8.8, with quantization-aware fine-tuning if needed | The bit-exact Q8.8 model's held-out loss within 0.05 of your float loss |
| 11.5 Burning the ROM | `romgen.py` plus `weights.rom` in the layout `Model.jack` expects | Every word equals your quantized weights in the agreed layout |

You’ll understand: what training a language model involves, why quantization works at all, and that a model file is a block of numbers in an agreed layout.

### Module 12: Capstone, generating text on Hack-AI

Goal: the full machine, from NAND gates to a computer that writes.

| Lesson | Turn in | Auto-test checks |
| --- | --- | --- |
| 12.1 Greedy decoding | `Generate.complete`: always pick the highest-scoring character | Completions of hidden prompts equal the reference's |
| 12.2 Sampling | `Sample.jack`: softmax with temperature, draw with `RAND` | With fixed seeds, every pick matches the reference exactly |
| 12.3 On screen | `Generate.words`, `Generate.run`: print each character as it is produced and log it in RAM; a key press seeds the generator | Printed text and the RAM log equal the reference |
| 12.4 Final submission | Your OS, plus your `ComputerAI.hdl`, toolchain, Jack library and `weights.rom` | The grader builds the program with your toolchain, boots it on your ComputerAI, then runs it to the end and checks the words for two keys against the reference running your weights |

You’ll understand: the whole path from a NAND gate to a machine that writes, and that sampling and “creativity” are a random number and a division.

## Roadmap and resources

The 12 modules stack like nand2tetris: each part runs on the one below, and the capstone uses every chip and library you built.

```mermaid
flowchart BT
  F["Foundation: your finished nand2tetris (NAND to Hack computer to Jack OS)"]
  P1["Part I: Hardware (HDL)<br/>1 Fixed point · 2 MAC · 3 LUTs · 4 Systolic · 5 Hack-AI CPU"]
  P2["Part II: Software stack<br/>6 Assembler + VM · 7 Fixed + Tensor · 8 Autograd"]
  P3["Part III: Models<br/>9 Attention · 10 Transformer · 11 Training · 12 Capstone"]
  F --> P1 --> P2 --> P3
```

Read it bottom up: Part I is chips, Part II makes them programmable, Part III turns them into a model.

**Rough effort**, assuming a nand2tetris pace of evenings and weekends. These are guesses to plan with, not measurements.

| Part | Modules | Estimate | Hardest step |
| --- | --- | --- | --- |
| I: Hardware | 1–5 | 6–8 weeks | Systolic array timing (module 4) |
| II: Software stack | 6–8 | 4–6 weeks | Fitting the Jack code in 32K words of ROM |
| III: Models | 9–12 | 6–8 weeks | Bit-exact match with the Python reference |

**Settled while building:** the weight ROM is a builtin chip and the LUT ROMs are generated HDL. Q8.8 is enough for inference: the course model's quantized loss is within 0.001 nats of its float loss. On-chip training (module 8) stays in Q8.8 for the tiny XOR network.

**Open question**

- Should the course be published (for example on zonalibre.org) with starter files and test scripts, like nand2tetris?

**Resources**

- [nand2tetris](https://www.nand2tetris.org): the course, tools and *The Elements of Computing Systems* (2nd edition), which nand2AI builds on.
- [micrograd](https://github.com/karpathy/micrograd) by Andrej Karpathy: the scalar autograd that module 8 rebuilds in Jack.
- [makemore](https://github.com/karpathy/makemore): character-level models that generate names, the closest reference for modules 9–12.
- [nanoGPT](https://github.com/karpathy/nanoGPT): a minimal GPT training codebase for comparison with module 11.
- [Build a Large Language Model (From Scratch)](https://www.manning.com/books/build-a-large-language-model-from-scratch) by Sebastian Raschka: a book-length path through Part III.
- [In-Datacenter Performance Analysis of a Tensor Processing Unit](https://arxiv.org/abs/1704.04760) (Jouppi et al., 2017): Google’s TPU paper, the real-world version of module 4.
- [Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference](https://arxiv.org/abs/1712.05877) (Jacob et al., 2017): the method behind lesson 11.4’s quantization.

Links are given from general knowledge and were not re-checked when this doc was written.
