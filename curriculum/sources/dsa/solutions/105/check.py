import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return tree_vals(sol.buildTree(list(args[0]), list(args[1])))


def orders(root):
    pre, ino, stack, node = [], [], [], root
    s = [root]
    while s:
        x = s.pop()
        if x:
            pre.append(x.val)
            s += [x.right, x.left]
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        ino.append(node.val)
        node = node.right
    return pre, ino


def unique_tree(rng, n):
    root = tree(rand_tree_vals(rng, n, 0, 0))
    labels = rng.sample(range(-3000, 3001), n)
    stack, i = [root], 0
    while stack:
        x = stack.pop()
        if x:
            x.val = labels[i]
            i += 1
            stack += [x.left, x.right]
    return root


def gen(rng):
    return orders(unique_tree(rng, rng.randint(1, 12)))


def path(n, side):
    root = cur = TreeNode(0)
    for v in range(1, n):
        setattr(cur, side, TreeNode(v))
        cur = getattr(cur, side)
    return root


EDGE = [orders(path(1, "left")), orders(path(5, "left")), orders(path(5, "right")), ([1, 2, 3], [2, 1, 3])]


def big():
    import random
    r = random.Random(105)
    return [orders(unique_tree(r, 3000)), orders(path(3000, "left")), orders(path(3000, "right"))]


run(__file__, method="buildTree", gen=gen, edge=EDGE, big=big, call=call)
