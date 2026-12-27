import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    data = sol.serialize(tree(args[0]))
    if not isinstance(data, str):
        raise AssertionError("serialize must return a string")
    return tree_vals(sol.deserialize(data))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(0, 12), -1000, 1000),)


EDGE = [([],), ([0],), ([-1000, None, 1000],), (chain_tree_vals(50, -7),), ([1, 2, 3, 4, 5, 6, 7],)]


def big():
    import random
    r = random.Random(297)
    return [(rand_tree_vals(r, 10 ** 4, -1000, 1000),), (chain_tree_vals(10 ** 4, -1000),)]


run(__file__, cls="Codec", method="serialize", gen=gen, edge=EDGE, big=big, call=call)
