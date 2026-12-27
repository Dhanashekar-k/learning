import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.amountOfTime(tree(args[0]), args[1])


def unique_tree(rng, n):
    root = tree(rand_tree_vals(rng, n, 0, 0))
    labels = rng.sample(range(1, 10 ** 5 + 1), n)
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
    return (vals, rng.choice(labels))


def chain(n):
    root = cur = TreeNode(1)
    for v in range(2, n + 1):
        cur.left = TreeNode(v)
        cur = cur.left
    return tree_vals(root)


EDGE = [([1], 1), ([1, 2, 3], 1), ([1, 2, 3], 3), (chain(30), 30), (chain(30), 15)]


def big():
    import random
    r = random.Random(2385)
    vals, labels = unique_tree(r, 10 ** 5)
    return [(vals, labels[0]), (vals, labels[-1]), (chain(20000), 20000), (chain(20000), 10000)]


run(__file__, method="amountOfTime", gen=gen, edge=EDGE, big=big, call=call)
