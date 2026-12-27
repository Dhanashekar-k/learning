import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, calls, hi, span):
    out = [("MyCalendar", [])]
    for _ in range(calls):
        s = rng.randint(0, hi)
        out.append(("book", [s, s + rng.randint(1, span)]))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 12), 20, 6)


def big():
    import random
    r = random.Random(729)
    return [seq(r, 1000, 10 ** 9 - 10 ** 6, 10 ** 6), [("MyCalendar", [])] + [("book", [2 * i, 2 * i + 1]) for i in range(1000)]]


run(__file__, cls="MyCalendar", design=True, gen=gen, big=big)
