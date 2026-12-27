# Python fluency, Part 4: sequences (list, tuple, range, array, bytearray) and sorting

## 4.1 What a `list` is inside

> **Before you read.** Why is `append` O(1) when the list sometimes has to grow? Why is `pop(0)` O(n)? How long do 10^5 calls to `pop(0)` take?

[Certain] A `list` is a *dynamic array*: one contiguous block of 8-byte pointers, plus a count of how many slots are in use. When `append` finds the block full, CPython allocates a bigger block (about 12.5% larger plus a little, for big lists), copies the pointers over, and frees the old block. Because the block grows by a constant fraction each time, the total copying over n appends is O(n), so each append costs O(1) on average ("amortised").

```python
import sys
a, sizes = [], []
for i in range(200):
    a.append(i)
    sizes.append(sys.getsizeof(a))
grows = sum(1 for x, y in zip(sizes, sizes[1:]) if y > x)
assert grows < 30                                # 200 appends, fewer than 30 reallocations
assert sizes[-1] - 56 >= 8 * 200                 # the block holds at least 200 pointers, often a few spare
```

Removing or inserting anywhere but the end shifts every later pointer by one slot. `pop(0)` on a list of n items moves n - 1 pointers, so emptying a list from the front is O(n²) in total. Measured on CPython 3.14 in this workspace: emptying a 10^4-item list with `pop(0)` took 0.12 s; a 10^5-item list took 13 s (ten times the items, a hundred times the time). The same with `deque.popleft()` took 0.0067 s (§6.4).

## 4.2 Creating, indexing and slicing

### 4.2.1 Creating lists

```python
empty = []
also_empty = list()
zeros = [0] * 5
assert zeros == [0, 0, 0, 0, 0]
assert list(range(5)) == [0, 1, 2, 3, 4]
assert list("abc") == ["a", "b", "c"]            # any iterable
assert list({"x": 1, "y": 2}) == ["x", "y"]      # a dict gives its keys
assert [x * x for x in range(4)] == [0, 1, 4, 9]
assert [x for x in range(10) if x % 3 == 0] == [0, 3, 6, 9]
assert [None] * 3 == [None, None, None]
assert [float("inf")] * 2 == [float("inf"), float("inf")]
n, m = 2, 3
grid = [[0] * m for _ in range(n)]               # n rows, m columns (§3.5)
assert grid == [[0, 0, 0], [0, 0, 0]]
assert len(grid) == n and len(grid[0]) == m
nums = list(map(int, "3 1 2".split()))
assert nums == [3, 1, 2]
```

### 4.2.2 Indexing and slicing

Indices run `0 .. len - 1`; negative indices count from the end (`-1` is the last). A slice `a[start:stop:step]` copies the elements from `start` up to but not including `stop`. Slices never raise for out-of-range bounds; single indices do.

```python
a = [10, 20, 30, 40, 50]
assert a[0] == 10 and a[-1] == 50 and a[-2] == 40
assert a[1:3] == [20, 30]
assert a[:2] == [10, 20] and a[3:] == [40, 50]
assert a[:] == a and a[:] is not a              # a full copy
assert a[::2] == [10, 30, 50]
assert a[::-1] == [50, 40, 30, 20, 10]          # reversed copy
assert a[-2:] == [40, 50]                       # last two
assert a[:-1] == [10, 20, 30, 40]               # all but the last
assert a[4:1:-1] == [50, 40, 30]                # backwards slice: start > stop
assert a[10:] == [] and a[2:2] == []            # out of range or empty: no error
try:
    a[10]
except IndexError as e:
    assert str(e) == "list index out of range"

b = [1, 2, 3, 4, 5]
b[1:3] = [9]                                    # slice assignment can change the length
assert b == [1, 9, 4, 5]
b[1:1] = [7, 7]                                 # insert without removing
assert b == [1, 7, 7, 9, 4, 5]
b[::2] = [0, 0, 0]                              # extended slice: lengths must match
assert b == [0, 7, 0, 9, 0, 5]
del b[0]
del b[-2:]
assert b == [7, 0, 9]
c = [1, 2, 3, 4]
c[1:3] = c[1:3][::-1]                           # reverse a sub-range in place (via two copies)
assert c == [1, 3, 2, 4]
```

[Certain] A slice costs O(k) time and memory for k elements. `helper(nums[1:])` inside recursion copies the rest of the list at every level and turns O(n) into O(n²); pass indices instead.

### 4.2.3 How slice bounds are filled in

A slice `a[start:stop:step]` is the object `slice(start, stop, step)`. Missing parts get defaults that depend on the sign of `step`:

| `step` | missing `start` | missing `stop` |
|---|---|---|
| positive (or missing) | 0 | `len(a)` (go to the end) |
| negative | `len(a) - 1` (the last element) | "before index 0" (go past the beginning) |

Negative `start`/`stop` count from the end (`-1` is `len(a) - 1`), and out-of-range values are clipped silently. A slice with a negative step walks backwards and includes `start`, excludes `stop`.

```python
a = [0, 1, 2, 3, 4, 5]
assert a[::-1] == [5, 4, 3, 2, 1, 0]
assert a[4::-1] == [4, 3, 2, 1, 0]               # from index 4 back to the start
assert a[:1:-1] == [5, 4, 3, 2]                  # from the end back to (not including) index 1
assert a[-1:-4:-1] == [5, 4, 3]                  # the last three, reversed
assert a[1:5:2] == [1, 3]
assert a[::-2] == [5, 3, 1]
s = slice(1, 4)
assert a[s] == a[1:4] == [1, 2, 3]               # a slice object can be stored and reused
assert s.indices(len(a)) == (1, 4, 1)            # the bounds after filling in and clipping
assert slice(None, None, -1).indices(6) == (5, -1, -1)
i, j = 1, 4
assert a[i:j + 1][::-1] == a[j:i - 1:-1] == [4, 3, 2, 1]      # reverse of a[i..j]; but see below when i == 0
assert a[4:-1:-1] == []                          # -1 means "the last element", not "before 0": empty
assert a[4::-1] == [4, 3, 2, 1, 0]               # to reverse down to index 0, leave stop empty
```

The last two lines are the classic bug when reversing a sub-range `a[i..j]` with a negative step: when `i` is 0, `stop = i - 1 = -1` means the last element and the slice comes out empty. Write `a[i:j + 1][::-1]` instead.

```python
a = [0, 1, 2, 3, 4, 5]
del a[::2]                                       # delete every other element
assert a == [1, 3, 5]
a[1:2] = []                                      # deleting through slice assignment
assert a == [1, 5]
a[len(a):] = [7, 8]                              # appending through slice assignment
assert a == [1, 5, 7, 8]
```

## 4.3 Every list method

```python
a = [3, 1, 2]
a.append(4)                                     # add one item at the end
assert a == [3, 1, 2, 4]
a.extend([5, 6])                                # add every item of an iterable
assert a == [3, 1, 2, 4, 5, 6]
a.extend("xy")                                  # careful: a string is an iterable of characters
assert a[-2:] == ["x", "y"]
del a[-2:]
a.append([7, 8])                                # append adds the list as ONE item
assert a[-1] == [7, 8] and len(a) == 7
a.pop()

a.insert(0, 0)                                  # insert before index 0: O(n)
assert a == [0, 3, 1, 2, 4, 5, 6]
a.insert(100, 9)                                # an index past the end appends
assert a[-1] == 9

assert a.pop() == 9                             # remove and return the last: O(1)
assert a.pop(0) == 0                            # remove and return index 0: O(n)
assert a == [3, 1, 2, 4, 5, 6]
a.remove(4)                                     # remove the FIRST occurrence of a value: O(n)
assert a == [3, 1, 2, 5, 6]
try:
    a.remove(42)
except ValueError:
    pass                                        # missing value
assert a.index(2) == 2                          # index of the first occurrence: O(n)
try:
    a.index(42)
except ValueError:
    pass
assert [1, 2, 1].index(1, 1) == 2               # search from position 1
assert [1, 2, 1, 1].count(1) == 3               # O(n)
assert (5 in a) and (42 not in a)               # membership: O(n), a linear scan

b = [3, 1, 2]
b.reverse()                                     # in place, returns None
assert b == [2, 1, 3]
b.sort()                                        # in place, returns None (§4.10)
assert b == [1, 2, 3]
b2 = b.copy()
b.clear()
assert b == [] and b2 == [1, 2, 3]

try:
    [].pop()
except IndexError as e:
    assert str(e) == "pop from empty list"

assert len([1, 2]) == 2 and sum([1, 2, 3]) == 6
assert min([4, 2, 8]) == 2 and max([4, 2, 8]) == 8
assert max([], default=0) == 0                  # max([]) alone raises ValueError
assert max(["bb", "a", "ccc"], key=len) == "ccc"
assert min([(2, "b"), (1, "z"), (1, "a")]) == (1, "a")   # tuples compare element by element
assert max(3, 7, 5) == 7                        # also takes separate arguments
assert [1, 2] + [3] == [1, 2, 3] and [0, 1] * 2 == [0, 1, 0, 1]
assert [1, 2, 3] < [1, 3] and [1, 2] < [1, 2, 0]   # lists compare lexicographically
assert sorted([3, 1, 2]) == [1, 2, 3]           # a new sorted list; the original is unchanged
```

`a.sort()` and `a.reverse()` return `None`. Writing `a = a.sort()` sets `a` to `None`. The same holds for `append`, `extend`, `insert`, `remove`, `clear` on lists and `add`, `update` on sets.

## 4.4 A list as a stack

The end of a list is the top of a stack: `append` pushes, `pop()` pops, `[-1]` peeks, all O(1). Check emptiness before you pop or peek.

```python
stack = []
for ch in "([])":
    if ch in "([":
        stack.append(ch)
    else:
        top = stack.pop()
        assert (top, ch) in {("(", ")"), ("[", "]")}
assert not stack                                 # empty list is falsy
stack = [1, 2, 3]
assert stack[-1] == 3                            # peek
while stack and stack[-1] > 1:                   # pop while a condition holds; "stack and" guards the peek
    stack.pop()
assert stack == [1]
```

Never use a list as a queue: `pop(0)` is O(n). Use `collections.deque` (§6.4).

## 4.5 2D and 3D lists

```python
grid = [[1, 2, 3],
        [4, 5, 6]]
R, C = len(grid), len(grid[0])                   # rows, columns
assert (R, C) == (2, 3)
assert grid[1][2] == 6                           # row first, then column
assert [row[1] for row in grid] == [2, 5]        # a column
assert [x for row in grid for x in row] == [1, 2, 3, 4, 5, 6]   # flatten: outer loop first
assert [list(col) for col in zip(*grid)] == [[1, 4], [2, 5], [3, 6]]   # transpose
assert sum(map(sum, grid)) == 21
assert [list(r) for r in zip(*grid[::-1])] == [[4, 1], [5, 2], [6, 3]]  # rotate 90 degrees clockwise

for r in range(R):
    for c in range(C):
        grid[r][c] *= 10
assert grid[0] == [10, 20, 30]

rows = ["#.", ".#"]                              # grids often arrive as strings, which are immutable
board = [list(s) for s in rows]                  # convert to lists of characters to edit
board[0][1] = "#"
assert ["".join(r) for r in board] == ["##", ".#"]

flat_index = 5                                   # row-major index to (row, col) and back
r, c = divmod(flat_index, C)
assert (r, c) == (1, 2) and r * C + c == 5
```

§11.21 covers grid neighbours, bounds checks and visited marks.

### 4.5.1 Three dimensions, and the order of the comprehensions

```python
X, Y, Z = 2, 3, 4
cube = [[[0] * Z for _ in range(Y)] for _ in range(X)]    # cube[x][y][z]: the outermost comprehension is the first index
assert len(cube) == X and len(cube[0]) == Y and len(cube[0][0]) == Z
cube[1][2][3] = 7
assert sum(v for plane in cube for row in plane for v in row) == 7   # no aliasing: one cell changed
```

### 4.5.2 Speed of grid access, measured

Reading every cell of a 1000 × 1000 grid (Part 12 has the method):

| Access pattern | CPython 3.14 | PyPy 3.11 |
|---|---|---|
| `g[i][j]` in a double loop | 26 ns per cell | 3.1 ns |
| `row = g[i]` once per row, then `row[j]` | 20 ns | 2.3 ns |
| flat list `g[base + j]` with `base = i * m` | 30 ns | 2.2 ns |

So on CPython, hoisting the row out of the inner loop is the cheap win; flattening to 1D does not help (the extra addition costs as much as the saved index). On PyPy, both help a little. Flattening still pays off for memory (one list instead of n) and when you encode cells as single integers for sets and queues (§11.21).

## 4.6 Cost of list operations

| Operation | Cost | Note |
|---|---|---|
| `a[i]`, `a[i] = x`, `len(a)` | O(1) | |
| `a.append(x)`, `a.pop()` | O(1) amortised | |
| `a.pop(0)`, `a.insert(0, x)` | O(n) | everything shifts |
| `a.pop(i)`, `a.insert(i, x)`, `del a[i]` | O(n - i) | |
| `x in a`, `a.index(x)`, `a.count(x)`, `a.remove(x)` | O(n) | linear scan |
| `a[i:j]` | O(j - i) | copies |
| `a + b` | O(len(a) + len(b)) | new list |
| `a.extend(b)`, `a += b` | O(len(b)) amortised | |
| `a.sort()`, `sorted(a)` | O(n log n) | Timsort, stable; O(n) on already-sorted input [Certain] |
| `a.reverse()`, `a[::-1]` | O(n) | |
| `min(a)`, `max(a)`, `sum(a)` | O(n) | inside a loop this is O(n²) |
| `[0] * n` | O(n) | |
| `a == b` | O(n) | |

[Certain] Each of these costs is from the CPython design (the Python wiki's TimeComplexity page lists the same). An O(n) call inside an O(n) loop is O(n²): the most common hidden cost in a solution that "looks linear".

## 4.7 `tuple`

> **Before you read.** Is `(5)` a tuple? Can a tuple that contains a list be a dict key?

A tuple is an immutable sequence. Use it for fixed-size records (a coordinate, an edge, a heap entry, a DP state) and whenever you need something hashable.

```python
p = (3, 4)
q = 3, 4                                         # the parentheses are optional; the comma makes the tuple
assert p == q
one = (5,)                                       # a one-element tuple needs the trailing comma
assert type(one) is tuple and type((5)) is int
empty = ()
assert len(empty) == 0
assert tuple([1, 2]) == (1, 2) and tuple("ab") == ("a", "b")

x, y = p                                         # unpacking
assert p[0] == 3 and p[-1] == 4 and p[::-1] == (4, 3)
assert (1, 2) + (3,) == (1, 2, 3)
assert (1, 2, 2).count(2) == 2 and (1, 2).index(2) == 1
try:
    p[0] = 9
except TypeError:
    pass                                         # immutable

assert (1, 2) < (1, 3) and (1, 2) < (2, 0) and (1,) < (1, 0)   # lexicographic comparison

visited = {(0, 0), (1, 2)}                       # coordinates in a set
assert (1, 2) in visited
memo = {(3, "a"): 7}                             # a multi-part DP state as a dict key
assert memo[(3, "a")] == 7 and memo[3, "a"] == 7 # the parentheses can be dropped when indexing

state = [1, 0, 2]
key = tuple(state)                               # freeze a list to use it as a key
assert {key: True}[(1, 0, 2)]

edges = [(0, 1, 5), (1, 2, 3)]                   # (u, v, weight)
for u, v, w in edges:
    assert w > 0
```

`namedtuple` (§6.8) gives tuples field names. A tuple holding a mutable object is itself not hashable (§3.1).

**Tuple versus list for records.** Creating a 2-tuple measured about 23 ns on CPython 3.14, a 2-element list about 35 ns; tuples also use less memory and can be dict keys. Use tuples for fixed records (coordinates, heap entries, states) and lists when you need to change the contents.

## 4.8 `range` in depth

A `range` is an immutable sequence object: indexing, slicing, `len`, `in` (for integers), `reversed`, `index` and `count` all work without building a list, and all except iteration are O(1).

```python
r = range(2, 20, 3)
assert list(r) == [2, 5, 8, 11, 14, 17]
assert r[-1] == 17 and r[1:3] == range(5, 11, 3) and len(r) == 6
assert r.index(11) == 3 and 11 in r and 12 not in r
assert list(reversed(r)) == [17, 14, 11, 8, 5, 2]
assert range(0, 10, 2) == range(0, 9, 2)         # equal if they produce the same numbers
assert len(range(10**18)) == 10**18               # no memory used
```

## 4.9 `array` and `bytearray`: compact numeric storage

When memory is tight (§3.6) or you need a large boolean table, store raw machine values instead of pointers to objects.

```python
from array import array

a = array("i", [0]) * 5                          # typecode "i": signed 32-bit int (4 bytes each)
a[2] = 7
assert a.tolist() == [0, 0, 7, 0, 0] and a.itemsize == 4
b = array("q", range(5))                         # "q": signed 64-bit int (8 bytes)
b.append(10**18)
assert b[-1] == 10**18
try:
    array("i", [2**31])                          # values must fit the type
except OverflowError:
    pass
d = array("d", [0.5, 1.5])                       # "d": 64-bit float
assert sum(d) == 2.0
# Typecodes: "b"/"B" 1 byte, "h"/"H" 2, "i"/"I" 4, "q"/"Q" 8 (lowercase signed, uppercase unsigned), "d" float.

flags = bytearray(10)                            # ten zero bytes: a compact boolean array
flags[3] = 1
assert flags[3] == 1 and sum(flags) == 1          # indexing a bytearray gives ints 0..255
n = 30
mark = bytearray(n)
k = 3
mark[k::k] = b"\x01" * len(range(k, n, k))        # mark every k-th slot in ONE C-level operation
assert [i for i in range(n) if mark[i]] == [3, 6, 9, 12, 15, 18, 21, 24, 27]
assert mark.count(1) == 9                         # count runs in C as well
assert bytearray(b"abc")[0] == 97
```

The slice assignment `mark[k::k] = b"\x01" * count` writes thousands of slots without a Python-level loop; the right side's length must equal the slice's length, which `len(range(start, stop, step))` computes exactly. Number-theory days use this pattern.

[Likely] Reading and writing single `array` elements is a little slower than list elements in CPython (each access converts between a raw value and an int object), so use `array` for memory, not speed. `memoryview` lets you slice an `array` or `bytearray` without copying; you will rarely need it.

## 4.10 Sorting in depth

> **Before you read.** How do you sort words by frequency descending, then alphabetically ascending, in one call? Why can't you just write `reverse=True`? Which is faster to sort on PyPy: a million pairs, or a million integers that encode the pairs?

### 4.10.1 What `sort` does

[Certain] Python sorts with *Timsort*: a merge sort that first finds already-ordered runs in the data. It is **stable** (equal keys keep their order), O(n log n) in the worst case, and O(n) on input that is already sorted or reverse-sorted. With `key=f`, Python calls `f` exactly once per element, stores the keys, sorts by them, and never calls `f` again; so an expensive key costs n calls, not n log n.

```python
calls = 0
def key(x):
    global calls
    calls += 1
    return -x
data = list(range(1000))
data.sort(key=key)
assert calls == 1000 and data[0] == 999          # one key call per element
```

### 4.10.2 `sort` versus `sorted`

```python
a = [3, 1, 2]
b = sorted(a)                                    # new list, any iterable, original unchanged
assert b == [1, 2, 3] and a == [3, 1, 2]
a.sort()                                         # in place, lists only, returns None
assert a == [1, 2, 3]
assert sorted("cab") == ["a", "b", "c"]          # sorted() of a string gives a LIST of characters
assert "".join(sorted("cab")) == "abc"
assert sorted({"b": 1, "a": 2}) == ["a", "b"]    # a dict sorts its keys
assert sorted([3, 1, 2], reverse=True) == [3, 2, 1]
assert sorted([[1, 3], [0, 9], [1, 2]]) == [[0, 9], [1, 2], [1, 3]]   # lists and tuples: first item, then next
```

### 4.10.3 Keys

`key=f` sorts by `f(item)`; the items themselves come out. A tuple key sorts by its first part, then breaks ties with the next.

```python
words = ["banana", "Apple", "cherry", "kiwi"]
assert sorted(words, key=len) == ["kiwi", "Apple", "banana", "cherry"]
assert sorted(words) == ["Apple", "banana", "cherry", "kiwi"]            # uppercase sorts before lowercase
assert sorted(words, key=str.lower) == ["Apple", "banana", "cherry", "kiwi"]

intervals = [[5, 6], [1, 4], [2, 3]]
intervals.sort(key=lambda iv: iv[0])             # by start
assert intervals == [[1, 4], [2, 3], [5, 6]]
intervals.sort(key=lambda iv: iv[1])             # by end
assert intervals == [[2, 3], [1, 4], [5, 6]]

people = [("ann", 30), ("bob", 25), ("cat", 30)]
assert sorted(people, key=lambda p: p[1]) == [("bob", 25), ("ann", 30), ("cat", 30)]

# Mixed directions: negate the numeric part you want descending.
cnt = {"b": 2, "a": 2, "c": 5}
assert sorted(cnt, key=lambda w: (-cnt[w], w)) == ["c", "a", "b"]       # frequency desc, word asc
assert sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0])) == [("c", 5), ("a", 2), ("b", 2)]

from operator import itemgetter
assert sorted(people, key=itemgetter(1, 0)) == [("bob", 25), ("ann", 30), ("cat", 30)]

idx = sorted(range(3), key=lambda i: [30, 10, 20][i])   # argsort: indices in order of their values
assert idx == [1, 2, 0]
```

### 4.10.4 Stability and `reverse=True`

[Certain] Python's sort is stable: items with equal keys keep their original order. `reverse=True` keeps that stability (ties stay in original order). Sorting and then reversing the result does not: it flips the ties too.

```python
data = [("b", 2), ("a", 1), ("c", 2), ("d", 1)]
assert sorted(data, key=lambda t: t[1], reverse=True) == [("b", 2), ("c", 2), ("a", 1), ("d", 1)]
assert sorted(data, key=lambda t: t[1])[::-1] == [("c", 2), ("b", 2), ("d", 1), ("a", 1)]

# Stability lets you sort by several keys in passes, least important first:
data = [("b", 2), ("a", 2), ("c", 1)]
data.sort(key=lambda t: t[0])                    # secondary key: name ascending
data.sort(key=lambda t: t[1], reverse=True)      # primary key: number descending
assert data == [("a", 2), ("b", 2), ("c", 1)]
# That two-pass trick is how you sort descending by a STRING (which you cannot negate)
# and ascending by something else.
```

### 4.10.5 Custom comparators with `cmp_to_key`

When the order is defined by comparing two items rather than by a key of one item (Largest Number, 179), write a comparator returning negative, zero or positive, and wrap it.

```python
from functools import cmp_to_key

def cmp(a, b):                                   # a before b if a + b is the larger string
    if a + b > b + a:
        return -1
    if a + b < b + a:
        return 1
    return 0

nums = [3, 30, 34, 5, 9]
s = "".join(sorted(map(str, nums), key=cmp_to_key(cmp)))
assert s == "9534330"
```

**Traps (§4.10)**
- `a = a.sort()` makes `a` None.
- `sorted(s)` of a string is a list, not a string.
- Sorting a list that contains `None` and numbers raises `TypeError`.
- Sorting inside a loop is O(n² log n). Sort once, or keep a heap or sorted container.
- Negating a key works for numbers only. For strings, use two stable passes or `cmp_to_key`.

### 4.10.6 Sorting by a custom alphabet

```python
order = "hlabcdefgijkmnopqrstuvwxyz"                 # Verifying an Alien Dictionary (953) style
rank = {c: i for i, c in enumerate(order)}
words = ["hello", "leetcode", "hell"]
assert sorted(words, key=lambda w: [rank[c] for c in w]) == ["hell", "hello", "leetcode"]
# A list (or tuple) key compares element by element, and a prefix sorts first: exactly dictionary order.
```

### 4.10.7 Speed of sorting, measured

Sorting 10^6 random items (Part 12 has the method):

| What is sorted | CPython 3.14 | PyPy 3.11 |
|---|---|---|
| ints | 0.28 s | 0.15 s |
| pairs (tuples) | 1.12 s | 2.49 s |
| pairs with `key=lambda p: p[1]` | 0.69 s | 1.58 s |
| pairs with `key=itemgetter(1)` | 0.62 s | 1.43 s |
| ints that encode the pairs | 0.57 s | 0.14 s |

Tuples are expensive to compare (each comparison looks inside both tuples), and PyPy is slower than CPython here. **The encoding trick:** when both parts are non-negative integers below a bound `B`, sort `a * B + b` as one integer; decode with `divmod`.

```python
B = 10**6
pairs = [(3, 1), (1, 9), (3, 0), (1, 2)]
enc = sorted(a * B + b for a, b in pairs)
assert [divmod(x, B) for x in enc] == sorted(pairs)
desc_second = sorted(a * B + (B - 1 - b) for a, b in pairs)        # first ascending, second descending
assert [(x // B, B - 1 - x % B) for x in desc_second] == [(1, 9), (1, 2), (3, 1), (3, 0)]
idx = sorted(range(4), key=lambda i: pairs[i])                        # argsort through tuples...
idx2 = [x % 4 for x in sorted(pairs[i][0] * 4 * B + pairs[i][1] * 4 + i for i in range(4))]
assert idx == idx2 == [3, 1, 2, 0]                                    # ...or by packing the index into the int
```

On PyPy the encoding is about 17 times faster than sorting tuples; on CPython about twice. Keep the key below 2^63 for PyPy (§1.5.1).

**Traps (Part 4)**
- `pop(0)` and `insert(0, x)` in a loop: O(n²) (§4.1).
- Reversing a sub-range with a negative-step slice when the range starts at 0 (§4.2.3).
- `a = a.sort()`; `sorted(s)` of a string returns a list (§4.10.2).
- `reverse=True` keeps ties in original order; sorting then reversing does not (§4.10.4).
- Tuple sorts are slow on PyPy; encode (§4.10.7).
