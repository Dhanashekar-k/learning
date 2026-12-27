import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    k = rng.randint(1, 4)
    nums = [rng.randint(-5, 5) for _ in range(rng.randint(k - 1, k + 3))]
    seq = [("KthLargest", [k, nums])]
    for _ in range(rng.randint(1, 8)):
        seq.append(("add", [rng.randint(-5, 5)]))
    return seq


EDGE = [[("KthLargest", [1, []]), ("add", [0])], [("KthLargest", [2, [1]]), ("add", [1]), ("add", [1])]]


def big():
    import random
    r = random.Random(703)
    k = 10 ** 4
    seq = [("KthLargest", [k, [r.randint(-10 ** 4, 10 ** 4) for _ in range(10 ** 4)]])]
    seq += [("add", [r.randint(-10 ** 4, 10 ** 4)]) for _ in range(10 ** 4)]
    seq2 = [("KthLargest", [1, []])] + [("add", [r.randint(-10 ** 4, 10 ** 4)]) for _ in range(10 ** 4)]
    return [seq, seq2]


run(__file__, cls="KthLargest", design=True, gen=gen, edge=EDGE, big=big)
