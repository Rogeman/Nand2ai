// Public test for ExpROM.hdl (nand2AI). Generated from the course reference model.
// Run it in the nand2tetris Hardware Simulator, or run the course grader.

load ExpROM.hdl,
output-file ExpROM.out,
compare-to ExpROM.cmp,
output-list address%D1.6.1 out%D1.6.1;

set address 0,
eval,
output;

set address 1,
eval,
output;

set address 2,
eval,
output;

set address 100,
eval,
output;

set address -56,
eval,
output;

set address -2,
eval,
output;

set address -1,
eval,
output;
