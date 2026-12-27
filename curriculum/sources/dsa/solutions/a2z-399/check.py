import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


from collections import Counter


def valid(args, out, ref):
    s = args[0]
    if Counter(out) != Counter(s):
        return False
    blocks = []
    for c in out:
        if blocks and blocks[-1][0] == c:
            blocks[-1][1] += 1
        else:
            blocks.append([c, 1])
    if len(blocks) != len(set(s)):
        return False
    return all(blocks[i][1] >= blocks[i + 1][1] for i in range(len(blocks) - 1))


def gen(rng):
    return ("".join(rng.choice("aAb1") for _ in range(rng.randint(1, 12))),)


def big():
    import random, string
    r = random.Random(451)
    return [("".join(r.choice(string.ascii_letters + string.digits) for _ in range(5 * 10 ** 5)),)]


run(__file__, method="frequencySort", gen=gen, edge=[("z",), ("cccaaa",)], big=big, validate=valid)
