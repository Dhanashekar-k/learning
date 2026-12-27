import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    a = list(args[0])
    sol.selectionSort(a)
    return a


def gen(rng):
    return ([rng.randint(-5, 5) for _ in range(rng.randint(1, 10))],)


def big():
    import random
    r = random.Random(13)
    return [([r.randint(-10 ** 9, 10 ** 9) for _ in range(2000)],)]


run(__file__, method="selectionSort", gen=gen, edge=[([1],), ([2, 1],), ([3, 3, 3],), ([5, 4, 3, 2, 1],)], big=big, call=call, limit=3.0)
