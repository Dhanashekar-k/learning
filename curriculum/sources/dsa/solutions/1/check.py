import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def pairs(nums, target):
    return sum(1 for i in range(len(nums)) for j in range(i + 1, len(nums)) if nums[i] + nums[j] == target)


def gen(rng):
    # LeetCode guarantees exactly one valid pair, so draw until that holds
    while True:
        n = rng.randint(2, 9)
        nums = [rng.randint(-8, 8) for _ in range(n)]
        i, j = rng.sample(range(n), 2)
        target = nums[i] + nums[j]
        if pairs(nums, target) == 1:
            return (nums, target)


EDGE = [([3, 3], 6), ([3, 2, 4], 6), ([0, 4, 3, 0], 0), ([-1, -2, -3, -4, -5], -8),
        ([10 ** 9, -10 ** 9], 0), ([2, 7, 11, 15], 9), ([5, 1], 6)]


def big():
    n = 10 ** 4
    nums = [4 * i + 8 for i in range(n - 2)] + [1, 3]      # the only pair is the last two elements
    return [(nums, 4), (list(reversed(nums)), 4)]


run(__file__, method="twoSum", gen=gen, edge=EDGE, big=big, norm=sorted)
