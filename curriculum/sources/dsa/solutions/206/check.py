import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.reverseList(linked(args[0])))


def gen(rng):
    return ([rng.randint(-5, 5) for _ in range(rng.randint(0, 9))],)


EDGE = [([],), ([1],), ([1, 2],), ([-5000, 5000],), ([7, 7, 7],)]


def big():
    import random
    r = random.Random(293)
    return [([r.randint(-5000, 5000) for _ in range(5000)],), (list(range(5000)),)]


run(__file__, method="reverseList", gen=gen, edge=EDGE, big=big, call=call)
