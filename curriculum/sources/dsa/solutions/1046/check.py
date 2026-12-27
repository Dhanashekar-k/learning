import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 10) for _ in range(rng.randint(1, 8))],)


EDGE = [([1],), ([2, 2],), ([1, 1, 1],), ([1000],), ([1000, 1],), ([5, 5, 5, 5],)]


def big():
    import random
    r = random.Random(1046)
    return [([r.randint(1, 1000) for _ in range(30)],), ([1000] * 29 + [1],)]


run(__file__, method="lastStoneWeight", gen=gen, edge=EDGE, big=big)
