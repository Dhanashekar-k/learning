import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


class Node:
    def __init__(self, data=0):
        self.data, self.next, self.bottom = data, None, None


def build(lists):
    heads = []
    for col in lists:
        head = None
        for v in reversed(col):
            n = Node(v)
            n.bottom = head
            head = n
        heads.append(head)
    for a, b in zip(heads, heads[1:]):
        a.next = b
    return heads[0]


def call(sol, args):
    out, cur = [], sol.flatten(build(args[0]))
    while cur:
        assert cur.next is None, "next pointer left set"
        out.append(cur.data)
        cur = cur.bottom
    return out


def gen(rng):
    return ([sorted(rng.randint(0, 9) for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(1, 4))],)


def big():
    import random
    r = random.Random(612)
    return [([sorted(r.randint(0, 10 ** 5) for _ in range(20)) for _ in range(50)],)]


run(__file__, method="flatten", gen=gen, edge=[([[1]],), ([[2, 2], [2]],)], big=big, call=call, ns={"Node": Node},
    from_loop=lambda kw: (kw["lists"],))
