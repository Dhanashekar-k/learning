import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return tree_vals(sol.bstToGst(tree(args[0])))


def gen(rng):
    return (rand_bst_vals(rng, rng.randint(1, 12), 0, 100),)


EDGE = [([1],), ([0, None, 1],), ([100, 0],), ([3, 2, None, 1],)]


def big():
    import random
    r = random.Random(1038)
    root = cur = TreeNode(0)
    for v in range(1, 100):
        cur.right = TreeNode(v)
        cur = cur.right
    return [(rand_bst_vals(r, 100, 0, 100),), (tree_vals(root),)]


run(__file__, method="bstToGst", gen=gen, edge=EDGE, big=big, call=call)
