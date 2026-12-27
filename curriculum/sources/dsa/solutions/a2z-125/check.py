import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.verticalTraversal(tree(args[0]))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(1, 12), 0, 9),)


def big():
    import random
    r = random.Random(987)
    return [(rand_tree_vals(r, 1000, 0, 1000),)]


run(__file__, method="verticalTraversal", gen=gen, edge=[([1],), ([1, 2, 3, 4, 6, 5, 7],)], big=big, call=call)
