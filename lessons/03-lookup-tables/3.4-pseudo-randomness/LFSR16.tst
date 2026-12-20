// Public test for LFSR16.hdl (nand2AI). Generated from the course reference model.
// Each step sets the inputs, runs one clock cycle (tick, tock) and records the outputs.

load LFSR16.hdl,
output-file LFSR16.out,
compare-to LFSR16.cmp,
output-list time%S1.4.1 seed%D1.6.1 load%D1.6.1 next%D1.6.1 out%D1.6.1;

set seed -21279, set load 1, set next 0,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 0,
tick,
tock,
output;

set seed 0, set load 0, set next 0,
tick,
tock,
output;

set seed 1, set load 1, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;

set seed 0, set load 0, set next 1,
tick,
tock,
output;
