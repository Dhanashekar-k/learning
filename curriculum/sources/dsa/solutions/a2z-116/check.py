import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.boundaryOfBinaryTree(tree(args[0]))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(1, 12), 0, 9),)


def big():
    import random
    r = random.Random(545)
    return [(rand_tree_vals(r, 10 ** 4, 0, 100),)]


run(__file__, method="boundaryOfBinaryTree", gen=gen, edge=[([1],), ([1, 2],), ([1, None, 2],)], big=big, call=call)
