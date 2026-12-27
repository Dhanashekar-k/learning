import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def seq(rng, nfoods, ncuis, calls, rmax):
    foods = ["f%05d" % i for i in range(nfoods)]
    rng.shuffle(foods)
    cuis = ["c%d" % rng.randrange(ncuis) for _ in foods]
    out = [("FoodRatings", [foods, cuis, [rng.randint(1, rmax) for _ in foods]])]
    present = sorted(set(cuis))
    for _ in range(calls):
        if rng.random() < 0.5:
            out.append(("changeRating", [rng.choice(foods), rng.randint(1, rmax)]))
        else:
            out.append(("highestRated", [rng.choice(present)]))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 5), rng.randint(1, 2), rng.randint(1, 10), 4)


def big():
    import random
    r = random.Random(2353)
    return [seq(r, 2 * 10 ** 4, 50, 2 * 10 ** 4, 10 ** 8), seq(r, 2 * 10 ** 4, 1, 2 * 10 ** 4, 10)]


run(__file__, cls="FoodRatings", design=True, gen=gen, big=big)
