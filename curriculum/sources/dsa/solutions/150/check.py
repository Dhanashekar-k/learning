import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def build(rng, depth):
    """A random valid postfix expression as tokens, with its exact value (never divides by zero)."""
    if depth == 0 or rng.random() < 0.3:
        v = rng.randint(-9, 9)
        return [str(v)], v
    lt, a = build(rng, depth - 1)
    rt, b = build(rng, depth - 1)
    op = rng.choice("+-*/")
    if op == "/" and b == 0:
        op = "+"
    if op == "+":
        v = a + b
    elif op == "-":
        v = a - b
    elif op == "*":
        v = a * b
    else:
        q = abs(a) // abs(b); v = q if (a >= 0) == (b > 0) else -q
    return lt + rt + [op], v


def gen(rng):
    return (build(rng, rng.randint(0, 3))[0],)


EDGE = [(["5"],), (["-7", "2", "/"],), (["7", "-2", "/"],), (["-7", "-2", "/"],), (["3", "-4", "-"],), (["0", "3", "/"],), (["-200", "200", "*"],)]


def big():
    n = 4999
    chain = ["1"] + ["1", "+"] * n                     # left-deep: the stack stays small
    right = ["1"] * (n + 1) + ["+"] * n                # right-deep: the stack grows to n + 1
    return [(chain,), (right,)]


run(__file__, method="evalRPN", gen=gen, edge=EDGE, big=big)
