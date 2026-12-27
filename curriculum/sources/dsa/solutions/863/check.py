import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def find(root, val):
    stack = [root]
    while stack:
        x = stack.pop()
        if x:
            if x.val == val:
                return x
            stack += [x.left, x.right]
    raise AssertionError("target value not in tree")


def call(sol, args):
    root = tree(args[0])
    return sorted(sol.distanceK(root, find(root, args[1]), args[2]))


def unique_tree(rng, n):
    root = tree(rand_tree_vals(rng, n, 0, 0))
    labels = rng.sample(range(0, 501), n)
    stack, i = [root], 0
    while stack:
        x = stack.pop()
        if x:
            x.val = labels[i]
            i += 1
            stack += [x.left, x.right]
    return tree_vals(root), labels


def gen(rng):
    vals, labels = unique_tree(rng, rng.randint(1, 12))
    return (vals, rng.choice(labels), rng.randint(0, 6))


EDGE = [([1], 1, 0), ([1], 1, 3), ([0, 1, 2], 1, 2), ([0, 1, 2], 0, 1000)]


def big():
    import random
    r = random.Random(863)
    vals, labels = unique_tree(r, 500)
    return [(vals, labels[0], 3), (vals, labels[-1], 10), (vals, labels[100], 0)]


run(__file__, method="distanceK", gen=gen, edge=EDGE, big=big, call=call, norm=sorted)
