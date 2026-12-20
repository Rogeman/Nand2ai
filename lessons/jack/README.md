# Your Jack library

All the Jack you write in Parts II and III lives in this folder, one file per class, the way a real library grows. Each lesson tells you which functions to fill in.

- **Stubs.** Every function you still have to write contains a `// TODO` comment. The grader treats such a function as not written yet. Replace the whole body when you write it.
- **Grading.** For a lesson, the grader compiles this whole folder with your Jack compiler (`"jack_compiler"` in `toolchain.json`), adds the lesson's test program, and runs it in the course VM emulator. The expected results come from running the same test program on the course's reference versions of the classes.
- **Not getting stuck.** Where one of your functions from an earlier lesson is unfinished, the grader uses the course's reference version instead. If a lesson fails only because of an earlier function of yours, the grader says which lesson's functions to look at.
- **Fixed field layouts.** Because the reference functions work on your objects, some classes have fields you must keep exactly as given, in the same order: `Tensor` (rows, cols, data), `Value` (data, grad, a, b, op, mark), `Attention` (wq, wk, wv, wo, q, k, v, kc, vc, t), `FeedForward` (w1, b1, w2, b2), `Block` (g1, att, g2, ff) and `Model` (tok, pos, block, gf, tokT). Each stub lists its fields. You may add helper functions, methods and statics anywhere.
- **The OS.** The VM emulator provides the Jack OS (`Math`, `Memory`, `Array`, `String`, `Output`, `Screen`, `Keyboard`, `Sys`), like the nand2tetris VM Emulator. Test programs use one more builtin class, `Test`, for their input and output; your classes don't need it.
