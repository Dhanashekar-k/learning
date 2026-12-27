import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def islands(grid):
    R, C = len(grid), len(grid[0])
    seen, count = set(), 0
    for r in range(R):
        for c in range(C):
            if grid[r][c] and (r, c) not in seen:
                count += 1
                stack = [(r, c)]
                seen.add((r, c))
                while stack:
                    x, y = stack.pop()
                    for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                        if 0 <= a < R and 0 <= b < C and grid[a][b] and (a, b) not in seen:
                            seen.add((a, b))
                            stack.append((a, b))
    return count


def two_islands(rng, n):
    while True:
        g = [[1 if rng.random() < 0.3 else 0 for _ in range(n)] for _ in range(n)]
        if islands(g) == 2:
            return g


def gen(rng):
    return (two_islands(rng, rng.randint(2, 5)),)


def big():
    n = 100
    g = [[0] * n for _ in range(n)]
    for c in range(n):
        g[0][c] = 1
    g[n - 1][n - 1] = 1
    ring = [[1 if r in (0, n - 1) or c in (0, n - 1) else 0 for c in range(n)] for r in range(n)]
    ring[50][50] = 1
    return [(g,), (ring,)]


run(__file__, method="shortestBridge", gen=gen, edge=[([[0, 1], [1, 0]],), ([[1, 0, 0, 0, 1]],)], big=big)
