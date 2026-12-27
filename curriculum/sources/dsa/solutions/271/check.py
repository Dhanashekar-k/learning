import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *

ALPHA = [chr(i) for i in range(256)]
TRICKY = "#,\\0123456789"


def gen(rng):
    k = rng.randint(1, 6)
    strs = []
    for _ in range(k):
        pool = TRICKY if rng.random() < 0.7 else ALPHA
        strs.append("".join(rng.choice(pool) for _ in range(rng.randint(0, 5))))
    return (strs,)


def roundtrip(codec, args):
    return codec.decode(codec.encode(args[0]))


def exact(args, out, ref):
    return out == args[0] and ref == args[0]


EDGE = [([""],), (["", ""],), (["#"],), (["3#ab"],), (["\\"],), (["\\,", ","],), (["".join(ALPHA)],), (["0" * 200],)]


def big():
    import random
    r = random.Random(167)
    return [(["".join(r.choice(ALPHA) for _ in range(200)) for _ in range(200)],), ([""] * 200,), (["#" * 200] * 200,)]


run(__file__, cls="Codec", method="encode", gen=gen, edge=EDGE, big=big, call=roundtrip, validate=exact)
