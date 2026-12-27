import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.zigzagLevelOrder(tree(args[0]))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(0, 12), -9, 9),)


def big():
    import random
    r = random.Random(103)
    return [(rand_tree_vals(r, 2000, -100, 100),)]


run(__file__, method="zigzagLevelOrder", gen=gen, edge=[([],), ([1],)], big=big, call=call)
