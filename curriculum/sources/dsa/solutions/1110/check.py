import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    vals, dele = args
    return sorted((tree_vals(r) for r in sol.delNodes(tree(vals), list(dele))), key=repr)


def distinct_tree(rng, n):
    vals = rand_tree_vals(rng, n, 0, 0)
    labels = rng.sample(range(1, 1001), n)
    it = iter(labels)
    return [None if v is None else next(it) for v in vals]


def gen(rng):
    vals = distinct_tree(rng, rng.randint(1, 10))
    present = [v for v in vals if v is not None]
    return (vals, rng.sample(present, rng.randint(1, len(present))))


def big():
    import random
    r = random.Random(1110)
    vals = distinct_tree(r, 1000)
    present = [v for v in vals if v is not None]
    return [(vals, r.sample(present, 500)), (vals, present)]


def norm_loop(x):
    return sorted(x, key=repr)


run(__file__, method="delNodes", gen=gen, edge=[([1], [1]), ([1, 2, 3], [1]), ([1, 2, None, 3], [2])], big=big, call=call, norm=norm_loop)
