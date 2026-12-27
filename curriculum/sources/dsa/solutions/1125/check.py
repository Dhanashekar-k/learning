import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def valid(args, out, ref):
    skills, people = args
    if len(out) != len(ref) or len(set(out)) != len(out) or not all(0 <= i < len(people) for i in out):
        return False
    return set(skills) <= set().union(*(people[i] for i in out))


def gen(rng):
    S = rng.randint(1, 4)
    skills = [f"s{i}" for i in range(S)]
    people = [[s for s in skills if rng.random() < 0.4] for _ in range(rng.randint(1, 7))]
    missing = set(skills) - set().union(*people)
    if missing:
        people.append(sorted(missing))
    return (skills, people)


def big():
    import random
    r = random.Random(1125)
    skills = [f"k{i}" for i in range(16)]
    people = [r.sample(skills, r.randint(1, 3)) for _ in range(60)]
    missing = set(skills) - set().union(*people)
    if missing:
        people[-1] = sorted(missing)
    singles = [[s] for s in skills] + [r.sample(skills, 2) for _ in range(44)]
    return [(skills, people), (skills, singles)]


run(__file__, method="smallestSufficientTeam", gen=gen, edge=[(["a"], [["a"]]), (["a", "b"], [[], ["a", "b"]])], big=big, validate=valid, limit=6.0)
