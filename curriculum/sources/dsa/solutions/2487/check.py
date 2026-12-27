import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import random
from harness import *

HERE = os.path.dirname(os.path.abspath(__file__))


def call(sol, args):
    return linked_vals(sol.removeNodes(linked(args[0])))


def expected(vals):
    out, best = [], 0
    for v in reversed(vals):
        if v >= best:
            out.append(v)
            best = v
    return out[::-1]


def gen(rng):
    return ([rng.randint(1, 6) for _ in range(rng.randint(1, 10))],)


# the compiled-only recursive version: run it on small inputs against a direct definition
sec = dict(md_sections(open(os.path.join(HERE, "solutions.md")).read()))
ns = {"ListNode": ListNode}
exec(python_blocks(sec["Why the recursive version is not used"])[0], ns)
r = random.Random(2487)
for _ in range(300):
    vals = gen(r)[0]
    got = linked_vals(ns["remove_nodes_recursive"](linked(vals)))
    if got != expected(vals):
        print(f"FAIL 2487: recursive version gave {got} on {vals}, expected {expected(vals)}")
        sys.exit(1)

EDGE = [([7],), ([1, 1, 1, 1],), ([1, 2, 3, 4],), ([4, 3, 2, 1],), ([10 ** 5, 1, 10 ** 5],)]


def big():
    rr = random.Random(397)
    n = 10 ** 5
    return [([rr.randint(1, 10 ** 5) for _ in range(n)],), (list(range(1, n + 1)),), (list(range(n, 0, -1)),), ([5] * n,)]


run(__file__, method="removeNodes", gen=gen, edge=EDGE, big=big, call=call)
