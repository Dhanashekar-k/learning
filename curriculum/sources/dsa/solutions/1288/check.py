import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    seen = set()
    for _ in range(rng.randint(1, 8)):
        l = rng.randint(0, 8)
        seen.add((l, l + rng.randint(1, 5)))
    iv = [list(x) for x in seen]
    rng.shuffle(iv)
    return (iv,)


EDGE = [([[1, 2]],), ([[1, 4], [1, 6]],), ([[3, 10], [4, 10], [5, 11]],), ([[1, 2], [1, 3], [1, 4]],), ([[0, 10 ** 5], [1, 2]],)]


def big():
    import random
    r = random.Random(1288)
    s = set()
    while len(s) < 1000:
        l = r.randint(0, 10 ** 5 - 1)
        s.add((l, r.randint(l + 1, 10 ** 5)))
    return [([list(x) for x in s],), ([[i, 10 ** 5 - i] for i in range(1000)],)]


run(__file__, method="removeCoveredIntervals", gen=gen, edge=EDGE, big=big)
