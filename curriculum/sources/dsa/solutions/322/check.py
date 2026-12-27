import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    coins = rng.sample(range(1, 12), rng.randint(1, 4))
    return (coins, rng.randint(0, 25))


def big():
    import random
    r = random.Random(322)
    return [([1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000], 10000),
            (r.sample(range(2, 2 ** 31 - 1), 11) + [9973], 10000),
            ([186, 419, 83, 408, 7, 13, 2, 9999, 5000, 3, 11, 17], 9999)]


run(__file__, method="coinChange", gen=gen, edge=[([1], 0), ([2], 3), ([5], 4), ([1, 3, 4], 6)], big=big)
