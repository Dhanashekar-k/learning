import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def line(rng, n):
    cities = ["c%d" % i for i in range(n + 1)]
    rng.shuffle(cities)
    paths = [[cities[i], cities[i + 1]] for i in range(n)]
    rng.shuffle(paths)
    return (paths,)


def gen(rng):
    return line(rng, rng.randint(1, 8))


def big():
    import random
    return [line(random.Random(1436), 100)]


run(__file__, method="destCity", gen=gen, edge=[([["A", "Z"]],), ([["ab", "a"], ["abc", "ab"]],)], big=big)
