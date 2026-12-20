// Public test for ReLU16.hdl (nand2AI). Generated from the course reference model.
// Run it in the nand2tetris Hardware Simulator, or run the course grader.

load ReLU16.hdl,
output-file ReLU16.out,
compare-to ReLU16.cmp,
output-list in%D1.6.1 out%D1.6.1;

set in 0,
eval,
output;

set in 1,
eval,
output;

set in -1,
eval,
output;

set in 256,
eval,
output;

set in -256,
eval,
output;

set in 32767,
eval,
output;

set in -32768,
eval,
output;

set in 12345,
eval,
output;

set in -12345,
eval,
output;
