import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


class SharedRoot(TreeNode):
    def __deepcopy__(self, memo):
        return self  # the tree is never mutated; sharing avoids deep recursion in the harness copy


def shared_tree(vals):
    root = tree(vals)
    if root is not None:
        root.__class__ = SharedRoot
    return root


def from_loop(kw):
    return [(op, [shared_tree(a[0])] if op == "BSTIterator" else list(a)) for op, a in zip(kw["ops"], kw["args"])]


def seq(rng, vals, n, extra):
    out, left = [("BSTIterator", [shared_tree(vals)])], n
    for _ in range(n + extra):
        op = rng.choice(["next", "hasNext"]) if left else "hasNext"
        if op == "next":
            left -= 1
        out.append((op, []))
    return out


def gen(rng):
    n = rng.randint(1, 8)
    return seq(rng, rand_bst_vals(rng, n, 0, 30), n, rng.randint(0, 4))


def big():
    import random
    r = random.Random(173)
    n = 10 ** 5
    return [seq(r, rand_bst_vals(r, n, 0, 10 ** 6), n, 0), seq(r, chain_tree_vals(n, 1), n, 0)]


run(__file__, cls="BSTIterator", design=True, gen=gen, big=big, from_loop=from_loop, limit=3.0)
