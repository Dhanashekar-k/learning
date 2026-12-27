import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.treeTraversal(tree(args[0]))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(1, 10), 0, 9),)


def big():
    import random
    r = random.Random(136)
    return [(rand_tree_vals(r, 10 ** 5, 0, 100),)]


run(__file__, method="treeTraversal", gen=gen, edge=[([1],), ([1, None, 2],)], big=big, call=call, limit=3.0)
