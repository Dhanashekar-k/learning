import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.floorCeilOfBST(tree(args[0]), args[1])


def gen(rng):
    return (rand_bst_vals(rng, rng.randint(1, 10), 0, 30), rng.randint(-2, 32))


def big():
    import random
    r = random.Random(107)
    return [(rand_bst_vals(r, 10 ** 5, 0, 10 ** 6), 500000)]


run(__file__, method="floorCeilOfBST", gen=gen, edge=[([8, 4, 12], 1), ([8, 4, 12], 20)], big=big, call=call)
