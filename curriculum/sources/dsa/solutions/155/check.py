import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def ops_for(rng, q, lo, hi):
    ops, size = [("MinStack", [])], 0
    for _ in range(q):
        r = rng.random()
        if size == 0 or r < 0.45:
            ops.append(("push", [rng.randint(lo, hi)])); size += 1
        elif r < 0.65:
            ops.append(("pop", [])); size -= 1
        elif r < 0.8:
            ops.append(("top", []))
        else:
            ops.append(("getMin", []))
    return ops


def gen(rng):
    return ops_for(rng, rng.randint(1, 12), -3, 3)


EDGE = [[("MinStack", []), ("push", [0]), ("push", [0]), ("pop", []), ("getMin", [])],
        [("MinStack", []), ("push", [2 ** 31 - 1]), ("push", [-2 ** 31]), ("top", []), ("getMin", []), ("pop", []), ("getMin", [])]]


def big():
    import random
    r = random.Random(223)
    desc = [("MinStack", [])] + [("push", [-i]) for i in range(15000)] + [("getMin", []), ("pop", [])] * 7500
    return [ops_for(r, 3 * 10 ** 4, -2 ** 31, 2 ** 31 - 1), desc]


run(__file__, cls="MinStack", design=True, gen=gen, edge=EDGE, big=big)
