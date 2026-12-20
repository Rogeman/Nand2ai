// Public test for PE.hdl (nand2AI). Generated from the course reference model.
// Each step sets the inputs, runs one clock cycle (tick, tock) and records the outputs.

load PE.hdl,
output-file PE.out,
compare-to PE.cmp,
output-list time%S1.4.1 aIn%D1.6.1 bIn%D1.6.1 clear%D1.6.1 aOut%D1.6.1 bOut%D1.6.1 out%D1.6.1;

set aIn 256, set bIn 512, set clear 1,
tick,
tock,
output;

set aIn 768, set bIn 128, set clear 0,
tick,
tock,
output;

set aIn -256, set bIn 320, set clear 0,
tick,
tock,
output;

set aIn 0, set bIn 0, set clear 0,
tick,
tock,
output;

set aIn 512, set bIn 512, set clear 1,
tick,
tock,
output;

set aIn 0, set bIn 0, set clear 0,
tick,
tock,
output;
