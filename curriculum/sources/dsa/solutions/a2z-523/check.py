import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    arr = [rng.choice([0, 1, 2, 4, 5, 10, 20, 25, 50]) for _ in range(rng.randint(1, 3))]
    start = rng.randint(1, 999)
    if rng.random() < 0.8:
        x = start
        for _ in range(rng.randint(0, 4)):
            x = x * rng.choice(arr) % 100000
        end = x
    else:
        end = rng.randint(0, 99999)
    return (arr, start, end)


def big():
    import random
    r = random.Random(523)
    arr = [r.randrange(2, 10 ** 5, 2) for _ in range(50)]
    return [(arr, 1, 3)]


run(__file__, method="minimumMultiplications", gen=gen, edge=[([2], 1, 1), ([0], 5, 3)], big=big, limit=4.0)
