import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.diameterOfBinaryTree(tree(args[0]))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(1, 14), 0, 9),)


EDGE = [([1],), ([1, 2],), ([1, None, 2],), (chain_tree_vals(30),), ([1, 2, None, 3, 4, 5, None, None, 6],)]


def big():
    import random
    r = random.Random(543)
    return [(rand_tree_vals(r, 10 ** 4, -100, 100),), (chain_tree_vals(10 ** 4),)]


run(__file__, method="diameterOfBinaryTree", gen=gen, edge=EDGE, big=big, call=call)
