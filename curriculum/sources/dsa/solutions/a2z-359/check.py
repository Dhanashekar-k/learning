import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.insertBeforeX(linked(args[0]), args[1], args[2]))


def gen(rng):
    return ([rng.randint(0, 4) for _ in range(rng.randint(0, 7))], rng.randint(0, 5), rng.randint(0, 9))


def big():
    return [(list(range(10 ** 5)), 10 ** 5 - 1, 7)]


run(__file__, method="insertBeforeX", gen=gen, edge=[([], 1, 2), ([1, 2], 5, 0)], big=big, call=call)
