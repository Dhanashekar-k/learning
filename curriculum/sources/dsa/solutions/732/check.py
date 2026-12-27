import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, calls, tmax):
    out = [("MyCalendarThree", [])]
    for _ in range(calls):
        a = rng.randint(0, tmax - 1)
        out.append(("book", [a, rng.randint(a + 1, tmax)]))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 10), 20)


def big():
    import random
    return [seq(random.Random(732), 400, 10 ** 9)]


run(__file__, cls="MyCalendarThree", design=True, gen=gen, big=big)
