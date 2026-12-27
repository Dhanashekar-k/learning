import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    letters = "abcde"[:rng.randint(1, 5)]
    eqs = [rng.choice(letters) + rng.choice(["==", "!="]) + rng.choice(letters) for _ in range(rng.randint(1, 7))]
    return (eqs,)


def big():
    import random, string
    r = random.Random(990)
    eqs = [r.choice(string.ascii_lowercase) + r.choice(["==", "!="]) + r.choice(string.ascii_lowercase) for _ in range(500)]
    chain = [f"{a}=={b}" for a, b in zip(string.ascii_lowercase, string.ascii_lowercase[1:])] + ["a!=z"]
    return [(eqs,), (chain,)]


run(__file__, method="equationsPossible", gen=gen, edge=[(["a!=a"],), (["a==a"],), (["a!=b", "b!=c", "c!=a"],)], big=big)
