import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    L = rng.randint(2, 3)
    pool = ["".join(rng.choice("abc") for _ in range(L)) for _ in range(12)]
    words = list(dict.fromkeys(pool))[:rng.randint(0, 7)]
    end = rng.choice(words) if words and rng.random() < 0.8 else "".join(rng.choice("abc") for _ in range(L))
    begin = "".join(rng.choice("abc") for _ in range(L))
    while begin == end:
        begin = "".join(rng.choice("abc") for _ in range(L))
    return (begin, end, words)


def big():
    import random
    r = random.Random(126)
    words = list(dict.fromkeys("".join(r.choice("abcd") for _ in range(5)) for _ in range(700)))[:500]
    return [("aaaaa", words[-1], words), ("aaaaa", "bbbbb", [a + b + c + d + e for a in "ab" for b in "ab" for c in "ab" for d in "ab" for e in "ab"])]


run(__file__, method="findLadders", gen=gen, edge=[("ab", "ba", ["aa", "bb", "ba"])], big=big, norm=sorted)
