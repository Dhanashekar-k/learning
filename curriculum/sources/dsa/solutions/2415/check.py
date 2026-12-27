import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return tree_vals(sol.reverseOddLevels(tree(args[0])))


def gen(rng):
    d = rng.randint(0, 4)
    return ([rng.randint(0, 20) for _ in range((1 << (d + 1)) - 1)],)


EDGE = [([5],), ([7, 13, 11],), (list(range(31)),), ([0] * 15,)]


def big():
    import random
    r = random.Random(2415)
    return [([r.randint(0, 10 ** 5) for _ in range((1 << 14) - 1)],)]


run(__file__, method="reverseOddLevels", gen=gen, edge=EDGE, big=big, call=call)
