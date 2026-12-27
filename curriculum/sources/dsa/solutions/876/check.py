import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.middleNode(linked(args[0])))


def gen(rng):
    return ([rng.randint(1, 9) for _ in range(rng.randint(1, 9))],)


EDGE = [([1],), ([1, 2],), ([1, 2, 3],), ([100] * 100,)]


def big():
    return [(list(range(1, 101)),), (list(range(1, 100)),)]


run(__file__, method="middleNode", gen=gen, edge=EDGE, big=big, call=call)
