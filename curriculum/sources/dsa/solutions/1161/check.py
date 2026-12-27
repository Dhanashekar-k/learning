import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 12)
    return (rand_tree_vals(rng, n, -4, 4),)


EDGE = [([-1],), ([0],), ([1, 2, 3],), ([3, 1, 2],), ([-5, -1, -1],), ([1, None, 2, None, 3],),
        ([100000, -100000, -100000],), ([0, 0, 0, 0],)]


def big():
    import random
    r = random.Random(11)
    return [(chain_tree_vals(10 ** 4, -3),), (rand_tree_vals(r, 10 ** 4, -10 ** 5, 10 ** 5),),
            ([1] * (2 ** 13 - 1),)]


run(__file__, method="maxLevelSum", gen=gen, edge=EDGE, big=big, call=lambda s, a: s.maxLevelSum(tree(a[0])))
