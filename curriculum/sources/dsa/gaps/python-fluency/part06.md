# Python fluency, Part 6: hash containers and `collections`

How the hash table underneath works is in §3.3; this part is about using each container.

## 6.1 `dict`

> **Before you read.** What is the difference between `d[k]`, `d.get(k)` and `d.setdefault(k, [])` when `k` is missing? Which one changes `d`?

A dict maps hashable keys to values with average O(1) insert, lookup and delete, and (3.7+) iterates in insertion order.

### 6.1.1 Creating

```python
d = {}
d = dict()
d = {"a": 1, "b": 2}
assert dict(a=1, b=2) == d                        # keyword form (keys must be valid names)
assert dict([("a", 1), ("b", 2)]) == d            # from pairs
assert dict(zip("ab", [1, 2])) == d               # from two parallel sequences
assert {c: i for i, c in enumerate("ab")} == {"a": 0, "b": 1}   # comprehension
assert dict.fromkeys("ab", 0) == {"a": 0, "b": 0} # same value for every key (only for immutable values: §3.5)
pos = {x: i for i, x in enumerate([5, 7, 5])}
assert pos == {5: 2, 7: 1}                        # a later duplicate overwrites: last index wins
first = {}
for i, x in enumerate([5, 7, 5]):
    first.setdefault(x, i)                        # keep the first index instead
assert first == {5: 0, 7: 1}
```

### 6.1.2 Reading, writing, deleting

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

### 6.1.3 Iterating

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

### 6.1.4 Keys: what is allowed, and a surprise

Keys must be hashable (§3.1): numbers, strings, tuples of hashables, frozensets. Keys that are equal are the same key, and `1 == 1.0 == True`.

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

### 6.1.5 The complete method list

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

### 6.1.6 A dict that computes missing values: `__missing__`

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

## 6.2 Cost of dict operations

| Operation | Average | Worst |
|---|---|---|
| `d[k]`, `d[k] = v`, `k in d`, `del d[k]`, `d.get`, `d.pop(k)` | O(1) | O(n) |
| `len(d)` | O(1) | |
| iterate keys, values or items | O(n) | |
| `v in d.values()` | O(n) | |
| `d.copy()`, `dict(d)` | O(n) | |

[Certain] The worst case comes from hash collisions. [Likely] For integer keys CPython's hash is close to the value itself, so specially built inputs can force collisions; this matters on adversarial judges (some competitive-programming sites) and essentially never on LeetCode or in interviews.

## 6.3 `set` and `frozenset`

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

### 13.1 `frozenset`: a hashable set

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

### 13.2 Visited marks for grids: a set of tuples or a 2D list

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

### 13.3 Cost

| Operation | Average | Worst |
|---|---|---|
| `x in s`, `s.add(x)`, `s.remove(x)`, `s.discard(x)` | O(1) | O(n) |
| `a | b` | O(len(a) + len(b)) | |
| `a & b` | O(min(len(a), len(b))) | |
| `a - b` | O(len(a)) | |
| `a <= b` | O(len(a)) | |
| `set(iterable)` | O(n) | |

### 6.3.1 `frozenset`: a hashable set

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

### 6.3.2 Visited marks for grids: a set of tuples or a 2D list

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

Measured on CPython 3.14: adding 10^6 `(r, c)` tuples to a set cost about 320 ns each; adding the encoded integers `r * C + c` about 70 ns; setting cells of a 2D `bool` list about 16 ns. On PyPy: 173, 38 and 3 ns.

### 6.3.3 Cost

| Operation | Average | Worst |
|---|---|---|
| `x in s`, `s.add(x)`, `s.remove(x)`, `s.discard(x)` | O(1) | O(n) |
| `a | b` | O(len(a) + len(b)) | |
| `a & b` | O(min(len(a), len(b))) | |
| `a - b` | O(len(a)) | |
| `a <= b` | O(len(a)) | |
| `set(iterable)` | O(n) | |

### 6.3.4 The complete method list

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

## 6.4 `deque`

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

**Inside.** [Certain] A `deque` is a doubly linked list of fixed-size blocks (64 slots each in CPython), with pointers to the first and last used slots. Appending or popping at either end touches only the end block, so it is O(1) with no shifting; reaching the middle means walking blocks, so `q[i]` is O(n) away from the ends. Measured on CPython 3.14: an `append` plus a `popleft` cost about 78 ns together (15 ns on PyPy), and emptying 10^5 items took 0.0067 s against 13 s for a list's `pop(0)` (§4.1).

## 6.5 `defaultdict`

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

**How it works.** `defaultdict` is a `dict` subclass whose `__missing__` (§6.1.6) calls the factory, stores the result under the key and returns it. That is the whole mechanism, and it explains the trap: only `d[k]` calls `__missing__`; `get`, `in` and iteration never do.

## 6.6 `Counter`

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

`Counter` is a dict subclass, so everything in §6.1 works on it. When you compare `len(counter)` to "number of distinct items", delete zero counts first; this is the most common Counter bug in window problems.

**How it works.** `Counter` is a `dict` subclass whose `__missing__` returns 0 *without* storing it (unlike `defaultdict`). `most_common()` sorts all items (O(n log n)); `most_common(k)` uses a heap (O(n log k)) [Certain from the CPython source].

## 6.7 `OrderedDict`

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

## 6.8 `namedtuple`, and `ChainMap` in brief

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

**Traps (Part 6)**
- `{}` is a dict; the empty set is `set()` (§6.3).
- `d[k]` on a `defaultdict` inserts; `c[k]` on a `Counter` does not (§6.5, §6.6).
- Zero counts in a `Counter` still occupy keys (§6.6).
- A `deque` cannot be sliced, and its middle is O(n) (§6.4).
- Set order is not something you can output (§3.3.3).
