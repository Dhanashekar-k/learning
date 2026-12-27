import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


import random as _r


def call(sol, args):
    root = tree(args[0])
    assert sol.recoverTree(root) is None
    return tree_vals(root)


def swapped(rng, n):
    vals = rand_bst_vals(rng, n, 0, 10 * n)
    idx = [i for i, v in enumerate(vals) if v is not None]
    i, j = rng.sample(idx, 2)
    vals[i], vals[j] = vals[j], vals[i]
    return (vals,)


def gen(rng):
    return swapped(rng, rng.randint(2, 10))


def big():
    return [swapped(_r.Random(99), 1000)]


run(__file__, method="recoverTree", gen=gen, edge=[([1, 2],), ([2, 3, 1],)], big=big, call=call)
