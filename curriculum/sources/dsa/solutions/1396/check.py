import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def close(seq, outs, ref):
    return len(outs) == len(ref) and all(
        (a is None and b is None) or (a is not None and b is not None and math.isclose(a, b, rel_tol=1e-9))
        for a, b in zip(outs, ref))


def seq(rng, calls, ids, stations):
    out = [("UndergroundSystem", [])]
    t = 0
    inside, done = {}, set()
    for _ in range(calls):
        t += rng.randint(0, 5)
        r = rng.random()
        free = [i for i in range(1, ids + 1) if i not in inside]
        if free and (r < 0.4 or not inside):
            i, s = rng.choice(free), rng.choice(stations)
            inside[i] = s
            out.append(("checkIn", [i, s, t]))
        elif inside and r < 0.8:
            i = rng.choice(sorted(inside))
            e = rng.choice(stations)
            done.add((inside.pop(i), e))
            out.append(("checkOut", [i, e, t]))
        elif done:
            s, e = rng.choice(sorted(done))
            out.append(("getAverageTime", [s, e]))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 14), 3, ["A", "B", "C"])


def big():
    import random
    r = random.Random(1396)
    return [seq(r, 2 * 10 ** 4, 50, ["S%d" % i for i in range(20)])]


run(__file__, cls="UndergroundSystem", design=True, gen=gen, big=big, validate=close)
