import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.kthSmallest(tree(args[0]), args[1])


def gen(rng):
    n = rng.randint(1, 12)
    return (rand_bst_vals(rng, n, 0, 30), rng.randint(1, n))


def chain(n):
    root = cur = TreeNode(n - 1)
    for v in range(n - 2, -1, -1):
        cur.left = TreeNode(v)
        cur = cur.left
    return tree_vals(root)


EDGE = [([1], 1), ([2, 1, 3], 3), ([2, 1, 3], 1), (chain(30), 30), (chain(30), 1)]


def big():
    import random
    r = random.Random(230)
    t = rand_bst_vals(r, 10 ** 4, 0, 10 ** 4)
    return [(t, 1), (t, 10 ** 4), (t, 5000), (chain(10 ** 4), 10 ** 4)]


run(__file__, method="kthSmallest", gen=gen, edge=EDGE, big=big, call=call)
