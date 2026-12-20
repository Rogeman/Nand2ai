// Public test for Skew4.hdl (nand2AI). Generated from the course reference model.
// Each step sets the inputs, runs one clock cycle (tick, tock) and records the outputs.

load Skew4.hdl,
output-file Skew4.out,
compare-to Skew4.cmp,
output-list time%S1.4.1 r0%D1.6.1 r1%D1.6.1 r2%D1.6.1 r3%D1.6.1 s0%D1.6.1 s1%D1.6.1 s2%D1.6.1 s3%D1.6.1;

set r0 10, set r1 11, set r2 12, set r3 13,
tick,
tock,
output;

set r0 20, set r1 21, set r2 22, set r3 23,
tick,
tock,
output;

set r0 30, set r1 31, set r2 32, set r3 33,
tick,
tock,
output;

set r0 40, set r1 41, set r2 42, set r3 43,
tick,
tock,
output;

set r0 50, set r1 51, set r2 52, set r3 53,
tick,
tock,
output;

set r0 60, set r1 61, set r2 62, set r3 63,
tick,
tock,
output;

set r0 70, set r1 71, set r2 72, set r3 73,
tick,
tock,
output;

set r0 80, set r1 81, set r2 82, set r3 83,
tick,
tock,
output;
