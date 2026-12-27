import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def close(args, out, ref):
    return len(out) == len(ref) and all(math.isclose(a, b, rel_tol=1e-9) for a, b in zip(out, ref))


def make(rng, nvars, neq, nq):
    names = ["v%d" % i for i in range(nvars)]
    val = {x: rng.choice([0.5, 1.0, 2.0, 3.0, 4.0, 5.0]) for x in names}   # hidden true values keep equations consistent
    eqs, vals = [], []
    for _ in range(neq):
        a, b = rng.sample(names, 2) if nvars > 1 else (names[0], names[0])
        eqs.append([a, b])
        vals.append(val[a] / val[b])
    pool = names + ["zz"]
    qs = [[rng.choice(pool), rng.choice(pool)] for _ in range(nq)]
    return (eqs, vals, qs)


def gen(rng):
    return make(rng, rng.randint(2, 6), rng.randint(1, 5), rng.randint(1, 5))


def big():
    import random
    r = random.Random(399)
    return [make(r, 40, 20, 20)]


run(__file__, method="calcEquation", gen=gen, edge=[([["a", "b"]], [2.0], [["x", "x"], ["a", "a"]])], big=big, validate=close)
