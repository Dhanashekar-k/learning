import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    root = tree(args[0])
    before = tree_vals(root)
    out = sol.preorderTraversal(root)
    assert tree_vals(root) == before, "tree modified"
    return out


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(0, 12), -9, 9),)


def big():
    import random
    r = random.Random(138)
    return [(rand_tree_vals(r, 10 ** 4, 0, 100),)]


run(__file__, method="preorderTraversal", gen=gen, edge=[([],), ([1, 2, None, 3],)], big=big, call=call)
