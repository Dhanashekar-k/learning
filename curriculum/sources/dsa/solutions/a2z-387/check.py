import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def OPS(rng):
    return ("push", [rng.randint(1, 100)]) if rng.random() < 0.55 else ("pop", [])


def seq(rng, calls):
    return [("MyQueue", [])] + [OPS(rng) for _ in range(calls)]


def gen(rng):
    return seq(rng, rng.randint(1, 14))


def big():
    return [[("MyQueue", [])] + [("push", [i]) for i in range(50000)] + [("pop", [])] * 50000]


run(__file__, cls="MyQueue", design=True, gen=gen, big=big)
