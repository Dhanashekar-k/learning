import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def OPS(rng):
    r = rng.random()
    if r < 0.45:
        return ("push", [rng.randint(1, 100)])
    return (rng.choice(["pop", "peek", "isEmpty", "size"]), [])


def seq(rng, calls):
    return [("LinkedListQueue", [])] + [OPS(rng) for _ in range(calls)]


def gen(rng):
    return seq(rng, rng.randint(1, 14))


def big():
    return [[("LinkedListQueue", [])] + [("push", [i]) for i in range(50000)] + [("pop", [])] * 50000]


run(__file__, cls="LinkedListQueue", design=True, gen=gen, big=big)
