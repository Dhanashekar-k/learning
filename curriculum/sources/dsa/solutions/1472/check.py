import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def sequence(rng, calls, max_steps):
    seq = [("BrowserHistory", ["home"])]
    for i in range(calls):
        r = rng.random()
        if r < 0.4:
            seq.append(("visit", [f"u{i}"]))
        elif r < 0.7:
            seq.append(("back", [rng.randint(1, max_steps)]))
        else:
            seq.append(("forward", [rng.randint(1, max_steps)]))
    return seq


def gen(rng):
    return sequence(rng, rng.randint(1, 12), 4)


EDGE = [[("BrowserHistory", ["a"]), ("back", [100]), ("forward", [100])],
        [("BrowserHistory", ["a"]), ("visit", ["b"]), ("back", [1]), ("visit", ["c"]), ("forward", [1]), ("back", [1])]]


def big():
    import random
    r = random.Random(1472)
    return [sequence(r, 5000, 100), [("BrowserHistory", ["h"])] + [("visit", [f"p{i}"]) for i in range(5000)]]


run(__file__, cls="BrowserHistory", design=True, gen=gen, edge=EDGE, big=big)
