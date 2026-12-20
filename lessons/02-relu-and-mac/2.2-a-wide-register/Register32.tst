// Public test for Register32.hdl (nand2AI). Generated from the course reference model.
// Each step sets the inputs, runs one clock cycle (tick, tock) and records the outputs.

load Register32.hdl,
output-file Register32.out,
compare-to Register32.cmp,
output-list time%S1.4.1 inHi%D1.6.1 inLo%D1.6.1 load%D1.6.1 outHi%D1.6.1 outLo%D1.6.1;

set inHi 0, set inLo 0, set load 0,
tick,
tock,
output;

set inHi 4660, set inLo 22136, set load 1,
tick,
tock,
output;

set inHi 0, set inLo 0, set load 0,
tick,
tock,
output;

set inHi -1, set inLo -1, set load 0,
tick,
tock,
output;

set inHi -1, set inLo -1, set load 1,
tick,
tock,
output;

set inHi -32768, set inLo 1, set load 0,
tick,
tock,
output;

set inHi -32768, set inLo 1, set load 1,
tick,
tock,
output;

set inHi 0, set inLo 0, set load 0,
tick,
tock,
output;

set inHi 255, set inLo -256, set load 1,
tick,
tock,
output;

set inHi 1, set inLo 2, set load 0,
tick,
tock,
output;
