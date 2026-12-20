// Public test for Sat32to16.hdl (nand2AI). Generated from the course reference model.
// Run it in the nand2tetris Hardware Simulator, or run the course grader.

load Sat32to16.hdl,
output-file Sat32to16.out,
compare-to Sat32to16.cmp,
output-list inHi%D1.6.1 inLo%D1.6.1 out%D1.6.1;

set inHi 0, set inLo 0,
eval,
output;

set inHi 0, set inLo 256,
eval,
output;

set inHi -1, set inLo -256,
eval,
output;

set inHi 127, set inLo -256,
eval,
output;

set inHi 128, set inLo 0,
eval,
output;

set inHi -128, set inLo 0,
eval,
output;

set inHi -129, set inLo -1,
eval,
output;

set inHi 32767, set inLo -1,
eval,
output;

set inHi -32768, set inLo 0,
eval,
output;

set inHi 0, set inLo 255,
eval,
output;

set inHi -1, set inLo -1,
eval,
output;

set inHi 1, set inLo 9029,
eval,
output;

set inHi 18, set inLo 13398,
eval,
output;
