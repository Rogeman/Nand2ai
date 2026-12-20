// Public test for ExpLUT.hdl (nand2AI). Generated from the course reference model.
// Run it in the nand2tetris Hardware Simulator, or run the course grader.

load ExpLUT.hdl,
output-file ExpLUT.out,
compare-to ExpLUT.cmp,
output-list in%D1.6.1 out%D1.6.1;

set in 0,
eval,
output;

set in 1,
eval,
output;

set in 255,
eval,
output;

set in 32767,
eval,
output;

set in -1,
eval,
output;

set in -7,
eval,
output;

set in -8,
eval,
output;

set in -9,
eval,
output;

set in -256,
eval,
output;

set in -1000,
eval,
output;

set in -2047,
eval,
output;

set in -2048,
eval,
output;

set in -2049,
eval,
output;

set in -2056,
eval,
output;

set in -4000,
eval,
output;

set in -32768,
eval,
output;
