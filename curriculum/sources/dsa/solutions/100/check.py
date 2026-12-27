import copy, os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.isSameTree(tree(args[0]), tree(args[1]))


def mutate(rng, vals):
    v = list(vals)
    if v and rng.random() < 0.5:
        i = rng.randrange(len(v))
        if v[i] is not None:
            v[i] = v[i] + rng.choice([-1, 1])
    elif rng.random() < 0.5 and v:
        v.append(rng.randint(0, 2))
    return v


def gen(rng):
    a = rand_tree_vals(rng, rng.randint(0, 7), 0, 2)
    r = rng.random()
    b = list(a) if r < 0.4 else mutate(rng, a) if r < 0.8 else rand_tree_vals(rng, rng.randint(0, 7), 0, 2)
    try:
        tree(b)
    except Exception:
        b = list(a)
    return (a, tree_vals(tree(b)))


EDGE = [([], []), ([1], []), ([], [1]), ([1, 2], [1, None, 2]), ([1, 2, 1], [1, 1, 2]), ([0], [0])]


def big():
    import random
    r = random.Random(100)
    a = rand_tree_vals(r, 100, -10 ** 4, 10 ** 4)
    return [(a, list(a)), (chain_tree_vals(100), chain_tree_vals(100))]


run(__file__, method="isSameTree", gen=gen, edge=EDGE, big=big, call=call)
