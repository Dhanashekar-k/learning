import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.isEvenOddTree(tree(args[0]))


def valid_tree(rng, n):
    """Random shape, values assigned level by level to satisfy the rule, then sometimes broken."""
    vals = rand_tree_vals(rng, n, 1, 1)
    root = tree(vals)
    level, q = 0, [root]
    while q:
        k = len(q)
        if level % 2 == 0:
            seq = sorted(rng.sample(range(1, 10 ** 6, 2), k))
        else:
            seq = sorted(rng.sample(range(2, 10 ** 6, 2), k), reverse=True)
        nxt = []
        for node, v in zip(q, seq):
            node.val = v
            nxt += [c for c in (node.left, node.right) if c]
        q, level = nxt, level + 1
    out = tree_vals(root)
    if rng.random() < 0.4:
        idx = [i for i, v in enumerate(out) if v is not None]
        out[rng.choice(idx)] = rng.randint(1, 60)
    return out


def gen(rng):
    return (valid_tree(rng, rng.randint(1, 12)),)


def big():
    import random
    r = random.Random(1609)
    return [(valid_tree(r, 10 ** 5),), (chain_tree_vals(10 ** 5, 1),)]


run(__file__, method="isEvenOddTree", gen=gen, edge=[([1],), ([2],), ([1, 10, 4],), ([1, 4, 10],)], big=big, call=call)
