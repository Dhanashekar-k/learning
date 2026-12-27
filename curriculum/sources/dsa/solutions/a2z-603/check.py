import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def valid(args, out, ref):
    nums = args[0]
    if len(out) != len(ref) or len(set(out)) != len(out) or not set(out) <= set(nums):
        return False
    return all(a % b == 0 or b % a == 0 for i, a in enumerate(out) for b in out[i + 1:])


def gen(rng):
    return (rng.sample(range(1, 40), rng.randint(1, 10)),)


def big():
    import random
    r = random.Random(368)
    chain = [2 ** i for i in range(31)]
    rest = r.sample(range(3, 2 * 10 ** 9, 2), 969)
    return [(chain + rest,), (r.sample(range(1, 2 * 10 ** 9), 1000),)]


run(__file__, method="largestDivisibleSubset", gen=gen, edge=[([7],), ([1, 2, 3],), ([3, 4, 16, 8],)], big=big, validate=valid)
