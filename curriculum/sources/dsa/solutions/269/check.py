import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def accept(args, out, ref):
    words = args[0]
    if ref == "":
        return out == ""
    letters = set("".join(words))
    if not isinstance(out, str) or len(out) != len(letters) or set(out) != letters:
        return False
    rank = {c: i for i, c in enumerate(out)}
    keys = [[rank[c] for c in w] for w in words]
    return all(keys[i] <= keys[i + 1] for i in range(len(keys) - 1))


def gen(rng):
    k = rng.randint(1, 5)
    alpha = "abcde"[:k]
    words = ["".join(rng.choice(alpha) for _ in range(rng.randint(1, 3))) for _ in range(rng.randint(1, 5))]
    if rng.random() < 0.6:                       # sort them under a random hidden order so that many inputs are valid
        order = list(alpha)
        rng.shuffle(order)
        rank = {c: i for i, c in enumerate(order)}
        words.sort(key=lambda w: [rank[c] for c in w])
    return (words,)


EDGE = [(["a"],), (["abc", "ab"],), (["z", "x", "z"],), (["ab", "abc"],), (["a", "a"],)]


def big():
    import random, string
    r = random.Random(269)
    order = list(string.ascii_lowercase)
    r.shuffle(order)
    rank = {c: i for i, c in enumerate(order)}
    words = sorted(("".join(r.choice(string.ascii_lowercase) for _ in range(r.randint(1, 100))) for _ in range(100)),
                   key=lambda w: [rank[c] for c in w])
    return [(words,), (words + [words[0]],)]


run(__file__, method="alienOrder", gen=gen, edge=EDGE, big=big, validate=accept)
