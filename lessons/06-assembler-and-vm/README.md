# Module 6: Assembler and VM extensions

**Goal:** make every new instruction reachable from assembly and from the VM language.

Part I built hardware that nothing can use yet: no assembler knows `FMUL`, and no VM program can ask for an exponential. In this module you extend your own nand2tetris assembler and VM translator, and write the first Hack-AI programs by hand, including one that drives the matrix unit.

| Lesson | You build | Turn in |
| --- | --- | --- |
| [6.1 New mnemonics](6.1-new-mnemonics/) | Your assembler, extended | your assembler (via `toolchain.json`) |
| [6.2 Hand-written AI code](6.2-hand-written-ai-code/) | A dot product with `FMUL` | `Dot4.asm` |
| [6.3 Driving the MXU](6.3-driving-the-mxu/) | A 4 × 4 matrix product on the MXU | `MatTile.asm` |
| [6.4 VM commands](6.4-vm-commands/) | Your VM translator, extended | your VM translator (via `toolchain.json`) |

**You'll understand:** how new hardware becomes reachable from software, layer by layer, without breaking anything above it.

## Your toolchain

From here on the course uses the tools you wrote in nand2tetris, in whatever language you wrote them. Copy them into this repository (a `tools/` folder is a good place) and tell the grader how to run them in `toolchain.json`, at the top of the repository:

```json
{
  "assembler": "python3 tools/Assembler.py {file}",
  "vm_translator": "python3 tools/VMTranslator.py {file}",
  "jack_compiler": "python3 tools/JackCompiler.py {dir}"
}
```

The commands run from the repository's top folder. `{file}` or `{dir}` is replaced by the path the grader wants processed, and your tool must follow the nand2tetris conventions:

| Tool | Input | Output |
| --- | --- | --- |
| assembler | `X.asm` | `X.hack` in the same folder |
| VM translator | `X.vm` (a single file: no bootstrap code) | `X.asm` in the same folder |
| Jack compiler | a folder of `.jack` files | one `.vm` file per class, in the same folder |

A Java tool would be `"java -cp tools Assembler {file}"`, a compiled one `"tools/assembler {file}"`. If your tools need something other than Python, add a step that installs it to `.github/workflows/autograder.yml` so the grader also works on GitHub.

The Hack-AI computer the grader runs your programs on is a fast emulator of the `ComputerAI` you built, with the same memory map and timing.
