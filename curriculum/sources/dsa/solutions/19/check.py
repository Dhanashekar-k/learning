import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.removeNthFromEnd(linked(args[0]), args[1]))


def gen(rng):
    L = rng.randint(1, 8)
    return ([rng.randint(0, 9) for _ in range(L)], rng.randint(1, L))


EDGE = [([1], 1), ([1, 2], 1), ([1, 2], 2), ([1, 2, 3], 3), ([5, 5, 5], 2)]


def big():
    return [(list(range(30)), 30), (list(range(30)), 1), (list(range(30)), 15)]


run(__file__, method="removeNthFromEnd", gen=gen, edge=EDGE, big=big, call=call)
