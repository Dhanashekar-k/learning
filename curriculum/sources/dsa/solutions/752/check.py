import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def code(rng):
    return "".join(str(rng.randint(0, 9)) for _ in range(4))


def gen(rng):
    target = code(rng)
    dead = set()
    for _ in range(rng.randint(0, 40)):
        dead.add(code(rng))
    if rng.random() < 0.3:                       # fence the target in
        for i in range(4):
            for s in (1, -1):
                dead.add(target[:i] + str((int(target[i]) + s) % 10) + target[i + 1:])
    dead.discard(target)
    return (sorted(dead), target)


EDGE = [(["0000"], "8888"), ([], "0000"), ([], "5555"), (["0001", "0009", "0010", "0090", "0100", "0900", "1000", "9000"], "1234")]


def big():
    import random
    r = random.Random(752)
    dead = sorted({code(r) for _ in range(500)} - {"5555"})
    return [(dead, "5555"), ([], "5555"), (sorted({code(r) for _ in range(500)} - {"9999"}), "9999")]


run(__file__, method="openLock", gen=gen, edge=EDGE, big=big)
