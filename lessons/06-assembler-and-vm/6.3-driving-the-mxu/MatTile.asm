// This file is part of nand2AI, lesson 6.3.
// File name: MatTile.asm
//
// C = A x B for 4 x 4 Q8.8 tiles, using the MXU.
// A is in RAM[200..215] (row by row: A[i][k] at 200 + 4i + k),
// B is in RAM[216..231] (B[k][j] at 216 + 4k + j).
// Store C[i][j] in RAM[232 + 4i + j]. End in an infinite loop.

// Put your code here.
