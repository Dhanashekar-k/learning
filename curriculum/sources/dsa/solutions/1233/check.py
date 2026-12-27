import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    paths = set()
    for _ in range(rng.randint(1, 8)):
        depth = rng.randint(1, 3)
        paths.add("/" + "/".join(rng.choice(["a", "b", "ab", "ba"]) for _ in range(depth)))
    paths = list(paths)
    rng.shuffle(paths)
    return (paths,)


def big():
    import random, string
    r = random.Random(1233)
    s = set()
    while len(s) < 40000:
        depth = r.randint(1, 12)
        s.add("/" + "/".join("".join(r.choice("ab") for _ in range(r.randint(1, 6))) for _ in range(depth)))
    s = [p for p in s if len(p) <= 100]
    deep = ["/a" * k for k in range(1, 51)]
    return [(s,), (deep,)]


run(__file__, method="removeSubfolders", gen=gen, edge=[(["/a"],), (["/c/d/e", "/c/d"],), (["/a/b", "/a/bc"],)], big=big, norm=sorted, limit=2.0)
