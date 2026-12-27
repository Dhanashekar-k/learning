import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, 8), rng.randint(1, 8))


# largest inputs that respect the answer bound of 2·10^9
run(__file__, method="uniquePaths", gen=gen, edge=[(1, 1), (1, 5), (5, 1)], big=lambda: [(100, 7), (17, 17), (100, 1)])
