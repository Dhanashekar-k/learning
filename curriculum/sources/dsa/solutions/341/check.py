import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


sys.setrecursionlimit(20000)


class NestedInteger:
    def __init__(self, v):
        self.v = v

    def __deepcopy__(self, memo):
        return self  # never mutated by either approach; sharing avoids deep recursion in the harness copy

    def isInteger(self):
        return not isinstance(self.v, list)

    def getInteger(self):
        return self.v

    def getList(self):
        return self.v


def nest(x):
    return [NestedInteger(nest(v) if isinstance(v, list) else v) for v in x]


def flat(x):
    out = []
    for v in x:
        out.extend(flat(v) if isinstance(v, list) else [v])
    return out


def from_loop(kw):
    return [(op, [nest(a[0])] if op == "NestedIterator" else list(a)) for op, a in zip(kw["ops"], kw["args"])]


def rand_nested(rng, depth):
    out = []
    for _ in range(rng.randint(0, 3)):
        if depth and rng.random() < 0.4:
            out.append(rand_nested(rng, depth - 1))
        else:
            out.append(rng.randint(-9, 9))
    return out


def driver(rng, raw):
    seq = [("NestedIterator", [nest(raw)])]
    for _ in flat(raw):
        seq.append(("hasNext", []))
        if rng.random() < 0.3:
            seq.append(("hasNext", []))
        seq.append(("next", []))
    seq.append(("hasNext", []))
    return seq


def gen(rng):
    return driver(rng, rand_nested(rng, 3))


def big():
    import random
    r = random.Random(341)
    deep = [1]
    for k in range(400):
        deep = [deep, k]
    return [driver(r, [rand_nested(r, 4) for _ in range(100)]), driver(r, deep)]


run(__file__, cls="NestedIterator", design=True, gen=gen, big=big, from_loop=from_loop)
