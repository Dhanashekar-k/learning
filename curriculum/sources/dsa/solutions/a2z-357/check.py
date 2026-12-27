import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.insertAtKthPosition(linked(args[0]), args[1], args[2]))


def gen(rng):
    n = rng.randint(0, 7)
    return ([rng.randint(0, 9) for _ in range(n)], rng.randint(0, 9), rng.randint(1, n + 1))


def big():
    return [(list(range(10 ** 5)), 7, 10 ** 5 + 1)]


run(__file__, method="insertAtKthPosition", gen=gen, edge=[([], 5, 1), ([1, 2], 3, 3)], big=big, call=call)
