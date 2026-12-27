import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import random as _r
from harness import *


def call(sol, args):
    return sol.isSubtree(tree(args[0]), tree(args[1]))


def subtree_vals(rng, vals):
    root = tree(vals)
    nodes, stack = [], [root]
    while stack:
        x = stack.pop()
        if x:
            nodes.append(x)
            stack += [x.left, x.right]
    return tree_vals(rng.choice(nodes))


def gen(rng):
    a = rand_tree_vals(rng, rng.randint(1, 12), 0, 2)
    r = rng.random()
    if r < 0.5:
        b = subtree_vals(rng, a)
        if rng.random() < 0.3:
            b = b + [rng.randint(0, 2)]
    else:
        b = rand_tree_vals(rng, rng.randint(1, 4), 0, 2)
    return (a, tree_vals(tree(b)))


EDGE = [([1], [1]), ([12], [2]), ([1, 2, 3], [1, 2]), ([1, 1], [1]), ([2, 1], [1, None, 1])]


def big():
    r = _r.Random(572)
    a = rand_tree_vals(r, 2000, 0, 1)
    return [(a, subtree_vals(r, a)), (chain_tree_vals(2000, 1), chain_tree_vals(1000, 1)), (chain_tree_vals(2000, 1), chain_tree_vals(999, 1) + [None, 2])]


run(__file__, method="isSubtree", gen=gen, edge=EDGE, big=big, call=call)
