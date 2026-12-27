import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return tree_vals(sol.removeLeafNodes(tree(args[0]), args[1]))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(1, 12), 1, 3), rng.randint(1, 3))


EDGE = [([1], 1), ([1], 2), ([1, 1, 1], 1), (chain_tree_vals(30, 2), 2), ([2, 1, 2], 2)]


def big():
    import random
    r = random.Random(1325)
    return [(rand_tree_vals(r, 3000, 1, 2), 2), (chain_tree_vals(3000, 5), 5), (rand_tree_vals(r, 3000, 1, 1000), 7)]


run(__file__, method="removeLeafNodes", gen=gen, edge=EDGE, big=big, call=call)
