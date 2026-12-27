import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def works(gas, cost, s):
    n, tank = len(gas), 0
    for k in range(n):
        i = (s + k) % n
        tank += gas[i] - cost[i]
        if tank < 0:
            return False
    return True


def valid(args, out, ref):
    gas, cost = args
    if ref == -1:
        return out == -1
    return isinstance(out, int) and 0 <= out < len(gas) and works(gas, cost, out)


def gen(rng):
    n = rng.randint(1, 8)
    return ([rng.randint(0, 5) for _ in range(n)], [rng.randint(0, 5) for _ in range(n)])


def big():
    import random
    r = random.Random(134)
    n = 10 ** 5
    cost = [r.randint(0, 10 ** 4) for _ in range(n)]
    gas = cost[:]
    k = r.randrange(n)                         # a unique start: one station gives 1 extra, the one before it 1 less
    gas[k] += 1
    gas[k - 1] -= 1 if gas[k - 1] > 0 else 0
    return [(gas, cost), ([1] * n, [2] * n)]


run(__file__, method="canCompleteCircuit", gen=gen, edge=[([5], [4]), ([4], [5]), ([1, 2], [2, 1])], big=big, validate=valid)
