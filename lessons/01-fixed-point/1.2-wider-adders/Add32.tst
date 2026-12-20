// Public test for Add32.hdl (nand2AI). Generated from the course reference model.
// Run it in the nand2tetris Hardware Simulator, or run the course grader.

load Add32.hdl,
output-file Add32.out,
compare-to Add32.cmp,
output-list aHi%D1.6.1 aLo%D1.6.1 bHi%D1.6.1 bLo%D1.6.1 outHi%D1.6.1 outLo%D1.6.1;

set aHi 0, set aLo 0, set bHi 0, set bLo 0,
eval,
output;

set aHi 0, set aLo 1, set bHi 0, set bLo 1,
eval,
output;

set aHi 0, set aLo -1, set bHi 0, set bLo 1,
eval,
output;

set aHi 0, set aLo -1, set bHi 0, set bLo -1,
eval,
output;

set aHi 32767, set aLo -1, set bHi 0, set bLo 1,
eval,
output;

set aHi -1, set aLo -1, set bHi 0, set bLo 1,
eval,
output;

set aHi -1, set aLo -1, set bHi -1, set bLo -1,
eval,
output;

set aHi 4660, set aLo 22136, set bHi 4077, set bLo -13399,
eval,
output;

set aHi -32768, set aLo 0, set bHi -32768, set bLo 0,
eval,
output;

set aHi 1, set aLo -32768, set bHi 0, set bLo -32768,
eval,
output;
