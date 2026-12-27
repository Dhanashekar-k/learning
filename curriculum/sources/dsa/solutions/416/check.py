import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 10) for _ in range(rng.randint(1, 12))],)


def big():
    import random
    r = random.Random(416)
    odd = [r.randint(1, 50) * 2 for _ in range(199)] + [1, 1]   # even total, every element even except two 1s
    # all even values with total 19998: target 9999 is odd, so unreachable and no early exit
    return [([100] * 199 + [98],), (odd,), ([r.randint(1, 100) for _ in range(200)],)]


run(__file__, method="canPartition", gen=gen, edge=[([1],), ([2, 2],), ([1, 2, 5],), ([3, 3, 2, 2, 2],)], big=big)
