# Module 1: Fixed-point arithmetic

**Goal:** multiply two Q8.8 numbers in hardware, with correct signs and saturation.

Neural networks need fractions (weights like 0.37 or -1.25), but the Hack computer only has 16-bit integers. In this module you choose a number format, Q8.8, and build the chips that do arithmetic in it, all the way up to `FMul`, the multiplier every later module relies on.

| Lesson | You build | Turn in |
| --- | --- | --- |
| [1.1 Q8.8 by hand](1.1-q88-by-hand/) | Fluency with the number format | `q88.csv` |
| [1.2 Wider adders](1.2-wider-adders/) | 32-bit addition on two 16-bit buses | `Add32.hdl`, `Inc32.hdl` |
| [1.3 A small multiplier](1.3-a-small-multiplier/) | 8 x 8 shift-and-add multiplier | `Mul8.hdl` |
| [1.4 Scaling up](1.4-scaling-up/) | 16 x 16 multiplier from four small ones | `Mul16.hdl` |
| [1.5 Signed numbers](1.5-signed-numbers/) | Two's complement multiplication | `SMul16.hdl` |
| [1.6 Fixed-point multiply](1.6-fixed-point-multiply/) | Q8.8 multiply with saturation | `Sat32to16.hdl`, `FMul.hdl` |

**You'll understand:** why multiplication is the expensive operation in AI hardware (hundreds of gates, where addition needs tens), and what precision means physically.

## A note on 32-bit values

The nand2tetris simulators allow pins of at most 16 bits. So a 32-bit value travels on two 16-bit buses: `xHi` carries bits 16 to 31 and `xLo` carries bits 0 to 15. The value is `xHi * 65536 + xLo`.
