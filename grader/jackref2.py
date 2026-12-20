"""Reference builtins for modules 8 to 12.

Value objects: [data, grad, a, b, op, mark], op 0 parameter, 1 add, 2 mul,
3 relu, 4 tanh, 6 constant. The MLP reference keeps its own layout (all of
MLP, Layer and Neuron are replaced together).
"""

from __future__ import annotations

from . import reference as R

M16 = 0xFFFF
S = R.signed
OP_PARAM, OP_ADD, OP_MUL, OP_RELU, OP_TANH, OP_CONST = 0, 1, 2, 3, 4, 6


def tanh_q(x):
    """tanh on Q8.8: t = (1 - e) / (1 + e) with e = exp(-2|x|), sign restored."""
    v = S(x)
    a = 32767 if v == -32768 else abs(v)
    s = min(a + a, 32767)
    e = R.exp_q(R.unsigned(-s))
    t = R.fmul((256 - e) & M16, R.recip_q((256 + e) & M16))
    return R.unsigned(-S(t)) if v < 0 else t


# ---------------------------------------------------------------- Value (8.1-8.3)

def v_new(vm, x, op=OP_PARAM, a=0, b=0):
    p = vm.alloc(6)
    m = vm.mem
    m[p:p + 6] = [x & M16, 0, a, b, op, 0]
    return p


def _addg(vm, p, g):
    vm.mem[p + 1] = (vm.mem[p + 1] + g) & M16


def v_step(vm, p):
    m = vm.mem
    g, op, a, b = m[p + 1], m[p + 4], m[p + 2], m[p + 3]
    if op == OP_ADD:
        _addg(vm, a, g)
        _addg(vm, b, g)
    elif op == OP_MUL:
        _addg(vm, a, R.fmul(m[b], g))
        _addg(vm, b, R.fmul(m[a], g))
    elif op == OP_RELU:
        if 0 < S(m[p]):
            _addg(vm, a, g)
    elif op == OP_TANH:
        _addg(vm, a, R.fmul((256 - S(R.fmul(m[p], m[p]))) & M16, g))
    return 0


def _topo(vm, root):
    m = vm.mem
    order, seen, stack = [], set(), [(root, False)]
    while stack:
        p, done = stack.pop()
        if done:
            order.append(p)
            continue
        if p in seen:
            continue
        seen.add(p)
        stack.append((p, True))
        for c in (m[p + 3], m[p + 2]):
            if c and c not in seen and m[p + 4] not in (OP_PARAM, OP_CONST):
                stack.append((c, False))
    return order


def v_backward(vm, p):
    vm.mem[p + 1] = 256
    for q in reversed(_topo(vm, p)):
        v_step(vm, q)
    return 0


def v_free(vm, p):
    m = vm.mem
    for q in _topo(vm, p):
        if m[q + 4] != OP_PARAM:
            vm.dealloc(q)
    return 0


def v_mse(vm, preds, targets, n):
    m = vm.mem
    n = S(n)
    total = 0
    for i in range(n):
        p = m[preds + i]
        c = v_new(vm, -S(m[targets + i]), OP_CONST)
        d = v_new(vm, m[p] + m[c], OP_ADD, p, c)
        sq = v_new(vm, R.fmul(m[d], m[d]), OP_MUL, d, d)
        total = sq if i == 0 else v_new(vm, m[total] + m[sq], OP_ADD, total, sq)
    k = v_new(vm, R.recip_q(R.unsigned(max(-32768, min(32767, n * 256)))), OP_CONST)
    return v_new(vm, R.fmul(m[total], m[k]), OP_MUL, total, k)


def value_builtins():
    m = lambda vm: vm.mem  # noqa: E731
    return {
        "Value.new": lambda vm, x: v_new(vm, x),
        "Value.const": lambda vm, x: v_new(vm, x, OP_CONST),
        "Value.data": lambda vm, p: vm.mem[p],
        "Value.grad": lambda vm, p: vm.mem[p + 1],
        "Value.setData": lambda vm, p, x: vm.mem.__setitem__(p, x) or 0,
        "Value.setGrad": lambda vm, p, g: vm.mem.__setitem__(p + 1, g) or 0,
        "Value.add": lambda vm, p, o: v_new(vm, vm.mem[p] + vm.mem[o], OP_ADD, p, o),
        "Value.mul": lambda vm, p, o: v_new(vm, R.fmul(vm.mem[p], vm.mem[o]), OP_MUL, p, o),
        "Value.relu": lambda vm, p: v_new(vm, R.relu(vm.mem[p]), OP_RELU, p),
        "Value.tanh": lambda vm, p: v_new(vm, tanh_q(vm.mem[p]), OP_TANH, p),
        "Value.step": v_step,
        "Value.backward": v_backward,
        "Value.freeGraph": v_free,
        "Value.mse": v_mse,
    }


# ---------------------------------------------------------------- MLP 2-2-1 (8.4)
# Reference layout: MLP object = [params Array]; params Array = 9 Value addresses
# in the order w00, w01, b0, w10, w11, b1, w20, w21, b2.

def mlp_new(vm, arr):
    m = vm.mem
    ps = vm.alloc(9)
    for i in range(9):
        m[ps + i] = v_new(vm, m[arr + i])
    obj = vm.alloc(1)
    m[obj] = ps
    return obj


def _neuron(vm, w0, w1, b, x0, x1, nonlin):
    m = vm.mem
    p0 = v_new(vm, R.fmul(m[w0], m[x0]), OP_MUL, w0, x0)
    p1 = v_new(vm, R.fmul(m[w1], m[x1]), OP_MUL, w1, x1)
    s = v_new(vm, m[p0] + m[p1], OP_ADD, p0, p1)
    s = v_new(vm, m[s] + m[b], OP_ADD, s, b)
    return v_new(vm, tanh_q(m[s]), OP_TANH, s) if nonlin else s


def mlp_call(vm, obj, xs):
    m = vm.mem
    ps = m[obj]
    P = [m[ps + i] for i in range(9)]
    x0, x1 = m[xs], m[xs + 1]
    h0 = _neuron(vm, P[0], P[1], P[2], x0, x1, True)
    h1 = _neuron(vm, P[3], P[4], P[5], x0, x1, True)
    return _neuron(vm, P[6], P[7], P[8], h0, h1, False)


def mlp_builtins():
    return {
        "MLP.new": mlp_new,
        "MLP.call": mlp_call,
        "MLP.param": lambda vm, obj, i: vm.mem[vm.mem[obj] + S(i)],
        "MLP.zeroGrad": lambda vm, obj: [vm.mem.__setitem__(vm.mem[vm.mem[obj] + i] + 1, 0) for i in range(9)] and 0,
    }


def more_builtins():
    out = {}
    out.update(value_builtins())
    out.update(mlp_builtins())
    return out
