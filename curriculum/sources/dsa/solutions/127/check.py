import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    L = rng.randint(1, 3)
    alpha = "abc"
    words = sorted({"".join(rng.choice(alpha) for _ in range(L)) for _ in range(rng.randint(1, 10))})
    begin = "".join(rng.choice(alpha) for _ in range(L))
    end = rng.choice(words) if rng.random() < 0.8 else "".join(rng.choice(alpha) for _ in range(L))
    if end == begin:
        end = rng.choice(words)
    if end == begin:
        return ("a", "b", ["b"])
    return (begin, end, words)


EDGE = [("a", "c", ["a", "b", "c"]), ("hot", "dog", ["hot", "dog"]), ("ab", "cd", ["ad", "cd"]), ("aa", "bb", ["ab", "bb"])]


def big():
    import random, string
    r = random.Random(127)
    words = list({"".join(r.choice(string.ascii_lowercase[:6]) for _ in range(5)) for _ in range(5000)})
    return [("aaaaa", words[0], words), ("aaaaa", "fffff", words + ["fffff"]), ("aaaaa", "zzzzz", words + ["zzzzz"])]


run(__file__, method="ladderLength", gen=gen, edge=EDGE, big=big)
