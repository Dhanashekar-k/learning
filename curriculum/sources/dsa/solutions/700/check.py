import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return tree_vals(sol.searchBST(tree(args[0]), args[1]))


def gen(rng):
    return (rand_bst_vals(rng, rng.randint(1, 10), 0, 20), rng.randint(0, 20))


def right_chain(n):
    root = cur = TreeNode(1)
    for v in range(2, n + 1):
        cur.right = TreeNode(v)
        cur = cur.right
    return tree_vals(root)


def big():
    import random
    r = random.Random(700)
    return [(right_chain(5000), 5000), (rand_bst_vals(r, 5000, 0, 10 ** 6), 10 ** 6 + 1)]


run(__file__, method="searchBST", gen=gen, edge=[([1, None, 2], 2), ([4, 2, 7, 1, 3], 5)], big=big, call=call)
