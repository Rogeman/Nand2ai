// Public test for SMul16.hdl (nand2AI). Generated from the course reference model.
// Run it in the nand2tetris Hardware Simulator, or run the course grader.

load SMul16.hdl,
output-file SMul16.out,
compare-to SMul16.cmp,
output-list a%D1.6.1 b%D1.6.1 outHi%D1.6.1 outLo%D1.6.1;

set a 0, set b 0,
eval,
output;

set a 3, set b 4,
eval,
output;

set a -3, set b 4,
eval,
output;

set a 3, set b -4,
eval,
output;

set a -3, set b -4,
eval,
output;

set a -1, set b -1,
eval,
output;

set a -1, set b 1,
eval,
output;

set a 1, set b -1,
eval,
output;

set a -32768, set b 1,
eval,
output;

set a -32768, set b -1,
eval,
output;

set a -32768, set b -32768,
eval,
output;

set a 32767, set b 32767,
eval,
output;

set a 32767, set b -32768,
eval,
output;

set a 1000, set b -1000,
eval,
output;

set a -256, set b 256,
eval,
output;
