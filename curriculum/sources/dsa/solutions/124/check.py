import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.maxPathSum(tree(args[0]))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(1, 12), -5, 5),)


EDGE = [([-3],), ([2, -1],), ([-1, -2, -3],), ([0],), (chain_tree_vals(40, -2),), (chain_tree_vals(40, 3),)]


def big():
    import random
    r = random.Random(124)
    return [(rand_tree_vals(r, 3 * 10 ** 4, -1000, 1000),), (chain_tree_vals(15000, 1000),), (rand_tree_vals(r, 3 * 10 ** 4, -1000, -1),)]


run(__file__, method="maxPathSum", gen=gen, edge=EDGE, big=big, call=call)
