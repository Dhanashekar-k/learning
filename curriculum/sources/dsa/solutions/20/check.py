import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    if rng.random() < 0.4:                      # build a valid string, maybe corrupt it
        s, open_ = [], []
        for _ in range(rng.randint(1, 8)):
            if open_ and rng.random() < 0.5:
                s.append({"(": ")", "[": "]", "{": "}"}[open_.pop()])
            else:
                c = rng.choice("([{"); s.append(c); open_.append(c)
        while open_:
            s.append({"(": ")", "[": "]", "{": "}"}[open_.pop()])
        if rng.random() < 0.3:
            s[rng.randrange(len(s))] = rng.choice("()[]{}")
        return ("".join(s),)
    return ("".join(rng.choice("()[]{}") for _ in range(rng.randint(1, 8))),)


EDGE = [("(",), (")",), ("()",), ("([)]",), ("{[]}",), ("((",), ("){",), ("([]{})",)]


def big():
    n = 10 ** 4
    return [("(" * (n // 2) + ")" * (n // 2),), ("()" * (n // 2),), ("(" * n,), ("{[" * (n // 4) + "]}" * (n // 4),)]


run(__file__, method="isValid", gen=gen, edge=EDGE, big=big)
