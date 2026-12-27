import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


import harness
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))


def accept(seq, out, ref):
    if not isinstance(out, list) or len(out) != len(ref):
        return False
    bag = Counter()
    for (op, a), got, want in zip(seq, out, ref):
        if op == "getRandom":
            if bag[got] <= 0:
                return False
            continue
        if got != want:
            return False
        if op == "insert":
            bag[a[0]] += 1
        elif op == "remove" and bag[a[0]] > 0:
            bag[a[0]] -= 1
    return True


def gen(rng):
    seq, bag = [("RandomizedCollection", [])], Counter()
    for _ in range(rng.randint(1, 14)):
        r = rng.random()
        if sum(bag.values()) and r < 0.25:
            seq.append(("getRandom", []))
        elif r < 0.65:
            v = rng.randint(-2, 2)
            seq.append(("insert", [v]))
            bag[v] += 1
        else:
            v = rng.randint(-2, 2)
            seq.append(("remove", [v]))
            if bag[v]:
                bag[v] -= 1
    return seq


def big():
    import random
    r = random.Random(381)
    seq, present = [("RandomizedCollection", [])], []
    for _ in range(2 * 10 ** 5):
        x = r.random()
        if present and x < 0.3:
            seq.append(("getRandom", []))
        elif x < 0.7:
            v = r.randint(-100, 100)
            seq.append(("insert", [v]))
            present.append(v)
        elif present:
            seq.append(("remove", [present.pop(r.randrange(len(present)))]))
    return [seq]


run(__file__, cls="RandomizedCollection", design=True, gen=gen, big=big, validate=accept)

for name, code in harness.approaches(os.path.join(HERE, "solutions.md")):
    K = harness.load(code, f"381:{name}", "RandomizedCollection")
    c = K()
    for v in (10, 10, 20, 30, 30, 40):
        c.insert(v)
    c.remove(30)
    c.remove(40)
    counts = Counter(c.getRandom() for _ in range(20000))
    shares = {k: n / 20000 for k, n in counts.items()}
    want = {10: 0.5, 20: 0.25, 30: 0.25}
    if set(shares) != set(want) or any(abs(shares[k] - want[k]) > 0.03 for k in want):
        print(f"FAIL 381 weights ({name}): {shares}")
        sys.exit(1)
print("OK 381 weights: 10, 20, 30 drawn about 50%, 25%, 25% of 20000 times (counts 2, 1, 1)")
