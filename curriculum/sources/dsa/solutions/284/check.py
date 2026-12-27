import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


class Iterator:
    def __init__(self, nums):
        self.nums, self.i = list(nums), 0

    def hasNext(self):
        return self.i < len(self.nums)

    def next(self):
        self.i += 1
        return self.nums[self.i - 1]


def from_loop(kw):
    return [(op, [Iterator(a[0])] if op == "PeekingIterator" else list(a)) for op, a in zip(kw["ops"], kw["args"])]


def seq(rng, size, calls):
    nums = [rng.randint(-9, 9) for _ in range(size)]
    out, left = [("PeekingIterator", [Iterator(nums)])], size
    for _ in range(calls):
        op = rng.choice(["peek", "next", "hasNext"]) if left else "hasNext"
        if op == "next":
            left -= 1
        out.append((op, []))
    return out


def gen(rng):
    return seq(rng, rng.randint(0, 6), rng.randint(1, 10))


def big():
    import random
    r = random.Random(284)
    return [seq(r, 1000, 3000)]


run(__file__, cls="PeekingIterator", design=True, gen=gen, big=big, from_loop=from_loop, ns={"Iterator": Iterator})
