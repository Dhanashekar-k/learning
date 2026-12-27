import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from collections import Counter
from harness import *


def gen(rng):
    # LeetCode guarantees a unique answer: the k-th and (k+1)-th largest counts differ
    while True:
        n = rng.randint(1, 12)
        nums = [rng.randint(-4, 4) for _ in range(n)]
        counts = sorted(Counter(nums).values(), reverse=True)
        k = rng.randint(1, len(counts))
        if k == len(counts) or counts[k - 1] != counts[k]:
            return (nums, k)


EDGE = [([1], 1), ([1, 2], 2), ([4, 4, -1, -1, -1, 2], 1), ([-10 ** 4, 10 ** 4, 10 ** 4], 1), ([3, 3, 3], 1),
        ([1, 1, 2, 2, 2, 3], 3)]


def big():
    import random
    r = random.Random(43)
    n = 10 ** 5
    nums = []
    for v in range(-10 ** 4, -10 ** 4 + 400):        # 400 values with distinct counts 1..400 (sum 80200)
        nums += [v] * (v + 10 ** 4 + 1)
    nums += list(range(0, n - len(nums)))             # the rest occur once each
    r.shuffle(nums)
    return [(nums, 300), ([7] * n, 1), (list(range(n)), n)]


run(__file__, method="topKFrequent", gen=gen, edge=EDGE, big=big, norm=sorted)
