import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.deleteKthNode(linked(args[0]), args[1]))


def gen(rng):
    n = rng.randint(1, 8)
    return ([rng.randint(0, 9) for _ in range(n)], rng.randint(1, n))


def big():
    return [(list(range(10 ** 5)), 10 ** 5)]


run(__file__, method="deleteKthNode", gen=gen, edge=[([7], 1), ([1, 2, 3], 3)], big=big, call=call)
