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
    vals, val = args
    expect = sorted([v for v in vals if v is not None] + [val])
    root = tree(out)
    return inorder(root) == expect if root else expect == []


def call(sol, args):
    return tree_vals(sol.insertIntoBST(tree(args[0]), args[1]))


def gen(rng):
    vals = rand_bst_vals(rng, rng.randint(0, 10), 0, 30)
    present = {v for v in vals if v is not None}
    val = rng.choice([v for v in range(-5, 36) if v not in present])
    return (vals, val)


def big():
    import random
    r = random.Random(701)
    vals = rand_bst_vals(r, 10 ** 4, 0, 10 ** 6)
    return [(vals, 10 ** 6 + 5)]


run(__file__, method="insertIntoBST", gen=gen, edge=[([], 5), ([2], 1)], big=big, call=call, validate=valid)
