import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def build(rng, depth):
    parts = []
    for _ in range(rng.randint(1, 3)):
        if depth > 0 and rng.random() < 0.5:
            parts.append(f"{rng.randint(1, 12)}[{build(rng, depth - 1)}]")
        else:
            parts.append("".join(rng.choice("abc") for _ in range(rng.randint(1, 2))))
    return "".join(parts)


def gen(rng):
    return (build(rng, rng.randint(0, 3)),)


EDGE = [("a",), ("1[a]",), ("10[a]",), ("3[a2[c]]",), ("2[abc]3[cd]ef",), ("1[a1[b1[c]]]",), ("2[a]2[b]",)]


def big():
    return [("300[a300[b]]",), ("100[ab2[cd]]x",)]


run(__file__, method="decodeString", gen=gen, edge=EDGE, big=big)
