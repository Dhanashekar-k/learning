import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    iv = []
    for _ in range(rng.randint(1, 7)):
        s = rng.randint(0, 12)
        iv.append([s, s + rng.randint(1, 5)])
    return (iv,)


EDGE = [([[1, 2]],), ([[1, 5], [5, 10]],), ([[1, 10]] * 3,), ([[0, 10 ** 6], [0, 1], [1, 2]],), ([[1, 2], [3, 4], [5, 6]],)]


def big():
    import random
    r = random.Random(383)
    iv = []
    for _ in range(10 ** 4):
        s = r.randint(0, 10 ** 6 - 1)
        iv.append([s, min(10 ** 6, s + r.randint(1, 10 ** 4))])
    return [(iv,), ([[0, 10 ** 6]] * 10 ** 4,), ([[i, i + 1] for i in range(10 ** 4)],)]


run(__file__, method="minMeetingRooms", gen=gen, edge=EDGE, big=big)
