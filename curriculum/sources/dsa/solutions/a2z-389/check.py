import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, calls):
    out, size = [("MyQueue", [])], 0
    for _ in range(calls):
        r = rng.random()
        if r < 0.45 or size == 0:
            out.append(("push", [rng.randint(1, 9)]))
            size += 1
        elif r < 0.7:
            out.append(("pop", []))
            size -= 1
        elif r < 0.9:
            out.append(("peek", []))
        else:
            out.append(("empty", []))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 14))


def big():
    import random
    return [seq(random.Random(232), 100)]


run(__file__, cls="MyQueue", design=True, gen=gen, big=big)
