# Chat 1 — Python for Algorithms

**Date:** 2026-08-29 · **Status:** taught, quiz pending
**Purpose:** Tuesday Sep 1 re-read. Everything here is verified by running it on CPython 3.11.

---

## 1. Constraints → target complexity (do this in the first 60 seconds of every problem)

Budget **~10⁷ elementary Python operations** for a LeetCode-scale time limit.

| n up to | Allowed | Pattern that fits |
|---|---|---|
| 10–12 | O(n!) | permutations, TSP brute force |
| 20–25 | O(2ⁿ) | subsets, bitmask DP |
| 100–500 | O(n³) | Floyd–Warshall, triple loop |
| 2 000–5 000 | O(n²) | 2D DP, all-pairs scan |
| 10⁵–10⁶ | O(n log n) | sort, heap, binary search, sweep |
| 10⁶–10⁷ | O(n) | hashmap, two pointers, prefix sum |
| 10⁹+ | O(log n) / O(1) | binary search on the answer, math |

Two more reads:
- **Values up to 10⁹ but n small** → the answer space, not the array, is what you binary-search.
- **"Return the k-th / top k"** → heap of size k, O(n log k).

Say the target out loud in the room: *"n is 10⁵, so I need n log n or better — that rules out the O(n²) pair scan."*

---

## 2. Cost table (measured, n = 40 000)

| Operation | Cost | Measured |
|---|---|---|
| `list.pop(0)` / `list.insert(0,x)` | **O(n)** | 122 ms |
| `deque.popleft()` / `appendleft()` | O(1) | 1.8 ms — **67×** |
| `x in list` | **O(n)** | 396 ms / 2000 lookups |
| `x in set` / `in dict` | O(1) avg | 0.1 ms — **3233×** |
| `s += c` in a loop | **O(n²)** | 43 ms |
| `"".join(parts)` | O(n) | 2.3 ms — **19×** |
| `a[i:j]` slice | **O(j−i) copy** | — |
| `list.append` / `pop()` | O(1) amortized | — |
| `deque[i]` random access | **O(n)** | use a list if you index |
| `heappush` / `heappop` | O(log n) | — |
| `heapify(a)` | **O(n)**, not O(n log n) | — |
| `bisect_left/right` | O(log n) | — |
| `insort` | **O(n)** — the insert dominates | — |
| `sorted(a)` | O(n log n), Timsort, **stable** | — |
| `Counter(s)`, `sum`, `min`, `max` | O(n) | — |
| `set` ∪ ∩ − | O(len of smaller/both) | — |

**The four that actually lose rounds:** `list.pop(0)` in a BFS loop, `x in list` inside a loop, `s += c` in a loop, and `helper(s[1:])` in recursion.

---

## 3. Stdlib — the imports to type before you think

```python
from collections import deque, defaultdict, Counter
import heapq, bisect, math
from functools import lru_cache
```

### heapq — min-heap only
```python
h = []
heapq.heappush(h, (dist, node))     # tuples compare lexicographically
d, u = heapq.heappop(h)
heapq.heapify(arr)                  # O(n), in place
heapq.heappushpop(h, x)             # push then pop, one sift
heapq.nlargest(k, counter.items(), key=lambda kv: kv[1])
```
- **Max-heap:** negate. `heappush(h, -v)`, then `-heappop(h)`. For tuples negate the key only: `(-count, item)`.
- **Top-k in O(n log k):** min-heap of size k; push, then `if len(h) > k: heappop(h)`. Root = k-th largest.
- **TRAP:** on a tie, Python compares the *next* tuple element. If that's a `ListNode`/custom object → `TypeError: '<' not supported`. Fix: insert a monotonic counter — `(priority, next(counter), obj)`. This is the classic LC 23 bug.

### deque
```python
q = deque([start]); q.append(x); q.popleft()      # BFS
dq = deque(maxlen=k)                              # fixed window
```
Never use a list as a queue. `deque` indexing is O(n) — don't random-access it.

### defaultdict / Counter
```python
adj = defaultdict(list); adj[u].append(v)         # adjacency list
cnt = defaultdict(int); cnt[c] += 1
c = Counter(s); c.most_common(k)
Counter(s) == Counter(t)                          # anagram in one line
```
- **TRAP:** reading `d[k]` on a `defaultdict` **creates** the key. Test membership with `k in d`, never `if d[k]`.
- `Counter` returns `0` for a missing key instead of raising. `c1 - c2` drops non-positive counts and is **not** symmetric.

### bisect (array must be sorted)
```python
bisect.bisect_left(a, x)    # first i with a[i] >= x   == count of elements < x
bisect.bisect_right(a, x)   # first i with a[i] >  x
bisect.bisect_right(a,x) - bisect.bisect_left(a,x)     # count of x
```
`left` = lower bound, `right` = upper bound. When unsure, write `a = [1,2,2,2,5]` in the margin: `bisect_left(a,2)=1`, `bisect_right(a,2)=4`.

### itertools / functools / math
```python
from itertools import accumulate, permutations, combinations, product
list(accumulate(a))                 # prefix sums
list(accumulate(a, initial=0))      # length n+1 — the version you want for range sums
product(range(3), repeat=2)         # nested loops, flattened

@lru_cache(maxsize=None)            # memoize; args must be HASHABLE (tuple, not list)
def dp(i, j): ...
dp.cache_clear()                    # between test cases

math.inf, math.gcd(a,b), math.isqrt(n)   # isqrt is exact; int(n**0.5) can be off by one
-(-a // b)                          # ceiling division without floats
```

### sys
```python
import sys
sys.setrecursionlimit(10**6)        # default is 1000 → usable depth ~998
```
A DFS on a 10⁵-node path blows the default limit. Raise it, or go iterative with an explicit stack.

---

## 4. Language traps that produce wrong answers

1. **Aliasing.** `[[0]*3]*3` makes three references to **one** row — writing `g[0][0]` writes all rows. Always `[[0]*m for _ in range(n)]`.
2. **Slicing copies.** `a[i:j]` is O(j−i). `helper(s[1:])` turns O(n) recursion into O(n²). Pass indices instead.
3. **Strings are immutable.** Build with a list + `"".join`.
4. **`//` floors toward −∞.** `-7 // 2 == -4`, not `-3`. `-7 % 2 == 1` (sign follows the divisor). `int(-7/2) == -3` truncates toward zero. `divmod(-7,2) == (-4, 1)`.
5. **Sort is stable, and `reverse=True` preserves that.** `sorted(a, key=k, reverse=True)` ≠ `sorted(a, key=k)[::-1]` — the second reverses tied elements too. On `[('b',2),('a',1),('c',2),('d',1)]` keyed on `[1]`: `reverse=True` → `b,c,a,d`; `[::-1]` → `c,b,d,a`.
6. **Mutable default argument** is created once and shared across calls. Use `def f(x, acc=None): acc = acc or []`.
7. **`is` vs `==`.** `is` is identity. Use `==` for values, `is None` for None.
8. **Closures need `nonlocal`** to rebind an outer variable from a nested DFS. `res = [0]` and `res[0] += 1` also works and is faster to type.
9. **Truthiness.** `if not node` is fine for tree nodes but silently catches `0` for values. Use `is None` when 0 is legal.
10. **Iteration order.** Dicts preserve insertion order (3.7+). **Sets do not** — never rely on set order for output.
11. **No integer overflow** — Python ints are unbounded. So problems that ask you to *detect* 32-bit overflow (LC 7) need an explicit `if x > 2**31 - 1` check.
12. **Tuples are hashable, lists are not.** Grid `visited` sets hold `(r, c)` tuples.

---

## 5. Idioms to have in the fingers

```python
DIRS = ((0,1),(1,0),(0,-1),(-1,0))
if 0 <= r < R and 0 <= c < C: ...                  # chained comparison
a, b = b, a                                        # swap
for i, x in enumerate(a, start=1): ...
for x, y in zip(a, b): ...
best = float('inf')                                # or math.inf
r, c = divmod(idx, cols)                           # flat index → grid
list(zip(*matrix))                                 # transpose
[list(r) for r in zip(*matrix[::-1])]              # rotate 90° clockwise
```

---

## 6. The four walked problems (Python focus, not algorithm focus)

| # | Brute force | Bottleneck | Optimal | Python point |
|---|---|---|---|---|
| **1 Two Sum** | O(n²) all pairs | the inner scan for the complement | dict `value → index`, one pass, O(n) | check complement **before** inserting `nums[i]` — that's what makes `[3,3]` work |
| **217 Contains Duplicate** | O(n²) pairs | same rescan | `set` seen, early return, O(n) | `len(set(nums)) != len(nums)` is correct but reads the whole array; the loop exits early |
| **242 Valid Anagram** | sort both, O(n log n) | the sort | `Counter(s) == Counter(t)`, O(n) | length check first; ask about Unicode |
| **268 Missing Number** | set of nums, O(n) space | the extra set | Gauss `n*(n+1)//2 - sum(nums)`, O(1) space; or XOR | use `//` not `/` — `/` returns a float and loses exactness at large n |

---

## 7. Exit test (from `crash-course-plan.md`)

1. From memory, write a max-heap of `(count, item)` pairs using `heapq`.
2. Say why `list.pop(0)` in a BFS loop is a bug.
3. State a target complexity from constraints alone.

**Post-chat drill:** close this and re-implement Two Sum and a size-k top-k heap from a blank editor, timed, no notes.
