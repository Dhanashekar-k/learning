import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.segregate(linked(args[0])))


def gen(rng):
    return ([rng.randint(0, 2) for _ in range(rng.randint(1, 10))],)


def big():
    import random
    r = random.Random(629)
    return [([r.randint(0, 2) for _ in range(10 ** 5)],)]


run(__file__, method="segregate", gen=gen, edge=[([1, 1],), ([2, 1, 0],)], big=big, call=call)
