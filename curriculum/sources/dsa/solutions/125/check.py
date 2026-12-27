import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    alphabet = "aAbB0 1,._:"
    s = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 8)))
    if rng.random() < 0.4:                            # make palindromes common
        half = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 4)))
        mid = rng.choice(["", rng.choice(alphabet)])
        s = half + mid + "".join(c.swapcase() if rng.random() < 0.5 else c for c in reversed(half))
        if not s:
            s = " "
    return (s,)


EDGE = [(" ",), (".,",), ("0P",), ("Aa",), ("a",), ("ab_a",), ("!!a!!b!!a!!",), ("1b1",), ("~" * 5,)]


def big():
    n = 2 * 10 ** 5
    half = "Ab3, " * (n // 10)
    return [(half + half[::-1],), (half + "x" + half[::-1],), ("." * n,), (half + "q" + half,)]


run(__file__, method="isPalindrome", gen=gen, edge=EDGE, big=big)
