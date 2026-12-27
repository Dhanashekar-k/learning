import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    return ([rng.randint(30, 35) for _ in range(n)],)


EDGE = [([50],), ([70, 70, 70],), ([30, 100],), ([100, 30],), ([90, 80, 70, 100],), ([30, 31, 30, 31],)]


def big():
    import random
    r = random.Random(229)
    n = 10 ** 5
    dec = [100 - (i * 70 // n) for i in range(n)]
    return [([r.randint(30, 100) for _ in range(n)],), (dec,), (dec[:-1] + [100],), ([30 + i % 71 for i in range(n)],)]


run(__file__, method="dailyTemperatures", gen=gen, edge=EDGE, big=big)
