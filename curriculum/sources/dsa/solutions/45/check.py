import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def reachable(a):
    reach = 0
    for i, x in enumerate(a):
        if i > reach:
            return False
        reach = max(reach, i + x)
    return True


def gen(rng):
    while True:
        a = [rng.choice([0, 1, 1, 2, 3, 4]) for _ in range(rng.randint(1, 12))]
        if reachable(a):
            return (a,)


def big():
    import random
    r = random.Random(45)
    a = [r.randint(1, 1000) for _ in range(10 ** 4)]
    return [([1] * 10 ** 4,), (a,), ([1000] * 10 ** 4,)]


run(__file__, method="jump", gen=gen, edge=[([0],), ([1, 2],), ([10, 1, 1, 1],)], big=big, limit=2.0)
