import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def sequence(rng, calls, values):
    seq, count, since_zero_product = [("ProductOfNumbers", [])], 0, 1
    for _ in range(calls):
        if count and rng.random() < 0.4:
            seq.append(("getProduct", [rng.randint(1, count)]))
            continue
        x = rng.choice(values)
        if x and since_zero_product * x >= 2 ** 31:     # the problem guarantees products fit in 32 bits
            x = 1
        since_zero_product = 1 if x == 0 else since_zero_product * x
        seq.append(("add", [x]))
        count += 1
    return seq


def gen(rng):
    return sequence(rng, rng.randint(1, 12), [0, 1, 2, 3, 5])


EDGE = [[("ProductOfNumbers", []), ("add", [0]), ("getProduct", [1])],
        [("ProductOfNumbers", []), ("add", [5]), ("add", [0]), ("add", [2]), ("getProduct", [2]), ("getProduct", [1])]]


def big():
    import random
    r = random.Random(1352)
    return [sequence(r, 4 * 10 ** 4, [1] * 30 + [0, 2, 3, 100]), sequence(r, 4 * 10 ** 4, [1, 2])]


run(__file__, cls="ProductOfNumbers", design=True, gen=gen, edge=EDGE, big=big)
