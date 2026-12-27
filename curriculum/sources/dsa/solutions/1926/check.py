import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 6), rng.randint(1, 6)
    maze = [["+" if rng.random() < 0.35 else "." for _ in range(n)] for _ in range(m)]
    r, c = rng.randrange(m), rng.randrange(n)
    maze[r][c] = "."
    return (maze, [r, c])


EDGE = [([["."]], [0, 0]), ([[".", "."]], [0, 0]), ([[".", "+"]], [0, 0]), ([["+", "+", "+"], ["+", ".", "+"], ["+", "+", "+"]], [1, 1])]


def big():
    import random
    r = random.Random(1926)
    framed = [["+" if i in (0, 99) or j in (0, 99) else "." for j in range(100)] for i in range(100)]
    framed[99][98] = "."
    rnd = [["+" if r.random() < 0.3 else "." for _ in range(100)] for _ in range(100)]
    rnd[50][50] = "."
    return [(framed, [1, 1]), (rnd, [50, 50])]


run(__file__, method="nearestExit", gen=gen, edge=EDGE, big=big)
