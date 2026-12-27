import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    g = rng.randint(1, 3)
    if rng.random() < 0.5:                        # build a valid hand, sometimes broken
        hand = []
        for _ in range(rng.randint(1, 3)):
            s = rng.randint(0, 5)
            hand += list(range(s, s + g))
        if rng.random() < 0.3:
            hand[rng.randrange(len(hand))] += rng.choice([-1, 1, 2])
    else:
        hand = [rng.randint(0, 6) for _ in range(rng.randint(1, 9))]
    rng.shuffle(hand)
    return (hand, g)


def big():
    import random
    r = random.Random(846)
    hand = []
    while len(hand) < 10 ** 4:
        s = r.randint(0, 10 ** 9 - 100)
        hand += list(range(s, s + 100))
    hand = hand[:10 ** 4]
    r.shuffle(hand)
    dense = [i // 10 for i in range(10 ** 4)]     # 1000 values with 10 copies each
    return [(hand, 100), (dense, 10), (list(range(10 ** 4)), 10 ** 4)]


run(__file__, method="isNStraightHand", gen=gen, edge=[([1], 1), ([8, 10, 12], 3), ([1, 1, 2, 2, 3, 3], 3)], big=big)
