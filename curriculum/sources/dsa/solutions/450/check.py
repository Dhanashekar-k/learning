import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def inorder(root):
    out, st, cur = [], [], root
    while cur or st:
        while cur:
            st.append(cur)
            cur = cur.left
        cur = st.pop()
        out.append(cur.val)
        cur = cur.right
    return out


def valid(args, out, ref):
    vals, key = args
    expect = sorted(v for v in vals if v is not None and v != key)
    root = tree(out)
    return inorder(root) == expect


def call(sol, args):
    return tree_vals(sol.deleteNode(tree(args[0]), args[1]))


def gen(rng):
    vals = rand_bst_vals(rng, rng.randint(0, 10), 0, 20)
    present = [v for v in vals if v is not None]
    return (vals, rng.choice(present + [21]) if present else 0)


def big():
    import random
    r = random.Random(450)
    vals = rand_bst_vals(r, 10 ** 4, 0, 10 ** 6)
    return [(vals, vals[0])]


run(__file__, method="deleteNode", gen=gen, edge=[([], 0), ([5], 5), ([2, 1], 2)], big=big, call=call, validate=valid)
