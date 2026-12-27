import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return [("StockSpanner", [])] + [("next", [rng.randint(1, 5)]) for _ in range(rng.randint(1, 12))]


EDGE = [[("StockSpanner", []), ("next", [100000])], [("StockSpanner", []), ("next", [1]), ("next", [1]), ("next", [100000])]]


def big():
    import random
    r = random.Random(241)
    n = 10 ** 4
    return [[("StockSpanner", [])] + [("next", [i + 1]) for i in range(n)],
            [("StockSpanner", [])] + [("next", [r.randint(1, 10 ** 5)]) for _ in range(n)],
            [("StockSpanner", [])] + [("next", [n - i]) for i in range(n - 1)] + [("next", [10 ** 5])]]


run(__file__, cls="StockSpanner", design=True, gen=gen, edge=EDGE, big=big)
