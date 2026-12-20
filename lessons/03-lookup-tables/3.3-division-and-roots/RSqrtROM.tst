// Public test for RSqrtROM.hdl (nand2AI). Generated from the course reference model.
// Run it in the nand2tetris Hardware Simulator, or run the course grader.

load RSqrtROM.hdl,
output-file RSqrtROM.out,
compare-to RSqrtROM.cmp,
output-list address%D1.6.1 out%D1.6.1;

set address 0,
eval,
output;

set address 63,
eval,
output;

set address 64,
eval,
output;

set address 100,
eval,
output;

set address -128,
eval,
output;

set address -1,
eval,
output;
