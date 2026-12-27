import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def distinct_tree(rng, n, lo=-3000, hi=3000):
    shape = rand_tree_vals(rng, n, 0, 0)
    labels = iter(rng.sample(range(lo, hi + 1), n))
    return [None if v is None else next(labels) for v in shape]

sys.setrecursionlimit(20000)


def traversals(vals):
    root = tree(vals)
    ino, post = [], []

    def go(n):
        if n:
            go(n.left)
            ino.append(n.val)
            go(n.right)
            post.append(n.val)

    go(root)
    return ino, post


def call(sol, args):
    return tree_vals(sol.buildTree(list(args[0]), list(args[1])))


def gen(rng):
    return traversals(distinct_tree(rng, rng.randint(1, 10)))


def big():
    import random
    return [traversals(distinct_tree(random.Random(106), 3000))]


run(__file__, method="buildTree", gen=gen, edge=[([-1], [-1]), ([3, 2, 1], [3, 2, 1])], big=big, call=call)
