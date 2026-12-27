import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def sequence(rng, calls, hi):
    seq = [("DetectSquares", [])]
    for _ in range(calls):
        p = [rng.randint(0, hi), rng.randint(0, hi)]
        seq.append(("add" if rng.random() < 0.6 else "count", [p]))
    return seq


def gen(rng):
    return sequence(rng, rng.randint(1, 14), 3)


EDGE = [[("DetectSquares", []), ("count", [[0, 0]])],
        [("DetectSquares", []), ("add", [[1, 1]]), ("add", [[1, 1]]), ("count", [[1, 1]])]]


def big():
    import random
    r = random.Random(2013)
    return [sequence(r, 3000, 1000), sequence(r, 3000, 20)]


run(__file__, cls="DetectSquares", design=True, gen=gen, edge=EDGE, big=big)
