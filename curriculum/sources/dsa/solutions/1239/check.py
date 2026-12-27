import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (["".join(rng.choice("abcdef") for _ in range(rng.randint(1, 3))) for _ in range(rng.randint(1, 8))],)


EDGE = [(["a"],), (["aa", "bb"],), (["abcdefghijklmnopqrstuvwxyz"],), (["ab", "cd", "abcd"],), (["a", "a"],)]


def big():
    import string
    letters = string.ascii_lowercase
    singles = list(letters[:16])
    pairs = [letters[i] + letters[(i + 1) % 26] for i in range(16)]
    return [(singles,), (pairs,), (["abcdefghijklm", "nopqrstuvwxyz"] + singles[:14],)]


run(__file__, method="maxLength", gen=gen, edge=EDGE, big=big)
