// Public test for FMul.hdl (nand2AI). Generated from the course reference model.
// Run it in the nand2tetris Hardware Simulator, or run the course grader.

load FMul.hdl,
output-file FMul.out,
compare-to FMul.cmp,
output-list a%D1.6.1 b%D1.6.1 out%D1.6.1;

set a 256, set b 256,
eval,
output;

set a 256, set b 832,
eval,
output;

set a -256, set b 832,
eval,
output;

set a -256, set b -256,
eval,
output;

set a 128, set b 128,
eval,
output;

set a 512, set b -192,
eval,
output;

set a 384, set b 384,
eval,
output;

set a 25600, set b 512,
eval,
output;

set a -25600, set b 512,
eval,
output;

set a 16, set b 16,
eval,
output;

set a -1, set b 128,
eval,
output;

set a 2880, set b -2880,
eval,
output;

set a 32767, set b 256,
eval,
output;

set a -32768, set b 256,
eval,
output;

set a -32768, set b -256,
eval,
output;
