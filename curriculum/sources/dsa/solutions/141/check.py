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


def call(sol, args):
    return sol.hasCycle(cyclic(args[0], args[1]))


def gen(rng):
    n = rng.randint(0, 8)
    vals = [rng.randint(-3, 3) for _ in range(n)]
    pos = rng.randint(-1, n - 1) if n else -1
    return (vals, pos)


EDGE = [([], -1), ([1], -1), ([1], 0), ([1, 2], 0), ([1, 2], 1), ([1, 1, 1], -1)]


def big():
    n = 10 ** 4
    return [(list(range(n)), -1), (list(range(n)), 0), (list(range(n)), n - 1), (list(range(n)), n // 2)]


run(__file__, method="hasCycle", gen=gen, edge=EDGE, big=big, call=call,
    from_loop=lambda kw: (kw["head"], kw["pos"]))
