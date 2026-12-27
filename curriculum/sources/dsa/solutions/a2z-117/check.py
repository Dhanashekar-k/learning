import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.countNodes(tree(list(range(1, args[0] + 1))))


def gen(rng):
    return (rng.randint(0, 40),)


def big():
    return [(5 * 10 ** 4,), (2 ** 15 - 1,)]


run(__file__, method="countNodes", gen=gen, edge=[(0,), (1,), (7,)], big=big, call=call, from_loop=lambda kw: (len(kw["root"]),))
