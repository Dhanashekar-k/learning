import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *

OPS = ["insertFront", "insertLast", "deleteFront", "deleteLast", "getFront", "getRear", "isEmpty", "isFull"]


def seq(rng, k, calls):
    out = [("MyCircularDeque", [k])]
    for _ in range(calls):
        op = rng.choice(OPS)
        out.append((op, [rng.randint(0, 1000)] if op.startswith("insert") else []))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 4), rng.randint(1, 16))


def big():
    import random
    r = random.Random(641)
    return [seq(r, 1000, 2000), seq(r, 1, 2000)]


run(__file__, cls="MyCircularDeque", design=True, gen=gen, big=big)
