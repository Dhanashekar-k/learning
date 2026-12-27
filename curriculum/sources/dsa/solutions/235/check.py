import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def find(root, val):
    node = root
    while node and node.val != val:
        node = node.left if val < node.val else node.right
    if node is None:
        raise AssertionError(f"value {val} not in tree")
    return node


def call(sol, args):
    root = tree(args[0])
    return sol.lowestCommonAncestor(root, find(root, args[1]), find(root, args[2])).val


def gen(rng):
    n = rng.randint(2, 12)
    vals = rand_bst_vals(rng, n, 0, 30)
    present = [v for v in vals if v is not None]
    p, q = rng.sample(present, 2)
    return (vals, p, q)


def chain(n):
    root = cur = TreeNode(0)
    for v in range(1, n):
        cur.right = TreeNode(v)
        cur = cur.right
    return tree_vals(root)


EDGE = [([2, 1], 2, 1), ([2, 1], 1, 2), ([1, None, 2], 2, 1), (chain(40), 39, 38), ([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 5, 0)]


def big():
    import random
    r = random.Random(235)
    t = rand_bst_vals(r, 10 ** 5, 0, 10 ** 6)
    present = [v for v in t if v is not None]
    return [(t, present[-1], present[-2]), (t, present[1], present[2]), (chain(15000), 14999, 14998)]


run(__file__, method="lowestCommonAncestor", gen=gen, edge=EDGE, big=big, call=call)
