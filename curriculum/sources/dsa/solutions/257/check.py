import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.binaryTreePaths(tree(args[0]))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(1, 10), -9, 9),)


def big():
    import random
    r = random.Random(257)
    return [(rand_tree_vals(r, 100, -100, 100),)]


run(__file__, method="binaryTreePaths", gen=gen, edge=[([1],), ([-1, -2],)], big=big, call=call, norm=sorted)
