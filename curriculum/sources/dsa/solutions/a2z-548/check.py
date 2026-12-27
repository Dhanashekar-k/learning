import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 8)
    a = [rng.randint(0, 20) for _ in range(n)]
    return (a, [x + rng.randint(0, 6) for x in a])


def big():
    import random
    r = random.Random(548)
    a = [r.randint(0, 2359) for _ in range(10 ** 5)]
    return [(a, [x + r.randint(0, 100) for x in a])]


run(__file__, method="findPlatform", gen=gen, edge=[([900, 1000], [1000, 1100]), ([100], [200])], big=big)
