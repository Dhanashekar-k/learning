import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.pathSum(tree(args[0]), args[1])


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(0, 12), -2, 2), rng.randint(-3, 3))


EDGE = [([], 0), ([1], 1), ([0, 0, 0], 0), (chain_tree_vals(30, 0), 0), ([10 ** 9, 10 ** 9, -10 ** 9], 10 ** 9)]


def big():
    import random
    r = random.Random(437)
    return [(rand_tree_vals(r, 1000, -10 ** 9, 10 ** 9), 7), (chain_tree_vals(1000, 0), 0), (rand_tree_vals(r, 1000, -2, 2), 1)]


run(__file__, method="pathSum", gen=gen, edge=EDGE, big=big, call=call)
