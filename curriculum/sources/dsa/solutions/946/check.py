import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 6)
    pushed = rng.sample(range(10), n)
    if rng.random() < 0.5:                      # a valid pop order from a random simulation
        st, out, i = [], [], 0
        while len(out) < n:
            if i < n and (not st or rng.random() < 0.5):
                st.append(pushed[i]); i += 1
            else:
                out.append(st.pop())
        popped = out
    else:
        popped = rng.sample(pushed, n)
    return (pushed, popped)


EDGE = [([1], [1]), ([1, 2], [1, 2]), ([1, 2], [2, 1]), ([1, 2, 3], [3, 1, 2]), ([1, 2, 3], [2, 3, 1])]


def big():
    n = 1000
    p = list(range(n))
    return [(p, p[::-1]), (p, p), (p, p[1:] + p[:1])]


run(__file__, method="validateStackSequences", gen=gen, edge=EDGE, big=big)
