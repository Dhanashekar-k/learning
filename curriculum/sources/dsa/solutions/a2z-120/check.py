import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def distinct_tree(rng, n, lo=1, hi=10 ** 5):
    shape = rand_tree_vals(rng, n, 0, 0)
    labels = iter(rng.sample(range(lo, hi + 1), n))
    return [None if v is None else next(labels) for v in shape]


def call(sol, args):
    return sol.timeToBurnTree(tree(args[0]), args[1])


def gen(rng):
    vals = distinct_tree(rng, rng.randint(1, 10), 1, 50)
    return (vals, rng.choice([v for v in vals if v is not None]))


def big():
    import random
    r = random.Random(120)
    vals = distinct_tree(r, 10 ** 5)
    return [(vals, vals[0])]


run(__file__, method="timeToBurnTree", gen=gen, edge=[([7], 7), ([1, 2, None, 3, None, 4], 4)], big=big, call=call, limit=3.0)
