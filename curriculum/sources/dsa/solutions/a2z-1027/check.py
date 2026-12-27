import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, calls, alpha, maxlen):
    out, bag = [("Trie", [])], []
    for _ in range(calls):
        w = "".join(rng.choice(alpha) for _ in range(rng.randint(1, maxlen)))
        r = rng.random()
        if r < 0.35:
            out.append(("insert", [w]))
            bag.append(w)
        elif r < 0.5 and bag:
            x = rng.choice(bag)
            bag.remove(x)
            out.append(("erase", [x]))
        elif r < 0.75:
            out.append(("countWordsEqualTo", [rng.choice(bag) if bag and rng.random() < 0.5 else w]))
        else:
            out.append(("countWordsStartingWith", [w[:rng.randint(1, len(w))]]))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 14), "ab", 3)


def big():
    import random
    return [seq(random.Random(1804), 3 * 10 ** 4, "abc", 60)]


run(__file__, cls="Trie", design=True, gen=gen, big=big, limit=3.0)
