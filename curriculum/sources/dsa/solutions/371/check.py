import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(-1000, 1000), rng.randint(-1000, 1000))


def call(sol, args):
    out = sol.getSum(*args)
    assert out == args[0] + args[1], (args, out)      # independent reference besides the ripple adder
    return out


run(__file__, method="getSum", gen=gen, edge=[(0, 0), (-1, 1), (-1000, -1000), (1000, 1000), (-1, -1)],
    big=lambda: [(-1000, 999), (1000, -1000)], call=call)
