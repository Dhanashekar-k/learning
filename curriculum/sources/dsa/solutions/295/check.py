import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def sequence(rng, calls, lo, hi):
    seq, count = [("MedianFinder", [])], 0
    for _ in range(calls):
        if count and rng.random() < 0.4:
            seq.append(("findMedian", []))
        else:
            seq.append(("addNum", [rng.randint(lo, hi)]))
            count += 1
    return seq


def gen(rng):
    return sequence(rng, rng.randint(1, 12), -5, 5)


EDGE = [[("MedianFinder", []), ("addNum", [0]), ("findMedian", [])],
        [("MedianFinder", []), ("addNum", [3]), ("addNum", [2]), ("addNum", [1]), ("findMedian", []), ("addNum", [0]), ("findMedian", [])]]


def big():
    import random
    r = random.Random(295)
    desc = [("MedianFinder", [])]
    for v in range(25000, 0, -1):
        desc += [("addNum", [v]), ("findMedian", [])]
    return [sequence(r, 5 * 10 ** 4, -10 ** 5, 10 ** 5), desc]


run(__file__, cls="MedianFinder", design=True, gen=gen, edge=EDGE, big=big)
