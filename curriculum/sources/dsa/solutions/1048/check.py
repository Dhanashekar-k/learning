import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    words = list({"".join(rng.choice("ab") for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(1, 8))})
    return (words,)


def big():
    import random, string
    r = random.Random(1048)
    words = set()
    while len(words) < 1000:
        w = ""
        for _ in range(r.randint(1, 16)):
            i = r.randint(0, len(w))
            w = w[:i] + r.choice("abc") + w[i:]
            words.add(w)
    return [(list(words)[:1000],), (["".join(r.choice(string.ascii_lowercase) for _ in range(16)) for _ in range(1000)],)]


run(__file__, method="longestStrChain", gen=gen, edge=[(["a"],), (["abcd", "dbqca"],), (["a", "ab", "ac", "abc"],)], big=big)
