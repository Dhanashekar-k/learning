import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return tree_vals(sol.trimBST(tree(args[0]), args[1], args[2]))


def gen(rng):
    lo = rng.randint(0, 20)
    return (rand_bst_vals(rng, rng.randint(1, 12), 0, 20), lo, rng.randint(lo, 20))


def chain(n):
    root = cur = TreeNode(0)
    for v in range(1, n):
        cur.right = TreeNode(v)
        cur = cur.right
    return tree_vals(root)


EDGE = [([1], 1, 1), ([2, 1, 3], 4, 5), ([1, None, 2], 2, 4), (chain(30), 10, 20), ([5, 3, 8, 1, 4, 6, 9], 0, 10)]


def big():
    import random
    r = random.Random(669)
    t = rand_bst_vals(r, 10 ** 4, 0, 10 ** 4)
    return [(t, 2500, 7500), (t, 0, 10 ** 4), (chain(10 ** 4), 5000, 5001)]


run(__file__, method="trimBST", gen=gen, edge=EDGE, big=big, call=call)
