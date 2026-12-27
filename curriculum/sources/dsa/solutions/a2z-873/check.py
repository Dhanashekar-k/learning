import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


SOLVED = [list("534678912"), list("672195348"), list("198342567"), list("859761423"), list("426853791"),
          list("713924856"), list("961537284"), list("287419635"), list("345286179")]


def valid(args, out, ref):
    given = args[0]
    for r in range(9):
        for c in range(9):
            if given[r][c] != "." and out[r][c] != given[r][c]:
                return False
    groups = [out[r] for r in range(9)] + [[out[r][c] for r in range(9)] for c in range(9)]
    groups += [[out[br + i][bc + j] for i in range(3) for j in range(3)] for br in (0, 3, 6) for bc in (0, 3, 6)]
    return all(sorted(g) == list("123456789") for g in groups)


def call(sol, args):
    b = [row[:] for row in args[0]]
    assert sol.solveSudoku(b) is None
    return b


def puzzle(rng, holes):
    perm = rng.sample("123456789", 9)
    m = dict(zip("123456789", perm))
    b = [[m[x] for x in row] for row in SOLVED]
    cells = rng.sample(range(81), holes)
    for k in cells:
        b[k // 9][k % 9] = "."
    return (b,)


def gen(rng):
    return puzzle(rng, rng.randint(1, 12))


def big():
    import random
    return [puzzle(random.Random(37), 45)]


run(__file__, method="solveSudoku", gen=gen, edge=[], big=big, call=call, validate=valid, n=300, limit=4.0)
