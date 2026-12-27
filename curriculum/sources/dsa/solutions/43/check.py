import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def num(rng, k):
    if rng.random() < 0.1:
        return "0"
    return str(rng.randint(1, 9)) + "".join(rng.choice("0123456789") for _ in range(k - 1))


def gen(rng):
    return (num(rng, rng.randint(1, 4)), num(rng, rng.randint(1, 4)))


def call(sol, args):
    out = sol.multiply(*args)
    assert out == str(int(args[0]) * int(args[1])), (args, out)    # checker-only reference
    return out


def big():
    import random
    r = random.Random(43)
    return [(num(r, 200), num(r, 200)), ("9" * 200, "9" * 200)]


run(__file__, method="multiply", gen=gen, edge=[("0", "0"), ("0", "52"), ("1", "1"), ("9", "99")], big=big, call=call)
