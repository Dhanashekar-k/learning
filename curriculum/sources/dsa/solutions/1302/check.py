import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.deepestLeavesSum(tree(args[0]))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(1, 14), 1, 9),)


EDGE = [([1],), ([1, 2, 3],), (chain_tree_vals(40, 7),), ([1, 2, 3, 4, 5, 6, 7],)]


def big():
    import random
    r = random.Random(1302)
    return [(rand_tree_vals(r, 10 ** 4, 1, 100),), (chain_tree_vals(10 ** 4, 100),)]


run(__file__, method="deepestLeavesSum", gen=gen, edge=EDGE, big=big, call=call)
