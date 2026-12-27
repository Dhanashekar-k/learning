import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.isPalindrome(linked(args[0]))


def gen(rng):
    h = [rng.randint(0, 2) for _ in range(rng.randint(0, 4))]
    if rng.random() < 0.5:
        return (h + [rng.randint(0, 2)] * rng.randint(0, 1) + h[::-1] or [1],)
    return ([rng.randint(0, 2) for _ in range(rng.randint(1, 8))],)


def big():
    import random
    r = random.Random(234)
    h = [r.randint(0, 9) for _ in range(50000)]
    return [(h + h[::-1],), (h + [5] + h,)]


run(__file__, method="isPalindrome", gen=gen, edge=[([7],), ([1, 2],)], big=big, call=call)
