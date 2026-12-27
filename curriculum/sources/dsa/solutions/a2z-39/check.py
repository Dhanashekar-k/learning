import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    a = list(args[0])
    assert sol.rotateLeft(a, args[1]) is None
    return a


def gen(rng):
    return ([rng.randint(0, 9) for _ in range(rng.randint(1, 9))], rng.randint(0, 20))


def big():
    return [(list(range(10 ** 5)), 10 ** 9), (list(range(10 ** 5)), 12345)]


run(__file__, method="rotateLeft", gen=gen, edge=[([5], 7), ([1, 2], 0), ([1, 2, 3], 3)], big=big, call=call)
