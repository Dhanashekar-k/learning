import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


class Node:
    def __init__(self, x, next=None, random=None):
        self.val = int(x)
        self.next = next
        self.random = random


def build(pairs):
    nodes = [Node(v) for v, _ in pairs]
    for i, (_, r) in enumerate(pairs):
        if i + 1 < len(nodes):
            nodes[i].next = nodes[i + 1]
        nodes[i].random = nodes[r] if r is not None else None
    return (nodes[0] if nodes else None), nodes


def dump(head):
    nodes, cur = [], head
    while cur:
        nodes.append(cur); cur = cur.next
    pos = {id(x): i for i, x in enumerate(nodes)}
    return nodes, [[x.val, pos[id(x.random)] if x.random is not None else None] for x in nodes]


def call(sol, args):
    head, originals = build(args[0])
    before = dump(head)[1]
    copy_nodes, out = dump(sol.copyRandomList(head))
    orig_ids = {id(x) for x in originals}
    assert not any(id(x) in orig_ids for x in copy_nodes), "the copy shares nodes with the original"
    assert all(x.random is None or id(x.random) not in orig_ids for x in copy_nodes), "a random pointer points into the original"
    assert dump(head)[1] == before, "the original list was not restored"
    return out


def gen(rng):
    n = rng.randint(0, 7)
    return ([[rng.randint(-3, 3), rng.choice([None, rng.randrange(n)]) if n else None] for _ in range(n)],)


EDGE = [([],), ([[5, 0]],), ([[1, 1], [2, 1]],), ([[1, None], [2, None]],), ([[3, None], [3, 0], [3, None]],)]


def big():
    import random
    r = random.Random(307)
    n = 1000
    return [([[r.randint(-10 ** 4, 10 ** 4), r.choice([None, r.randrange(n)])] for _ in range(n)],),
            ([[i, n - 1 - i] for i in range(n)],)]


run(__file__, method="copyRandomList", gen=gen, edge=EDGE, big=big, call=call, ns={"Node": Node})
