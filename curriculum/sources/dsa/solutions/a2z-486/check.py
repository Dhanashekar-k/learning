import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    root = tree(args[0])
    assert sol.flatten(root) is None
    cur = root
    while cur:
        assert cur.left is None, "left pointer left set"
        cur = cur.right
    return tree_vals(root)


def gen(rng):
    return (rand_tree_vals(rng, rng.randint(0, 10), 0, 9),)


def big():
    import random
    r = random.Random(114)
    return [(rand_tree_vals(r, 2000, 0, 100),)]


run(__file__, method="flatten", gen=gen, edge=[([],), ([1, 2, None, 3],)], big=big, call=call)
