"""The Jack OS as VM-emulator builtins, plus the course's Test class.

Strings are heap blocks laid out as [maxLength, length, chars...]. Output
records the characters printed in vm.text instead of drawing a font (the
course checks text, not pixels).
"""

from __future__ import annotations

from . import reference as R

M16 = 0xFFFF


def s(v):
    return R.signed(v)


def _err(vm, code):
    from .vm import VMError
    raise VMError(f"Sys.error({s(code)})")


def _halt(vm):
    from .vm import Halt
    raise Halt()


def _divide(vm, a, b):
    a, b = s(a), s(b)
    if b == 0:
        _err(vm, 3)
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def _sqrt(vm, a):
    a = s(a)
    if a < 0:
        _err(vm, 4)
    return int(a ** 0.5 + 1e-9) if a < 32768 else 0


def _str_new(vm, n):
    n = s(n)
    if n < 0:
        _err(vm, 14)
    a = vm.alloc(n + 2)
    vm.mem[a] = n
    vm.mem[a + 1] = 0
    return a


def _str_dispose(vm, a):
    vm.dealloc(a)
    return 0


def _append(vm, a, c):
    m = vm.mem
    if m[a + 1] >= m[a]:
        _err(vm, 17)
    m[a + 2 + m[a + 1]] = c
    m[a + 1] += 1
    return a


def _char_at(vm, a, i):
    return vm.mem[a + 2 + s(i)]


def _set_char(vm, a, i, c):
    vm.mem[a + 2 + s(i)] = c
    return 0


def _erase_last(vm, a):
    if vm.mem[a + 1] > 0:
        vm.mem[a + 1] -= 1
    return 0


def str_value(vm, a) -> str:
    m = vm.mem
    return "".join(chr(m[a + 2 + i]) for i in range(m[a + 1]))


def _int_value(vm, a):
    t = str_value(vm, a)
    sign, i, v = 1, 0, 0
    if t[:1] == "-":
        sign, i = -1, 1
    while i < len(t) and t[i].isdigit():
        v = v * 10 + int(t[i])
        i += 1
    return sign * v


def _set_int(vm, a, v):
    t = str(s(v))
    vm.mem[a + 1] = 0
    for ch in t:
        _append(vm, a, ord(ch))
    return 0


def _print_char(vm, c):
    vm.text.append("\n" if c == 128 else "\b" if c == 129 else chr(c) if 32 <= c < 127 else "?")
    return 0


def _print_string(vm, a):
    vm.text.append(str_value(vm, a))
    return 0


def _print_int(vm, v):
    vm.text.append(str(s(v)))
    return 0


def _println(vm):
    vm.text.append("\n")
    return 0


def _screen_word(vm, x, y, color):
    if 0 <= x < 512 and 0 <= y < 256:
        a = 16384 + y * 32 + x // 16
        bit = 1 << (x % 16)
        if color:
            vm.mem[a] |= bit
        else:
            vm.mem[a] &= ~bit & M16


def _pixel(vm, x, y):
    _screen_word(vm, s(x), s(y), vm.__dict__.setdefault("color", 1))
    return 0


def _rect(vm, x1, y1, x2, y2):
    for y in range(s(y1), s(y2) + 1):
        for x in range(s(x1), s(x2) + 1):
            _screen_word(vm, x, y, vm.__dict__.setdefault("color", 1))
    return 0


def _line(vm, x1, y1, x2, y2):
    x1, y1, x2, y2 = s(x1), s(y1), s(x2), s(y2)
    n = max(abs(x2 - x1), abs(y2 - y1), 1)
    for k in range(n + 1):
        _screen_word(vm, x1 + (x2 - x1) * k // n, y1 + (y2 - y1) * k // n, vm.__dict__.setdefault("color", 1))
    return 0


def _clear(vm):
    for a in range(16384, 24576):
        vm.mem[a] = 0
    return 0


def _set_color(vm, b):
    vm.color = 1 if b else 0
    return 0


def _test_input(vm):
    if vm.in_pos >= len(vm.inputs):
        from .vm import VMError
        raise VMError("Test.input() was called more times than the test has inputs")
    v = vm.inputs[vm.in_pos]
    vm.in_pos += 1
    return v


def _test_output(vm, v):
    vm.outputs.append(v & M16)
    return 0


def os_builtins():
    return {
        "Math.init": lambda vm: 0,
        "Math.multiply": lambda vm, a, b: s(a) * s(b),
        "Math.divide": _divide,
        "Math.min": lambda vm, a, b: min(s(a), s(b)),
        "Math.max": lambda vm, a, b: max(s(a), s(b)),
        "Math.abs": lambda vm, a: abs(s(a)),
        "Math.sqrt": _sqrt,
        "Memory.init": lambda vm: 0,
        "Memory.peek": lambda vm, a: vm.peek(a),
        "Memory.poke": lambda vm, a, v: vm.poke(a, v) or 0,
        "Memory.alloc": lambda vm, n: vm.alloc(s(n)),
        "Memory.deAlloc": lambda vm, a: vm.dealloc(a) or 0,
        "Array.new": lambda vm, n: vm.alloc(s(n)),
        "Array.dispose": lambda vm, a: vm.dealloc(a) or 0,
        "String.new": _str_new,
        "String.dispose": _str_dispose,
        "String.length": lambda vm, a: vm.mem[a + 1],
        "String.charAt": _char_at,
        "String.setCharAt": _set_char,
        "String.appendChar": _append,
        "String.eraseLastChar": _erase_last,
        "String.intValue": _int_value,
        "String.setInt": _set_int,
        "String.backSpace": lambda vm: 129,
        "String.doubleQuote": lambda vm: 34,
        "String.newLine": lambda vm: 128,
        "Output.init": lambda vm: 0,
        "Output.moveCursor": lambda vm, r, c: 0,
        "Output.printChar": _print_char,
        "Output.printString": _print_string,
        "Output.printInt": _print_int,
        "Output.println": _println,
        "Output.backSpace": lambda vm: _print_char(vm, 129),
        "Screen.init": lambda vm: 0,
        "Screen.clearScreen": _clear,
        "Screen.setColor": _set_color,
        "Screen.drawPixel": _pixel,
        "Screen.drawLine": _line,
        "Screen.drawRectangle": _rect,
        "Screen.drawCircle": lambda vm, x, y, r: 0,
        "Keyboard.init": lambda vm: 0,
        "Keyboard.keyPressed": lambda vm: vm.keyboard,
        "Keyboard.readChar": lambda vm: vm.keyboard,
        "Sys.init": lambda vm: vm.call_function("Main.main") and 0,
        "Sys.halt": _halt,
        "Sys.error": _err,
        "Sys.wait": lambda vm, d: 0,
        "Test.input": _test_input,
        "Test.output": _test_output,
        "Test.heapUsed": lambda vm: vm.heap_used(),
        # Hack-AI intrinsics, for compilers that emit calls instead of the VM commands
        "Fixed.mul": lambda vm, a, b: R.fmul(a, b),
        "Fixed.relu": lambda vm, a: R.relu(a),
        "Fixed.exp": lambda vm, a: R.exp_q(a),
        "Fixed.recip": lambda vm, a: R.recip_q(a),
        "Fixed.rsqrt": lambda vm, a: R.rsqrt_q(a),
        "Fixed.rand": _rand,
    }


def _rand(vm):
    v = vm.rng
    vm.rng = R.lfsr_next(v)
    return v
