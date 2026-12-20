"""Lessons of Part II and Part III (software)."""

from __future__ import annotations

from . import reference as R
from .model import Lesson
from .refchips import matmul_tile
from .soft import SoftTest


def _small(rng):
    return rng.randint(-2048, 2047) & 0xFFFF


def dot4_cases(rng, public):
    if public:
        vecs = [([256, 512, 768, 1024], [128, 128, 128, 128]),
                ([R.to_q88(1.5), R.to_q88(-2), R.to_q88(0.25), 0], [R.to_q88(2), R.to_q88(0.5), R.to_q88(-4), 999])]
    else:
        vecs = [([_small(rng) for _ in range(4)], [_small(rng) for _ in range(4)]) for _ in range(8)]
    out = []
    for x, w in vecs:
        init = {100 + i: x[i] for i in range(4)}
        init.update({104 + i: w[i] for i in range(4)})
        total = 0
        for a, b in zip(x, w):
            total = (total + R.fmul(a, b)) & 0xFFFF
        out.append((init, {108: total}))
    return out


def mattile_cases(rng, public):
    if public:
        A = [[R.to_q88(1.0) if i == j else 0 for j in range(4)] for i in range(4)]
        B = [[R.to_q88((4 * i + j) / 4) for j in range(4)] for i in range(4)]
        tiles = [(A, B), (B, B)]
    else:
        tiles = [([[_small(rng) for _ in range(4)] for _ in range(4)],
                  [[_small(rng) for _ in range(4)] for _ in range(4)]) for _ in range(4)]
    out = []
    for A, B in tiles:
        init = {200 + 4 * i + j: A[i][j] & 0xFFFF for i in range(4) for j in range(4)}
        init.update({216 + 4 * i + j: B[i][j] & 0xFFFF for i in range(4) for j in range(4)})
        C = matmul_tile([[v & 0xFFFF for v in r] for r in A], [[v & 0xFFFF for v in r] for r in B])
        out.append((init, {232 + 4 * i + j: C[i][j] for i in range(4) for j in range(4)}))
    return out


def _mxu_used(m):
    return None if m.busy_until > 0 else "the program never started the MXU"


def qv(rng, lo=-2048, hi=2047):
    return rng.randint(lo, hi) & 0xFFFF


def tensor_in(rows):
    out = [len(rows), len(rows[0])]
    for r in rows:
        out += [v & 0xFFFF for v in r]
    return out


def rand_t(rng, r, c, lo=-2048, hi=2047):
    return [[qv(rng, lo, hi) for _ in range(c)] for _ in range(r)]


def c71(rng, public):
    pairs = [(R.to_q88(1.5), R.to_q88(2)), (R.to_q88(-3), R.to_q88(4)), (0, 256)] if public else \
        [(qv(rng, -32768, 32767), qv(rng, 1, 32767)) for _ in range(20)]
    inp = [len(pairs)]
    for a, b in pairs:
        inp += [a, b]
    return [inp]


def c72(rng, public):
    rows = [(1, 256, 1, 3, 384), (-2, -1, -1, 2, -128), (200, 32767, 127, 1, 32767), (-128, -32768, -5, 7, -32768)] \
        if public else [(rng.randint(-200, 200), qv(rng, -32768, 32767), rng.randint(-127, 127), rng.randint(1, 127),
                         qv(rng, -32768, 32767)) for _ in range(30)]
    inp = [len(rows)]
    for r in rows:
        inp += [v & 0xFFFF for v in r]
    return [inp]


def c73(rng, public):
    cases = []
    shapes = [(2, 3, 2), (1, 4, 1), (3, 1, 3)] if public else \
        [(rng.randint(1, 8), rng.randint(1, 8), None) for _ in range(6)]
    for r, c, br in shapes:
        br = br if br is not None else rng.choice([r, 1])
        cases.append(tensor_in(rand_t(rng, r, c)) + tensor_in(rand_t(rng, br, c)) + [qv(rng)])
    return [[len(cases)] + sum(cases, [])]


def c74(rng, public):
    shapes = [(1, 1, 1), (2, 3, 2), (4, 4, 4), (3, 5, 2)] if public else \
        [(rng.randint(1, 16), rng.randint(1, 20), rng.randint(1, 16)) for _ in range(5)] + [(16, 64, 16)]
    cases = []
    for m, k, n in shapes:
        cases.append(tensor_in(rand_t(rng, m, k)) + tensor_in(rand_t(rng, k, n)))
    return [[len(cases)] + sum(cases, [])]


def c75(rng, public):
    return [[1] + tensor_in(rand_t(rng, 16, 64)) + tensor_in(rand_t(rng, 64, 16))]


BUDGET_75 = 1_200_000


def check75(got, want, inp, label):
    if got.count > BUDGET_75:
        return (f"the 16x64 by 64x16 product took {got.count:,} VM commands; the budget is {BUDGET_75:,}. "
                f"Use the MXU (it was started {got.mxu_starts} times).")
    return None


def c76(rng, public):
    if public:
        rows = [[[0, 256, 512, -256 & 0xFFFF]], [[256] * 5], [[0x8000, 0x7FFF, 0, 0x8000]],
                [[R.to_q88(-100)] * 3 + [R.to_q88(-101)]]]
    else:
        rows = [rand_t(rng, rng.randint(1, 6), rng.randint(1, 16)) for _ in range(5)]
        rows.append([[qv(rng, -32768, -30000) for _ in range(8)]])
        rows.append([[rng.choice([0x8000, 0x7FFF, 0]) for _ in range(6)] for _ in range(3)])
    return [[len(rows)] + sum((tensor_in(t) for t in rows), [])]


def c81(rng, public):
    if public:
        rows = [(1, 384, 640, 256), (2, 384, 640, 256), (2, R.to_q88(-1.5), R.to_q88(4), R.to_q88(0.5)),
                (3, R.to_q88(3), 0, R.to_q88(2)), (4, 7, 9, 256)]
    else:
        rows = [(rng.randint(1, 4), qv(rng), qv(rng), qv(rng, -1024, 1024)) for _ in range(20)]
    inp = [len(rows)]
    for r in rows:
        inp += [v & 0xFFFF for v in r]
    return [inp]


def _graph(rng, ops, leaves, k, mse=False):
    L = leaves
    out = [L] + [qv(rng, -768, 768) for _ in range(L)]
    trip = []
    for i in range(k):
        n = L + i
        op = rng.choice(ops)
        a = rng.randrange(n)
        b = rng.randrange(n)
        if rng.random() < 0.6 and n > L:  # prefer recent nodes so the root reaches most of the graph
            a = rng.randrange(max(0, n - 3), n)
        trip.append((op, a, b))
    if mse:
        n = L + k
        cnt = rng.randint(1, min(4, n))
        lo = rng.randrange(n - cnt + 1)
        trip.append((5, lo, lo + cnt - 1))
        targets = [qv(rng, -512, 512) for _ in range(cnt)]
    out.append(len(trip))
    for t in trip:
        out += list(t)
        if t[0] == 5:
            out += targets
    return out


def c82(rng, public):
    if public:
        # (a + b) * a: a is used twice
        gs = [[2, 384, 256, 2, 1, 0, 1, 2, 2, 0], [1, 512, 3, 2, 0, 0, 2, 1, 1, 1, 2, 2]]
    else:
        gs = [_graph(rng, [1, 2], rng.randint(1, 4), rng.randint(1, 10)) for _ in range(12)]
    return [[len(gs)] + sum(gs, [])]


def c83(rng, public):
    if public:
        gs = [[1, 128, 1, 3, 0, 0], [1, 128, 1, 4, 0, 0], [1, 65536 - 256, 2, 4, 0, 0, 3, 1, 1],
              [2, 300, 400, 1, 5, 0, 1, 256, 0]]
    else:
        gs = [_graph(rng, [1, 2, 3, 4], rng.randint(1, 4), rng.randint(1, 8), mse=rng.random() < 0.4)
              for _ in range(12)]
    return [[len(gs)] + sum(gs, [])]


XOR_INIT = [R.to_q88(v) for v in [0.5, -0.4, 0.1, -0.6, 0.7, 0.2, 0.8, 0.9, -0.1]]


def c84(rng, public):
    sets = [XOR_INIT] if public else [[qv(rng, -512, 512) for _ in range(9)] for _ in range(4)]
    inp = [len(sets)]
    for ps in sets:
        inp += ps
        for x0, x1, t in [(0, 0, 0), (0, 256, 256), (256, 0, 256), (256, 256, 0)]:
            inp += [x0, x1, t]
    return [inp]


def check85(got, want, inp, label):
    preds = [R.signed(v) for v in got.outputs]
    targets = [0, 1, 1, 0]
    wrong = [i for i, (p, t) in enumerate(zip(preds, targets)) if (p > 128) != bool(t)]
    if wrong:
        return ("after training, the network gets XOR wrong for input(s) "
                + ", ".join(f"({i // 2}, {i & 1}) -> {preds[i] / 256:.3f}" for i in wrong))
    import re
    nums = [float(x) for x in re.findall(r"-?\d+\.\d\d", "".join(got.text))]
    if len(nums) < 2:
        return "print the loss (with Fixed.print) at least twice during training"
    if not nums[-1] < nums[0]:
        return f"the printed loss doesn't fall: first {nums[0]}, last {nums[-1]}"
    return None


# ---------------------------------------------------------------- module 9

def c91(rng, public):
    codes = [ord(c) for c in ".az AZ-'?0"] + ([] if public else [rng.randint(0, 127) for _ in range(30)])
    toks = list(range(32))
    if public:
        tok = [[R.to_q88((t + j) / 16) for j in range(16)] for t in range(32)]
        pos = [[R.to_q88(i / 4) if i == j else 0 for j in range(16)] for i in range(16)]
        seqs = [[0, 3, 1, 20], [0], list(range(16))]
    else:
        tok, pos = rand_t(rng, 32, 16), rand_t(rng, 16, 16)
        seqs = [[rng.randrange(32) for _ in range(rng.randint(1, 16))] for _ in range(4)]
    inp = [len(codes)] + codes + [len(toks)] + toks + tensor_in(tok) + tensor_in(pos) + [len(seqs)]
    for sq in seqs:
        inp += [len(sq)] + sq
    return [inp]


def _att_weights(rng, public, d=16):
    if public:
        eye = [[256 if i == j else 0 for j in range(d)] for i in range(d)]
        half = [[128 if i == j else 0 for j in range(d)] for i in range(d)]
        return [eye, half, eye, eye]
    return [rand_t(rng, d, d, -128, 128) for _ in range(4)]


def _att_case(rng, public, lens):
    W = _att_weights(rng, public)
    xs = []
    for n in lens:
        if public:
            xs.append([[R.to_q88(((i * 7 + j * 3) % 11 - 5) / 4) for j in range(16)] for i in range(n)])
        else:
            xs.append(rand_t(rng, n, 16, -512, 512))
    return sum((tensor_in(w) for w in W), []) + [len(xs)] + sum((tensor_in(x) for x in xs), [])


def c92(rng, public):
    return [_att_case(rng, public, [3, 1] if public else [rng.randint(1, 16) for _ in range(3)])]


def c94(rng, public):
    return [_att_case(rng, public, [4, 16] if public else [4, 16, rng.randint(1, 15)])]


def c95(rng, public):
    return [_att_case(rng, public, [4, 16] if public else [16, rng.randint(1, 15)])]


ATT_92 = ["Attention.new", "Attention.qkv", "Attention.q", "Attention.k", "Attention.v"]


# ---------------------------------------------------------------- module 10

def _gain(rng, d=16):
    return [[qv(rng, 192, 320) for _ in range(d)]]


def c101(rng, public):
    if public:
        xs = [[[R.to_q88(v) for v in (1, -1, 1, -1)]], [[R.to_q88(v) for v in (3, 4, 0, 0)]],
              [[0] * 16], [[1, 0xFFFF] * 8], [[R.to_q88(j / 4) for j in range(16)]] * 2]
        gs = [[[256] * len(x[0])] for x in xs]
        gs[1] = [[R.to_q88(v) for v in (2, 1, 0.5, -1)]]
    else:
        xs = [rand_t(rng, rng.randint(1, 4), rng.choice([1, 2, 4, 8, 16])) for _ in range(4)]
        xs += [rand_t(rng, 2, 16, -4, 4), rand_t(rng, 3, 16, -30000, 30000), rand_t(rng, 16, 16, -512, 512)]
        gs = [_gain(rng, len(x[0])) for x in xs]
    return [[len(xs)] + sum((tensor_in(x) + tensor_in(g) for x, g in zip(xs, gs)), [])]


def _ff_weights(rng, public):
    if public:
        w1 = [[R.to_q88(0.5) if j % 16 == i else 0 for j in range(64)] for i in range(16)]
        b1 = [[R.to_q88(-0.25 if j < 16 else 0) for j in range(64)]]
        w2 = [[R.to_q88(1) if j == i % 16 else 0 for j in range(16)] for i in range(64)]
        b2 = [[R.to_q88(j / 16) for j in range(16)]]
        return [w1, b1, w2, b2]
    return [rand_t(rng, 16, 64, -64, 64), rand_t(rng, 1, 64, -64, 64),
            rand_t(rng, 64, 16, -64, 64), rand_t(rng, 1, 16, -64, 64)]


def _xs(rng, public, lens):
    if public:
        return [[[R.to_q88(((i * 5 + j * 3) % 9 - 4) / 4) for j in range(16)] for i in range(n)] for n in lens]
    return [rand_t(rng, n, 16, -512, 512) for n in lens]


def c102(rng, public):
    xs = _xs(rng, public, [1, 4] if public else [1, rng.randint(2, 16), 16])
    return [sum((tensor_in(w) for w in _ff_weights(rng, public)), []) + [len(xs)]
            + sum((tensor_in(x) for x in xs), [])]


def _block_case(rng, public, zero_att):
    att = _att_weights(rng, public)
    if zero_att:
        att[3] = [[0] * 16 for _ in range(16)]
    ff = _ff_weights(rng, public)
    g1 = [[256] * 16] if public else _gain(rng)
    g2 = [[256] * 16] if public else _gain(rng)
    xs = _xs(rng, public, [4] if public else [rng.randint(2, 16), 16])
    return (sum((tensor_in(w) for w in [g1] + att + [g2] + ff), []) + [len(xs)]
            + sum((tensor_in(x) for x in xs), []))


def c103(rng, public):
    return [_block_case(rng, public, False), _block_case(rng, public, True)]


def random_rom(rng, tok=(-256, 256)):
    """A random weight ROM with sensible ranges (the tests of lessons 10.4 to 12.3)."""
    from .qmodel import LAYOUT, ROM_WORDS
    rng2 = {"tok": tok, "pos": (-128, 128), "g1": (192, 320), "g2": (192, 320), "gf": (192, 320),
            "b1": (-64, 64), "b2": (-64, 64)}
    rom = [0] * ROM_WORDS
    for name, (a, r, c) in LAYOUT.items():
        lo, hi = rng2.get(name, (-96, 96))
        for k in range(r * c):
            rom[a + k] = qv(rng, lo, hi)
    return rom


def c104(rng, public):
    if public:
        seqs = [[0, 3, 1, 20], [0, 8, 5, 12, 12, 15, 0]]
    else:
        seqs = [[0] + [rng.randrange(30) for _ in range(rng.randint(0, 15))] for _ in range(2)] + \
               [[rng.randrange(32) for _ in range(16)]]
    inp = [len(seqs)]
    for sq in seqs:
        inp += [len(sq)] + sq
    return [{"inputs": inp, "weights": random_rom(rng)}]


MODEL_104 = ["Model.new", "Model.forward", "Model.step", "Model.reset"]


# ---------------------------------------------------------------- module 12

LIMIT_12 = 400_000_000  # one Model.step is about a million VM commands


def c121(rng, public):
    prompts = ["", "kri", "Ann-Mar'y Lee"] if public else \
        ["".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(rng.randint(3, 8))) for _ in range(3)]
    inp = [len(prompts)]
    for p in prompts:
        inp += [len(p)] + [ord(c) for c in p]
    return [{"inputs": inp, "weights": random_rom(rng, (-80, 80))}]


def c122(rng, public):
    sets = []
    if public:
        flat = [[0] * 32]
        peaked = [[R.to_q88(8) if j == 5 else 0 for j in range(32)]]
        ramp = [[R.to_q88(j / 8) for j in range(32)]]
        sets = [(0xACE1, 256, flat * 4), (0xACE1, 256, peaked + ramp * 3), (1, 512, ramp * 4), (99, 64, ramp * 4)]
    else:
        for _ in range(4):
            sets.append((rng.randint(1, 65535), rng.choice([128, 192, 256, 384, 512]),
                         rand_t(rng, 12, 32, -1024, 1024)))
    inp = [len(sets)]
    for seed, inv_t, rows in sets:
        inp += [seed, inv_t] + tensor_in(rows)
    return [inp]


def c123(rng, public):
    if public:
        return [{"inputs": [0, 0xACE1, 3, 256], "weights": random_rom(rng, (-80, 80))},
                {"inputs": [1, 3], "weights": random_rom(rng, (-80, 80)), "keyboard": 75}]
    rom = random_rom(rng, (-80, 80))
    return [{"inputs": [0, rng.randint(1, 65535), 3, rng.choice([192, 256, 384])], "weights": rom},
            {"inputs": [1, 2], "weights": rom, "keyboard": rng.randint(32, 126)}]


def check123(got, want, inp, label):
    from .jackref3 import LOG, LOG_SIZE
    g, w = got.mem[LOG:LOG + LOG_SIZE], want.mem[LOG:LOG + LOG_SIZE]
    for k, (a, b) in enumerate(zip(g, w)):
        if a != b:
            return f"RAM[{LOG + k}] (log entry {k}) is {a}, expected {b} ({chr(b) if 32 <= b < 127 else b})"
    return None


VALUE_81 = ["Value.new", "Value.const", "Value.data", "Value.grad", "Value.setData", "Value.setGrad",
            "Value.add", "Value.mul", "Value.step"]

TENSOR_73 = ["Tensor.new", "Tensor.dispose", "Tensor.rows", "Tensor.cols", "Tensor.get", "Tensor.set",
             "Tensor.add", "Tensor.scale", "Tensor.transpose"]


def soft_lessons() -> list[Lesson]:
    M6 = "06-assembler-and-vm"
    M7 = "07-fixed-and-tensor"
    M8 = "08-autograd"
    M9 = "09-attention"
    M10 = "10-transformer"
    M11 = "11-training"
    M12 = "12-capstone"
    return [
        Lesson("6.1", "New mnemonics", f"{M6}/6.1-new-mnemonics", "soft",
               soft=SoftTest("assembler", ["AITest.asm", "AITest.hack"])),
        Lesson("6.2", "Hand-written AI code", f"{M6}/6.2-hand-written-ai-code", "soft",
               soft=SoftTest("asm", ["Dot4.asm"], {"cases": dot4_cases, "cycles": 2000})),
        Lesson("6.3", "Driving the MXU", f"{M6}/6.3-driving-the-mxu", "soft",
               soft=SoftTest("asm", ["MatTile.asm"], {"cases": mattile_cases, "cycles": 3000,
                                                      "check": _mxu_used})),
        Lesson("6.4", "VM commands", f"{M6}/6.4-vm-commands", "soft",
               soft=SoftTest("vmtranslator", ["AIStack.vm"])),
    ] + [
        Lesson("7.1", "Compiler intrinsics", f"{M7}/7.1-compiler-intrinsics", "soft",
               soft=SoftTest("jackcompiler", [], {"cases": c71})),
        Lesson("7.2", "Fixed-point numbers in Jack", f"{M7}/7.2-fixed-point-numbers-in-jack", "soft",
               soft=SoftTest("jack", [], {"owns": ["Fixed.fromInt", "Fixed.toInt", "Fixed.fromRatio",
                                                   "Fixed.print"], "cases": c72})),
        Lesson("7.3", "Tensors", f"{M7}/7.3-tensors", "soft",
               soft=SoftTest("jack", [], {"owns": TENSOR_73, "cases": c73})),
        Lesson("7.4", "Matrix product in software", f"{M7}/7.4-matrix-product-in-software", "soft",
               soft=SoftTest("jack", [], {"owns": ["Tensor.matmul"], "cases": c74})),
        Lesson("7.5", "Matrix product on the MXU", f"{M7}/7.5-matrix-product-on-the-mxu", "soft",
               soft=SoftTest("jack", [], {"owns": [], "needs": ["Tensor.matmul"], "cases": c75,
                                          "check": check75, "name": "Tensor.jack (speed)", "noblame": True})),
        Lesson("7.6", "Row operations", f"{M7}/7.6-row-operations", "soft",
               soft=SoftTest("jack", [], {"owns": ["Tensor.softmax", "Tensor.argmax"], "cases": c76})),
    ] + [
        Lesson("8.1", "One operation, both ways", f"{M8}/8.1-one-operation-both-ways", "soft",
               soft=SoftTest("jack", [], {"owns": VALUE_81, "cases": c81})),
        Lesson("8.2", "The chain rule", f"{M8}/8.2-the-chain-rule", "soft",
               soft=SoftTest("jack", [], {"owns": ["Value.backward", "Value.freeGraph"], "cases": c82})),
        Lesson("8.3", "Activation and loss", f"{M8}/8.3-activation-and-loss", "soft",
               soft=SoftTest("jack", [], {"owns": ["Value.relu", "Value.tanh", "Value.mse"], "cases": c83})),
        Lesson("8.4", "Neurons and layers", f"{M8}/8.4-neurons-and-layers", "soft",
               soft=SoftTest("jack", [], {"owns": ["MLP.new", "MLP.call", "MLP.param", "MLP.zeroGrad"],
                                          "cases": c84, "name": "Neuron.jack, Layer.jack, MLP.jack"})),
        Lesson("8.5", "Training", f"{M8}/8.5-training", "soft",
               soft=SoftTest("jack", [], {"owns": ["TrainXOR.run"], "cases": lambda rng, pub: [[]],
                                          "check": check85, "compare": False, "noblame": True,
                                          "limit": 200_000_000})),
    ] + [
        Lesson("9.1", "From characters to vectors", f"{M9}/9.1-from-characters-to-vectors", "soft",
               soft=SoftTest("jack", [], {"owns": ["Embed.token", "Embed.char", "Embed.forward"], "cases": c91})),
        Lesson("9.2", "Queries, keys and values", f"{M9}/9.2-queries-keys-and-values", "soft",
               soft=SoftTest("jack", [], {"owns": ATT_92, "cases": c92})),
        Lesson("9.3", "Attention scores", f"{M9}/9.3-attention-scores", "soft",
               soft=SoftTest("jack", [], {"owns": ["Attention.scores"], "cases": c92})),
        Lesson("9.4", "The full head", f"{M9}/9.4-the-full-head", "soft",
               soft=SoftTest("jack", [], {"owns": ["Attention.forward"], "cases": c94})),
        Lesson("9.5", "The KV cache", f"{M9}/9.5-the-kv-cache", "soft",
               soft=SoftTest("jack", [], {"owns": ["Attention.reset", "Attention.step"], "cases": c95})),
    ] + [
        Lesson("10.1", "Normalisation", f"{M10}/10.1-normalisation", "soft",
               soft=SoftTest("jack", [], {"owns": ["RMSNorm.apply"], "cases": c101})),
        Lesson("10.2", "The feed-forward network", f"{M10}/10.2-the-feed-forward-network", "soft",
               soft=SoftTest("jack", [], {"owns": ["FeedForward.new", "FeedForward.forward"], "cases": c102})),
        Lesson("10.3", "The block", f"{M10}/10.3-the-block", "soft",
               soft=SoftTest("jack", [], {"owns": ["Block.new", "Block.forward", "Block.step", "Block.reset"],
                                          "cases": c103})),
        Lesson("10.4", "The model", f"{M10}/10.4-the-model", "soft",
               soft=SoftTest("jack", [], {"owns": MODEL_104, "cases": c104})),
    ] + [
        Lesson("11.1", "The model in NumPy", f"{M11}/11.1-the-model-in-numpy", "soft",
               soft=SoftTest("pymodel", [], {"name": "model.py"})),
        Lesson("11.2", "The backward pass", f"{M11}/11.2-the-backward-pass", "soft",
               soft=SoftTest("pygrads", [], {"name": "grads.py"})),
        Lesson("11.3", "Training", f"{M11}/11.3-training", "soft",
               soft=SoftTest("pytrain", [], {"name": "train.py, weights.npz"})),
        Lesson("11.4", "Quantization", f"{M11}/11.4-quantization", "soft",
               soft=SoftTest("pyquant", [], {"name": "quantize.py"})),
        Lesson("11.5", "Burning the ROM", f"{M11}/11.5-burning-the-rom", "soft",
               soft=SoftTest("pyrom", [], {"name": "romgen.py, weights.rom"})),
    ] + [
        Lesson("12.1", "Greedy decoding", f"{M12}/12.1-greedy-decoding", "soft",
               soft=SoftTest("jack", [], {"owns": ["Generate.complete"], "cases": c121,
                                          "limit": LIMIT_12})),
        Lesson("12.2", "Sampling", f"{M12}/12.2-sampling", "soft",
               soft=SoftTest("jack", [], {"owns": ["Sample.pick"], "cases": c122})),
        Lesson("12.3", "On screen", f"{M12}/12.3-on-screen", "soft",
               soft=SoftTest("jack", [], {"owns": ["Generate.words", "Generate.run"], "cases": c123, "limit": LIMIT_12,
                                          "check": check123})),
        Lesson("12.4", "Final submission", f"{M12}/12.4-final-submission", "soft",
               soft=SoftTest("capstone", [])),
    ]
