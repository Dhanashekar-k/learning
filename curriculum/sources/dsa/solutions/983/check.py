import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    days = sorted(rng.sample(range(1, 60), rng.randint(1, 8)))
    return (days, [rng.randint(1, 20) for _ in range(3)])


def big():
    return [(list(range(1, 366)), [2, 7, 15]), (list(range(1, 366, 3)), [5, 3, 50])]


run(__file__, method="mincostTickets", gen=gen, edge=[([1], [2, 7, 15]), ([1, 365], [3, 1, 1])], big=big)
