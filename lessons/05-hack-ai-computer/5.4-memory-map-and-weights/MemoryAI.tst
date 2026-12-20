// Public test for MemoryAI.hdl (nand2AI). Generated from the course reference model.
// Each step sets the inputs, runs one clock cycle (tick, tock) and records the outputs.

load MemoryAI.hdl,
output-file MemoryAI.out,
compare-to MemoryAI.cmp,
output-list time%S1.4.1 in%D1.6.1 load%D1.6.1 address%D1.6.1 out%D1.6.1;

set in 1000, set load 1, set address 0,
tick,
tock,
output;

set in 0, set load 0, set address 0,
tick,
tock,
output;

set in 1001, set load 1, set address 1,
tick,
tock,
output;

set in 0, set load 0, set address 1,
tick,
tock,
output;

set in 1002, set load 1, set address 16383,
tick,
tock,
output;

set in 0, set load 0, set address 16383,
tick,
tock,
output;

set in 1003, set load 1, set address -16384,
tick,
tock,
output;

set in 0, set load 0, set address -16384,
tick,
tock,
output;

set in 1004, set load 1, set address -16383,
tick,
tock,
output;

set in 0, set load 0, set address -16383,
tick,
tock,
output;

set in 1005, set load 1, set address -8193,
tick,
tock,
output;

set in 0, set load 0, set address -8193,
tick,
tock,
output;

set in 1006, set load 1, set address -8192,
tick,
tock,
output;

set in 0, set load 0, set address -8192,
tick,
tock,
output;

set in 1007, set load 1, set address -8191,
tick,
tock,
output;

set in 0, set load 0, set address -8191,
tick,
tock,
output;

set in 1008, set load 1, set address -8190,
tick,
tock,
output;

set in 0, set load 0, set address -8190,
tick,
tock,
output;

set in 1009, set load 1, set address -8189,
tick,
tock,
output;

set in 0, set load 0, set address -8189,
tick,
tock,
output;

set in 1010, set load 1, set address -8188,
tick,
tock,
output;

set in 0, set load 0, set address -8188,
tick,
tock,
output;

set in 1011, set load 1, set address -8129,
tick,
tock,
output;

set in 0, set load 0, set address -8129,
tick,
tock,
output;

set in 1012, set load 1, set address -8128,
tick,
tock,
output;

set in 0, set load 0, set address -8128,
tick,
tock,
output;

set in 1013, set load 1, set address -8113,
tick,
tock,
output;

set in 0, set load 0, set address -8113,
tick,
tock,
output;

set in 1014, set load 1, set address -8112,
tick,
tock,
output;

set in 0, set load 0, set address -8112,
tick,
tock,
output;

set in 1015, set load 1, set address -8097,
tick,
tock,
output;

set in 0, set load 0, set address -8097,
tick,
tock,
output;

set in 1016, set load 1, set address -8096,
tick,
tock,
output;

set in 0, set load 0, set address -8096,
tick,
tock,
output;

set in 1017, set load 1, set address -8081,
tick,
tock,
output;

set in 0, set load 0, set address -8081,
tick,
tock,
output;

set in 1018, set load 1, set address -8080,
tick,
tock,
output;

set in 0, set load 0, set address -8080,
tick,
tock,
output;

set in 1019, set load 1, set address -8079,
tick,
tock,
output;

set in 0, set load 0, set address -8079,
tick,
tock,
output;

set in 1020, set load 1, set address -8065,
tick,
tock,
output;

set in 0, set load 0, set address -8065,
tick,
tock,
output;

set in 1021, set load 1, set address -8064,
tick,
tock,
output;

set in 0, set load 0, set address -8064,
tick,
tock,
output;

set in 1022, set load 1, set address -4768,
tick,
tock,
output;

set in 0, set load 0, set address -4768,
tick,
tock,
output;

set in 1023, set load 1, set address -1,
tick,
tock,
output;

set in 0, set load 0, set address -1,
tick,
tock,
output;

set in 0, set load 1, set address -8190,
tick,
tock,
output;

set in 0, set load 0, set address -8189,
tick,
tock,
output;

set in 1, set load 1, set address -8190,
tick,
tock,
output;

set in 0, set load 0, set address -8189,
tick,
tock,
output;

set in 4095, set load 1, set address -8190,
tick,
tock,
output;

set in 0, set load 0, set address -8189,
tick,
tock,
output;

set in 0, set load 0, set address 0,
tick,
tock,
output;

set in 0, set load 0, set address 1,
tick,
tock,
output;

set in 0, set load 0, set address 16383,
tick,
tock,
output;

set in 0, set load 0, set address -16384,
tick,
tock,
output;

set in 0, set load 0, set address -16383,
tick,
tock,
output;

set in 0, set load 0, set address -8193,
tick,
tock,
output;

set in 0, set load 0, set address -8192,
tick,
tock,
output;

set in 0, set load 0, set address -8191,
tick,
tock,
output;

set in 0, set load 0, set address -8190,
tick,
tock,
output;

set in 0, set load 0, set address -8189,
tick,
tock,
output;

set in 0, set load 0, set address -8188,
tick,
tock,
output;

set in 0, set load 0, set address -8129,
tick,
tock,
output;

set in 0, set load 0, set address -8128,
tick,
tock,
output;

set in 0, set load 0, set address -8113,
tick,
tock,
output;

set in 0, set load 0, set address -8112,
tick,
tock,
output;

set in 0, set load 0, set address -8097,
tick,
tock,
output;

set in 0, set load 0, set address -8096,
tick,
tock,
output;

set in 0, set load 0, set address -8081,
tick,
tock,
output;

set in 0, set load 0, set address -8080,
tick,
tock,
output;

set in 0, set load 0, set address -8079,
tick,
tock,
output;

set in 0, set load 0, set address -8065,
tick,
tock,
output;

set in 0, set load 0, set address -8064,
tick,
tock,
output;

set in 0, set load 0, set address -4768,
tick,
tock,
output;

set in 0, set load 0, set address -1,
tick,
tock,
output;
