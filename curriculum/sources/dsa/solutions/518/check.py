import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(0, 20), rng.sample(range(1, 12), rng.randint(1, 4)))


def big():
    import random
    r = random.Random(518)
    # the work is k·amount whatever the coins; values chosen near the top keep the count small
    return [(5000, r.sample(range(1500, 5001), 300)), (5000, [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000])]


run(__file__, method="change", gen=gen, edge=[(0, [7]), (3, [2]), (10, [10]), (4, [1, 2, 3])], big=big)
