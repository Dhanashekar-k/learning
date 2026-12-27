import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.largestBST(tree(args[0]))


def gen(rng):
    if rng.random() < 0.5:
        return (rand_bst_vals(rng, rng.randint(1, 10), 0, 20),)
    return (rand_tree_vals(rng, rng.randint(1, 10), 0, 9),)


def big():
    import random
    r = random.Random(98)
    return [(rand_bst_vals(r, 10 ** 5, 0, 10 ** 6),), (rand_tree_vals(r, 10 ** 5, 0, 100),)]


run(__file__, method="largestBST", gen=gen, edge=[([1],), ([5, 5, 5],)], big=big, call=call, limit=3.0)
