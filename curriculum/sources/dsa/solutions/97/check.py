import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    s1 = "".join(rng.choice("ab") for _ in range(rng.randint(0, 6)))
    s2 = "".join(rng.choice("ab") for _ in range(rng.randint(0, 6)))
    if rng.random() < 0.6:                     # a true interleaving, sometimes perturbed
        a, b, out = list(s1), list(s2), []
        while a or b:
            src = a if (a and (not b or rng.random() < 0.5)) else b
            out.append(src.pop(0))
        s3 = "".join(out)
        if s3 and rng.random() < 0.3:
            k = rng.randrange(len(s3))
            s3 = s3[:k] + ("a" if s3[k] == "b" else "b") + s3[k + 1:]
    else:
        s3 = "".join(rng.choice("ab") for _ in range(len(s1) + len(s2) + rng.choice([0, 0, 1])))
    return (s1, s2, s3)


def big():
    import random
    r = random.Random(97)
    s1, s2 = "a" * 100, "a" * 99 + "b"
    return [(s1, s2, "a" * 199 + "b"), (s1, s2, "a" * 200), ("ab" * 50, "ba" * 50, "abba" * 50)]


run(__file__, method="isInterleave", gen=gen, edge=[("", "", ""), ("a", "", "a"), ("", "", "a"), ("a", "b", "aab")], big=big)
