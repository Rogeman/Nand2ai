// Public test for Mul16.hdl (nand2AI). Generated from the course reference model.
// Run it in the nand2tetris Hardware Simulator, or run the course grader.

load Mul16.hdl,
output-file Mul16.out,
compare-to Mul16.cmp,
output-list a%D1.6.1 b%D1.6.1 outHi%D1.6.1 outLo%D1.6.1;

set a 0, set b 0,
eval,
output;

set a 1, set b 1,
eval,
output;

set a 256, set b 256,
eval,
output;

set a 255, set b 255,
eval,
output;

set a 255, set b -256,
eval,
output;

set a -1, set b 1,
eval,
output;

set a -1, set b -1,
eval,
output;

set a -32768, set b 2,
eval,
output;

set a 4660, set b 22136,
eval,
output;

set a 300, set b 300,
eval,
output;

set a 32767, set b 32767,
eval,
output;
