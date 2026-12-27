import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.levelOrder(tree(args[0]))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(0, 14), 0, 9),)


EDGE = [([],), ([1],), ([1, 2, None, 3],), (chain_tree_vals(25),), ([1, 2, 3, 4, None, None, 5],)]


def big():
    import random
    r = random.Random(102)
    return [(rand_tree_vals(r, 2000, -1000, 1000),), (chain_tree_vals(2000),)]


run(__file__, method="levelOrder", gen=gen, edge=EDGE, big=big, call=call)
