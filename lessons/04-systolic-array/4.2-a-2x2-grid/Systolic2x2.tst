// Public test for Systolic2x2.hdl (nand2AI). Generated from the course reference model.
// Each step sets the inputs, runs one clock cycle (tick, tock) and records the outputs.

load Systolic2x2.hdl,
output-file Systolic2x2.out,
compare-to Systolic2x2.cmp,
output-list time%S1.4.1 a0%D1.6.1 a1%D1.6.1 b0%D1.6.1 b1%D1.6.1 clear%D1.6.1 c00%D1.6.1 c01%D1.6.1 c10%D1.6.1 c11%D1.6.1;

set a0 256, set a1 0, set b0 128, set b1 0, set clear 1,
tick,
tock,
output;

set a0 512, set a1 768, set b0 64, set b1 -256, set clear 0,
tick,
tock,
output;

set a0 0, set a1 1024, set b0 0, set b1 512, set clear 0,
tick,
tock,
output;

set a0 0, set a1 0, set b0 0, set b1 0, set clear 0,
tick,
tock,
output;

set a0 0, set a1 0, set b0 0, set b1 0, set clear 0,
tick,
tock,
output;

set a0 0, set a1 0, set b0 0, set b1 0, set clear 0,
tick,
tock,
output;

set a0 256, set a1 0, set b0 128, set b1 0, set clear 1,
tick,
tock,
output;

set a0 0, set a1 0, set b0 64, set b1 -256, set clear 0,
tick,
tock,
output;

set a0 0, set a1 256, set b0 0, set b1 512, set clear 0,
tick,
tock,
output;

set a0 0, set a1 0, set b0 0, set b1 0, set clear 0,
tick,
tock,
output;

set a0 0, set a1 0, set b0 0, set b1 0, set clear 0,
tick,
tock,
output;

set a0 0, set a1 0, set b0 0, set b1 0, set clear 0,
tick,
tock,
output;
