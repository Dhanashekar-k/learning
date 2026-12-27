import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 3) for _ in range(rng.randint(1, 12))],)


def big():
    import random
    r = random.Random(229)
    a = [7] * 20000 + [8] * 17000 + [r.randint(1, 10 ** 9) for _ in range(13000)]
    r.shuffle(a)
    return [(a,)]


run(__file__, method="majorityElement", gen=gen, edge=[([1],), ([1, 2],), ([1, 2, 3],)], big=big, norm=sorted)
