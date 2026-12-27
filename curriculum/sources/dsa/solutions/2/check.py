import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.addTwoNumbers(linked(args[0]), linked(args[1])))


def number(rng):
    n = rng.randint(1, 6)
    d = [rng.choice([9, rng.randint(0, 9)]) for _ in range(n)]
    if n > 1 and d[-1] == 0:
        d[-1] = rng.randint(1, 9)
    return d


def gen(rng):
    return (number(rng), number(rng))


EDGE = [([0], [0]), ([5], [5]), ([9] * 7, [9] * 4), ([1, 8], [0]), ([0], [9, 9]), ([9] * 100, [1])]


def big():
    return [([9] * 100, [9] * 100), ([1] * 100, [8] * 100)]


run(__file__, method="addTwoNumbers", gen=gen, edge=EDGE, big=big, call=call)
