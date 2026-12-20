// Public test for RecipLUT.hdl (nand2AI). Generated from the course reference model.
// Run it in the nand2tetris Hardware Simulator, or run the course grader.

load RecipLUT.hdl,
output-file RecipLUT.out,
compare-to RecipLUT.cmp,
output-list in%D1.6.1 out%D1.6.1;

set in 0,
eval,
output;

set in 1,
eval,
output;

set in 128,
eval,
output;

set in 255,
eval,
output;

set in 256,
eval,
output;

set in 257,
eval,
output;

set in 383,
eval,
output;

set in 384,
eval,
output;

set in 511,
eval,
output;

set in 512,
eval,
output;

set in 1000,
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

set in 16383,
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

set in -256,
eval,
output;

set in -32768,
eval,
output;
