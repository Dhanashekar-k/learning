import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.oddEvenList(linked(args[0])))


def gen(rng):
    return ([rng.randint(0, 9) for _ in range(rng.randint(0, 9))],)


def big():
    return [(list(range(10 ** 4)),)]


run(__file__, method="oddEvenList", gen=gen, edge=[([],), ([1, 2],)], big=big, call=call)
