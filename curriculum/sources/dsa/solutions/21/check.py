import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.mergeTwoLists(linked(args[0]), linked(args[1])))


def gen(rng):
    a = sorted(rng.randint(-4, 4) for _ in range(rng.randint(0, 6)))
    b = sorted(rng.randint(-4, 4) for _ in range(rng.randint(0, 6)))
    return (a, b)


EDGE = [([], []), ([], [0]), ([0], []), ([5], [1, 2, 3]), ([1, 1], [1]), ([-100], [100])]


def big():
    return [(list(range(0, 100, 2)), list(range(1, 100, 2))), ([-100] * 50, [100] * 50)]


run(__file__, method="mergeTwoLists", gen=gen, edge=EDGE, big=big, call=call)
