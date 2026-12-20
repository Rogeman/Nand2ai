// Public test for MAC.hdl (nand2AI). Generated from the course reference model.
// Each step sets the inputs, runs one clock cycle (tick, tock) and records the outputs.

load MAC.hdl,
output-file MAC.out,
compare-to MAC.cmp,
output-list time%S1.4.1 a%D1.6.1 b%D1.6.1 en%D1.6.1 clear%D1.6.1 accHi%D1.6.1 accLo%D1.6.1 out%D1.6.1;

set a 384, set b 512, set en 1, set clear 1,
tick,
tock,
output;

set a -128, set b 1024, set en 1, set clear 0,
tick,
tock,
output;

set a 64, set b 64, set en 1, set clear 0,
tick,
tock,
output;

set a 768, set b -256, set en 1, set clear 0,
tick,
tock,
output;

set a 2304, set b 2304, set en 0, set clear 0,
tick,
tock,
output;

set a 0, set b 0, set en 0, set clear 1,
tick,
tock,
output;

set a 25600, set b 256, set en 1, set clear 0,
tick,
tock,
output;

set a 25600, set b 256, set en 1, set clear 0,
tick,
tock,
output;

set a -23040, set b 256, set en 1, set clear 0,
tick,
tock,
output;

set a -32512, set b -32512, set en 1, set clear 1,
tick,
tock,
output;

set a -32512, set b -32512, set en 1, set clear 0,
tick,
tock,
output;

set a 0, set b 0, set en 0, set clear 0,
tick,
tock,
output;
