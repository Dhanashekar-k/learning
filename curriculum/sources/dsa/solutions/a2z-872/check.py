import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(2, 4)
    m = [[1 if rng.random() < 0.7 else 0 for _ in range(n)] for _ in range(n)]
    return (m,)


def big():
    return [([[1] * 5 for _ in range(5)],)]


run(__file__, method="findPath", gen=gen, edge=[([[1, 1], [1, 1]],), ([[0, 1], [1, 1]],)], big=big, limit=6.0)
