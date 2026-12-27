import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 4), rng.randint(1, 4)
    g = [[1 if rng.random() < 0.4 else 0 for _ in range(n)] for _ in range(m)]
    g[0][0] = g[m - 1][n - 1] = 0
    return (g, rng.randint(0, m * n))


def big():
    import random
    r = random.Random(1293)
    g = [[1 if r.random() < 0.4 else 0 for _ in range(40)] for _ in range(40)]
    g[0][0] = g[39][39] = 0
    maze = [[0] * 40 for _ in range(40)]
    for row in range(1, 39, 2):
        for c in range(40):
            maze[row][c] = 1
        maze[row][0 if row % 4 == 3 else 39] = 0
    return [(g, 30), (g, 76), (maze, 0), (maze, 10)]


run(__file__, method="shortestPath", gen=gen, edge=[([[0]], 1), ([[0, 1, 1], [1, 1, 1], [1, 1, 0]], 3), ([[0, 1], [1, 0]], 0)], big=big)
