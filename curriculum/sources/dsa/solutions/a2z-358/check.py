import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.insertAtTail(linked(args[0]), args[1]))


def gen(rng):
    return ([rng.randint(0, 9) for _ in range(rng.randint(0, 8))], rng.randint(0, 9))


def big():
    return [(list(range(10 ** 5)), 7)]


run(__file__, method="insertAtTail", gen=gen, edge=[([], 5), ([4], 4)], big=big, call=call)
