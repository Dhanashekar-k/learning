import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, length, calls):
    out = [("SnapshotArray", [length])]
    snaps = 0
    for _ in range(calls):
        r = rng.random()
        if r < 0.4:
            out.append(("set", [rng.randrange(length), rng.randint(0, 10 ** 9)]))
        elif r < 0.6:
            out.append(("snap", []))
            snaps += 1
        elif snaps:
            out.append(("get", [rng.randrange(length), rng.randrange(snaps)]))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 4), rng.randint(1, 16))


def big():
    import random
    r = random.Random(1146)
    return [seq(r, 5 * 10 ** 4, 5 * 10 ** 4), seq(r, 3, 5 * 10 ** 4)]


run(__file__, cls="SnapshotArray", design=True, gen=gen, big=big)
