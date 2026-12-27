import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *

INF = 2147483647


def call(sol, args):
    rooms = args[0]
    if sol.wallsAndGates(rooms) is not None:
        raise AssertionError("wallsAndGates must return None")
    return rooms


def gen(rng):
    m, n = rng.randint(1, 5), rng.randint(1, 5)
    return ([[rng.choice([INF, INF, INF, -1, 0]) for _ in range(n)] for _ in range(m)],)


EDGE = [([[-1]],), ([[INF]],), ([[0]],), ([[0, -1, INF]],), ([[INF, INF], [INF, 0]],)]


def big():
    import random
    r = random.Random(286)
    one_gate = [[INF] * 250 for _ in range(250)]
    one_gate[0][0] = 0
    rnd = [[r.choice([INF] * 6 + [-1, -1, 0]) for _ in range(250)] for _ in range(250)]
    return [(one_gate,), (rnd,)]


run(__file__, method="wallsAndGates", gen=gen, edge=EDGE, big=big, call=call)
