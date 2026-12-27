import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    m = args[0]
    assert sol.rotate(m) is None
    return m


def gen(rng):
    n = rng.randint(1, 5)
    return ([[rng.randint(-9, 9) for _ in range(n)] for _ in range(n)],)


EDGE = [([[1]],), ([[1, 2], [3, 4]],), ([[-1000, 1000], [0, 0]],), ([[i * 5 + j for j in range(5)] for i in range(5)],)]


def big():
    import random
    r = random.Random(163)
    return [([[r.randint(-1000, 1000) for _ in range(20)] for _ in range(20)],), ([[i * 19 + j for j in range(19)] for i in range(19)],)]


run(__file__, method="rotate", gen=gen, edge=EDGE, big=big, call=call)
