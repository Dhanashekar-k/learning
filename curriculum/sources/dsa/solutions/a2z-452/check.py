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
    return sol.findPairsWithGivenSum(args[0], dll(args[1]))


def gen(rng):
    return (rng.randint(0, 20), sorted(rng.sample(range(0, 15), rng.randint(1, 8))))


def big():
    return [(10 ** 5, list(range(10 ** 5)))]


run(__file__, method="findPairsWithGivenSum", gen=gen, edge=[(3, [3]), (20, [1, 2])], big=big, call=call, ns={"Node": Node})
