import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    types = "ABCD"[: rng.randint(1, 4)]
    tasks = []
    for c in types:
        tasks += [c] * rng.randint(1, 3)
    rng.shuffle(tasks)
    return (tasks, rng.randint(0, 3))


EDGE = [(["A"], 0), (["A"], 100), (["A", "A"], 100), (["A", "B", "C", "D", "E"], 1), (["A", "A", "B", "B", "C", "C"], 1)]


def big():
    import random
    r = random.Random(621)
    letters = [chr(65 + i) for i in range(26)]
    return [([r.choice(letters) for _ in range(10 ** 4)], 100), (["A"] * 10 ** 4, 100), (["A"] * 5000 + ["B"] * 5000, 0)]


run(__file__, method="leastInterval", gen=gen, edge=EDGE, big=big)
