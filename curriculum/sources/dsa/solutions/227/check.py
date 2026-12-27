import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    k = rng.randint(1, 5)
    parts = [str(rng.randint(0, 20))]
    for _ in range(k - 1):
        op = rng.choice("+-*/")
        parts += [op, str(rng.randint(1, 20) if op == "/" else rng.randint(0, 20))]
    return ((" " * rng.randint(0, 1)).join(parts),)


def big():
    import random
    r = random.Random(227)
    terms = ["%d*%d/%d" % (r.randint(0, 99), r.randint(0, 99), r.randint(1, 99)) for _ in range(30000)]
    s = terms[0]
    for t in terms[1:]:
        s += r.choice("+-") + t
    return [(s,)]


run(__file__, method="calculate", gen=gen, edge=[("1-5/2",), ("0",), ("42",)], big=big, limit=2.0)
