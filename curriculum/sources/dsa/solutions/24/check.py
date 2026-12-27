import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    head = linked(args[0])
    orig, node = {}, head
    while node:
        orig[id(node)] = node.val
        node = node.next
    out = sol.swapPairs(head)
    seen, node = set(), out
    while node:
        if orig.get(id(node), object()) != node.val or id(node) in seen:
            raise AssertionError("new node, changed value, or a cycle in the output")
        seen.add(id(node))
        node = node.next
    if len(seen) != len(orig):
        raise AssertionError("nodes were lost")
    return linked_vals(out)


def gen(rng):
    return ([rng.randint(0, 9) for _ in range(rng.randint(0, 9))],)


EDGE = [([],), ([1],), ([1, 2],), ([1, 2, 3],), ([5, 5, 5, 5],)]


def big():
    return [(list(range(100)),), (list(range(99)),)]


run(__file__, method="swapPairs", gen=gen, edge=EDGE, big=big, call=call)
