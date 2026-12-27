import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.hasPathSum(tree(args[0]), args[1])


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(0, 9), -3, 3), rng.randint(-6, 6))


EDGE = [([], 0), ([1], 1), ([1, 2], 1), ([1, 2], 3), ([-2, None, -3], -5), ([0, 0], 0)]


def big():
    import random
    r = random.Random(112)
    return [(rand_tree_vals(r, 5000, -1000, 1000), 1000), (chain_tree_vals(5000), 5000), (chain_tree_vals(5000), 4999)]


run(__file__, method="hasPathSum", gen=gen, edge=EDGE, big=big, call=call)
