import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *

AIRPORTS = ["JFK", "AAA", "BBB", "CCC"]


def walk(rng, steps, names):
    cur, tickets = "JFK", []
    for _ in range(steps):
        nxt = rng.choice([a for a in names if a != cur])
        tickets.append([cur, nxt])
        cur = nxt
    rng.shuffle(tickets)
    return (tickets,)


def gen(rng):
    return walk(rng, rng.randint(1, 7), AIRPORTS)


def big():
    import random
    r = random.Random(332)
    names = ["JFK"] + ["A%02d" % i for i in range(30)]
    return [walk(r, 300, names), walk(r, 300, AIRPORTS)]


run(__file__, method="findItinerary", gen=gen, edge=[([["JFK", "AAA"]],), ([["JFK", "BBB"], ["BBB", "JFK"], ["JFK", "BBB"]],)], big=big)
