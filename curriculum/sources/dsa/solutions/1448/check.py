import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.goodNodes(tree(args[0]))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(1, 12), -4, 4),)


EDGE = [([1],), ([-1, -2, -3],), ([3, 3, None, 3],), ([5, 4, 3, 2, 1],), (chain_tree_vals(30, 7),)]


def big():
    import random
    r = random.Random(1448)
    return [(rand_tree_vals(r, 10 ** 5, -10 ** 4, 10 ** 4),), (chain_tree_vals(15000, 3),)]


run(__file__, method="goodNodes", gen=gen, edge=EDGE, big=big, call=call)
