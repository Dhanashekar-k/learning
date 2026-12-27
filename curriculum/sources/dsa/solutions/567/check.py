import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    s1 = "".join(rng.choice("abc") for _ in range(rng.randint(1, 4)))
    s2 = "".join(rng.choice("abc") for _ in range(rng.randint(1, 9)))
    if rng.random() < 0.3 and len(s2) >= len(s1):
        i = rng.randint(0, len(s2) - len(s1))
        s2 = s2[:i] + "".join(rng.sample(s1, len(s1))) + s2[i + len(s1):]
    return (s1, s2)


EDGE = [("a", "a"), ("a", "b"), ("abc", "ab"), ("ab", "ba"), ("aab", "abab"), ("adc", "dcda"), ("hello", "ooolleoooleh")]


def big():
    import random
    r = random.Random(157)
    n = 10 ** 4
    s2 = "".join(r.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(n))
    s1 = "".join(r.sample(s2[-500:], 500))                    # the only hit is at the very end
    return [(s1, s2), ("z" * 26, "a" * n), ("abc" * 100, s2)]


run(__file__, method="checkInclusion", gen=gen, edge=EDGE, big=big)
