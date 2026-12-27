import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.minCameraCover(tree(args[0]))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(1, 10), 0, 0),)


def big():
    import random
    r = random.Random(968)
    return [(rand_tree_vals(r, 1000, 0, 0),), (chain_tree_vals(1000, 0),)]


run(__file__, method="minCameraCover", gen=gen, edge=[([0],), ([0, 0],), ([0, 0, 0],), ([0, None, 0, None, 0],)], big=big, call=call)
