import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    parts = [rng.choice(["a", "b", ".", "..", "...", ""]) for _ in range(rng.randint(1, 6))]
    return ("/" + "/".join(parts) + rng.choice(["", "/"]),)


def big():
    return [("/" + "/".join(["d%d" % i, ".."][i % 3 == 2] for i in range(600)),), ("/" + "/".join(["a"] * 1000),)]


run(__file__, method="simplifyPath", gen=gen, edge=[("/../",), ("/.../a/../b",), ("/",)], big=big, limit=3.0)
