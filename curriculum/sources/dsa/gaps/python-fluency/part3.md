# Python fluency, Part 3 of 5: hash containers, heaps, binary search, the standard library, bits

*`dict`, `set` and the `collections` types, how hashing works inside, heaps and binary search, the standard-library modules you will use, and integers as bits.*

## 3.1 `dict`

> **Before you read.** What is the difference between `d[k]`, `d.get(k)` and `d.setdefault(k, [])` when `k` is missing? Which one changes `d`?

A dict maps hashable keys to values with average O(1) insert, lookup and delete, and (3.7+) iterates in insertion order.

### 3.1.1 Creating

```python
d = {}
d = dict()
d = {"a": 1, "b": 2}
assert dict(a=1, b=2) == d                        # keyword form (keys must be valid names)
assert dict([("a", 1), ("b", 2)]) == d            # from pairs
assert dict(zip("ab", [1, 2])) == d               # from two parallel sequences
assert {c: i for i, c in enumerate("ab")} == {"a": 0, "b": 1}   # comprehension
assert dict.fromkeys("ab", 0) == {"a": 0, "b": 0} # same value for every key (only for immutable values: §2.4)
pos = {x: i for i, x in enumerate([5, 7, 5])}
assert pos == {5: 2, 7: 1}                        # a later duplicate overwrites: last index wins
first = {}
for i, x in enumerate([5, 7, 5]):
    first.setdefault(x, i)                        # keep the first index instead
assert first == {5: 0, 7: 1}
```

### 3.1.2 Reading, writing, deleting

```python
d = {"a": 1}
d["b"] = 2                                        # insert or overwrite
assert d["a"] == 1
try:
    d["zz"]
except KeyError as e:
    assert e.args[0] == "zz"                      # missing key raises KeyError
assert d.get("zz") is None and d.get("zz", 0) == 0   # get never raises and never inserts
assert "zz" not in d

assert d.setdefault("c", []) == [] and "c" in d   # setdefault INSERTS the default if missing
d.setdefault("c", []).append(5)                   # and returns the stored value, so you can mutate it
assert d["c"] == [5]

assert ("a" in d) and (1 not in d)                # "in" tests KEYS, O(1)
assert 1 in d.values()                            # values are a linear scan, O(n)

assert d.pop("a") == 1 and "a" not in d           # remove and return
assert d.pop("zz", None) is None                  # with a default, no KeyError
del d["b"]                                        # remove (KeyError if missing)
assert d == {"c": [5]}

d = {"x": 1, "y": 2}
assert d.popitem() == ("y", 2)                    # removes the LAST inserted pair (LIFO)

d = {"a": 1}
d.update({"b": 2, "a": 9})                        # merge in place, later wins
assert d == {"a": 9, "b": 2}
assert ({"a": 1} | {"a": 2, "c": 3}) == {"a": 2, "c": 3}   # 3.9+: merged copy
d.clear()
assert d == {} and len(d) == 0

cnt = {}
for ch in "abca":
    cnt[ch] = cnt.get(ch, 0) + 1                  # the plain-dict counting idiom
assert cnt == {"a": 2, "b": 1, "c": 1}
```

### 3.1.3 Iterating

```python
d = {"b": 2, "a": 1, "c": 3}
assert list(d) == ["b", "a", "c"]                 # keys, in insertion order
assert list(d.keys()) == ["b", "a", "c"]
assert list(d.values()) == [2, 1, 3]
assert list(d.items()) == [("b", 2), ("a", 1), ("c", 3)]
for k, v in d.items():                            # the usual loop
    assert d[k] == v

assert max(d, key=d.get) == "c"                   # key with the largest value
assert min(d.items(), key=lambda kv: kv[1]) == ("a", 1)
assert sorted(d) == ["a", "b", "c"]               # keys sorted
assert sorted(d.items(), key=lambda kv: kv[1], reverse=True)[0] == ("c", 3)
inv = {v: k for k, v in d.items()}                # invert (values must be unique and hashable)
assert inv[2] == "b"

keys = d.keys()                                   # views are live
d["e"] = 5
assert "e" in keys
assert ({"a": 1, "b": 2}.keys() & {"b": 0, "c": 0}.keys()) == {"b"}   # key views support set operations
assert {"a": 1, "b": 2} == {"b": 2, "a": 1}       # equality ignores order
```

### 3.1.4 Keys: what is allowed, and a surprise

Keys must be hashable (§2.1): numbers, strings, tuples of hashables, frozensets. Keys that are equal are the same key, and `1 == 1.0 == True`.

```python
d = {1: "int"}
d[1.0] = "float"
d[True] = "bool"
assert d == {1: "bool"}                           # one key: 1, 1.0 and True are equal
grid_dist = {(0, 0): 0, (0, 1): 1}
assert grid_dist[0, 1] == 1
words_by_sig = {}
for w in ["eat", "tea", "tan"]:
    words_by_sig.setdefault("".join(sorted(w)), []).append(w)   # group by a computed key
assert words_by_sig == {"aet": ["eat", "tea"], "ant": ["tan"]}
```

### 3.1.5 The complete method list

```python
d = {"a": 1}
assert d.copy() == d and d.copy() is not d       # shallow copy
assert dict.fromkeys(["x", "y"]) == {"x": None, "y": None}
assert d.get("a") == 1 and d.setdefault("b", 2) == 2
assert d.pop("b") == 2 and d.popitem() == ("a", 1) and d == {}
d.update(a=1, b=2)                                # update takes a dict, pairs, or keywords
d.update([("c", 3)])
assert list(d) == ["a", "b", "c"]
assert list(reversed(d)) == ["c", "b", "a"]       # 3.8+
d |= {"d": 4}                                     # 3.9+: in-place merge
assert len(d) == 4
d.clear()
assert d == {}
nested = {"u": {"v": 1}}
nested["u"]["w"] = 2                              # dicts of dicts: weighted graphs, sparse tables
assert nested == {"u": {"v": 1, "w": 2}}
```

### 3.1.6 A dict that computes missing values: `__missing__`

When `d[k]` misses, a dict subclass can define `__missing__(self, k)` to supply a value. `defaultdict` and `Counter` are built this way.

```python
class Fib(dict):
    def __missing__(self, n):
        v = n if n < 2 else self[n - 1] + self[n - 2]
        self[n] = v                               # store it: next time it is a hit
        return v
f = Fib()
assert f[90] == 2880067194370816120 and len(f) == 91
```

## 3.2 Cost of dict operations

| Operation | Average | Worst |
|---|---|---|
| `d[k]`, `d[k] = v`, `k in d`, `del d[k]`, `d.get`, `d.pop(k)` | O(1) | O(n) |
| `len(d)` | O(1) | |
| iterate keys, values or items | O(n) | |
| `v in d.values()` | O(n) | |
| `d.copy()`, `dict(d)` | O(n) | |

[Certain] The worst case comes from hash collisions. §3.4.4 shows what that looks like and why ordinary interview inputs never hit it.

---

## 3.3 `set` and `frozenset`

> **Before you read.** What type is `{}`? What does `s.remove(x)` do when `x` is absent, and how is `discard` different?

> **Before you read.** What type is `{}`? What does `s.remove(x)` do when `x` is absent, and how is `discard` different?

A set holds unique hashable items with average O(1) add, remove and membership. It has no order you can rely on and no indexing.

```python
s = set()                                         # {} is an empty DICT, not a set
assert type({}) is dict and type(set()) is set
s = {1, 2, 3}
assert set([1, 1, 2]) == {1, 2}                   # duplicates vanish
assert set("hello") == {"h", "e", "l", "o"}
assert {x % 3 for x in range(10)} == {0, 1, 2}    # comprehension

s.add(4); s.add(4)                                # adding a present item does nothing
assert s == {1, 2, 3, 4}
s.remove(4)
try:
    s.remove(42)                                  # remove raises KeyError if absent
except KeyError:
    pass
s.discard(42)                                     # discard does not
s.update([5, 6])                                  # add many
assert s == {1, 2, 3, 5, 6}
x = s.pop()                                       # removes and returns an ARBITRARY item
assert x not in s and len(s) == 4
assert (2 in s) or (2 == x)                       # membership: O(1) on average

a, b = {1, 2, 3}, {2, 3, 4}
assert a | b == {1, 2, 3, 4}                      # union          (a.union(b))
assert a & b == {2, 3}                            # intersection   (a.intersection(b))
assert a - b == {1}                               # difference     (a.difference(b))
assert a ^ b == {1, 4}                            # symmetric difference
assert {2, 3} <= a and {2, 3} < a and a >= {1}    # subset, proper subset, superset
assert a.isdisjoint({7, 8})
assert a.union([9], "x") == {1, 2, 3, 9, "x"}     # the method forms accept any iterables
c = {1, 2}
c |= {3}; c &= {2, 3}; c -= {3}                   # in-place forms
assert c == {2}
assert set() == set() and len({1, 2}) == 2
```

Because sets have no reliable order, **never return a set's order as an answer**; return `sorted(s)` or a list you built in order. (Small integer sets often print in sorted order by coincidence of hashing, which hides this trap in testing; but `{8, 1}` prints as `{8, 1}` [Certain for CPython 3.14].)

### 3.3.1 `frozenset`: a hashable set

```python
fs = frozenset([1, 2])
try:
    fs.add(3)
except AttributeError:
    pass                                          # immutable
seen = {frozenset({1, 2}), frozenset({2, 1})}     # a set of sets needs frozensets
assert len(seen) == 1
memo = {frozenset("ab"): 5}                       # an unordered collection as a dict key
assert memo[frozenset("ba")] == 5
```

### 3.3.2 Visited marks for grids: a set of tuples or a 2D list

```python
R, C = 3, 4
visited = set()
visited.add((1, 2))
assert (1, 2) in visited and (2, 1) not in visited
seen = [[False] * C for _ in range(R)]            # a boolean grid: same O(1), smaller constant
seen[1][2] = True
assert seen[1][2]
code = 1 * C + 2                                  # or one integer per cell
assert divmod(code, C) == (1, 2)
```

[Likely] The 2D list is faster than a set of tuples for dense grids (no hashing, no tuple creation), and the set is simpler when the grid is huge and you visit few cells. Either is accepted.

Measured on CPython 3.14: adding 10^6 `(r, c)` tuples to a set cost about 320 ns each; adding the encoded integers `r * C + c` about 70 ns; setting cells of a 2D `bool` list about 16 ns.

### 3.3.3 Cost

| Operation | Average | Worst |
|---|---|---|
| `x in s`, `s.add(x)`, `s.remove(x)`, `s.discard(x)` | O(1) | O(n) |
| `a | b` | O(len(a) + len(b)) | |
| `a & b` | O(min(len(a), len(b))) | |
| `a - b` | O(len(a)) | |
| `a <= b` | O(len(a)) | |
| `set(iterable)` | O(n) | |

### 3.3.4 The complete method list

```python
a, b = {1, 2, 3}, {3, 4}
assert a.union(b) == a | b and a.intersection(b) == a & b
assert a.difference(b) == a - b and a.symmetric_difference(b) == a ^ b
assert a.issubset(a | b) and (a | b).issuperset(a) and not a.isdisjoint(b)
c = set(a)
c.intersection_update(b)                          # &=
assert c == {3}
c.update([7, 8]); c.difference_update([8])        # |=, -=
c.symmetric_difference_update({3, 9})             # ^=
assert c == {7, 9}
assert sorted(c) == [7, 9] and min(c) == 7 and sum(c) == 16   # any iterable function works on a set
```

---

## 3.4 How hashing works inside `dict` and `set`

> **Before you read.** Why can a tuple be a dict key but a list cannot? Why is a dict lookup "O(1)" but sometimes slow?

### 3.4.1 The table

[Certain, in outline] A `set` and a `dict` are *hash tables with open addressing*. To store a key, Python computes `hash(key)` (an integer), uses its low bits to pick a slot in an array, and if that slot is taken, probes further slots in a sequence derived from the rest of the hash until it finds a free one. To look a key up, it follows the same sequence, comparing hashes first and then using `==` on candidates. The table is kept at most about two-thirds full; when it fills, Python allocates a bigger table and reinserts everything, which costs O(n) once but happens only after the size has grown geometrically, so the cost per insertion averages O(1) ("amortised"). A `dict` additionally keeps its entries in a separate array in insertion order, which is why iteration follows insertion order (3.7+).

```python
import sys

d = {}
sizes = []
for i in range(50):
    d[i] = i
    sizes.append(sys.getsizeof(d))
assert len(set(sizes)) < 10                      # memory jumps in a few big steps (resizes), not on every insert
assert sizes[0] < sizes[-1]
```

### 3.4.2 The hash and equality contract

Two rules make lookups correct:
1. Objects that are equal must have equal hashes (`a == b` implies `hash(a) == hash(b)`).
2. An object's hash must not change while it is in a table.

Rule 2 is why mutable built-ins (`list`, `dict`, `set`) have no hash: if you could put a list in a set and then append to it, its hash would change and the set could never find it again. Rule 1 is why `1`, `1.0` and `True` are one key (§3.1.4).

```python
assert hash(1) == hash(1.0) == hash(True)        # equal values, equal hashes
assert hash((1, 2)) == hash((1, 2))              # tuples hash their contents
assert hash("abc") == hash("abc")                # within one run

class Key:                                       # what goes wrong if rule 2 is broken
    def __init__(self, v):
        self.v = v
    def __hash__(self):
        return hash(self.v)
    def __eq__(self, other):
        return self.v == other.v
k = Key(1)
s = {k}
k.v = 2                                          # mutate the key while it sits in the set
assert k not in s                                # now it hashes elsewhere: the set cannot find it
assert len(s) == 1                               # though it is still in there
```

### 3.4.3 What `hash()` returns for numbers and strings

```python
M = 2**61 - 1
assert hash(10**18) == 10**18                    # [Certain] for 0 <= x < 2**61 - 1, hash(x) == x
assert hash(M) == 0 and hash(5 * M) == 0         # integer hashes are taken modulo 2**61 - 1
assert hash(-1) == -2 and hash(-2) == -2         # -1 is reserved internally, so -1 hashes like -2
assert hash(0.5) == hash(0.5)                    # floats hash consistently with equal ints and fractions

import os, subprocess, sys
code = "print(hash('abc'))"
runs = {subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                       env={**os.environ, "PYTHONHASHSEED": str(seed)}).stdout for seed in (1, 2)}
assert len(runs) == 2                            # string hashes differ between processes (randomised)
code = "print(list({'apple', 'kiwi', 'fig', 'plum', 'pear'}))"
orders = {subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                         env={**os.environ, "PYTHONHASHSEED": str(seed)}).stdout for seed in range(1, 6)}
assert len(orders) > 1                           # so a set of strings can iterate in a different order each run
```

That last fact is the sharpest version of "never rely on set order": an answer printed in a set's iteration order can pass locally and fail on the judge, run to run. Sort before you output.

### 3.4.4 When "O(1)" is not: collisions

A lookup is O(1) on average because different keys usually land in different slots. If many keys share the **same** hash, every insert has to walk past all the earlier ones and the table degrades to O(n) per operation, O(n²) in total. That is the textbook answer to "what is the worst case of a hash-map lookup?".

```python
import time

def time_set(keys):
    t = time.perf_counter()
    s = set()
    for k in keys:
        s.add(k)
    return time.perf_counter() - t

n = 4000
M = 2**61 - 1
normal = time_set(range(n))
colliding = time_set([k * M for k in range(n)])  # every one of these hashes to 0 (§3.4.3)
assert colliding > 20 * normal                   # quadratic: measured about 2.9 s for 20,000 such keys
```

[Certain] For integers in `0 <= x < 2**61 - 1` (every value up to 10^18), `hash(x) == x`, so ordinary interview inputs never collide this way, and string hashes are randomised per run. Real collisions come from keys with a badly written `__hash__` (for example, one that returns a constant), which is why §4.8 insists on hashing the same fields that `__eq__` compares.

---

## 3.5 `deque`

> **Before you read.** Why is a `deque` the right queue and a `list` the wrong one? What does `deque([1, 2]).extendleft([3, 4])` give?

O(1) append and pop at **both** ends. Use it for every queue (BFS), for sliding-window maxima (Day 9), and when you need a stack you also pop from the bottom.

```python
from collections import deque

q = deque()                                       # empty
q = deque([1, 2, 3])                              # from an iterable
q.append(4)                                       # add right
q.appendleft(0)                                   # add left
assert list(q) == [0, 1, 2, 3, 4]
assert q.popleft() == 0                           # remove left: the queue operation
assert q.pop() == 4                               # remove right: the stack operation
assert q[0] == 1 and q[-1] == 3                   # peek both ends: O(1)
assert len(q) == 3 and 2 in q                     # "in" is O(n)
q.extend([4, 5])
q.extendleft([9, 8])                              # adds 9, then 8 to its left: order is reversed
assert list(q) == [8, 9, 1, 2, 3, 4, 5]
q.rotate(1)                                       # right by one: last element to the front
assert list(q) == [5, 8, 9, 1, 2, 3, 4]
q.rotate(-2)                                      # left by two
assert list(q) == [9, 1, 2, 3, 4, 5, 8]
q.remove(3)                                       # first occurrence, O(n)
assert q.index(4) == 3
q.clear()
assert not q                                      # empty deque is falsy
try:
    q.popleft()
except IndexError as e:
    assert str(e) == "pop from an empty deque"

last3 = deque(maxlen=3)                           # bounded: pushing on a full deque drops from the other end
for x in range(5):
    last3.append(x)
assert list(last3) == [2, 3, 4]

# The queue loop shapes you will type on graph days (the syntax only):
q = deque([0])
order = []
while q:
    u = q.popleft()
    order.append(u)
    for v in (u + 1,) if u < 3 else ():
        q.append(v)
assert order == [0, 1, 2, 3]

q = deque(["a", "b"])                             # level by level: freeze the level size first
levels = []
depth = 0
while q:
    level = []
    for _ in range(len(q)):                       # len(q) is read once, before the loop runs
        level.append(q.popleft())
    levels.append(level)
    depth += 1
    if depth < 2:
        q.extend(x * 2 for x in level)
assert levels == [["a", "b"], ["aa", "bb"]]
```

[Certain, from the documentation] Indexing a deque is O(1) at both ends and O(n) in the middle, and a deque does not support slicing. If you need `a[i]` for arbitrary `i`, use a list.

**Inside.** [Certain] A `deque` is a doubly linked list of fixed-size blocks (64 slots each in CPython), with pointers to the first and last used slots. Appending or popping at either end touches only the end block, so it is O(1) with no shifting; reaching the middle means walking blocks, so `q[i]` is O(n) away from the ends. Measured on CPython 3.14: an `append` plus a `popleft` cost about 78 ns together, and emptying 10^5 items took 0.0067 s against 13 s for a list's `pop(0)` (§2.10).

## 3.6 `defaultdict`

> **Before you read.** With `d = defaultdict(list)`, does `if d["x"]:` change `d`?

`defaultdict(factory)` calls `factory()` to create the value the first time a missing key is read with `d[k]`. `factory` is a callable: `int` (gives 0), `list` (gives []), `set`, `float`, or any lambda.

```python
from collections import defaultdict

adj = defaultdict(list)
for u, v in [(1, 2), (1, 3), (2, 3)]:
    adj[u].append(v)                              # no "if u not in adj" needed
assert adj == {1: [2, 3], 2: [3]}

cnt = defaultdict(int)
for ch in "abca":
    cnt[ch] += 1
assert cnt == {"a": 2, "b": 1, "c": 1}

groups = defaultdict(set)
groups["x"].add(1)
assert groups["x"] == {1}

best = defaultdict(lambda: float("inf"))          # any default value via a lambda
best["a"] = min(best["a"], 5)
assert best["a"] == 5

nested = defaultdict(lambda: defaultdict(int))    # two levels
nested["u"]["v"] += 3
assert nested["u"]["v"] == 3

# THE TRAP: reading a missing key with [] inserts it.
d = defaultdict(list)
if d["ghost"]:
    pass
assert "ghost" in d and len(d) == 1               # the read created an empty list
assert "other" not in d and d.get("other") is None   # "in" and get() never insert
assert len(d) == 1

def make_trie():                                  # a trie as nested defaultdicts (one line, Day 26)
    return defaultdict(make_trie)
trie = make_trie()
node = trie
for ch in "ab":
    node = node[ch]
node["$"] = True                                  # end-of-word marker
assert "a" in trie and "b" in trie["a"] and trie["a"]["b"]["$"] is True

assert dict(cnt) == {"a": 2, "b": 1, "c": 1}      # convert to a plain dict when returning
```

The trap matters when you iterate over a defaultdict, check `len`, or loop over all keys after reading neighbours of nodes that have none: every read added a key.

**How it works.** `defaultdict` is a `dict` subclass whose `__missing__` (§3.1.6) calls the factory, stores the result under the key and returns it. That is the whole mechanism, and it explains the trap: only `d[k]` calls `__missing__`; `get`, `in` and iteration never do.

## 3.7 `Counter`

> **Before you read.** For `c = Counter("banana")`, what is `c["z"]`, and is `"z"` in `c` afterwards? What does `c.most_common(1)` return?

```python
from collections import Counter

c = Counter("banana")
assert c == {"b": 1, "a": 3, "n": 2}
assert Counter([1, 1, 2]) == {1: 2, 2: 1}
assert Counter(a=2, b=1) == Counter("aab")
assert c["z"] == 0 and "z" not in c               # missing key reads as 0 and is NOT inserted
c["z"] += 1                                       # writing does insert
assert c["z"] == 1
del c["z"]                                        # remove a key completely

assert c.most_common(1) == [("a", 3)]             # list of (item, count), largest first
assert c.most_common(2) == [("a", 3), ("n", 2)]
assert Counter("abab").most_common() == [("a", 2), ("b", 2)]   # ties: order first seen
assert sorted(c.elements()) == list("aaabnn")     # each item repeated by its count
assert c.total() == 6                             # 3.10+: sum of counts (sum(c.values()) before that)

c.update("aa")                                    # ADD counts (dict.update would replace)
assert c["a"] == 5
c.subtract("aaaaaa")                              # subtract, keeping zero and negative counts
assert c["a"] == -1
assert +c == {"b": 1, "n": 2}                     # unary +: drop counts <= 0

x, y = Counter("aab"), Counter("abc")
assert x + y == {"a": 3, "b": 2, "c": 1}
assert x - y == {"a": 1}                          # binary minus drops counts <= 0
assert x & y == {"a": 1, "b": 1}                  # min of each count
assert x | y == {"a": 2, "b": 1, "c": 1}          # max of each count
assert Counter("ab") <= Counter("aabb")           # 3.10+: multiset inclusion (Ransom Note, 383)
assert Counter("listen") == Counter("silent")     # anagram test, O(n)
assert Counter({"a": 0}) == Counter()             # 3.10+: zero counts compare equal to missing

# Sliding-window bookkeeping: a count that falls to zero still occupies a key.
w = Counter("aab")
w["b"] -= 1
assert len(w) == 2 and w["b"] == 0                # "b" is still a key with count 0
if w["b"] == 0:
    del w["b"]
assert len(w) == 1                                # now len(w) is the number of distinct items
```

`Counter` is a dict subclass, so everything in §3.1 works on it. When you compare `len(counter)` to "number of distinct items", delete zero counts first; this is the most common Counter bug in window problems.

**How it works.** `Counter` is a `dict` subclass whose `__missing__` returns 0 *without* storing it (unlike `defaultdict`). `most_common()` sorts all items (O(n log n)); `most_common(k)` uses a heap (O(n log k)) [Certain from the CPython source].

## 3.8 `OrderedDict`

A plain dict keeps insertion order but cannot move a key or pop from the front. `OrderedDict` can, both in O(1).

```python
from collections import OrderedDict

od = OrderedDict()
od["a"] = 1; od["b"] = 2; od["c"] = 3
od.move_to_end("a")                               # to the back (most recent)
assert list(od) == ["b", "c", "a"]
od.move_to_end("a", last=False)                   # to the front
assert list(od) == ["a", "b", "c"]
assert od.popitem(last=False) == ("a", 1)         # pop from the front (oldest)
assert od.popitem() == ("c", 3)                   # pop from the back
assert next(iter(od)) == "b"                      # peek at the front key
assert OrderedDict(a=1, b=2) != OrderedDict(b=2, a=1)   # OrderedDict equality checks order
assert OrderedDict(a=1, b=2) == {"b": 2, "a": 1}  # against a plain dict it does not
```

LRU Cache (146) can be written in a few lines with these two calls. In interviews you are usually asked to build it from a dict and a doubly linked list instead (Day 26), so know both [Likely].

## 3.9 `namedtuple`, and `ChainMap` in brief

```python
from collections import namedtuple

Point = namedtuple("Point", ["x", "y"])           # or "x y"
p = Point(1, 2)
assert p.x == 1 and p[1] == 2 and p == (1, 2)     # still a tuple: indexable, hashable, comparable
assert p._replace(y=5) == Point(1, 5)             # "changing" a field makes a new one
```

`ChainMap(child, parent)` looks a key up in several dicts in order without merging them (scopes in an interpreter problem); you will rarely need it.

```python
from collections import ChainMap
scope = ChainMap({"x": 1}, {"x": 0, "y": 2})
assert scope["x"] == 1 and scope["y"] == 2
```

**Traps (dict, set, collections)**
- `{}` is a dict; the empty set is `set()` (§3.3).
- `d[k]` on a `defaultdict` inserts; `c[k]` on a `Counter` does not (§3.6, §3.7).
- Zero counts in a `Counter` still occupy keys (§3.7).
- A `deque` cannot be sliced, and its middle is O(n) (§3.5).
- Set order is not something you can output (§3.4.3).

---

## 3.10 What a binary heap is, as a Python list

> **Before you read.** In a heap stored as a list, where are the children of index `i`? Why is `heapify` O(n) and not O(n log n)?

`heapq` keeps an ordinary list in *heap order*: viewed as a complete binary tree laid out level by level, every parent is less than or equal to its children. Index arithmetic replaces pointers:

| Relation | Index |
|---|---|
| children of `i` | `2*i + 1` and `2*i + 2` |
| parent of `i` | `(i - 1) // 2` |
| the minimum | `h[0]` |
| leaves | indices from `len(h) // 2` to the end |

```python
import heapq, random

def is_heap(h):
    return all(h[(i - 1) // 2] <= h[i] for i in range(1, len(h)))

h = [random.randrange(100) for _ in range(50)]
heapq.heapify(h)
assert is_heap(h) and h[0] == min(h)
heapq.heappush(h, -1)                            # push: append at the end, then swap upward ("sift up")
assert is_heap(h) and h[0] == -1
heapq.heappop(h)                                 # pop: move the last item to the root, then swap downward
assert is_heap(h)
```

**Why `heapify` is O(n).** [Certain] It sifts down every non-leaf, starting from the last parent and moving to the root. Half the nodes are leaves (no work), a quarter sift down at most one level, an eighth at most two levels, and so on; the total is n × (1/4 + 2/8 + 3/16 + ...) < n. Pushing n items one at a time instead costs O(n log n).

## 3.11 `heapq`

> **Before you read.** `heapq` gives a min-heap. How do you get the largest element repeatedly? What goes wrong with `heappush(h, (dist, node))` when two distances are equal and `node` is a `ListNode`?

### 3.11.1 The calls

```python
import heapq

h = []
for x in [5, 1, 4, 2]:
    heapq.heappush(h, x)                          # O(log n)
assert h[0] == 1                                  # peek at the minimum: O(1)
assert heapq.heappop(h) == 1                      # remove and return the minimum: O(log n)
assert heapq.heappop(h) == 2
assert len(h) == 2 and h                          # a non-empty list is truthy

a = [5, 3, 8, 1]
heapq.heapify(a)                                  # in place, O(n), returns None
assert a[0] == 1

h = [1, 5, 2, 6]
heapq.heapify(h)
assert h == [1, 5, 2, 6]                          # a valid heap is NOT sorted: h[1] is not the second smallest
assert sorted(h)[1] == 2

h = [1, 5]
assert heapq.heappushpop(h, 0) == 0 and h == [1, 5]   # push first, then pop: returns min(x, old min)
h = [1, 5]
assert heapq.heapreplace(h, 0) == 1 and h == [0, 5]   # pop first, then push: returns the old min

nums = [5, 1, 9, 3, 7]
assert heapq.nlargest(2, nums) == [9, 7]          # O(n log k)
assert heapq.nsmallest(2, nums) == [1, 3]
words = {"a": 3, "b": 1, "c": 2}
assert heapq.nlargest(2, words, key=words.get) == ["a", "c"]
assert list(heapq.merge([1, 4, 7], [2, 3, 9])) == [1, 2, 3, 4, 7, 9]   # lazily merge sorted inputs

try:
    heapq.heappop([])
except IndexError:
    pass
```

### 3.11.2 Max-heaps

The portable way is to push negated priorities and negate again when you pop. For tuples, negate only the priority part.

```python
import heapq

h = []
for x in [5, 1, 4]:
    heapq.heappush(h, -x)
assert -h[0] == 5                                 # peek at the maximum
assert -heapq.heappop(h) == 5

cnt = {"x": 3, "y": 1, "z": 3}
h = [(-c, w) for w, c in cnt.items()]             # largest count first, ties by word ascending
heapq.heapify(h)
assert heapq.heappop(h) == (-3, "x")

stones = [2, 7, 4]
h = [-s for s in stones]
heapq.heapify(h)                                  # heapify a negated copy
assert -h[0] == 7
```

```python
# needs: 3.14
import heapq

# Python 3.14 added max-heap functions (LeetCode runs 3.14). Older Pythons do not have them,
# so keep negation as your default and use these only when you know the version.
h = [3, 1, 4]
heapq.heapify_max(h)
assert h[0] == 4
heapq.heappush_max(h, 9)
assert heapq.heappop_max(h) == 9 and h[0] == 4
assert heapq.heappushpop_max(h, 10) == 10 and heapq.heapreplace_max(h, 0) == 4
```

### 3.11.3 What can go in a heap, and tie-breaking

Items are compared with `<`. Tuples compare element by element, so `(priority, item)` orders by priority and, on a tie, by `item`. If `item` does not support `<` (a `ListNode`, a `TreeNode`, a dict), a tie raises `TypeError`. Put a unique counter between the priority and the object.

```python
import heapq, itertools

class ListNode:
    def __init__(self, val):
        self.val = val

h = []
try:
    heapq.heappush(h, (1, ListNode(1)))
    heapq.heappush(h, (1, ListNode(2)))           # equal priorities: Python compares the nodes
except TypeError as e:
    assert "'<' not supported between instances of 'ListNode' and 'ListNode'" in str(e)

h = []
tick = itertools.count()                          # 0, 1, 2, ...
for v in (3, 1, 1):
    node = ListNode(v)
    heapq.heappush(h, (node.val, next(tick), node))   # the counter breaks every tie
vals = [heapq.heappop(h)[2].val for _ in range(3)]
assert vals == [1, 1, 3]

h = []                                            # an index works as the tie-breaker too
for i, v in enumerate([3, 1, 1]):
    heapq.heappush(h, (v, i))
assert heapq.heappop(h) == (1, 1)

h = [[2, "b"], [1, "a"]]                          # lists work as items too (compared the same way)
heapq.heapify(h)
assert h[0] == [1, "a"]
```

### 3.11.4 What a heap cannot do

- No search: `x in h` is O(n).
- No delete of an arbitrary item and no "decrease key". Changing an item's priority in place breaks the heap order. Days 18 and 25 teach what to do instead.
- No sorted iteration: `for x in h` visits heap order, not sorted order. Pop repeatedly, or `sorted(h)`.
- If you mutate an item that is inside the heap (for example a list `[priority, x]`), call `heapify` again or the heap is silently wrong.

A class with `__lt__` can go straight into a heap (§4.7).

**Measured cost:** a push followed later by a pop cost about 1.5 µs per item for 10^6 items on CPython 3.14. That is about 50 times a list append: use a heap when you need repeated minimums, not as a general container.

## 3.12 `bisect`: binary search on a sorted list

> **Before you read.** For `a = [1, 2, 2, 2, 5]`, what are `bisect_left(a, 2)` and `bisect_right(a, 2)`? What do they return for `x = 3`?

> **Before you read.** For `a = [1, 2, 2, 2, 5]`, what are `bisect_left(a, 2)` and `bisect_right(a, 2)`? What do they return for `x = 3`?

The list must already be sorted (ascending). Both functions return an insertion index in O(log n):

- `bisect_left(a, x)`: the first index `i` with `a[i] >= x`. Also the number of elements `< x`.
- `bisect_right(a, x)` (alias `bisect`): the first index `i` with `a[i] > x`. Also the number of elements `<= x`.

```python
import bisect

a = [1, 2, 2, 2, 5]
assert bisect.bisect_left(a, 2) == 1 and bisect.bisect_right(a, 2) == 4
assert bisect.bisect(a, 2) == 4                   # bisect is bisect_right
assert bisect.bisect_left(a, 3) == 4 and bisect.bisect_right(a, 3) == 4   # absent: both give the insertion point
assert bisect.bisect_left(a, 0) == 0 and bisect.bisect_left(a, 9) == 5    # can be len(a)

assert bisect.bisect_right(a, 2) - bisect.bisect_left(a, 2) == 3          # how many 2s
lo, hi = 2, 4
assert bisect.bisect_right(a, hi) - bisect.bisect_left(a, lo) == 3        # how many in [2, 4]

i = bisect.bisect_left(a, 2)
assert i < len(a) and a[i] == 2                   # "is x present?" needs both checks

x = 3
j = bisect.bisect_left(a, x)                      # smallest element >= x: a[j] if j < len(a)
assert a[j] == 5
k = bisect.bisect_right(a, x) - 1                 # largest element <= x: a[k] if k >= 0
assert a[k] == 2
assert bisect.bisect_left(a, 1) - 1 == -1         # nothing smaller than 1: index -1 means "none", not "last"

b = [1, 3, 5]
bisect.insort(b, 4)                               # insert keeping order: O(log n) search + O(n) shift
assert b == [1, 3, 4, 5]
bisect.insort_left(b, 3)
assert b == [1, 3, 3, 4, 5]

assert bisect.bisect_left(a, 2, 2) == 2           # lo and hi limit the search to a[lo:hi]
assert bisect.bisect_left(a, 5, 0, 3) == 3

pairs = [(1, "x"), (3, "y"), (5, "z")]            # sorted by first element
assert bisect.bisect_left(pairs, (3,)) == 1       # (3,) sorts before (3, anything)
assert bisect.bisect_left(pairs, 3, key=lambda p: p[0]) == 1   # 3.10+: key is applied to the ELEMENTS only
bisect.insort(pairs, (4, "w"), key=lambda p: p[0])            # insort applies key to the new item too
assert pairs == [(1, "x"), (3, "y"), (4, "w"), (5, "z")]
```

Memory aid: write `[1, 2, 2, 2, 5]` in the margin; left lands on the first 2, right lands after the last 2.

`bisect` searches a list. When the thing you search is not a list (binary search on the answer, Day 11), you write the loop yourself. [Certain] `bisect` also works on a `range`, because a range supports `len` and indexing: `bisect_left(range(10**9), x, key=f)` searches a monotone predicate without a list (3.10+).

```python
import bisect
# Smallest k in [0, 100) with k * k >= 50, without building a list:
k = bisect.bisect_left(range(100), True, key=lambda k: k * k >= 50)
assert k == 8
```

## 3.13 `sortedcontainers`

> **Before you read.** You need: insert a number, delete a number, and ask for the smallest and largest, each in O(log n). `heapq` cannot delete; `bisect.insort` is O(n). What can?

> **Before you read.** You need: insert a number, delete a number, and ask for the smallest and largest, each in O(log n). `heapq` cannot delete; `bisect.insort` is O(n). What can?

`sortedcontainers` is not in the standard library, but LeetCode provides it (its environment page names it for "Map/TreeMap" needs). It is the Python answer to Java's `TreeMap`/`TreeSet` and C++'s `std::set`/`std::multiset`.

```python
from sortedcontainers import SortedList, SortedDict, SortedSet

sl = SortedList([5, 1, 3, 3])                     # keeps duplicates, always sorted
assert list(sl) == [1, 3, 3, 5]
sl.add(4)                                         # about O(log n)
sl.remove(3)                                      # removes ONE copy; ValueError if absent
sl.discard(42)                                    # no error if absent
assert list(sl) == [1, 3, 4, 5]
assert sl[0] == 1 and sl[-1] == 5                 # min and max by index: O(log n)
assert sl[1] == 3                                 # k-th smallest by index
assert sl.bisect_left(4) == 2 and sl.bisect_right(4) == 3
assert sl.index(4) == 2 and sl.count(3) == 1 and 4 in sl
assert list(sl.irange(2, 4)) == [3, 4]            # values in [2, 4], both ends included
assert sl.pop() == 5 and sl.pop(0) == 1           # pop by index (default: last)
assert list(sl) == [3, 4]
sl.update([0, 9])
assert list(sl) == [0, 3, 4, 9] and sl[1:3] == [3, 4]
try:
    sl[0] = 7                                     # no assignment by index: the order is the structure
except NotImplementedError:
    pass
try:
    sl.append(1)                                  # no append either: use add
except NotImplementedError:
    pass
del sl[0]                                         # delete by index works
assert list(sl) == [3, 4, 9]

desc = SortedList([1, 5, 3], key=lambda x: -x)    # with a key it becomes a SortedKeyList
assert list(desc) == [5, 3, 1]

ss = SortedSet([3, 1, 3])                         # unique values, sorted, indexable
assert list(ss) == [1, 3] and ss[0] == 1

sd = SortedDict({"b": 2, "a": 1, "c": 3})          # a dict whose keys stay sorted
assert list(sd) == ["a", "b", "c"]
assert sd.peekitem(0) == ("a", 1) and sd.peekitem() == ("c", 3)   # smallest and largest key
assert sd.keys()[1] == "b"                        # the keys view is indexable
assert sd.bisect_left("b") == 1
assert list(sd.irange("a", "b")) == ["a", "b"]
assert sd.popitem(0) == ("a", 1)                  # pop the smallest key
assert dict(sd) == {"b": 2, "c": 3}
```

**When to use it.** On LeetCode, freely: problems on Days 38, 41 and 45 (calendars, range modules, stock price fluctuation) become simple with it. In a live interview, say that you would use a balanced tree or `SortedList` and ask whether the library is allowed; some interviewers want the heap-with-lazy-deletion or the explicit tree instead [Likely]. On another online-assessment platform it may not be installed [Unclear]; test `import sortedcontainers` before relying on it.

[Likely, from its documentation] `add`, `remove`, `pop` and indexing are about O(log n) in practice; the library uses a list of sorted sublists, not a tree, so the true bound is a little worse than a balanced tree's but faster in Python.

**When it is not available.** LeetCode provides it (its environment page names `sortedcontainers` for ordered-map needs). A live-interview editor may not [Unclear: ask]. Then say what you would use (a balanced binary search tree, which Python's standard library lacks) and fall back to what is there: a heap with lazy deletion when you only need the minimum or maximum (§4.27), or a sorted list with `bisect.insort` (O(n) per insertion, which is fine for the few thousand items of most interview inputs).

**Traps (heaps, binary search)**
- `h[1]` is not the second smallest; only `h[0]` has meaning (§3.11.1).
- Ties between objects without `<` crash a heap; add a counter (§3.11.3).
- `bisect` on an unsorted list returns garbage silently (§3.12).
- `bisect(..., key=f)` applies `f` to the elements, not to `x` (§3.12).
- `sortedcontainers` exists on LeetCode, not in every interview environment (§3.13).

---

## 3.14 `itertools`

```python
import itertools, functools, math, operator, random, string, sys, io, time, bisect, heapq, collections
from itertools import accumulate, combinations, permutations, product, groupby, chain, pairwise
from functools import cache, lru_cache, cmp_to_key, reduce
from collections import deque, defaultdict, Counter, OrderedDict
from heapq import heappush, heappop, heapify
from bisect import bisect_left, bisect_right, insort
from math import gcd, inf, isqrt, comb
# A typical import block for a solution file. LeetCode pre-imports most of these.
```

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

### 3.14.1 The rest of `itertools`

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

## 3.15 `functools`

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

A memo decorated at class level (on the method itself) is keyed by `self` as well and lives as long as the class, so it is shared across calls and across test cases [Certain about the mechanism; whether LeetCode reuses one process across test cases is Unclear]. Define the memoised function inside the method, as above, so each call starts clean. For very deep recursion, see §1.13.

### 3.15.1 `partial` and `total_ordering`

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

## 3.16 `math`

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

### 3.16.1 More of `math`

```python
import math

assert math.comb(100, 50) == 100891344545564193334812497256      # exact, arbitrarily large
assert math.perm(10) == math.factorial(10)
assert math.copysign(3, -0.0) == -3.0
assert math.isclose(math.exp(math.log(10)), 10)
assert math.isclose(math.atan2(1, 1), math.pi / 4)                # angle of the point (x=1, y=1)
assert math.degrees(math.pi) == 180.0 and math.radians(180) == math.pi
assert math.isclose(math.sin(math.pi / 6), 0.5) and math.isclose(math.cos(0), 1)
assert math.floor(7 / 2) == 3 and math.ceil(7 / 2) == 4           # fine for small values; exact formulas in §1.3
assert math.lcm(*range(1, 11)) == 2520                            # 3.9+
assert math.isqrt(10**40) == 10**20                               # exact integer square root
assert math.gcd(0, 0) == 0 and math.gcd(-12, 18) == 6             # gcd is never negative
```

## 3.17 Exact arithmetic: `fractions` and `decimal`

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

## 3.18 `operator`, `random`, `string`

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
assert random.getrandbits(8) < 256               # a random integer with this many bits
xs = list(range(10))
assert sorted(random.choices(xs, k=3))[0] >= 0   # with replacement
assert len(set(random.sample(xs, k=10))) == 10   # without replacement
```

## 3.19 `sys`, `os`, `io`, `time`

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

The standard-input functions (`sys.stdin.readline`, `sys.stdin.buffer.read`, `os.read`) and their measured speeds are in §5.3. `sys.setrecursionlimit` is in §1.13. `sys.set_int_max_str_digits` is in §1.2.2.

## 3.20 `copy`, `dataclasses`, `typing`, `statistics`

`copy.copy` and `copy.deepcopy` are in §2.4.2, `dataclasses` in §4.7, `typing` in §5.1. `statistics` has `mean`, `median`, `mode`; they are slow and float-based, so in solutions compute medians yourself from a sorted list.

```python
import statistics
assert statistics.median([3, 1, 2]) == 2 and statistics.median([4, 1, 2, 3]) == 2.5
assert statistics.mode([1, 2, 2, 3]) == 2
```

---

## 3.21 Operators and conversions

> **Before you read.** What are `~5`, `-8 >> 1`, `bin(-5)` and `5 & -5`? Does `x & 1 == 0` mean `(x & 1) == 0` in Python?

| Operator | Meaning | Example |
|---|---|---|
| `a & b` | AND | `12 & 10 == 8` |
| `a \| b` | OR | `12 \| 10 == 14` |
| `a ^ b` | XOR | `12 ^ 10 == 6` |
| `~a` | NOT, which for Python ints is `-a - 1` | `~5 == -6` |
| `a << k` | shift left, multiply by `2**k` | `3 << 2 == 12` |
| `a >> k` | shift right, floor-divide by `2**k` | `-8 >> 1 == -4` |

```python
assert 12 & 10 == 8 and 12 | 10 == 14 and 12 ^ 10 == 6
assert ~5 == -6 and ~-1 == 0 and ~0 == -1
assert 3 << 2 == 12 and 13 >> 1 == 6 and -8 >> 1 == -4 and -7 >> 1 == -4   # >> floors, like //
assert bin(10) == "0b1010" and bin(10)[2:] == "1010"
assert bin(-5) == "-0b101"                       # a sign and a magnitude, NOT two's complement
assert format(10, "b") == "1010" and format(10, "08b") == "00001010" and f"{10:032b}".count("1") == 2
assert int("1010", 2) == 10 and int("0b1010", 2) == 10 and int("-101", 2) == -5
assert hex(255) == "0xff" and oct(8) == "0o10" and 0b1010 == 10 and 0xFF == 255 and 0o10 == 8

assert (11).bit_length() == 4 and (0).bit_length() == 0           # number of bits needed
assert (11).bit_count() == 3                                       # 3.10+: number of 1 bits (popcount)
assert bin(11).count("1") == 3                                     # the portable popcount
assert (-11).bit_count() == 3                                      # counts bits of the magnitude

a = 5
assert a ^ a == 0 and a ^ 0 == a and (a ^ 7) ^ 7 == a              # XOR cancels itself
```

### 3.21.1 How Python represents negative numbers for bit operations

[Certain] Bitwise operators act as if every integer were written in two's complement with **infinitely many** sign bits to the left: a non-negative number has infinitely many leading 0s, a negative one infinitely many leading 1s. So `-1` is "...1111", `~x` flips every bit (giving `-x - 1`), `x & -x` isolates the lowest set bit, and right shifts of negatives keep shifting in 1s (floor division by a power of two). `bin()` does not show this pattern; it prints a minus sign and the magnitude. To see the low k bits of a negative number, mask it: `x & ((1 << k) - 1)`.

```python
assert -1 & 0xFF == 0xFF                          # ...11111111 & 11111111
assert -6 & 0xFF == 250 and format(-6 & 0xFF, "08b") == "11111010"
assert ~0b1010 & 0xF == 0b0101                    # flip within 4 bits by masking
assert -5 >> 1 == -3 and -5 // 2 == -3            # shifts of negatives floor
assert (12).to_bytes(2, "big") == b"\x00\x0c" and int.from_bytes(b"\x00\x0c", "big") == 12
assert (-1).to_bytes(1, "big", signed=True) == b"\xff"
```

## 3.22 Single-bit idioms

```python
x = 0b10110                                       # 22
k = 2
assert (x >> k) & 1 == 1                          # test bit k
assert x | (1 << 0) == 0b10111                    # set bit 0
assert x & ~(1 << 1) == 0b10100                   # clear bit 1
assert x ^ (1 << 4) == 0b00110                    # toggle bit 4
assert x & (x - 1) == 0b10100                     # clear the lowest set bit
assert x & -x == 0b00010                          # isolate the lowest set bit
assert 1 << (x.bit_length() - 1) == 0b10000       # isolate the highest set bit
n = 16
assert n > 0 and n & (n - 1) == 0                 # power of two test
n = 4
assert (1 << n) - 1 == 0b1111                     # a mask of n ones
assert [i for i in range(5) if 0b10110 >> i & 1] == [1, 2, 4]   # positions of set bits
```

```python
x = 0b101100
positions = []
while x:                                          # visit set bits from lowest to highest
    low = x & -x                                  # the lowest set bit alone
    positions.append(low.bit_length() - 1)        # its index
    x ^= low                                      # remove it
assert positions == [2, 3, 5]
```

## 3.23 Precedence: Python is not C here

In Python, comparisons bind *more loosely* than `&`, `|`, `^`, so `x & 1 == 0` already means `(x & 1) == 0`. (In C, Java and JavaScript it does not.) Arithmetic binds *more tightly* than shifts, which catches people coming the other way.

```python
assert (4 & 1 == 0) is True                       # (4 & 1) == 0
assert 1 << 3 - 1 == 4                            # 1 << (3 - 1), not (1 << 3) - 1
assert (1 << 3) - 1 == 7
assert 2 + 3 << 1 == 10                           # (2 + 3) << 1
assert 6 >> 1 & 1 == 1                            # (6 >> 1) & 1: shifts bind tighter than &
assert -2 ** 2 == -4                              # and ** binds tighter than unary minus
```

When in doubt, add parentheses; nobody marks you down for them.

## 3.24 Masks as sets (bitmask states)

```python
n = 3
all_masks = list(range(1 << n))                   # every subset of {0, 1, 2}
assert len(all_masks) == 8
mask = 0b101
assert [i for i in range(n) if mask & (1 << i)] == [0, 2]   # members
mask |= 1 << 1                                     # add 1
assert mask == (1 << n) - 1                        # "everyone included"
assert bin(mask).count("1") == 3

subs = []                                          # every non-empty submask of a mask
m = 0b1011
sub = m
while sub:
    subs.append(sub)
    sub = (sub - 1) & m
assert sorted(subs) == [0b0001, 0b0010, 0b0011, 0b1000, 0b1001, 0b1010, 0b1011]
```

## 3.25 32-bit emulation

Python ints never overflow and `~` and `>>` act on an infinitely long two's complement. Problems that assume 32-bit integers (Sum of Two Integers 371, Reverse Bits 190, Number of 1 Bits on negative input) need explicit masking.

```python
MASK = 0xFFFFFFFF                                 # 32 ones
def to_unsigned32(x):
    return x & MASK
def to_signed32(u):
    return u - (1 << 32) if u >= (1 << 31) else u

assert to_unsigned32(-1) == 4294967295 and to_signed32(4294967295) == -1
assert to_signed32(to_unsigned32(-123)) == -123
assert bin(-5 & MASK)[2:] == "1" * 29 + "011"     # the 32-bit pattern of -5
n = 0b1011
assert int(format(n, "032b")[::-1], 2) == 0b11010000000000000000000000000000   # reverse 32 bits
```

## 3.26 Big integers: exact, and what that costs

> **Before you read.** How long does it take to print a number with 100,000 digits?

Measured on CPython 3.14 with numbers of about 100,000 decimal digits (about 337,000 bits):

| Operation | Time |
|---|---|
| `a + b` | 0.017 ms |
| `a % 1_000_000_007` | 0.07 ms |
| `a * b` | 16 ms |
| `str(a)` (conversion to decimal text) | 457 ms |

[Certain] Addition and reduction by a small modulus are linear in the length; multiplication is super-linear (Karatsuba); converting to decimal text is the slowest of all in CPython, which is why Python 3.11+ refuses `int(str)` and `str(int)` beyond 4300 digits unless you call `sys.set_int_max_str_digits(0)` (§1.2.2). Lessons:
- Reduce modulo M after every operation instead of computing a huge exact value and reducing at the end.
- Never print or parse a huge number in a loop.
- Big integers are fine for occasional exact values (factorials for a small n, comparing fractions by cross-multiplying 64-bit values).

## 3.27 Modular arithmetic

Problems that say "return the answer modulo 10^9 + 7" want every intermediate value reduced, so numbers stay small and fast.

```python
MOD = 10**9 + 7
a, b = 10**18, 3 * 10**17
assert (a + b) % MOD == ((a % MOD) + (b % MOD)) % MOD
assert (a * b) % MOD == ((a % MOD) * (b % MOD)) % MOD
assert (a - b) % MOD == ((a % MOD) - (b % MOD)) % MOD          # Python's % is never negative here: no "+ MOD" fix needed
assert (5 - 7) % MOD == MOD - 2
inv3 = pow(3, MOD - 2, MOD)                                     # Fermat's little theorem: valid because MOD is prime
assert inv3 == pow(3, -1, MOD) and 3 * inv3 % MOD == 1          # pow(x, -1, m) works for any m coprime to x (3.8+)
assert 10 * pow(4, -1, MOD) % MOD == 10 * pow(4, MOD - 2, MOD) % MOD   # "10 / 4" in modular arithmetic
x = 1
for _ in range(1000):
    x = x * 123456789 % MOD                                     # reduce at every step: values stay below MOD**2 < 2**60
assert x == pow(123456789, 1000, MOD)
```

**Why reduce every step.** Values below `MOD` multiply to less than 2^60, so every intermediate stays a small, fast integer (§1.2.1). Measured: `x = x * c % MOD` in a loop cost about 53 ns per step on CPython 3.14.

The precomputed factorial and inverse-factorial tables that make `n choose k mod p` O(1) are taught on Day 36; their Python form is in the fold in §4.41.

**Traps (bits and big integers)**
- `bin()` of a negative number is not its two's-complement pattern (§3.21.1).
- `1 << n - 1` is `1 << (n - 1)` (§3.23).
- Python ints never overflow; 32-bit problems need explicit masks (§3.25).
- Building a huge exact number and reducing at the end; printing huge numbers (§3.26).
- `1e9 + 7` is a float (§1.5).

