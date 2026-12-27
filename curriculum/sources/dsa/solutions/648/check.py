import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    roots = list({"".join(rng.choice("ab") for _ in range(rng.randint(1, 3))) for _ in range(rng.randint(1, 4))})
    words = ["".join(rng.choice("abc") for _ in range(rng.randint(1, 5))) for _ in range(rng.randint(1, 6))]
    return (roots, " ".join(words))


EDGE = [(["a"], "a"), (["ab"], "a"), (["a", "aa", "aaa"], "aaaa aaa aa a"), (["xyz"], "abc def")]


def big():
    import random, string
    r = random.Random(648)
    roots = list({"".join(r.choice(string.ascii_lowercase[:4]) for _ in range(r.randint(1, 100))) for _ in range(1000)})
    words, size = [], 0
    while size < 10 ** 6 - 200:
        w = "".join(r.choice(string.ascii_lowercase[:4]) for _ in range(r.randint(1, 20)))
        words.append(w)
        size += len(w) + 1
    long_roots = ["a" * 99 + c for c in string.ascii_lowercase[1:]]   # deep shared prefix, no match
    long_words = " ".join(["a" * 999] * 1000)
    return [(roots, " ".join(words)), (long_roots, long_words)]


run(__file__, method="replaceWords", gen=gen, edge=EDGE, big=big, limit=2.0)
