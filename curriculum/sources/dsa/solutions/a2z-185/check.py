import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.isSumProperty(tree(args[0]))


def sum_tree(rng, n):
    vals = rand_tree_vals(rng, n, 0, 5)
    root = tree(vals)

    def fix(x):
        if x is None:
            return 0
        if x.left or x.right:
            x.val = fix(x.left) + fix(x.right)
        return x.val

    fix(root)
    out = tree_vals(root)
    if rng.random() < 0.4:
        idx = [i for i, v in enumerate(out) if v is not None]
        out[rng.choice(idx)] += 1
    return out


def gen(rng):
    return (sum_tree(rng, rng.randint(1, 10)),)


def big():
    import random
    return [(sum_tree(random.Random(185), 10 ** 4),)]


run(__file__, method="isSumProperty", gen=gen, edge=[([7],), ([5, 5],)], big=big, call=call)
