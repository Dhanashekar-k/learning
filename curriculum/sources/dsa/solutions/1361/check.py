import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def valid_tree(rng, n):
    perm = list(range(n))
    rng.shuffle(perm)
    L, R = [-1] * n, [-1] * n
    slots = [(perm[0], 0), (perm[0], 1)]
    for v in perm[1:]:
        p, side = slots.pop(rng.randrange(len(slots)))
        (L if side == 0 else R)[p] = v
        slots += [(v, 0), (v, 1)]
    return L, R


def gen(rng):
    n = rng.randint(1, 7)
    L, R = valid_tree(rng, n)
    if rng.random() < 0.6:                       # corrupt one link
        arr = L if rng.random() < 0.5 else R
        arr[rng.randrange(n)] = rng.randint(-1, n - 1)
    return (n, L, R)


def big():
    import random
    r = random.Random(1361)
    n = 10 ** 4
    L, R = valid_tree(r, n)
    chain_L = list(range(1, n)) + [-1]
    return [(n, L, R), (n, chain_L, [-1] * n)]


run(__file__, method="validateBinaryTreeNodes", gen=gen, edge=[(1, [-1], [-1]), (2, [1, 0], [-1, -1]), (2, [1, -1], [1, -1])], big=big)
