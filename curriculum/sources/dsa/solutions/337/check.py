import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.rob(tree(args[0]))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(1, 14), 0, 9),)


def big():
    import random
    r = random.Random(337)
    return [(rand_tree_vals(r, 10 ** 4, 0, 10 ** 4),), (chain_tree_vals(10 ** 4, 7),)]


run(__file__, method="rob", gen=gen, edge=[([5],), ([1, 2],), ([4, 1, None, 2, None, 3],)], big=big, call=call)
