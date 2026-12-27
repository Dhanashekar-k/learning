# Python fluency, Part 7: heaps, binary search, sorted containers

## 7.1 What a binary heap is, as a Python list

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

## 7.2 `heapq`

> **Before you read.** `heapq` gives a min-heap. How do you get the largest element repeatedly? What goes wrong with `heappush(h, (dist, node))` when two distances are equal and `node` is a `ListNode`?

### 7.2.1 The calls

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

### 7.2.2 Max-heaps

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

### 7.2.3 What can go in a heap, and tie-breaking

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

### 7.2.4 What a heap cannot do

- No search: `x in h` is O(n).
- No delete of an arbitrary item and no "decrease key". Changing an item's priority in place breaks the heap order. Days 18 and 25 teach what to do instead.
- No sorted iteration: `for x in h` visits heap order, not sorted order. Pop repeatedly, or `sorted(h)`.
- If you mutate an item that is inside the heap (for example a list `[priority, x]`), call `heapify` again or the heap is silently wrong.

A class with `__lt__` can go straight into a heap (§10.7).

**Measured cost:** a push followed later by a pop cost about 1.5 µs per item for 10^6 items on CPython 3.14 (0.46 µs on PyPy). That is about 50 times a list append: use a heap when you need repeated minimums, not as a general container.

## 7.3 `bisect`: binary search on a sorted list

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

## 7.4 `sortedcontainers`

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

**Where it exists.** LeetCode provides it (its environment page names `sortedcontainers` for ordered-map needs). AtCoder added it in its 2023 language update [Likely; check the current list]. Codeforces does not install it [Likely: competitors there ask for it and paste their own implementation instead]. When it is missing, paste the class in §7.5.

## 7.5 A `SortedList` to paste where the library is missing

This is a sorted multiset kept as a list of short sorted lists ("buckets"), each at most `2 * LOAD` long. Finding the right bucket is a binary search over the bucket maxima; inserting into a bucket is `insort` on a short list (fast, because the shifting happens in C); a bucket that grows too long is split in two. It is a library replacement, not an algorithm of the plan, so it is shown in full. Learn its interface, not its insides.

```python
from bisect import bisect_left, bisect_right, insort

class SortedList:
    """Sorted multiset. add/remove/contains: O(log n + LOAD); index and rank: O(n / LOAD + log n)."""
    LOAD = 500

    def __init__(self, iterable=()):
        a = sorted(iterable)
        self._b = [a[i:i + self.LOAD] for i in range(0, len(a), self.LOAD)]   # the buckets
        self._max = [b[-1] for b in self._b]                                    # last value of each bucket
        self._n = len(a)

    def __len__(self):
        return self._n

    def _bucket(self, x):                        # the first bucket whose maximum is >= x (or the last bucket)
        i = bisect_left(self._max, x)
        return i if i < len(self._b) else len(self._b) - 1

    def add(self, x):
        if not self._b:
            self._b, self._max, self._n = [[x]], [x], 1
            return
        i = self._bucket(x)
        b = self._b[i]
        insort(b, x)
        self._max[i] = b[-1]
        self._n += 1
        if len(b) > 2 * self.LOAD:               # split a bucket that grew too long
            half = len(b) // 2
            self._b[i:i + 1] = [b[:half], b[half:]]
            self._max[i:i + 1] = [b[half - 1], b[-1]]

    def discard(self, x):
        """Remove one copy of x; return whether it was present."""
        if not self._b:
            return False
        i = self._bucket(x)
        b = self._b[i]
        j = bisect_left(b, x)
        if j == len(b) or b[j] != x:
            return False
        b.pop(j)
        self._n -= 1
        if b:
            self._max[i] = b[-1]
        else:                                    # drop an empty bucket
            del self._b[i], self._max[i]
        return True

    def remove(self, x):
        if not self.discard(x):
            raise ValueError(f"{x!r} not in SortedList")

    def __contains__(self, x):
        if not self._b:
            return False
        b = self._b[self._bucket(x)]
        j = bisect_left(b, x)
        return j < len(b) and b[j] == x

    def __getitem__(self, k):                    # k-th smallest, negative k allowed
        if k < 0:
            k += self._n
        if not 0 <= k < self._n:
            raise IndexError("SortedList index out of range")
        for b in self._b:
            if k < len(b):
                return b[k]
            k -= len(b)

    def pop(self, k=-1):
        x = self[k]
        self.remove(x)
        return x

    def bisect_left(self, x):                    # number of elements < x
        i = bisect_left(self._max, x)
        return sum(len(b) for b in self._b[:i]) + (bisect_left(self._b[i], x) if i < len(self._b) else 0)

    def bisect_right(self, x):                   # number of elements <= x
        i = bisect_right(self._max, x)
        return sum(len(b) for b in self._b[:i]) + (bisect_right(self._b[i], x) if i < len(self._b) else 0)

    def __iter__(self):
        for b in self._b:
            yield from b

    def __repr__(self):
        return f"SortedList({list(self)})"


import random
from sortedcontainers import SortedList as Reference      # check it against the real library
random.seed(7)
mine, ref = SortedList(), Reference()
for step in range(20000):
    op, x = random.random(), random.randrange(300)
    if op < 0.5:
        mine.add(x); ref.add(x)
    elif op < 0.8:
        assert mine.discard(x) == (x in ref)
        ref.discard(x)
    else:
        assert (x in mine) == (x in ref)
        assert mine.bisect_left(x) == ref.bisect_left(x) and mine.bisect_right(x) == ref.bisect_right(x)
        if len(ref):
            k = random.randrange(-len(ref), len(ref))
            assert mine[k] == ref[k]
    assert len(mine) == len(ref)
assert list(mine) == list(ref)
s = SortedList([5, 1, 3])
s.add(4)
assert list(s) == [1, 3, 4, 5] and s[0] == 1 and s[-1] == 5 and s.pop(0) == 1 and 4 in s
```

Measured with 2 × 10^5 random additions, 2 × 10^5 index lookups and 2 × 10^5 removals: 1.56 s on CPython 3.14 (the real `sortedcontainers` took 0.66 s), 0.52 s on PyPy 3.11. [Certain] With `LOAD = 500` and n up to 2 × 10^5, there are at most a few hundred buckets, so the linear parts (`__getitem__`, the `sum` in `bisect_left`) touch a few hundred lengths: fast enough for contest limits, though slower than the real library for heavy indexing. To make indexing O(log n) you would maintain bucket sizes in a Fenwick tree (Day 41), which is what serious contest libraries do.

**Traps (Part 7)**
- `h[1]` is not the second smallest; only `h[0]` has meaning (§7.2.1).
- Ties between objects without `<` crash a heap; add a counter (§7.2.3).
- `bisect` on an unsorted list returns garbage silently (§7.3).
- `bisect(..., key=f)` applies `f` to the elements, not to `x` (§7.3).
- `sortedcontainers` exists on LeetCode, not on every judge (§7.4).
