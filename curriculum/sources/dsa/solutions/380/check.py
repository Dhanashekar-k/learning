import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from collections import Counter
import harness
from harness import *

HERE = os.path.dirname(os.path.abspath(__file__))


def accept(seq, out, ref):
    """Exact match except getRandom, which must return an element present at that moment."""
    if not isinstance(out, list) or len(out) != len(ref):
        return False
    present = set()
    for (op, a), got, want in zip(seq, out, ref):
        if op == "getRandom":
            if got not in present:
                return False
            continue
        if got != want:
            return False
        if op == "insert":
            present.add(a[0])
        elif op == "remove":
            present.discard(a[0])
    return True


def gen(rng):
    seq, present = [("RandomizedSet", [])], set()
    for _ in range(rng.randint(1, 14)):
        r = rng.random()
        if present and r < 0.25:
            seq.append(("getRandom", []))
        elif r < 0.65:
            v = rng.randint(-3, 3)
            seq.append(("insert", [v]))
            present.add(v)
        else:
            v = rng.randint(-3, 3)
            seq.append(("remove", [v]))
            present.discard(v)
    return seq


EDGE = [[("RandomizedSet", []), ("remove", [0])], [("RandomizedSet", []), ("insert", [1]), ("remove", [1]), ("insert", [1]), ("getRandom", [])]]


def big():
    import random
    r = random.Random(380)
    seq, present = [("RandomizedSet", [])], []
    for _ in range(2 * 10 ** 5):
        x = r.random()
        if present and x < 0.3:
            seq.append(("getRandom", []))
        elif x < 0.7:
            v = r.randint(-2 ** 31, 2 ** 31 - 1)
            seq.append(("insert", [v]))
            present.append(v)
        elif present:
            seq.append(("remove", [present.pop(r.randrange(len(present)))]))
    return [seq]


run(__file__, cls="RandomizedSet", design=True, gen=gen, edge=EDGE, big=big, validate=accept)

# uniformity: 20000 draws from {10, 20, 30, 40, 50} after inserts and removals
for name, code in harness.approaches(os.path.join(HERE, "solutions.md")):
    K = harness.load(code, f"380:{name}", "RandomizedSet")
    s = K()
    for v in (10, 20, 30, 40, 50, 60, 70):
        s.insert(v)
    s.remove(20)
    s.remove(70)
    s.insert(20)
    counts = Counter(s.getRandom() for _ in range(20000))
    shares = {k: c / 20000 for k, c in counts.items()}
    if set(shares) != {10, 20, 30, 40, 50, 60} or not all(0.13 <= p <= 0.2 for p in shares.values()):
        print(f"FAIL 380 uniformity ({name}): {shares}")
        sys.exit(1)
print("OK 380 uniformity: 6 elements, each drawn 13%-20% of 20000 times (expected 16.7%)")
