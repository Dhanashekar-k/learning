import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def valid(t):
    bal = 0
    for c in t:
        bal += (c == "(") - (c == ")")
        if bal < 0:
            return False
    return bal == 0


def accept(args, out, ref):
    s = args[0]
    if not isinstance(out, str) or len(out) != len(ref) or not valid(out):
        return False
    if [c for c in out if c.isalpha()] != [c for c in s if c.isalpha()]:
        return False
    it = iter(s)
    return all(c in it for c in out)      # out is a subsequence of s


def gen(rng):
    return ("".join(rng.choice("(()))ab") for _ in range(rng.randint(0, 11))),)


EDGE = [("",), ("abc",), ("))((",), ("(((",), (")(",), ("()",), ("a)b(c)d",)]


def big():
    import random
    r = random.Random(389)
    return [("".join(r.choice("()ab") for _ in range(10 ** 5)),), ("(" * 10 ** 5,), (")" * 50000 + "(" * 50000,)]


run(__file__, method="minRemoveToMakeValid", gen=gen, edge=EDGE, big=big, validate=accept)
