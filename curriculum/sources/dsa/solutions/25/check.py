import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    head = linked(args[0])
    orig, node = {}, head
    while node:
        orig[id(node)] = (node, node.val)
        node = node.next
    out = sol.reverseKGroup(head, args[1])
    seen, node = set(), out
    while node:
        if id(node) not in orig or orig[id(node)][1] != node.val or id(node) in seen:
            raise AssertionError("new node, changed value, or a cycle in the output")
        seen.add(id(node))
        node = node.next
    if len(seen) != len(orig):
        raise AssertionError("nodes were lost")
    return linked_vals(out)


def gen(rng):
    n = rng.randint(1, 12)
    return ([rng.randint(0, 9) for _ in range(n)], rng.randint(1, n))


EDGE = [([1], 1), ([1, 2], 2), ([1, 2, 3], 2), ([1, 2, 3, 4, 5, 6], 6), ([7, 7, 7], 1)]


def big():
    return [(list(range(5000)), 2), (list(range(5000)), 4999), (list(range(5000)), 5000), (list(range(5000)), 1)]


sys.setrecursionlimit(20000)
run(__file__, method="reverseKGroup", gen=gen, edge=EDGE, big=big, call=call)
