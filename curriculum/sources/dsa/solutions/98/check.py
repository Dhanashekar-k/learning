import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.isValidBST(tree(args[0]))


def gen(rng):
    r = rng.random()
    n = rng.randint(1, 10)
    if r < 0.4:
        return (rand_bst_vals(rng, n, -10, 10),)
    if r < 0.8:
        v = rand_bst_vals(rng, n, -10, 10)
        idx = [i for i, x in enumerate(v) if x is not None]
        i = rng.choice(idx)
        v[i] += rng.choice([-3, -1, 1, 3])
        return (v,)
    return (rand_tree_vals(rng, n, -3, 3),)


EDGE = [([1],), ([1, 1],), ([1, None, 1],), ([2147483647],), ([-2147483648, None, 2147483647],), ([5, 4, 6, None, None, 3, 7],)]


def big():
    import random
    r = random.Random(98)
    good = rand_bst_vals(r, 10 ** 4, -2 ** 31, 2 ** 31 - 1)
    chain = list(range(10 ** 4))
    root = cur = TreeNode(0)
    for v in chain[1:]:
        cur.right = TreeNode(v)
        cur = cur.right
    return [(good,), (tree_vals(root),)]


run(__file__, method="isValidBST", gen=gen, edge=EDGE, big=big, call=call)
