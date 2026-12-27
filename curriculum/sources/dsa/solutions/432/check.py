import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def valid(seq, outs, ref):
    """Replay the operations; each max/min answer must be a key with the extreme count ('' when empty)."""
    cnt = {}
    for (op, a), got in zip(seq, outs):
        if op == "inc":
            cnt[a[0]] = cnt.get(a[0], 0) + 1
        elif op == "dec":
            cnt[a[0]] -= 1
            if not cnt[a[0]]:
                del cnt[a[0]]
        elif op in ("getMaxKey", "getMinKey"):
            if not cnt:
                if got != "":
                    return False
            else:
                want = max(cnt.values()) if op == "getMaxKey" else min(cnt.values())
                if cnt.get(got) != want:
                    return False
    return True


def seq(rng, calls, keys):
    out = [("AllOne", [])]
    cnt = {}
    for _ in range(calls):
        r = rng.random()
        if r < 0.45 or not cnt:
            k = rng.choice(keys)
            out.append(("inc", [k]))
            cnt[k] = cnt.get(k, 0) + 1
        elif r < 0.7:
            k = rng.choice(sorted(cnt))
            out.append(("dec", [k]))
            cnt[k] -= 1
            if not cnt[k]:
                del cnt[k]
        else:
            out.append((rng.choice(["getMaxKey", "getMinKey"]), []))
    return out


def gen(rng):
    return seq(rng, rng.randint(1, 16), ["a", "b", "c"])


def big():
    import random, string
    r = random.Random(432)
    keys = ["".join(r.choice(string.ascii_lowercase) for _ in range(r.randint(1, 10))) for _ in range(5000)]
    return [seq(r, 5 * 10 ** 4, keys), seq(r, 5 * 10 ** 4, keys[:3])]


run(__file__, cls="AllOne", design=True, gen=gen, big=big, validate=valid)
