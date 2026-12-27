import math, os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def close(args, out, ref):
    return isinstance(out, float) and math.isclose(out, ref, rel_tol=1e-6, abs_tol=1e-12)


def gen(rng):
    n = rng.randint(-8, 8)
    x = round(rng.uniform(-3, 3), 2)
    if n < 0 and abs(x) < 0.1:
        x = 1.5
    return (x, n)


EDGE = [(2.0, 10), (1.0, 1000), (-1.0, 999), (0.0, 0), (0.0, 7), (99.9, 0), (-0.5, 5), (1.00001, 2000)]


def big():
    return [(1.0, -2 ** 31), (-1.0, 2 ** 31 - 1), (1.000000001, 2 ** 31 - 1), (0.99999999, 2 ** 31 - 1), (0.999999999, -2 ** 31)]


run(__file__, method="myPow", gen=gen, edge=EDGE, big=big, validate=close)
