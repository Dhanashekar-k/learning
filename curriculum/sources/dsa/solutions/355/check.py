import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def sequence(rng, calls, users):
    seq, tid = [("Twitter", [])], 0
    for _ in range(calls):
        r = rng.random()
        u = rng.randint(1, users)
        if r < 0.4:
            seq.append(("postTweet", [u, tid]))
            tid += 1
        elif r < 0.65:
            seq.append(("getNewsFeed", [u]))
        elif r < 0.85:
            seq.append(("follow", [u, rng.randint(1, users)]))
        else:
            seq.append(("unfollow", [u, rng.randint(1, users)]))
    return seq


def gen(rng):
    return sequence(rng, rng.randint(1, 25), 3)


EDGE = [[("Twitter", []), ("getNewsFeed", [1])], [("Twitter", []), ("follow", [1, 1]), ("postTweet", [1, 7]), ("getNewsFeed", [1]), ("unfollow", [1, 1]), ("getNewsFeed", [1])]]


def big():
    import random
    r = random.Random(355)
    return [sequence(r, 3 * 10 ** 4, 50), sequence(r, 3 * 10 ** 4, 500)]


run(__file__, cls="Twitter", design=True, gen=gen, edge=EDGE, big=big)
