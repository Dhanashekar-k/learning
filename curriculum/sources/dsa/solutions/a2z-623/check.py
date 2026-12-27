import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def cyclic(vals, pos):
    head = linked(vals)
    if pos >= 0:
        nodes, cur = [], head
        while cur:
            nodes.append(cur)
            cur = cur.next
        nodes[-1].next = nodes[pos]
    return head


def index_of(head, node):
    i, cur = 0, head
    while cur is not node:
        cur = cur.next
        i += 1
    return i


def cyc_gen(rng):
    n = rng.randint(1, 8)
    return ([rng.randint(0, 9) for _ in range(n)], rng.randint(-1, n - 1))


def call(sol, args):
    return sol.lengthOfLoop(cyclic(*args))


def big():
    return [(list(range(10 ** 5)), 3), (list(range(10 ** 5)), -1)]


run(__file__, method="lengthOfLoop", gen=cyc_gen, edge=[([7], 0), ([1, 2, 3], -1)], big=big, call=call, from_loop=lambda kw: (kw["head"], kw["pos"]))
