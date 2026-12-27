import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    R, C = rng.randint(1, 3), rng.randint(1, 3)
    board = [[rng.choice("ab") for _ in range(C)] for _ in range(R)]
    words = sorted({"".join(rng.choice("abc") for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(1, 6))})
    return (board, words)


EDGE = [([["a"]], ["a", "b"]), ([["a", "a"]], ["aaa", "aa"]), ([["a", "b"], ["c", "d"]], ["abcb"]), ([["a", "b"], ["c", "d"]], ["ab", "abdc", "cdba", "acdb", "x"])]


def big():
    import random, string
    r = random.Random(212)
    board = [[r.choice(string.ascii_lowercase) for _ in range(12)] for _ in range(12)]
    words = list({"".join(r.choice(string.ascii_lowercase) for _ in range(r.randint(1, 10))) for _ in range(30000)})
    paths = []                                    # plant words that really are on the board
    for _ in range(200):
        rr, cc, w = r.randrange(12), r.randrange(12), []
        seen = set()
        for _ in range(r.randint(1, 10)):
            if (rr, cc) in seen:
                break
            seen.add((rr, cc))
            w.append(board[rr][cc])
            dr, dc = r.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
            rr, cc = min(11, max(0, rr + dr)), min(11, max(0, cc + dc))
        paths.append("".join(w))
    small = [[r.choice("ab") for _ in range(12)] for _ in range(12)]
    small_words = list({"".join(r.choice("ab") for _ in range(r.randint(1, 10))) for _ in range(3000)})
    return [(board, list(set(words + paths))), (small, small_words)]


run(__file__, method="findWords", gen=gen, edge=EDGE, big=big, norm=sorted, limit=3.0)
