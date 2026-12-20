// Public test for Mul8.hdl (nand2AI). Generated from the course reference model.
// Run it in the nand2tetris Hardware Simulator, or run the course grader.

load Mul8.hdl,
output-file Mul8.out,
compare-to Mul8.cmp,
output-list a%D1.6.1 b%D1.6.1 out%D1.6.1;

set a 0, set b 0,
eval,
output;

set a 1, set b 1,
eval,
output;

set a 2, set b 3,
eval,
output;

set a 15, set b 15,
eval,
output;

set a 16, set b 16,
eval,
output;

set a -1, set b 1,
eval,
output;

set a 1, set b -1,
eval,
output;

set a -1, set b -1,
eval,
output;

set a -128, set b 2,
eval,
output;

set a -86, set b 85,
eval,
output;

set a 13, set b -56,
eval,
output;

set a 99, set b 101,
eval,
output;
