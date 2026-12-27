import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, calls, queries, chain=False):
    out = [("ThroneInheritance", ["p0"])]
    people, alive = ["p0"], ["p0"]
    q = 0
    for _ in range(calls):
        r = rng.random()
        if r < 0.6:
            name = "p%d" % len(people)
            par = people[-1] if chain else rng.choice(people)
            people.append(name)
            alive.append(name)
            out.append(("birth", [par, name]))
        elif r < 0.85 and alive:
            x = alive.pop(rng.randrange(len(alive)))
            out.append(("death", [x]))
        elif q < queries:
            q += 1
            out.append(("getInheritanceOrder", []))
    out.append(("getInheritanceOrder", []))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 14), 4)


def big():
    import random
    r = random.Random(1600)
    deep = [("ThroneInheritance", ["p0"])] + [("birth", ["p%d" % i, "p%d" % (i + 1)]) for i in range(10 ** 5 - 1)] + [("getInheritanceOrder", [])] * 10
    return [seq(r, 10 ** 5, 9), deep]


run(__file__, cls="ThroneInheritance", design=True, gen=gen, big=big)
