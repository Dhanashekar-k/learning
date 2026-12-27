import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    k = rng.randint(1, 6)
    pattern = "".join(rng.choice("ab") for _ in range(rng.randint(1, 6)))
    vocab = ["dog", "cat", "fish"]
    if rng.random() < 0.5:
        m = dict(zip("ab", rng.sample(vocab, 2)))
        s = " ".join(m[c] for c in pattern)
    else:
        s = " ".join(rng.choice(vocab) for _ in range(k))
    return (pattern, s)


def big():
    import random
    r = random.Random(290)
    pattern = "".join(r.choice("abcdefghij") for _ in range(300))
    m = {c: "w" + c * 8 for c in "abcdefghij"}
    return [(pattern, " ".join(m[c] for c in pattern))]


run(__file__, method="wordPattern", gen=gen, edge=[("aaa", "dog dog"), ("ab", "dog dog"), ("a", "x")], big=big)
