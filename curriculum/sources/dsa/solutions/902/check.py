import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    digits = sorted(rng.sample("123456789", rng.randint(1, 4)))
    return (digits, rng.randint(1, 5000))


def big():
    return [(list("123456789"), 10 ** 9), (["1", "2"], 999999999)]


run(__file__, method="atMostNGivenDigitSet", gen=gen, edge=[(["7"], 8), (["3"], 2)], big=big)
