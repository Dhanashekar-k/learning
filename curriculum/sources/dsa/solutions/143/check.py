import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    head = linked(args[0])
    nodes, cur = [], head
    while cur:
        nodes.append(cur); cur = cur.next
    assert sol.reorderList(head) is None
    out, cur, seen = [], head, set()
    while cur:
        assert id(cur) not in seen, "cycle in the result"
        seen.add(id(cur)); out.append(cur.val); cur = cur.next
    assert len(seen) == len(nodes) and seen == {id(x) for x in nodes}, "nodes were replaced or lost"
    return out


def gen(rng):
    return ([rng.randint(1, 9) for _ in range(rng.randint(1, 9))],)


EDGE = [([1],), ([1, 2],), ([1, 2, 3],), ([7, 7, 7, 7],), ([1000] * 5,)]


def big():
    # the brute force is quadratic, so only the two linear approaches are timed (brute is never timed)
    return [(list(range(1, 5 * 10 ** 4 + 1)),), ([5] * (5 * 10 ** 4 - 1),)]


run(__file__, method="reorderList", gen=gen, edge=EDGE, big=big, call=call)
