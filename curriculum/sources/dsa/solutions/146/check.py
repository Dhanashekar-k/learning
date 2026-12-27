import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def sequence(rng, cap, calls, keys):
    seq = [("LRUCache", [cap])]
    for _ in range(calls):
        k = rng.randint(1, keys)
        if rng.random() < 0.5:
            seq.append(("get", [k]))
        else:
            seq.append(("put", [k, rng.randint(0, 99)]))
    return seq


def gen(rng):
    return sequence(rng, rng.randint(1, 3), rng.randint(1, 14), 5)


EDGE = [[("LRUCache", [1]), ("get", [1])], [("LRUCache", [1]), ("put", [1, 1]), ("put", [1, 2]), ("get", [1]), ("put", [2, 3]), ("get", [1])]]


def big():
    import random
    r = random.Random(146)
    return [sequence(r, 3000, 2 * 10 ** 5, 10 ** 4), sequence(r, 1, 2 * 10 ** 5, 10 ** 4)]


run(__file__, cls="LRUCache", design=True, gen=gen, edge=EDGE, big=big, limit=2.0)
