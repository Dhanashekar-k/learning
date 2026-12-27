import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(2, 7)
    rooms = []
    for _ in range(n):
        keys = rng.sample(range(n), rng.randint(0, min(n, 3)))   # keys in one room are distinct
        rooms.append(keys)
    return (rooms,)


EDGE = [([[], [0]],), ([[1], [0]],), ([[0], [1]],), ([[1], []],), ([[1, 2, 3], [], [], []],), ([[1], [2], [3], [0]],),
        ([[3], [], [1], [2]],)]


def big():
    import random
    r = random.Random(13)
    n = 1000
    chain = [[i + 1] for i in range(n - 1)] + [[]]                    # 999 keys
    rev = [[n - 1]] + [[i - 1] for i in range(1, n)]                  # keys found in reverse order
    rand = [r.sample(range(n), 3) for _ in range(n)]                   # 3000 keys
    return [(chain,), (rev,), (rand,)]


run(__file__, method="canVisitAllRooms", gen=gen, edge=EDGE, big=big)
