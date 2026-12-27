import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.isSymmetric(tree(args[0]))


def mirror_vals(rng, n):
    half = rand_tree_vals(rng, n, 0, 3)
    left = tree(half)

    def flip(node):
        if node is None:
            return None
        return TreeNode(node.val, flip(node.right), flip(node.left))

    root = TreeNode(9, left, flip(tree(half)))
    return tree_vals(root)


def gen(rng):
    if rng.random() < 0.5:
        return (mirror_vals(rng, rng.randint(0, 5)),)
    return (rand_tree_vals(rng, rng.randint(1, 9), 0, 2),)


def big():
    import random
    return [(mirror_vals(random.Random(101), 499),)]


run(__file__, method="isSymmetric", gen=gen, edge=[([1],), ([1, 2, 3],)], big=big, call=call)
