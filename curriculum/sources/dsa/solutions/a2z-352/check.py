import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.deleteHead(linked(args[0])))


def gen(rng):
    return ([rng.randint(0, 9) for _ in range(rng.randint(0, 8))],)


def big():
    return [(list(range(10 ** 5)),)]


run(__file__, method="deleteHead", gen=gen, edge=[([],), ([9],)], big=big, call=call)
