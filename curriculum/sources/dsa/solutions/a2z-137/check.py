import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.preorderTraversal(tree(args[0]))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(0, 12), -9, 9),)


def big():
    import random
    r = random.Random(144)
    return [(rand_tree_vals(r, 100, -100, 100),), (chain_tree_vals(100, 5),)]


run(__file__, method="preorderTraversal", gen=gen, edge=[([],), ([1],)], big=big, call=call)
