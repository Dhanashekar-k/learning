import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def fmt(m):
    return "%02d:%02d" % divmod(m, 60)


def make(rng, n, names, spread):
    used = set()
    kn, kt = [], []
    base = rng.randint(0, 1439 - spread)
    while len(kn) < n:
        name = rng.choice(names)
        m = base + rng.randint(0, spread)
        if (name, m) in used:          # the problem has no duplicate (name, time) entries [Likely]
            continue
        used.add((name, m))
        kn.append(name)
        kt.append(fmt(m))
    return (kn, kt)


def gen(rng):
    return make(rng, rng.randint(1, 8), ["a", "b", "c"], rng.choice([60, 120, 300]))


def big():
    import random
    r = random.Random(1604)
    names = ["n%03d" % i for i in range(1000)]
    return [make(r, 10 ** 5, names, 1439)]


run(__file__, method="alertNames", gen=gen, edge=[(["a", "a", "a"], ["10:00", "10:30", "11:00"]), (["a", "a", "a"], ["10:00", "10:30", "11:01"])], big=big)
