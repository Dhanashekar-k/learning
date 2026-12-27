import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    a = list(args[0])
    assert sol.reverseArray(a) is None
    return a


def gen(rng):
    return ([rng.randint(0, 9) for _ in range(rng.randint(1, 10))],)


def big():
    return [(list(range(10 ** 5)),)]


run(__file__, method="reverseArray", gen=gen, edge=[([7],), ([1, 2],)], big=big, call=call)
