// Public test for Inc32.hdl (nand2AI). Generated from the course reference model.
// Run it in the nand2tetris Hardware Simulator, or run the course grader.

load Inc32.hdl,
output-file Inc32.out,
compare-to Inc32.cmp,
output-list inHi%D1.6.1 inLo%D1.6.1 outHi%D1.6.1 outLo%D1.6.1;

set inHi 0, set inLo 0,
eval,
output;

set inHi 0, set inLo 1,
eval,
output;

set inHi 0, set inLo -1,
eval,
output;

set inHi 1, set inLo -1,
eval,
output;

set inHi 32767, set inLo -1,
eval,
output;

set inHi -1, set inLo -1,
eval,
output;

set inHi -32768, set inLo -1,
eval,
output;

set inHi 4660, set inLo 22136,
eval,
output;
