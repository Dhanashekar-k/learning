import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


class Node:
    def __init__(self, val=0, neighbors=None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []


def build(adj):
    if not adj:
        return None, []
    nodes = [Node(i + 1) for i in range(len(adj))]
    for i, nb in enumerate(adj):
        nodes[i].neighbors = [nodes[j - 1] for j in nb]
    return nodes[0], nodes


def call(sol, args):
    start, originals = build(args[0])
    out = sol.cloneGraph(start)
    if out is None:
        return []
    orig_ids = {id(x) for x in originals}
    seen, stack, by_val = {out}, [out], {}
    while stack:
        x = stack.pop()
        if id(x) in orig_ids:
            raise AssertionError("the copy shares a node with the original")
        by_val[x.val] = x
        for y in x.neighbors:
            if y not in seen:
                seen.add(y)
                stack.append(y)
    return [[y.val for y in by_val[v].neighbors] for v in range(1, len(by_val) + 1)]


def connected_graph(rng, n, extra):
    edges = set()
    for v in range(2, n + 1):
        u = rng.randint(1, v - 1)
        edges.add((u, v))
    for _ in range(extra):
        a, b = rng.sample(range(1, n + 1), 2) if n > 1 else (1, 1)
        if a != b:
            edges.add((min(a, b), max(a, b)))
    adj = [[] for _ in range(n)]
    for a, b in sorted(edges):
        adj[a - 1].append(b)
        adj[b - 1].append(a)
    return adj


def gen(rng):
    n = rng.randint(0, 7)
    return (connected_graph(rng, n, rng.randint(0, 6)) if n else [],)


EDGE = [([],), ([[]],), ([[2], [1]],), ([[2, 3], [1, 3], [1, 2]],)]


def big():
    import random
    r = random.Random(133)
    full = [[j for j in range(1, 101) if j != i] for i in range(1, 101)]
    return [(connected_graph(r, 100, 300),), (full,)]


run(__file__, method="cloneGraph", gen=gen, edge=EDGE, big=big, call=call, ns={"Node": Node},
    from_loop=lambda kw: (kw["adjList"],))
