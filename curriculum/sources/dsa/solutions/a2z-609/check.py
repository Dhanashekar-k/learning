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


def call(sol, args):
    return dll_vals(sol.deleteAllOccurOfX(dll(args[0]), args[1]))


def gen(rng):
    return ([rng.randint(0, 3) for _ in range(rng.randint(0, 9))], rng.randint(0, 3))


def big():
    return [([i % 3 for i in range(10 ** 5)], 1)]


run(__file__, method="deleteAllOccurOfX", gen=gen, edge=[([7, 7], 7), ([], 1), ([1, 2], 5)], big=big, call=call, ns={"Node": Node})
