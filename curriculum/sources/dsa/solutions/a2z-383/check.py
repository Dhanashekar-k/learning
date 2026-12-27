import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    a = list(args[0])
    assert sol.reverseString(a) is None
    return a


def gen(rng):
    return ([rng.choice("abc") for _ in range(rng.randint(1, 9))],)


def big():
    return [(list("xyz" * 600),)]


run(__file__, method="reverseString", gen=gen, edge=[(["z"],), (["a", "b"],)], big=big, call=call)
