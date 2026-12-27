import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.maxDepth(tree(args[0]))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(0, 12), -5, 5),)


EDGE = [([],), ([1],), ([1, None, 2],), (chain_tree_vals(50),), ([1, 2, 3, 4, 5, 6, 7],)]


def big():
    import random
    r = random.Random(104)
    return [(rand_tree_vals(r, 10 ** 4, -100, 100),), (chain_tree_vals(10 ** 4),)]


run(__file__, method="maxDepth", gen=gen, edge=EDGE, big=big, call=call)
