import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    vals, s, d = args
    return sol.getDirections(tree(vals), s, d)


def labelled(rng, n):
    vals = rand_tree_vals(rng, n, 0, 0)
    labels = list(range(1, n + 1))
    rng.shuffle(labels)
    it = iter(labels)
    return [None if v is None else next(it) for v in vals]


def gen(rng):
    n = rng.randint(2, 12)
    s, d = rng.sample(range(1, n + 1), 2)
    return (labelled(rng, n), s, d)


def chain_labels(n):
    vals = chain_tree_vals(n)
    k = iter(range(1, n + 1))
    return [None if v is None else next(k) for v in vals]


def big():
    import random
    r = random.Random(2096)
    n = 10 ** 5
    return [(labelled(r, n), 1, n), (chain_labels(n), n, 1), (chain_labels(n), 1, n)]


run(__file__, method="getDirections", gen=gen, edge=[([2, 1], 2, 1), ([2, 1], 1, 2), ([1, 2, 3], 2, 3)], big=big, call=call, limit=2.0)
