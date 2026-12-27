import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, calls, vmax):
    out = [("MaxHeap", [])]
    for _ in range(calls):
        r = rng.random()
        if r < 0.5:
            out.append(("push", [rng.randint(0, vmax)]))
        else:
            out.append((rng.choice(["pop", "top", "size"]), []))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 14), 9)


def big():
    import random
    r = random.Random(7)
    return [[("MaxHeap", [])] + [("push", [r.randint(0, 10 ** 9)]) for _ in range(50000)] + [("pop", [])] * 50000]


run(__file__, cls="MaxHeap", design=True, gen=gen, big=big, limit=3.0)
