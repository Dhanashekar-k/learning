import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, n, calls):
    """Valid sequences only: reserve when a seat is free, unreserve a reserved seat."""
    out = [("SeatManager", [n])]
    taken = set()
    for _ in range(calls):
        if taken and (len(taken) == n or rng.random() < 0.4):
            s = rng.choice(sorted(taken))
            taken.discard(s)
            out.append(("unreserve", [s]))
        else:
            s = 1
            while s in taken:
                s += 1
            taken.add(s)
            out.append(("reserve", []))
    return out


def big_seq(n, calls):
    out = [("SeatManager", [n])] + [("reserve", [])] * n
    for i in range(calls - n):
        out.append(("unreserve", [n - (i // 2) % n]) if i % 2 == 0 else ("reserve", []))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 5), rng.randint(1, 14))


def big():
    return [big_seq(5 * 10 ** 4, 10 ** 5)]


run(__file__, cls="SeatManager", design=True, gen=gen, big=big)
