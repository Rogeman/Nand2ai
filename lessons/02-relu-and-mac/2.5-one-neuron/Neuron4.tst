// Public test for Neuron4.hdl (nand2AI). Generated from the course reference model.
// Each step sets the inputs, runs one clock cycle (tick, tock) and records the outputs.

load Neuron4.hdl,
output-file Neuron4.out,
compare-to Neuron4.cmp,
output-list time%S1.4.1 x%D1.6.1 w%D1.6.1 bias%D1.6.1 start%D1.6.1 out%D1.6.1 done%D1.6.1;

set x 0, set w 0, set bias 0, set start 0,
tick,
tock,
output;

set x 256, set w 128, set bias -256, set start 1,
tick,
tock,
output;

set x 512, set w 128, set bias -256, set start 0,
tick,
tock,
output;

set x 768, set w 128, set bias -256, set start 0,
tick,
tock,
output;

set x 1024, set w 128, set bias -256, set start 0,
tick,
tock,
output;

set x 0, set w 0, set bias -256, set start 0,
tick,
tock,
output;

set x 0, set w 0, set bias -256, set start 0,
tick,
tock,
output;

set x 256, set w -256, set bias 64, set start 1,
tick,
tock,
output;

set x 512, set w 128, set bias 64, set start 0,
tick,
tock,
output;

set x 768, set w 64, set bias 64, set start 0,
tick,
tock,
output;

set x 1024, set w 0, set bias 64, set start 0,
tick,
tock,
output;

set x 0, set w 0, set bias 64, set start 0,
tick,
tock,
output;

set x 0, set w 0, set bias 64, set start 0,
tick,
tock,
output;

set x 26, set w 282, set bias 128, set start 1,
tick,
tock,
output;

set x -179, set w 77, set bias 128, set start 0,
tick,
tock,
output;

set x 563, set w -154, set bias 128, set start 0,
tick,
tock,
output;

set x 333, set w 230, set bias 128, set start 0,
tick,
tock,
output;

set x 0, set w 0, set bias 128, set start 0,
tick,
tock,
output;
