"""Grading module 11: the student's Python in lessons/python/, checked against fmodel and qmodel."""

from __future__ import annotations

import importlib
import sys
import traceback
from pathlib import Path

TARGET_LOSS = 2.20      # held-out loss (nats per character) the float model must beat
QUANT_MARGIN = 0.05     # how much worse the Q8.8 model may be than the float one
MODULES = ("model", "grads", "train", "quantize", "romgen")


class NotStarted(Exception):
    pass


def _result(name):
    from .runner import ChipResult
    return ChipResult(name)


def _import(pydir: Path, name: str):
    """Imports lessons/python/<name>.py afresh (so edits between lessons are seen)."""
    for m in MODULES:
        sys.modules.pop(m, None)
    if str(pydir) not in sys.path:
        sys.path.insert(0, str(pydir))
    return importlib.import_module(name)


def _call(fn, *args):
    try:
        return fn(*args)
    except NotImplementedError as e:
        raise NotStarted(str(e))


def _brief(e: BaseException) -> str:
    tb = traceback.extract_tb(e.__traceback__)
    where = next((f"{Path(f.filename).name}, line {f.lineno}" for f in reversed(tb)
                  if "lessons" in f.filename), None)
    return f"{type(e).__name__}: {e}" + (f" ({where})" if where else "")


def _params(rng, scale=0.3):
    import numpy as np
    from . import fmodel as F
    return F.random_params(np.random.default_rng(rng.randrange(1 << 30)), scale)


def _seqs(rng, k):
    out = [[0, 3, 1, 20, 0], [0] + list(range(1, 16))]
    for _ in range(k):
        out.append([0] + [rng.randrange(32) for _ in range(rng.randint(1, 15))] + [0])
    return out


def _weights(pydir: Path):
    from . import fmodel as F
    f = pydir / "weights.npz"
    if not f.exists():
        raise NotStarted("no weights.npz yet")
    P = F.load_npz(f)
    msg = F.check_params(P)
    if msg:
        raise ValueError(f"weights.npz: {msg}")
    return P


def _q_rom(pydir: Path, P):
    """The ROM words from the student's quantize(), checked for shape and range."""
    import numpy as np
    from . import qmodel as M
    Q = _call(_import(pydir, "quantize").quantize, P)
    out = {}
    for k, (_, r, c) in M.LAYOUT.items():
        a = np.asarray(Q.get(k))
        if a.shape != (r, c):
            raise ValueError(f"quantize() gave {k} the shape {a.shape}, expected {(r, c)}")
        if a.min() < 0 or a.max() > 0xFFFF or not np.all(a == np.round(a)):
            raise ValueError(f"quantize() gave {k} values that aren't 16-bit words (0..65535)")
        out[k] = [[int(x) for x in row] for row in a]
    return M.pack(out)


# ------------------------------------------------------------------ lessons

def g_model(pydir, rng, res):
    import numpy as np
    from . import fmodel as F
    mod = _import(pydir, "model")
    for label, r in (("public tests", __import__("random").Random(1)), ("hidden tests", rng)):
        P = _params(r)
        seqs = _seqs(r, 6)
        for s in seqs:
            got = np.asarray(_call(mod.forward, P, s[:-1]), float)
            want = F.forward(P, s[:-1])
            if got.shape != want.shape:
                return label, f"forward() of {len(s) - 1} tokens gave shape {got.shape}, expected {want.shape}"
            if not np.allclose(got, want, rtol=1e-5, atol=1e-5):
                i, j = np.unravel_index(np.abs(got - want).argmax(), got.shape)
                return label, (f"tokens {s[:-1]}: logit [{i}][{j}] is {got[i, j]:.6f}, expected {want[i, j]:.6f}")
        res.checks.append((label, True, f"{len(seqs)} sequences match to 1e-5"))
    return None


def g_grads(pydir, rng, res):
    import numpy as np
    from . import fmodel as F
    mod = _import(pydir, "grads")
    for label, r in (("public tests", __import__("random").Random(1)), ("hidden tests", rng)):
        nchk = 0
        for s in _seqs(r, 2)[1 if label == "public tests" else 2:]:
            P = _params(r)
            loss, G = _call(mod.loss_and_grads, P, s)
            want = F.loss(P, s)
            if abs(float(loss) - want) > 1e-6:
                return label, f"tokens {s}: loss {float(loss):.6f}, expected {want:.6f}"
            for k in F.NAMES:
                if k not in G or np.shape(G[k]) != np.shape(P[k]):
                    return label, f"the gradient for {k} is missing or has the wrong shape"
                for _ in range(6):
                    idx = tuple(r.randrange(n) for n in P[k].shape)
                    o = P[k][idx]
                    h = 1e-5
                    P[k][idx] = o + h
                    lp = F.loss(P, s)
                    P[k][idx] = o - h
                    lm = F.loss(P, s)
                    P[k][idx] = o
                    num = (lp - lm) / (2 * h)
                    g = float(G[k][idx])
                    if abs(num - g) > 1e-4 * max(abs(num), abs(g), 1e-2):
                        return label, (f"tokens {s}: d loss / d {k}{list(idx)} is {g:.6g}, "
                                       f"the numerical gradient is {num:.6g}")
                    nchk += 1
        res.checks.append((label, True, f"{nchk} gradient entries agree with the numerical gradient"))
    return None


def g_train(pydir, rng, res):
    from . import fmodel as F
    P = _weights(pydir)
    loss = F.dataset_loss(lambda t: F.forward(P, t), F.words("valid"))
    if not loss < TARGET_LOSS:
        return "held-out loss", f"{loss:.4f} nats per character on names-valid.txt; the target is below {TARGET_LOSS}"
    res.checks.append(("held-out loss", True, f"{loss:.4f} (target: below {TARGET_LOSS})"))
    return None


def g_quant(pydir, rng, res):
    from . import fmodel as F
    P = _weights(pydir)
    rom = _q_rom(pydir, P)
    ws = F.words("valid")
    fl = F.dataset_loss(lambda t: F.forward(P, t), ws)
    ql = F.dataset_loss(F.quantized_logits_fn(rom), ws)
    if not ql <= fl + QUANT_MARGIN:
        return "quantized loss", (f"the Q8.8 model's held-out loss is {ql:.4f}, the float model's {fl:.4f}; "
                                  f"the margin is {QUANT_MARGIN}")
    if not ql < TARGET_LOSS + QUANT_MARGIN:
        return "quantized loss", f"{ql:.4f}; the target is below {TARGET_LOSS + QUANT_MARGIN}"
    res.checks.append(("quantized loss", True, f"Q8.8 {ql:.4f}, float {fl:.4f} (margin {QUANT_MARGIN})"))
    return None


def _where(k):
    from . import qmodel as M
    for name, (a, r, c) in M.LAYOUT.items():
        if a <= k < a + r * c:
            return f"{name}[{(k - a) // c}][{(k - a) % c}]"
    return "past the end of the layout"


def read_rom(f: Path):
    words = []
    for n, line in enumerate(f.read_text().split("\n"), 1):
        line = line.strip()
        if not line:
            continue
        if len(line) != 16 or set(line) - {"0", "1"}:
            raise ValueError(f"{f.name} line {n}: expected 16 binary digits, got {line[:20]!r}")
        words.append(int(line, 2))
    return words


def g_rom(pydir, rng, res):
    from . import qmodel as M
    P = _weights(pydir)
    want = _q_rom(pydir, P)
    got = _call(_import(pydir, "romgen").rom_words, _call(_import(pydir, "quantize").quantize, P))
    got = [int(x) for x in got]
    for label, words in (("rom_words()", got), ("weights.rom", None)):
        if words is None:
            f = pydir / "weights.rom"
            if not f.exists():
                return label, "no weights.rom yet: run romgen.py"
            words = read_rom(f)
        if len(words) < M.ROM_WORDS or len(words) > 4096:
            return label, f"{len(words)} words; expected {M.ROM_WORDS} (at most 4096)"
        for k in range(M.ROM_WORDS):
            if words[k] != want[k]:
                return label, f"word {k} ({_where(k)}) is {words[k]}, expected {want[k]}"
        res.checks.append((label, True, f"{M.ROM_WORDS} words in the Model.jack layout"))
    return None


GRADERS = {"pymodel": g_model, "pygrads": g_grads, "pytrain": g_train, "pyquant": g_quant, "pyrom": g_rom}


def grade_python(lesson, here: Path, root: Path, rng):
    from .runner import FAIL, PASS
    p = lesson.soft.params
    pydir = here.parent.parent / "python"
    res = _result(p["name"])
    try:
        import numpy  # noqa: F401
    except ImportError:
        res.status = FAIL
        res.checks.append(("numpy", False, "module 11 needs NumPy: pip install numpy"))
        return [res]
    try:
        fail = GRADERS[lesson.soft.kind](pydir, rng, res)
    except NotStarted:
        res.checks = []
        return [res]
    except Exception as e:  # the student's code raised
        res.status = FAIL
        res.checks.append(("runs", False, _brief(e)))
        return [res]
    if fail:
        res.status = FAIL
        res.checks.append((fail[0], False, fail[1]))
    else:
        res.status = PASS
    return [res]
