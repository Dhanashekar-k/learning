import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def word(rng, lo=1, hi=4):
    return "".join(rng.choice("ab") for _ in range(rng.randint(lo, hi)))


def gen(rng):
    seq = [("Trie", [])]
    for _ in range(rng.randint(1, 12)):
        seq.append((rng.choice(["insert", "search", "startsWith"]), [word(rng)]))
    return seq


EDGE = [[("Trie", []), ("search", ["a"]), ("startsWith", ["a"])], [("Trie", []), ("insert", ["ab"]), ("search", ["a"]), ("startsWith", ["a"])]]


def big():
    import random, string
    r = random.Random(208)
    seq = [("Trie", [])]
    words = ["".join(r.choice(string.ascii_lowercase[:4]) for _ in range(r.randint(1, 30))) for _ in range(10000)]
    for w in words:
        seq.append(("insert", [w]))
    for _ in range(20000):
        w = r.choice(words)
        seq.append((r.choice(["search", "startsWith"]), [w[: r.randint(1, len(w))]]))
    long = "a" * 2000
    return [seq, [("Trie", []), ("insert", [long]), ("search", [long]), ("startsWith", [long[:1999]])]]


run(__file__, cls="Trie", design=True, gen=gen, edge=EDGE, big=big)
