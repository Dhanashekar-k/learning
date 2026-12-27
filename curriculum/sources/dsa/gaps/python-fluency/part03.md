# Python fluency, Part 3: the memory model, hashing, copies and memory limits

This part causes more wrong answers than any algorithm: aliasing, shallow copies, and keys that cannot be hashed. It also explains how `dict` and `set` work inside, which tells you what their costs really are and when they can be attacked.

## 3.1 Names point at objects

> **Before you read.** `grid = [[0] * 3] * 3`, then `grid[0][0] = 1`. What is `grid`? And in backtracking, why does `res.append(path)` give a list of empty lists at the end?

Every value is an object; a name (or a list slot, or a dict value) holds a reference to it. `b = a` makes a second reference to the same object. Whether that matters depends on whether the object can change.

| Type | Mutable? | Hashable (usable as a dict key or set member)? |
|---|---|---|
| `int`, `float`, `bool`, `None` | no | yes |
| `str` | no | yes |
| `tuple` | no | yes, if everything inside is hashable |
| `frozenset` | no | yes |
| `range` | no | yes |
| `list` | yes | **no** |
| `dict`, `defaultdict`, `Counter`, `OrderedDict` | yes | **no** |
| `set` | yes | **no** |
| `deque` | yes | **no** |
| your own class | yes | yes by default (by identity), **no** if you define `__eq__` without `__hash__` (§10.5) |

```python
a = [1, 2]
b = a                                            # same object, two names
b.append(3)
assert a == [1, 2, 3] and a is b

x = 5
y = x
y += 1                                           # ints are immutable: += makes a new object and rebinds y
assert x == 5 and y == 6

s = "ab"
t = s
t += "c"                                         # same for strings
assert s == "ab" and t == "abc"

try:
    {[1, 2]: "x"}
except TypeError as e:
    assert "unhashable type: 'list'" in str(e)
assert {(1, 2): "x"}[(1, 2)] == "x"              # a tuple key works
try:
    hash((1, [2]))                               # but not a tuple that holds a list
except TypeError:
    pass
```

---

## 3.2 `==` compares values, `is` compares identity

```python
a = [1, 2]
b = [1, 2]
assert a == b and a is not b
c = None
assert c is None                                 # the one place to use "is": None (and True/False singletons)
# Never use "is" for numbers or strings; whether equal ints are the same object is an
# implementation detail. 1000 + 1 is 1001 may be True or False depending on how it was computed.
```

---

## 3.3 How hashing works inside `dict` and `set`

> **Before you read.** Why can a tuple be a dict key but a list cannot? Why is a dict lookup "O(1)" but sometimes slow?

### 3.3.1 The table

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

### 3.3.2 The hash and equality contract

Two rules make lookups correct:
1. Objects that are equal must have equal hashes (`a == b` implies `hash(a) == hash(b)`).
2. An object's hash must not change while it is in a table.

Rule 2 is why mutable built-ins (`list`, `dict`, `set`) have no hash: if you could put a list in a set and then append to it, its hash would change and the set could never find it again. Rule 1 is why `1`, `1.0` and `True` are one key (§6.1.4).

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

### 3.3.3 What `hash()` returns for numbers and strings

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

### 3.3.4 When "O(1)" is not: collisions and anti-hash tests

A lookup is O(1) on average because different keys usually land in different slots. If many keys have the **same** hash, every insert walks past all the earlier ones and the table degrades to O(n) per operation.

```python
import time, random

def time_set(keys):
    t = time.perf_counter()
    s = set()
    for k in keys:
        s.add(k)
    return time.perf_counter() - t

n = 4000
M = 2**61 - 1
normal = time_set(range(n))
attack = time_set([k * M for k in range(n)])     # all hash to 0
assert attack > 20 * normal                      # quadratic: measured about 2.9 s for 20,000 such keys

R = random.getrandbits(60)                       # defence: mix a secret random value into every key
safe = time_set([(k * M) ^ R for k in range(n)])
assert safe < attack / 5
```

What this means in practice:
- [Certain] For integers in `0 <= x < 2**61 - 1` (which covers every value up to 10^18), `hash(x) == x`, so distinct values never share a hash; the identical-hash attack above needs values beyond about 2.3 × 10^18, or the `-1`/`-2` pair.
- [Unclear] Whether practical slow-down inputs exist for CPython's probing with smaller values; on adversarial judges with open hacking (Codeforces), people have reported hacks against hash tables in several languages, and Python solutions are a known target. On LeetCode and in interviews this never matters.
- **The defence**, when you suspect it: XOR each integer key with one random value chosen at start-up (`R = random.getrandbits(60)`; key `x ^ R`). For keys below 2^60 the result is still below 2^61 - 1, so lookups stay as fast as before. String keys are already safe because string hashing is randomised per run. A sort-based approach (sort, then scan or binary-search) avoids hashing entirely.

---

## 3.4 Mutable and immutable, in one rule

An object is **immutable** if no operation can change it after creation: `int`, `float`, `bool`, `str`, `tuple`, `frozenset`, `bytes`, `range`, `None`. Every "change" to them builds a new object. An object is **mutable** if methods or assignments change it in place: `list`, `dict`, `set`, `bytearray`, `deque`, most of your own classes. Every name, list slot, dict value or default argument that refers to a mutable object sees every change made through any other reference to it. The next section's traps are all this one rule.

---

## 3.5 Aliasing traps and copies

### 3.5.1 Building lists of lists

```python
bad = [[0] * 3] * 3                              # three references to ONE inner list
bad[0][0] = 1
assert bad == [[1, 0, 0], [1, 0, 0], [1, 0, 0]]
assert bad[0] is bad[1]

good = [[0] * 3 for _ in range(3)]               # a new inner list on each iteration
good[0][0] = 1
assert good == [[1, 0, 0], [0, 0, 0], [0, 0, 0]]

row = [0] * 3                                    # [0] * 3 itself is fine: ints are immutable
row[0] = 9
assert row == [9, 0, 0]

adj_bad = [[]] * 3                               # same trap for adjacency lists
adj_bad[0].append(1)
assert adj_bad == [[1], [1], [1]]
adj = [[] for _ in range(3)]
adj[0].append(1)
assert adj == [[1], [], []]

d_bad = dict.fromkeys("ab", [])                  # and for dict.fromkeys with a mutable value
d_bad["a"].append(1)
assert d_bad == {"a": [1], "b": [1]}
```

### 3.5.2 Shallow and deep copies

A **shallow copy** makes a new outer container whose slots point at the same inner objects. A **deep copy** copies all the way down.

```python
import copy

a = [1, 2, 3]
for c in (a[:], list(a), a.copy(), copy.copy(a)):   # four spellings of a shallow copy of a list
    c.append(4)
    assert a == [1, 2, 3]

grid = [[1, 2], [3, 4]]
shallow = grid.copy()
shallow[0][0] = 99                               # inner lists are shared
assert grid[0][0] == 99
grid = [[1, 2], [3, 4]]
rows_copied = [row[:] for row in grid]           # copy each row: enough for a grid of numbers
rows_copied[0][0] = 99
assert grid[0][0] == 1
deep = copy.deepcopy(grid)                       # copies everything, slower
deep[1][1] = 0
assert grid[1][1] == 4

d = {"k": [1]}
d2 = dict(d)                                     # dict(d) and d.copy() are shallow too
d2["k"].append(2)
assert d["k"] == [1, 2]
s2 = set([1, 2]).copy()
assert s2 == {1, 2}
```

### 3.5.3 The backtracking snapshot

When you record a list that you keep changing, record a copy, or you record a reference that later shows its final state.

```python
def subsets_bad(nums):
    res, path = [], []
    def go(i):
        if i == len(nums):
            res.append(path)                     # the same list object every time
            return
        path.append(nums[i]); go(i + 1); path.pop()
        go(i + 1)
    go(0)
    return res

def subsets_good(nums):
    res, path = [], []
    def go(i):
        if i == len(nums):
            res.append(path[:])                  # a snapshot of the current contents
            return
        path.append(nums[i]); go(i + 1); path.pop()
        go(i + 1)
    go(0)
    return res

assert subsets_bad([1, 2]) == [[], [], [], []]   # every entry is the one path list, which ended empty
assert subsets_good([1, 2]) == [[1, 2], [1], [2], []]
```

### 3.5.4 Passing to functions

The function receives a reference. Mutating the object is visible to the caller; rebinding the parameter name is not.

```python
def mutate(xs):
    xs.append(9)                                 # caller sees this
def rebind(xs):
    xs = [0]                                     # caller does not see this
a = [1]
mutate(a); rebind(a)
assert a == [1, 9]
```

### 3.5.5 `+=` versus `+` on lists

```python
a = [1]
alias = a
a += [2]                                         # in place: extends the same object
assert alias == [1, 2]
a = a + [3]                                      # builds a new list; alias is left behind
assert alias == [1, 2] and a == [1, 2, 3]
```

### 3.5.6 Changing a container while you loop over it

```python
nums = [2, 2, 3, 4]
for x in nums:
    if x == 2:
        nums.remove(x)                           # shifts the list under the loop: the second 2 is skipped
assert nums == [2, 3, 4]

nums = [2, 2, 3, 4]
nums = [x for x in nums if x != 2]               # build a new list instead
assert nums == [3, 4]

d = {"a": 1, "b": 0}
try:
    for k in d:
        if d[k] == 0:
            del d[k]
except RuntimeError as e:
    assert "dictionary changed size during iteration" in str(e)
d = {"a": 1, "b": 0}
for k in list(d):                                # iterate over a copy of the keys
    if d[k] == 0:
        del d[k]
assert d == {"a": 1}
```

Changing a value for an existing key (`d[k] += 1`) during iteration is fine; adding or deleting keys is not. Appending to a list you are iterating is allowed but the loop then visits the new items too, which is almost never what you want.

---

## 3.6 Memory: what things weigh, and memory limits

> **Before you read.** A judge gives 256 MB. Can you hold a list of 10^7 distinct integers? A 5000 × 5000 grid of zeros? 10^6 tuples?

A Python list stores 8-byte *pointers*, one per slot; each pointer refers to a full object elsewhere. So memory is the pointer array plus the objects, and the objects dominate unless they are shared.

```python
import sys
from array import array

assert sys.getsizeof(0) == 28 and sys.getsizeof(2**30) == 32     # an int object: 28 bytes and up
assert sys.getsizeof(1.0) == 24
assert sys.getsizeof("") == 41 and sys.getsizeof("a") == 42     # string header plus one byte per ASCII char
assert sys.getsizeof(()) == 40 or sys.getsizeof(()) == 48       # header size depends on the build
assert sys.getsizeof([]) == 56                                   # an empty list object
assert sys.getsizeof([0] * 1000) == 56 + 8 * 1000                # 8 bytes per slot (all slots point to ONE 0 object)
assert sys.getsizeof(array("i", [0] * 1000)) < 4200              # array stores raw 4-byte ints
assert sys.getsizeof(bytearray(1000)) < 1100                     # 1 byte per element
# getsizeof counts only the container itself, never the objects its slots point to.
```

Measured with `tracemalloc` on CPython 3.14 (objects included):

| Structure | Memory |
|---|---|
| list of 10^6 **distinct** ints (`[i for i in range(10**6)]`) | about 40 MB (8-byte pointer + 32-byte int each) |
| 1000 × 1000 grid of zeros (`[[0] * 1000 for _ in range(1000)]`) | about 8 MB (pointers only: every slot points at the one cached `0`) |
| list of 10^6 pairs `(i, i)` | about 104 MB |
| `dict` with 10^6 int keys and values | about 74 MB |
| `set` of 10^6 ints | about 66 MB |
| `array("i")` of 10^6 ints | about 4 MB |
| `bytearray` of 10^6 flags | about 1 MB |

[Certain for CPython 3.14 here; PyPy stores lists of small ints much more compactly (unboxed) [Likely]] Rules for memory-tight problems:
- Small ints from -5 to 256 are shared, so a big grid of small counts or booleans costs only its pointers. Values that are all different (indices, prefix sums) cost an object each.
- Prefer flat lists and parallel lists of numbers over lists of tuples or small objects; 10^6 tuples cost two and a half times 10^6 ints.
- `array` (typecodes `"b"`, `"i"`, `"q"`, `"d"`) and `bytearray` store raw machine values: 1 to 8 bytes per element (§4.9).
- Keep only two DP rows instead of the full table when each row depends only on the previous one (§11.27).
- `del` a large structure (or let its name be rebound) as soon as you are done; CPython frees it immediately (§1.3).

**Traps (Part 3)**
- `[[0] * m] * n` and `[[]] * n` share one inner list (§3.5.1).
- `res.append(path)` instead of `res.append(path[:])` (§3.5.3).
- `list.copy()`, `dict(d)` and `a[:]` are shallow (§3.5.2).
- Lists, dicts and sets cannot be keys; freeze them into tuples or frozensets (§3.3.2).
- Set iteration order is not stable across runs for strings (§3.3.3).
- Mutating a container while iterating over it (§3.5.6).
