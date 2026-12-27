import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.deleteNodeWithValueX(linked(args[0]), args[1]))


def gen(rng):
    return ([rng.randint(0, 4) for _ in range(rng.randint(0, 8))], rng.randint(0, 5))


def big():
    return [(list(range(10 ** 5)), 10 ** 5 - 1)]


run(__file__, method="deleteNodeWithValueX", gen=gen, edge=[([], 1), ([1, 2], 5)], big=big, call=call)
