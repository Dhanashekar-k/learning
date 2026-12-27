# Python fluency, Part 2 of 5: memory, sequences, strings and sorting

*How Python names and copies objects, then lists, tuples, ranges, strings and sorting, from everyday use to what happens inside.*

## 2.1 Names point at objects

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
| your own class | yes | yes by default (by identity), **no** if you define `__eq__` without `__hash__` (§4.5) |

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

## 2.2 `==` compares values, `is` compares identity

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

## 2.3 Mutable and immutable, in one rule

An object is **immutable** if no operation can change it after creation: `int`, `float`, `bool`, `str`, `tuple`, `frozenset`, `bytes`, `range`, `None`. Every "change" to them builds a new object. An object is **mutable** if methods or assignments change it in place: `list`, `dict`, `set`, `bytearray`, `deque`, most of your own classes. Every name, list slot, dict value or default argument that refers to a mutable object sees every change made through any other reference to it. The next section's traps are all this one rule.

---

## 2.4 Aliasing traps and copies

### 2.4.1 Building lists of lists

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

### 2.4.2 Shallow and deep copies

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

### 2.4.3 The backtracking snapshot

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

### 2.4.4 Passing to functions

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

### 2.4.5 `+=` versus `+` on lists

```python
a = [1]
alias = a
a += [2]                                         # in place: extends the same object
assert alias == [1, 2]
a = a + [3]                                      # builds a new list; alias is left behind
assert alias == [1, 2] and a == [1, 2, 3]
```

### 2.4.6 Changing a container while you loop over it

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

## 2.5 Lists: creating, indexing and slicing

### 2.5.1 Creating lists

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
grid = [[0] * m for _ in range(n)]               # n rows, m columns (§2.4)
assert grid == [[0, 0, 0], [0, 0, 0]]
assert len(grid) == n and len(grid[0]) == m
nums = list(map(int, "3 1 2".split()))
assert nums == [3, 1, 2]
```

### 2.5.2 Indexing and slicing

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

### 2.5.3 How slice bounds are filled in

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

## 2.6 Every list method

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
b.sort()                                        # in place, returns None (§2.22)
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

## 2.7 A list as a stack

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

Never use a list as a queue: `pop(0)` is O(n). Use `collections.deque` (§3.5).

## 2.8 2D and 3D lists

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

§4.22 covers grid neighbours, bounds checks and visited marks.

### 2.8.1 Three dimensions, and the order of the comprehensions

```python
X, Y, Z = 2, 3, 4
cube = [[[0] * Z for _ in range(Y)] for _ in range(X)]    # cube[x][y][z]: the outermost comprehension is the first index
assert len(cube) == X and len(cube[0]) == Y and len(cube[0][0]) == Z
cube[1][2][3] = 7
assert sum(v for plane in cube for row in plane for v in row) == 7   # no aliasing: one cell changed
```

### 2.8.2 Speed of grid access, measured

Reading every cell of a 1000 × 1000 grid (§5.5 has the method):

| Access pattern | CPython 3.14 |
|---|---|
| `g[i][j]` in a double loop | 26 ns per cell |
| `row = g[i]` once per row, then `row[j]` | 20 ns |
| flat list `g[base + j]` with `base = i * m` | 30 ns |

So hoisting the row out of the inner loop is the cheap win; flattening to 1D does not help (the extra addition costs as much as the saved index). Flattening still pays off for memory (one list instead of n) and when you encode cells as single integers for sets and queues (§4.22).

## 2.9 Cost of list operations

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

## 2.10 What a `list` is inside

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

Removing or inserting anywhere but the end shifts every later pointer by one slot. `pop(0)` on a list of n items moves n - 1 pointers, so emptying a list from the front is O(n²) in total. Measured on CPython 3.14 in this workspace: emptying a 10^4-item list with `pop(0)` took 0.12 s; a 10^5-item list took 13 s (ten times the items, a hundred times the time). The same with `deque.popleft()` took 0.0067 s (§3.5).

---

## 2.11 `tuple`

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

`namedtuple` (§3.9) gives tuples field names. A tuple holding a mutable object is itself not hashable (§2.1).

**Tuple versus list for records.** Creating a 2-tuple measured about 23 ns on CPython 3.14, a 2-element list about 35 ns; tuples also use less memory and can be dict keys. Use tuples for fixed records (coordinates, heap entries, states) and lists when you need to change the contents.

## 2.12 `range` in depth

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

---

## 2.13 Strings: creating, indexing, slicing

```python
s = "hello"
t = 'it\'s'                                      # single or double quotes; backslash escapes
assert t == "it's"
raw = r"\d+"                                     # raw string: backslashes kept (regular expressions)
assert len(raw) == 3
multi = """two
lines"""
assert "\n" in multi
assert s[0] == "h" and s[-1] == "o" and s[1:3] == "el" and s[::-1] == "olleh"
assert s[10:] == ""                              # slices never raise
try:
    s[0] = "H"
except TypeError:
    pass                                         # immutable
s2 = "H" + s[1:]                                 # make a new string instead
assert s2 == "Hello"
assert len(s) == 5 and "ell" in s and "z" not in s
assert "ab" * 3 == "ababab" and "a" + "b" == "ab"
assert "racecar" == "racecar"[::-1]              # palindrome check: s == s[::-1]
assert s != s[::-1]
assert "apple" < "banana" and "Zebra" < "apple"  # compares by character code: uppercase first
assert "app" < "apple"                           # a prefix sorts first
```

**Interning.** CPython keeps one shared copy of some strings (identifiers, short literals), so `"abc" is "abc"` may be true; strings built at run time usually are not shared. As with numbers, compare strings with `==`, never `is` (§2.2). `sys.intern(s)` forces sharing; you will not need it.

## 2.14 Building strings efficiently

[Likely] `s += c` in a loop is O(n²) in the worst case, because each step may copy the whole string. CPython sometimes extends in place when nothing else references the string, so it is often fast in practice, but you cannot rely on it. The guaranteed O(n) way is to collect pieces in a list and join once.

```python
parts = []
for i in range(5):
    parts.append(str(i))
s = "".join(parts)                               # join takes an iterable of STRINGS
assert s == "01234"
assert ",".join(["a", "b", "c"]) == "a,b,c"
assert " ".join(map(str, [1, 2, 3])) == "1 2 3"  # numbers must be converted first
try:
    "".join([1, 2])
except TypeError:
    pass
chars = list("abc")                              # edit as a list, join at the end
chars[1] = "X"
assert "".join(chars) == "aXc"
assert "".join(reversed("abc")) == "cba"
```

**Measured, per `+=` of one character, building a 10^6-character string:** CPython 3.14 about 40 ns, because it extends the string in place when nothing else refers to it. That is an optimisation, not a promise: if another name refers to the string, or on another Python implementation, every `+=` copies the whole string and the loop becomes quadratic (on PyPy 3.11 it measured 61,500 ns per step: a minute for 10^6 characters). `"".join(parts)` cost about 25 ns per piece and is always linear. Use `join`.

## 2.15 Every string method you will use

```python
s = "  Hello, World  "
assert s.strip() == "Hello, World"               # both ends; lstrip / rstrip for one end
assert "xxhixx".strip("x") == "hi"               # strip a set of characters
assert s.lower().strip() == "hello, world" and "abc".upper() == "ABC"

assert "a b  c".split() == ["a", "b", "c"]       # no argument: split on runs of whitespace, drop empties
assert "a b  c".split(" ") == ["a", "b", "", "c"]   # with " ": every single space splits, empties kept
assert " a".split(" ") == ["", "a"]
assert "a,b,,c".split(",") == ["a", "b", "", "c"]
assert "k=v=w".split("=", 1) == ["k", "v=w"]     # at most one split
assert "a\nb\n".splitlines() == ["a", "b"]
assert "".split() == [] and "".split(",") == [""]

assert "banana".find("an") == 1 and "banana".find("z") == -1      # -1 when missing
assert "banana".rfind("an") == 3
try:
    "banana".index("z")                          # index raises instead
except ValueError:
    pass
assert "banana".count("a") == 3
assert "aaaa".count("aa") == 2                   # non-overlapping matches only
assert "banana".replace("a", "o") == "bonono"
assert "banana".replace("a", "o", 1) == "bonana" # at most one replacement
assert "banana".startswith("ban") and "banana".endswith("na")
assert "banana".startswith(("x", "b"))           # a tuple of options

assert "abc".isalpha() and "123".isdigit() and "a1".isalnum() and " \t".isspace()
assert not "-5".isdigit()                        # the sign is not a digit: parse "-5" with int()
assert "A".isupper() and "a".islower()
assert "ab".zfill(4) == "00ab" and "7".rjust(3, "0") == "007" and "ab".ljust(4, ".") == "ab.."
assert "hello world".title() == "Hello World" and "aBc".swapcase() == "AbC"
```

### 2.15.1 More methods

```python
assert "key=value=x".partition("=") == ("key", "=", "value=x")      # split once, keep the separator
assert "key=value=x".rpartition("=") == ("key=value", "=", "x")
assert "no-sep".partition("=") == ("no-sep", "", "")
assert "a,b,c".rsplit(",", 1) == ["a,b", "c"]                       # split from the right, at most once
assert "test_case.py".removesuffix(".py") == "test_case"            # 3.9+
assert "prefix_x".removeprefix("prefix_") == "x"                    # 3.9+ (strip("prefix_") would strip CHARACTERS)
assert "xxabcxx".strip("x") == "abc"
assert "prefix_x".strip("prefix_") == ""                             # strip takes a SET of characters: even the final x goes
assert "Straße".casefold() == "strasse" and "Straße".lower() == "straße"   # casefold: aggressive lowercasing
assert "ab".center(6, "*") == "**ab**"
table = str.maketrans("abc", "xyz", "!")                            # map a->x, b->y, c->z, delete "!"
assert "a!b!c".translate(table) == "xyz"
assert "banana".find("an", 2) == 3 and "banana".count("a", 2) == 2  # start positions
assert "Hello".swapcase() == "hELLO"
assert ",".join(str(i) for i in range(3)) == "0,1,2"                # join accepts a generator
assert "a-b_c".replace("-", " ").replace("_", " ").split() == ["a", "b", "c"]
```

### 2.15.2 `isdigit`, `isdecimal`, `isnumeric`

```python
assert "123".isdecimal() and "123".isdigit() and "123".isnumeric()
assert "²".isdigit() and not "²".isdecimal()                         # superscript two: a digit, not a decimal
assert "½".isnumeric() and not "½".isdigit()
try:
    int("²")
except ValueError:
    pass                                                             # isdigit() said yes, int() says no
assert "-5".lstrip("-").isdecimal()                                  # signs are never digits
def is_int(tok):
    try:
        int(tok)
        return True
    except ValueError:
        return False
assert is_int("-5") and is_int("+7") and not is_int("5.0") and not is_int("")
```

For parsing tokens such as those of Evaluate Reverse Polish Notation (150), either try `int()` or test against the operator set; `isdigit()` alone rejects negative numbers.

## 2.16 Characters, codes and Unicode

```python
assert ord("a") == 97 and ord("A") == 65 and ord("0") == 48
assert chr(97) == "a" and chr(ord("a") + 2) == "c"
assert ord("d") - ord("a") == 3                  # letter to 0..25

counts = [0] * 26                                # fixed-size count array for lowercase letters
for ch in "banana":
    counts[ord(ch) - ord("a")] += 1
assert counts[0] == 3 and counts[1] == 1 and counts[13] == 2
groups = {tuple(counts): ["banana"]}             # a tuple of counts is a hashable anagram key (O(k))
assert len(next(iter(groups))) == 26             # a list of counts could not be a key

import string
assert string.ascii_lowercase == "abcdefghijklmnopqrstuvwxyz"
assert string.ascii_uppercase[0] == "A" and string.digits == "0123456789"
assert len(string.ascii_letters) == 52

assert "".join(sorted("listen")) == "".join(sorted("silent"))   # another anagram key (O(k log k))

c = "7"
assert int(c) == 7 and ord(c) - ord("0") == 7    # digit character to its value
assert str(7) == "7" and chr(ord("0") + 7) == "7"
```

### 2.16.1 Unicode in one paragraph

[Certain] A Python `str` is a sequence of Unicode code points; `len` counts code points, `ord` gives a code point's number, `chr` goes back. ASCII letters and digits are code points 0 to 127, so every trick of the form `ord(c) - ord("a")` works for them. Accented letters can be one code point or two (a base letter plus a combining mark), which changes `len`. Contest inputs are almost always ASCII.

```python
assert ord("€") == 8364 and chr(8364) == "€"
assert len("é") == 1 and len("e\u0301") == 2      # the same-looking letter, one or two code points
assert len("€".encode("utf-8")) == 3              # three bytes in UTF-8
assert "A" < "a" < "é"                            # comparison is by code point
```

## 2.17 Formatting

```python
x, n, name = 3.14159, 42, "ann"
assert f"{name} has {n}" == "ann has 42"
assert f"{x:.2f}" == "3.14"                      # 2 decimal places
assert f"{n:5d}" == "   42" and f"{n:<5d}|" == "42   |" and f"{n:05d}" == "00042"
assert f"{n:b}" == "101010" and f"{n:08b}" == "00101010"   # binary, zero-padded to 8
assert f"{255:x}" == "ff" and f"{255:X}" == "FF" and f"{8:o}" == "10"
assert f"{1234567:,}" == "1,234,567"
assert f"{n=}" == "n=42"                         # 3.8+: name and value, for debugging
assert f"{name!r}" == "'ann'"                    # repr: shows the quotes
assert format(5, "b") == "101" and format(5, "04b") == "0101"
assert "{} and {}".format(1, 2) == "1 and 2"
assert str(1.0) == "1.0" and str(None) == "None" and str([1, 2]) == "[1, 2]"
```

### 2.17.1 The format-spec mini-language

`f"{value:[fill][align][sign][width][,|_][.precision][type]}"`

```python
x, n, w = 3.14159, 42, 8
assert f"{n:>6}" == "    42" and f"{n:<6}|" == "42    |" and f"{n:^6}" == "  42  "   # align right, left, centre
assert f"{n:*^8}" == "***42***"                   # fill character before the alignment
assert f"{n:+d}" == "+42" and f"{-n:+d}" == "-42" # always show the sign
assert f"{n:{w}d}" == "      42"                  # width taken from a variable (nested braces)
assert f"{x:.3f}" == "3.142" and f"{x:.2e}" == "3.14e+00" and f"{0.5:.0%}" == "50%"
assert f"{1234567:_}" == "1_234_567" and f"{255:#x}" == "0xff" and f"{5:#b}" == "0b101"
assert f"{1e-7:g}" == "1e-07" and f"{2.0:g}" == "2"
assert f"{'abc':.2}" == "ab"                      # precision on a string truncates it
assert "{0}-{1}-{0}".format("a", "b") == "a-b-a"
```

Printed float answers usually want a fixed number of decimals: `f"{ans:.9f}"`, or `print(ans)` when the judge accepts any precision within tolerance (`repr` of a float prints the shortest string that round-trips).

## 2.18 Strings and numbers

```python
assert str(-123)[::-1] == "321-"                 # reverse digits: handle the sign yourself
n = -123
r = int(str(abs(n))[::-1]) * (1 if n >= 0 else -1)
assert r == -321
assert int("0012") == 12 and str(int("0012")) == "12"   # leading zeros vanish
assert bin(10) == "0b1010" and bin(10)[2:] == "1010" and int("1010", 2) == 10
a, b = "11", "1"                                 # Add Binary (67): Python can just convert
assert bin(int(a, 2) + int(b, 2))[2:] == "100"
```

## 2.19 `bytes` and `bytearray`

Fast bulk input reads raw bytes (`sys.stdin.buffer`, §5.3), so you may meet `bytes`: an immutable sequence of integers 0 to 255, written `b"..."`.

```python
b = b"12 -3\n"
assert b[0] == 49 and b[0:2] == b"12"            # indexing gives an int; slicing gives bytes
assert b.split() == [b"12", b"-3"]                # split works the same way
assert [int(t) for t in b.split()] == [12, -3]    # int() accepts bytes directly
assert b.decode() == "12 -3\n" and "é".encode() == b"\xc3\xa9"
assert (b"a" == "a") is False                     # bytes never equal str
row = b"#.#"
assert [c == ord("#") for c in row] == [True, False, True]   # compare with ord(), or decode first
assert row.decode() == "#.#" and list(row.decode()) == ["#", ".", "#"]
mutable = bytearray(b"abc")
mutable[0] = ord("z")
assert mutable == b"zbc"
```

## 2.20 Regular expressions (`re`)

Regular expressions are rarely the intended tool in algorithm problems, but they make input parsing and validation short.

```python
import re

s = "x=-12, y=7; z=300"
assert re.findall(r"-?\d+", s) == ["-12", "7", "300"]          # every integer in a string
assert list(map(int, re.findall(r"-?\d+", s))) == [-12, 7, 300]
assert re.split(r"[,;]\s*", s) == ["x=-12", "y=7", "z=300"]      # split on several separators
assert re.sub(r"\d", "#", "a1b22") == "a#b##"
m = re.match(r"(\w+)=(-?\d+)", s)                               # match: only at the start
assert m and m.group(1) == "x" and m.group(2) == "-12" and m.groups() == ("x", "-12")
assert re.search(r"y=(\d+)", s).group(1) == "7"                 # search: anywhere
assert re.fullmatch(r"[+-]?\d+", "-42") and not re.fullmatch(r"[+-]?\d+", "4 2")   # the whole string
assert [m.start() for m in re.finditer("ana", "banana")] == [1]  # non-overlapping, like str.count
assert [m.start() for m in re.finditer("(?=ana)", "banana")] == [1, 3]   # a lookahead finds overlapping ones
word = re.compile(r"[a-z]+", re.IGNORECASE)                     # compile once, reuse
assert word.findall("Hi there, 42 times") == ["Hi", "there", "times"]
assert re.match(r"a.*?b", "a1b2b").group() == "a1b" and re.match(r"a.*b", "a1b2b").group() == "a1b2b"   # lazy vs greedy
```

The pieces: `\d` digit, `\w` letter/digit/underscore, `\s` whitespace, `.` any character but newline, `[...]` a set, `[^...]` not in the set, `*` `+` `?` repeat (add `?` for lazy), `{m,n}` counts, `^` `$` anchors, `( )` a group, `|` alternatives, `(?=...)` lookahead. Always write patterns as raw strings (`r"..."`) so backslashes reach `re` untouched. [Certain] Some patterns with nested repetition can take exponential time on unlucky input; never use a regex where a linear scan is the intended solution.

## 2.21 Cost of string operations

| Operation | Cost |
|---|---|
| `s[i]`, `len(s)` | O(1) |
| `s[i:j]` | O(j - i), a copy |
| `s + t` | O(len(s) + len(t)), a new string |
| `"".join(parts)` | O(total length) |
| `s == t` | O(min length) in the worst case |
| `t in s`, `s.find(t)`, `s.count(t)`, `s.replace(...)` | [Likely] close to O(len(s)) on typical inputs; worst cases exist, so for string-matching problems (Day 37) do not lean on `in` to make your solution linear |
| `s.split()`, `s.strip()`, `s.lower()` | O(len(s)) |
| `hash(s)` | O(len(s)) the first time, then cached [Certain for CPython] |
| `sorted(s)` | O(k log k) |

**Traps (string methods)**
- `s.split(" ")` keeps empty strings between double spaces; `s.split()` does not.
- `"-5".isdigit()` is False.
- `s.count("aa")` does not count overlaps.
- `sorted(s)` returns a list.
- `"".join` needs strings: map numbers through `str` first.
- Strings are compared by character code, so `"Z" < "a"` and `"10" < "9"`.

```python
assert "10" < "9"                                # string comparison, not numeric
assert sorted(["10", "9", "100"]) == ["10", "100", "9"]
assert sorted(["10", "9", "100"], key=int) == ["9", "10", "100"]
```

**Traps (strings)**
- `s += c` in a loop: linear only thanks to an optimisation you cannot rely on; use `join` (§2.14).
- `strip("abc")` removes a set of characters, not a prefix: use `removeprefix` (§2.15.1).
- `isdigit()` accepts superscripts and rejects signs (§2.15.2).
- Indexing `bytes` gives integers (§2.19).
- `re.match` only matches at the start; `re.fullmatch` checks the whole string (§2.20).

---

## 2.22 Sorting in depth

> **Before you read.** How do you sort words by frequency descending, then alphabetically ascending, in one call? Why can't you just write `reverse=True`? Why is sorting tuples slower than sorting ints?

### 2.22.1 `sort` versus `sorted`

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

### 2.22.2 Keys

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

### 2.22.3 Stability and `reverse=True`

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

### 2.22.4 Custom comparators with `cmp_to_key`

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

**Traps (sorting)**
- `a = a.sort()` makes `a` None.
- `sorted(s)` of a string is a list, not a string.
- Sorting a list that contains `None` and numbers raises `TypeError`.
- Sorting inside a loop is O(n² log n). Sort once, or keep a heap or sorted container.
- Negating a key works for numbers only. For strings, use two stable passes or `cmp_to_key`.

### 2.22.5 Sorting by a custom alphabet

```python
order = "hlabcdefgijkmnopqrstuvwxyz"                 # Verifying an Alien Dictionary (953) style
rank = {c: i for i, c in enumerate(order)}
words = ["hello", "leetcode", "hell"]
assert sorted(words, key=lambda w: [rank[c] for c in w]) == ["hell", "hello", "leetcode"]
# A list (or tuple) key compares element by element, and a prefix sorts first: exactly dictionary order.
```

### 2.22.6 What `sort` does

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

### 2.22.7 Speed of sorting, measured

Sorting 10^6 random items on CPython 3.14:

| What is sorted | Time |
|---|---|
| ints | 0.28 s |
| pairs (tuples) | 1.12 s |
| pairs with `key=lambda p: p[1]` | 0.69 s |
| pairs with `key=itemgetter(1)` | 0.62 s |

Tuples are expensive to compare (each comparison looks inside both tuples), so sorting by a single key field is faster than sorting whole tuples, and `itemgetter` is a little faster than the equivalent `lambda`. All of these are far below a second for the input sizes interviews use; the point is to sort once, not inside a loop.

**Traps (lists, tuples, sorting)**
- `pop(0)` and `insert(0, x)` in a loop: O(n²) (§2.10).
- Reversing a sub-range with a negative-step slice when the range starts at 0 (§2.5.3).
- `a = a.sort()`; `sorted(s)` of a string returns a list (§2.22.1).
- `reverse=True` keeps ties in original order; sorting then reversing does not (§2.22.3).

---

## 2.23 Memory: what things weigh, and memory limits

> **Before you read.** LeetCode reports your solution's memory, and limits are typically a few hundred MB. Can you hold a list of 10^7 distinct integers? A 5000 × 5000 grid of zeros? 10^6 tuples?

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

[Certain for CPython 3.14 here] Rules for memory-tight problems:
- Small ints from -5 to 256 are shared, so a big grid of small counts or booleans costs only its pointers. Values that are all different (indices, prefix sums) cost an object each.
- Prefer flat lists and parallel lists of numbers over lists of tuples or small objects; 10^6 tuples cost two and a half times 10^6 ints.
- `array` (typecodes `"b"`, `"i"`, `"q"`, `"d"`) and `bytearray` store raw machine values: 1 to 8 bytes per element (§2.24).
- Keep only two DP rows instead of the full table when each row depends only on the previous one (§4.33).
- `del` a large structure (or let its name be rebound) as soon as you are done; CPython frees it immediately (§1.16.1).

**Traps (references, copies, memory)**
- `[[0] * m] * n` and `[[]] * n` share one inner list (§2.4.1).
- `res.append(path)` instead of `res.append(path[:])` (§2.4.3).
- `list.copy()`, `dict(d)` and `a[:]` are shallow (§2.4.2).
- Lists, dicts and sets cannot be keys; freeze them into tuples or frozensets (§3.4.2).
- Set iteration order is not stable across runs for strings (§3.4.3).
- Mutating a container while iterating over it (§2.4.6).

---

## 2.24 `array` and `bytearray`: compact numeric storage

When memory is tight (§2.23) or you need a large boolean table, store raw machine values instead of pointers to objects.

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

