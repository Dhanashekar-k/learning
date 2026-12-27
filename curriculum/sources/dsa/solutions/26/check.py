import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    a = list(args[0])
    k = sol.removeDuplicates(a)
    return k, a[:k]


def gen(rng):
    return (sorted(rng.randint(-3, 3) for _ in range(rng.randint(1, 10))),)


def big():
    import random
    r = random.Random(26)
    return [(sorted(r.randint(-100, 100) for _ in range(3 * 10 ** 4)),)]


run(__file__, method="removeDuplicates", gen=gen, edge=[([7],), ([2, 2, 2],)], big=big, call=call,
    validate=lambda args, out, ref: out[0] == (ref if isinstance(ref, int) else ref[0]) and out[1] == sorted(set(args[0])))
