import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.longestZigZag(tree(args[0]))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(1, 14), 1, 9),)


def zigzag_vals(n):
    root = cur = TreeNode(1)
    for k in range(n - 1):
        child = TreeNode(1)
        if k % 2 == 0:
            cur.left = child
        else:
            cur.right = child
        cur = child
    return tree_vals(root)


def big():
    import random
    r = random.Random(1372)
    return [(rand_tree_vals(r, 5 * 10 ** 4, 1, 100),), (chain_tree_vals(5 * 10 ** 4),), (zigzag_vals(5 * 10 ** 4),)]


EDGE = [([1],), ([1, 2],), ([1, None, 2, None, 3],), (zigzag_vals(9),)]

run(__file__, method="longestZigZag", gen=gen, edge=EDGE, big=big, call=call, limit=2.0)
