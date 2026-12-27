import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def find(root, val):
    stack = [root]
    while stack:
        node = stack.pop()
        if node is None:
            continue
        if node.val == val:
            return node
        stack += [node.left, node.right]
    raise AssertionError(f"value {val} not in tree")


def call(sol, args):
    root = tree(args[0])
    out = sol.lowestCommonAncestor(root, find(root, args[1]), find(root, args[2]))
    return out.val


def unique_tree(rng, n):
    """A random shape with the distinct values 0..n-1."""
    root = tree(rand_tree_vals(rng, n, 0, 0))
    labels = list(range(n))
    rng.shuffle(labels)
    stack, i = [root], 0
    while stack:
        node = stack.pop()
        if node:
            node.val = labels[i]
            i += 1
            stack += [node.left, node.right]
    return tree_vals(root)


def gen(rng):
    n = rng.randint(2, 12)
    p, q = rng.sample(range(n), 2)
    return (unique_tree(rng, n), p, q)


def chain_unique(n):
    root = cur = TreeNode(0)
    for i in range(1, n):
        cur.right = TreeNode(i)
        cur = cur.right
    return tree_vals(root)


EDGE = [([1, 2], 1, 2), ([1, 2], 2, 1), ([1, None, 2], 2, 1), (chain_unique(40), 39, 20), ([0, 1, 2, 3, 4, 5, 6], 3, 6)]


def big():
    import random
    r = random.Random(236)
    t = unique_tree(r, 10 ** 5)
    return [(t, 12345, 67890), (t, 1, 2), (chain_unique(15000), 14999, 14998)]


run(__file__, method="lowestCommonAncestor", gen=gen, edge=EDGE, big=big, call=call)
