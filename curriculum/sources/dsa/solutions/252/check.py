import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    iv = []
    for _ in range(rng.randint(0, 5)):
        s = rng.randint(0, 20)
        iv.append([s, s + rng.randint(1, 5)])
    if rng.random() < 0.4:      # many disjoint cases too
        x, iv = 0, []
        for _ in range(rng.randint(1, 6)):
            s = x + rng.randint(0, 3)
            e = s + rng.randint(1, 3)
            iv.append([s, e])
            x = e
        rng.shuffle(iv)
    return (iv,)


EDGE = [([],), ([[1, 2]],), ([[5, 10], [10, 15]],), ([[1, 5], [2, 3]],), ([[1, 2], [1, 2]],), ([[0, 10 ** 6]],)]


def big():
    import random
    r = random.Random(379)
    ok = [[2 * i, 2 * i + 2] for i in range(10 ** 4)]
    r.shuffle(ok)
    bad = [x[:] for x in ok]
    bad[r.randrange(len(bad))][1] += 1
    return [(ok,), (bad,)]


run(__file__, method="canAttendMeetings", gen=gen, edge=EDGE, big=big)
