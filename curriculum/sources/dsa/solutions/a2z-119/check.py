import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.widthOfBinaryTree(tree(args[0]))


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(1, 10), 0, 9),)


def zigzag(n):
    root = cur = TreeNode(0)
    for i in range(1, n):
        nxt = TreeNode(i)
        if i % 2:
            cur.left = nxt
        else:
            cur.right = nxt
        cur = nxt
    return tree_vals(root)


def big():
    import random
    r = random.Random(662)
    return [(rand_tree_vals(r, 3000, 0, 100),), (zigzag(3000),)]


run(__file__, method="widthOfBinaryTree", gen=gen, edge=[([1],), ([1, 3, 2, 5],)], big=big, call=call)
