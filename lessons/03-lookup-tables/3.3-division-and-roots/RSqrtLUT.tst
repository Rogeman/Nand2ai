// Public test for RSqrtLUT.hdl (nand2AI). Generated from the course reference model.
// Run it in the nand2tetris Hardware Simulator, or run the course grader.

load RSqrtLUT.hdl,
output-file RSqrtLUT.out,
compare-to RSqrtLUT.cmp,
output-list in%D1.6.1 out%D1.6.1;

set in 0,
eval,
output;

set in 1,
eval,
output;

set in 2,
eval,
output;

set in 3,
eval,
output;

set in 4,
eval,
output;

set in 7,
eval,
output;

set in 8,
eval,
output;

set in 64,
eval,
output;

set in 255,
eval,
output;

set in 256,
eval,
output;

set in 512,
eval,
output;

set in 1024,
eval,
output;

set in 4096,
eval,
output;

set in 8191,
eval,
output;

set in 8192,
eval,
output;

set in 16384,
eval,
output;

set in 32767,
eval,
output;

set in -1,
eval,
output;

set in -32768,
eval,
output;
