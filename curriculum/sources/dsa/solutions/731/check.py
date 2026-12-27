import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, calls, hi, span):
    out = [("MyCalendarTwo", [])]
    for _ in range(calls):
        s = rng.randint(0, hi)
        out.append(("book", [s, s + rng.randint(1, span)]))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 12), 15, 6)


def big():
    import random
    r = random.Random(731)
    return [seq(r, 1000, 10 ** 9 - 10 ** 7, 10 ** 7), seq(r, 1000, 10 ** 6, 10 ** 3)]


run(__file__, cls="MyCalendarTwo", design=True, gen=gen, big=big, limit=2.0)
