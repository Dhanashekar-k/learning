import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return tree_vals(sol.invertTree(tree(args[0])))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(0, 10), 0, 9),)


EDGE = [([],), ([1],), ([1, 2],), ([1, None, 2],), (chain_tree_vals(20),)]


def big():
    import random
    r = random.Random(226)
    return [(rand_tree_vals(r, 100, -100, 100),), (chain_tree_vals(100),)]


run(__file__, method="invertTree", gen=gen, edge=EDGE, big=big, call=call)
