import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def norm(groups):
    return sorted(sorted(g) for g in groups)


def gen(rng):
    n = rng.randint(1, 9)
    return (["".join(rng.choice("abc") for _ in range(rng.randint(0, 4))) for _ in range(n)],)


EDGE = [([""],), (["", ""],), (["a"],), (["ac", "bb"],), (["ab", "aab", "ba"],), (["abc", "cba", "bca", "abc"],)]


def big():
    import random
    r = random.Random(41)
    letters = "abcdefghijklmnopqrstuvwxyz"
    base = ["".join(r.choice(letters) for _ in range(100)) for _ in range(500)]
    strs = ["".join(r.sample(b, 100)) for b in base for _ in range(20)]       # 10^4 strings of length 100
    return [(strs,), (["".join(r.choice(letters) for _ in range(100)) for _ in range(10 ** 4)],)]


run(__file__, method="groupAnagrams", gen=gen, edge=EDGE, big=big, norm=norm)
