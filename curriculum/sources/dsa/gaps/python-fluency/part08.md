# Python fluency, Part 8: the standard-library toolbox

```python
import itertools, functools, math, operator, random, string, sys, os, io, time, bisect, heapq, collections
from itertools import accumulate, combinations, permutations, product, groupby, chain, pairwise
from functools import cache, lru_cache, cmp_to_key, reduce
from collections import deque, defaultdict, Counter, OrderedDict
from heapq import heappush, heappop, heapify
from bisect import bisect_left, bisect_right, insort
from math import gcd, inf, isqrt, comb
# The import block a competitive-programming file usually starts with. LeetCode pre-imports most of these.
```

## 8.1 `itertools`

All of these return lazy iterators; wrap them in `list(...)` to see or reuse the values.

```python
from itertools import (accumulate, combinations, combinations_with_replacement, permutations,
                       product, groupby, chain, pairwise, islice, count, zip_longest, repeat)
import operator

a = [3, 1, 4, 1]
assert list(accumulate(a)) == [3, 4, 8, 9]                       # running sums
assert list(accumulate(a, initial=0)) == [0, 3, 4, 8, 9]          # 3.8+: leading 0, length n + 1 (prefix sums)
assert list(accumulate(a, max)) == [3, 3, 4, 4]                   # running maximum
assert list(accumulate(a, operator.mul)) == [3, 3, 12, 12]        # running product

assert list(combinations("abc", 2)) == [("a", "b"), ("a", "c"), ("b", "c")]   # order inside does not matter
assert list(permutations("abc", 2))[:3] == [("a", "b"), ("a", "c"), ("b", "a")]  # order matters
assert len(list(permutations("abc"))) == 6
assert len(list(permutations("aab"))) == 6                         # duplicates are NOT merged
assert len(set(permutations("aab"))) == 3
assert list(combinations_with_replacement("ab", 2)) == [("a", "a"), ("a", "b"), ("b", "b")]
assert list(product([0, 1], repeat=2)) == [(0, 0), (0, 1), (1, 0), (1, 1)]   # nested loops in one
assert list(product("ab", [1, 2])) == [("a", 1), ("a", 2), ("b", 1), ("b", 2)]

runs = [(k, len(list(g))) for k, g in groupby("aaabccdd")]        # groups CONSECUTIVE equal items
assert runs == [("a", 3), ("b", 1), ("c", 2), ("d", 2)]
assert [k for k, _ in groupby("abab")] == ["a", "b", "a", "b"]    # not grouped globally: sort first if you need that
assert [k for k, _ in groupby(sorted("abab"))] == ["a", "b"]
words = ["ant", "bee", "ape"]
assert [(k, list(g)) for k, g in groupby(sorted(words), key=lambda w: w[0])] == [("a", ["ant", "ape"]), ("b", ["bee"])]
g_items = groupby("aab")
k1, g1 = next(g_items)
k2, g2 = next(g_items)                                             # advancing the outer iterator...
assert list(g1) == []                                              # ...empties the previous group

assert list(chain([1, 2], (3,), "ab")) == [1, 2, 3, "a", "b"]
assert list(chain.from_iterable([[1, 2], [3]])) == [1, 2, 3]       # flatten one level, O(total)
assert list(pairwise([1, 4, 9])) == [(1, 4), (4, 9)]               # 3.10+: adjacent pairs
assert list(islice(count(5), 3)) == [5, 6, 7]                      # count() is infinite; islice takes some
assert list(zip_longest("ab", "xyz", fillvalue="-")) == [("a", "x"), ("b", "y"), ("-", "z")]
assert list(repeat(0, 3)) == [0, 0, 0]

it = combinations([1, 2, 3], 2)
assert len(list(it)) == 3 and list(it) == []                       # iterators are used up after one pass
```

Flattening with `sum(list_of_lists, [])` is O(n²) because each `+` copies; use `chain.from_iterable` or a comprehension.

### 8.1.1 The rest of `itertools`

```python
from itertools import starmap, takewhile, dropwhile, compress, tee, cycle, accumulate, islice, filterfalse
import operator

assert list(starmap(pow, [(2, 3), (3, 2)])) == [8, 9]               # f(*args) for each tuple
assert list(takewhile(lambda x: x < 3, [1, 2, 5, 1])) == [1, 2]      # stop at the first failure
assert list(dropwhile(lambda x: x < 3, [1, 2, 5, 1])) == [5, 1]      # skip until the first failure
assert list(compress("abcd", [1, 0, 1, 0])) == ["a", "c"]           # keep where the selector is truthy
assert list(filterfalse(lambda x: x % 2, range(6))) == [0, 2, 4]
a, b = tee([1, 2, 3])                                               # two independent iterators over one input
assert list(a) == [1, 2, 3] and list(b) == [1, 2, 3]
assert list(islice(cycle("ab"), 5)) == ["a", "b", "a", "b", "a"]
assert list(accumulate([1, 2, 3], lambda acc, x: acc * 10 + x)) == [1, 12, 123]
assert list(accumulate([5, 1, 4], min)) == [5, 1, 1]                 # running minimum
assert list(accumulate(range(1, 6), operator.mul, initial=1)) == [1, 1, 2, 6, 24, 120]   # factorial table
```

```python
# needs: 3.12
from itertools import batched
assert list(batched("abcdefg", 3)) == [("a", "b", "c"), ("d", "e", "f"), ("g",)]   # fixed-size chunks (3.12+)
```

The number of items these produce grows fast: `permutations(range(10))` yields 3,628,800 tuples and `product(range(10), repeat=7)` 10^7. They are for small search spaces (Day 30's backtracking limits), not a way around complexity.

## 8.2 `functools`

```python
from functools import cache, lru_cache, cmp_to_key, reduce
import operator

@cache                                           # 3.9+; the same as @lru_cache(maxsize=None)
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)
assert fib(80) == 23416728348467685
assert fib.cache_info().hits > 0
fib.cache_clear()                                # empty the memo

@lru_cache(maxsize=None)                         # the spelling that works before 3.9
def grid_paths(r, c):
    if r == 0 or c == 0:
        return 1
    return grid_paths(r - 1, c) + grid_paths(r, c - 1)
assert grid_paths(10, 10) == 184756

@cache
def bad(xs):
    return len(xs)
try:
    bad([1, 2])                                  # arguments are dict keys: they must be hashable
except TypeError as e:
    assert "unhashable type: 'list'" in str(e)
assert bad((1, 2)) == 2                          # pass a tuple (or a frozenset, or indices)

class Solution:
    def count(self, n: int) -> int:
        @cache                                   # defined inside the method: a fresh memo per call
        def dp(i):
            return 1 if i <= 1 else dp(i - 1) + dp(i - 2)
        return dp(n)
assert Solution().count(10) == 89

assert reduce(operator.xor, [4, 1, 2, 1, 2]) == 4                  # fold a list with a binary function
assert reduce(lambda acc, x: acc * 10 + x, [1, 2, 3], 0) == 123
import math
assert reduce(math.gcd, [12, 18, 24]) == 6
```

A memo decorated at class level (on the method itself) is keyed by `self` as well and lives as long as the class, so it is shared across calls and across test cases [Certain about the mechanism; whether LeetCode reuses one process across test cases is Unclear]. Define the memoised function inside the method, as above, so each call starts clean. For very deep recursion, see §2.5.

### 8.2.1 `partial` and `total_ordering`

```python
from functools import partial, total_ordering

int2 = partial(int, base=2)                       # fix some arguments of a function
assert int2("101") == 5
import heapq
top3 = partial(heapq.nlargest, 3)
assert top3([5, 1, 9, 7]) == [9, 7, 5]

@total_ordering                                   # define __eq__ and one of < <= > >=; get the rest
class Version:
    def __init__(self, s):
        self.parts = tuple(map(int, s.split(".")))
    def __eq__(self, other):
        return self.parts == other.parts
    def __lt__(self, other):
        return self.parts < other.parts
assert Version("1.10") > Version("1.9") and Version("2.0") >= Version("2.0")
```

## 8.3 `math`

```python
import math

assert math.gcd(12, 18) == 6 and math.gcd(0, 5) == 5
assert math.gcd(12, 18, 24) == 6 and math.lcm(4, 6) == 12        # 3.9+: several arguments, and lcm
assert math.isqrt(17) == 4                                        # floor of the square root, exact
assert math.comb(5, 2) == 10 and math.perm(5, 2) == 20 and math.factorial(5) == 120
assert math.prod([2, 3, 4]) == 24                                 # 3.8+
assert math.ceil(2.1) == 3 and math.floor(-2.1) == -3 and math.trunc(-2.7) == -2
assert math.log2(1024) == 10.0 and math.log10(1000) == 3.0
assert (1000).bit_length() == 10                                  # floor(log2(n)) + 1 for n > 0, exact
assert math.hypot(3, 4) == 5.0 and math.dist((0, 0), (3, 4)) == 5.0
assert math.isclose(math.pi, 3.141592653589793)
assert math.inf > 10**300
# For "K closest points" compare squared distances (integers) instead of math.dist (floats).
assert sorted([(1, 3), (-2, 2)], key=lambda p: p[0] ** 2 + p[1] ** 2) == [(-2, 2), (1, 3)]
```

### 8.3.1 More of `math`

```python
import math

assert math.comb(100, 50) == 100891344545564193334812497256      # exact, arbitrarily large
assert math.perm(10) == math.factorial(10)
assert math.copysign(3, -0.0) == -3.0
assert math.isclose(math.exp(math.log(10)), 10)
assert math.isclose(math.atan2(1, 1), math.pi / 4)                # angle of the point (x=1, y=1)
assert math.degrees(math.pi) == 180.0 and math.radians(180) == math.pi
assert math.isclose(math.sin(math.pi / 6), 0.5) and math.isclose(math.cos(0), 1)
assert math.floor(7 / 2) == 3 and math.ceil(7 / 2) == 4           # fine for small values; exact formulas in §1.6
assert math.lcm(*range(1, 11)) == 2520                            # 3.9+
assert math.isqrt(10**40) == 10**20                               # exact integer square root
assert math.gcd(0, 0) == 0 and math.gcd(-12, 18) == 6             # gcd is never negative
```

## 8.4 Exact arithmetic: `fractions` and `decimal`

```python
from fractions import Fraction
from decimal import Decimal, getcontext

f = Fraction(6, 4)
assert f == Fraction(3, 2) and (f.numerator, f.denominator) == (3, 2)   # always reduced
assert Fraction(1, 3) * 3 == 1 and Fraction("0.125") == Fraction(1, 8)
assert Fraction(0.1) != Fraction(1, 10)          # from a float you get the float's exact binary value
assert Fraction(0.1).limit_denominator(1000) == Fraction(1, 10)
slopes = {Fraction(2, 4), Fraction(1, 2), Fraction(-3, -6)}
assert len(slopes) == 1                          # equal fractions hash equal: usable as dict keys

def slope_key(dx, dy):                           # the integer alternative, faster than Fraction
    from math import gcd
    g = gcd(dx, dy)
    dx, dy = dx // g, dy // g
    if dx < 0 or (dx == 0 and dy < 0):           # one canonical sign
        dx, dy = -dx, -dy
    return dx, dy
assert slope_key(2, 4) == slope_key(-1, -2) == (1, 2) and slope_key(0, -5) == (0, 1)

getcontext().prec = 50                            # decimal: base-10 floating point with chosen precision
assert Decimal(1) / Decimal(3) == Decimal("0.33333333333333333333333333333333333333333333333333")
assert Decimal("0.1") + Decimal("0.2") == Decimal("0.3")
```

[Likely] `Fraction` arithmetic is tens of times slower than integer arithmetic; for "same slope" problems (Max Points on a Line, 149) the reduced integer pair is the usual choice, and `Fraction` is the simple correct fallback.

## 8.5 `operator`, `random`, `string`

```python
import operator
from operator import itemgetter, attrgetter

assert operator.add(2, 3) == 5 and operator.mul(2, 3) == 6 and operator.xor(6, 3) == 5
ops = {"+": operator.add, "-": operator.sub, "*": operator.mul}   # a table of functions (calculators, RPN)
assert ops["-"](7, 2) == 5
rows = [(1, "b"), (0, "a")]
assert sorted(rows, key=itemgetter(0)) == [(0, "a"), (1, "b")]
assert itemgetter(1, 0)((7, 8)) == (8, 7)
class P:
    def __init__(self, age):
        self.age = age
assert [p.age for p in sorted([P(3), P(1)], key=attrgetter("age"))] == [1, 3]
```

```python
import random

random.seed(0)                                    # reproducible runs while testing
a = [10, 20, 30]
assert random.choice(a) in a                      # O(1) on a list
x = random.randint(1, 6)                          # BOTH ends included
assert 1 <= x <= 6
y = random.randrange(6)                           # 0..5, like range
assert 0 <= y < 6
random.shuffle(a)                                 # in place, returns None
assert sorted(a) == [10, 20, 30]
assert len(random.sample(range(100), 3)) == 3     # k distinct items
assert 0.0 <= random.random() < 1.0
try:
    random.choice({1, 2, 3})                      # a set cannot be indexed, so no O(1) random choice
except TypeError:
    pass
```

That last fact is why Insert Delete GetRandom O(1) (380) keeps a list for the items and a dict from item to index.

```python
import string
assert string.ascii_lowercase[:3] == "abc" and string.ascii_uppercase[-1] == "Z"
assert string.digits == "0123456789" and "x" in string.ascii_letters
assert string.punctuation.startswith("!")
```

```python
import random
random.seed(42)
assert random.getrandbits(8) < 256               # a random integer with this many bits (salts, §3.3.4)
xs = list(range(10))
assert sorted(random.choices(xs, k=3))[0] >= 0   # with replacement
assert len(set(random.sample(xs, k=10))) == 10   # without replacement
```

## 8.6 `sys`, `os`, `io`, `time`

```python
import sys, io, os, time

assert sys.version_info >= (3, 8)                # which Python is running
assert sys.getrecursionlimit() >= 1000
assert isinstance(sys.maxsize, int)
assert sys.implementation.name in ("cpython", "pypy")

buf = io.StringIO("3\n1 2 3\n")                  # an in-memory text file: handy for testing input code
assert buf.readline() == "3\n" and buf.read().split() == ["1", "2", "3"]
raw = io.BytesIO(b"5 6\n")                       # the bytes version
assert raw.read().split() == [b"5", b"6"]

out = io.StringIO()
print("captured", file=out)                      # print to any file-like object
assert out.getvalue() == "captured\n"

t0 = time.perf_counter()                         # the clock to time your own code with
total = sum(range(10**5))
elapsed = time.perf_counter() - t0
assert elapsed >= 0 and total == 4999950000

assert callable(os.read)                         # os.read(0, n) reads raw bytes from file descriptor 0 (stdin)
```

The standard-input functions (`sys.stdin.readline`, `sys.stdin.buffer.read`, `os.read`) and their measured speeds are in §13.2. `sys.setrecursionlimit` and the thread stack trick are in §2.5. `sys.set_int_max_str_digits` is in §1.5.2.

## 8.7 `copy`, `dataclasses`, `typing`, `statistics`

`copy.copy` and `copy.deepcopy` are in §3.5.2, `dataclasses` in §10.7, `typing` in §13.1. `statistics` has `mean`, `median`, `mode`; they are slow and float-based, so in contests compute medians yourself from a sorted list.

```python
import statistics
assert statistics.median([3, 1, 2]) == 2 and statistics.median([4, 1, 2, 3]) == 2.5
assert statistics.mode([1, 2, 2, 3]) == 2
```
