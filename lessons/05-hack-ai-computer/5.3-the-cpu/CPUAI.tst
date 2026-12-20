// Public test for CPUAI.hdl (nand2AI). Generated from the course reference model.
// Each step sets the inputs, runs one clock cycle (tick, tock) and records the outputs.

load CPUAI.hdl,
output-file CPUAI.out,
compare-to CPUAI.cmp,
output-list time%S1.4.1 inM%D1.6.1 instruction%D1.6.1 reset%D1.6.1 outM%D1.6.1 writeM%D1.6.1 addressM%D1.6.1 pc%D1.6.1;

set inM 0, set instruction 12345, set reset 1,
tick,
tock,
output;

set inM 0, set instruction 12345, set reset 0,
tick,
tock,
output;

set inM 0, set instruction -5104, set reset 0,
tick,
tock,
output;

set inM 0, set instruction 23456, set reset 0,
tick,
tock,
output;

set inM 0, set instruction -6960, set reset 0,
tick,
tock,
output;

set inM 0, set instruction 1000, set reset 0,
tick,
tock,
output;

set inM 11111, set instruction -7416, set reset 0,
tick,
tock,
output;

set inM 11111, set instruction -1008, set reset 0,
tick,
tock,
output;

set inM 11111, set instruction -6168, set reset 0,
tick,
tock,
output;

set inM 0, set instruction 14, set reset 0,
tick,
tock,
output;

set inM 0, set instruction -7420, set reset 0,
tick,
tock,
output;

set inM 0, set instruction -7417, set reset 0,
tick,
tock,
output;

set inM 0, set instruction -5502, set reset 0,
tick,
tock,
output;

set inM 0, set instruction 384, set reset 0,
tick,
tock,
output;

set inM 0, set instruction -5104, set reset 0,
tick,
tock,
output;

set inM 0, set instruction 576, set reset 0,
tick,
tock,
output;

set inM 0, set instruction -16368, set reset 0,
tick,
tock,
output;

set inM -512, set instruction -12280, set reset 0,
tick,
tock,
output;

set inM -512, set instruction -12208, set reset 0,
tick,
tock,
output;

set inM 0, set instruction -15760, set reset 0,
tick,
tock,
output;

set inM 0, set instruction -15728, set reset 0,
tick,
tock,
output;

set inM 0, set instruction 1024, set reset 0,
tick,
tock,
output;

set inM 0, set instruction -16176, set reset 0,
tick,
tock,
output;

set inM 0, set instruction -16112, set reset 0,
tick,
tock,
output;

set inM 0, set instruction -16048, set reset 0,
tick,
tock,
output;

set inM 0, set instruction -16048, set reset 0,
tick,
tock,
output;

set inM 0, set instruction 24577, set reset 0,
tick,
tock,
output;

set inM 0, set instruction -4152, set reset 0,
tick,
tock,
output;

set inM 0, set instruction -16048, set reset 0,
tick,
tock,
output;

set inM 0, set instruction -16049, set reset 0,
tick,
tock,
output;

set inM 0, set instruction -24560, set reset 0,
tick,
tock,
output;

set inM 0, set instruction -15805, set reset 0,
tick,
tock,
output;

set inM 0, set instruction 5, set reset 1,
tick,
tock,
output;
