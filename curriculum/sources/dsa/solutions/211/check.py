import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    seq = [("WordDictionary", [])]
    for _ in range(rng.randint(1, 12)):
        w = "".join(rng.choice("ab") for _ in range(rng.randint(1, 3)))
        if rng.random() < 0.5:
            seq.append(("addWord", [w]))
        else:
            w = list(w)
            for _ in range(rng.randint(0, 2)):
                w[rng.randrange(len(w))] = "."
            seq.append(("search", ["".join(w)]))
    return seq


EDGE = [[("WordDictionary", []), ("search", ["."])], [("WordDictionary", []), ("addWord", ["a"]), ("search", [".."]), ("search", ["."])]]


def big():
    import random, string
    r = random.Random(211)
    seq = [("WordDictionary", [])]
    words = ["".join(r.choice(string.ascii_lowercase) for _ in range(r.randint(1, 25))) for _ in range(5000)]
    for w in words:
        seq.append(("addWord", [w]))
    for _ in range(5000):
        w = list(r.choice(words))
        for _ in range(2):
            w[r.randrange(len(w))] = "."
        seq.append(("search", ["".join(w)]))
    seq += [("search", [".." + "z" * 23])] * 10
    return [seq]


run(__file__, cls="WordDictionary", design=True, gen=gen, edge=EDGE, big=big)
