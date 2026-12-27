import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def ops_for(rng, q, keys):
    ops, t = [("TimeMap", [])], 0
    for _ in range(q):
        if rng.random() < 0.5:
            t += rng.randint(1, 3)
            ops.append(("set", [rng.choice(keys), "v" + str(rng.randint(0, 9)), t]))
        else:
            ops.append(("get", [rng.choice(keys), rng.randint(1, t + 3)]))
    return ops


def gen(rng):
    return ops_for(rng, rng.randint(1, 12), ["a", "b"])


EDGE = [[("TimeMap", []), ("get", ["a", 1])], [("TimeMap", []), ("set", ["a", "x", 10 ** 7]), ("get", ["a", 10 ** 7]), ("get", ["a", 1])]]


def big():
    import random
    r = random.Random(283)
    one = [("TimeMap", [])] + [("set", ["k", str(i), i + 1]) for i in range(10 ** 5)] + [("get", ["k", r.randint(1, 10 ** 5)]) for _ in range(10 ** 5)]
    return [ops_for(r, 2 * 10 ** 5, [str(i) for i in range(1000)]), one]


run(__file__, cls="TimeMap", design=True, gen=gen, edge=EDGE, big=big)
