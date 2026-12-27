import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


class Node:
    def __init__(self, data=0, next=None, prev=None):
        self.data, self.next, self.prev = data, next, prev


def dll(vals):
    head = prev = None
    for v in vals:
        node = Node(v, None, prev)
        if prev:
            prev.next = node
        else:
            head = node
        prev = node
    return head


def dll_vals(head):
    out, prev, cur = [], None, head
    while cur:
        assert cur.prev is prev, "broken prev link"
        out.append(cur.data)
        prev, cur = cur, cur.next
    return out


def nth(head, i):
    for _ in range(i):
        head = head.next
    return head


def call(sol, args):
    head = dll(args[0])
    assert sol.insertBeforeGivenNode(nth(head, args[1]), args[2]) is None
    return dll_vals(head)


def gen(rng):
    n = rng.randint(2, 8)
    return ([rng.randint(0, 9) for _ in range(n)], rng.randint(1, n - 1), rng.randint(0, 9))


def big():
    return [(list(range(10 ** 5)), 10 ** 5 - 1, 7)]


run(__file__, method='insertBeforeGivenNode', gen=gen, edge=[([4, 5], 1, 0), ([1, 2, 3], 2, 7)], big=big, call=call, ns={"Node": Node}, from_loop=lambda kw: (kw["head"], kw["index"], kw["X"]))
