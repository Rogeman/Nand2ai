// Public test for AIDecode.hdl (nand2AI). Generated from the course reference model.
// Run it in the nand2tetris Hardware Simulator, or run the course grader.

load AIDecode.hdl,
output-file AIDecode.out,
compare-to AIDecode.cmp,
output-list instruction%D1.6.1 isA%D1.6.1 isC%D1.6.1 isAI%D1.6.1 fmul%D1.6.1 relu%D1.6.1 exp%D1.6.1 recip%D1.6.1 rsqrt%D1.6.1 rand%D1.6.1 srcD%D1.6.1;

set instruction 0,
eval,
output;

set instruction 32767,
eval,
output;

set instruction -8048,
eval,
output;

set instruction -16384,
eval,
output;

set instruction -15808,
eval,
output;

set instruction -12160,
eval,
output;

set instruction -16192,
eval,
output;

set instruction -15616,
eval,
output;

set instruction -16064,
eval,
output;

set instruction -16000,
eval,
output;

set instruction -15424,
eval,
output;

set instruction -32768,
eval,
output;

set instruction -16385,
eval,
output;

set instruction -1,
eval,
output;
