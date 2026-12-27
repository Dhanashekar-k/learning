import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    board = args[0]
    out = sol.solve(board)
    if out is not None:
        raise AssertionError("solve must return None and change the board in place")
    return board


def gen(rng):
    m, n = rng.randint(1, 6), rng.randint(1, 6)
    p = rng.random()
    return ([["O" if rng.random() < p else "X" for _ in range(n)] for _ in range(m)],)


EDGE = [([["X"]],), ([["O"]],), ([["O", "O"], ["O", "O"]],), ([["X", "X", "X"], ["X", "O", "X"], ["X", "X", "X"]],)]


def big():
    import random
    r = random.Random(130)
    rnd = [["O" if r.random() < 0.55 else "X" for _ in range(200)] for _ in range(200)]
    allo = [["O"] * 200 for _ in range(200)]
    framed = [["X" if i in (0, 199) or j in (0, 199) else "O" for j in range(200)] for i in range(200)]
    return [(rnd,), (allo,), (framed,)]


run(__file__, method="solve", gen=gen, edge=EDGE, big=big, call=call)
