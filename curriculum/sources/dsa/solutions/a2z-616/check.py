import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.sortList(linked(args[0])))


def gen(rng):
    return ([rng.randint(-5, 5) for _ in range(rng.randint(0, 9))],)


def big():
    import random
    r = random.Random(148)
    return [([r.randint(-10 ** 5, 10 ** 5) for _ in range(5 * 10 ** 4)],)]


run(__file__, method="sortList", gen=gen, edge=[([],), ([2, 1, 2, 1],)], big=big, call=call)
