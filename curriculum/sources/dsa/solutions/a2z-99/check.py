import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.findTarget(tree(args[0]), args[1])


def gen(rng):
    return (rand_bst_vals(rng, rng.randint(1, 10), -10, 10), rng.randint(-20, 20))


def big():
    import random
    r = random.Random(653)
    return [(rand_bst_vals(r, 10 ** 4, -10 ** 4, 10 ** 4), 3 * 10 ** 4)]


run(__file__, method="findTarget", gen=gen, edge=[([1], 2), ([2, 1, 3], 4)], big=big, call=call)
