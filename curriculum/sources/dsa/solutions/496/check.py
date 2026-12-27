import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m = rng.randint(1, 8)
    nums2 = rng.sample(range(0, 12), m)
    nums1 = rng.sample(nums2, rng.randint(1, m))
    return (nums1, nums2)


EDGE = [([1], [1]), ([0], [0, 10000]), ([10000], [0, 10000]), ([3, 1], [1, 2, 3]), ([5], [5, 4, 3, 6])]


def big():
    import random
    r = random.Random(233)
    nums2 = r.sample(range(10 ** 4 + 1), 1000)
    dec = list(range(1000, 0, -1))
    return [(nums2[:], nums2), (dec, dec)]


run(__file__, method="nextGreaterElement", gen=gen, edge=EDGE, big=big)
