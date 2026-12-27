import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *

VALID = ["53..7....", "6..195...", ".98....6.", "8...6...3", "4..8.3..1", "7...2...6", ".6....28.", "...419..5", "....8..79"]


def board(rows):
    return [list(r) for r in rows]


def gen(rng):
    b = [["."] * 9 for _ in range(9)]
    for _ in range(rng.randint(0, 14)):
        b[rng.randrange(9)][rng.randrange(9)] = str(rng.randint(1, 9))
    if rng.random() < 0.3:                   # start from the valid board and maybe break it
        b = board(VALID)
        if rng.random() < 0.5:
            b[rng.randrange(9)][rng.randrange(9)] = str(rng.randint(1, 9))
    return (b,)


EDGE = [(board(VALID),), (board(["." * 9] * 9),), (board(["1........", ".1......."] + ["." * 9] * 7),),
        (board(["11......."] + ["." * 9] * 8),), (board(["1........"] + ["." * 9] * 7 + ["1........"]),)]


def big():
    solved = ["534678912", "672195348", "198342567", "859761423", "426853791", "713924856", "961537284", "287419635", "345286179"]
    return [(board(solved),), (board(VALID),)]


run(__file__, method="isValidSudoku", gen=gen, edge=EDGE, big=big,
    from_loop=lambda kw: (board(kw["rows"]),))
