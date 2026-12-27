import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("AC") for _ in range(rng.randint(1, 24))),)


def big():
    import random
    r = random.Random(187)
    return [("".join(r.choice("ACGT") for _ in range(10 ** 5)),), ("A" * 10 ** 5,), ("ACGT" * 25000,)]


run(__file__, method="findRepeatedDnaSequences", gen=gen, edge=[("A",), ("AAAAAAAAAA",), ("AAAAAAAAAAA",)], big=big, norm=sorted)
