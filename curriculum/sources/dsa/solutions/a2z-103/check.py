import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.succPredBST(tree(args[0]), args[1])


def gen(rng):
    return (rand_bst_vals(rng, rng.randint(1, 10), 0, 30), rng.randint(-2, 32))


def big():
    import random
    r = random.Random(285)
    return [(rand_bst_vals(r, 10 ** 5, 0, 10 ** 6), 500001)]


run(__file__, method="succPredBST", gen=gen, edge=[([50, 30, 70], 30), ([50, 30, 70], 70)], big=big, call=call)
