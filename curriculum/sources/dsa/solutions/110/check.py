import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.isBalanced(tree(args[0]))


def balanced_vals(rng, depth):
    """A random height-balanced tree of the given height, as a level-order list."""
    def build(h):
        if h == 0:
            return None
        node = TreeNode(rng.randint(0, 9))
        hl, hr = (h - 1, h - 1) if rng.random() < 0.5 else ((h - 1, h - 2) if rng.random() < 0.5 else (h - 2, h - 1))
        node.left, node.right = build(max(hl, 0)), build(max(hr, 0))
        return node
    return tree_vals(build(depth))


def gen(rng):
    if rng.random() < 0.5:
        return (balanced_vals(rng, rng.randint(0, 4)),)
    return (rand_tree_vals(rng, rng.randint(0, 10), 0, 9),)


EDGE = [([],), ([1],), ([1, 2],), ([1, None, 2, None, 3],), ([1, 2, 2, 3, None, None, 3, 4, None, None, 4],)]


def big():
    import random
    r = random.Random(110)
    return [(balanced_vals(r, 12),), (rand_tree_vals(r, 5000, 0, 9),), (chain_tree_vals(5000),)]


run(__file__, method="isBalanced", gen=gen, edge=EDGE, big=big, call=call)
