import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.deleteMiddle(linked(args[0])))


def gen(rng):
    return ([rng.randint(1, 9) for _ in range(rng.randint(1, 10))],)


EDGE = [([1],), ([2, 1],), ([5, 6, 7],), ([1, 2, 3, 4],)]


def big():
    return [(list(range(10 ** 5)),), (list(range(10 ** 5 - 1)),)]


run(__file__, method="deleteMiddle", gen=gen, edge=EDGE, big=big, call=call)
