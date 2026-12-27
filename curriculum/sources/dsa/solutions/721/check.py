import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def norm(out):
    return sorted(map(tuple, out))


def gen(rng):
    # people own disjoint email pools; accounts take random subsets of their owner's pool
    accounts = []
    for p in range(rng.randint(1, 4)):
        name = rng.choice(["Ann", "Bob"])               # names may collide across people
        pool = [f"{p}_{i}@m" for i in range(rng.randint(1, 4))]
        for _ in range(rng.randint(1, 3)):
            k = rng.randint(1, len(pool))
            accounts.append([name] + rng.sample(pool, k) + ([pool[0]] if rng.random() < 0.2 else []))
    rng.shuffle(accounts)
    return (accounts,)


EDGE = [([["A", "x@y"]],), ([["A", "a@b", "a@b"]],), ([["A", "1@x"], ["A", "2@x"], ["A", "1@x", "2@x"]],), ([["A", "1@x"], ["A", "1@x"]],)]


def big():
    import random
    r = random.Random(721)
    accounts = []
    for i in range(1000):
        base = r.randrange(300)
        accounts.append(["P%d" % (base % 50)] + [f"e{(base + j * 7) % 3000}@m" for j in range(9)])
    for acc in accounts:                                  # names must agree within a merged person
        acc[0] = "X"
    return [(accounts,), ([["S", f"{i}@m"] for i in range(1000)],)]


run(__file__, method="accountsMerge", gen=gen, edge=EDGE, big=big, norm=norm)
