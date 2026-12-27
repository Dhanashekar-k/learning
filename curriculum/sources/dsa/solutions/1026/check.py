import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.maxAncestorDiff(tree(args[0]))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(2, 12), 0, 20),)


EDGE = [([1, 2],), ([5, 5],), ([0, None, 100000],), ([5, 0, 10],), (chain_tree_vals(30, 3),)]


def big():
    import random
    r = random.Random(1026)
    return [(rand_tree_vals(r, 5000, 0, 10 ** 5),), (chain_tree_vals(5000, 9),)]


run(__file__, method="maxAncestorDiff", gen=gen, edge=EDGE, big=big, call=call)
