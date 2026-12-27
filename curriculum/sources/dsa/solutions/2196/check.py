import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return tree_vals(sol.createBinaryTree([list(d) for d in args[0]]))


def descriptions(rng, n, chain=False):
    labels = rng.sample(range(1, 10 ** 5 + 1), n)
    out, slots = [], [(labels[0], 1), (labels[0], 0)]
    for v in labels[1:]:
        if chain:
            p, side = out[-1][1] if out else labels[0], rng.randint(0, 1)
        else:
            p, side = slots.pop(rng.randrange(len(slots)))
            slots += [(v, 1), (v, 0)]
        out.append([p, v, side])
    rng.shuffle(out)
    return (out,)


def gen(rng):
    return descriptions(rng, rng.randint(2, 9))


def big():
    import random
    r = random.Random(2196)
    return [descriptions(r, 10 ** 4 + 1), descriptions(r, 10 ** 4 + 1, chain=True)]


run(__file__, method="createBinaryTree", gen=gen, edge=[([[5, 6, 0]],), ([[2, 1, 1], [3, 2, 1]],)], big=big, call=call)
