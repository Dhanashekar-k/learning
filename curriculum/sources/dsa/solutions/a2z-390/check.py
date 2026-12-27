import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def OPS(rng):
    return ("push", [rng.randint(1, 100)]) if rng.random() < 0.55 else ("pop", [])


def seq(rng, calls):
    return [("MyStack", [])] + [OPS(rng) for _ in range(calls)]


def gen(rng):
    return seq(rng, rng.randint(1, 14))


def big():
    import random
    return [seq(random.Random(390), 10 ** 5)]


run(__file__, cls="MyStack", design=True, gen=gen, big=big)
