import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def build(listA, listB, skipA, skipB):
    shared = linked(listA[skipA:])
    a_head = shared
    for v in reversed(listA[:skipA]):
        a_head = ListNode(v, a_head)
    b_head = shared
    for v in reversed(listB[:skipB]):
        b_head = ListNode(v, b_head)
    return a_head, b_head


def call(sol, args):
    a, b = build(*args)
    node = sol.getIntersectionNode(a, b)
    return None if node is None else node.val


def from_loop(kw):
    return (kw["listA"], kw["listB"], kw["skipA"], kw["skipB"])


def gen(rng):
    tail = [rng.randint(10, 19) for _ in range(rng.randint(0, 3))]
    a = [rng.randint(0, 9) for _ in range(rng.randint(0, 3))]
    b = [rng.randint(0, 9) for _ in range(rng.randint(0, 3))]
    if not a and not tail:
        a = [1]
    if not b and not tail:
        b = [2]
    return (a + tail, b + tail, len(a), len(b))


def big():
    tail = list(range(10000))
    return [(list(range(20000)) + tail, list(range(5000)) + tail, 20000, 5000)]


run(__file__, method="getIntersectionNode", gen=gen, edge=[([1], [1], 0, 0), ([2, 6, 4], [1, 5], 3, 2)], big=big, call=call, from_loop=from_loop)
