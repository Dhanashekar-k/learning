import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.rotateRight(linked(args[0]), args[1]))


def gen(rng):
    return ([rng.randint(0, 9) for _ in range(rng.randint(0, 7))], rng.randint(0, 20))


def big():
    return [(list(range(500)), 2 * 10 ** 9), (list(range(500)), 499)]


run(__file__, method="rotateRight", gen=gen, edge=[([], 3), ([1, 2], 2), ([1], 5)], big=big, call=call)
