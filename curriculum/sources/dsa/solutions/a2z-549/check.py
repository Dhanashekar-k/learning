import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 8)
    s = [rng.randint(0, 10) for _ in range(n)]
    return (s, [x + rng.randint(0, 5) for x in s])


def big():
    import random
    r = random.Random(549)
    s = [r.randint(0, 10 ** 5) for _ in range(10 ** 5)]
    return [(s, [x + r.randint(0, 100) for x in s])]


run(__file__, method="maxMeetings", gen=gen, edge=[([5], [6]), ([10, 12, 20], [20, 25, 30])], big=big)
