import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def preorder_of(vals):
    out, st = [], [tree(vals)]
    while st:
        x = st.pop()
        if x:
            out.append(x.val)
            st += [x.right, x.left]
    return out


def call(sol, args):
    return tree_vals(sol.bstFromPreorder(list(args[0])))


def gen(rng):
    return (preorder_of(rand_bst_vals(rng, rng.randint(1, 10), 0, 50)),)


def big():
    import random
    r = random.Random(1008)
    return [(preorder_of(rand_bst_vals(r, 100, 0, 1000)),), (list(range(1, 101)),)]


run(__file__, method="bstFromPreorder", gen=gen, edge=[([5],), ([3, 2, 1],)], big=big, call=call)
