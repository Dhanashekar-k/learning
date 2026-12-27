import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 4) for _ in range(rng.randint(1, 4))], [rng.randint(1, 5) for _ in range(rng.randint(1, 9))])


def big():
    import random
    r = random.Random(1882)
    n = 2 * 10 ** 5
    return [([r.randint(1, n) for _ in range(n)], [r.randint(1, n) for _ in range(n)]),
            ([r.randint(1, 10) for _ in range(10)], [r.randint(1, 10) for _ in range(n)])]


run(__file__, method="assignTasks", gen=gen, edge=[([1], [1, 1, 1]), ([2, 1], [3]), ([1, 1], [2, 2, 2])], big=big, limit=2.0)
