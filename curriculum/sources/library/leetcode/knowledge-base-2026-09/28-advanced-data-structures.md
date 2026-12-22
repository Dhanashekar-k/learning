# 28 — Advanced Data Structures: Fenwick, Segment Trees, Sparse Tables & Friends

> This file exists because of one sentence in file **07**: *"if updates and queries are
> interleaved and both must be sublinear, you are out of prefix-sum territory."* Everything
> here is what lives on the other side of that line.
>
> There is one organising question, and it has three parts:
>
> 1. **What changes?** Nothing, one cell, or a whole range.
> 2. **What is asked?** One cell, a prefix, or an arbitrary range.
> 3. **What algebra does the operator have?** A group (invertible — sum, XOR), a monoid
>    (associative only — matrix product, "min and the count of mins"), or an *idempotent*
>    monoid (`x ⊕ x = x` — min, max, gcd, AND, OR).
>
> Those three answers pick the structure, deterministically. The whole of Part 0 is deriving
> that table; the rest of the file is the four structures it points at. If you only read one
> section, read Part 0 — the recognition is the transferable skill, and the implementations
> are the part you can look up.
>
> **A blunt warning before you invest.** In an SDE interview, a segment tree is almost always
> the *wrong* answer — see Part 7. These are competitive-programming tools plus a handful of
> LeetCode Hards. Learn them for the ~15 problems where nothing else works, and for the
> recognition value of being able to say "this is a Fenwick tree, but here's the O(n log n)
> sort-based solution that's simpler." Do not learn them instead of sliding windows.

---

## Recognition card

**Structure in one line.** Four ways to cut an array into precomputed blocks so that a range
question touches O(log n) blocks instead of O(n) elements: **Fenwick** (blocks sized by the
lowest set bit — cheapest, invertible operators only), **segment tree** (a binary tree of
blocks — any associative merge, plus deferred range updates), **sparse table** (overlapping
power-of-two blocks — static and idempotent only, but O(1) queries), and **DSU** (blocks that
only ever *merge*, never split).

**The invariant, one per structure:**

```
Fenwick     t[j] = a[j-lowbit(j)] ⊕ … ⊕ a[j-1]     (1-indexed j; lowbit(j) = j & -j)
            ⇒ every prefix [0, k) is an EXACT DISJOINT union of ≤ popcount(k) nodes.

Segment tree  t[x] = merge(t[2x], t[2x+1]) holds for every node x, ASSUMING every lazy
            tag strictly above x has been pushed down. lz[x] is applied to t[x] and
            not yet to x's children.

Sparse table  st[j][i] = a[i] ⊕ … ⊕ a[i + 2^j - 1].
            ⇒ any range is the union of TWO OVERLAPPING blocks; legal only because
              x ⊕ x = x makes the double-counted middle harmless.

DSU         p[x] chases to the representative of x's class; the classes are exactly the
            connected components of the unions performed so far. Merging never splits.
```

**Signals in the problem statement**
- "**update** … then **query** … then update again" — interleaved mutation is the whole tell
- "`nums[i] = val`" as a *method* on a class, alongside `sumRange(l, r)` — LC 307's shape
- "count of smaller / greater elements to the right", "number of inversions", "reverse pairs"
- "count subarrays / pairs whose sum lies in `[lower, upper]`"
- "add `v` to every element in `[l, r]`" **and** "query the sum of `[l, r]`", interleaved
- "range minimum query", "RMQ", "the array does not change" + `q ≤ 10^6` (sparse table)
- coordinates up to `10^9` with only `10^5` of them mentioned (→ coordinate compression)
- "intervals are added and the covered length/count is queried after each" (LC 715, 2276)
- "are `x` and `y` in the same group **so far**" — DSU, and the "so far" is the tell
- `n, q ≤ 2·10^5` and an O(nq) brute force — the shape of a problem that wants O((n+q) log n)

**Anti-signals — looks like this file, is not**

| Looks like | Actually |
|---|---|
| "range sum, array never changes" | prefix sums, O(1) per query, 3 lines → file **07**. A Fenwick here is over-engineering. |
| "all the range updates come first, then all the queries" | difference array + one sweep, O(n + q) → file **07** |
| "maximum in every window of size k" | monotonic deque, O(n) total → file **11**. A sparse table is O(n log n) build and pointless here. |
| "next greater element", "largest rectangle in histogram" | monotonic stack → file **11** |
| "k-th largest in a stream" | a size-k heap, O(log k) → file **09** |
| "median of a data stream" | two heaps → file **09**. A BIT works but is strictly worse. |
| "merge overlapping intervals" (one batch) | sort + linear sweep → file **14** |
| "is the graph connected after all edges" | one DFS/BFS. DSU pays off when edges *arrive* and you query in between → file **20** |
| "shortest path with weights" | Dijkstra → file **21** |
| "count distinct values in `[l, r]`", many queries | Mo's algorithm or offline-BIT-on-last-occurrence; a plain segment tree over values does **not** decompose distinct-count |
| "LRU / LFU cache" | dict + doubly-linked list → file **32** |
| "range XOR with updates" | this file, but a Fenwick suffices — XOR is its own inverse, so no segment tree needed |

**Cost table**

| Operation | Cost | Reason |
|---|---|---|
| Fenwick point update | O(log n) | the loop `j += j & -j` strictly increases `j` and at least doubles `lowbit(j)`, so ≤ log₂n iterations |
| Fenwick prefix query | O(log n) | `k -= k & -k` clears one set bit per step; ≤ popcount(k) ≤ log₂n + 1 steps |
| Fenwick build from an array | **O(n)** | one addition per node, pushing `t[i]` into its parent `i + lowbit(i)` — measured ~8× faster than n × `add` (§0.4) |
| Fenwick find-k-th (descent) | O(log n) | one bit of the answer per iteration, high to low; no nested query |
| Fenwick 2-D update / query | O(log R · log C) | the outer loop runs log R times, each doing a log C inner walk |
| Segment tree build | O(n) | 2n−1 nodes, one merge each |
| Segment tree point update | O(log n) | one root-to-leaf path, one merge per level |
| Segment tree range query | O(log n) | the canonical cover of any range has ≤ 2 nodes per level |
| Segment tree lazy range update | O(log n) | same cover; each covered node gets an O(1) tag instead of a recursive descent |
| Segment tree descent (first index with prefix ≥ x) | O(log n) | one node per level going down, vs O(log²n) for binary-search-over-queries |
| Merge-sort tree build / query | O(n log n) / O(log²n) | n log n total list length; one `bisect` per cover node |
| Sparse table build | O(n log n) time, O(n log n) space | log n levels × n entries, one merge each |
| Sparse table query | **O(1)** | exactly two array reads and one merge — but only if `⊕` is idempotent |
| Dynamic (implicit) segment tree op | O(log C) | C = coordinate range; nodes are created lazily, ≤ O(q log C) of them |
| DSU `find` with union-by-size only | O(log n) worst case | a node's depth grows only when its component merges into a ≥-as-large one, doubling the size |
| DSU `find` with both heuristics | O(α(n)) amortised | α is the inverse Ackermann function; ≤ 4 for every n that fits in memory |
| DSU with rollback, `find` | O(log n), **no** compression | path compression is not O(1)-undoable, so the depth bound is all you get |
| Small-to-large merging | O(n log n) total | each element moves only into a set at least twice as large, so it moves ≤ log₂n times |
| `bisect.insort` into a list | O(n) memmove, C speed | the memmove is C, so it beats a Python Fenwick below n ≈ 10⁴; measured 3.6 s at n = 2·10⁵ (Part 6) |

**Template skeleton** — the Fenwick, because it is the one worth being able to type from memory:

```python
class BIT:                                   # 0-indexed API, 1-indexed internals
    __slots__ = ('n', 't')
    def __init__(self, n):
        self.n = n
        self.t = [0] * (n + 1)               # t[0] is unused; index 0 has no lowbit
    def add(self, i, v):                     # a[i] += v
        i += 1                               # the ONE shift: 0-indexed -> 1-indexed
        while i <= self.n:
            self.t[i] += v
            i += i & -i                      # jump to the node that also covers i
    def pre(self, k):                        # sum of a[0 .. k-1]  (k elements)
        s = 0
        while k > 0:
            s += self.t[k]
            k -= k & -k                      # peel the block ending at k
        return s
    def range_sum(self, l, r):               # inclusive
        return self.pre(r + 1) - self.pre(l)

b = BIT(5)
for i, v in enumerate([3, 1, 4, 1, 5]):
    b.add(i, v)
assert b.range_sum(1, 3) == 1 + 4 + 1
b.add(2, 10)
assert b.range_sum(1, 3) == 1 + 14 + 1
```

---

## Trick index

The inventory of *moves*. Scan this when stuck; each line is meant to fire on its cue.

1. **Ask the three questions — what mutates, what is queried, what algebra** — reach for it
   *before* choosing any structure. Part 0's table then picks for you, and the answer is
   usually "not a segment tree".
2. **`i & -i` isolates the lowest set bit** — reach for it whenever you want the size of the
   block a Fenwick node covers. `i & -i` works because `-i` is `~i + 1`, which flips every bit
   above the lowest 1 and leaves that 1 alone.
3. **`k -= k & -k` walks a prefix down to zero through disjoint blocks** — reach for it for
   any Fenwick *query*. It clears one set bit per step, so it is the binary decomposition of
   `k` made into a loop.
4. **`i += i & -i` walks a position up through every block that contains it** — reach for it
   for any Fenwick *update*. It is the exact dual of trick 3.
5. **Shift 0-indexed to 1-indexed at the door (`i += 1`)** — reach for it always: `0 & -0 == 0`,
   so an unshifted index makes `add` loop forever.
6. **Build a Fenwick in O(n) by pushing each node into its parent** (`t[i + lowbit(i)] += t[i]`)
   — reach for it when the tree is built from a given array rather than from an empty state.
7. **Fenwick over the *value* axis, not the index axis** — reach for it whenever the question
   counts pairs by comparison ("how many smaller to the right"). The array index becomes time;
   the array *content* becomes the Fenwick's coordinate.
8. **Sweep right-to-left and query-before-insert** — reach for it for "to the right of me"
   counting; the invariant "the BIT holds exactly the elements strictly to my right" is what
   makes the count correct.
9. **Sweep left-to-right and query-before-insert** — same trick mirrored, for "to the left of
   me" / inversion counting.
10. **Put both `x` and `f(x)` into one compressed universe** — reach for it when the predicate
    compares transformed values (LC 493's `nums[i] > 2·nums[j]`), so both live on the same axis.
11. **Range update + point query = a Fenwick over the difference array** — reach for it when
    updates are ranges but reads are single cells: `add(l, v); add(r+1, -v)`, and a point read
    is a prefix sum.
12. **Range update + range query = two Fenwicks** — reach for it when both are ranges *and*
    the update is "add a constant". The algebra: `prefix(k) = k·B1.pre(k) − B2.pre(k)`.
13. **Fenwick descent (`bit_search`) for the k-th element** — reach for it for "k-th smallest",
    "median with updates", "find the first prefix ≥ x". It replaces an O(log²n)
    binary-search-over-prefix-queries with a single O(log n) walk.
14. **2-D Fenwick = a Fenwick of Fenwicks** — reach for it for point updates + submatrix sums
    on a grid up to about 1000×1000.
15. **Iterative bottom-up segment tree, size 2n, leaves at `t[n..2n)`** — reach for it when you
    need a segment tree fast and only point updates: 15 lines, no recursion, no 4n array.
16. **Keep two accumulators (`resl`, `resr`) in the iterative query** — reach for it whenever
    the merge is **not commutative** (string concat, matrix product, "leftmost/rightmost"
    aggregates). One accumulator silently reorders the operands.
17. **Change only `op` and `e` to change the whole structure** — reach for it when the problem
    wants min/max/gcd/"sum and count of maxima"/matrix product; the tree code is identical.
18. **Store a richer node than the answer** — reach for it when the merge needs more than the
    query does: "max subarray sum in a range" needs `(total, best_prefix, best_suffix, best)`.
19. **Lazy tag = an update you have applied to the node and owe to its children** — reach for
    it whenever an update covers whole nodes; it is the only way range updates stay O(log n).
20. **A tag is legal iff `apply` is O(1) from (aggregate, length) and tags compose** — reach
    for it as the *test* before writing lazy code. Range-add on sums passes; "set every element
    to its square" fails both halves.
21. **Assign tags use `None` as "no tag", never 0** — reach for it for range-assign, where 0 is
    a legal value to assign and would be silently swallowed by a falsy check.
22. **Range-chmax with no push-down at all** — reach for it when you only ever apply
    `a[i] = max(a[i], v)` over ranges and read single points: accumulate the max on the way down.
   Legal because max is idempotent, so a tag can be applied twice harmlessly.
23. **Segment tree descent instead of binary search over queries** — reach for it when you would
    otherwise write `while lo < hi: ... query(...)`; going down the tree once is O(log n).
24. **Dynamic / implicit segment tree** — reach for it when coordinates run to 10⁹ and you
    cannot sort them in advance (online problems). Create children on first touch.
25. **Coordinate-compress instead, when you can see all the coordinates up front** — reach for
    it for offline problems; it is simpler than a dynamic tree and has better constants.
26. **Compress *gaps*, not points, when the answer is a length** — reach for it for covered
    length / area problems; cell `i` has weight `xs[i+1] − xs[i]`, not 1.
27. **Add `r+1` to the compression universe for closed intervals** — reach for it whenever an
    interval's right end is inclusive and you index cells by left endpoint.
28. **Merge-sort tree (segment tree of sorted lists)** — reach for it for static "how many
    elements in `[l, r]` are ≤ x", when the array does not change.
29. **Sparse table for static RMQ** — reach for it when there are no updates, the op is
    idempotent, and the query count is large enough that O(1) per query matters.
30. **Reject the sparse table the moment the op is `+`** — reach for it as an instant filter:
    the two blocks overlap, so sum double-counts. Concretely, `[1,2,3]` returns 8, not 6.
31. **The doubling table is one idea used three ways** — reach for it to remember all three:
    Fenwick and binary lifting decompose into **disjoint** powers of two; sparse tables use
    **overlapping** ones and therefore need idempotence.
32. **Union by size, then path compression** — reach for it for every DSU. Size alone caps depth
    at log₂n; compression flattens what you have already walked.
33. **DSU without compression + an undo stack** — reach for it when you need `rollback`
    (offline dynamic connectivity, DFS over a segment tree on time).
34. **Weighted DSU: store the ratio/offset to your parent, compose it during `find`** — reach
    for it for "a/b = 2.0, b/c = 3.0, what is a/c" (LC 399) and for any relation that is a group.
35. **Parity DSU: store one bit relative to the parent, XOR along the path** — reach for it for
    "x and y must differ" constraints, bipartiteness with online edges, LC 785-style checks.
36. **Two nodes per element for "friend/enemy" DSU** — reach for it when parity DSU feels
    fiddly: node `x` and node `x+n` mean "x in group A" and "x in group B".
37. **Small-to-large merging** — reach for it for subtree aggregation that needs a *set*, not a
    number: always merge the smaller container into the larger, and the total is O(n log n).
38. **Process equalities first, then check inequalities** — reach for it for LC 990 and every
    constraint-satisfaction DSU: `=` builds the partition, `≠` only reads it.
39. **`SortedList` when you are on LeetCode, a BIT when you are not** — reach for it as the
    honest default; `sortedcontainers` is installed on LeetCode and is 6 lines instead of 40.
40. **`bisect.insort` on a plain list** — reach for it up to n ≈ 10⁵. It is O(n) per insert but
    the memmove is C, so it beats a Python BIT up to roughly n = 10⁴ (measured, Part 6).
41. **Say the structure's name, then give the simpler solution** — reach for it in interviews.
    "This is a Fenwick tree; it's also a merge sort with a counter, which I'll write" scores
    better than 40 lines of tree.
42. **Offline: sort the queries** — reach for it when queries may be answered in any order;
    sorting by right endpoint turns many 2-D problems into one BIT sweep.
43. **Segment tree on *time* for offline dynamic connectivity** — reach for it when edges are
    added *and removed* and you must answer connectivity in between; each edge lives in
    O(log q) nodes, and a DFS with rollback DSU answers everything.
44. **Prune fully-covered subtrees when an assignment is monotone** — reach for it for LC 2276:
    since intervals are only ever added, a node that is fully covered can never change again.
45. **Store the answer as `(value, index)` tuples** — reach for it when you need *where* the
    min is, not just its value; `min` on tuples does the right thing for free.
46. **A Fenwick of prefix *maxima*, when the updates only ever raise values** — reach for it for
    LIS-shaped DP (`dp[i] = 1 + max over smaller keys`); it is shorter and faster than a segment
    tree, and legal precisely because nothing ever moves down.
47. **Check whether the query is a prefix or a range before choosing** — reach for it as the
    second half of trick 46's test: monotone updates buy you a Fenwick only if the query is a
    *prefix*. A range query (LC 2407) needs a segment tree even when the updates are monotone.

---

# Part 0 — The organising question

## 0.1 What actually breaks when updates arrive

File 07's prefix array satisfies `pre[i+1] = pre[i] + a[i]`. Write to `a[p]` and every cell
`pre[t]` with `t > p` is stale. There are exactly two ways to react, and both are bad:

- **Rebuild `pre` after every update.** O(n) per update, O(1) per query.
- **Don't build `pre` at all.** O(1) per update, O(n) per query (sum the slice).

Both are O(nq) over a workload of q mixed operations. Measured, on interleaved
point-update + prefix-query workloads:

```python
import random, time
from itertools import accumulate

class BIT:
    __slots__ = ('n', 't')
    def __init__(self, n):
        self.n = n; self.t = [0] * (n + 1)
    def add(self, i, v):
        i += 1
        while i <= self.n:
            self.t[i] += v; i += i & -i
    def pre(self, k):
        s = 0
        while k > 0:
            s += self.t[k]; k -= k & -k
        return s

def bench(n, q):
    random.seed(9)
    a = [random.randrange(100) for _ in range(n)]
    ops = [(random.randrange(n), random.randrange(100), random.randrange(n))
           for _ in range(q)]

    def strategy_rebuild():                       # A: rebuild the prefix array after each write
        arr = list(a)
        for i, v, k in ops:
            arr[i] = v
            pre = list(accumulate(arr, initial=0))
            _ = pre[k + 1]

    def strategy_bit():                           # B: Fenwick
        arr = list(a); b = BIT(n)
        b.t[1:] = list(arr)
        for i in range(1, n + 1):
            j = i + (i & -i)
            if j <= n: b.t[j] += b.t[i]
        for i, v, k in ops:
            b.add(i, v - arr[i]); arr[i] = v
            _ = b.pre(k + 1)

    def best(fn, reps):
        t = float('inf')
        for _ in range(reps):
            t0 = time.perf_counter(); fn(); t = min(t, time.perf_counter() - t0)
        return t
    return best(strategy_rebuild, 2), best(strategy_bit, 3)

for n in (2000, 20000):
    tp, tb = bench(n, n)
    print(f"n = q = {n:>6}   rebuild {tp*1000:>8.1f} ms   BIT {tb*1000:>7.1f} ms"
          f"   speedup {tp/tb:>5.1f}x")
```

```
n = q =   2000   rebuild     73.3 ms   BIT     2.1 ms   speedup  34.3x
n = q =  20000   rebuild   7524.8 ms   BIT    31.1 ms   speedup 241.8x
```

The speedup grows linearly with `n` because the gap is O(n) versus O(log n) per operation.
At `n = q = 2·10⁵` — an ordinary LeetCode constraint — the rebuild strategy would take about
13 minutes. **That is the entire motivation for this file.**

## 0.2 The three questions, and why they are the right three

The reason a *table* is possible at all is that these three facts are independent, and
together they determine the answer.

**Question 1 — what mutates?** `nothing` / `one cell` / `a whole range`. This decides how much
of the precomputation is invalidated by a write. Nothing → precompute freely. One cell → the
O(log n) blocks containing that cell go stale, and no more. A range → you cannot afford to
touch every cell, so you need somewhere to *park* the update.

**Question 2 — what is asked?** `one cell` / `a prefix` / `an arbitrary range`. Prefix is
strictly easier than arbitrary range, and only matters because Fenwick trees answer prefixes
natively and ranges only by subtraction — which needs Question 3's answer to be "group".

**Question 3 — what algebra?** Three rungs of a ladder, and each rung buys a specific
structure:

| Rung | Requirement | Examples | What it buys |
|---|---|---|---|
| **Group** | associative, identity, **every element has an inverse** | `+`, `^`, `+ mod m`, `*` mod a prime with no zeros | cancellation: `range = pre(r+1) ⊖ pre(l)`. Fenwick and prefix sums live here. |
| **Monoid** | associative, identity — **no inverse** | `min`, `max`, `gcd`, matrix product, "min & its count", string concat | you can *combine* blocks but never subtract one. Segment tree lives here. |
| **Idempotent monoid** | monoid **plus** `x ⊕ x = x` | `min`, `max`, `gcd`, `and`, `or` | overlapping blocks are safe. Sparse table lives here. |

Note `min`, `max` and `gcd` appear on two rungs — they are monoids *and* idempotent. `+` is a
group but **not** idempotent (`1 + 1 ≠ 1`), which is exactly why sum has prefix sums and
Fenwicks but no sparse table. Matrix product is a monoid and neither invertible in general nor
idempotent, so it gets a segment tree and nothing cheaper.

Let me verify the idempotence claims rather than assert them:

```python
from math import gcd
import random
random.seed(0)
vals = [random.randint(1, 100) for _ in range(200)]
assert all(min(x, x) == x for x in vals)
assert all(max(x, x) == x for x in vals)
assert all(gcd(x, x) == x for x in vals)
assert all((x & x) == x and (x | x) == x for x in vals)
assert any(x + x != x for x in vals)              # + is NOT idempotent
assert any(x * x != x for x in vals)              # * is NOT idempotent
assert any(x ^ x != x for x in vals)              # ^ is NOT idempotent (it is 0!)
print("idempotence checks pass: min/max/gcd/and/or yes; +, *, ^ no")
```

That last line is the one people get wrong. XOR is *invertible* (it is its own inverse) so
prefix XOR works beautifully — but it is not *idempotent*, so a sparse table over XOR is
wrong. Invertibility and idempotence are unrelated properties, and the two structures need
different ones.

## 0.3 The decision table

Read it as: find your row, use that structure.

| What mutates | What is queried | Algebra | Structure | Cost/op | Why this and not the row above |
|---|---|---|---|---|---|
| nothing | range | group | **prefix sums** (file 07) | O(1) | cancellation needs only an inverse; nothing else is required |
| nothing | range | idempotent | **sparse table** | O(1) query, O(n log n) build | can't cancel, but two overlapping blocks cover any range and the overlap is harmless |
| nothing | range | monoid only | **segment tree** (or disjoint sparse table) | O(log n) | overlap now double-counts, so you need a *disjoint* cover, which costs a level per bit |
| nothing | range | none of the above (e.g. "count ≤ x") | **merge-sort tree**, or offline sort | O(log²n) | the "aggregate" is a whole sorted list; you binary-search inside each cover node |
| range, then queries | point | group | **difference array** (file 07) | O(1) update, O(n) once | updates commute and you never read until the end |
| **point** | **prefix** | group | **Fenwick** | O(log n) | a write invalidates only the O(log n) blocks that contain it |
| **point** | range | group | **Fenwick** (two prefixes) | O(log n) | subtraction rebuilds the range from two prefixes |
| **point** | range | monoid only | **segment tree** | O(log n) | no subtraction available, so the query must *merge* a disjoint cover |
| **range add** | range | group | **two Fenwicks** *or* lazy segment tree | O(log n) | Pattern 3's algebra makes the prefix a linear function of the index |
| **range assign / any tag** | range | monoid + composable tag | **lazy segment tree** | O(log n) | assignment is not a difference-array delta; only a parked tag survives |
| range, coords ≤ 10⁹, offline | range | any | **compress + segment tree** | O(log n) | you only need one cell per distinct coordinate |
| range, coords ≤ 10⁹, online | range | any | **dynamic segment tree** | O(log C) | you cannot see the coordinates in advance, so nodes are created on demand |
| merge only (never split) | "same class?" | — | **DSU** | O(α(n)) | the operation destroys information in one direction only, which is what makes it near-constant |
| merge **and split** | "same class?" | — | **DSU with rollback + segment tree on time** | O(log²n) | splits are simulated by undoing, which is why compression must be dropped |

### Why each boundary sits where it does

**Prefix sums → Fenwick (the "point update" boundary).** A prefix array stores `n+1`
overlapping aggregates: `pre[k]` contains `a[0..k-1]`, so `a[0]` is inside all `n` of them. One
write to `a[0]` therefore invalidates `n` cells. A Fenwick stores a *different* set of
aggregates — `t[j]` contains only `lowbit(j)` elements — chosen so that each element sits in
exactly O(log n) of them. **The Fenwick is not a cleverer prefix array; it is a different
choice of which partial sums to store, trading O(1) queries for O(log n) writes.** Pattern 1
derives which choice, and why it is forced.

**Fenwick → segment tree (the "no inverse" boundary).** Fenwick answers a *range* only as
`pre(r+1) − pre(l)`. Delete the `−` and the structure collapses: with `min`, knowing
`min(a[0..r])` and `min(a[0..l-1])` tells you nothing about `min(a[l..r])`. Here is the
counterexample, run:

```python
a1 = [0, 5, 9]        # min(a1[0..2]) = 0, min(a1[0..0]) = 0, and min(a1[1..2]) = 5
a2 = [0, 5, 3]        # min(a2[0..2]) = 0, min(a2[0..0]) = 0, and min(a2[1..2]) = 3
pre_min = lambda a, k: min(a[:k])
assert pre_min(a1, 3) == pre_min(a2, 3) == 0
assert pre_min(a1, 1) == pre_min(a2, 1) == 0
assert min(a1[1:3]) == 5 and min(a2[1:3]) == 3      # same two prefixes, different answers
print("prefix-min carries no information about a suffix range: 5 vs 3 from identical prefixes")
```

Two arrays with **identical prefix-min values** have different range minima. No function of
the two prefix values can recover the answer, so no amount of cleverness rescues a
Fenwick-style two-prefix query for `min`. You need a structure whose query *merges a disjoint
cover of exactly `[l, r]`* — that is a segment tree.

(There *is* a Fenwick-for-min. It supports prefix-min with **decrease-only** point updates,
because a decrease can be pushed up but an increase would require re-deriving a node's min
from elements the node never stored. Pattern 6 makes that boundary precise, and shows the
exact failure.)

**Segment tree → sparse table (the "no updates + idempotent" boundary).** If nothing changes,
you can afford O(n log n) space and precompute every power-of-two block. Then any range
`[l, r]` is covered by the two blocks of length `2^⌊log(r-l+1)⌋` anchored at `l` and at
`r − 2^j + 1`. They overlap. For `min` that is free. For `+` it is a bug — verified in §3.2.

**Segment tree → lazy segment tree (the "range update" boundary).** A range update that
touches every leaf is O(n). But a range decomposes into O(log n) whole nodes, and for those
you can update the node's *aggregate* in O(1) and leave a note saying "the children are
behind". The note is the lazy tag. The boundary is not about the query — it is about whether
the update can be summarised for a whole block in O(1). Pattern 8's §2 makes that the formal
test.

**Everything → DSU.** DSU is on this table because it answers the same shape of question
("something about a range/group, with mutations interleaved") but its mutation is special:
merging is **irreversible and monotone**. That is what buys α(n) instead of log n. The moment
a problem needs splits, the bound reverts to O(log n) and you need rollback (Pattern 14).

## 0.4 Constant factors, measured — the part the complexity column hides

Every row of §0.3 is asymptotically justified, but the *constants* decide real submissions, and
in Python they are large enough to flip decisions. All four comparisons below are on the same
machine, same data, same workload.

```python
import random, time
from itertools import accumulate

class _B:                                            # the Fenwick from Part 1
    __slots__ = ('n', 't')
    def __init__(s, n): s.n = n; s.t = [0] * (n + 1)
    def add(s, i, v):
        i += 1
        while i <= s.n: s.t[i] += v; i += i & -i
    def pre(s, k):
        r = 0
        while k > 0: r += s.t[k]; k -= k & -k
        return r
    def range_sum(s, l, r): return s.pre(r + 1) - s.pre(l)

class _S:                                            # the iterative segment tree from Part 2
    __slots__ = ('n', 't')
    def __init__(s, a):
        s.n = len(a); s.t = [0] * s.n + list(a)
        for i in range(s.n - 1, 0, -1): s.t[i] = s.t[2 * i] + s.t[2 * i + 1]
    def add(s, i, v):
        i += s.n; s.t[i] += v; i >>= 1
        while i: s.t[i] = s.t[2 * i] + s.t[2 * i + 1]; i >>= 1
    def query(s, l, r):
        res = 0; l += s.n; r += s.n
        while l < r:
            if l & 1: res += s.t[l]; l += 1
            if r & 1: r -= 1; res += s.t[r]
            l >>= 1; r >>= 1
        return res

class _L:                                            # the lazy segment tree from Part 2
    def __init__(self, n): self.n = n; self.t = [0] * (4 * n); self.lz = [0] * (4 * n)
    def _apply(self, x, l, r, v): self.t[x] += v * (r - l + 1); self.lz[x] += v
    def _push(self, x, l, r):
        if self.lz[x]:
            m = (l + r) // 2
            self._apply(2 * x, l, m, self.lz[x]); self._apply(2 * x + 1, m + 1, r, self.lz[x])
            self.lz[x] = 0
    def update(self, ql, qr, v, x=1, l=0, r=None):
        if r is None: r = self.n - 1
        if qr < l or r < ql: return
        if ql <= l and r <= qr: self._apply(x, l, r, v); return
        self._push(x, l, r); m = (l + r) // 2
        self.update(ql, qr, v, 2 * x, l, m); self.update(ql, qr, v, 2 * x + 1, m + 1, r)
        self.t[x] = self.t[2 * x] + self.t[2 * x + 1]
    def query(self, ql, qr, x=1, l=0, r=None):
        if r is None: r = self.n - 1
        if qr < l or r < ql: return 0
        if ql <= l and r <= qr: return self.t[x]
        self._push(x, l, r); m = (l + r) // 2
        return self.query(ql, qr, 2 * x, l, m) + self.query(ql, qr, 2 * x + 1, m + 1, r)

class _R:                                            # the two-Fenwick RURQ from Part 1
    def __init__(self, n): self.n = n; self.b1 = _B(n + 1); self.b2 = _B(n + 1)
    def _d(self, i, v): self.b1.add(i, v); self.b2.add(i, v * i)
    def range_add(self, l, r, v): self._d(l, v); self._d(r + 1, -v)
    def pre(self, k): return k * self.b1.pre(k) - self.b2.pre(k)
    def range_sum(self, l, r): return self.pre(r + 1) - self.pre(l)

def clock(fn, reps=3):
    """best of `reps` runs, in ms — the min is far more stable than the mean."""
    best = float('inf')
    for _ in range(reps):
        t0 = time.perf_counter(); fn(); best = min(best, time.perf_counter() - t0)
    return best * 1000

N = 100_000
random.seed(5)
a = [random.randrange(100) for _ in range(N)]
pt = [(random.randrange(N), random.randrange(100)) for _ in range(N)]
rg = [(lambda l: (l, random.randrange(l, N), random.randrange(10)))(random.randrange(N))
      for _ in range(N // 2)]
rq = [(lambda l: (l, random.randrange(l, N)))(random.randrange(N)) for _ in range(N // 2)]

# (a) building a Fenwick: n calls to add, versus the O(n) propagation pass
def build_adds():
    b = _B(N)
    for i, v in enumerate(a): b.add(i, v)
    return b
def build_linear():
    c = _B(N); c.t[1:] = list(a)
    for i in range(1, N + 1):
        j = i + (i & -i)
        if j <= N: c.t[j] += c.t[i]
    return c
assert build_adds().t == build_linear().t
print(f"(a) Fenwick build, n={N}:      n x add {clock(build_adds):8.1f} ms   "
      f"O(n) pass {clock(build_linear):7.1f} ms")

# (b) point update + range sum: Fenwick versus segment tree
def run_bit():
    b = build_linear()
    for (i, v), (l, r) in zip(pt, rq * 2): b.add(i, v); b.range_sum(l, r)
def run_seg():
    st = _S(a)
    for (i, v), (l, r) in zip(pt, rq * 2): st.add(i, v); st.query(l, r + 1)
print(f"(b) point upd + range sum:     Fenwick {clock(run_bit):8.1f} ms   "
      f"segment tree {clock(run_seg):7.1f} ms")

# (c) range add + range sum: two Fenwicks versus a lazy segment tree
def run_two_bit():
    s = _R(N)
    for (l, r, v), (l2, r2) in zip(rg, rq): s.range_add(l, r, v); s.range_sum(l2, r2)
def run_lazy():
    z = _L(N)
    for (l, r, v), (l2, r2) in zip(rg, rq): z.update(l, r, v); z.query(l2, r2)
print(f"(c) range add + range sum:     two BITs {clock(run_two_bit):7.1f} ms   "
      f"lazy segtree {clock(run_lazy):7.1f} ms")

# (d) ALL updates, THEN one read: the file-07 case, where no tree is needed
def run_diff():
    d = [0] * (N + 1)
    for l, r, v in rg: d[l] += v; d[r + 1] -= v
    return list(accumulate(d))[:N]
def run_bit_batch():
    s = _R(N)
    for l, r, v in rg: s.range_add(l, r, v)
    return [s.range_sum(i, i) for i in range(N)]
assert run_diff() == run_bit_batch()                  # same answer, very different cost
t_d = clock(run_diff); t_b = clock(run_bit_batch)
print(f"(d) all updates then one read: diff array {t_d:6.1f} ms   "
      f"two BITs {t_b:7.1f} ms  ({t_b / t_d:.0f}x slower)")
```

```
(a) Fenwick build, n=100000:      n x add     82.7 ms   O(n) pass     9.9 ms
(b) point upd + range sum:     Fenwick    286.9 ms   segment tree   510.4 ms
(c) range add + range sum:     two BITs   530.4 ms   lazy segtree  3016.9 ms
(d) all updates then one read: diff array    9.3 ms   two BITs   497.2 ms  (54x slower)
```

(Absolute times are machine-dependent; the ratios are what transfer.) Four rules fall out, and
they are the ones that actually change what you type:

1. **The O(n) Fenwick build is ~8× faster than `n` calls to `add`** — the ratio is roughly the
   average number of loop iterations per `add`, which is about log₂n / 2 ≈ 8. Free speed; always
   use it when you start from an array.
2. **A Fenwick is ~1.8× faster than a segment tree for sums.** Same O(log n), fewer Python
   operations per step (one flat loop, no child lookups). So: *if the operator has an inverse,
   prefer the Fenwick* — but the gap is a constant, not an asymptote, and it is never worth
   fighting the algebra for.
3. **Two Fenwicks are ~5.5× faster than a lazy segment tree** for range-add/range-sum, because
   Python function calls are expensive and the Fenwick version makes none per level. Use the
   two-BIT trick when the update really is additive.
4. **A difference array is ~50× faster than the best tree** when every update precedes every
   query. This is §0.3's top rows, priced: reaching for a tree on a *batched* problem is not a
   small inefficiency.

## 0.5 A worked decision, so the table is not just a table

*"You are given `nums` (n ≤ 2·10⁵). Support: `update(i, v)`; `query(l, r)` returning the
maximum of `nums[l..r]`. Up to 2·10⁵ operations."*

- **Q1, what mutates?** One cell. → not prefix sums, not sparse table (both are static).
- **Q2, what is asked?** An arbitrary range.
- **Q3, algebra?** `max` is a monoid, idempotent, **not a group**.

Row: *point / range / monoid only* → **segment tree**, O(log n). And the reason it is not a
Fenwick is Q3 alone: without an inverse there is no `pre(r+1) ⊖ pre(l)`.

Change one word — *"`nums` is fixed"* — and Q1 becomes `nothing`, the row moves to
*nothing / range / idempotent*, and the answer becomes a **sparse table** with O(1) queries.
Change `maximum` to `sum` with the array still mutable and the row moves to
*point / range / group*, and the answer becomes a **Fenwick**, which is half the code.

Three questions, three different answers, one table. That is the skill.

---

# Part 1 — Fenwick tree (Binary Indexed Tree)

## Pattern 1 — Point update, prefix query

### 1. Intuition, no code

Everyone memorises `i & -i` and nobody can say where it comes from. It comes from one line of
arithmetic, and once you have seen that line you never need to memorise it again.

Here is the line. **Write the prefix length in binary and cut the prefix at every 1-bit.**

Take `k = 13 = 0b1101 = 8 + 4 + 1`. The first 13 elements split into three consecutive runs:

```
positions 1..13, cut by the binary digits of 13 = 8 + 4 + 1

|<--------- 8 --------->|<--- 4 --->|<1>|
 1  2  3  4  5  6  7  8   9 10 11 12  13
 \_______ ends at 8 ____/ \_ends at 12/ \_ ends at 13
```

Three runs, one per set bit of 13. Each run **ends** at a position that is a partial sum of the
binary digits: 8, then 8+4 = 12, then 8+4+1 = 13. And each run's **length** is the value of the
bit that produced it: 8, 4, 1.

Now notice the crucial coincidence: **the length of the run ending at position `j` is exactly
the lowest set bit of `j`.**
- run ending at 13 = `0b1101` has length 1 = lowbit(13) ✓
- run ending at 12 = `0b1100` has length 4 = lowbit(12) ✓
- run ending at 8 = `0b1000` has length 8 = lowbit(8) ✓

That is not a coincidence, it is forced: the run ending at `j` began right after the previous
cut, and the previous cut was at `j` with its lowest set bit removed.

So **define** the table by that rule:

> `t[j]` = the sum of the `lowbit(j)` elements that end at position `j`.

and both loops fall out with no further cleverness:

- **Query.** `pre(k)` is the sum of the runs, so: take `t[k]`, then move to the previous cut,
  `k − lowbit(k)`, and repeat until 0. **`k -= k & -k` is "clear the lowest set bit"**, i.e. it
  walks the binary decomposition of `k` one bit at a time.
- **Update.** If `a[p]` changes, every `t[j]` whose run contains `p` must change. §3 proves
  the set of such `j` is generated by **`j += j & -j`** starting from `p`.

That is the whole structure. Not a tree you memorise — a choice of *which* partial sums to
store, made so that (a) every prefix is a disjoint union of few of them and (b) every element
belongs to few of them. The `i & -i` is bookkeeping for the binary decomposition, nothing more.

Why not just store all prefixes? Because `a[0]` belongs to all `n` of them. Why not store no
prefixes? Because then a query touches all `n` elements. The Fenwick's blocks are the
compromise: **element `p` lives in ≤ log₂n blocks, and prefix `k` is ≤ popcount(k) blocks.**

### 2. Recognition — how to spot it in an unseen problem

Three properties, all required:

- **Interleaved.** Updates and queries alternate; you cannot batch one before the other.
  (If you can batch, use file 07 — it is O(1) per operation instead of O(log n).)
- **The update is a *point* write** — one cell, one new value or one delta.
- **The aggregate is invertible.** `+`, `^`, `+ mod m`, count-of-things. Not min, not max, not
  gcd — those need Pattern 7's segment tree, unless the updates are monotone (Pattern 6).

Plus one soft signal that matters more than it should: the aggregate is a **count**. An
enormous share of Fenwick problems are not really about arrays at all — they are about counting
pairs, and the Fenwick is a *multiset supporting rank queries* (Pattern 2). If the words
"how many elements to the right are smaller" appear, you are in Fenwick territory even though
the statement never mentions a range sum.

**Looks applicable, is not:** *LC 239 Sliding Window Maximum* — "an array, a window that
moves, a query per position" reads like a range-query problem, and a Fenwick is the first
structure people reach for. It fails twice over: `max` has no inverse, so a Fenwick cannot
answer a range at all; and even with a segment tree you would pay O(n log n) where a
**monotonic deque** (file 11) is O(n) because each element is pushed and popped once. Reaching
for a tree here is a recognition error, not just a slow solution.

**Also looks applicable, is not:** *LC 303 Range Sum Query — Immutable*. The word "Immutable"
answers Question 1 with "nothing", so the row is prefix sums, three lines, O(1) queries.
Writing a Fenwick here is a small but real negative signal in an interview.

### 3. Minimal template, derived from the invariant

The invariant, stated once:

```
INV:  t[j] = a[j - lowbit(j)] + a[j - lowbit(j) + 1] + … + a[j - 1]      for 1 ≤ j ≤ n
      (0-indexed `a`, 1-indexed `t`; the run has exactly lowbit(j) terms)
```

**Why `i & -i` is the lowest set bit.** In two's complement, `-i == ~i + 1`. `~i` flips every
bit; adding 1 then carries through the flipped trailing zeros of `i` until it hits the flipped
lowest 1-bit (now a 0), turning it back to 1 and stopping. So `-i` agrees with `i` on the
lowest set bit and disagrees on every higher bit — and `i & -i` keeps exactly that one bit.
Python's ints are arbitrary-precision and conceptually two's-complement, so this works
unchanged for any size:

```python
def lowbit(i):
    return i & -i

assert [lowbit(i) for i in range(1, 17)] == [1, 2, 1, 4, 1, 2, 1, 8, 1, 2, 1, 4, 1, 2, 1, 16]
assert lowbit(12) == 4 and bin(12) == '0b1100'
assert lowbit(2 ** 60 + 2 ** 17) == 2 ** 17
assert lowbit(0) == 0                       # the trap: 0 has no lowest set bit
```

**Deriving the query loop.** `pre(k)` should be `a[0] + … + a[k-1]`. By INV, `t[k]` supplies
the last `lowbit(k)` of those terms, namely positions `k − lowbit(k) + 1 … k` (1-indexed).
What remains is exactly `pre(k − lowbit(k))`. So

```
pre(k) = t[k] + pre(k − lowbit(k)),   pre(0) = 0
```

which is a loop, and it terminates because `k − lowbit(k) < k` and `k` stays ≥ 0. The number of
iterations is popcount(k), because subtracting the lowest set bit clears exactly one bit.

**Deriving the update loop.** By INV, `t[j]` contains 1-indexed position `p` iff
`j − lowbit(j) < p ≤ j`. That is a *definition*, not an algorithm. The algorithm is the claim
that walking `j ← j + lowbit(j)` from `j = p` enumerates exactly those `j` in increasing order.
Rather than take that on faith, check it by brute force:

```python
def covers(j):
    """the 1-indexed positions t[j] is responsible for, straight from INV."""
    return range(j - (j & -j) + 1, j + 1)

N = 64
for p in range(1, N + 1):
    by_definition = [j for j in range(1, N + 1) if p in covers(j)]
    by_loop, j = [], p
    while j <= N:
        by_loop.append(j)
        j += j & -j
    assert by_definition == by_loop, (p, by_definition, by_loop)
print("update loop enumerates EXACTLY the covering nodes, for every p ≤ 64")

# and the query loop is an exact DISJOINT partition of the prefix
for k in range(0, N + 1):
    parts, j = [], k
    while j > 0:
        parts.append(list(covers(j)))
        j -= j & -j
    flat = [x for part in parts for x in part]
    assert sorted(flat) == list(range(1, k + 1))      # covers the prefix
    assert len(flat) == len(set(flat))                # and no position twice
    assert len(parts) == bin(k).count('1')            # one block per set bit
print("query loop is an exact disjoint partition, with popcount(k) blocks")
```

Both loops verified from the invariant, on every index up to 64. Nothing memorised.

**The `i += 1` at the door.** `a` is 0-indexed; `t` must be 1-indexed because index 0 has no
lowest set bit (`0 & -0 == 0`), so `j += lowbit(j)` would never advance. That single shift is
the only index gymnastics in the structure. §6's M1 shows what happens when you forget it.

The template, every line now justified:

```python
class BIT:
    """point update, prefix query, over any invertible + associative op (here: +)."""
    __slots__ = ('n', 't')

    def __init__(self, n):
        self.n = n
        self.t = [0] * (n + 1)               # t[0] unused; 1-indexed internals

    def add(self, i, v):                     # a[i] += v, 0-indexed i
        i += 1                               # to 1-indexed
        while i <= self.n:                   # while the node exists
            self.t[i] += v                   # every covering node gains v
            i += i & -i                      # next covering node (proved above)

    def pre(self, k):                        # a[0] + … + a[k-1], i.e. k elements
        s = 0
        while k > 0:                         # peel one binary block per iteration
            s += self.t[k]
            k -= k & -k                      # move to the previous cut
        return s

    def range_sum(self, l, r):               # inclusive; needs the INVERSE of +
        return self.pre(r + 1) - self.pre(l)

    def get(self, i):
        return self.range_sum(i, i)
```

**The O(n) build.** Adding `n` elements one at a time is O(n log n). But INV says `t[j]`
is a sum of a contiguous run, and runs *nest*: the run ending at `j` is entirely contained in
the run ending at `j + lowbit(j)`. So seed `t[i] = a[i-1]` (each node holding only its own last
element) and then push each node's total into its parent, left to right — by the time you reach
`i`, `t[i]` is already complete, because every node contained in it has a smaller index.

```python
def bit_from_array(a):
    b = BIT(len(a))
    b.t[1:] = list(a)                        # t[i] starts as a[i-1]
    for i in range(1, b.n + 1):
        j = i + (i & -i)                     # i's parent
        if j <= b.n:
            b.t[j] += b.t[i]                 # t[i] is final here; contribute it upward
    return b

import random
random.seed(1)
for _ in range(300):                          # verified against the one-at-a-time build
    a = [random.randint(-20, 20) for _ in range(random.randint(1, 40))]
    slow = BIT(len(a))
    for i, v in enumerate(a):
        slow.add(i, v)
    assert bit_from_array(a).t == slow.t
print("O(n) build agrees with n x add on 300 random arrays")
```

Measured in §0.4: the O(n) build is about **8×** faster than `n` calls to `add` — the ratio is
essentially the average number of loop iterations per `add`, which is about log₂n / 2.

### 4. Worked example — LC 307 Range Sum Query — Mutable

**a. Statement.** Implement `NumArray(nums)` with `update(index, val)` (set `nums[index] = val`)
and `sumRange(left, right)` (inclusive). Constraints: `1 ≤ n ≤ 3·10⁴`,
`−100 ≤ nums[i], val ≤ 100`, **up to 3·10⁴ calls** to `update` and `sumRange` combined.

**Thought process — what actually goes through your head, in order:**

1. First thing I notice: this is a **design** problem — a constructor plus two methods — which
   already tells me the intended solution amortises constructor work across many calls. And the
   two methods are one *write* and one *range read*, interleaved. That is Question 1 = "point"
   and Question 2 = "range", so file 07 is out before I write anything.
2. **First idea:** keep `nums` and answer `sumRange` with `sum(nums[l:r+1])`. `update` is O(1),
   query is O(n). With 3·10⁴ queries over 3·10⁴ elements that is 9·10⁸ element additions.
   Tempting because `sum` on a slice is C-speed — and that is exactly the trap: the constant is
   good but the complexity is O(nq), and the constraints are shaped so that O(nq) is the thing
   being tested. I estimate: 9·10⁸ C-level adds is roughly 1–3 s in CPython, right on the TLE
   boundary, and adversarial tests will be all-queries. Rejected, but note that it is only
   *just* rejected — this matters in §7.
3. **Second idea:** prefix sums. `sumRange` becomes O(1). But `update(0, v)` invalidates all
   `n+1` prefix cells, so `update` is O(n) and the workload is O(nq) again — I have moved the
   cost, not removed it. The observation that kills it is precise: **`a[0]` belongs to every
   stored aggregate.** Any scheme where one element participates in many stored values makes
   writes expensive.
4. **The pattern becomes visible** at that sentence. I want stored aggregates where *each
   element appears in few of them* and *each prefix is a union of few of them*. Those two wants
   pull in opposite directions — storing nothing satisfies the first, storing everything
   satisfies the second — so I want the balance point. Binary decomposition of the prefix
   length gives it: log n blocks per prefix, log n blocks per element. That is a **Fenwick
   tree**, and the cue that triggered it was "one element is in every aggregate", not the words
   of the problem.
5. Last check before writing: is `+` invertible? Yes, so `sumRange(l, r) = pre(r+1) − pre(l)`
   is legal and I do not need a segment tree. If the problem had said `maxRange`, step 5 would
   fail and I would be writing Pattern 7 instead. I also note `update` **sets** rather than
   adds, so I must keep a copy of `nums` and feed `add(index, val − nums[index])`.

**b. Brute force.** Store `nums`; `sumRange` is `sum(nums[l:r+1])`. Time **O(1) update,
O(n) query**, so O(nq) = 9·10⁸ elementary additions in the worst case. Space O(n).

**c. The key observation that kills it.** Both naive schemes fail for the same structural
reason, and it is worth naming: *the cost of a write is the number of stored aggregates
containing the written cell; the cost of a read is the number of stored aggregates needed to
assemble the answer.* Storing raw elements makes writes free and reads expensive (n blocks per
prefix); storing all prefixes makes reads free and writes expensive (n blocks per element).
**The product of the two is what you are minimising, and its minimum is at log n each.**

**d. Derivation.** From (c), I want a family of intervals such that every prefix is a disjoint
union of O(log n) of them, and every position lies in O(log n) of them. Cut the prefix at the
binary digits of its length (§1): prefix `k` becomes popcount(k) ≤ log₂n + 1 runs, and the
run ending at `j` has length lowbit(j). Its dual — the set of runs containing a fixed
position — is enumerated by `j += lowbit(j)`, verified in §3, and has ≤ log₂n members
because `lowbit(j)` at least doubles every step. Then:

```
update(i, val):  delta = val − nums[i];  nums[i] = val;  bit.add(i, delta)
sumRange(l, r):  bit.pre(r+1) − bit.pre(l)
```

**e. Dry run.** `nums = [1, 3, 5]`, so `n = 3` and `t` has indices 1..3.

Build (O(n) form): seed `t = [_, 1, 3, 5]`, then push each node into its parent.

| step | i | lowbit(i) | parent j = i+lowbit | action | t[1..3] after |
|---|---|---|---|---|---|
| seed | — | — | — | `t[i] = a[i-1]` | `[1, 3, 5]` |
| 1 | 1 | 1 | 2 | `t[2] += t[1]` | `[1, 4, 5]` |
| 2 | 2 | 2 | 4 > n | skip | `[1, 4, 5]` |
| 3 | 3 | 1 | 4 > n | skip | `[1, 4, 5]` |

Check against INV: `t[1]` covers position 1 → 1 ✓. `t[2]` covers positions 1..2 → 1+3 = 4 ✓.
`t[3]` covers position 3 → 5 ✓.

`sumRange(0, 2)` = `pre(3) − pre(0)`:

| k | t[k] | running s | k − lowbit(k) |
|---|---|---|---|
| 3 | 5 | 5 | 2 |
| 2 | 4 | 9 | 0 |
| 0 | — | stop | — |

`pre(3) = 9 = 1+3+5` ✓, and it read **two** cells, not three.

`update(1, 2)`: delta = 2 − 3 = −1, so `add(index=1, v=−1)` starts at `i = 2`:

| i | t[i] before | t[i] after | i + lowbit(i) |
|---|---|---|---|
| 2 | 4 | 3 | 4 > n, stop |

`t = [3? no — t[1]=1, t[2]=3, t[3]=5]`. Now `pre(3) = t[3] + t[2] = 5 + 3 = 8 = 1+2+5` ✓, and
`sumRange(0, 1) = pre(2) − pre(0) = 3 = 1+2` ✓.

**f. Final code** (executed; cross-checked against a naive array on 400 random operation
sequences of 150 mixed operations each):

```python
class NumArray:
    def __init__(self, nums):
        self.a = list(nums)
        self.n = len(nums)
        self.t = [0] * (self.n + 1)
        self.t[1:] = list(nums)                       # O(n) build
        for i in range(1, self.n + 1):
            j = i + (i & -i)
            if j <= self.n:
                self.t[j] += self.t[i]

    def _add(self, i, v):
        i += 1
        while i <= self.n:
            self.t[i] += v
            i += i & -i

    def _pre(self, k):
        s = 0
        while k > 0:
            s += self.t[k]
            k -= k & -k
        return s

    def update(self, index, val):
        self._add(index, val - self.a[index])         # delta, because add is additive
        self.a[index] = val                           # keep the mirror in sync

    def sumRange(self, left, right):
        return self._pre(right + 1) - self._pre(left)


import random
random.seed(20)
for _ in range(400):
    n = random.randint(1, 30)
    ref = [random.randint(-50, 50) for _ in range(n)]
    na = NumArray(ref)
    ref = list(ref)
    for _ in range(150):
        if random.random() < 0.4:
            i, v = random.randrange(n), random.randint(-50, 50)
            ref[i] = v
            na.update(i, v)
        else:
            l = random.randrange(n)
            r = random.randrange(l, n)
            assert na.sumRange(l, r) == sum(ref[l:r + 1])
print("LC 307: BIT matches naive prefix sums on 400 x 150 random operations")
```

**g. Complexity.** `__init__` **O(n)** — one addition per node in the propagation pass.
`update` **O(log n)** — the loop's `i` at least doubles its lowbit each step, so it exits after
≤ ⌊log₂n⌋ + 1 iterations. `sumRange` **O(log n)** — two `_pre` calls, each doing popcount(k) ≤
⌊log₂n⌋ + 1 iterations. Space **O(n)** — one tree cell and one mirror cell per element.

### 5. Correctness / invariant proof

**Claim.** After any sequence of `add` calls, INV holds for every `j`, and therefore `pre(k)`
returns the true sum of the first `k` elements.

*INV is preserved by `add`.* `add(p, v)` (1-indexed `p`) must increase exactly those `t[j]`
with `j − lowbit(j) < p ≤ j`. The loop visits `p, p+lowbit(p), …`. Two directions:

- **Every visited `j` covers `p`.** Induction. The base `j = p` covers `p` since
  `p − lowbit(p) < p ≤ p`. Inductive step: suppose `j` covers `p`, and let `L = lowbit(j)`,
  `j' = j + L`. Adding `L` to `j` clears bit `log₂L` and increments the bits above, so
  `lowbit(j') ≥ 2L`, and `j'` is a multiple of `lowbit(j')`. Then
  `j' − lowbit(j') ≤ j' − 2L = j − L`, so `j'`'s run starts at or before `j`'s run starts, and
  ends at `j' ≥ j`. So `j'`'s run *contains* `j`'s run, which contains `p`.
- **Every `j` covering `p` is visited.** The visited set is a strictly increasing chain
  `p = j₀ < j₁ < …`, and by the previous point their runs are nested increasing. Suppose some
  `m` covers `p` but is unvisited. Take the largest visited `jᵢ < m` (it exists: `j₀ = p ≤ m`).
  Then `jᵢ₊₁ > m` (or `jᵢ₊₁` does not exist and `jᵢ₊₁ > n ≥ m`). Now `jᵢ₊₁ = jᵢ + lowbit(jᵢ)`,
  and `jᵢ`'s run is `(jᵢ − lowbit(jᵢ), jᵢ]`, while `m`'s run must contain `p ≤ jᵢ` and end at
  `m > jᵢ`, so `m`'s run contains `jᵢ`, so `m − lowbit(m) < jᵢ < m`, so
  `lowbit(m) > m − jᵢ > 0`. But `m` is a multiple of `lowbit(m)` and `jᵢ` is a multiple of
  `lowbit(jᵢ)`; with `jᵢ < m < jᵢ + lowbit(jᵢ)` — which is what `jᵢ₊₁ > m` says — the interval
  `(jᵢ, jᵢ + lowbit(jᵢ))` contains no multiple of any power of two ≥ `lowbit(jᵢ)`, and
  `lowbit(m) > m − jᵢ` forces `lowbit(m) ≥ lowbit(jᵢ)`. Contradiction.

  The §3 brute-force check is the same statement verified exhaustively for `n ≤ 64`, which
  is the version worth trusting under time pressure.

*Given INV, `pre` is correct.* By the query derivation, `pre(k) = t[k] + pre(k − lowbit(k))`,
and INV makes `t[k]` exactly the missing run. Induction on `k` with base `pre(0) = 0`
(the empty sum), which the loop returns because it never executes.

*Why `range_sum` is legal.* Only because `+` has an inverse. Replace `+` with `min` and the
last line becomes meaningless — see §0.3's counterexample.

### 6. Common mistakes, each with a concrete counterexample

**M1. Forgetting the 0→1 index shift.** `0 & -0 == 0`, so `i += i & -i` never advances and the
loop runs forever (or, with a `for` bound, corrupts `t[0]`).

```python
def add_no_shift(t, n, i, v, budget=20):
    steps = 0
    while i <= n and steps < budget:          # budget only so this file terminates
        t[i] += v
        i += i & -i
        steps += 1
    return steps

t = [0] * 9
assert add_no_shift(t, 8, 0, 5) == 20         # hit the budget: it never terminates
assert (0 & -0) == 0
print("M1: add(i=0) without the shift spins forever; t[0] =", t[0])
```

**M2. Treating `update` as `add`.** LC 307's `update(index, val)` *sets*. Feeding `val`
straight to `add` accumulates instead:

```python
na = NumArray([1, 3, 5])
na.update(1, 2)
assert na.sumRange(0, 2) == 8                 # 1 + 2 + 5
# the bug: bit.add(index, val) instead of bit.add(index, val - a[index])
nb = NumArray([1, 3, 5])
nb._add(1, 2)                                 # "update(1,2)" done wrong
print("M2: correct 8, buggy", nb.sumRange(0, 2))
assert nb.sumRange(0, 2) == 11                # 1 + (3+2) + 5 — silently wrong
```

**Input `[1,3,5]`, `update(1,2)`, `sumRange(0,2)`. Wrong output 11. Right output 8.**

**M3. `pre(k)` read as "sum up to index k" instead of "sum of the first k elements".** The
off-by-one is invisible on `l = 0` queries and wrong everywhere else:

```python
b = bit_from_array([10, 20, 30, 40])
assert b.pre(2) == 30                          # first TWO elements
wrong = b.pre(2) - b.pre(0)                    # "sumRange(0,2)" with the wrong convention
right = b.pre(3) - b.pre(0)
print("M3: sumRange(0,2) — wrong", wrong, "right", right)
assert wrong == 30 and right == 60
```

**M4. Sizing `t` as `[0] * n`.** The loops need `t[n]` to exist. Allocating `n` cells raises
`IndexError`, and the "fixes" people reach for — tightening `<=` to `<` in `add`, guarding the
read in `pre` — convert a loud crash into a silent wrong answer:

```python
class BadBIT:
    def __init__(self, n):
        self.n = n
        self.t = [0] * n                       # BUG: n cells, valid indices 0..n-1
    def add(self, i, v):
        i += 1
        while i < self.n:                      # "fix" 1: dodge the IndexError with <
            self.t[i] += v
            i += i & -i
    def pre(self, k):
        s = 0
        while k > 0:
            if k < self.n:                     # "fix" 2: skip the out-of-range read
                s += self.t[k]
            k -= k & -k
        return s

bb = BadBIT(4)
for i, v in enumerate([1, 2, 3, 4]):
    bb.add(i, v)
print("M4: pre(3) =", bb.pre(3), "(truth 6)   pre(4) =", bb.pre(4), "(truth 10)")
assert bb.pre(3) == 6                          # every short prefix still looks fine
assert bb.pre(4) == 0                          # the whole-array query returns ZERO
```

**Input `[1,2,3,4]`, query `pre(4)`. Wrong output 0. Right output 10.** The node covering the
whole array is `t[4]`, which was never allocated, so the one query that needs it returns the
empty sum. Every shorter prefix is correct, which is why this survives casual testing.

**M5. Using a Fenwick for `min`/`max` and "fixing" it with subtraction.** There is nothing to
fix; §0.3's two arrays have identical prefix minima and different range minima. If you find
yourself writing `max(pre(r+1), pre(l))` you have lost the plot — go to Pattern 7 (or to
Pattern 6, if your updates happen to be monotone and your query is a prefix).

**M6. Mutating the mirror before computing the delta.** `self.a[index] = val` on the line
*above* `self._add(index, val - self.a[index])` makes every delta zero, so `update` becomes a
no-op and every query returns the initial sums. It passes the first test case (whose updates
happen to be no-ops or whose queries happen to precede them) and fails the rest.

### 7. Interview variations

- **"Make `sumRange` O(1) and `update` O(√n)."** Bucket decomposition: `√n` blocks, each with
  its own sum. Update touches one element and one block sum, O(1); query sums whole blocks plus
  two partial ones, O(√n). (Swap the roles for O(√n)/O(1).) Worth knowing because it is easy to
  derive live and needs no bit tricks — and because it generalises to non-invertible operators
  where a Fenwick cannot go.
- **"What if updates are rare and queries are constant?"** Keep the prefix array and rebuild
  lazily: mark dirty on write, rebuild on the next read. Amortised O(n/u) per query where u is
  the update frequency. Say the trade-off out loud; interviewers like the shape of the answer.
- **"What if `n` is 10⁹ but only 10⁵ indices are ever touched?"** Coordinate-compress the
  touched indices (Part 4) — the Fenwick's size is the number of *distinct coordinates*, not
  the coordinate range.
- **"Range XOR with point updates?"** Identical code with `+` → `^` and `-` → `^`. XOR is its
  own inverse, so `range_xor(l, r) = pre(r+1) ^ pre(l)`.
- **"Range product with point updates?"** Only if no element is ever 0 and you can divide
  exactly (or work mod a prime, using `pow(x, p-2, p)`). With zeros, count them separately and
  keep the product of the non-zeros — the classic follow-up.
- **"2-D version?"** Pattern 5.
- **"Make it thread-safe / persistent."** Persistent Fenwicks are awkward; persistent *segment
  trees* are the standard answer (each update copies the O(log n) nodes on the path).

### 8. Practice — no solutions

**Entry ticket** (do these before reading further)
- 303. Range Sum Query — Immutable
- 307. Range Sum Query — Mutable

**Core**
- 1409. Queries on a Permutation With Key
- 1310. XOR Queries of a Subarray
- 2080. Range Frequency Queries

**Stretch**
- 308. Range Sum Query 2D — Mutable
- 2179. Count Good Triplets in an Array

---

## Pattern 2 — Fenwick over the *value* axis: counting by comparison

### 1. Intuition, no code

Pattern 1 put array indices on the Fenwick's axis. Pattern 2 puts array **values** there, and
this is where most of the actual LeetCode Hards live.

The setup is always the same. You are counting pairs `(i, j)` with `i < j` and some comparison
between `nums[i]` and `nums[j]`. Two conditions, and each is easy alone:

- the **index** condition `i < j` — handle it by *sweeping*: process elements in index order,
  and a structure that contains "everything seen so far" automatically encodes `i < j`;
- the **value** condition `nums[j] < nums[i]` — handle it by making the structure a *multiset
  with rank queries*: "how many stored values are < x".

A Fenwick over the value axis is exactly a multiset with rank queries: cell `v` holds *how many
copies of value `v` are currently present*, and `pre(v)` is *how many stored values are
strictly less than `v`*. Point update = insert one element. Prefix query = rank.

So the pattern is: **sweep once; at each element, query the structure for the partial answer,
then insert the element.** The order of query-then-insert is what enforces the strict
inequality `i < j` — and getting it backwards is the single most common bug.

The value axis is usually huge (values up to 10⁹) and sparse (only `n` of them occur). That is
what coordinate compression (Part 4) is for: the Fenwick's size is the number of *distinct
values*, not the value range.

### 2. Recognition — how to spot it in an unseen problem

The tell is a **two-condition pair count**: one condition on positions, one on values.

- "count of smaller numbers **after** self" — position: after; value: smaller.
- "**reverse pairs**: `i < j` and `nums[i] > 2·nums[j]`" — position and a transformed value.
- "number of **inversions**" — the same thing with the transform removed.
- "count subarrays whose sum is in `[lower, upper]`" — rewrite as a pair count over *prefix
  sums*: `i < j` and `lower ≤ pre[j] − pre[i] ≤ upper`, i.e. `pre[j] − upper ≤ pre[i] ≤
  pre[j] − lower`. Now it is a range-rank query on the value axis.
- "for each `i`, how many `j > i` with `nums[j] ≥ nums[i]`" — same shape.

**Looks applicable, is not:** *LC 42 Trapping Rain Water*. "For each index, something about
elements to its left and right" reads like a sweep-with-a-structure problem, and a BIT for
prefix-max is technically constructible. But water at `i` depends on `max` to the left and
`max` to the right — max, not a *count* — and the answer is a simple two-pass prefix-max /
suffix-max, O(n) and O(1) extra with two pointers. A Fenwick here is a log-factor and 30 lines
worse. The cue that distinguishes them: Pattern 2 needs a **count of elements satisfying a
comparison**, not an extreme value.

**Also looks applicable, is not:** *LC 1. Two Sum*. Two conditions (`i < j`, and a value
relation) — but the value relation is *equality with a specific target*, which a hash map
answers in O(1). Reach for the Fenwick only when the value condition is an **inequality**
(a range on the value axis), because that is what needs order, and order is what the tree
provides.

### 3. Minimal template, derived from the invariant

The invariant is about *what the structure contains*, not about the tree:

```
INV (right-to-left sweep):  after processing index i, the BIT contains exactly the multiset
                            { nums[j] : j > i }, one unit of count at each value's rank.
```

so at index `i`, *before* inserting `nums[i]`, the BIT contains exactly the elements to the
right — which is precisely the set the question asks about. Hence: **query, then insert.**

Deriving the query from "count of strictly smaller": if `rank[v]` is `v`'s 0-based position in
the sorted list of distinct values, then values strictly less than `v` occupy ranks
`0 … rank[v] − 1`, which is `pre(rank[v])` under the "first `k` cells" convention. The
convention pays off again: no `−1`, no special case at rank 0.

```python
from bisect import bisect_left, bisect_right

def count_smaller_to_the_right(nums):
    xs = sorted(set(nums))                         # the compressed value axis
    rank = {v: i for i, v in enumerate(xs)}        # v -> 0-based rank
    bit = BIT(len(xs))
    out = [0] * len(nums)
    for i in range(len(nums) - 1, -1, -1):         # right to left maintains INV
        r = rank[nums[i]]
        out[i] = bit.pre(r)                        # ranks 0..r-1 == values strictly < nums[i]
        bit.add(r, 1)                              # now nums[i] joins "everything to the right"
    return out

assert count_smaller_to_the_right([5, 2, 6, 1]) == [2, 1, 1, 0]
```

Swap `pre(r)` for `pre(r+1)` and you count "smaller **or equal**". Swap the sweep direction and
you count to the left. Those four combinations cover most of the pattern.

### 4a. Worked example — LC 315 Count of Smaller Numbers After Self

**a. Statement.** For each `i`, return the number of indices `j > i` with `nums[j] < nums[i]`.
Constraints: `1 ≤ n ≤ 10⁵`, `−10⁴ ≤ nums[i] ≤ 10⁴`.

**Thought process — what actually goes through your head, in order:**

1. First read: the answer is an *array*, one number per index, and each entry is a count over a
   suffix. `n ≤ 10⁵` rules out O(n²) = 10¹⁰ but comfortably allows O(n log n). So I am looking
   for something that processes each element in O(log n) while carrying information about the
   elements already seen.
2. I notice the value range is tiny — `|nums[i]| ≤ 10⁴`, so only 20,001 distinct values. That
   is a real gift and I file it away: a counting array over values is affordable, no compression
   strictly needed. (I will still write the compression, because the same code then solves LC
   493 where values reach 2³¹.)
3. **First idea:** sort a copy and binary-search. For each `i`, "how many elements smaller than
   `nums[i]`" in the *whole* array is one `bisect`. But the question is about the **suffix**,
   and a global sorted array has no notion of "after index i". I try to patch it by removing
   elements from the sorted list as I sweep left to right — `sorted_list.remove(nums[i])` — and
   that is O(n) per removal because of the memmove, so O(n²) again. It *does* work logically,
   and that is worth remembering: the patch fails on cost, not correctness. (§6 of Part 6 says
   when the memmove is actually fine.)
4. **Second idea:** sweep **right to left** and maintain a multiset of "everything to my right".
   Then the answer at `i` is a *rank query* on that multiset. This is the right shape, and the
   only question left is which multiset supports insert + rank in O(log n).
5. **The pattern becomes visible** at the words "rank query with insertions". A Fenwick over
   the value axis is exactly that: `add(rank(v), 1)` inserts, `pre(rank(v))` ranks. The cue was
   not any phrase in the statement — it was my own reformulation *"count of stored values less
   than x"*, which is the sentence that maps onto the structure.
6. Before coding I fix the sweep/insert order with a two-element example: `[1, 0]`. Answer must
   be `[1, 0]`. Right-to-left: at `i = 1` the BIT is empty → `out[1] = 0` ✓, insert 0. At
   `i = 0` the BIT holds `{0}`, and `pre(rank(1)) = pre(1) = 1` ✓. If I inserted before
   querying, `i = 1` would count itself as smaller-than-itself (0 for strict `<`, so it happens
   to survive) — but with duplicates, `[0, 0]`, insert-then-query with `pre(r+1)` would give 1
   instead of 0. Query first.

**b. Brute force.** Two nested loops, `O(n²)` comparisons = 10¹⁰ at `n = 10⁵`. Space O(1).

```python
def countSmaller_brute(nums):
    return [sum(1 for j in range(i + 1, len(nums)) if nums[j] < nums[i])
            for i in range(len(nums))]
```

**c. The key observation.** The inner loop recomputes, for each `i`, a rank inside a set that
only ever *grows by one element* as `i` moves left. Nothing about the suffix changes except one
insertion. So maintain the set incrementally and ask it for the rank — O(log n) instead of
O(n) per index. The observation is the standard one for this whole file: **an inner loop that
re-scans a set that changes by O(1) per outer step is always replaceable by a data structure.**

**d. Derivation.** Compress values to ranks `0 … m−1` (`m ≤ n` distinct). Keep a Fenwick `cnt`
over ranks, initially all zero, with INV: *after handling index `i`, `cnt` contains one unit at
`rank[nums[j]]` for every `j > i`, and nothing else.* Sweeping `i` from `n−1` down to 0:
`out[i] = cnt.pre(rank[nums[i]])` (values with strictly smaller rank — and rank order equals
value order because `sorted(set(...))` is monotone), then `cnt.add(rank[nums[i]], 1)` restores
INV for `i−1`.

**e. Dry run** on `nums = [5, 2, 6, 1]`. `xs = [1, 2, 5, 6]`, so `rank = {1:0, 2:1, 5:2, 6:3}`.

| i | nums[i] | rank | BIT contents (as counts per rank) before | `pre(rank)` = out[i] | BIT after insert |
|---|---|---|---|---|---|
| 3 | 1 | 0 | `[0,0,0,0]` | `pre(0) = 0` | `[1,0,0,0]` |
| 2 | 6 | 3 | `[1,0,0,0]` | `pre(3) = 1` | `[1,0,0,1]` |
| 1 | 2 | 1 | `[1,0,0,1]` | `pre(1) = 1` | `[1,1,0,1]` |
| 0 | 5 | 2 | `[1,1,0,1]` | `pre(2) = 2` | `[1,1,1,1]` |

`out = [2, 1, 1, 0]` ✓ — and note `pre(3) = 1` at `i = 2` counts only the value 1, correctly
ignoring the 6 that has not been inserted yet.

**f. Final code** (executed; cross-checked against the brute force on 1500 random arrays):

```python
def countSmaller(nums):
    xs = sorted(set(nums))
    rank = {v: i for i, v in enumerate(xs)}
    n_ranks = len(xs)
    t = [0] * (n_ranks + 1)
    out = [0] * len(nums)
    for i in range(len(nums) - 1, -1, -1):
        # query: how many inserted values have rank < r
        k = rank[nums[i]]
        s = 0
        while k > 0:
            s += t[k]
            k -= k & -k
        out[i] = s
        # insert
        j = rank[nums[i]] + 1
        while j <= n_ranks:
            t[j] += 1
            j += j & -j
    return out


import random
random.seed(21)
for _ in range(1500):
    a = [random.randint(-6, 6) for _ in range(random.randint(0, 14))]
    assert countSmaller(a) == countSmaller_brute(a), a
assert countSmaller([5, 2, 6, 1]) == [2, 1, 1, 0]
assert countSmaller([-1, -1]) == [0, 0]
print("LC 315 verified against brute force on 1500 random arrays")
```

**g. Complexity.** Time **O(n log n)** — the sort for compression is O(n log n), then `n`
iterations each doing one O(log n) prefix query and one O(log n) update. Space **O(n)** — the
sorted distinct list, the rank dict, and a Fenwick of size ≤ n.

### 4b. Worked example — LC 493 Reverse Pairs

**a. Statement.** Count pairs `(i, j)` with `i < j` and `nums[i] > 2·nums[j]`. Constraints:
`1 ≤ n ≤ 5·10⁴`, `−2³¹ ≤ nums[i] ≤ 2³¹ − 1`.

**Thought process — what actually goes through your head, in order:**

1. Same shape as LC 315 — pair count, index condition plus value condition — so my first
   instinct is "sweep + rank query" and I expect to be done in five minutes. The value range is
   now the full 32-bit span, so a counting array over values is out and compression is
   mandatory. Fine.
2. **First idea:** sweep right to left; at index `i` the BIT holds `{nums[j] : j > i}` and I
   want *how many of them satisfy `nums[j] < nums[i]/2`*. So query `rank of nums[i]/2`. This is
   where it goes wrong and it goes wrong quietly. `nums[i]/2` is generally **not a value in the
   array**, so `rank[...]` raises `KeyError` — that is the *good* failure. The bad failure is
   the fix people write: `nums[i] // 2`. Integer division is wrong for the strict inequality on
   negatives and on odds. Concretely, `nums[i] = 5`, `nums[j] = 2`: the condition is
   `5 > 4`, true. But `5 // 2 = 2`, and asking for "values strictly less than 2" misses
   `nums[j] = 2`. And with negatives, `nums[i] = -1`, `nums[j] = -1`: `-1 > -2` is true, but
   `-1 // 2 = -1` in Python and "strictly less than −1" misses it. Two different off-by-ones,
   both silent. Killed.
3. **Second idea:** avoid division entirely by moving the 2 to the other side. The condition
   `nums[i] > 2·nums[j]` is a comparison between `nums[i]` and the *transformed* value
   `2·nums[j]`. So insert `2·nums[j]` into the BIT instead of `nums[j]`, and query "how many
   inserted values are strictly less than `nums[i]`". Now every quantity is an integer, and
   there is no division anywhere.
4. **The pattern becomes visible** at "both the raw and the transformed values must live on the
   same axis". So the compression universe is `set(nums) | {2*v for v in nums}` — trick 10.
   The cue was the *transform* in the predicate: whenever the comparison is `f(x) ⋈ g(y)` with
   `f ≠ g`, compress the union of both images.
5. Sanity check on the direction: I am inserting `2·nums[j]` for `j > i` and querying with
   `nums[i]`, so the count is `#{j > i : 2·nums[j] < nums[i]}` — exactly the definition. ✓
   And `bisect_left(xs, nums[i])` gives the number of universe entries strictly below
   `nums[i]`, which is the right prefix length even though `nums[i]` itself is in the universe.

**b. Brute force.** `O(n²)` = 2.5·10⁹ comparisons at `n = 5·10⁴`. Too slow, and in Python by
two orders of magnitude.

**c. The key observation.** `nums[i] > 2·nums[j]` is a comparison between two *values that can
be placed on one common axis*, so the pair count becomes a rank query — provided you put
`2·nums[j]` on that axis rather than dividing `nums[i]`. **Multiplying the smaller side beats
dividing the larger side, because multiplication is exact on integers and division is not.**

**d. Derivation.** Universe `U = {v : v ∈ nums} ∪ {2v : v ∈ nums}`, compressed to
`xs = sorted(U)` with `rank[v] = index in xs`. Sweep `i` from `n−1` to 0 with
INV: *the BIT holds one unit at `rank[2·nums[j]]` for every `j > i`.* Then

```
ans += bit.pre(rank[nums[i]])        # entries with value strictly < nums[i]
bit.add(rank[2 * nums[i]], 1)        # restore INV for i-1
```

`rank[nums[i]]` equals `bisect_left(xs, nums[i])` because `nums[i] ∈ U`, so the prefix
`0 … rank−1` is exactly "universe values `< nums[i]`". Since every inserted value is in `U`,
counting them by rank is the same as counting them by value.

**e. Dry run** on `nums = [1, 3, 2, 3, 1]` (answer 2 — the pairs are `(1,4)` and `(3,4)`, i.e.
`3 > 2·1` twice).

`U = {1,3,2} ∪ {2,6,4} = {1,2,3,4,6}`, `xs = [1,2,3,4,6]`,
`rank = {1:0, 2:1, 3:2, 4:3, 6:4}`.

| i | nums[i] | inserted so far (values `2·nums[j]`, `j>i`) | `pre(rank[nums[i]])` | ans | insert `2·nums[i]` |
|---|---|---|---|---|---|
| 4 | 1 | {} | `pre(0) = 0` | 0 | 2 |
| 3 | 3 | {2} | `pre(2) = 1` (the 2) | 1 | 6 |
| 2 | 2 | {2, 6} | `pre(1) = 0` | 1 | 4 |
| 1 | 3 | {2, 6, 4} | `pre(2) = 1` (the 2) | 2 | 6 |
| 0 | 1 | {2, 6, 4, 6} | `pre(0) = 0` | 2 | 2 |

`ans = 2` ✓. Note row `i = 1`: the inserted 4 is **not** counted because `3 > 4` is false, and
the rank machinery gets that right for free.

**f. Final code** (executed; cross-checked against the brute force on 1500 random arrays):

```python
def reversePairs(nums):
    xs = sorted(set(nums) | {2 * v for v in nums})     # one axis for both sides
    rank = {v: i for i, v in enumerate(xs)}
    m = len(xs)
    t = [0] * (m + 1)
    ans = 0
    for v in reversed(nums):
        k = rank[v]                                     # count inserted values < v
        while k > 0:
            ans += t[k]
            k -= k & -k
        j = rank[2 * v] + 1                             # insert 2*v
        while j <= m:
            t[j] += 1
            j += j & -j
    return ans


def reversePairs_brute(nums):
    n = len(nums)
    return sum(1 for i in range(n) for j in range(i + 1, n) if nums[i] > 2 * nums[j])


import random
random.seed(22)
for _ in range(1500):
    a = [random.randint(-8, 8) for _ in range(random.randint(0, 14))]
    assert reversePairs(a) == reversePairs_brute(a), a
assert reversePairs([1, 3, 2, 3, 1]) == 2
assert reversePairs([2, 4, 3, 5, 1]) == 3
assert reversePairs([-5, -5]) == 1                      # -5 > 2*(-5) = -10  ✓
print("LC 493 verified against brute force on 1500 random arrays")
```

That last assertion is the one that catches the `// 2` bug: with integer division,
`-5 // 2 == -3` in Python and "strictly less than −3" excludes −5, giving 0 instead of 1.

**g. Complexity.** Time **O(n log n)** — the universe has ≤ 2n entries, so the sort is
O(n log n) and each of the `n` steps does two O(log n) tree walks. Space **O(n)** — the universe
and the tree are both O(n).

### 4c. Worked example — LC 327 Count of Range Sum

**a. Statement.** Count subarrays whose sum lies in `[lower, upper]` inclusive. Constraints:
`1 ≤ n ≤ 10⁵`, `−2³¹ ≤ nums[i] ≤ 2³¹ − 1`, `−10⁵ ≤ lower ≤ upper ≤ 10⁵`.

**Thought process — what actually goes through your head, in order:**

1. "Count subarrays with sum in a range." My prefix-sum reflex fires immediately (file 07):
   `sum(nums[i..j−1]) = pre[j] − pre[i]`, so the question is *count pairs `i < j` with
   `lower ≤ pre[j] − pre[i] ≤ upper`*. Good — that is already the Pattern 2 shape, index
   condition plus value condition.
2. **First idea:** the sliding-window / two-pointer reflex — "sum in a range" smells like a
   window. I stop myself, because `nums[i]` can be **negative**, so `pre` is not monotone and a
   window has no valid shrink rule. Concretely, `nums = [1, -2, 3]`, `lower = upper = 1`:
   a window growing from the left sees sum 1 (hit), then −1, then 2, and never revisits the
   valid `[−2, 3]`... which sums to 1. A window would have to un-shrink. Killed, and the reason
   is precise: **windows need monotone prefix sums, which needs non-negative values.**
3. **Second idea:** hash map on prefix values, the way LC 560 (`sum == k`) works. But LC 560's
   condition is an *equality*, so a dict lookup suffices. Here the condition is a *range*
   `pre[j] − upper ≤ pre[i] ≤ pre[j] − lower`, and a dict cannot answer "how many keys lie in
   this interval". Killed — and this is exactly the boundary from §2 of this pattern: equality
   → hash map, inequality → ordered structure.
4. **The pattern becomes visible** here. I need "how many stored values lie in `[A, B]`", which
   is `rank(B⁺) − rank(A)` on an ordered multiset — a Fenwick over compressed prefix values.
   Sweep `j` from 0 to n, and *before* inserting `pre[j]`, query the count of already-inserted
   `pre[i]` (all with `i < j`) inside `[pre[j] − upper, pre[j] − lower]`.
5. Two details I fix before writing, because both are silent bugs. **(a)** The universe must
   include `pre[0] = 0`, otherwise subarrays starting at index 0 are never counted — the
   `{0: 1}` sentinel from file 07 wearing a Fenwick. **(b)** The query bounds
   `pre[j] − upper` and `pre[j] − lower` are generally *not in the universe*, so I must locate
   them with `bisect_left` / `bisect_right` on `xs`, not with `rank[...]`. `bisect_left(xs, A)`
   = number of universe entries `< A`; `bisect_right(xs, B)` = number `≤ B`; the difference of
   the two prefix counts is exactly the entries in `[A, B]`.

**b. Brute force.** All `O(n²)` subarrays with a running sum: 10¹⁰ operations at `n = 10⁵`.

**c. The key observation.** With `pre` computed once, the question is a **2-D dominance count**:
pairs ordered by index, constrained by value. Sweeping by index reduces it to a 1-D range-count
on the value axis, which an ordered multiset answers in O(log n).

**d. Derivation.** Let `pre[0..n]` with `pre[0] = 0`. Every subarray `nums[i..j−1]`
corresponds to the pair `(i, j)` with `0 ≤ i < j ≤ n`. Its sum is in `[lower, upper]` iff

```
lower ≤ pre[j] − pre[i] ≤ upper     ⟺     pre[j] − upper ≤ pre[i] ≤ pre[j] − lower
```

Compress `xs = sorted(set(pre))`. Maintain a Fenwick over `xs` with
INV: *before processing index `j`, the tree holds one unit at `rank[pre[i]]` for every
`i < j`, and nothing else.* Then

```
lo = bisect_left(xs,  pre[j] - upper)      # entries strictly below the window
hi = bisect_right(xs, pre[j] - lower)      # entries at or below the window's top
ans += bit.pre(hi) - bit.pre(lo)
bit.add(rank[pre[j]], 1)
```

The `j = 0` iteration must not query (there is no `i < 0`), which the code handles by querying
only when `j > 0`.

**e. Dry run** on `nums = [-2, 5, -1]`, `lower = -2`, `upper = 2` (expected 3).

`pre = [0, -2, 3, 2]`, `xs = [-2, 0, 2, 3]`.

| j | pre[j] | window `[pre[j]−2, pre[j]+2]` | `lo`,`hi` (bisect on xs) | stored `pre[i]`, `i<j` | added | ans |
|---|---|---|---|---|---|---|
| 0 | 0 | — (no query) | — | {} | — | 0 |
| 1 | −2 | `[−4, 0]` | lo=0, hi=2 | {0} | 1 (the 0) | 1 |
| 2 | 3 | `[1, 5]` | lo=2, hi=4 | {0, −2} | 0 | 1 |
| 3 | 2 | `[0, 4]` | lo=1, hi=4 | {0, −2, 3} | 2 (0 and 3) | 3 |

`ans = 3` ✓ — the subarrays are `[0,0]`→ −2, `[2,2]` → −1, and `[1,2]` → 4? No: let me name
them by the pairs found. `j=1,i=0` → `nums[0..0] = −2` ✓ in range. `j=3,i=0` → `nums[0..2] = 2`
✓. `j=3,i=2` → `nums[2..2] = −1` ✓. Three subarrays, matching the expected answer.

**f. Final code** (executed; cross-checked against the O(n²) brute force on 1200 random inputs):

```python
from bisect import bisect_left, bisect_right
from itertools import accumulate

def countRangeSum(nums, lower, upper):
    pre = list(accumulate(nums, initial=0))       # n+1 values, pre[0] = 0 included
    xs = sorted(set(pre))
    rank = {v: i for i, v in enumerate(xs)}
    m = len(xs)
    t = [0] * (m + 1)

    def bit_pre(k):
        s = 0
        while k > 0:
            s += t[k]; k -= k & -k
        return s

    def bit_add(i):
        i += 1
        while i <= m:
            t[i] += 1; i += i & -i

    ans = 0
    for j, p in enumerate(pre):
        if j:                                     # no pairs when nothing is stored
            lo = bisect_left(xs, p - upper)
            hi = bisect_right(xs, p - lower)
            ans += bit_pre(hi) - bit_pre(lo)
        bit_add(rank[p])
    return ans


def countRangeSum_brute(nums, lower, upper):
    n, c = len(nums), 0
    for i in range(n):
        s = 0
        for j in range(i, n):
            s += nums[j]
            if lower <= s <= upper:
                c += 1
    return c


import random
random.seed(23)
for _ in range(1200):
    a = [random.randint(-6, 6) for _ in range(random.randint(0, 12))]
    lo_ = random.randint(-8, 4); hi_ = lo_ + random.randint(0, 8)
    assert countRangeSum(a, lo_, hi_) == countRangeSum_brute(a, lo_, hi_), (a, lo_, hi_)
assert countRangeSum([-2, 5, -1], -2, 2) == 3
assert countRangeSum([0], 0, 0) == 1
print("LC 327 verified against brute force on 1200 random inputs")
```

**g. Complexity.** Time **O(n log n)** — building `pre` is O(n), the sort is O(n log n), and
each of the `n+1` steps does two `bisect`s (O(log n)) and three tree walks (O(log n)). Space
**O(n)** — `pre`, `xs`, `rank`, `t` are all O(n).

### 5. Correctness / invariant proof

The whole pattern rests on a single sweep invariant, and every variant proves the same way.

**Claim.** In the right-to-left sweep, immediately before the query at index `i`, the Fenwick
contains exactly the multiset `{f(nums[j]) : j > i}` for whatever transform `f` the problem
needs (`f = id` for LC 315, `f(x) = 2x` for LC 493).

*Proof.* Induction on `i` descending. Base `i = n−1`: the tree is empty and `{j : j > n−1}` is
empty. Step: assume it holds at `i+1`. The body at index `i+1` performs exactly one insertion,
of `f(nums[i+1])`, after its query. So on entry to index `i` the tree holds
`{f(nums[j]) : j > i+1} ∪ {f(nums[i+1])} = {f(nums[j]) : j > i}`. ∎

*Why the count is right.* By the claim, `bit.pre(k)` counts stored values whose rank is `< k`.
Because compression is monotone (`xs` is sorted, so `rank(u) < rank(v) ⟺ u < v` for `u, v` in
the universe), that is exactly the count of stored values strictly less than `xs[k]`. Choosing
`k = rank[x]` gives "strictly less than `x`"; choosing `k = bisect_right(xs, x)` gives
"≤ `x`". Every variant of the pattern is one of those two choices.

*Why nothing is double counted.* Each pair `(i, j)` with `i < j` is counted exactly once — at
the step `i`, when `j` is already in the tree and `i` is not. Insertions happen after queries,
so no element ever counts itself.

### 6. Common mistakes, each with a concrete counterexample

**M1. Insert before query.** Then each element can count itself.

```python
def countSmaller_insert_first(nums):
    xs = sorted(set(nums)); rank = {v: i for i, v in enumerate(xs)}
    b = BIT(len(xs)); out = [0] * len(nums)
    for i in range(len(nums) - 1, -1, -1):
        b.add(rank[nums[i]], 1)                       # BUG: insert first
        out[i] = b.pre(rank[nums[i]] + 1) - 1         # "fix" with -1 for self, ≤ instead of <
    return out

print("M1:", countSmaller_insert_first([2, 2, 2]), "vs truth", countSmaller_brute([2, 2, 2]))
assert countSmaller_insert_first([2, 2, 2]) == [2, 1, 0]
assert countSmaller_brute([2, 2, 2]) == [0, 0, 0]
```

**Input `[2,2,2]`. Wrong output `[2,1,0]`. Right output `[0,0,0]`.** Equal elements are counted
as "smaller" because the `≤`-then-subtract-one patch cannot distinguish self from a duplicate.

**M2. Forgetting `set()` in the compression.** Duplicates get distinct ranks and the tree is
sized wrong:

```python
vals = [7, 7, 3]
bad_xs = sorted(vals)                                 # BUG: no set()
bad_rank = {v: i for i, v in enumerate(bad_xs)}       # {3:0, 7:2}  -- the first 7 is lost
good_xs = sorted(set(vals))
good_rank = {v: i for i, v in enumerate(good_xs)}     # {3:0, 7:1}
print("M2: bad rank map", bad_rank, " good", good_rank)
assert bad_rank[7] == 2 and good_rank[7] == 1
assert len(bad_xs) == 3 and len(good_xs) == 2
```

The dict comprehension silently keeps the **last** index for a duplicated key, so ranks are no
longer contiguous and `pre(rank[v])` counts a phantom slot. On `[7, 7, 3]` the tree is sized 3
with rank 1 permanently empty; the answers happen to survive here, but any query using
`bisect_left(bad_xs, v)` and any size-based logic (`kth`, `m` as the tree size) breaks.

**M3. Dividing instead of multiplying (LC 493).** `nums[i] // 2` is wrong for odd positives and
for negatives:

```python
assert (5 > 2 * 2) and not (2 < 5 // 2)        # 5 > 4 true; but "< 5//2 = 2" excludes 2
assert (-1 > 2 * -1) and not (-1 < -1 // 2)    # -1 > -2 true; but -1 // 2 == -1 in Python
print("M3: // 2 misses pairs on both odd positives and negatives")
```

**M4. Using `rank[x]` for a value that is not in the universe.** In LC 327 the bounds
`p − upper` and `p − lower` are arbitrary integers; `rank[p - upper]` raises `KeyError` on the
first test. The fix is `bisect_left` / `bisect_right` on `xs`, and it must be
`bisect_left` for the lower bound and `bisect_right` for the upper — swapping them drops or
duplicates the boundary values.

```python
xs = [-2, 0, 2, 3]
assert bisect_left(xs, 0) == 1 and bisect_right(xs, 0) == 2
# counting entries in [0, 2]:  right(2) - left(0) = 3 - 1 = 2  -> the entries 0 and 2 ✓
assert bisect_right(xs, 2) - bisect_left(xs, 0) == 2
# swapping them:  left(2) - right(0) = 2 - 2 = 0  -> silently reports none
assert bisect_left(xs, 2) - bisect_right(xs, 0) == 0
print("M4: swapped bisects report 0 entries in [0,2] where the truth is 2")
```

**M5. Omitting `pre[0] = 0` from LC 327's universe.** Every subarray that starts at index 0 is
then invisible. On `nums = [1]`, `lower = upper = 1`, the answer becomes 0 instead of 1 —
because the pair `(i=0, j=1)` needs `pre[0]` to have been inserted.

**M6. Assuming rank order equals value order without sorting.** `rank = {v: i for i, v in
enumerate(set(nums))}` (no `sorted`) compiles, runs, and produces garbage: set iteration order
is unspecified, so "smaller rank" no longer means "smaller value".

### 7. Interview variations

- **"Count of *greater* to the right."** Same sweep, query the suffix instead:
  `total_inserted − pre(rank[v] + 1)`.
- **"Count of smaller to the *left*."** Sweep left to right instead of right to left. Nothing
  else changes.
- **"Number of inversions."** Sum of "smaller to the right" over all `i`. Also solvable by a
  modified merge sort in the same O(n log n) — mention both; merge sort is usually the better
  interview answer because it needs no auxiliary structure (file 16).
- **"`nums[i] > k·nums[j]` for arbitrary `k`."** Same as LC 493 with `{k*v}` in the universe.
  If `k` can be negative the inequality flips direction for negative operands — say so.
- **"Do it online, with new elements arriving forever."** Compression needs the universe up
  front, so switch to a **dynamic segment tree** over the value range (Pattern 8) or a balanced
  BST. This is a good question to be asked; the honest answer names the trade-off.
- **"Count pairs with `|nums[i] − nums[j]| ≤ d`."** Sort and two-pointer, O(n log n) with no
  tree. A reminder that the pair-count shape does not *always* need a Fenwick.
- **"Same thing but you must also report the pairs."** Output-sensitive; the count structure
  does not help, and the answer may be Θ(n²) in size.

### 8. Practice — no solutions

**Entry ticket**
- 912. Sort an Array (write merge sort — the inversion counter is one line away)
- 315. Count of Smaller Numbers After Self

**Core**
- 493. Reverse Pairs
- 327. Count of Range Sum
- 1649. Create Sorted Array through Instructions
- 2179. Count Good Triplets in an Array

**Stretch**
- 1505. Minimum Possible Integer After at Most K Adjacent Swaps
- 2251. Number of Flowers in Full Bloom (contrast: sorting + bisect beats a tree here)
- 3072. Distribute Elements Into Two Arrays II

---

## Pattern 3 — Range update with a Fenwick: one BIT, then two

### 1. Intuition, no code

A Fenwick natively does *point update, prefix query*. Two changes of variable extend it, and
both are pure algebra — no new data structure.

**Change 1: work in difference space.** File 07's difference array turns a range update into
two point writes: `d[l] += v`, `d[r+1] -= v`, and then `a[i] = d[0] + … + d[i]`. That last
formula is a **prefix sum of `d`** — which is precisely what a Fenwick answers. So: keep a
Fenwick over `d`, and you have *range update, point query* with the same 20 lines.

**Change 2: sum the reconstruction.** Now ask for a *range* sum of `a`. We need
`prefix_a(k) = a[0] + … + a[k−1]`, and each `a[i]` is itself a prefix of `d`. Expand and count
how many times each `d[j]` appears:

```
prefix_a(k) = Σ_{i<k} a[i] = Σ_{i<k} Σ_{j≤i} d[j] = Σ_{j<k} d[j] · #{i : j ≤ i < k}
            = Σ_{j<k} d[j] · (k − j)
            = k · Σ_{j<k} d[j]  −  Σ_{j<k} j·d[j]
```

Two Fenwick prefix sums — one over `d[j]`, one over `j·d[j]` — and a multiplication. That is
the entire "two BITs" trick, and it is worth deriving on paper once so you never have to recall
which term gets the `k`.

The picture: `d[j]` is a step that turns on at position `j` and stays on. Its contribution to a
prefix of length `k` is its height times the number of positions it is on for, which is `k − j`.
Splitting `k − j` into `k` (constant per query) and `j` (constant per element) is what makes it
two independent Fenwicks.

### 2. Recognition — how to spot it in an unseen problem

- **Range update + point query** → one difference Fenwick. Signal: "add `v` to every element in
  `[l, r]`" interleaved with "what is `nums[i]` now?".
- **Range update + range query, where the update is "add a constant"** → two Fenwicks, or a
  lazy segment tree. Signal: both operations name a range, and the update is additive.
- **Range *assign* ("set every element in `[l, r]` to `v`")** → **not** this pattern. Assignment
  is not a constant delta, so there is no `d` to write into. Go to Pattern 8's lazy segment
  tree. This is the boundary people cross by accident.

**Looks applicable, is not:** *LC 1109 Corporate Flight Bookings*. Range updates, then one
read of the whole array. Because **all updates precede all queries**, a plain difference array
plus one `accumulate` is O(n + q) with no tree at all. The Fenwick version is correct and
measured ~50× slower on exactly this workload in §0.4(d). The distinguishing cue is
*interleaving*, and it is worth training yourself to look for it explicitly.

### 3. Minimal template, derived from the invariant

**Range update, point query.** INV: *the Fenwick stores the difference array `d`, with
`a[i] = Σ_{j ≤ i} d[j]` at all times.*

The tree needs `n+1` cells, not `n`, because `r = n−1` requires writing at index `n`.

```python
class RangeAddPointQuery:
    def __init__(self, n):
        self.n = n
        self.b = BIT(n + 1)                    # n+1: the r+1 write may land at index n

    def range_add(self, l, r, v):              # inclusive
        self.b.add(l, v)                       # d[l] += v      -> +v from l onwards
        self.b.add(r + 1, -v)                  # d[r+1] -= v    -> cancel it after r

    def point(self, i):
        return self.b.pre(i + 1)               # a[i] = d[0] + … + d[i]

import random
random.seed(2)
for _ in range(300):
    n = random.randint(1, 30)
    a = [0] * n
    s = RangeAddPointQuery(n)
    for _ in range(120):
        if random.random() < 0.5:
            l = random.randrange(n); r = random.randrange(l, n); v = random.randint(-9, 9)
            for i in range(l, r + 1):
                a[i] += v
            s.range_add(l, r, v)
        else:
            i = random.randrange(n)
            assert s.point(i) == a[i]
print("range-update / point-query BIT verified elementwise on 300 x 120 operations")
```

**Range update, range query.** INV: *`B1` stores `d[j]`, `B2` stores `j·d[j]`, and after every
operation both are consistent with the same `d`.* The derived query is
`prefix_a(k) = k · B1.pre(k) − B2.pre(k)`.

Since every write to `d` must hit both trees, funnel them through one helper — that is the
single most effective defence against the classic bug of updating one tree and forgetting the
other.

```python
class RangeAddRangeSum:
    def __init__(self, n):
        self.n = n
        self.b1 = BIT(n + 1)                   # over d[j]
        self.b2 = BIT(n + 1)                   # over j * d[j]

    def _d(self, i, v):                        # d[i] += v, both trees, never separately
        self.b1.add(i, v)
        self.b2.add(i, v * i)

    def range_add(self, l, r, v):              # inclusive
        self._d(l, v)
        self._d(r + 1, -v)

    def pre(self, k):                          # a[0] + … + a[k-1]
        return k * self.b1.pre(k) - self.b2.pre(k)

    def range_sum(self, l, r):                 # inclusive
        return self.pre(r + 1) - self.pre(l)

random.seed(3)
for _ in range(400):
    n = random.randint(1, 30)
    a = [0] * n
    s = RangeAddRangeSum(n)
    for _ in range(150):
        l = random.randrange(n); r = random.randrange(l, n)
        if random.random() < 0.5:
            v = random.randint(-9, 9)
            for i in range(l, r + 1):
                a[i] += v
            s.range_add(l, r, v)
        else:
            assert s.range_sum(l, r) == sum(a[l:r + 1]), (n, l, r)
print("two-BIT range-update range-query verified elementwise on 400 x 150 operations")
```

To start from a non-zero array, either `range_add(i, i, a[i])` for each `i` (O(n log n)) or
apply the same O(n) build trick to both trees after seeding them with the right `d` values.

### 4. Worked example — the "two BITs" derivation checked numerically

There is no famous LeetCode problem that *forces* two BITs (a lazy segment tree does the same
job and is more general), so the worked example here is the derivation itself, made concrete —
which is more useful anyway, because the formula is the part people get wrong.

**a. Statement.** Support `range_add(l, r, v)` and `range_sum(l, r)` on an array of `n` zeros,
both in O(log n).

**Thought process — what actually goes through your head, in order:**

1. I already have range-update/point-query from the difference Fenwick. The question is whether
   summing points is cheap. Naively, `range_sum(l, r) = Σ point(i)` is O((r−l) log n) — worse
   than the O(r−l) I would get with no structure at all. So the naive composition is not just
   slow, it is *negatively* useful. Something has to change algebraically.
2. **First idea:** keep a second Fenwick over `a` itself and update it during `range_add`. But
   `range_add(l, r, v)` changes `r−l+1` entries of `a`, so maintaining that tree is O((r−l)
   log n) per update. Killed for the same reason.
3. **Second idea:** don't maintain `a`; maintain enough of `d` to *reconstruct* prefix sums of
   `a` in closed form. Write out `Σ_{i<k} a[i]` and swap the order of summation. This is the
   moment that matters, and it is a purely mechanical move — swapping `Σ_i Σ_{j≤i}` into
   `Σ_j Σ_{i≥j}` — that turns a nested sum into a weighted one. The weight `(k − j)` splits into
   a `k`-part and a `j`-part, and each part is a Fenwick prefix.
4. **The pattern becomes visible** at the split `k·d[j] − j·d[j]`: two *independent* linear
   functionals of `d`, each maintainable by an ordinary Fenwick. The cue is general — "a
   nested sum whose inner bound depends on the outer index" almost always wants the order
   swapped, and the swap usually produces a weight that factors.
5. Sanity check before coding: does the `r+1` write break the formula when `r = n−1`? `d[n]`
   contributes `(k − n)` to `prefix_a(k)`, and every legal `k` satisfies `k ≤ n`, so its
   contribution is ≤ 0 and exactly cancels — but only if the tree has an index `n` to write to.
   Hence `BIT(n + 1)`. This is the same `+1` as file 07's difference array, for the same reason.

**b. Brute force.** Materialise `a`, apply updates elementwise, sum the slice: O(n) per
operation, O(nq) overall.

**c. The key observation.** `prefix_a(k)` is a **linear functional of `d` whose coefficients
depend on `k` only through the affine weight `k − j`.** An affine weight splits into two
constants, each of which a Fenwick can accumulate.

**d. Derivation.** Done in §1 above:
`prefix_a(k) = k·Σ_{j<k} d[j] − Σ_{j<k} j·d[j] = k·B1.pre(k) − B2.pre(k)`.

**e. Dry run.** `n = 5`, one update `range_add(1, 3, 2)`, then `range_sum(0, 4)`.

The update does `_d(1, +2)` and `_d(4, −2)`, so conceptually
`d = [0, 2, 0, 0, −2, 0]` (index 5 unused here) and `j·d[j] = [0, 2, 0, 0, −8, 0]`.

| k | `B1.pre(k)` = Σ_{j<k} d[j] | `B2.pre(k)` = Σ_{j<k} j·d[j] | `k·B1 − B2` | true `a[0..k−1]` sum |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |
| 1 | 0 | 0 | 0 | `a[0] = 0` |
| 2 | 2 | 2 | 2·2 − 2 = 2 | `0+2 = 2` |
| 3 | 2 | 2 | 3·2 − 2 = 4 | `0+2+2 = 4` |
| 4 | 2 | 2 | 4·2 − 2 = 6 | `0+2+2+2 = 6` |
| 5 | 0 | −6 | 5·0 − (−6) = 6 | `0+2+2+2+0 = 6` |

`range_sum(0, 4) = pre(5) − pre(0) = 6` ✓. Row `k = 5` is the interesting one: `B1.pre(5) = 0`
because the `+2` and `−2` have cancelled, and the whole answer comes from `−B2`, which
remembers *where* the cancellation happened.

**f. Final code.** The `RangeAddRangeSum` class in §3, already executed against an elementwise
reference on 400 × 150 random operations.

**g. Complexity.** Each `range_add` is 4 Fenwick updates and each `range_sum` is 4 Fenwick
prefix queries, so both are **O(log n)** — a constant factor of about 4 over the single-tree
version. Space **O(n)** — two trees of `n+1` cells.

### 5. Correctness / invariant proof

INV: *at all times, `B1` holds the difference array `d` of the current `a`, and `B2` holds
`j ↦ j·d[j]`.*

*Preservation.* `range_add(l, r, v)` changes `a` by `+v` on `[l, r]`, whose difference array
changes by `+v` at `l` and `−v` at `r+1` — and nowhere else, because
`d[j] = a[j] − a[j−1]` is unchanged for `l < j ≤ r` (both terms rose by `v`) and for
`j > r+1` (both unchanged). `_d` applies exactly those two deltas to both trees. ∎

*Correctness of `pre`.* Given INV, `Σ_{j<k} d[j] = a[k−1]`… no — more carefully:
`prefix_a(k) = Σ_{i<k} a[i]`, and `a[i] = Σ_{j≤i} d[j]`. Substituting and exchanging the order
of summation (legal, finite sums):

```
Σ_{i<k} Σ_{j≤i} d[j] = Σ_{j<k} d[j] · |{i : j ≤ i ≤ k−1}| = Σ_{j<k} d[j] · (k − j)
```

which is `k·B1.pre(k) − B2.pre(k)`. ∎

*Why it needs invertibility.* Both trees are ordinary Fenwicks, and the final `−` in
`range_sum` is a subtraction. The whole construction is a group computation; there is no
`min`-flavoured analogue.

### 6. Common mistakes, each with a concrete counterexample

**M1. Writing `_d(r, −v)` instead of `_d(r + 1, −v)`.** The cancellation lands one cell early,
so the last element of every updated range is left out:

```python
class OffByOneEnd:
    def __init__(self, n):
        self.b1 = BIT(n + 1); self.b2 = BIT(n + 1)
    def _d(self, i, v):
        self.b1.add(i, v); self.b2.add(i, v * i)
    def range_add(self, l, r, v):
        self._d(l, v); self._d(r, -v)                # BUG: should be r + 1
    def pre(self, k):
        return k * self.b1.pre(k) - self.b2.pre(k)
    def range_sum(self, l, r):
        return self.pre(r + 1) - self.pre(l)

o = OffByOneEnd(5)
o.range_add(1, 3, 2)                                 # should make a = [0, 2, 2, 2, 0]
print("M1: range_sum(0,4) =", o.range_sum(0, 4), " truth 6")
print("    per-element:", [o.range_sum(i, i) for i in range(5)], " truth [0, 2, 2, 2, 0]")
assert o.range_sum(0, 4) == 4
assert [o.range_sum(i, i) for i in range(5)] == [0, 2, 2, 0, 0]
```

**Input: `range_add(1,3,2)` on 5 zeros, then `range_sum(0,4)`. Wrong output 4. Right output 6.**
Half-open versus closed is the same question file 07 makes you ask every time; a Fenwick does
not make it go away.

**M2. Updating one tree and not the other, or with the wrong weight.** Route every `d` write
through `_d`. If you write `b1.add(...)` and `b2.add(...)` inline in two places, you will
eventually pair a delta with the wrong index. Using `v * l` for *both* endpoint writes gives:

```python
class WrongWeight:
    def __init__(self, n):
        self.b1 = BIT(n + 1); self.b2 = BIT(n + 1)
    def range_add(self, l, r, v):
        self.b1.add(l, v); self.b2.add(l, v * l)
        self.b1.add(r + 1, -v); self.b2.add(r + 1, -v * l)     # BUG: should be *(r+1)
    def pre(self, k):
        return k * self.b1.pre(k) - self.b2.pre(k)
    def range_sum(self, l, r):
        return self.pre(r + 1) - self.pre(l)

w = WrongWeight(5)
w.range_add(1, 3, 2)
print("M2: range_sum(0,4) =", w.range_sum(0, 4), " truth 6")
assert w.range_sum(0, 4) == 0
```

**Input: `range_add(1,3,2)` on 5 zeros, then `range_sum(0,4)`. Wrong output 0. Right output 6.**
Both weights cancel exactly, so the structure forgets the update ever happened.

**M2b. On the `n+1` sizing — a claim worth checking rather than repeating.** Textbooks say
"size both trees `n+1` because of the `r+1` write". With the `while i <= self.n` guard, a write
at index `n` is silently discarded, and `prefix(k)` for `k ≤ n` only ever reads `d[j]` with
`j < k ≤ n` — so `d[n]` is never read and the discard is harmless. Verified:

```python
class RURQ_n:                                        # trees sized n, not n+1
    def __init__(self, n):
        self.n = n
        self.b1 = BIT(n); self.b2 = BIT(n)
    def _d(self, i, v):
        self.b1.add(i, v); self.b2.add(i, v * i)
    def range_add(self, l, r, v):
        self._d(l, v); self._d(r + 1, -v)
    def pre(self, k):
        return k * self.b1.pre(k) - self.b2.pre(k)
    def range_sum(self, l, r):
        return self.pre(r + 1) - self.pre(l)

import random
random.seed(77)
for _ in range(300):
    n = random.randint(1, 20)
    a = [0] * n
    s1, s2 = RangeAddRangeSum(n), RURQ_n(n)
    for _ in range(60):
        l = random.randrange(n); r = random.randrange(l, n)
        if random.random() < 0.5:
            v = random.randint(-9, 9)
            for i in range(l, r + 1): a[i] += v
            s1.range_add(l, r, v); s2.range_add(l, r, v)
        else:
            assert s1.range_sum(l, r) == sum(a[l:r + 1])
            assert s2.range_sum(l, r) == sum(a[l:r + 1])
print("M2b: n-sized and (n+1)-sized trees both correct — the +1 is defensive, not load-bearing")
```

Keep the `+1` anyway: it costs one integer, and it is load-bearing the moment `add` validates
its index, or you extend the structure to answer `pre(n+1)`. But know *why* you are keeping
it, so you do not misdiagnose an unrelated bug as this one.

**M3. Using this for range *assign*.** `d` encodes additive deltas; "set `[l, r]` to `v`"
depends on the current values, which the difference representation does not expose. There is no
two-line fix — use Pattern 8.

**M4. Off-by-one in `pre`'s meaning.** `pre(k)` sums the first `k` elements. Writing
`k * b1.pre(k+1) - b2.pre(k+1)` "to include index k" breaks the derivation, because the `k` in
the formula must be the *same* `k` as the prefix length.

### 7. Interview variations

- **"Range add, range *min*."** Not two Fenwicks — min is not a group. Lazy segment tree with
  an add-tag on a min-aggregate (Pattern 8); the tag composes because
  `min(x+v, y+v) = min(x, y) + v`.
- **"Range multiply and range add, both, with range sum."** Lazy segment tree with a tag pair
  `(mul, add)` meaning `x ↦ mul·x + add`; composition is affine-function composition. Fenwicks
  cannot express it.
- **"Range add on a 2-D grid, submatrix sum."** The same expansion in two variables produces
  **four** BITs with weights `1, i, j, i·j`. Derivable, rarely worth writing.
- **"Why not just use a lazy segment tree?"** Correct answer: you should, unless constant
  factors matter — the two-BIT version is measured at ~5.5× faster in §0.4 and is much shorter,
  but it only handles additive updates on a group.

### 8. Practice — no solutions

**Entry ticket**
- 1109. Corporate Flight Bookings (difference array first — then see why no tree is needed)
- 370. Range Addition

**Core**
- 1893. Check if All the Integers in a Range Are Covered
- 2381. Shifting Letters II
- 1854. Maximum Population Year

**Stretch**
- 699. Falling Squares (then compare with Pattern 8)
- 2926. Maximum Balanced Subsequence Sum

---

## Pattern 4 — Fenwick descent: the k-th element in O(log n)

### 1. Intuition, no code

You have a Fenwick of **counts** — cell `v` holds how many copies of value `v` are present.
Question: what is the k-th smallest element? Equivalently: what is the smallest index `p` with
`pre(p+1) ≥ k`?

The obvious answer is binary search over `p`, calling `pre` each time: O(log n) probes ×
O(log n) per probe = **O(log²n)**. It works, and for `n = 10⁵` it is 289 operations instead of
17 — usually fine, occasionally the difference between AC and TLE.

The better answer uses the fact that the Fenwick's nodes are *already* a binary search tree
over prefix lengths. `t[2^L]` is the sum of the whole first half. `t[2^L + 2^{L-1}]` is the sum
of the next quarter. Walking the answer's bits from high to low, at each step you ask "does the
prefix of length `pos + 2^b` still fall short of `k`?" — and `t[pos + 2^b]` is exactly the
count in that block, already stored. If it falls short, move there and subtract; otherwise
stay. **One node read per bit, no nested queries: O(log n).**

This is the same *descent* idea as segment tree descent (Pattern 9) and as binary lifting: you
are constructing the answer one bit at a time, using a table that was built by doubling.

### 2. Recognition — how to spot it in an unseen problem

- "k-th smallest / k-th largest, **with insertions and deletions**"
- "median of a dynamic multiset" (k = (size+1)//2)
- "find the first position where the running total reaches `x`"
- "the m-th remaining element after deletions" — LC 1409's shape, and Josephus-style problems
- **Whenever you catch yourself writing `bisect`-style binary search whose predicate is a
  Fenwick prefix query**, this is the replacement.

**Looks applicable, is not:** *"k-th largest element in an array" (LC 215)*. One-shot, no
updates: `heapq.nlargest` or Quickselect, O(n) expected. Building a Fenwick to answer a single
k-th query is strictly worse. The pattern needs the multiset to *change*.

### 3. Minimal template, derived from the invariant

INV: *`t[j]` holds the count of elements whose rank lies in `(j − lowbit(j), j]` (1-indexed
ranks), all counts ≥ 0.*

Non-negativity is essential: the descent relies on `pre` being **non-decreasing** in `k`, which
holds iff no cell is negative. With a negative count the "does it fall short" test stops being
monotone and the walk can miss the answer.

Derivation. Let `pos` be the length of a prefix we have committed to, and `k` the remaining
count we still need beyond it. Invariant of the loop: *the answer's 1-indexed rank is in
`(pos, pos + 2^{b+1}]`, and `k` is the count still needed after `pos` elements.* Try to extend
by `2^b`: the count in `(pos, pos + 2^b]` is exactly `t[pos + 2^b]` — because `pos` is always a
multiple of `2^{b+1}` during the walk, so `lowbit(pos + 2^b) = 2^b`. If that count is `< k`,
the answer lies beyond, so commit (`pos += 2^b`, `k -= t[...]`); otherwise it lies within, so
do not move. Halve `2^b` and repeat.

At the end `pos` is the number of elements strictly before the answer, so the answer's 0-based
rank is `pos`.

```python
def bit_kth(bit, k):
    """0-based rank of the k-th smallest (k >= 1). Requires all counts >= 0."""
    pos = 0
    pw = 1 << bit.n.bit_length()               # a power of two >= n
    while pw:
        nxt = pos + pw
        if nxt <= bit.n and bit.t[nxt] < k:    # the block does not reach k: step over it
            pos = nxt
            k -= bit.t[nxt]
        pw >>= 1
    return pos                                  # == number of elements strictly before

def bit_lower_bound(bit, x):
    """smallest k with pre(k) >= x, via the same walk."""
    return bit_kth(bit, x) + 1

import random
random.seed(4)
for _ in range(400):
    n = random.randint(1, 40)
    cnt = [random.randint(0, 3) for _ in range(n)]
    b = bit_from_array(cnt)
    flat = []
    for i, c in enumerate(cnt):
        flat += [i] * c
    for k in range(1, len(flat) + 1):
        assert bit_kth(b, k) == flat[k - 1], (cnt, k)
print("Fenwick descent verified against the flattened multiset, 400 random count arrays")
```

`pw` starts at `1 << n.bit_length()`, which is ≥ n and a power of two; the `nxt <= bit.n` guard
makes the oversized first steps free. Starting at exactly `n` (not a power of two) would break
the "`pos` is a multiple of `2^{b+1}`" argument.

### 4. Worked example — an order-statistic multiset, verified

**a. Statement.** Support `insert(v)`, `erase(v)`, `count_less(v)`, and `kth(k)` (1-indexed) on
a multiset drawn from a known universe, each in O(log n).

**Thought process — what actually goes through your head, in order:**

1. What I want is `std::set` with order statistics, or Java's `TreeMap` plus a size field.
   Python has neither in the standard library, which is the whole reason this section exists.
   First question: do I know the universe in advance? For an offline problem, yes — and that is
   the cheap case.
2. **First idea:** `bisect.insort` on a list. `insert` is O(n) memmove, `kth` is O(1), and
   `count_less` is O(log n). Tempting, and honestly *correct*; the reason to reject it is only
   the constant crossing over at large n — measured at about n = 10⁴ in Part 6. For a CP
   problem with n = 2·10⁵ it is 3.6 s, which is a TLE. Rejected on measurement, not on
   principle.
3. **Second idea:** two heaps. That gives the *median* in O(1) but not an arbitrary k-th, and
   `erase` of an arbitrary value needs lazy deletion bookkeeping. Killed by the requirement for
   arbitrary `k`.
4. **The pattern becomes visible** when I write `kth` as "smallest prefix whose count reaches
   k" — that is a prefix-query predicate, which is the cue for descent. And `count_less` is a
   plain prefix query. So one Fenwick over the compressed universe does all four operations,
   three of them directly and the fourth by walking down the same tree.
5. Last decision: `bisect_left` vs `rank[...]` for `count_less(v)`. If `v` may not be in the
   universe, `rank[v]` raises; `bisect_left(xs, v)` is always defined and returns exactly the
   number of universe entries below `v`. Use bisect at the API boundary, the dict internally.

**b. Brute force.** A sorted list with `insort`/`pop`: O(n) per mutation. For `q` operations,
O(nq) memmove bytes — fast per byte, but quadratic.

**c. The key observation.** All four operations are questions about **prefix counts on the
value axis**, and a Fenwick answers prefix counts. `kth` looks different only until you phrase
it as "invert the prefix-count function", at which point the tree's own structure performs the
inversion.

**d. Derivation.** Compress the universe to ranks; keep counts in a Fenwick. `insert(v)` is
`add(rank[v], +1)`; `erase(v)` is `add(rank[v], −1)`; `count_less(v)` is
`pre(bisect_left(xs, v))`; `kth(k)` is `xs[bit_kth(k)]` by §3.

**e. Dry run.** Universe `xs = [10, 20, 30]`. Insert 20, 20, 10. Counts by rank: `[1, 2, 0]`.

`kth(2)`: `n = 3`, so `pw` starts at `1 << 2 = 4`.

| pw | pos | nxt = pos+pw | `nxt ≤ 3`? | `t[nxt]` | `t[nxt] < k`? | action | pos, k after |
|---|---|---|---|---|---|---|---|
| 4 | 0 | 4 | no | — | — | skip | 0, 2 |
| 2 | 0 | 2 | yes | `t[2] = 3` (ranks 1..2 → counts 1+2) | 3 < 2? no | stay | 0, 2 |
| 1 | 0 | 1 | yes | `t[1] = 1` (rank 1 → count 1) | 1 < 2? yes | step | 1, 1 |

`pos = 1`, so the answer is `xs[1] = 20` — and indeed the sorted multiset is `[10, 20, 20]`,
whose 2nd element is 20 ✓.

**f. Final code** (executed; cross-checked against a `bisect`-maintained sorted list on
500 random sequences of 120 operations):

```python
from bisect import bisect_left, bisect_right, insort

class OrderedMultiset:
    """order-statistic multiset over a known universe, stdlib only."""
    def __init__(self, universe):
        self.xs = sorted(set(universe))
        self.rank = {v: i for i, v in enumerate(self.xs)}
        self.m = len(self.xs)
        self.t = [0] * (self.m + 1)
        self.size = 0

    def _add(self, i, d):
        i += 1
        while i <= self.m:
            self.t[i] += d
            i += i & -i

    def _pre(self, k):
        s = 0
        while k > 0:
            s += self.t[k]
            k -= k & -k
        return s

    def insert(self, v):
        self._add(self.rank[v], 1); self.size += 1

    def erase(self, v):
        self._add(self.rank[v], -1); self.size -= 1

    def count_less(self, v):                     # strictly less than v
        return self._pre(bisect_left(self.xs, v))

    def count_le(self, v):
        return self._pre(bisect_right(self.xs, v))

    def kth(self, k):                            # 1-indexed
        pos, pw = 0, 1 << self.m.bit_length()
        while pw:
            nxt = pos + pw
            if nxt <= self.m and self.t[nxt] < k:
                pos = nxt; k -= self.t[nxt]
            pw >>= 1
        return self.xs[pos]


import random
random.seed(50)
for _ in range(500):
    universe = [random.randint(-15, 15) for _ in range(random.randint(1, 25))]
    ms = OrderedMultiset(universe)
    ref = []
    for _ in range(120):
        z = random.random()
        if z < 0.5 or not ref:
            v = random.choice(universe)
            ms.insert(v); insort(ref, v)
        elif z < 0.7:
            v = random.choice(ref)
            ms.erase(v); ref.pop(bisect_left(ref, v))
        else:
            v = random.randint(-16, 16)
            assert ms.count_less(v) == sum(1 for x in ref if x < v)
            assert ms.count_le(v) == sum(1 for x in ref if x <= v)
            if ref:
                k = random.randint(1, len(ref))
                assert ms.kth(k) == ref[k - 1], (ref, k, ms.kth(k))
print("OrderedMultiset verified against a sorted list, 500 x 120 operations")
```

**g. Complexity.** `insert`/`erase` **O(log m)** — one Fenwick update over `m` distinct values.
`count_less` **O(log m)** — one `bisect` plus one prefix query. `kth` **O(log m)** — one node
read per bit of `m`, no nested queries. Space **O(m)**.

### 5. Correctness / invariant proof

**Claim.** `bit_kth(k)` returns the number of elements strictly preceding the k-th smallest,
provided all counts are non-negative and `1 ≤ k ≤ total`.

*Loop invariant.* Before each iteration with block size `pw = 2^b`: (i) `pos` is a multiple of
`2^{b+1}`; (ii) `pre(pos)` elements have been accounted for, and `k` is the count still needed
beyond `pos`, i.e. the target's 1-indexed rank equals `pos + k`; (iii) `1 ≤ k`.

*Establishment.* Initially `pos = 0` (a multiple of everything) and `k` is the original `k`.

*Preservation.* `pos` is a multiple of `2^{b+1}` and hence of `2^b`, so
`lowbit(pos + 2^b) = 2^b`, which by INV makes `t[pos + 2^b]` exactly the count of elements with
rank in `(pos, pos + 2^b]`. If that count is `< k`, the target is beyond `pos + 2^b`, so moving
`pos` there and reducing `k` by that count re-establishes (ii); and the new `pos` is a multiple
of `2^b`, which is the required multiple for the next, smaller block. If the count is `≥ k`, the
target lies inside `(pos, pos + 2^b]`, so leaving `pos` alone is right, and `pos` remains a
multiple of `2^{b+1}` ⊇ multiple of `2^b`. (iii) is preserved because we only subtract counts
strictly less than `k`.

*Termination.* `pw` halves each iteration; after the `pw = 1` step, (ii) with `k ≥ 1` and the
knowledge that the target is within `(pos, pos+1]` forces the target's rank to be `pos + 1`,
i.e. `pos` elements precede it. ∎

*Why non-negativity is needed.* The step test compares a single block count against `k`. If
counts may be negative, `pre` is not monotone, and "this block does not reach `k`" no longer
implies "the target is beyond this block". The structure still stores sums correctly — it is
the *search* that becomes invalid.

### 6. Common mistakes, each with a concrete counterexample

**M1. Starting `pw` at `n` instead of a power of two.**

```python
def kth_bad(bit, k):
    pos, pw = 0, bit.n                              # BUG: n need not be a power of two
    while pw:
        nxt = pos + pw
        if nxt <= bit.n and bit.t[nxt] < k:
            pos = nxt; k -= bit.t[nxt]
        pw >>= 1
    return pos

b = bit_from_array([1, 1, 1, 1, 1, 1])              # six values, ranks 0..5
print("M1: kth_bad(6) =", kth_bad(b, 6), " correct", bit_kth(b, 6))
assert kth_bad(b, 6) == 6 and bit_kth(b, 6) == 5
```

**Universe of 6 singletons, ask for the 6th. Wrong output rank 6 — which is out of range, so
`xs[6]` raises `IndexError`. Right output rank 5.** With `pw = 6`, the very first step lands on
`pos = 6`; `pos` is no longer a multiple of the next block size, so `t[pos + pw]` stops meaning
what the proof requires and the walk cannot recover.

**M2. Using `<=` instead of `<` in the step test.** `t[nxt] <= k` steps over a block that
*exactly* reaches `k`, returning the element after the answer:

```python
def kth_le(bit, k):
    pos, pw = 0, 1 << bit.n.bit_length()
    while pw:
        nxt = pos + pw
        if nxt <= bit.n and bit.t[nxt] <= k:        # BUG: <= instead of <
            pos = nxt; k -= bit.t[nxt]
        pw >>= 1
    return pos

b = bit_from_array([1, 1, 1, 1])
print("M2: kth_le(1) =", kth_le(b, 1), " correct", bit_kth(b, 1))
assert kth_le(b, 1) == 1 and bit_kth(b, 1) == 0
```

**Four singletons, ask for the 1st. Wrong output rank 1. Right output rank 0.**

**M3. Running the descent on a tree with negative cells.** After an `erase` that takes a count
below zero (a bug elsewhere), `kth` silently returns nonsense rather than raising. Assert
non-negativity in debug builds if you can afford it.

**M4. Returning `pos` where the problem wants a value.** `bit_kth` returns a *rank*. Mapping
back through `xs` is the caller's job; forgetting it is a compile-clean, test-failing bug.

**M5. Off-by-one between "k-th (1-indexed)" and "index k (0-indexed)".** `kth(1)` is the
smallest. Any problem phrased "0-indexed k-th" needs `kth(k+1)`.

### 7. Interview variations

- **"Median with insertions only."** Two heaps is simpler and O(log n) — prefer it, and say why
  (no universe needed, less code). Reach for the Fenwick when deletions of arbitrary values are
  required.
- **"Sliding-window median."** Fenwick over compressed window values with `kth` gives
  O(n log n); `SortedList` gives the same with less code. Both beat two heaps with lazy
  deletion in clarity.
- **"k-th remaining after deletions"** (LC 1409, "queries on a permutation"): keep a Fenwick of
  1s over positions, `pre` gives how many survive before a position, `kth` finds the k-th
  survivor.
- **"Find the first prefix whose sum ≥ x, values non-negative."** The same walk, phrased as
  `bit_lower_bound`. This is the Fenwick analogue of segment tree descent (Pattern 9).
- **"What if values can be negative?"** The descent is invalid. Use a segment tree with a
  descent that tracks a running aggregate, or binary search + prefix query at O(log²n).

### 8. Practice — no solutions

**Entry ticket**
- 1394. Find Lucky Integer in an Array (a counting array — the degenerate case)
- 295. Find Median from Data Stream (do it with two heaps first)

**Core**
- 1409. Queries on a Permutation With Key
- 1649. Create Sorted Array through Instructions
- 480. Sliding Window Median

**Stretch**
- 315. Count of Smaller Numbers After Self (revisit with `kth` in mind)
- 2653. Sliding Subarray Beauty

---

## Pattern 5 — 2-D Fenwick

### 1. Intuition, no code

A Fenwick is "prefix aggregate with cheap point writes" in one dimension. Nest one inside
another and you get the same thing in two: `t[i][j]` is the sum of a **rectangle** whose height
is `lowbit(i)` and whose width is `lowbit(j)`.

The update walks rows with `i += lowbit(i)` and, for each row it lands on, walks columns with
`j += lowbit(j)`. The query does the same downward. Because the two walks are independent, the
cost is the product: O(log R · log C).

A 2-D **prefix** gives you `sum of rows [0, r) × cols [0, c)`. An arbitrary rectangle comes back
by inclusion–exclusion, exactly as in file 07's 2-D prefix sums — the same four-term formula,
just with `pre` now costing O(log R log C) instead of O(1).

### 2. Recognition — how to spot it in an unseen problem

- "a matrix, `update(row, col, val)`, and `sumRegion(r1, c1, r2, c2)`" — LC 308's literal shape
- grids up to about 1000 × 1000 with ~10⁵ mixed operations
- "count points inside a query rectangle, with points being inserted" — a 2-D dominance count,
  the natural generalisation of Pattern 2

**Looks applicable, is not:** *LC 304 Range Sum Query 2D — Immutable*. Immutable → 2-D prefix
sums, O(1) queries, file 07. **Also**: if updates only ever hit **whole rows** (or whole
columns), you do not need 2-D at all — keep one 1-D Fenwick per row and one over row totals.
Recognising that collapse is worth more than the 2-D code.

### 3. Minimal template, derived from the invariant

INV: *`t[i][j]` is the sum of `a[r][c]` over `i − lowbit(i) ≤ r < i` and `j − lowbit(j) ≤ c < j`
(1-indexed `i`, `j`).* This is the 1-D invariant applied once per axis, and every loop is the
1-D loop applied once per axis.

```python
class BIT2D:
    def __init__(self, R, C):
        self.R, self.C = R, C
        self.t = [[0] * (C + 1) for _ in range(R + 1)]

    def add(self, r, c, v):                       # a[r][c] += v, 0-indexed
        i = r + 1
        while i <= self.R:
            j = c + 1
            row = self.t[i]
            while j <= self.C:
                row[j] += v
                j += j & -j
            i += i & -i

    def pre(self, r, c):                          # sum over rows [0,r) x cols [0,c)
        s = 0
        i = r
        while i > 0:
            j = c
            row = self.t[i]
            while j > 0:
                s += row[j]
                j -= j & -j
            i -= i & -i
        return s

    def rect(self, r1, c1, r2, c2):               # inclusive corners
        return (self.pre(r2 + 1, c2 + 1) - self.pre(r1, c2 + 1)
                - self.pre(r2 + 1, c1) + self.pre(r1, c1))


import random
random.seed(4)
for _ in range(150):
    R, C = random.randint(1, 8), random.randint(1, 8)
    g = [[0] * C for _ in range(R)]
    t = BIT2D(R, C)
    for _ in range(80):
        if random.random() < 0.5:
            r, c, v = random.randrange(R), random.randrange(C), random.randint(-9, 9)
            g[r][c] += v; t.add(r, c, v)
        else:
            r1 = random.randrange(R); r2 = random.randrange(r1, R)
            c1 = random.randrange(C); c2 = random.randrange(c1, C)
            want = sum(g[i][j] for i in range(r1, r2 + 1) for j in range(c1, c2 + 1))
            assert t.rect(r1, c1, r2, c2) == want
print("2-D BIT verified elementwise on 150 random grids x 80 operations")
```

The inclusion–exclusion signs are `+ − − +` for the same reason as in file 07: subtracting the
two overlapping strips removes their shared corner twice, so it must be added back once.

### 4. Worked example — LC 308 Range Sum Query 2D — Mutable

**a. Statement.** `NumMatrix(matrix)`, `update(row, col, val)` (set), `sumRegion(r1, c1, r2,
c2)` (inclusive). Constraints: `m, n ≤ 200`, up to 5000 calls.

**Thought process — what actually goes through your head, in order:**

1. `m, n ≤ 200` means the grid has ≤ 40,000 cells, and there are ≤ 5000 calls. My first
   arithmetic: a full 2-D prefix rebuild after each update is 40,000 × 5000 = 2·10⁸ — too slow
   in Python but not by a huge margin. A naive per-query double loop is also ≤ 40,000 per query
   × 5000 = 2·10⁸. **Both naive options are the same cost**, which is a strong hint the intended
   answer beats both by a log factor.
2. **First idea:** keep 2-D prefix sums, rebuild on update. O(mn) per update. Rejected by the
   arithmetic above — and note the rebuild cost does not depend on *where* the update landed,
   which is the wasteful part.
3. **Second idea:** keep a **1-D prefix sum per row**. Then `update` is O(n) (fix one row's
   prefixes) and `sumRegion` is O(r2 − r1 + 1) (one subtraction per row). That is O(200) per
   operation — 10⁶ total, comfortably fast. This is genuinely a good answer, and in an
   interview I would offer it first: it is 10 lines and hits the constraints.
4. **The pattern becomes visible** only when I ask what happens at `m = n = 2000`. Then the
   row-prefix answer is 2000 per op and the 2-D Fenwick is `log 2000 × log 2000 ≈ 121`. The cue
   is the *product* structure: I want a structure that is logarithmic in **both** axes, and
   "logarithmic in one axis" is exactly what a Fenwick is — so nest it.
5. Detail I fix before coding: `update` **sets**, so I need the mirror matrix and a delta, same
   as LC 307. And `pre(r, c)` must mean "rows `[0, r)`, cols `[0, c)`" consistently, or the
   inclusion–exclusion signs will not line up.

**b. Brute force.** Double loop per query: O(mn) worst case per `sumRegion`, O(1) per `update`.
2·10⁸ cell reads at the limits.

**c. The key observation.** The 1-D Fenwick's guarantee — *each cell is in O(log n) stored
aggregates, each prefix is O(log n) aggregates* — composes across dimensions. Nesting gives
O(log m · log n) for both operations, and the composition is legal precisely because sums over
a rectangle factor as sums over rows of sums over columns.

**d. Derivation.** Apply the 1-D construction to the row axis, where each "element" is an entire
row's Fenwick. `add` walks the outer index and, at each stop, performs a 1-D `add` on that
row's tree. `pre` mirrors it. Rectangle queries use inclusion–exclusion, which is legal because
`+` is a group.

**e. Dry run.** 2 × 2 grid, all zeros. `add(0, 0, 5)` — 1-indexed `i` starts at 1, `j` at 1.

| outer i | inner j | write | next j | next i |
|---|---|---|---|---|
| 1 | 1 | `t[1][1] += 5` | 2 | — |
| 1 | 2 | `t[1][2] += 5` | 4 > C, stop | 2 |
| 2 | 1 | `t[2][1] += 5` | 2 | — |
| 2 | 2 | `t[2][2] += 5` | 4 > C, stop | 4 > R, stop |

All four cells hold 5, which is right: `t[2][2]` covers rows 1..2 × cols 1..2, and the only
nonzero cell is inside it. Then `pre(2, 2) = t[2][2] = 5` ✓, and
`rect(0,0,0,0) = pre(1,1) − pre(0,1) − pre(1,0) + pre(0,0) = 5 − 0 − 0 + 0 = 5` ✓.

**f. Final code** (executed; cross-checked against a naive matrix on 150 random grids):

```python
class NumMatrix2D:
    def __init__(self, matrix):
        self.R = len(matrix)
        self.C = len(matrix[0]) if self.R else 0
        self.a = [row[:] for row in matrix]
        self.bit = BIT2D(self.R, self.C)
        for r in range(self.R):
            for c in range(self.C):
                self.bit.add(r, c, matrix[r][c])          # O(RC log R log C) build

    def update(self, row, col, val):
        self.bit.add(row, col, val - self.a[row][col])
        self.a[row][col] = val

    def sumRegion(self, r1, c1, r2, c2):
        return self.bit.rect(r1, c1, r2, c2)


import random
random.seed(60)
for _ in range(150):
    R, C = random.randint(1, 7), random.randint(1, 7)
    m = [[random.randint(-9, 9) for _ in range(C)] for _ in range(R)]
    nm = NumMatrix2D(m)
    ref = [row[:] for row in m]
    for _ in range(60):
        if random.random() < 0.4:
            r, c, v = random.randrange(R), random.randrange(C), random.randint(-9, 9)
            ref[r][c] = v; nm.update(r, c, v)
        else:
            r1 = random.randrange(R); r2 = random.randrange(r1, R)
            c1 = random.randrange(C); c2 = random.randrange(c1, C)
            want = sum(ref[i][j] for i in range(r1, r2 + 1) for j in range(c1, c2 + 1))
            assert nm.sumRegion(r1, c1, r2, c2) == want
print("LC 308 verified against a naive matrix on 150 random grids")
```

**g. Complexity.** `update` and `sumRegion` **O(log R · log C)** — the outer loop runs ≤ log₂R
times and each iteration does a ≤ log₂C inner walk; `sumRegion` calls `pre` four times, a
constant factor. Build **O(RC log R log C)** as written; an O(RC) build exists (apply the 1-D
propagation trick along each axis in turn) and is worth knowing for large grids. Space
**O(RC)**.

### 5. Correctness / invariant proof

The 2-D invariant is the 1-D invariant applied twice, so correctness reduces to the 1-D proof
plus one observation: **the rectangle sum factors.**

`Σ_{r<R', c<C'} a[r][c] = Σ_{r<R'} (Σ_{c<C'} a[r][c])`. The inner sum is a 1-D prefix over
columns; the outer is a 1-D prefix over rows of those values. The nested loops compute exactly
that decomposition, and because each axis's node set is a disjoint cover of its prefix (Pattern
1's proof), the product of the two covers is a disjoint cover of the rectangle. No cell is
counted twice, none is missed.

Inclusion–exclusion for the general rectangle is the standard identity; it requires subtraction,
so again this is a group-only construction.

### 6. Common mistakes, each with a concrete counterexample

**M1. Sharing the inner loop variable across rows.** Writing `j` outside the outer loop leaves
it at its terminal value, so only the first row is updated:

```python
class BadBIT2D(BIT2D):
    def add(self, r, c, v):
        i, j = r + 1, c + 1                      # BUG: j initialised once, not per row
        while i <= self.R:
            while j <= self.C:
                self.t[i][j] += v
                j += j & -j
            i += i & -i

bb = BadBIT2D(4, 4)
bb.add(0, 0, 1)
print("M1: rect(0,0,0,0) =", bb.rect(0, 0, 0, 0), "(truth 1)   ",
      "rect(0,0,3,3) =", bb.rect(0, 0, 3, 3), "(truth 1)")
assert bb.rect(0, 0, 0, 0) == 1                  # the single-cell query happens to be right
assert bb.rect(0, 0, 3, 3) == 0                  # the whole-grid query is not
```

**Input: one `add(0,0,1)` on a 4×4 grid, then `sumRegion(0,0,3,3)`. Wrong output 0. Right
output 1.** After the first row's inner loop finishes, `j` is already past `C`, so rows 2, 3
and 4 receive nothing. Small queries that only touch row 1 keep working, which is exactly the
shape of bug that survives the sample test and dies on submission.

**M2. Mixing 0-indexed and 1-indexed in `pre`.** `pre(r, c)` here takes **counts**, not indices:
`pre(2, 2)` means "the first 2 rows and first 2 columns". Passing `r2, c2` directly instead of
`r2+1, c2+1` silently drops the last row and column of every query.

**M3. Building with `[[0] * (C+1)] * (R+1)`.** Every row is the *same list object*, so a write
to one row writes to all. Classic Python aliasing, and the symptom is that all rows are equal.

```python
bad = [[0] * 3] * 3
bad[0][0] = 7
print("M3: aliased rows ->", bad)
assert bad[1][0] == 7                            # writing row 0 wrote all rows
good = [[0] * 3 for _ in range(3)]
good[0][0] = 7
assert good[1][0] == 0
```

**M4. Using a 2-D Fenwick when updates hit whole rows.** Then a 1-D Fenwick over row totals plus
one per row is simpler and faster. Over-generalising costs a log factor and a lot of code.

### 7. Interview variations

- **"Range update, range query in 2-D."** Four Fenwicks with weights `1, i, j, i·j`, by the
  same expansion as Pattern 3 done in two variables. Rarely worth writing; mention that it
  exists.
- **"The grid is 10⁹ × 10⁹ with 10⁵ points."** Compress both axes (Part 4), or use a
  BIT-of-sorted-lists / offline sweep: sort queries by `x`, keep a 1-D BIT over `y`.
- **"Count points dominated by a query point"** — the same structure, but usually solved
  offline: sort by one coordinate, Fenwick over the other. Almost always simpler than 2-D.
- **"Add 1 to a whole submatrix, then read one cell."** 2-D difference array + 2-D Fenwick, the
  direct analogue of Pattern 3's first half.

### 8. Practice — no solutions

**Entry ticket**
- 304. Range Sum Query 2D — Immutable

**Core**
- 308. Range Sum Query 2D — Mutable
- 2536. Increment Submatrices by One

**Stretch**
- 1878. Get Biggest Three Rhombus Sums in a Grid
- 2132. Stamping the Grid

---

## Pattern 6 — The monotone Fenwick: prefix-min / prefix-max with one-directional updates

### 1. Intuition, no code

`min` has no inverse, so §0.3 says "segment tree". That is right for the *general* case — but
there is a real and useful special case where a Fenwick still works, and it is worth knowing
precisely where the boundary is, because people try this, it half-works, and the half that fails
is silent.

Redefine the node: `t[j] = min(a[j − lowbit(j)] … a[j − 1])`. The query loop
`k -= lowbit(k)` is unchanged and still correct, because it is still an **exact disjoint cover**
of the prefix, and taking a running `min` over a disjoint cover is exactly the prefix min.

The update is where it breaks — and where it does not. If `a[i]` **decreases** to `v`, every
node containing `i` needs `t[j] = min(t[j], v)`, which is O(1) per node. If `a[i]`
**increases**, a node whose stored min *was* `a[i]` must be recomputed from the other elements
of its block — and those were never stored anywhere. A segment tree can recompute a node from
its two children; a Fenwick node has no children.

So: **a Fenwick works for prefix-min under decrease-only updates, and for prefix-max under
increase-only updates.** That is a monotone workload, and it is precisely the shape of a whole
family of DP problems, where `dp[v]` only ever improves.

### 2. Recognition — how to spot it in an unseen problem

- a DP of the form `dp[i] = 1 + max{ dp[j] : key(j) < key(i) }`, i.e. **prefix-max over a value
  axis** — LIS and its relatives
- "the best answer achievable with a value below `x`", where answers only improve as you scan
- any "chmin/chmax at a point, query a prefix extreme" workload where the point updates are
  monotone in one direction

**Looks applicable, is not:** *"support `update(i, val)` (assign) and `maxRange(l, r)`"*. Two
independent reasons it fails: (a) `update` is an **assignment**, so a value can go down, and a
max-Fenwick cannot recover; (b) the query is an arbitrary **range**, not a prefix, and there is
no subtraction. Either one alone sends you to Pattern 7.

**Also looks applicable, is not:** *LC 2407 Longest Increasing Subsequence II*, where the
transition is `dp[i] = 1 + max{dp[j] : nums[i] − k ≤ nums[j] < nums[i]}`. The updates are
monotone (max only grows), so half the conditions hold — but the query is a **range**
`[nums[i] − k, nums[i] − 1]`, not a prefix. A max-Fenwick cannot answer it; that problem is a
max segment tree. Only when `k` is unbounded (plain LIS) does the range become a prefix and this
pattern apply.

### 3. Minimal template, derived from the invariant

INV: *`t[j] = min` over the block `(j − lowbit(j), j]` of the current array*, **maintained only
under decreasing point updates**.

The query derivation is identical to Pattern 1's (the cover is the same disjoint decomposition);
only the combining operator changes from `+` to `min`, and the identity from `0` to `+∞`. The
update derivation is where the two diverge: Pattern 1 could apply a *delta* to each covering
node because `+` has an inverse; here we can only apply a *chmin*, which is correct exactly when
the new value is smaller than the old.

```python
class MinBIT:
    """prefix-min with DECREASE-ONLY point updates. Mirror it for max/increase-only."""
    INF = float('inf')

    def __init__(self, n):
        self.n = n
        self.t = [MinBIT.INF] * (n + 1)          # identity for min

    def chmin(self, i, v):                        # a[i] = min(a[i], v)
        i += 1
        while i <= self.n:
            if v < self.t[i]:                     # absorb; no delta, no inverse needed
                self.t[i] = v
            i += i & -i

    def pre_min(self, k):                         # min of a[0 .. k-1]
        m = MinBIT.INF
        while k > 0:
            m = min(m, self.t[k])                 # same disjoint cover as Pattern 1
            k -= k & -k
        return m


import random
random.seed(6)
for _ in range(300):
    n = random.randint(1, 30)
    a = [MinBIT.INF] * n                          # the reference starts where the tree does
    mb = MinBIT(n)
    for _ in range(80):
        i, v = random.randrange(n), random.randint(0, 10 ** 6)
        if v < a[i]:                              # only ever decrease
            a[i] = v
            mb.chmin(i, v)
        k = random.randint(1, n)
        assert mb.pre_min(k) == min(a[:k])
print("MinBIT verified against a naive prefix min, decrease-only, 300 x 80 operations")
```

The mirror image — `chmax` and `pre_max`, identity `-inf` — is the one you will actually use,
because DP answers grow.

### 4. Worked example — LC 300 Longest Increasing Subsequence in O(n log n), via a max-Fenwick

**a. Statement.** Return the length of the longest strictly increasing subsequence of `nums`.
Constraints: `1 ≤ n ≤ 2500`, `−10⁴ ≤ nums[i] ≤ 10⁴` (the classic follow-up asks for
O(n log n)).

**Thought process — what actually goes through your head, in order:**

1. The O(n²) DP is `dp[i] = 1 + max{dp[j] : j < i, nums[j] < nums[i]}` (file 24 derives why the
   state must be "ending at `i`"). Looking at that line, the inner `max` is over *all earlier
   indices with a smaller value* — and "earlier index" is handled for free if I process in index
   order. So what is left is **max over all stored entries with value < nums[i]**, which is a
   prefix-max on the value axis. That is the same reframing as Pattern 2, with `max` instead of
   `count`.
2. **First idea:** patience sorting — keep `tails[len]` = the smallest possible tail of an
   increasing subsequence of length `len`, and `bisect_left` each element into it. O(n log n),
   ten lines, no data structure. **This is the right answer** and I would write it in an
   interview without hesitation.
3. **So why the Fenwick?** Because patience sorting is a specialised trick that does not
   generalise: change the problem to "maximum *sum* increasing subsequence", or "longest
   increasing subsequence with values within `k`", and the `tails` array stops working while the
   prefix-max formulation adapts by changing one line. The Fenwick version is the *general*
   solution; patience sorting is the specialised one. Knowing which is which is the point.
4. **The check that makes the Fenwick legal**, and the reason this example is in Pattern 6 and
   not Pattern 7: every update is `chmax(rank, dp[i])`, and `dp` values only ever *improve* at a
   given rank as more elements are processed — I never lower a stored maximum. Monotone updates,
   prefix query. Both conditions hold, so the crippled structure is enough, and it is shorter and
   faster than a segment tree.
5. Last detail: **strictly** increasing means I must query ranks `0 … rank[nums[i]] − 1`, i.e.
   `pre_max(rank[nums[i]])` under the "first k cells" convention — the same off-by-one discipline
   as LC 315. For *non-strictly* increasing it would be `pre_max(rank + 1)`, and I would have to
   query before inserting to avoid using `nums[i]` as its own predecessor.

**b. Brute force.** The O(n²) DP: 6.25·10⁶ at n = 2500, which passes — so this is an
*improvement*, not a rescue. At n = 10⁵ (the CP version) O(n²) is 10¹⁰ and does not.

**c. The key observation.** The inner `max` scans a set that only grows by one element per outer
step, and the condition on it is a comparison. Same shape as Pattern 2, so the same fix: put the
values on a compressed axis and let a Fenwick answer the prefix extreme.

**d. Derivation.** Compress `nums` to ranks. Keep a max-Fenwick over ranks, initially `−∞`
everywhere (represented as 0, since all lengths are ≥ 1). Sweep `i` left to right with
INV: *the tree holds, at rank `r`, the maximum `dp[j]` over all `j < i` with
`rank[nums[j]] = r`.* Then

```
best  = pre_max(rank[nums[i]])       # over ranks strictly below -> strictly smaller values
dp_i  = best + 1
chmax(rank[nums[i]], dp_i)           # restore INV for i+1
```

and the answer is the largest `dp_i`.

**e. Dry run** on `nums = [10, 9, 2, 5, 3, 7]` (answer 3: `2, 3, 7` — or `2, 5, 7`).

`xs = [2, 3, 5, 7, 9, 10]`, so `rank = {2:0, 3:1, 5:2, 7:3, 9:4, 10:5}`.

| i | nums[i] | rank | `pre_max(rank)` | dp_i | tree after `chmax` (by rank) |
|---|---|---|---|---|---|
| 0 | 10 | 5 | 0 (nothing below) | 1 | `{5: 1}` |
| 1 | 9 | 4 | 0 | 1 | `{4: 1, 5: 1}` |
| 2 | 2 | 0 | 0 | 1 | `{0: 1, 4: 1, 5: 1}` |
| 3 | 5 | 2 | 1 (the 2) | 2 | `{0:1, 2:2, 4:1, 5:1}` |
| 4 | 3 | 1 | 1 (the 2) | 2 | `{0:1, 1:2, 2:2, …}` |
| 5 | 7 | 3 | 2 (the 5 or the 3) | 3 | `{…, 3:3, …}` |

`max(dp) = 3` ✓. Row 4 is the instructive one: `pre_max(1)` sees only rank 0, correctly
excluding the 5 at rank 2, because 5 is not smaller than 3.

**f. Final code** (executed; cross-checked against the O(n²) DP on 1500 random arrays):

```python
class MaxBIT:
    """prefix-max with INCREASE-ONLY updates. Values assumed >= 0 (0 is the identity)."""
    __slots__ = ('n', 't')

    def __init__(self, n):
        self.n = n
        self.t = [0] * (n + 1)

    def chmax(self, i, v):
        i += 1
        while i <= self.n:
            if v > self.t[i]:
                self.t[i] = v
            i += i & -i

    def pre_max(self, k):                          # max over a[0 .. k-1]; 0 if empty
        m = 0
        while k > 0:
            if self.t[k] > m:
                m = self.t[k]
            k -= k & -k
        return m


def lengthOfLIS(nums):
    xs = sorted(set(nums))
    rank = {v: i for i, v in enumerate(xs)}
    bit = MaxBIT(len(xs))
    best = 0
    for v in nums:
        r = rank[v]
        cur = bit.pre_max(r) + 1                   # strictly smaller values only
        bit.chmax(r, cur)
        if cur > best:
            best = cur
    return best


def lengthOfLIS_n2(nums):
    if not nums: return 0
    dp = [1] * len(nums)
    for i in range(len(nums)):
        for j in range(i):
            if nums[j] < nums[i] and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
    return max(dp)


import random
random.seed(66)
for _ in range(1500):
    a = [random.randint(-8, 8) for _ in range(random.randint(0, 14))]
    assert lengthOfLIS(a) == lengthOfLIS_n2(a), a
assert lengthOfLIS([10, 9, 2, 5, 3, 7, 101, 18]) == 4
assert lengthOfLIS([7, 7, 7, 7]) == 1              # strictly increasing: duplicates do not chain
assert lengthOfLIS([]) == 0
print("LC 300 via max-Fenwick verified against the O(n^2) DP on 1500 random arrays")
```

**g. Complexity.** Time **O(n log n)** — the compression sort is O(n log n), then each of the
`n` elements does one O(log n) prefix query and one O(log n) update. Space **O(n)** — the
universe and the tree.

### 5. Correctness / invariant proof

*The query is correct.* Pattern 1's proof that `k -= lowbit(k)` enumerates an exact **disjoint**
partition of the prefix does not mention `+` at all — it is a statement about index sets. So the
same cover works for `min`/`max`, and combining a disjoint cover with an associative operator
gives the aggregate. (Note: `min` is also idempotent, so even an *overlapping* cover would be
fine here — which is why Pattern 11's sparse table exists for the static case.)

*The update is correct under monotone changes.* If `a[i]` drops to `v`, then for every node `j`
covering `i`, the block's new min is `min(old_min, v)` — because the only element that changed
got smaller, and every other element is unchanged. `chmin` computes exactly that. ∎

*The update is incorrect otherwise.* Suppose `a[i]` rises from `v` to `w > v`, and some node `j`
covering `i` had `t[j] = v`. The correct new `t[j]` is `min(w, min of the block's other
elements)`, and the second term is not recoverable from `t[j]`, from `t`'s other cells, or from
anything else the structure stores — different arrays with identical Fenwick states can have
different answers. So no update rule on this representation can be correct.

*Why LC 300 satisfies the precondition.* `bit.chmax(r, cur)` is called with `cur = 1 + prefix
max`, and the tree's stored values never decrease over the sweep because `chmax` only raises
them. So every update is an increase or a no-op. ∎

### 6. Common mistakes, each with a concrete counterexample

**M1. Using it when a value can move the wrong way.** This is the whole point of the pattern:

```python
mb = MinBIT(4)
for i, v in enumerate([5, 1, 7, 9]):
    mb.chmin(i, v)
assert mb.pre_min(4) == 1
mb.chmin(1, 8)                                     # "set a[1] = 8" -- an INCREASE
print("M1: after 'a[1] = 8', pre_min(4) reports", mb.pre_min(4), " truth", min([5, 8, 7, 9]))
assert mb.pre_min(4) == 1                          # WRONG: should be 5
```

**Input `[5,1,7,9]`, then `a[1] = 8`. Wrong output `min = 1`. Right output `min = 5`.** The 1
lives in `t[2]` and `t[4]`, and nothing in the structure records which elements those nodes
covered, so nothing can restore them. **There is no fix — use a segment tree (Pattern 7).**

**M2. Asking it for a range instead of a prefix.** `pre_min(r+1)` and `pre_min(l)` cannot be
combined; §0.3's `[0,5,9]` versus `[0,5,3]` is the counterexample. (A pair of Fenwicks, one
indexed from each end, answers arbitrary ranges in O(log²n) — but a segment tree is shorter and
faster, so this is trivia rather than technique.)

**M3. The wrong identity.** For `min` it is `+∞`; for `max` over possibly-negative values it is
`−∞`, not 0. `MaxBIT` above uses 0 legitimately because LIS lengths are ≥ 0 — change the
aggregate to "maximum sum" with negative numbers and 0 becomes a wrong answer that looks
plausible.

**M4. Non-strict versus strict.** `pre_max(rank[v])` excludes `v` itself (strictly increasing);
`pre_max(rank[v] + 1)` includes it (non-decreasing). On `[7,7,7,7]` the strict version gives 1
and the non-strict gives 4. Both are right answers to different questions; picking the wrong one
is silent.

### 7. Interview variations

- **"Maximum-sum increasing subsequence."** Identical code with `cur = pre_max(r) + nums[i]`.
  Note the values can be negative, so the identity must be handled deliberately.
- **"LIS where consecutive values differ by at most k"** (LC 2407) — the query becomes a
  *range* max, so this pattern dies and you need a max segment tree (Pattern 7).
- **"Longest increasing *pair* / 2-D LIS"** ("both coordinates increase") — sort by one
  coordinate with a tie-break, then run this pattern on the other. The tie-break direction is
  the whole difficulty.
- **"Count the LIS's, not just its length"** (LC 673) — the node becomes `(best_length, count)`
  and the merge is "keep the max, sum the counts at the max". That merge is associative but
  **not** monotone-safe in the Fenwick sense; use a segment tree.
- **"Why not patience sorting?"** Because it does not generalise. Say that, then write patience
  sorting anyway if the problem is literally LC 300.

### 8. Practice — no solutions

**Entry ticket**
- 300. Longest Increasing Subsequence (write patience sorting first, then this)

**Core**
- 354. Russian Doll Envelopes
- 1626. Best Team With No Conflicts
- 2926. Maximum Balanced Subsequence Sum

**Stretch**
- 2407. Longest Increasing Subsequence II (note where this pattern stops and Pattern 7 starts)
- 1187. Make Array Strictly Increasing

---

# Part 2 — Segment trees

## Pattern 7 — The iterative bottom-up segment tree (point update, range query)

### 1. Intuition, no code

A Fenwick's blocks are chosen so that prefixes are cheap. A segment tree's blocks are chosen so
that **every node can be recomputed from its two children**, which is what buys you two things
a Fenwick cannot have: (a) arbitrary associative merges, because you never subtract; and (b)
point updates that *increase* a min, because a node's value is rebuilt from its children rather
than absorbed irreversibly.

The layout that matters in practice is the flat one. Put the `n` leaves at positions
`t[n] … t[2n−1]`, and let every internal node be `t[i] = merge(t[2i], t[2i+1])`. Node 1 is the
root. There is no `4n` array, no recursion, no explicit `(l, r)` bookkeeping.

```
n = 5, tree array of size 10                t[1]
                                       /            \
                                  t[2]                t[3]
                                /      \             /     \
                            t[4]      t[5]        t[6]     t[7]
                           /    \     a[0]        a[1]     a[2]
                        t[8]   t[9]
                        a[3]   a[4]
```

The **leaves** are always in array order (`t[n + i] = a[i]`), but for `n` not a power of two the
**internal nodes can span a wrap-around**: here `t[2]` covers `{a[3], a[4], a[0]}`, and `t[1]`
is therefore the aggregate of a *rotation* of the array, not of the array. That looks alarming
and is harmless *for queries*, because the query loop walks outward from both ends and never
consumes a wrapped node whole — §6's M6 demonstrates both halves of that claim. It is **not**
harmless for the *descent* in Pattern 9, which is exactly why that pattern pads `n` up to a
power of two.

The query on `[l, r)` starts at the two leaf positions `l + n` and `r + n` and walks up. At
each level: if `l` is a **right** child (`l & 1`), then its parent covers cells to the left of
`l` which are outside the range, so `t[l]` must be taken now and `l` advanced. Symmetrically
for `r`. Then both indices move up a level. Each level contributes at most two nodes, so a
query touches at most `2⌈log₂n⌉` nodes.

### 2. Recognition — how to spot it in an unseen problem

The signature is **point update + range query with a non-invertible merge**:

- range **min/max/gcd** with updates
- "the maximum subarray sum inside `[l, r]`, with point updates" — a custom node
- "the number of times the running maximum changes in `[l, r]`" — a custom merge
- matrix products, "leftmost index with property P in `[l, r]`", "min and how many times it
  occurs"

If the merge is plain `+`, prefer a Fenwick: same asymptotics, half the code, and measured
~1.8× faster in §0.4. Choosing a segment tree for a sum problem is not wrong, but in an
interview it invites
"could you do it with less machinery?", and the answer is yes.

**Looks applicable, is not:** *LC 53 Maximum Subarray*. A segment tree with the
`(total, prefix, suffix, best)` node genuinely solves it, and people who have just learned
segment trees reach for it. But the array is static and the query is the whole array, so Kadane
is O(n) time and O(1) space. The segment tree becomes the right answer only when the problem
adds *point updates and arbitrary ranges* — which is exactly LC 53's follow-up in some
interview rooms, and is worth having ready as "and here's what changes if you make it mutable".

### 3. Minimal template, derived from the invariant

INV: *for every internal node `i` in `1 … n−1`, `t[i] = op(t[2i], t[2i+1])`; for every
`i` in `n … 2n−1`, `t[i]` is the array element `a[i − n]`.*

**Why the update loop is `i >>= 1` until 0.** Changing a leaf invalidates exactly its
ancestors, and the ancestors of `i` are `i>>1, i>>2, …, 1`. Recompute each from its children —
which are already correct, because we move strictly upward. That is ⌈log₂n⌉ + 1 merges.

**Why the query loop is what it is.** Maintain the invariant *"the answer for the not-yet-
covered part of `[l, r)` is what remains, and `resl`/`resr` hold the already-covered prefix and
suffix of the range, in order."* At a given level, `l` and `r` are node indices with `[l, r)`
being the remaining span in that level's units.

- If `l` is odd, `l` is a **right child**. Its parent also covers `l−1`, which is *outside* the
  range. So the parent is unusable and `t[l]` must be consumed here: `resl = op(resl, t[l])`,
  then `l += 1`.
- If `l` is even, its parent covers exactly `l` and `l+1`, both inside the range (since
  `l + 1 < r` is implied when the loop continues), so defer to the parent.
- Symmetrically, if `r` is odd then `r−1` is a right child whose sibling `r−2`… more simply:
  the half-open end `r` odd means the node `r−1` is the last inside the range and its parent
  would overshoot, so `r -= 1; resr = op(t[r], resr)`.
- Then `l >>= 1; r >>= 1`, and stop when `l >= r`.

**Why two accumulators.** `resl` collects nodes in increasing position order and `resr` in
decreasing order, so the final answer is `op(resl, resr)` with `resl` on the left. With a single
accumulator the operands interleave in the wrong order — invisible for `+`, `min`, `max`, fatal
for concatenation or matrix product. §6 has the concrete failure.

```python
class SegTree:
    """point assign + range query over any associative op with identity e."""
    __slots__ = ('n', 'op', 'e', 't')

    def __init__(self, a, op, e):
        self.n = len(a)
        self.op, self.e = op, e
        self.t = [e] * self.n + list(a)             # leaves at [n, 2n)
        for i in range(self.n - 1, 0, -1):          # build bottom-up: children before parents
            self.t[i] = op(self.t[i << 1], self.t[i << 1 | 1])

    def set(self, i, v):                            # a[i] = v
        i += self.n
        self.t[i] = v
        i >>= 1
        while i:                                    # recompute exactly the ancestors
            self.t[i] = self.op(self.t[i << 1], self.t[i << 1 | 1])
            i >>= 1

    def get(self, i):
        return self.t[i + self.n]

    def query(self, l, r):                          # HALF-OPEN [l, r)
        resl, resr = self.e, self.e
        l += self.n
        r += self.n
        while l < r:
            if l & 1:                               # l is a right child: take it now
                resl = self.op(resl, self.t[l]); l += 1
            if r & 1:                               # r-1 is the last node inside
                r -= 1; resr = self.op(self.t[r], resr)
            l >>= 1
            r >>= 1
        return self.op(resl, resr)                  # left part, then right part
```

Verified against a naive reference for four different merges, on non-power-of-two sizes:

```python
import random
from math import gcd

random.seed(10)
CASES = [(lambda x, y: x + y, 0),
         (min, float('inf')),
         (max, float('-inf')),
         (gcd, 0)]
for op, e in CASES:
    for _ in range(200):
        n = random.randint(1, 30)
        a = [random.randint(0, 50) for _ in range(n)]
        st = SegTree(a, op, e)
        for _ in range(120):
            if random.random() < 0.4:
                i, v = random.randrange(n), random.randint(0, 50)
                a[i] = v; st.set(i, v)
            else:
                l = random.randrange(n + 1); r = random.randrange(l, n + 1)
                want = e
                for x in a[l:r]:
                    want = op(want, x)
                assert st.query(l, r) == want, (a, l, r)
print("iterative segment tree verified for sum/min/max/gcd on 800 random runs")
```

**Richer nodes: the same 15 lines.** Only `op` and `e` change. "Maximum subarray sum in a
range" needs a node `(total, best_prefix, best_suffix, best)`:

```python
NEG = float('-inf')
def mss_merge(L, R):
    lt, lp, ls, lb = L
    rt, rp, rs, rb = R
    return (lt + rt,
            max(lp, lt + rp),                       # best prefix: all of L, then R's prefix
            max(rs, rt + ls),                       # best suffix: all of R, then L's suffix
            max(lb, rb, ls + rp))                   # best: inside L, inside R, or crossing
MSS_E = (0, NEG, NEG, NEG)                          # identity: empty segment
leaf = lambda v: (v, v, v, v)

def max_subarray_bruteforce(a):
    best = NEG
    for i in range(len(a)):
        s = 0
        for j in range(i, len(a)):
            s += a[j]; best = max(best, s)
    return best

random.seed(11)
for _ in range(400):
    n = random.randint(1, 20)
    a = [random.randint(-9, 9) for _ in range(n)]
    st = SegTree([leaf(v) for v in a], mss_merge, MSS_E)
    for _ in range(30):
        if random.random() < 0.4:
            i, v = random.randrange(n), random.randint(-9, 9)
            a[i] = v; st.set(i, leaf(v))
        else:
            l = random.randrange(n); r = random.randrange(l + 1, n + 1)
            assert st.query(l, r)[3] == max_subarray_bruteforce(a[l:r]), (a, l, r)
print("max-subarray-sum segment tree verified on 400 random runs (LC 53, made mutable)")
```

The identity `(0, −∞, −∞, −∞)` is the empty segment: total 0, and no non-empty subarray, so
every "best" is −∞. Getting the identity right is most of the difficulty with custom merges —
if `op(e, x) != x` for some reachable `x`, queries that hit the identity path are wrong.

### 4. Worked example — LC 307 again, but with `max`

There is no famous LeetCode problem that is *only* a point-update range-max segment tree
(LC 307's mutable-max variant is the interview version), so the worked example is that variant,
which is what an interviewer actually asks after LC 307.

**a. Statement.** `NumArray(nums)`; `update(i, val)` sets `nums[i] = val`;
`maxRange(l, r)` returns `max(nums[l..r])`. Same constraints as LC 307:
`n ≤ 3·10⁴`, `3·10⁴` calls.

**Thought process — what actually goes through your head, in order:**

1. My first move is to reuse LC 307's Fenwick, because the shape is identical: point write,
   range read, interleaved. I get as far as `maxRange = max(pre(r+1), pre(l))` before noticing
   that sentence is meaningless — `pre` for max would be a *prefix* max, and §0.3 showed two
   arrays with identical prefix maxima and different range maxima. So it is not that my formula
   is slightly off; there is no formula. Killed, and this is the single most valuable rejection
   in the file: **"no inverse" is a hard wall, not an inconvenience.**
2. **Second idea:** keep a Fenwick-for-max with `chmax` on update. It works while values only
   grow; the moment `update` lowers a value, a node holding the old maximum cannot recover
   (Pattern 6's M1, verbatim). Killed — and note the failure is silent, which is
   what makes it dangerous rather than merely wrong.
3. **The observation that fixes it:** the reason the Fenwick cannot recover is that a node's
   block is *not* the union of other stored blocks — `t[4]` covers positions 1..4 but `t[3]`
   covers only position 3, so there is no way to rebuild `t[4]` from stored values alone. If
   instead every node's block were exactly the union of *two* stored blocks, a node could always
   be rebuilt in O(1). That constraint forces a **binary tree over the array**, which is the
   segment tree. The cue is "I need to recompute a node, not just adjust it."
4. **The pattern becomes visible** at that point, and the rest is mechanical: `op = max`,
   `e = −∞`, one `set`, one `query`.
5. Last check: is `max` associative? Yes. Does it have an identity in the value domain?
   `−∞` — and in Python `float('-inf')` compares correctly against ints, so no sentinel
   gymnastics. (If values were unbounded Python ints and I wanted to stay integral, I would use
   `min(nums) − 1` or handle the empty case explicitly.)

**b. Brute force.** `max(nums[l:r+1])` per query: O(n) each, O(nq) = 9·10⁸ comparisons.

**c. The key observation.** Storing aggregates whose blocks *nest as a binary tree* makes every
node recomputable from two children in O(1), so a point write costs one root-to-leaf path of
merges, and a range read costs the ≤ 2 nodes per level of the canonical cover.

**d. Derivation.** §3, with `op = max` and `e = −∞`.

**e. Dry run.** `nums = [1, 3, 2, 5]`, `n = 4`, tree size 8. Leaves `t[4..7] = [1, 3, 2, 5]`.

Build: `t[3] = max(t[6], t[7]) = max(2, 5) = 5`; `t[2] = max(t[4], t[5]) = max(1, 3) = 3`;
`t[1] = max(3, 5) = 5`.

`query(1, 3)` — half-open, so elements `nums[1], nums[2]` = 3, 2:

| step | l | r | `l & 1` | action | `r & 1` | action | resl | resr |
|---|---|---|---|---|---|---|---|---|
| enter | 5 | 7 | 1 | take `t[5] = 3`, l→6 | 1 | r→6, take `t[6] = 2` | 3 | 2 |
| shift | 3 | 3 | — | loop ends (`l >= r`) | — | — | 3 | 2 |

Answer `max(3, 2) = 3` ✓.

`set(3, 0)`: leaf `t[7] = 0`; `t[3] = max(t[6], t[7]) = max(2, 0) = 2`;
`t[1] = max(t[2], t[3]) = max(3, 2) = 3`. Now `query(0, 4) = 3` ✓ — the maximum **decreased**,
which is exactly what the Fenwick could not do.

**f. Final code** (executed; cross-checked against `max()` over the slice on 400 random runs):

```python
class MutableMax:
    def __init__(self, nums):
        self.st = SegTree(list(nums), max, float('-inf'))
    def update(self, i, val):
        self.st.set(i, val)
    def maxRange(self, l, r):                       # INCLUSIVE, as LeetCode states it
        return self.st.query(l, r + 1)              # convert to the half-open internal API

import random
random.seed(12)
for _ in range(400):
    n = random.randint(1, 30)
    a = [random.randint(-50, 50) for _ in range(n)]
    mm = MutableMax(a)
    for _ in range(80):
        if random.random() < 0.4:
            i, v = random.randrange(n), random.randint(-50, 50)
            a[i] = v; mm.update(i, v)
        else:
            l = random.randrange(n); r = random.randrange(l, n)
            assert mm.maxRange(l, r) == max(a[l:r + 1])
print("mutable range-max verified against max() over the slice, 400 x 80 operations")
```

**g. Complexity.** `update` **O(log n)** — one leaf write plus ⌈log₂n⌉ merges up the ancestor
chain. `maxRange` **O(log n)** — the loop halves `l` and `r` each iteration and does ≤ 2 merges
per iteration, so ≤ 2⌈log₂n⌉ merges. Build **O(n)** — one merge per internal node, and there
are `n−1` of them. Space **O(n)** — exactly `2n` cells.

### 5. Correctness / invariant proof

*Build.* The loop runs `i` from `n−1` down to 1, so when `t[i]` is computed both `t[2i]` and
`t[2i+1]` have already been assigned (their indices are `> i`). INV holds on exit.

*`set`.* Only the leaf `i + n` and its ancestors can violate INV. The loop recomputes exactly
those, bottom-up, so each recomputation reads already-restored children. INV holds on exit.

*`query`.* Claim: the loop's node set is a **disjoint cover of `[l, r)` in array positions**,
consumed left to right into `resl` and right to left into `resr`.

Represent the loop state as `[l, r)` in the units of the current level. Initially those units
are single array cells, and each `>>= 1` doubles the unit size while halving the indices, which
preserves *"the union of the not-yet-consumed nodes is exactly the not-yet-covered part of the
original range."* The two `if`s consume the boundary node precisely when its parent would
overshoot the range: `l & 1` means `l` is a right child, so its parent also covers `l−1`, which
is below the range; `r & 1` means the half-open end sits mid-parent, so `r−1` is the last node
inside. Everything else is deferred to the parent level, where the invariant still holds because
the remaining span is exactly `[l>>1, r>>1)` in the parent's units.

Disjointness: a node is consumed only once (the index moves immediately after), and consumed
nodes at different levels are disjoint because the deferred span shrinks past them.

Order: every node consumed into `resl` lies to the left of every node still pending, and every
node consumed into `resr` lies to the right; so appending on the left of `resr` and on the right
of `resl` keeps both accumulators contiguous and correctly ordered, and `op(resl, resr)` is the
whole range in order. This is exactly the step that fails with a single accumulator. ∎

*Why associativity is enough.* Nothing in the argument subtracts, and nothing re-merges an
already-merged element. Commutativity is never used — provided the two accumulators are kept.

### 6. Common mistakes, each with a concrete counterexample

**M1. One accumulator with a non-commutative merge.**

```python
def query_one_accumulator(st, l, r):
    res = st.e
    l += st.n; r += st.n
    while l < r:
        if l & 1:
            res = st.op(res, st.t[l]); l += 1
        if r & 1:
            r -= 1; res = st.op(res, st.t[r])        # BUG: appends the RIGHT part on the right
        l >>= 1; r >>= 1
    return res

concat = lambda x, y: x + y
st = SegTree(list('abcd'), concat, '')
print("M1: one accumulator gives", repr(query_one_accumulator(st, 0, 3)),
      " correct", repr(st.query(0, 3)))
assert query_one_accumulator(st, 0, 3) == 'cab'
assert st.query(0, 3) == 'abc'
```

**Input `"abcd"`, query `[0, 3)`. Wrong output `"cab"`. Right output `"abc"`.** Invisible for
sum/min/max, fatal for concatenation, matrix products, and any "leftmost/rightmost" node.

**M2. Half-open versus inclusive.** The template's `query(l, r)` excludes `r`. LeetCode states
ranges inclusively. Mixing them drops the last element of every query:

```python
st = SegTree([1, 2, 3, 4], max, float('-inf'))
assert st.query(1, 3) == 3                          # elements 2, 3
assert st.query(1, 4) == 4                          # elements 2, 3, 4
print("M2: half-open query(1,3) = 3, inclusive [1,3] needs query(1,4) = 4")
```

Pick one convention and put it in the method name. `query_half_open` and `query_inclusive` cost
nothing and remove an entire bug class.

**M3. A wrong identity.** For `gcd`, the identity is `0` (`gcd(0, x) == x`), not `1`:

```python
from math import gcd
bad = SegTree([4, 6, 8], gcd, 1)                    # BUG: identity 1
good = SegTree([4, 6, 8], gcd, 0)
print("M3: gcd tree with e=1 gives", bad.query(0, 3), " with e=0 gives", good.query(0, 3))
assert bad.query(0, 3) == 1 and good.query(0, 3) == 2
```

**Input `[4,6,8]`, query the whole array. Wrong output 1. Right output 2.** Every `op(e, x)`
collapses to `gcd(1, x) = 1`.

**M4. Building `[e] * n + a` when `a` is not a list.** `list(a)` matters: a generator or a
`range` silently produces a tree of the wrong length, and the error surfaces far away.

**M5. Using this tree for range updates.** Point updates only. `for i in range(l, r): st.set(i,
v)` is O((r−l) log n), worse than a plain array. Range updates need Pattern 8.

**M6. Reading `t[1]` as "the aggregate of the whole array".** For non-power-of-two `n` the
internal nodes cover **wrapped** ranges, so the root is the aggregate of a *rotation* of the
array. Harmless for commutative merges; wrong for every other one:

```python
concat = lambda x, y: x + y
st = SegTree(list('abcde'), concat, '')             # n = 5, leaves at t[5..9] in array order
print("M6: t[1] (the 'root') =", repr(st.t[1]),
      "   t[2] =", repr(st.t[2]), " -- a WRAPPED range")
assert st.t[1] == 'deabc'                            # a rotation, not 'abcde'
assert st.t[2] == 'dea'                              # covers a[3], a[4], a[0]
assert st.query(0, 5) == 'abcde'                     # query() is still correct
```

**Input `"abcde"`. `t[1]` is `"deabc"`, not `"abcde"`.** Node 2's children are `t[4]` (whose own
children are the leaves `a[3]`, `a[4]`) and `t[5]` (the leaf `a[0]`), so it spans the wrap.
`query(0, 5)` is nevertheless correct, because the loop never consumes a wrapped node as a whole
— it always splits at the boundary. So: use `query`, never `t[1]`, and use `get(i)`, never
`t[n + i]`, so that the layout stays an implementation detail.

### 7. Interview variations

- **"Range assign / range add too."** Pattern 8 (lazy). The bottom-up tree can be extended with
  lazy but it is fiddly; the recursive form is the one to write.
- **"Find the leftmost index in `[l, r)` with value ≥ x."** Pattern 9 — descend, do not binary
  search.
- **"Persistent: query the array as it was after operation k."** Persistent segment tree: each
  update copies the O(log n) nodes on its path and returns a new root. O(log n) time and space
  per version.
- **"The array is 2-D."** A segment tree of segment trees, O(log² n) per operation — or, far
  more often, the right answer is offline + a 1-D tree.
- **"Merge two segment trees."** That is Pattern 16's small-to-large idea applied to *dynamic*
  trees; O(n log n) amortised total, charged to the nodes destroyed by each merge.
- **"Why not a balanced BST?"** Because the array positions are fixed and dense: the tree
  structure never needs rebalancing, which is why segment trees have no rotations.

### 8. Practice — no solutions

**Entry ticket**
- 303. Range Sum Query — Immutable
- 307. Range Sum Query — Mutable (now write it as a segment tree, and compare)

**Core**
- 2407. Longest Increasing Subsequence II
- 2286. Booking Concert Tickets in Groups
- 1157. Online Majority Element In Subarray

**Stretch**
- 2213. Longest Substring of One Repeating Character
- 3161. Block Placement Queries

---

## Pattern 8 — Lazy propagation

### 1. Intuition, no code

A range update `[l, r] += v` touches up to `n` leaves, so doing it leaf by leaf is O(n). But the
range decomposes into O(log n) *whole* nodes, and for a whole node you can update the
**aggregate** in O(1): a sum node covering `len` cells becomes `t + v·len`; a max node becomes
`mx + v`. The children, though, are now stale.

Lazy propagation is the decision to **not fix the children, and write a note instead.** The note
— the *lazy tag* — says "an update of this shape has been applied to me but not to my
children". The children are only fixed when someone actually needs to look at them, which is
what `push` does, on the way down.

The invariant is the whole pattern, and it is worth stating in a form you can check:

> **`t[x]` is correct for node `x`'s entire range, assuming every tag strictly above `x` has
> already been pushed down. `lz[x]` records an update that has been applied to `t[x]` and
> has *not* been applied to `x`'s children.**

Two consequences fall straight out:
- Before descending into a child, push (or the child's `t` is stale).
- After returning from children, pull (`t[x] = merge(children)`), or the parent forgets what
  just happened. **And you must pull *after* pushing, never before** — §6's counterexample is
  exactly the tree that pulls over an un-pushed tag.

### 2. Recognition — how to spot it in an unseen problem

- "add `v` to every element in `[l, r]`" **interleaved with** "sum/min/max of `[l, r]`"
- "set every element in `[l, r]` to `v`" — range **assign**, which two-BITs cannot do
- "paint the interval `[l, r]` with colour c; how much is painted?"
- interval scheduling where each new interval overwrites the region it lands on (LC 699, 218)
- "track a set of intervals with add and remove" (LC 715)

**The formal test — a tag is legal iff both hold:**
1. **`apply(node, tag)` is O(1) from the node's aggregate and its length.** Range-add on a sum:
   `t += v·len` ✓. Range-assign on a sum: `t = v·len` ✓. Range-add on a max: `mx += v` ✓.
   "Square every element" on a sum: ✗ — `Σx²` is not a function of `Σx` and `len`.
2. **Tags compose: `compose(old, new)` is a tag of the same kind.** add∘add = add(v₁+v₂) ✓.
   assign∘anything = assign(new) ✓. add-then-assign and assign-then-add both collapse into the
   pair `(assign?, add)` ✓ — but you must *decide* the representation, not discover it mid-bug.

**Looks applicable, is not:** *LC 370 Range Addition* — many range adds, then read the whole
array once. Because every query comes after every update, a **difference array** solves it in
O(n + q) with six lines (file 07). A lazy segment tree is correct and, per §0.4's measurement
of the same shape of workload, well over an order of magnitude slower.

**Also looks applicable, is not:** *LC 2536 Increment Submatrices by One* — 2-D range add, then
read. Again a 2-D difference array, O(mn + q). The cue in both cases is that no query is
interleaved with the updates.

### 3. Minimal template, derived from the invariant

The recursive form is the one to write. Node `x` owns `[l, r]` inclusive; children are `2x` over
`[l, m]` and `2x+1` over `[m+1, r]`. The array is sized `4n`, because a segment tree over `n`
leaves with this indexing has depth ⌈log₂n⌉ + 1 and the largest index used is < 4n. (2n suffices
if you pad `n` to a power of two; 4n is the no-thinking-required option.)

**Range add, range sum**, with every line justified:

```python
class LazyAddSum:
    """range add, range sum. Tag = a pending additive delta for the whole subtree."""
    def __init__(self, a):
        a = list(a)
        self.n = len(a)
        self.t = [0] * (4 * self.n)
        self.lz = [0] * (4 * self.n)              # 0 is a safe "no tag" for ADD
        self._build(1, 0, self.n - 1, a)

    def _build(self, x, l, r, a):
        if l == r:
            self.t[x] = a[l]; return
        m = (l + r) // 2
        self._build(2 * x, l, m, a)
        self._build(2 * x + 1, m + 1, r, a)
        self.t[x] = self.t[2 * x] + self.t[2 * x + 1]

    def _apply(self, x, l, r, v):                 # apply "+v to every cell" to node x
        self.t[x] += v * (r - l + 1)              # O(1) from the aggregate and the length
        self.lz[x] += v                           # compose: add ∘ add = add

    def _push(self, x, l, r):                     # hand the debt to the children
        if self.lz[x]:
            m = (l + r) // 2
            self._apply(2 * x, l, m, self.lz[x])
            self._apply(2 * x + 1, m + 1, r, self.lz[x])
            self.lz[x] = 0

    def update(self, ql, qr, v, x=1, l=0, r=None):
        if r is None: r = self.n - 1
        if qr < l or r < ql:                      # disjoint: nothing to do
            return
        if ql <= l and r <= qr:                   # fully covered: O(1) tag, stop descending
            self._apply(x, l, r, v); return
        self._push(x, l, r)                       # partial: children will be read, so push
        m = (l + r) // 2
        self.update(ql, qr, v, 2 * x, l, m)
        self.update(ql, qr, v, 2 * x + 1, m + 1, r)
        self.t[x] = self.t[2 * x] + self.t[2 * x + 1]      # pull, AFTER the push

    def query(self, ql, qr, x=1, l=0, r=None):
        if r is None: r = self.n - 1
        if qr < l or r < ql: return 0             # identity for +
        if ql <= l and r <= qr: return self.t[x]  # t[x] is already correct here
        self._push(x, l, r)
        m = (l + r) // 2
        return (self.query(ql, qr, 2 * x, l, m)
                + self.query(ql, qr, 2 * x + 1, m + 1, r))
```

Verified elementwise against a plain list:

```python
import random
random.seed(11)
for _ in range(400):
    n = random.randint(1, 30)
    a = [random.randint(-9, 9) for _ in range(n)]
    st = LazyAddSum(a)
    for _ in range(150):
        l = random.randrange(n); r = random.randrange(l, n)
        if random.random() < 0.5:
            v = random.randint(-9, 9)
            for i in range(l, r + 1):
                a[i] += v                          # the naive reference: touch every cell
            st.update(l, r, v)
        else:
            assert st.query(l, r) == sum(a[l:r + 1]), (a, l, r)
print("lazy range-ADD range-SUM verified elementwise, 400 x 150 operations")
```

**Range assign, range sum and range max.** Two changes, both forced by the invariant:

- `_apply` becomes `t = v·len`, `mx = v` — because assignment *replaces* rather than adjusts.
- The "no tag" sentinel must be **`None`**, not 0, because `0` is a legal value to assign.
  A falsy check (`if self.lz[x]:`) would swallow "assign 0" and leave the children holding
  whatever they had.

```python
class LazyAssign:
    """range assign; maintains both sum and max."""
    def __init__(self, a):
        a = list(a)
        self.n = len(a)
        self.s = [0] * (4 * self.n)
        self.mx = [0] * (4 * self.n)
        self.lz = [None] * (4 * self.n)           # None, not 0: 0 is assignable
        self._build(1, 0, self.n - 1, a)

    def _build(self, x, l, r, a):
        if l == r:
            self.s[x] = self.mx[x] = a[l]; return
        m = (l + r) // 2
        self._build(2 * x, l, m, a); self._build(2 * x + 1, m + 1, r, a)
        self._pull(x)

    def _pull(self, x):
        self.s[x] = self.s[2 * x] + self.s[2 * x + 1]
        self.mx[x] = max(self.mx[2 * x], self.mx[2 * x + 1])

    def _apply(self, x, l, r, v):
        self.s[x] = v * (r - l + 1)
        self.mx[x] = v
        self.lz[x] = v                            # compose: assign ∘ anything = assign

    def _push(self, x, l, r):
        if self.lz[x] is not None:                # identity check, not truthiness
            m = (l + r) // 2
            self._apply(2 * x, l, m, self.lz[x])
            self._apply(2 * x + 1, m + 1, r, self.lz[x])
            self.lz[x] = None

    def assign(self, ql, qr, v, x=1, l=0, r=None):
        if r is None: r = self.n - 1
        if qr < l or r < ql: return
        if ql <= l and r <= qr:
            self._apply(x, l, r, v); return
        self._push(x, l, r)
        m = (l + r) // 2
        self.assign(ql, qr, v, 2 * x, l, m)
        self.assign(ql, qr, v, 2 * x + 1, m + 1, r)
        self._pull(x)

    def qsum(self, ql, qr, x=1, l=0, r=None):
        if r is None: r = self.n - 1
        if qr < l or r < ql: return 0
        if ql <= l and r <= qr: return self.s[x]
        self._push(x, l, r)
        m = (l + r) // 2
        return self.qsum(ql, qr, 2 * x, l, m) + self.qsum(ql, qr, 2 * x + 1, m + 1, r)

    def qmax(self, ql, qr, x=1, l=0, r=None):
        if r is None: r = self.n - 1
        if qr < l or r < ql: return float('-inf')
        if ql <= l and r <= qr: return self.mx[x]
        self._push(x, l, r)
        m = (l + r) // 2
        return max(self.qmax(ql, qr, 2 * x, l, m), self.qmax(ql, qr, 2 * x + 1, m + 1, r))


random.seed(12)
for _ in range(400):
    n = random.randint(1, 25)
    a = [random.randint(0, 9) for _ in range(n)]
    st = LazyAssign(a)
    for _ in range(150):
        l = random.randrange(n); r = random.randrange(l, n)
        z = random.random()
        if z < 0.4:
            v = random.randint(0, 9)
            for i in range(l, r + 1):
                a[i] = v
            st.assign(l, r, v)
        elif z < 0.7:
            assert st.qsum(l, r) == sum(a[l:r + 1]), (a, l, r)
        else:
            assert st.qmax(l, r) == max(a[l:r + 1]), (a, l, r)
print("lazy range-ASSIGN (sum + max) verified elementwise, 400 x 150 operations")
```

**Why the cost is still O(log n).** The `update` recursion visits a node only if the node's
range *intersects* `[ql, qr]` and is not contained in it — i.e. only nodes straddling `ql` or
`qr`. There are at most 2 such nodes per level (one per boundary), so ≤ 2⌈log₂n⌉ + O(1) nodes
are visited, each doing O(1) work. The fully-covered nodes are the leaves of that visit and cost
O(1) each. Deferring is what keeps this true: without tags a covered node would have to
recursively update its whole subtree.

### 4a. Worked example — LC 699 Falling Squares

**a. Statement.** Squares fall onto a number line one at a time. `positions[i] = [left, size]`
means a square occupying the half-open x-interval `[left, left + size)`, dropped from a great
height; it lands on whatever is highest under it. Return, after each drop, the height of the
tallest stack so far. Constraints: `1 ≤ n ≤ 1000`, `1 ≤ left, size ≤ 10⁸`.

**Thought process — what actually goes through your head, in order:**

1. First read: `n ≤ 1000`, so O(n²) = 10⁶ is *fine*. That is worth saying out loud immediately,
   because it means the segment tree is **not required** — it is the scalable answer, not the
   necessary one. I will write the O(n²) first and mention the tree as the follow-up. (In an
   interview, do this. In a CP setting where n is 10⁵, do the tree.)
2. The geometry: a square landing on `[l, r)` sits at height `max over [l, r) of the current
   surface`, plus its size, and then it *sets* the whole of `[l, r)` to that new height. So the
   two operations are **range max** and **range assign** — and the assign is what tells me
   difference arrays are out (Pattern 3's boundary) and lazy is in.
3. **First idea for the coordinates:** an array indexed by x. But x reaches 10⁸ and sizes reach
   10⁸, so the line is 2·10⁸ cells. Dead. **Coordinate compression** — there are at most 2n =
   2000 interesting x values, namely every `left` and every `left + size`.
4. **First compression attempt, and the bug I nearly ship:** compress the points, index cells by
   compressed point, and treat cell `i` as "the point `xs[i]`". Then a square covering
   `[left, left+size)` covers compressed indices `idx[left] … idx[left+size]` — and if I include
   the right endpoint I have covered one cell too many, so two squares that merely *touch*
   (`[1,2)` and `[2,3)`) would be treated as overlapping. Concretely, `[[1,1],[2,1]]`: the
   answer is `[1, 1]` because the squares sit side by side; the buggy version stacks the second
   on the first and reports `[1, 2]`. The fix is to think in **gaps, not points**: cell `i`
   *is* the interval `[xs[i], xs[i+1])`, there are `len(xs) − 1` of them, and a square covers
   cells `idx[left] … idx[left+size] − 1`. That `− 1` is the entire trap.
5. **The pattern becomes visible** as soon as the two operations are named "range max" and
   "range assign": segment tree with a lazy assign tag, over the compressed gap axis. The cue
   was the word "lands on top of" — landing means *overwrite the region*, and overwrite means
   assign.

**b. Brute force.** Keep the list of landed squares; for each new square, scan all previous ones
and take the max height among those that overlap in the open sense. **O(n²)** = 10⁶ at the
limits — which passes.

**c. The key observation.** The surface is piecewise constant and only ever changes at the
2n endpoint coordinates, so the continuum can be replaced by ≤ 2n−1 **gap cells** without losing
anything. And "land, then flatten" is exactly `qmax` followed by `assign`.

**d. Derivation.** `xs = sorted({left} ∪ {left+size})`. Cell `i` denotes `[xs[i], xs[i+1])` for
`i < len(xs) − 1`. For a square `[l, l+s)`:

```
a, b = idx[l], idx[l + s] - 1          # inclusive cell range; the -1 makes it half-open in x
h    = qmax(a, b) + s                  # rests on the tallest thing underneath
assign(a, b, h)                        # the square's flat top replaces that region
best = max(best, h)
```

**e. Dry run** on `positions = [[1,2],[2,3],[6,1]]` (expected `[2, 5, 5]`).

`xs = {1, 3} ∪ {2, 5} ∪ {6, 7} = [1, 2, 3, 5, 6, 7]`, so cells are
`0:[1,2) 1:[2,3) 2:[3,5) 3:[5,6) 4:[6,7)`.

| square | x-range | cells `a..b` | `qmax` | h | assign | best |
|---|---|---|---|---|---|---|
| `[1,2]` | `[1,3)` | `idx[1]=0 … idx[3]−1 = 2−1 = 1` → 0..1 | 0 | 2 | cells 0,1 ← 2 | 2 |
| `[2,3]` | `[2,5)` | `idx[2]=1 … idx[5]−1 = 3−1 = 2` → 1..2 | max(2, 0) = 2 | 5 | cells 1,2 ← 5 | 5 |
| `[6,1]` | `[6,7)` | `idx[6]=4 … idx[7]−1 = 5−1 = 4` → 4..4 | 0 | 1 | cell 4 ← 1 | 5 |

Output `[2, 5, 5]` ✓. Note row 2: the second square overlaps the first only on cell 1, and the
`qmax` picks up the 2 from there — the disjoint cell 0 keeps its own height, which is why the
answer is a *surface* and not a single number.

**f. Final code** (executed; cross-checked against the O(n²) brute force on 1500 random inputs):

```python
class AssignMax:
    """range assign, range max, non-negative values. Minimal for LC 699."""
    def __init__(self, n):
        self.n = n
        self.mx = [0] * (4 * n)
        self.lz = [None] * (4 * n)

    def _apply(self, x, v):
        self.mx[x] = v; self.lz[x] = v            # max of a constant block is the constant

    def _push(self, x):
        if self.lz[x] is not None:
            self._apply(2 * x, self.lz[x]); self._apply(2 * x + 1, self.lz[x])
            self.lz[x] = None

    def assign(self, ql, qr, v, x=1, l=0, r=None):
        if r is None: r = self.n - 1
        if qr < l or r < ql: return
        if ql <= l and r <= qr:
            self._apply(x, v); return
        self._push(x)
        m = (l + r) // 2
        self.assign(ql, qr, v, 2 * x, l, m)
        self.assign(ql, qr, v, 2 * x + 1, m + 1, r)
        self.mx[x] = max(self.mx[2 * x], self.mx[2 * x + 1])

    def qmax(self, ql, qr, x=1, l=0, r=None):
        if r is None: r = self.n - 1
        if qr < l or r < ql: return 0             # identity for max over non-negative heights
        if ql <= l and r <= qr: return self.mx[x]
        self._push(x)
        m = (l + r) // 2
        return max(self.qmax(ql, qr, 2 * x, l, m), self.qmax(ql, qr, 2 * x + 1, m + 1, r))


def fallingSquares(positions):
    xs = sorted({p for l, s in positions for p in (l, l + s)})
    idx = {v: i for i, v in enumerate(xs)}
    ncell = len(xs) - 1                            # GAPS, not points
    st = AssignMax(max(ncell, 1))
    out, best = [], 0
    for l, s in positions:
        a, b = idx[l], idx[l + s] - 1              # inclusive cells; -1 keeps x half-open
        h = st.qmax(a, b) + s
        st.assign(a, b, h)
        best = max(best, h)
        out.append(best)
    return out


def fallingSquares_brute(positions):
    landed, out, best = [], [], 0
    for l, s in positions:
        base = 0
        for (ll, rr, hh) in landed:
            if ll < l + s and l < rr:              # open overlap: touching is not overlapping
                base = max(base, hh)
        h = base + s
        landed.append((l, l + s, h))
        best = max(best, h)
        out.append(best)
    return out


import random
random.seed(30)
for _ in range(1500):
    pos = [[random.randint(0, 8), random.randint(1, 5)]
           for _ in range(random.randint(1, 8))]
    assert fallingSquares(pos) == fallingSquares_brute(pos), pos
assert fallingSquares([[1, 2], [2, 3], [6, 1]]) == [2, 5, 5]
assert fallingSquares([[100, 100], [200, 100]]) == [100, 100]      # touching, not stacking
assert fallingSquares([[1, 1], [2, 1]]) == [1, 1]                  # the step-4 counterexample
print("LC 699 verified against O(n^2) brute force on 1500 random inputs")
```

**g. Complexity.** Time **O(n log n)** — the compression sort is O(n log n), then each of the
`n` squares does one `qmax` and one `assign`, both O(log n) because each visits ≤ 2 straddling
nodes per level. Space **O(n)** — the tree is `4·(2n)` cells.

### 4b. Worked example — LC 218 The Skyline Problem

**a. Statement.** Given buildings `[Lᵢ, Rᵢ, Hᵢ]` (a rectangle from `x = Lᵢ` to `x = Rᵢ` of
height `Hᵢ`), return the skyline as a list of "key points" `[x, h]` — the left endpoint of each
horizontal segment, with a final `[x, 0]`. Constraints: `1 ≤ n ≤ 10⁴`,
`0 ≤ Lᵢ < Rᵢ ≤ 2³¹ − 1`, `1 ≤ Hᵢ ≤ 2³¹ − 1`.

**Thought process — what actually goes through your head, in order:**

1. The output is a list of places where the *maximum height over the currently-open buildings*
   changes. So the underlying object is a function `x ↦ max{Hᵢ : Lᵢ ≤ x < Rᵢ}`, and I need its
   breakpoints. That framing — "max over an interval-indexed set, as x sweeps" — is the whole
   problem.
2. **First idea:** sweep x over the sorted event points, maintaining a `max` of the active
   heights in a plain list. Adding is O(1), removing is O(k), and the max is O(k). With
   n = 10⁴ that is 10⁸ in the worst case (all buildings overlapping) — too slow, and the
   *removal* is the expensive half.
3. **Second idea:** a max-heap of active heights. Insert is O(log n). But `heapq` has no
   "remove this specific element", and a building expires by its `R`, not by its height. The
   standard fix is **lazy deletion**: push `(−H, R)`, and at each event pop from the top while
   the top's `R ≤ x`. That works because I only ever need the *current maximum* to be valid —
   an expired element deeper in the heap is harmless until it surfaces. This is genuinely the
   best solution here: O(n log n), no coordinate compression, ~20 lines.
4. **So why is this problem in the segment tree file?** Because the *other* solution teaches
   the pattern, and because the moment the problem changes — "buildings can also be **removed**",
   or "answer the max height at query point q, interleaved with insertions" — the heap's lazy
   deletion breaks (you can no longer prove the top is valid) and the tree does not. Knowing
   both, and knowing *which cue separates them*, is the actual skill. The separating cue: a heap
   sweep needs every element to expire **monotonically in the sweep order**; a segment tree does
   not care.
5. **The tree version.** Compress the x-coordinates into gaps as in LC 699, and apply
   `a[i] = max(a[i], H)` over each building's cell range — a **chmax** range update. Then read
   every cell and emit a key point wherever the height changes. Two nice properties: chmax is
   idempotent, so a tag applied twice is harmless, which means I do not even need to push down
   — I can accumulate the max along the path in `point()`. And the readout is a single left-to-
   right scan.
6. One detail I get wrong the first time: after the last cell I must emit `[xs[-1], 0]`, because
   the skyline has to come back to ground. And I must *not* emit it if the last cell is already
   0 (which cannot happen here, since a cell exists only between two endpoints of real
   buildings, but the guard costs nothing and matters for the general version).

**b. Brute force.** For every integer x in `[0, maxR)`, take the max over all buildings covering
it: O(maxR · n). With coordinates to 2³¹ this is not merely slow, it is impossible; on small
coordinates it is the perfect reference implementation, which is what I use for testing.

**c. The key observation.** The skyline function is piecewise constant with breakpoints only at
building endpoints, so ≤ 2n gap cells describe it exactly. Within a cell the height is
`max` over the buildings covering that cell — a **range chmax, point read** structure.

**d. Derivation.** Compress `xs = sorted({L} ∪ {R})`; cell `i` is `[xs[i], xs[i+1])`. For each
building, `chmax(idx[L], idx[R]−1, H)`. Then scan `i = 0 … ncell−1`, reading `point(i)`, and
emit `[xs[i], h]` whenever `h` differs from the previous cell's height; finally emit
`[xs[-1], 0]`.

Because `max` is idempotent, `chmax` needs **no push-down at all**: leave the tag where it lands
and have `point(i)` return the max of every tag on the root-to-leaf path. That is trick 22, and
it makes the code shorter than a general lazy tree.

**e. Dry run** on `buildings = [[2,9,10],[3,7,15]]`.

`xs = [2, 3, 7, 9]`; cells `0:[2,3) 1:[3,7) 2:[7,9)`.

| building | cells | chmax |
|---|---|---|
| `[2,9,10]` | `idx[2]=0 … idx[9]−1 = 3−1 = 2` → 0..2 | all three cells ≥ 10 |
| `[3,7,15]` | `idx[3]=1 … idx[7]−1 = 2−1 = 1` → 1..1 | cell 1 ≥ 15 |

Readout: cell heights `[10, 15, 10]`.

| i | xs[i] | h | prev | emit? |
|---|---|---|---|---|
| 0 | 2 | 10 | 0 | yes → `[2, 10]` |
| 1 | 3 | 15 | 10 | yes → `[3, 15]` |
| 2 | 7 | 10 | 15 | yes → `[7, 10]` |
| end | 9 | — | 10 | yes → `[9, 0]` |

Result `[[2,10],[3,15],[7,10],[9,0]]` ✓.

**f. Final code** — both solutions, both executed and both cross-checked against a per-integer
brute force on 2000 random inputs:

```python
import heapq

def getSkyline_heap(buildings):
    """the sweep everyone should reach for first: O(n log n), no compression."""
    events = []
    for L, R, H in buildings:
        events.append((L, -H, R))                  # a start; -H sorts taller first at equal x
        events.append((R, 0, 0))                   # an end marker, height 0 sorts after starts
    events.sort()
    res = []
    live = [(0, float('inf'))]                     # (-height, expiry); ground level never expires
    for x, negH, R in events:
        while live[0][1] <= x:                     # lazy delete: drop expired tops
            heapq.heappop(live)
        if negH:
            heapq.heappush(live, (negH, R))
        cur = -live[0][0]
        if not res or res[-1][1] != cur:           # emit only where the height changes
            res.append([x, cur])
    return res


class ChmaxTree:
    """range chmax, point read. No push-down needed: max is idempotent."""
    def __init__(self, n):
        self.n = n
        self.t = [0] * (4 * n)

    def chmax(self, ql, qr, v, x=1, l=0, r=None):
        if r is None: r = self.n - 1
        if qr < l or r < ql: return
        if ql <= l and r <= qr:
            if v > self.t[x]: self.t[x] = v        # park the tag; never push it
            return
        m = (l + r) // 2
        self.chmax(ql, qr, v, 2 * x, l, m)
        self.chmax(ql, qr, v, 2 * x + 1, m + 1, r)

    def point(self, i, x=1, l=0, r=None):
        if r is None: r = self.n - 1
        if l == r: return self.t[x]
        m = (l + r) // 2
        below = (self.point(i, 2 * x, l, m) if i <= m
                 else self.point(i, 2 * x + 1, m + 1, r))
        return max(self.t[x], below)               # every tag on the path applies to me


def getSkyline_seg(buildings):
    if not buildings: return []
    xs = sorted({c for L, R, H in buildings for c in (L, R)})
    idx = {v: i for i, v in enumerate(xs)}
    ncell = len(xs) - 1
    st = ChmaxTree(max(ncell, 1))
    for L, R, H in buildings:
        st.chmax(idx[L], idx[R] - 1, H)
    res, prev = [], 0
    for i in range(ncell):
        h = st.point(i)
        if h != prev:
            res.append([xs[i], h]); prev = h
    if prev != 0:
        res.append([xs[-1], 0])                    # come back to ground
    return res


def getSkyline_brute(buildings):
    """per-integer reference; only usable on small coordinates."""
    if not buildings: return []
    hi = max(R for L, R, H in buildings)
    h = [0] * (hi + 1)
    for L, R, H in buildings:
        for x in range(L, R):
            h[x] = max(h[x], H)
    res, prev = [], 0
    for x in range(hi + 1):
        if h[x] != prev:
            res.append([x, h[x]]); prev = h[x]
    return res


import random
random.seed(31)
for _ in range(2000):
    bs = []
    for _ in range(random.randint(1, 6)):
        L = random.randint(0, 10); R = L + random.randint(1, 6); H = random.randint(1, 6)
        bs.append([L, R, H])
    want = getSkyline_brute(bs)
    assert getSkyline_heap(bs) == want, (bs, getSkyline_heap(bs), want)
    assert getSkyline_seg(bs) == want, (bs, getSkyline_seg(bs), want)

sample = [[2, 9, 10], [3, 7, 15], [5, 12, 12], [15, 20, 10], [19, 24, 8]]
expected = [[2, 10], [3, 15], [7, 12], [12, 0], [15, 10], [20, 8], [24, 0]]
assert getSkyline_heap(sample) == expected
assert getSkyline_seg(sample) == expected
print("LC 218: heap sweep and segment tree both match the per-integer brute force, 2000 inputs")
```

**g. Complexity.** *Heap sweep*: **O(n log n)** — 2n events sorted, and each building is pushed
once and popped at most once, each O(log n); space O(n). *Segment tree*: **O(n log n)** —
compression sort O(n log n), `n` chmax updates at O(log n) each, then `2n` point reads at
O(log n) each; space O(n). The heap wins on constants and on not needing compression; the tree
wins the moment buildings can be **deleted**, because lazy deletion assumes expiry is monotone
in the sweep and deletion breaks that.

### 4c. Worked example — LC 715 Range Module

**a. Statement.** Track a set of half-open intervals of real numbers. `addRange(l, r)` adds
`[l, r)`; `queryRange(l, r)` returns whether **every** real in `[l, r)` is currently tracked;
`removeRange(l, r)` removes `[l, r)`. Constraints: `1 ≤ l < r ≤ 10⁹`, up to 10⁴ calls.

**Thought process — what actually goes through your head, in order:**

1. Coordinates to 10⁹ and the intervals are over **reals**, so there is no array to index and no
   "count of integers" to maintain — everything must be expressed in terms of endpoints. That
   immediately rules out any dense structure and pushes me toward either (a) a sorted list of
   disjoint intervals, or (b) a dynamic/compressed segment tree.
2. **First idea:** a `list` of disjoint intervals kept sorted, with `bisect` to locate the
   insertion point, then merge neighbours. `addRange` is O(log n) to find plus O(k) to splice
   out the k intervals it swallows — and each swallowed interval is *destroyed*, so the total
   splicing across all operations is amortised O(total intervals created) = O(q). This is
   genuinely O(q log q) overall and is the right answer for the given constraints.
3. **The representation choice that makes it clean, and my wrong turn.** My first version stores
   pairs `[(l₁,r₁), (l₂,r₂), …]` and I write four cases for `addRange` (falls in a gap / starts
   inside / ends inside / spans several) and get two of them wrong. The fix is to store a **flat
   sorted list of boundaries** `[l₁, r₁, l₂, r₂, …]`, because then a coordinate's *parity of
   index* tells me everything: `bisect(b, x)` even ⇒ `x` is in a gap; odd ⇒ `x` is inside a
   tracked interval. All four cases collapse into "compute the two new boundaries, splice".
   That representation change is the whole trick, and it is trick 27's cousin.
4. **Second idea, for the CP version:** a **dynamic segment tree** over `[0, 10⁹)` with a lazy
   assign tag of 0/1 and "count of covered units" as the aggregate. Nodes are created on first
   touch, so memory is O(q log C). `queryRange(l, r)` is `covered_count(l, r) == r − l`. This is
   the version that survives when the operation set grows (e.g. "how much of `[l, r)` is
   covered?"), which the boundary list answers only in O(k).
5. **The pattern becomes visible** for the tree version at the words "*every* point in `[l, r)`
   is tracked" — a universally-quantified predicate over a range is an *aggregate* (an AND, or
   equivalently "the covered count equals the length"), and range-assign + range-aggregate is
   the lazy segment tree signature.
6. A detail that bites: the intervals are over **reals**, but the tree counts integer units.
   That is fine here because every endpoint is an integer and the intervals are half-open, so
   `[l, r)` contains exactly `r − l` integer units and "all integers covered" ⟺ "all reals
   covered". If endpoints could be non-integers the tree approach would need a different unit.

**b. Brute force.** A boolean array over `[0, 10⁹)`: 10⁹ cells. Impossible in memory; usable
only as a small-coordinate reference, which is what the tests below do.

**c. The key observation.** Both solutions rest on the same fact: **the tracked set is always a
finite union of disjoint intervals whose endpoints come from the query coordinates.** So either
store those endpoints directly (solution 1), or store a tree whose leaves are only ever created
at those endpoints (solution 2).

**d. Derivation — the boundary list.** Keep `b` sorted, with the tracked set being
`[b[0], b[1]) ∪ [b[2], b[3]) ∪ …`. Then:

- `i = bisect_left(b, left)`, `j = bisect_right(b, right)`.
- `addRange`: the result must be tracked from `left` to `right`, so everything strictly between
  is deleted. A new **start** boundary is needed iff `left` was in a gap, i.e. `i` is even.
  A new **end** boundary is needed iff `right` was in a gap, i.e. `j` is even. Splice
  `b[i:j] = new`.
- `removeRange`: mirror image. A boundary at `left` is needed iff `left` was **inside** an
  interval (`i` odd — that interval must now end there); likewise at `right` (`j` odd — an
  interval must reopen there).
- `queryRange`: `[left, right)` is fully tracked iff no boundary lies strictly inside it and
  `left` is inside an interval. `i2 = bisect_right(b, left)`, `j2 = bisect_left(b, right)`;
  the condition is `i2 == j2 and i2 % 2 == 1`.

The `bisect_left` vs `bisect_right` choices are not decoration. In `addRange` we want a
boundary exactly at `left` to be *absorbed* (so `bisect_left`), while in `queryRange` we want a
boundary exactly at `left` to mean "the interval starts here, so `left` is inside" — which
`bisect_right` gives.

**e. Dry run** of the boundary list on the LeetCode sample.

| call | `b` before | i, j | new | `b` after | result |
|---|---|---|---|---|---|
| `addRange(10, 20)` | `[]` | 0, 0 (both even) | `[10, 20]` | `[10, 20]` | — |
| `removeRange(14, 16)` | `[10, 20]` | i=1 (odd), j=1 (odd) | `[14, 16]` | `[10, 14, 16, 20]` | — |
| `queryRange(10, 14)` | `[10,14,16,20]` | i2=`bisect_right(b,10)`=1, j2=`bisect_left(b,14)`=1 | — | — | `1 == 1 and 1 odd` → **True** |
| `queryRange(13, 15)` | same | i2=1, j2=1? `bisect_left(b,15)`=2 | — | — | `1 != 2` → **False** |
| `queryRange(16, 17)` | same | i2=`bisect_right(b,16)`=3, j2=`bisect_left(b,17)`=3 | — | — | `3 == 3 and 3 odd` → **True** |

Matches the expected `True, False, True`.

**f. Final code** — both implementations, executed and cross-checked against a dense boolean
array on 600 random operation sequences of 120 operations each:

```python
from bisect import bisect_left, bisect_right

class RangeModuleList:
    """flat sorted boundary list: tracked = [b[0],b[1]) ∪ [b[2],b[3]) ∪ …"""
    def __init__(self):
        self.b = []

    def addRange(self, left, right):
        i = bisect_left(self.b, left)
        j = bisect_right(self.b, right)
        new = []
        if i % 2 == 0: new.append(left)            # left was in a gap -> it becomes a start
        if j % 2 == 0: new.append(right)           # right was in a gap -> it becomes an end
        self.b[i:j] = new

    def queryRange(self, left, right):
        i = bisect_right(self.b, left)
        j = bisect_left(self.b, right)
        return i == j and i % 2 == 1               # no boundary inside, and we are inside one

    def removeRange(self, left, right):
        i = bisect_left(self.b, left)
        j = bisect_right(self.b, right)
        new = []
        if i % 2 == 1: new.append(left)            # left was inside -> close the interval here
        if j % 2 == 1: new.append(right)           # right was inside -> reopen here
        self.b[i:j] = new


class _Node:
    __slots__ = ('cnt', 'lazy', 'lo', 'hi')
    def __init__(self):
        self.cnt = 0          # covered units inside this node's range
        self.lazy = None      # None | 0 | 1  -- assign tag
        self.lo = None        # children, created on first touch
        self.hi = None


class RangeModuleSeg:
    """dynamic (implicit) segment tree over [0, 10**9), lazy assign 0/1."""
    LIMIT = 10 ** 9

    def __init__(self):
        self.root = _Node()

    def _kids(self, nd):
        if nd.lo is None:
            nd.lo = _Node(); nd.hi = _Node()
        return nd.lo, nd.hi

    def _apply(self, nd, l, r, v):
        nd.cnt = (r - l) * v                       # half-open [l, r): v=1 covers all r-l units
        nd.lazy = v

    def _push(self, nd, l, r):
        lo, hi = self._kids(nd)
        if nd.lazy is not None:
            m = (l + r) // 2
            self._apply(lo, l, m, nd.lazy)
            self._apply(hi, m, r, nd.lazy)
            nd.lazy = None
        return lo, hi

    def _upd(self, nd, l, r, ql, qr, v):
        if qr <= l or r <= ql: return
        if ql <= l and r <= qr:
            self._apply(nd, l, r, v); return
        lo, hi = self._push(nd, l, r)
        m = (l + r) // 2
        self._upd(lo, l, m, ql, qr, v)
        self._upd(hi, m, r, ql, qr, v)
        nd.cnt = lo.cnt + hi.cnt

    def _qry(self, nd, l, r, ql, qr):
        if qr <= l or r <= ql: return 0
        if ql <= l and r <= qr: return nd.cnt
        if nd.lazy is not None:                    # uniform block: answer without descending
            return nd.lazy * (min(r, qr) - max(l, ql))
        if nd.lo is None: return 0                 # untouched region: nothing covered
        m = (l + r) // 2
        return self._qry(nd.lo, l, m, ql, qr) + self._qry(nd.hi, m, r, ql, qr)

    def addRange(self, left, right):
        self._upd(self.root, 0, self.LIMIT, left, right, 1)

    def removeRange(self, left, right):
        self._upd(self.root, 0, self.LIMIT, left, right, 0)

    def queryRange(self, left, right):
        return self._qry(self.root, 0, self.LIMIT, left, right) == right - left


class RangeModuleBrute:
    def __init__(self, N=60):
        self.a = [0] * N
    def addRange(self, l, r):
        for i in range(l, r): self.a[i] = 1
    def removeRange(self, l, r):
        for i in range(l, r): self.a[i] = 0
    def queryRange(self, l, r):
        return all(self.a[l:r]) and r > l


import random
random.seed(32)
for _ in range(600):
    A, B, C = RangeModuleList(), RangeModuleSeg(), RangeModuleBrute()
    for _ in range(120):
        l = random.randrange(0, 55); r = l + random.randint(1, 5)
        z = random.random()
        if z < 0.4:
            A.addRange(l, r); B.addRange(l, r); C.addRange(l, r)
        elif z < 0.7:
            A.removeRange(l, r); B.removeRange(l, r); C.removeRange(l, r)
        else:
            w = C.queryRange(l, r)
            assert A.queryRange(l, r) == w, ('list', A.b, l, r, w)
            assert B.queryRange(l, r) == w, ('seg', l, r, w)

rm = RangeModuleList()
rm.addRange(10, 20); rm.removeRange(14, 16)
assert (rm.queryRange(10, 14), rm.queryRange(13, 15), rm.queryRange(16, 17)) == (True, False, True)
print("LC 715: boundary list and dynamic segment tree both match a dense array, 600 x 120 ops")
```

**g. Complexity.** *Boundary list*: `queryRange` **O(log k)** — two `bisect`s on a list of `k`
boundaries. `addRange`/`removeRange` **O(log k + d)** where `d` is the number of boundaries
destroyed; since each boundary is created once and destroyed once, the total over `q` operations
is **O(q log q)** amortised. *Dynamic segment tree*: **O(log C)** per operation with
`C = 10⁹`, so ~30 node visits; space **O(q log C)** because each operation creates at most
O(log C) nodes. In an interview, offer the boundary list — it is shorter, faster here, and the
parity trick is a genuinely nice thing to explain.

### 4d. Worked example — LC 2276 Count Integers in Intervals

**a. Statement.** Implement `CountIntervals` with `add(left, right)` (adds the **closed**
interval `[left, right]`) and `count()` (the number of integers covered by at least one added
interval). Constraints: `1 ≤ left ≤ right ≤ 10⁹`, up to 10⁵ calls, at least one `count`.

**Thought process — what actually goes through your head, in order:**

1. Almost LC 715, with two differences that matter: intervals are **closed**, not half-open;
   and there is **no removal**. The second difference is the interesting one — removal is what
   forces general machinery, and its absence should buy me something.
2. **First idea:** the boundary list from LC 715, plus a running total. That works, and it is
   what I would write. Each `add` splices out the intervals it swallows; the total splice work
   over all operations is amortised O(q) because each interval is created once. So O(q log q)
   overall, and `count()` is O(1) from a maintained running total.
3. **Second idea, the one the problem is designed for:** a dynamic segment tree over
   `[1, 10⁹]` storing "covered integers in this node's range". Because intervals are only ever
   **added**, coverage is monotone: once a node is fully covered it can never change again. So
   the recursion can *prune* on `nd.cnt == r − l + 1` and stop descending. That prune is what
   makes the total work near-linear rather than O(q log C) with a big constant — and it means I
   never need a push-down at all, because a partially covered node's children are always
   explicit.
4. **A wrong turn worth recording.** My first tree version copies LC 715's `_apply`/`_push` with
   an assign-1 tag, and it is correct but does strictly more work: pushing a "1" tag down into
   children that are about to be pruned anyway. Then I notice that with no removals a tag can
   only ever be "1", and "everything below me is 1" is already expressed by
   `cnt == length`. **The tag is redundant with the aggregate**, so I delete the tag entirely.
   That is a specific and reusable observation: *a lazy tag whose value is determined by the
   aggregate is not needed.*
5. **The closed-versus-half-open detail** that produces an off-by-one on the first submission:
   with closed intervals the node `[l, r]` has `r − l + 1` units, and the recursion splits into
   `[l, m]` and `[m+1, r]`. Mixing this with LC 715's half-open split (`[l, m)` and `[m, r)`)
   gives a structure that double-counts the midpoint. Pick one and never mix them inside a file.

**b. Brute force.** A set of covered integers: correct, but `right − left` can be 10⁹, so a
single `add` can be 10⁹ insertions. Usable only as a small-coordinate reference.

**c. The key observation.** **Monotonicity.** Coverage only grows, so a fully-covered subtree is
*final*. Every `add` therefore either terminates at an already-full node (O(1)) or converts some
region from partial to full — and a region can only be converted once. That is the amortisation
that makes the pruned tree fast.

**d. Derivation.** Dynamic tree over `[1, 10⁹]` with `cnt` = number of covered integers in the
node's range and no lazy tag. `add(ql, qr)`:

```
if disjoint, or cnt == r - l + 1 (already full):    return
if [l, r] ⊆ [ql, qr]:                               cnt = r - l + 1;  return
otherwise: create children if absent, recurse both, cnt = lo.cnt + hi.cnt
```

`count()` is `root.cnt`.

**e. Dry run.** `add(2, 3)`, `add(7, 10)`, `add(5, 8)` over a toy universe `[1, 8]` (the real one
is `[1, 10⁹]`; the shape is identical).

| call | what happens | root.cnt |
|---|---|---|
| `add(2,3)` | splits `[1,8] → [1,4] + [5,8]`; `[1,4] → [1,2] + [3,4]`; marks `[2,2]` and `[3,3]` | 2 |
| `add(7,10)` | clipped to the universe: covers `[7,8]`, which is a whole node | 2 + 2 = 4 |
| `add(5,8)` | `[5,8]` is a whole node → set `cnt = 4` directly; note `[7,8]` was already full, and setting the parent to full is still correct | 2 + 4 = 6 |

`count() = 6`, matching `{2,3,5,6,7,8}` ✓. Row 3 shows why the "already full" prune is safe and
why over-writing a node's `cnt` with its full length is safe: coverage is monotone, so the new
value is never smaller than the old.

**f. Final code** — the tree and the interval-merge version, both executed and cross-checked
against an explicit `set` of covered integers on 1200 random sequences:

```python
class CountIntervalsSeg:
    """dynamic segment tree, ADD-ONLY -> prune fully covered subtrees, no lazy tag needed."""
    LO, HI = 1, 10 ** 9

    def __init__(self):
        self.root = _Node()

    def _add(self, nd, l, r, ql, qr):
        if qr < l or r < ql or nd.cnt == r - l + 1:      # disjoint, or already full
            return
        if ql <= l and r <= qr:                          # fully inside the added interval
            nd.cnt = r - l + 1
            return
        m = (l + r) // 2
        if nd.lo is None:
            nd.lo = _Node(); nd.hi = _Node()
        self._add(nd.lo, l, m, ql, qr)
        self._add(nd.hi, m + 1, r, ql, qr)
        nd.cnt = nd.lo.cnt + nd.hi.cnt

    def add(self, left, right):
        self._add(self.root, self.LO, self.HI, left, right)

    def count(self):
        return self.root.cnt


class CountIntervalsMerge:
    """sorted disjoint closed intervals; each add absorbs everything it touches."""
    def __init__(self):
        self.starts = []
        self.ends = []
        self.total = 0

    def add(self, left, right):
        i = bisect_left(self.ends, left - 1)             # first interval with end >= left-1
        j = bisect_right(self.starts, right + 1)         # first interval with start > right+1
        if i < j:                                        # they all merge into one
            left = min(left, self.starts[i])
            right = max(right, self.ends[j - 1])
            self.total -= sum(self.ends[k] - self.starts[k] + 1 for k in range(i, j))
        self.starts[i:j] = [left]
        self.ends[i:j] = [right]
        self.total += right - left + 1

    def count(self):
        return self.total


import random
random.seed(33)
for _ in range(1200):
    S, M = CountIntervalsSeg(), CountIntervalsMerge()
    covered = set()
    for _ in range(25):
        l = random.randint(1, 40); r = l + random.randint(0, 8)
        S.add(l, r); M.add(l, r)
        covered |= set(range(l, r + 1))
        assert S.count() == len(covered)
        assert M.count() == len(covered), (M.starts, M.ends)
print("LC 2276: pruned dynamic tree and interval merge both match a covered-integer set")
```

The `left − 1` and `right + 1` in the merge version are the *adjacency* rule for closed
intervals: `[1,3]` and `[4,6]` are not overlapping but they are contiguous, and merging them is
what keeps the representation canonical. Using `left` and `right` instead leaves adjacent
intervals unmerged — still correct for `count()`, but the list grows and the amortisation
degrades.

**g. Complexity.** *Tree*: each `add` visits O(log C) nodes on the two boundary paths plus nodes
it converts to full; a node is converted at most once ever, so the total over `q` adds is
**O(q log C)** amortised, ~30 nodes per call at `C = 10⁹`. `count()` is **O(1)**. Space
**O(q log C)** nodes. *Merge*: `add` is O(log k) `bisect`s plus O(d) splice for the `d`
intervals destroyed, and each interval is created once, so the total is **O(q log q)**
amortised; `count()` **O(1)**; space **O(q)**.

### 5. Correctness / invariant proof

**Claim.** With the lazy invariant

> `t[x]` is correct for `x`'s range given that all tags strictly above `x` have been applied;
> `lz[x]` has been applied to `t[x]` and not to `x`'s children

every `update` and `query` returns the true aggregate.

*Preservation by `update`.* Three cases.
- **Disjoint**: nothing is touched, so nothing changes.
- **Fully covered**: `_apply(x, …)` updates `t[x]` to the correct new aggregate for the whole
  range (this is requirement 1 on tags) and composes the tag into `lz[x]` (requirement 2). The
  children are untouched, which is exactly what the invariant permits.
- **Partial**: `_push` moves `lz[x]` into both children via `_apply`, making the children
  satisfy the invariant with respect to `x`; then the recursive calls fix the children; then
  the pull recomputes `t[x]` from two now-correct children. Crucially the pull happens *after*
  the push, so the recomputed `t[x]` does not silently drop a pending tag.

*Preservation by `query`.* `query` pushes before descending, so any node it *reads* has had every
ancestor tag applied — which is precisely the condition under which `t[x]` is stated to be
correct. `query` also leaves the invariant intact: `_push` moves a tag down but the aggregates
it writes are correct, so no information is lost.

*Why O(log n).* Let `S` be the set of nodes on which the recursion does not immediately return.
A node is in `S` only if its range straddles `ql` or `qr` (a node fully inside returns after
`_apply`; a node fully outside returns immediately). At each depth at most two nodes straddle a
fixed boundary, so `|S| ≤ 4·depth = O(log n)`, and each contributes O(1) work plus at most two
O(1) children calls. ∎

*Why "assign then add" needs a pair.* If both tag kinds coexist, `compose` must be closed. The
composition of "assign v" followed by "add u" is "assign v+u"; the composition of "add u"
followed by "assign v" is "assign v". A single scalar cannot represent both, so the tag is the
pair `(assign_or_None, add)` with the rule that a new assign clears the pending add. Deriving
that rather than copying it is the difference between code that works and code that works on
the sample.

### 6. Common mistakes, each with a concrete counterexample

**M1. Pulling without pushing — the canonical lazy bug.** A pending tag at a node is destroyed
when the node recomputes itself from its (stale) children:

```python
class LazyNoPush:
    """range add / range sum, but _push is missing."""
    def __init__(self, n):
        self.n = n
        self.t = [0] * (4 * n)
        self.lz = [0] * (4 * n)
    def _apply(self, x, l, r, v):
        self.t[x] += v * (r - l + 1); self.lz[x] += v
    def update(self, ql, qr, v, x=1, l=0, r=None):
        if r is None: r = self.n - 1
        if qr < l or r < ql: return
        if ql <= l and r <= qr:
            self._apply(x, l, r, v); return
        m = (l + r) // 2                            # BUG: no _push here
        self.update(ql, qr, v, 2 * x, l, m)
        self.update(ql, qr, v, 2 * x + 1, m + 1, r)
        self.t[x] = self.t[2 * x] + self.t[2 * x + 1]     # overwrites the parked tag
    def query(self, ql, qr, x=1, l=0, r=None):
        if r is None: r = self.n - 1
        if qr < l or r < ql: return 0
        if ql <= l and r <= qr: return self.t[x]
        m = (l + r) // 2
        return (self.query(ql, qr, 2 * x, l, m)
                + self.query(ql, qr, 2 * x + 1, m + 1, r))

bad = LazyNoPush(4)
bad.update(0, 3, 5)                                 # whole array += 5; tag parks at the root
bad.update(0, 0, 0)                                 # a no-op update -- but it pulls at the root
print("M1: after '+5 everywhere' then a no-op, query(0,3) =", bad.query(0, 3), " truth 20")
assert bad.query(0, 3) == 0
```

**Input: `update(0,3,+5)` then `update(0,0,0)` on 4 zeros, then `query(0,3)`. Wrong output 0.
Right output 20.** The second update is a *no-op* and still destroys the first — which is why
this bug is so hard to find by staring at the failing operation.

**M2. Falsy "no tag" for an assign tree.** `if self.lz[x]:` treats a pending "assign 0" as "no
tag", so the assignment never reaches the children:

```python
class AssignFalsy(LazyAssign):
    def _push(self, x, l, r):
        if self.lz[x]:                              # BUG: 0 is a legal value to assign
            m = (l + r) // 2
            self._apply(2 * x, l, m, self.lz[x])
            self._apply(2 * x + 1, m + 1, r, self.lz[x])
            self.lz[x] = None

af = AssignFalsy([1, 1, 1, 1])
af.assign(0, 3, 0)                                  # set everything to 0
print("M2: qsum(0,1) after assigning 0 everywhere =", af.qsum(0, 1), " truth 0")
assert af.qsum(0, 1) == 2
```

**Input `[1,1,1,1]`, `assign(0,3,0)`, then `qsum(0,1)`. Wrong output 2. Right output 0.** The
root's aggregate is right; only the *children* were never told.

**M3. Wrong identity in `query`'s disjoint case.** Returning 0 from a `max` query poisons the
answer whenever real values are negative:

```python
class MaxTreeBadIdentity(LazyAddSum):               # reuse the shape, change the aggregate
    def __init__(self, a):
        a = list(a); self.n = len(a)
        self.t = [0] * (4 * self.n); self.lz = [0] * (4 * self.n)
        self._build(1, 0, self.n - 1, a)
    def _build(self, x, l, r, a):
        if l == r: self.t[x] = a[l]; return
        m = (l + r) // 2
        self._build(2 * x, l, m, a); self._build(2 * x + 1, m + 1, r, a)
        self.t[x] = max(self.t[2 * x], self.t[2 * x + 1])
    def query(self, ql, qr, x=1, l=0, r=None):
        if r is None: r = self.n - 1
        if qr < l or r < ql: return 0               # BUG: identity for max is -inf, not 0
        if ql <= l and r <= qr: return self.t[x]
        m = (l + r) // 2
        return max(self.query(ql, qr, 2 * x, l, m),
                   self.query(ql, qr, 2 * x + 1, m + 1, r))

mt = MaxTreeBadIdentity([-5, -3, -7, -2])
print("M3: max over [0,2] =", mt.query(0, 2), " truth", max([-5, -3, -7]))
assert mt.query(0, 2) == 0
```

**Input `[-5,-3,-7,-2]`, query `max` over `[0,2]`. Wrong output 0. Right output −3.**

**M4. `4n` sized to `2n`.** With this `(x, 2x, 2x+1)` indexing and `n` not a power of two, node
indices can reach just under `4n`. A `2n` array raises `IndexError` — loudly, at least, but at
an index that tells you nothing.

**M5. Mixing half-open and closed inside one file.** `[l, m]` + `[m+1, r]` (closed) and
`[l, m)` + `[m, r)` (half-open) are both fine; using one in `update` and the other in `query`
double-counts or skips the midpoint. Both appear in this file — `LazyAddSum` is closed,
`RangeModuleSeg` is half-open — and each is internally consistent. Never mix them in one class.

**M6. Assuming a tag exists for your update.** "Set every element in `[l, r]` to its square" has
no O(1) `apply` on a sum aggregate. Neither does "sort the range". If you cannot write
`apply(aggregate, length, tag)` in O(1), no amount of lazy machinery helps.

### 7. Interview variations

- **"Range add + range min."** `_apply` is `mn += v`, `lz += v`; the merge is `min`. Legal
  because `min(x+v, y+v) = min(x, y) + v`.
- **"Range assign + range add + range sum."** Tag pair `(assign, add)` as derived in §5.
- **"Range multiply + range add + range sum."** Tag is the affine map `x ↦ a·x + b`; composition
  is function composition. This is the standard "hardest lazy tag" exercise.
- **"Range chmin/chmax with range sum."** *Segment tree beats* — genuinely harder, amortised
  O(log²n), and out of scope for an interview. Recognising that it is not an ordinary lazy tag
  is the useful part: `min(x, v)` applied to a whole block does not determine the new sum from
  the old sum and the length.
- **"Persist every version."** Persistent lazy trees are possible but the tags make them
  awkward; the usual answer is a persistent *non-lazy* tree plus offline reformulation.
- **"Do it without recursion."** Bottom-up lazy trees exist (push the O(log n) ancestors of both
  endpoints before the loop, pull them after). Worth knowing they exist; not worth typing under
  time pressure.

### 8. Practice — no solutions

**Entry ticket**
- 370. Range Addition (difference array — establish why no tree is needed)
- 731. My Calendar II

**Core**
- 699. Falling Squares
- 715. Range Module
- 2276. Count Integers in Intervals
- 732. My Calendar III

**Stretch**
- 218. The Skyline Problem
- 850. Rectangle Area II
- 1546. Maximum Number of Non-Overlapping Subarrays With Sum Equals Target (contrast: greedy wins)
- 2569. Handling Sum Queries After Update

---

## Pattern 9 — Segment tree descent: O(log n), not O(log²n)

### 1. Intuition, no code

You want *the first index whose prefix sum reaches `x`*, or *the leftmost index in `[l, n)`
with value ≥ `x`*. The reflex is binary search over the index, calling a range query per probe:
O(log n) probes × O(log n) per query = **O(log²n)**.

But the segment tree already *is* the binary search. At the root you know the total; ask "does
the left half alone reach `x`?" — the left child's aggregate answers it in O(1). If yes, descend
left; if no, subtract the left child's contribution and descend right. One node per level, no
nested queries: **O(log n)**.

This is the same move as Fenwick descent (Pattern 4), and the same move as binary lifting:
build the answer one bit at a time using a table that was itself built by doubling.

The O(log n) vs O(log²n) difference is a factor of 17 at n = 10⁵. It is rarely the difference
between AC and TLE on LeetCode; it is regularly the difference in CP.

### 2. Recognition — how to spot it in an unseen problem

- "the smallest index such that the prefix sum ≥ x"
- "the first position to the right of `i` with height ≥ h" — LC 2286's shape
- "allocate from the first block that fits" — first-fit allocation
- "the k-th one in a 0/1 array, with flips"
- **any time you are about to write `while lo < hi:` with a tree query inside the loop**

**Looks applicable, is not:** a *static* array with no updates. Then the prefix sums are fixed,
`bisect` on the prefix array is O(log n) with a tiny constant, and there is no tree at all. The
descent earns its keep only when the underlying values change.

### 3. Minimal template, derived from the invariant

**Version A — prefix sums, from index 0, on a power-of-two padded tree.**

INV: *`t[i] = t[2i] + t[2i+1]`, leaves at `[size, 2·size)` with `size` a power of two, and every
value is non-negative* (needed so prefix sums are monotone — the same requirement as Fenwick
descent, for the same reason).

Derivation. Start at the root with a target `x`. At node `i` covering some contiguous block,
the left child `2i` covers the first half. If `t[2i] < x`, no index inside the left half has a
prefix (within this block) reaching `x`, so the answer is in the right half and the target
reduces by `t[2i]`. Otherwise the answer is in the left half with the target unchanged. Each
step halves the block; after ⌈log₂size⌉ steps we are at a leaf, which is the answer.

```python
class SegDescent:
    """non-negative values; leftmost k with a[0] + … + a[k] >= x, in O(log n)."""
    def __init__(self, a):
        self.size = 1
        while self.size < len(a):
            self.size <<= 1                        # pad to a power of two: the descent needs it
        self.t = [0] * (2 * self.size)
        for i, v in enumerate(a):
            self.t[self.size + i] = v
        for i in range(self.size - 1, 0, -1):
            self.t[i] = self.t[2 * i] + self.t[2 * i + 1]

    def set(self, i, v):
        i += self.size
        self.t[i] = v
        i >>= 1
        while i:
            self.t[i] = self.t[2 * i] + self.t[2 * i + 1]
            i >>= 1

    def lower_bound(self, x):
        """leftmost index k with prefix sum a[0..k] >= x; -1 if the total is < x."""
        if self.t[1] < x: return -1
        i = 1
        while i < self.size:
            i <<= 1                                # go to the left child
            if self.t[i] < x:                      # the left half cannot reach x on its own
                x -= self.t[i]
                i |= 1                             # so move to the right sibling
        return i - self.size


import random
random.seed(13)
for _ in range(400):
    n = random.randint(1, 30)
    a = [random.randint(0, 5) for _ in range(n)]
    sd = SegDescent(a)
    for _ in range(60):
        if random.random() < 0.3:
            i, v = random.randrange(n), random.randint(0, 5)
            a[i] = v; sd.set(i, v)
        else:
            x = random.randint(1, sum(a) + 3)
            run, want = 0, -1
            for k in range(n):
                run += a[k]
                if run >= x:
                    want = k; break
            got = sd.lower_bound(x)
            if got >= n: got = -1                  # padding cells are zeros, so they never fire
            assert got == want, (a, x, got, want)
print("segment tree descent (prefix lower_bound) verified against a linear scan")
```

The padding to a power of two is not cosmetic: the descent assumes that at each level the left
child covers *exactly half* of the current block. With the `2n` layout of Pattern 7 and a
non-power-of-two `n`, the leaves are rotated and that assumption fails.

**Version B — from an arbitrary left bound, on a recursive tree.**

INV as usual. The recursion prunes on two tests — "my range is entirely left of `ql`" and "my
subtree's max is below the threshold" — and otherwise goes left first:

```python
class MaxSeg:
    """leftmost index >= ql with a[index] >= val, in O(log n)."""
    def __init__(self, a):
        self.n = len(a)
        self.t = [float('-inf')] * (4 * self.n)
        self._build(1, 0, self.n - 1, list(a))
        self.visited = 0                            # instrumentation, for the cost argument

    def _build(self, x, l, r, a):
        if l == r:
            self.t[x] = a[l]; return
        m = (l + r) // 2
        self._build(2 * x, l, m, a); self._build(2 * x + 1, m + 1, r, a)
        self.t[x] = max(self.t[2 * x], self.t[2 * x + 1])

    def set(self, i, v, x=1, l=0, r=None):
        if r is None: r = self.n - 1
        if l == r:
            self.t[x] = v; return
        m = (l + r) // 2
        if i <= m: self.set(i, v, 2 * x, l, m)
        else: self.set(i, v, 2 * x + 1, m + 1, r)
        self.t[x] = max(self.t[2 * x], self.t[2 * x + 1])

    def first_at_least(self, ql, val, x=1, l=0, r=None):
        if r is None: r = self.n - 1
        self.visited += 1
        if r < ql or self.t[x] < val: return -1     # entirely left of ql, or nothing big enough
        if l == r: return l                         # a leaf that passed both tests IS the answer
        m = (l + r) // 2
        got = self.first_at_least(ql, val, 2 * x, l, m)          # left first: leftmost answer
        return got if got != -1 else self.first_at_least(ql, val, 2 * x + 1, m + 1, r)


random.seed(70)
for _ in range(3000):
    n = random.randint(1, 25)
    a = [random.randint(0, 20) for _ in range(n)]
    st = MaxSeg(a)
    for _ in range(40):
        if random.random() < 0.3:
            i, v = random.randrange(n), random.randint(0, 20)
            a[i] = v; st.set(i, v)
        else:
            l = random.randrange(n); x = random.randint(0, 21)
            want = -1
            for k in range(l, n):
                if a[k] >= x:
                    want = k; break
            assert st.first_at_least(l, x) == want, (a, l, x)
print("max-tree descent (first index >= ql with value >= val) verified by linear scan")
```

**Why version B is O(log n) and not O(log²n).** Nodes that *straddle* `ql` number ≤ 2 per level,
so O(log n) of them. Every other visited node is either entirely inside `[ql, n)` — in which
case it either fails the `t[x] < val` test and returns in O(1), or passes and the recursion
descends a single root-to-leaf path from it and returns — or entirely outside, returning in
O(1). So the total is O(log n) straddling nodes + O(log n) for one final descent + O(1) each for
the rest. Measured node counts confirm it grows like log n, not log²n:

```python
import math
random.seed(71)
print(f"{'n':>8}{'max nodes visited':>20}{'log2(n)':>10}{'ratio':>8}")
for n in (64, 256, 1024, 4096, 16384):
    a = [random.randint(0, 10 ** 6) for _ in range(n)]
    st = MaxSeg(a)
    w = 0
    for _ in range(3000):
        l = random.randrange(n); x = random.randint(0, 10 ** 6)
        st.visited = 0
        st.first_at_least(l, x)
        w = max(w, st.visited)
    print(f"{n:>8}{w:>20}{math.log2(n):>10.0f}{w/math.log2(n):>8.1f}")
```

```
       n   max nodes visited   log2(n)   ratio
      64                  20         6     3.3
     256                  25         8     3.1
    1024                  29        10     2.9
    4096                  36        12     3.0
   16384                  43        14     3.1
```

The ratio is flat at ≈ 3, i.e. the visit count is Θ(log n). If it were O(log²n) the ratio would
itself grow like log n — 6 → 14 across this table.

### 4. Worked example — LC 2286 Booking Concert Tickets in Groups (`gather` half)

**a. Statement (the relevant half).** `n` rows, `m` seats each. `gather(k, maxRow)` seats a
group of `k` **in one row**, choosing the smallest row index ≤ `maxRow` with at least `k` seats
free; return `[row, firstSeatTaken]` or `[]`. Constraints: `n ≤ 5·10⁴`, `m ≤ 10⁹`, up to
5·10⁴ calls.

**Thought process — what actually goes through your head, in order:**

1. Two operations, and they want different structures — that is the first thing to notice.
   `gather` needs "leftmost row with **free ≥ k**", which is a *max* question; the other half of
   the problem (`scatter`) needs "total free in a prefix", which is a *sum* question. So the
   intended solution keeps **two** trees (or one tree with two aggregates) over the same array
   of per-row free counts. Recognising that a problem needs two different aggregates over the
   same array is itself the insight.
2. **First idea for `gather`:** binary search the answer row, using a range-max query per probe.
   That is O(log²n) per call, 5·10⁴ × 289 ≈ 1.4·10⁷ tree operations — probably fine, honestly.
   I write it down as the fallback.
3. **The improvement:** the max tree already answers "is there anything ≥ k in this subtree" at
   every node in O(1). So instead of probing, descend: at each node, if the left child's max
   ≥ k go left, else go right. That is version B of the template with `ql = 0`, and it is
   O(log n). The cue that triggered it: **I was about to binary search over a quantity the tree
   already stores at every node.**
4. A wrong turn I catch in the dry run: descending "left if left.max ≥ k" finds *a* row with
   enough seats, but I must also respect `maxRow`. Restricting to `[0, maxRow]` is exactly the
   `r < ql`-style prune, with the inequality on the other side — so the prune becomes
   `l > maxRow`. Getting that prune backwards silently returns rows beyond `maxRow`.

**b. Brute force.** Scan rows `0 … maxRow` for the first with `free ≥ k`: **O(n)** per call,
2.5·10⁹ row reads over all calls.

**c. The key observation.** "The leftmost position satisfying a predicate that is *monotone in
the subtree max*" is answerable by descent, because the subtree max tells you in O(1) whether
the answer can be inside without looking at any element.

**d. Derivation.** Keep `free[row]`. Build a max segment tree. `gather(k, maxRow)` is
`first_at_least` restricted to `[0, maxRow]`, i.e. prune when `l > maxRow` or `t[x] < k`.
Then seat the group: `start = m − free[row]`, `free[row] -= k`, one `set`.

**e. Dry run.** `n = 4`, `m = 5`, `free = [5, 5, 5, 5]`. Max tree over `[0,3]`:
`t[1] = 5`, children 5 and 5.

`gather(3, 3)`: root max 5 ≥ 3 → descend. Left child `[0,1]` max 5 ≥ 3 → go left. Left child
`[0,0]` max 5 ≥ 3 → leaf 0. Answer row 0, seats `[0, 3)`, so return `[0, 0]`; `free[0] = 2`.

`gather(4, 3)`: root max is now `max(2, 5, 5, 5) = 5` ≥ 4 → descend. Node `[0,1]` max
`max(2,5) = 5` ≥ 4 → left. Node `[0,0]` max 2 < 4 → returns −1. Node `[1,1]` max 5 ≥ 4 → leaf 1.
Answer row 1, `[1, 0]`; `free[1] = 1`. Correct: row 0 no longer fits, row 1 is the leftmost that
does.

**f. Final code** (the `gather` half, executed and cross-checked against a linear scan):

```python
class Gatherer:
    def __init__(self, n, m):
        self.n, self.m = n, m
        self.free = [m] * n
        self.st = MaxSeg(self.free)

    def _first_row(self, k, maxRow, x=1, l=0, r=None):
        if r is None: r = self.n - 1
        if l > maxRow or self.st.t[x] < k: return -1
        if l == r: return l
        mid = (l + r) // 2
        got = self._first_row(k, maxRow, 2 * x, l, mid)
        return got if got != -1 else self._first_row(k, maxRow, 2 * x + 1, mid + 1, r)

    def gather(self, k, maxRow):
        row = self._first_row(k, maxRow)
        if row == -1: return []
        start = self.m - self.free[row]
        self.free[row] -= k
        self.st.set(row, self.free[row])
        return [row, start]


import random
random.seed(80)
for _ in range(600):
    n, m = random.randint(1, 8), random.randint(1, 10)
    g = Gatherer(n, m)
    ref = [m] * n
    for _ in range(30):
        k = random.randint(1, m); maxRow = random.randrange(n)
        got = g.gather(k, maxRow)
        want = []
        for row in range(maxRow + 1):
            if ref[row] >= k:
                want = [row, m - ref[row]]
                ref[row] -= k
                break
        assert got == want, (n, m, k, maxRow, got, want)
print("LC 2286 gather-half verified against a linear scan, 600 x 30 calls")
```

**g. Complexity.** `gather` **O(log n)** — the descent visits O(1) nodes per level by the
argument in §3, plus one O(log n) `set`. Space **O(n)**. The binary-search fallback would be
O(log²n) per call; both pass LeetCode, and only one of them passes a CP judge with
`q = 10⁶`.

### 5. Correctness / invariant proof

**Version A.** Loop invariant: *at node `i` covering a block `B`, the answer (the leftmost index
whose running sum within the whole array reaches the original `x`) lies inside `B`, and the
current `x` equals the original target minus the sum of everything strictly left of `B`.*

Established at the root by the guard `t[1] >= x` (so the answer exists) and `x` unchanged.
Preserved: `t[2i]` is the sum of the left half of `B`. If `t[2i] < x`, then no prefix ending
inside the left half reaches the (adjusted) target — because the largest such prefix sums to
exactly `t[2i]` — so the answer is in the right half, and the adjusted target for that half is
`x − t[2i]`. If `t[2i] ≥ x`, some prefix ending in the left half reaches the target, and since
we want the *leftmost*, it must be in the left half. Termination at a leaf gives the answer.
Non-negativity is required for "the largest prefix inside the left half is `t[2i]`" — with
negatives, an earlier prefix could exceed a later one and the argument collapses.

**Version B.** The recursion returns the leftmost index in `[ql, n)` with value ≥ `val`:
by induction on the subtree. A leaf that passes both guards is in range and qualifies. An
internal node explores its left child first and returns its result if any; the left child covers
strictly smaller indices, so any answer it finds is leftmost. The prune `t[x] < val` is safe
because `t[x]` is the maximum over the subtree, so no element inside can qualify. The prune
`r < ql` is safe because the whole subtree lies left of the query bound. ∎

### 6. Common mistakes, each with a concrete counterexample

**M1. Descending on a non-power-of-two `2n` tree.** Its internal nodes span a wrap-around
(Pattern 7's M6), so "the left child covers the first half of my block" is false:

```python
a = [1, 1, 1, 1, 1]
sd = SegDescent(a)                                   # pads to size 8 -> correct
assert sd.lower_bound(5) == 4
st2n = SegTree(a, lambda x, y: x + y, 0)             # the 2n layout: node 2 wraps around
def descend_2n(st, x):
    i = 1
    while i < st.n:
        i <<= 1
        if st.t[i] < x:
            x -= st.t[i]; i |= 1
    return i - st.n
print("M1: descent on the 2n layout gives", descend_2n(st2n, 5), " correct", 4)
assert descend_2n(st2n, 5) == 2
```

**Input `[1,1,1,1,1]`, find the first prefix reaching 5. Wrong output 2. Right output 4.**
Node 2 covers `{a[3], a[4], a[0]}`, so "sum of the left subtree" is not "sum of a prefix", and
the very first comparison is meaningless.

**M2. Negative values in version A.** Prefix sums stop being monotone, so "the left half cannot
reach `x`" no longer implies "no prefix inside the left half reaches `x`":

```python
sd = SegDescent([3, -3, 3])
# true prefix sums: 3, 0, 3  ->  the first prefix >= 3 is index 0
print("M2: on [3,-3,3] descent says", sd.lower_bound(3), " truth 0")
assert sd.lower_bound(3) == 2                        # the left subtree sums to 0, so it skips it

sd3 = SegDescent([5, -10, 6])
# true prefix sums: 5, -5, 1  ->  the first prefix >= 5 is index 0, but the TOTAL is only 1
print("    on [5,-10,6] descent says", sd3.lower_bound(5), " truth 0")
assert sd3.lower_bound(5) == -1                      # the root guard rejects it outright
```

**Input `[3, −3, 3]`, first prefix ≥ 3. Wrong output index 2. Right output index 0.** The left
subtree sums to 0, so the descent concludes "no prefix inside the left half reaches 3" — which
is false, because the prefix at index 0 is 3 and the −3 that follows cancels it. **Input
`[5, −10, 6]`, first prefix ≥ 5. Wrong output −1 ("no such index"). Right output 0** — the root
total is 1 < 5 and the guard bails before descending at all. The structure is fine; the *search*
is invalid without non-negativity.

**M3. Descending right-first when you want the leftmost.** Returns *an* answer, not *the*
answer. Symmetrically, right-first is what you want for `last_at_least`.

**M4. Binary searching anyway.** Not incorrect — just O(log²n). Worth naming out loud in an
interview: "I could binary search over range queries at O(log²n), or descend the tree at
O(log n); here is the descent."

### 7. Interview variations

- **"Last index with value ≥ x."** Mirror: recurse right first.
- **"First index in `[l, r]`, not `[l, n)`."** Add the symmetric prune `l > r_bound`.
- **"k-th zero in a 0/1 array with flips."** Descent on a sum tree, exactly version A.
- **"First-fit memory allocation."** A max tree over free-block sizes; `alloc(sz)` is
  `first_at_least(0, sz)`; `free` is a point update plus neighbour merging.
- **"Walk down two trees at once"** (merge sort tree / wavelet tree / persistent tree) — the
  standard route to "k-th smallest in a range" in O(log n).

### 8. Practice — no solutions

**Entry ticket**
- 704. Binary Search (to have the O(log²n) baseline in your hands)

**Core**
- 2286. Booking Concert Tickets in Groups
- 1802. Maximum Value at a Given Index in a Bounded Array (descent-flavoured, no tree needed)

**Stretch**
- 3161. Block Placement Queries
- 2940. Find Building Where Alice and Bob Can Meet

---

## Pattern 10 — Merge-sort tree (a segment tree whose nodes are sorted lists)

### 1. Intuition, no code

Sometimes the aggregate you need is not a number but *the whole multiset*. "How many elements in
`nums[l..r]` are ≤ x" cannot be answered from a sum, a min, or a max — but it can be answered
from a **sorted copy** of the range, in O(log) by `bisect`.

A merge-sort tree stores, at each node, the sorted list of that node's elements. Building it is
literally the merge step of merge sort, done bottom-up: total stored length is
`n` per level × `log n` levels = O(n log n). A query decomposes `[l, r)` into O(log n) nodes and
does one `bisect` in each: **O(log²n)**.

It is a static structure — a point update would have to re-sort O(log n) lists — and it is a
memory hog. Reach for it when the array does not change and the query is a *count by
comparison* inside a range.

### 2. Recognition — how to spot it in an unseen problem

- "how many elements in `[l, r]` are less than / greater than `x`", many queries, static array
- "the k-th smallest in `[l, r]`" — merge-sort tree + binary search on the answer, O(log³n);
  a wavelet tree or a persistent segment tree does it in O(log n) and is the CP answer
- "the smallest value in `[l, r]` that is ≥ x"

**Looks applicable, is not:** *"how many elements in the **whole array** are ≤ x"* — sort once
and `bisect`, O(log n) with no tree. The tree is only needed when `l` and `r` vary per query.
And if the queries are **offline** (all known in advance), sorting queries by `x` and sweeping
with a Fenwick is O((n + q) log n) — strictly better than O(q log²n) and much less memory. Ask
"can I see all the queries?" before building this.

### 3. Minimal template, derived from the invariant

INV: *`t[i]` is the sorted list of the array elements covered by node `i`*, on the same `2·size`
layout as Pattern 7 (padded so the merge is clean).

```python
from bisect import bisect_right

class MergeSortTree:
    """static array; count of elements <= x inside the half-open range [l, r)."""
    def __init__(self, a):
        self.n = 1
        while self.n < len(a):
            self.n <<= 1
        self.t = [[] for _ in range(2 * self.n)]
        for i, v in enumerate(a):
            self.t[self.n + i] = [v]
        for i in range(self.n - 1, 0, -1):
            L, R = self.t[2 * i], self.t[2 * i + 1]
            merged, p, q = [], 0, 0                    # the merge step of merge sort
            while p < len(L) and q < len(R):
                if L[p] <= R[q]:
                    merged.append(L[p]); p += 1
                else:
                    merged.append(R[q]); q += 1
            merged += L[p:]
            merged += R[q:]
            self.t[i] = merged

    def count_le(self, l, r, x):
        res = 0
        l += self.n; r += self.n
        while l < r:
            if l & 1:
                res += bisect_right(self.t[l], x); l += 1
            if r & 1:
                r -= 1; res += bisect_right(self.t[r], x)
            l >>= 1; r >>= 1
        return res


import random
random.seed(60)
for _ in range(400):
    n = random.randint(1, 30)
    a = [random.randint(-10, 10) for _ in range(n)]
    mt = MergeSortTree(a)
    for _ in range(60):
        l = random.randrange(n + 1); r = random.randrange(l, n + 1)
        x = random.randint(-11, 11)
        assert mt.count_le(l, r, x) == sum(1 for v in a[l:r] if v <= x), (a, l, r, x)
print("merge sort tree verified against a linear count, 400 x 60 queries")
```

Counting is commutative, so this query needs only one accumulator — Pattern 7's two-accumulator
rule applies to *order-sensitive* merges, and a count is not one.

### 4. Worked example — "how many in `[l, r]` are ≤ x", contrasted with the offline sweep

**a. Statement.** Static `nums` (n ≤ 10⁵) and `q ≤ 10⁵` queries `(l, r, x)`: how many
`i ∈ [l, r]` have `nums[i] ≤ x`?

**Thought process — what actually goes through your head, in order:**

1. I check first whether the queries are **offline** — all given up front — because that single
   fact changes the answer. Assume for now they are online (each depends on the previous
   answer), which is the case that forces the tree.
2. **First idea:** prefix counts per value. `cnt[v][i]` = how many of `nums[:i]` are ≤ v. That
   is O(n · V) memory, fine for tiny alphabets (file 07's per-symbol prefix arrays) and hopeless
   for `V = 10⁹`. Killed on memory, not on time — worth noticing, because for `V ≤ 100` it is
   the right answer and beats everything here.
3. **Second idea:** sort the whole array once and `bisect`. Answers the *global* question but
   has no notion of `[l, r]`. Killed for the same reason LC 315's global sort was killed: the
   range restriction is the hard part.
4. **The pattern becomes visible** when I ask what aggregate would answer the query for a whole
   block in O(log): a *sorted list of that block*. And "an aggregate per block, combined over
   O(log n) blocks" is a segment tree. The cue is: **the aggregate is not a scalar.**
5. Then the honest comparison. If the queries are offline, sort them by `x`, sweep the array
   values in increasing order inserting positions into a Fenwick, and answer each query as
   `bit.range_sum(l, r)` at the moment its `x` is reached: O((n + q) log n) time and O(n) memory
   versus O(q log²n) time and O(n log n) memory. The offline version wins on both axes. So the
   merge-sort tree is the *online* answer, and I say so explicitly rather than defaulting to it.

**b. Brute force.** Count in the slice per query: O(n) each, O(nq) = 10¹⁰.

**c. The key observation.** A block's answer to "how many ≤ x" depends only on the block's
*multiset*, and a sorted list answers it in O(log) for every `x`. So one preprocessing pass
buys every future threshold.

**d. Derivation.** §3.

**e. Dry run.** `a = [5, 2, 8, 1]`, padded to size 4.

Leaves: `[5] [2] [8] [1]`. Level up: `t[2] = merge([5],[2]) = [2,5]`,
`t[3] = merge([8],[1]) = [1,8]`. Root `t[1] = [1,2,5,8]`.

`count_le(1, 4, 5)` — elements `a[1], a[2], a[3]` = 2, 8, 1, so the answer is 2.

| step | l | r | `l & 1` | node consumed | `bisect_right(node, 5)` | res |
|---|---|---|---|---|---|---|
| enter | 5 | 8 | 1 | `t[5] = [2]` → l = 6 | 1 | 1 |
| — | 6 | 8 | — | `r & 1` = 0, nothing | — | 1 |
| shift | 3 | 4 | 1 | `t[3] = [1, 8]` → l = 4 | 1 (only the 1) | 2 |
| shift | 2 | 2 | loop ends | — | — | 2 |

Answer 2 ✓.

**f. Final code.** The `MergeSortTree` in §3, plus the offline alternative, both verified:

```python
class BITsmall:
    def __init__(self, n):
        self.n = n; self.t = [0] * (n + 1)
    def add(self, i, v):
        i += 1
        while i <= self.n:
            self.t[i] += v; i += i & -i
    def pre(self, k):
        s = 0
        while k > 0:
            s += self.t[k]; k -= k & -k
        return s
    def range_sum(self, l, r):
        return self.pre(r + 1) - self.pre(l)


def answer_offline(nums, queries):
    """queries = [(l, r, x)] inclusive l..r; returns counts. O((n+q) log n)."""
    order = sorted(range(len(nums)), key=lambda i: nums[i])
    qs = sorted(range(len(queries)), key=lambda j: queries[j][2])
    bit = BITsmall(len(nums))
    out = [0] * len(queries)
    p = 0
    for j in qs:
        l, r, x = queries[j]
        while p < len(order) and nums[order[p]] <= x:
            bit.add(order[p], 1); p += 1
        out[j] = bit.range_sum(l, r)
    return out


import random
random.seed(61)
for _ in range(300):
    n = random.randint(1, 25)
    a = [random.randint(-10, 10) for _ in range(n)]
    qs = [(lambda l: (l, random.randrange(l, n), random.randint(-11, 11)))(random.randrange(n))
          for _ in range(20)]
    mt = MergeSortTree(a)
    online = [mt.count_le(l, r + 1, x) for l, r, x in qs]
    offline = answer_offline(a, qs)
    truth = [sum(1 for v in a[l:r + 1] if v <= x) for l, r, x in qs]
    assert online == truth and offline == truth, (a, qs)
print("merge sort tree and the offline BIT sweep both match the linear count")
```

**g. Complexity.** *Merge-sort tree*: build **O(n log n)** time and space — `log n` levels,
each storing every element once. Query **O(log²n)** — O(log n) cover nodes × one O(log n)
`bisect` each. *Offline sweep*: **O((n + q) log n)** time, **O(n)** space — one sort of each,
then each element inserted once and each query answered by two prefix sums.

### 5. Correctness / invariant proof

*Build.* By induction on the tree, `t[i]` is the sorted multiset of node `i`'s elements: leaves
trivially, and the merge of two sorted lists is the sorted union of their multisets.

*Query.* The node set is exactly Pattern 7's canonical cover, which that proof showed is a
**disjoint** partition of `[l, r)`. Counting is additive over a disjoint partition, so summing
`bisect_right(node, x)` over the cover counts each qualifying element exactly once.

*Why order does not matter here.* Unlike Pattern 7's general merge, `+` on counts is
commutative and associative, so a single accumulator is correct.

### 6. Common mistakes, each with a concrete counterexample

**M1. `bisect_left` when you want "≤ x".**

```python
from bisect import bisect_left, bisect_right
node = [1, 3, 3, 7]
print("M1: count <= 3 with bisect_right =", bisect_right(node, 3),
      " with bisect_left =", bisect_left(node, 3))
assert bisect_right(node, 3) == 3 and bisect_left(node, 3) == 1
```

**Node `[1,3,3,7]`, count of elements ≤ 3. Wrong output 1. Right output 3.** `bisect_left`
counts elements **strictly** less than `x`; that is the right call for "< x" and the wrong one
for "≤ x".

**M2. Trying to update it.** A point update must re-sort or re-merge every node on the path,
each of which can be Θ(n) long. If updates are needed, this is the wrong structure — use a
Fenwick over compressed values with an offline sweep, or a BIT-of-BITs.

**M3. Ignoring memory.** At `n = 10⁵` the tree stores about 1.7·10⁶ integers across ~2·10⁵
Python lists. In CPython that is well over 100 MB with list-of-list overhead — enough to MLE.
Flattening into one array with per-node offsets fixes it, at the cost of readability.

**M4. Building it when the queries are offline.** The sweep in §4f is faster *and* uses O(n)
memory. Always ask.

### 7. Interview variations

- **"k-th smallest in `[l, r]`."** Binary search the answer over the value axis, using
  `count_le` as the predicate: O(log³n). A **wavelet tree** or a **persistent segment tree**
  does it in O(log n); mention them by name.
- **"Smallest value ≥ x in `[l, r]`."** Same tree, `bisect_left` and take the min over cover
  nodes.
- **"Count in `[l, r]` with value in `[x, y]`."** `count_le(r+1, y) − count_le(r+1, x−1)` per
  cover node, or two full queries.
- **"Distinct values in `[l, r]`."** *Not* this structure — distinct-count does not decompose
  over a disjoint cover. Offline with a BIT over "last occurrence", or Mo's algorithm.
- **"Make it online with updates."** BIT of sorted lists (O(log²n) query, O(log²n) update with a
  `SortedList` at each node), or a 2-D BIT after compression.

### 8. Practice — no solutions

**Entry ticket**
- 1150. Check If a Number Is Majority Element in a Sorted Array

**Core**
- 2080. Range Frequency Queries
- 1157. Online Majority Element In Subarray

**Stretch**
- 2286. Booking Concert Tickets in Groups
- 3161. Block Placement Queries

---

# Part 3 — Sparse table

## Pattern 11 — O(1) range queries on a static array, for idempotent operators only

### 1. Intuition, no code

Precompute the answer for every block whose length is a power of two:
`st[j][i] = a[i] ⊕ a[i+1] ⊕ … ⊕ a[i + 2^j − 1]`. There are `log n` levels and `n` starts per
level, so `O(n log n)` cells, and each is built from two cells one level down:
`st[j][i] = st[j−1][i] ⊕ st[j−1][i + 2^{j−1}]`.

Now answer `[l, r]`. Let `j = ⌊log₂(r − l + 1)⌋`, the largest power of two that fits. **Two**
blocks of that length cover the range: one anchored at `l`, one *ending* at `r`. Since
`2^j > (r − l + 1)/2`, they together reach past the middle from both sides, so their union is
exactly `[l, r]` — but they **overlap**.

```
 l                                                   r
 |------------------ length 13 ----------------------|
 |<---------- 8 ---------->|
                 |<---------- 8 ---------->|
                 ^^^^^^^^^^^ overlap: 3 elements counted twice
```

For `min`, counting an element twice changes nothing: `min(x, x) = x`. That is **idempotence**,
and it is the entire licence for this structure. For `+` the overlap is added twice and the
answer is simply wrong. There is no clever fix — a sum needs a *disjoint* cover, which is what
prefix sums (O(1), invertible) and segment trees (O(log n), any monoid) provide.

**The doubling table, three ways.** This is the unifying observation of the whole file:

| Structure | Table | Decomposition | Needs |
|---|---|---|---|
| Fenwick query | blocks sized `lowbit(k)` | **disjoint** powers of two | a group (for range from prefixes) |
| Binary lifting | `up[j][v] = up[j−1][up[j−1][v]]` | **disjoint** powers of two (the bits of `k`) | nothing extra — jumps compose exactly |
| Sparse table | `st[j][i]` | **overlapping** — two blocks | **idempotence**, to make the overlap free |

Same table, built the same way. What differs is whether the decomposition is disjoint (any
monoid, but O(log n) pieces) or overlapping (O(1) pieces, but idempotence required).

### 2. Recognition — how to spot it in an unseen problem

All three must hold:

- **static array** — no updates, ever. One update invalidates O(n log n) cells.
- **idempotent, associative operator** — `min`, `max`, `gcd`, `lcm`(careful with overflow, but
  Python has none), bitwise `and`, bitwise `or`. Idempotence is `x ⊕ x = x`, and §0.2 verified
  which operators have it.
- **enough queries to amortise the build** — the build is O(n log n); if you have O(1) queries,
  just loop. Roughly, sparse tables pay off from `q ≳ log n` queries.

**Looks applicable, is not:** *LC 239 Sliding Window Maximum*. Static array, `max`, many range
queries — all three boxes ticked, and a sparse table gives O(n log n) build + O(1) per window,
so O(n log n) total. But a **monotonic deque** is O(n) total with O(k) memory, because the
windows move by one each time and the deque exploits that. Sparse table is the right answer only
when the ranges are *arbitrary*, not sliding.

**Also looks applicable, is not:** anything with `+`, `*`, `^`, or matrix product. Not
idempotent → not a sparse table. Sum has prefix sums; matrix product has a segment tree.

### 3. Minimal template, derived from the invariant

INV: *`st[j][i] = a[i] ⊕ … ⊕ a[i + 2^j − 1]`, defined for `0 ≤ i ≤ n − 2^j`.*

The build recurrence follows from splitting a block of length `2^j` into two halves of length
`2^{j−1}` — a *disjoint* split, so it needs only associativity.

The query needs the largest `j` with `2^j ≤ r − l + 1`. Computing it with `math.log2` is a
float and is wrong at exact powers of two on some inputs; the safe integer versions are
`(r - l + 1).bit_length() - 1` or a precomputed `log` table (faster in a tight loop).

```python
from math import gcd

class SparseTable:
    """static range query in O(1). ONLY for idempotent associative ops."""
    def __init__(self, a, op=min):
        self.op = op
        n = len(a)
        self.log = [0] * (n + 1)
        for i in range(2, n + 1):
            self.log[i] = self.log[i >> 1] + 1          # floor(log2(i)), integer-only
        self.st = [list(a)]                             # level 0: blocks of length 1
        j = 1
        while (1 << j) <= n:
            prev = self.st[-1]
            half = 1 << (j - 1)
            self.st.append([op(prev[i], prev[i + half])
                            for i in range(n - (1 << j) + 1)])
            j += 1

    def query(self, l, r):                              # INCLUSIVE, requires l <= r
        j = self.log[r - l + 1]                         # largest power of two that fits
        return self.op(self.st[j][l], self.st[j][r - (1 << j) + 1])


import random
from functools import reduce
random.seed(40)
CASES = [(min, min),
         (max, max),
         (gcd, lambda s: reduce(gcd, s)),
         (lambda x, y: x & y, lambda s: reduce(lambda p, q: p & q, s)),
         (lambda x, y: x | y, lambda s: reduce(lambda p, q: p | q, s))]
for op, ref in CASES:
    for _ in range(300):
        n = random.randint(1, 40)
        a = [random.randint(1, 60) for _ in range(n)]
        st = SparseTable(a, op)
        for _ in range(80):
            l = random.randrange(n); r = random.randrange(l, n)
            assert st.query(l, r) == ref(a[l:r + 1]), (a, l, r)
print("sparse table verified for min/max/gcd/and/or on 1500 random arrays")
```

**Why the two blocks cover exactly `[l, r]`.** Let `len = r − l + 1` and `j = ⌊log₂ len⌋`, so
`2^j ≤ len < 2^{j+1}`. The left block is `[l, l + 2^j − 1]`; the right block is
`[r − 2^j + 1, r]`. Their union starts at `l` and ends at `r`. They meet or overlap iff
`r − 2^j + 1 ≤ l + 2^j`, i.e. `len ≤ 2^{j+1}` — true. And the right block's start is ≥ `l`
because `2^j ≤ len`. So the union is exactly `[l, r]`, with an overlap of `2^{j+1} − len` ≥ 0
elements.

### 3.2 Exactly why `+` is excluded — run it

```python
st_sum = SparseTable([1, 2, 3], lambda x, y: x + y)
got = st_sum.query(0, 2)
print("sparse table with '+' on [1,2,3], query(0,2) =", got, " truth", sum([1, 2, 3]))
assert got == 8 and sum([1, 2, 3]) == 6

st_mul = SparseTable([2, 3, 5], lambda x, y: x * y)
print("sparse table with '*' on [2,3,5], query(0,2) =", st_mul.query(0, 2), " truth 30")
assert st_mul.query(0, 2) == 90

st_xor = SparseTable([1, 2, 4], lambda x, y: x ^ y)
print("sparse table with '^' on [1,2,4], query(0,2) =", st_xor.query(0, 2),
      " truth", 1 ^ 2 ^ 4)
assert st_xor.query(0, 2) == 5 and (1 ^ 2 ^ 4) == 7
```

**`[1,2,3]`, sum over `[0,2]`. Wrong output 8. Right output 6** — the element `2` is in both
blocks and is added twice (`3 + 5 = 8`, and `8 − 2 = 6`). **`[2,3,5]`, product. Wrong 90, right
30** — the 3 is multiplied twice. **`[1,2,4]`, XOR. Wrong 5, right 7** — and note the XOR case
is the instructive one: XOR is a *group* (its own inverse) so prefix XOR works perfectly, yet it
is not *idempotent* (`x ^ x = 0`), so the sparse table double-counts and cancels the 2. **Group
and idempotent are different properties, and this structure needs the second one.**

### 3.3 The disjoint sparse table — the escape hatch, named

There *is* an O(n log n)-build, O(1)-query structure for **any** associative operator: the
**disjoint sparse table**. At level `j` it splits the array into blocks of length `2^{j+1}` and
precomputes, for each block, prefix aggregates from the block's midpoint rightwards and suffix
aggregates leftwards. A query `[l, r]` finds the level at which `l` and `r` first fall on
opposite sides of a block midpoint — computable from `(l ^ r).bit_length()` — and answers with
**one** suffix value and **one** prefix value, which are *disjoint*. No idempotence needed.

It is rarely worth writing (a segment tree is O(log n) and universal, and the constants are
close), but knowing the name is worth a lot in an interview: it is the correct answer to "can
you do O(1) range sum on a static array without prefix sums?" and to "what if the operator has
no inverse *and* is not idempotent?".

### 4. Worked example — static range-minimum with many queries

**a. Statement.** Given a fixed array `a` (n ≤ 2·10⁵) and `q ≤ 10⁶` queries `(l, r)`, output
`min(a[l..r])` for each.

**Thought process — what actually goes through your head, in order:**

1. First numbers: `q = 10⁶`. Anything O(log n) per query is 10⁶ × 18 = 1.8·10⁷ Python-level
   operations, which in CPython is a few seconds — borderline. Anything O(1) per query is 10⁶
   operations. So the query cost is what I am optimising, and I should be willing to pay a
   larger build.
2. **First idea:** prefix minima. `premin[i] = min(a[:i])`. Then... nothing. §0.3's
   counterexample: two arrays with identical prefix minima have different range minima. Killed
   in one line, and it is the same wall as everywhere else in this file — **`min` has no
   inverse.**
3. **Second idea:** a segment tree. O(log n) per query, so 1.8·10⁷ operations, and it also
   supports updates I do not need. Correct but I am paying for a feature the problem does not
   ask for. That is the cue to look for something cheaper: *the array is static*, and static is
   a licence to precompute.
4. **The pattern becomes visible** at the question "what would I have to have precomputed to
   answer in O(1)?" — the answer for *this exact range*, which is impossible (there are n²/2 of
   them), or the answer for a **small family of ranges that can cover any range in O(1) pieces**.
   Powers of two do it in two pieces. The overlap then has to be free, and for `min` it is.
5. Check before writing: memory. `n log n = 2·10⁵ × 18 = 3.6·10⁶` Python ints in nested lists —
   about 30 MB of pointers plus the int objects. That fits, but it is worth noticing; for
   `n = 10⁶` it would not, and the answer would revert to a segment tree or to the O(n)
   Method-of-Four-Russians RMQ (which nobody writes).

**b. Brute force.** `min(a[l:r+1])` per query: O(n) each, O(nq) = 2·10¹¹.

**c. The key observation.** For an **idempotent** operator, a range does not need a disjoint
cover — an overlapping cover works — and any range can be covered by exactly **two**
power-of-two blocks.

**d. Derivation.** §3.

**e. Dry run.** `a = [5, 2, 8, 1, 9]`.

Level 0 (length 1): `[5, 2, 8, 1, 9]`
Level 1 (length 2): `[min(5,2), min(2,8), min(8,1), min(1,9)] = [2, 2, 1, 1]`
Level 2 (length 4): `[min(st1[0], st1[2]), min(st1[1], st1[3])] = [min(2,1), min(2,1)] = [1, 1]`

`query(1, 3)`: `len = 3`, `j = log[3] = 1`, blocks at `l = 1` and `r − 2 + 1 = 2`:
`min(st1[1], st1[2]) = min(2, 1) = 1`. Truth `min(2, 8, 1) = 1` ✓ — and note element `a[2] = 8`
is in both blocks, harmlessly.

`query(0, 4)`: `len = 5`, `j = log[5] = 2`, blocks at `0` and `4 − 4 + 1 = 1`:
`min(st2[0], st2[1]) = min(1, 1) = 1`. Truth 1 ✓ — here the overlap is three elements wide.

**f. Final code** (executed; verified against `min()` over the slice, and timed):

```python
import time

random.seed(41)
n = 200_000
a = [random.randrange(10 ** 9) for _ in range(n)]

t0 = time.perf_counter()
st = SparseTable(a, min)
t_build = time.perf_counter() - t0

qs = [(lambda l: (l, random.randrange(l, n)))(random.randrange(n)) for _ in range(200_000)]

t0 = time.perf_counter()
res_sparse = [st.query(l, r) for l, r in qs]
t_sparse = time.perf_counter() - t0

# correctness spot-check against the slice minimum on 2000 of the queries
for l, r in qs[:2000]:
    assert st.query(l, r) == min(a[l:r + 1])

t0 = time.perf_counter()
res_naive = [min(a[l:r + 1]) for l, r in qs[:2000]]
t_naive = time.perf_counter() - t0

print(f"sparse table: build {t_build*1000:.0f} ms for n={n}, "
      f"{len(qs)} queries in {t_sparse*1000:.0f} ms")
print(f"naive min() over the slice: {t_naive*1000:.0f} ms for just 2000 queries "
      f"(~{t_naive/2000*len(qs)*1000:.0f} ms for all {len(qs)})")
assert res_sparse[:2000] == res_naive
```

```
sparse table: build 381 ms for n=200000, 200000 queries in 95 ms
naive min() over the slice: 1007 ms for just 2000 queries (~100707 ms for all 200000)
```

(Absolute times are machine-dependent; the *ratio* is the point.) The build dominates, and the
queries come out roughly **1000× cheaper** than the naive slice minimum. Note the naive version
is *C-speed* `min()` on a slice and still loses by three orders of magnitude — that is the O(n)
versus O(1) gap, not a constant-factor story.

**g. Complexity.** Build **O(n log n)** time and space — `⌊log₂n⌋ + 1` levels, each with ≤ n
entries, each entry one `op` call. Query **O(1)** — one table lookup for `j`, two array reads,
one `op`. The O(1) is genuine, not amortised.

### 5. Correctness / invariant proof

*Build.* Induction on `j`. Level 0 satisfies INV by construction. For `j ≥ 1`, the block
`[i, i + 2^j − 1]` splits into `[i, i + 2^{j−1} − 1]` and `[i + 2^{j−1}, i + 2^j − 1]`, which are
disjoint, adjacent and each of length `2^{j−1}` — so by the induction hypothesis they are
`st[j−1][i]` and `st[j−1][i + 2^{j−1}]`, and associativity gives `st[j][i]` correctly.

*Query.* With `j = ⌊log₂ len⌋`, §3 showed the two blocks' union is exactly `[l, r]`. Write
`[l, r] = A ∪ B` with `A` and `B` those blocks and `A ∩ B = C` (possibly empty). Then
`op(agg(A), agg(B))`, by associativity and commutativity of the *multiset union*, equals the
aggregate of the multiset `A ⊎ B` = `[l, r]` with the elements of `C` repeated. Idempotence
(`x ⊕ x = x`) plus associativity and commutativity means repeated elements contribute nothing
extra, so the result equals `agg([l, r])`. ∎

**Note what the proof needs beyond idempotence: commutativity.** `min`, `max`, `gcd`, `and`,
`or` are all commutative, so this is not a practical restriction — but a non-commutative
idempotent operator (e.g. "take the left argument") would break the argument, because the two
blocks are not merged in a single left-to-right order.

*Why `+` fails.* The proof's last step is the only one that uses idempotence, and it is exactly
where sum breaks: `agg(A ⊎ B) = agg([l,r]) + agg(C)`, and `agg(C) ≠ 0` in general. §3.2 is that
sentence made concrete.

### 6. Common mistakes, each with a concrete counterexample

**M1. Using it for a non-idempotent operator.** §3.2 — three verified counterexamples,
including the XOR one that people find most surprising.

**M2. Float `log2` for the level.** Round-off can pick `j` one too large, indexing past the end
of a level:

```python
import math
n = 3
# the integer computations agree everywhere
for length in range(1, 100000):
    assert (length.bit_length() - 1) == int(math.floor(math.log2(length)))
# but the float version is a landmine at large exact powers of two:
big = 2 ** 49
print("M2: math.log2(2**49 - 1) =", repr(math.log2(big - 1)),
      "-> floor gives", math.floor(math.log2(big - 1)), " correct", (big - 1).bit_length() - 1)
assert math.floor(math.log2(big - 1)) == 49          # WRONG: should be 48
assert (big - 1).bit_length() - 1 == 48
```

**Input `length = 2⁴⁹ − 1`. `math.log2` rounds to exactly 49.0, so `floor` gives 49. Correct
answer 48.** With `j = 49` the query reads `st[49]`, which does not exist for that array — an
`IndexError` if you are lucky, a wrong block if the table happens to be bigger. Use
`bit_length()` or a precomputed integer `log` table.

**M3. Building a level that runs off the end.** Level `j` has `n − 2^j + 1` entries, not `n`.
Writing `range(n)` gives an `IndexError` on `prev[i + half]`; writing `range(n - half)` gives a
*too long* level whose tail entries are garbage — and the query only reads those tails for
ranges near the end of the array, so it fails on exactly the inputs your small tests do not
have.

**M4. Empty ranges.** `query(l, r)` assumes `l ≤ r`; with `l > r`, `r − l + 1 ≤ 0` and
`self.log[negative]` silently indexes from the end of the log table. Guard at the call site.

**M5. Using it when the array changes.** One point update invalidates up to `log n` entries per
level — O(log²n) if you recompute carefully, but the standard implementation has no update
method at all, and adding one is a sign you wanted a segment tree.

**M6. Memory.** `n log n` Python ints in nested lists. At `n = 10⁶` this is ~2·10⁷ list slots
(≈160 MB of pointers alone) and will MLE. Above ~3·10⁵ elements, prefer a segment tree.

### 7. Interview variations

- **"Range GCD queries, static."** Same table with `op = gcd`. Note `gcd` is idempotent
  (`gcd(x, x) = x`) — this is the second-most-common sparse table after min/max.
- **"Range sum, static, O(1)."** Prefix sums (file 07). If asked "without prefix sums", the
  answer is the **disjoint sparse table** (§3.3).
- **"LCA in a tree, O(1) per query."** Euler tour + RMQ on the depth array → a sparse table.
  This is the classic application and the reason sparse tables appear in graph files
  (file **30**).
- **"The array changes rarely — say k times total."** Rebuild after each change: O(k n log n).
  If `k` is small this beats a segment tree.
- **"O(n) build and O(1) query?"** Exists — sparse table over block minima plus in-block masks
  (the "Method of Four Russians" / Fischer–Heun structure). Name it; nobody writes it in an
  interview.
- **"2-D sparse table for submatrix minima."** `st[jr][jc][i][j]`, O(nm log n log m) memory, and
  a query is **four** overlapping blocks. Works for the same reason and only for idempotent ops.

### 8. Practice — no solutions

**Entry ticket**
- 239. Sliding Window Maximum (do it with a monotonic deque first, so you can feel the difference)

**Core**
- 1521. Find a Value of a Mysterious Function Closest to Target (range AND — idempotent)
- 2411. Smallest Subarrays With Maximum Bitwise OR

**Stretch**
- 1074. Number of Submatrices That Sum to Target (contrast: needs sums, so *not* a sparse table)
- 2179. Count Good Triplets in an Array
- 1856. Maximum Subarray Min-Product (sparse table or monotonic stack — compare them)

---

# Part 4 — Coordinate compression

## Pattern 12 — Replace values by their ranks

### 1. Intuition, no code

Every structure in this file is indexed by a *dense* integer range. Real problems hand you
values up to 10⁹, or times, or coordinates — sparse and enormous. But an array of `n` elements
contains at most `n` distinct values, so the *interesting* coordinates are few even when the
range is vast.

Coordinate compression is the two-line change of variable that maps them onto `0 … m−1`:

```
xs   = sorted(set(values))          # the universe, in order
rank = {v: i for i, v in enumerate(xs)}
```

It is **order-preserving**: `u < v ⟺ rank[u] < rank[v]` for `u, v` in the universe. That is the
only property the structures need, and it is why compression is legal for every
comparison-based question (rank, k-th, count-less) and *illegal* for anything that depends on
the actual arithmetic gaps between values — distances, lengths, sums.

That last sentence is the whole difficulty. **When the answer is a count of items, compress the
points. When the answer is a length or an area, compress the gaps.** §2's counterexample makes
the difference concrete.

### 2. Recognition — how to spot it in an unseen problem

- values or coordinates up to 10⁹, but at most 10⁵ of them appear
- "the array can contain any 32-bit integer" together with a structure indexed by value
- interval problems where only the endpoints matter (LC 218, 699, 850)
- offline problems generally: if you can see every coordinate up front, compress; if you cannot,
  you need a dynamic segment tree instead (Pattern 8's LC 715).

**Looks applicable, is not:** *"how many integer points are covered by at least one interval"*
with intervals over 10⁹. Compressing the endpoints and counting *cells* gives the number of
distinct maximal segments, not the number of integer points. You must weight each cell by its
width. Verified:

```python
intervals = [(1, 10), (100, 200)]                  # closed; covers 10 + 101 = 111 integers
xs = sorted({p for l, r in intervals for p in (l, r + 1)})
cells = len(xs) - 1
covered_cells = 0
covered_points = 0
for i in range(cells):
    lo, hi = xs[i], xs[i + 1]                      # the cell is [lo, hi)
    if any(l <= lo and hi - 1 <= r for l, r in intervals):
        covered_cells += 1
        covered_points += hi - lo                  # WEIGHT by the width
print("counting cells gives", covered_cells, " counting points gives", covered_points)
assert covered_cells == 2 and covered_points == 111
```

**Counting cells: 2. Counting points: 111.** If the question is "how many integers are covered",
the cell count is off by a factor of 55. This is trick 26, and it is the single most common
compression bug.

### 3. Minimal template, derived from the invariant

INV: *`xs` is sorted with no duplicates, `rank[v] = bisect_left(xs, v)` for every `v ∈ xs`, and
the map is strictly order-preserving on the universe.*

```python
from bisect import bisect_left, bisect_right

def compress(values):
    xs = sorted(set(values))                        # set() FIRST: duplicates must share a rank
    return xs, {v: i for i, v in enumerate(xs)}

import random
random.seed(42)
for _ in range(500):
    vals = [random.randint(-20, 20) for _ in range(random.randint(1, 30))]
    xs, rank = compress(vals)
    assert len(xs) == len(set(vals))                            # one slot per distinct value
    assert all(xs[rank[v]] == v for v in vals)                  # round-trip
    assert all(rank[v] == bisect_left(xs, v) for v in vals)     # dict == bisect, on the universe
    assert all((u < v) == (rank[u] < rank[v]) for u in xs for v in xs)   # order preserved
print("compression identities verified on 500 random inputs")
```

**Three lookup forms, and when each is right:**

| You need | Use | Why |
|---|---|---|
| the rank of a value **known to be in the universe** | `rank[v]` | O(1); raises `KeyError` if you were wrong, which is a *feature* |
| "how many universe entries are `< x`", `x` arbitrary | `bisect_left(xs, x)` | works for `x ∉ xs`; this is the count of strictly-smaller |
| "how many universe entries are `≤ x`", `x` arbitrary | `bisect_right(xs, x)` | the `≤` version |
| a **closed** interval `[l, r]` indexed by left endpoint | put `r + 1` in the universe too | so that "the cell after `r`" exists (trick 27) |
| a **length or area** | build cells from *consecutive pairs* and weight by `xs[i+1] − xs[i]` | trick 26 |

### 4. Worked example — LC 850 Rectangle Area II (compression of both axes)

**a. Statement.** Given axis-aligned rectangles `[x1, y1, x2, y2]`, return the total area covered
by at least one, modulo 10⁹+7. Constraints: `1 ≤ n ≤ 200`, `0 ≤ coordinates ≤ 10⁹`.

**Thought process — what actually goes through your head, in order:**

1. `n ≤ 200`, coordinates to 10⁹. So the *number* of rectangles is tiny and the *coordinate
   range* is huge — the classic shape that says "compress". After compression there are ≤ 400
   distinct x values and ≤ 400 distinct y values, hence ≤ 399 × 399 ≈ 1.6·10⁵ cells. Checking
   every cell against every rectangle is 1.6·10⁵ × 200 = 3.2·10⁷, which is acceptable in Python
   if the inner loop is tight, and definitely acceptable as a first solution.
2. **First idea, and the bug I would have shipped:** compress the coordinates and treat each
   compressed *point* as a unit cell of area 1. That gives an answer in "cells", which is a
   topological count and has nothing to do with area. On the input `[[0,0,1,1],[0,0,1000,1000]]`
   it reports 1 instead of 10⁶. Killed by §2's counterexample, in its 2-D form.
3. **Fix:** cell `(i, j)` represents the *rectangle* `[xs[i], xs[i+1]) × [ys[j], ys[j+1])`, whose
   area is `(xs[i+1] − xs[i]) · (ys[j+1] − ys[j])`. Compress **gaps**, not points.
4. **The half-open decision.** A rectangle `[x1, x2] × [y1, y2]` in this problem is really the
   half-open region `[x1, x2) × [y1, y2)` — its area is `(x2−x1)(y2−y1)`, so the right edge is
   not included. So cell `(i, j)` is covered by rectangle `R` iff `x1 ≤ xs[i]` and
   `xs[i+1] ≤ x2` — and because the cell boundaries are *exactly* the rectangle boundaries, this
   is equivalent to the cheaper `x1 ≤ xs[i] < x2`. Getting this wrong by one gives either
   double-counted seams or missing strips.
5. **The pattern becomes visible** at "the answer is an area, so the cells must carry weights".
   That is the general rule, and it is what separates this problem from LC 315 where the cells
   are pure ranks with no weight at all.

**b. Brute force.** Rasterise the plane: impossible at 10⁹. Inclusion–exclusion over subsets of
rectangles: `2ⁿ` = 2²⁰⁰ terms. Both dead, which is why compression is not an optimisation here
but the only route.

**c. The key observation.** The union's boundary lies on the rectangles' own edges, so the plane
decomposes into ≤ (2n−1)² axis-aligned cells, each **entirely inside or entirely outside** every
rectangle. Coverage is therefore constant on a cell, and the area is a weighted count.

**d. Derivation.** `xs = sorted(set of all x1, x2)`, `ys` likewise. For each cell
`(i, j)` with `i < len(xs)−1`, `j < len(ys)−1`, test whether any rectangle covers it. If so add
`(xs[i+1] − xs[i]) · (ys[j+1] − ys[j])`.

**e. Dry run** on `[[0,0,2,2],[1,0,2,3]]`.

`xs = [0, 1, 2]`, `ys = [0, 2, 3]`. Cells:

| cell (i,j) | x-span | y-span | area | covered by |
|---|---|---|---|---|
| (0,0) | `[0,1)` | `[0,2)` | 1×2 = 2 | rect 1 |
| (0,1) | `[0,1)` | `[2,3)` | 1×1 = 1 | neither (rect 1 ends at y=2, rect 2 starts at x=1) |
| (1,0) | `[1,2)` | `[0,2)` | 1×2 = 2 | both |
| (1,1) | `[1,2)` | `[2,3)` | 1×1 = 1 | rect 2 |

Total covered area = 2 + 2 + 1 = **5**. Truth: rect 1 has area 4, rect 2 has area 3, their
overlap is `[1,2)×[0,2)` = 2, so `4 + 3 − 2 = 5` ✓.

**f. Final code** (executed; cross-checked against a dense rasteriser on 800 random small
inputs):

```python
MOD = 10 ** 9 + 7

def rectangleArea(rectangles):
    xs = sorted({v for r in rectangles for v in (r[0], r[2])})
    ys = sorted({v for r in rectangles for v in (r[1], r[3])})
    total = 0
    for i in range(len(xs) - 1):
        x_lo, x_hi = xs[i], xs[i + 1]
        wide = [r for r in rectangles if r[0] <= x_lo and x_hi <= r[2]]   # active in this strip
        if not wide:
            continue
        for j in range(len(ys) - 1):
            y_lo, y_hi = ys[j], ys[j + 1]
            if any(r[1] <= y_lo and y_hi <= r[3] for r in wide):
                total += (x_hi - x_lo) * (y_hi - y_lo)                    # WEIGHTED, not counted
    return total % MOD


def rectangleArea_brute(rectangles):
    """dense rasteriser; only valid for small coordinates."""
    cells = set()
    for x1, y1, x2, y2 in rectangles:
        for x in range(x1, x2):
            for y in range(y1, y2):
                cells.add((x, y))
    return len(cells) % MOD


import random
random.seed(85)
for _ in range(800):
    rects = []
    for _ in range(random.randint(1, 5)):
        x1 = random.randint(0, 6); x2 = x1 + random.randint(1, 5)
        y1 = random.randint(0, 6); y2 = y1 + random.randint(1, 5)
        rects.append([x1, y1, x2, y2])
    assert rectangleArea(rects) == rectangleArea_brute(rects), rects
assert rectangleArea([[0, 0, 2, 2], [1, 0, 2, 3], [1, 0, 3, 1]]) == 6
assert rectangleArea([[0, 0, 1000000000, 1000000000]]) == 49          # 10^18 mod (10^9+7)
print("LC 850 verified against a dense rasteriser on 800 random inputs")
```

The last assertion is the one that catches the "count cells instead of area" bug: a single
enormous rectangle has one cell and area 10¹⁸.

**g. Complexity.** Time **O(n² · n) = O(n³)** as written — ≤ 2n x-strips × ≤ 2n y-cells × n
rectangles in the inner `any`, which is 200³ = 8·10⁶ with the strip pre-filter cutting it much
further in practice. The O(n² log n) sweep-line-plus-segment-tree version replaces the inner
`any` with a lazy "covered length" tree (Pattern 8's §7); at `n ≤ 200` it is not
needed. Space **O(n)** for the two universes.

### 5. Correctness / invariant proof

*Order preservation.* `xs` is `sorted(set(...))`, so it is strictly increasing;
`rank[v] = ` position in `xs`; hence `u < v ⟺ rank[u] < rank[v]` for `u, v ∈ xs`. Any algorithm
that consults values only through `<`, `≤`, `=` therefore behaves identically before and after
compression. That is the licence for LC 315/493/327.

*Weighting.* For interval/area problems the algorithm consults values through *subtraction*, not
just comparison, so compression is **not** transparent — and the fix is to carry the original
widths as weights. The cell decomposition is correct because every rectangle boundary is a
compressed coordinate, so no cell is split by a boundary, so coverage is constant on each cell.

*Completeness of the universe.* Every coordinate the algorithm ever compares must be in the
universe, or `rank[...]` raises (loud) or `bisect` silently maps it between two ranks (quiet,
and usually still correct if you use `bisect` deliberately — see the LC 327 bounds). The rule:
**put every value you will ever look up in the universe, and use `bisect` for the ones you
cannot.**

### 6. Common mistakes, each with a concrete counterexample

**M1. Counting cells when the answer is a length or an area.** §2 — 2 versus 111.

**M2. Forgetting `set()`.** Duplicates get distinct ranks, the structure is over-sized, and
`rank[v]` keeps only the last occurrence:

```python
vals = [7, 7, 3]
bad = {v: i for i, v in enumerate(sorted(vals))}      # BUG: no set()
good = {v: i for i, v in enumerate(sorted(set(vals)))}
print("M2: bad", bad, " good", good, "  universe sizes", len(sorted(vals)), len(set(vals)))
assert bad == {3: 0, 7: 2} and good == {3: 0, 7: 1}
assert bad[7] != bisect_left(sorted(set(vals)), 7)    # rank[] and bisect now disagree
```

**M3. Omitting `r + 1` for closed intervals.** If cells are indexed by left endpoint and
intervals are closed, `[2, 4]` and `[5, 7]` are adjacent, not overlapping — but without 5 in the
universe there is no boundary between them:

```python
ivs = [(2, 4), (5, 7)]
without = sorted({p for l, r in ivs for p in (l, r)})
with_plus = sorted({p for l, r in ivs for p in (l, r + 1)})
print("M3: universe without r+1:", without, "  with r+1:", with_plus)
assert without == [2, 4, 5, 7] and with_plus == [2, 5, 8]
# with r+1, the cells are [2,5) and [5,8) -- exactly the two intervals, correctly separated
assert [with_plus[i + 1] - with_plus[i] for i in range(len(with_plus) - 1)] == [3, 3]
```

Each closed interval has 3 integers, and the `r+1` universe gives cells of width 3 each. The
naive universe gives cells `[2,4)`, `[4,5)`, `[5,7)` — three cells of widths 2, 1, 2, which
neither matches the intervals nor sums to 6.

**M4. Compressing only one side of a transformed comparison.** LC 493's `nums[i] > 2·nums[j]`
needs both `nums` and `2·nums` in the universe; compressing only `nums` and then computing
`rank[2*v]` raises `KeyError` on almost every input.

**M5. `rank[x]` for an `x` outside the universe.** Use `bisect_left`/`bisect_right`. LC 327's
`p − upper` and `p − lower` are the canonical case.

**M6. Assuming compression preserves *gaps*.** It preserves order and nothing else. Any median,
average, distance, or "difference between adjacent elements" computed on ranks is meaningless:

```python
vals = [1, 2, 1000]
xs, rank = compress(vals)
print("M6: mean of values", sum(vals) / 3, "  mean of ranks", sum(rank[v] for v in vals) / 3)
assert sum(vals) / 3 > 300 and sum(rank[v] for v in vals) / 3 == 1.0
```

### 7. Interview variations

- **"Compress two axes."** Independently, as in LC 850. The cell count is the product.
- **"Compress times, not values."** Identical machinery; the universe is the set of event times.
- **"You cannot see the coordinates in advance."** Compression is impossible. Use a **dynamic
  segment tree** over the full range (Pattern 8's `RangeModuleSeg`), or a balanced BST.
- **"Compress on the fly as new values arrive."** A `SortedList` plus `bisect` gives ranks that
  shift as you insert — usually a sign the problem wants a dynamic tree instead.
- **"Do it without a dict."** `bisect_left(xs, v)` everywhere: O(log n) instead of O(1), but no
  extra memory and no `KeyError` risk. Often the better choice.

### 8. Practice — no solutions

**Entry ticket**
- 1331. Rank Transform of an Array
- 2418. Sort the People

**Core**
- 315. Count of Smaller Numbers After Self
- 493. Reverse Pairs
- 699. Falling Squares
- 2251. Number of Flowers in Full Bloom

**Stretch**
- 850. Rectangle Area II
- 218. The Skyline Problem
- 715. Range Module

---

# Part 5 — Union-Find extras

> The basics — `find`, `union`, connected components, Kruskal — are in file **20**. This part
> covers the four extensions that file does not have: the α(n) argument (so the cost table is
> not folklore), rollback, weighted/parity DSU, and small-to-large merging.

## Pattern 13 — DSU with union by size and path compression: what each heuristic actually buys

### 1. Intuition, no code

A DSU is a forest where each tree is one equivalence class and the root is the class's name.
`find` walks to the root; `union` links one root under another. Both heuristics attack the same
enemy — **long paths** — from opposite directions:

- **Union by size (or rank)** *prevents* long paths: always hang the smaller tree under the
  larger root, so a node's depth increases only when its component merges into one at least as
  big, which at least doubles the component size. A node's depth is therefore ≤ log₂n.
- **Path compression** *destroys* long paths after the fact: every `find` re-parents every node
  on the walked path directly to the root, so the work is never repeated.

Either alone gives O(log n). Together they give **O(α(n))** amortised, where α is the inverse
Ackermann function — a function that reaches 4 only for `n` beyond the number of atoms in the
observable universe. So in practice: constant.

The right mental model is not "the tree is short". It is: *union by size keeps the tree short
enough that the first walk is cheap; path compression makes sure you only ever pay for a path
once.*

### 2. Recognition — how to spot it in an unseen problem

- "are `x` and `y` connected **after the first k edges**" — the "after k" is the tell
- "how many groups are there", "size of the largest group", with merges arriving over time
- "process edges in increasing weight, keep the ones that join two components" — Kruskal
- "equations `a == b`, `c != d`; is this satisfiable?" — LC 990
- accounts/emails merging, islands as edges arrive (LC 305), friend circles

**Looks applicable, is not:** *"is this graph bipartite"* on a **static** graph — a BFS 2-colour
is O(V + E) and simpler. DSU wins when the edges *arrive online* (Pattern 15's parity DSU).

**Also looks applicable, is not:** anything needing **deletion** of an edge, or "components at
time t for many t". Plain DSU cannot un-merge. That is Pattern 14.

### 3. Minimal template, derived from the invariant

INV: *`p[x] = x` iff `x` is a root; following `p` from any node reaches the root of its class in
finitely many steps; `sz[r]` for a root `r` is the number of elements in its class.*

`find` must be **iterative**. A recursive `find` on an adversarial chain of 10⁵ nodes blows
Python's default recursion limit of 1000 — and raising the limit risks a segfault rather than a
clean exception. The two-pass iterative form (walk to the root, then re-walk re-parenting) is
the one to type.

```python
class DSU:
    __slots__ = ('p', 'sz', 'comps')

    def __init__(self, n):
        self.p = list(range(n))                    # every node its own root
        self.sz = [1] * n
        self.comps = n

    def find(self, x):
        r = x
        while self.p[r] != r:                      # pass 1: locate the root
            r = self.p[r]
        while self.p[x] != r:                      # pass 2: re-parent everything on the path
            self.p[x], x = r, self.p[x]            # (tuple assignment: read p[x] before writing)
        return r

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                           # already together: no merge happened
        if self.sz[ra] < self.sz[rb]:              # union by SIZE: bigger root stays on top
            ra, rb = rb, ra
        self.p[rb] = ra
        self.sz[ra] += self.sz[rb]
        self.comps -= 1
        return True

    def same(self, a, b):
        return self.find(a) == self.find(b)

    def size(self, a):
        return self.sz[self.find(a)]
```

The tuple assignment in pass 2 is worth pausing on: `self.p[x], x = r, self.p[x]` evaluates the
whole right-hand side first, so `x` moves to its *old* parent after `p[x]` has been overwritten.
Writing it as two statements in the wrong order makes `find` loop forever.

Verified against an O(n²) label-propagation reference:

```python
import random

def dsu_reference(n, edges):
    """ground truth: relabel by brute force."""
    lab = list(range(n))
    for a, b in edges:
        la, lb = lab[a], lab[b]
        if la != lb:
            lab = [la if x == lb else x for x in lab]
    return lab

random.seed(43)
for _ in range(500):
    n = random.randint(1, 20)
    edges = [(random.randrange(n), random.randrange(n))
             for _ in range(random.randint(0, 25))]
    d = DSU(n)
    for a, b in edges:
        d.union(a, b)
    lab = dsu_reference(n, edges)
    for i in range(n):
        for j in range(n):
            assert d.same(i, j) == (lab[i] == lab[j])
    assert d.comps == len(set(lab))
    for i in range(n):
        assert d.size(i) == sum(1 for x in lab if x == lab[i])
print("DSU verified against label propagation on 500 random edge sets")
```

### 3.2 The complexity, measured before it is proved

Two adversarial workloads, each isolating one heuristic:

```python
def make(kind, n):
    """returns (find, union, probe_counter) for a DSU with the named heuristics."""
    p = list(range(n)); sz = [1] * n; probes = [0]

    def find_nc(x):
        while p[x] != x:
            probes[0] += 1; x = p[x]
        return x

    def find_c(x):
        r = x
        while p[r] != r:
            probes[0] += 1; r = p[r]
        while p[x] != r:
            p[x], x = r, p[x]
        return r

    find = find_c if 'compress' in kind else find_nc

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra == rb: return
        if 'size' in kind and sz[ra] < sz[rb]:
            ra, rb = rb, ra
        p[rb] = ra; sz[ra] += sz[rb]

    return find, union, probes


N = 1 << 14                                        # 16384

# Workload A: union(i, i-1) in order. Without union-by-size this builds a PATH.
print("A) chain build, then N finds — parent-pointer hops:")
for kind in ('plain', 'size', 'compress', 'size+compress'):
    find, union, probes = make(kind, N)
    for i in range(1, N):
        union(i, i - 1)
    probes[0] = 0
    for i in range(N):
        find(i)
    print(f"   {kind:<16}{probes[0]:>14,}")

# Workload B: always merge two EQUAL-sized components -- the only way union-by-size
# can be forced to deepen the tree at all.
def binomial_unions(n):
    us, step = [], 1
    while step < n:
        for i in range(0, n - step, 2 * step):
            us.append((i, i + step))
        step *= 2
    return us

US = binomial_unions(N)
print("B) balanced (binomial) build, then N finds, then N MORE finds:")
for kind in ('size', 'size+compress'):
    find, union, probes = make(kind, N)
    for a, b in US:
        union(a, b)
    probes[0] = 0
    for i in range(N): find(i)
    first = probes[0]
    probes[0] = 0
    for i in range(N): find(i)
    print(f"   {kind:<16}first sweep {first:>10,}   second sweep {probes[0]:>10,}")
```

```
A) chain build, then N finds — parent-pointer hops:
   plain              134,209,536
   size                    16,383
   compress                32,765
   size+compress           16,383
B) balanced (binomial) build, then N finds, then N MORE finds:
   size            first sweep    114,688   second sweep    114,688
   size+compress   first sweep     32,752   second sweep     16,383
```

Read those two tables carefully; they say exactly what each heuristic does.

- **Workload A** builds a path if you have neither heuristic: 1.3·10⁸ hops for 16,384 finds,
  i.e. Θ(n²). *Either* heuristic alone kills it. `size` costs `n − 1 = 16,383` because the path
  is never built (every new singleton hangs directly under the growing root). `compress` costs
  about `2n` because the first `find` that walks the path flattens it for everyone behind it —
  the extra `n` is the flattening walk itself.
- **Workload B** is engineered so union by size *must* deepen the tree (only equal-size merges
  occur), producing depth 14. Then `size` alone pays 114,688 hops on **every** sweep — that is
  Θ(n log n), for ever. `size+compress` pays 32,752 on the first sweep and **16,383 = n − 1** on
  the second: after one pass every node points directly at its root. That is the amortisation,
  visible in a single number.

### 3.3 The α(n) bound — proof sketch

The measurement shows the effect; here is why it is α and not, say, log*.

Give every node a **rank**: initially 0, and when two roots merge the surviving root's rank
increases by 1 only if the two ranks were equal (this is *union by rank*; union by size gives
the same asymptotics because `sz[r] ≥ 2^{rank[r]}`).

Three facts, each easy:

1. **Ranks strictly increase along any path to the root.** True initially, preserved by union
   (a root of rank `r` is attached under a root of rank ≥ `r`), and preserved by path compression
   (re-parenting a node to the root only *increases* its parent's rank).
2. **A node of rank `r` has ≥ 2^r descendants at the moment it acquires rank `r`.** By induction:
   rank `r` arises from merging two rank-`r−1` roots, each with ≥ 2^{r−1} descendants.
3. **There are ≤ n / 2^r nodes of rank `r`.** From (2), since the descendant sets of distinct
   rank-`r` nodes at the time they reached rank `r` are disjoint. In particular the maximum rank
   is ≤ log₂n.

Now the amortised argument. Partition the ranks into **blocks** by iterated logarithm: block `k`
is the ranks in `(tower(k−1), tower(k)]` where `tower(0) = 1`, `tower(k) = 2^{tower(k−1)}`.
There are log* n blocks up to rank log₂n. Charge each step of a `find` walk either to the
*operation* (if the node's parent is in a strictly higher rank block, or the parent is the root
— at most log* n + 1 such steps per find) or to the **node** itself (if node and parent are in
the same block). A node in block `k` can be charged at most `tower(k) − tower(k−1)` times before
its parent's rank leaves the block, because path compression strictly increases its parent's
rank each time. Summing the node charges over all ranks in block `k` using fact 3 gives
O(n) per block, so O(n log* n) total. Hence **O(log* n) amortised per operation**.

Tarjan's sharper analysis replaces the log*-blocks with an Ackermann-based partition and gets
the tight bound **Θ(α(m, n))**, which is also a *lower* bound for any pointer-based structure.
For practical purposes:

| n | α(n) |
|---|---|
| up to 2 | 1 |
| up to 4 | 2 |
| up to 16 | 3 |
| up to 2↑↑16 (a tower of 65536 twos) | **4** |

So the honest cost-table entry is: **effectively O(1), never more than 4 in any program that
can be run.** And the one-line justification for *union by size alone* — worth being able to
give, because it is a complete proof rather than a sketch — is fact (2) restated: a node's depth
increases only when its component is merged into a component of size ≥ its own, which at least
doubles the total, and a size can double at most log₂n times.

### 4. Worked example — LC 990 Satisfiability of Equality Equations

**a. Statement.** Given equations of the form `"a==b"` or `"a!=b"` over single lowercase
letters, decide whether some assignment of integers to variables satisfies all of them.
Constraints: `1 ≤ n ≤ 500`.

**Thought process — what actually goes through your head, in order:**

1. First observation: `==` is an **equivalence relation** — reflexive, symmetric, transitive —
   and `!=` is not. That asymmetry is the whole problem, and it tells me the two kinds of
   equation must be processed differently rather than in input order.
2. **First idea:** process the equations in the order given, maintaining groups, and fail as soon
   as a `!=` contradicts. This is wrong and the counterexample is short: `["a!=b", "a==b"]`. In
   input order, the `!=` is checked when `a` and `b` are still separate, so it passes; then the
   `==` merges them and nothing re-checks. Answer: "satisfiable", truth: unsatisfiable. Killed —
   and the reason is precise: **a `!=` constraint is a statement about the *final* partition, not
   about the partition so far.**
3. **The fix, which is the pattern:** two passes. Pass 1 processes every `==` and builds the
   partition. Pass 2 checks every `!=` against the finished partition. Union operations only ever
   *coarsen* the partition, so checking at the end is checking against the strongest form of
   every equality.
4. **Why this is complete, not just sound.** If no `!=` is violated at the end, I can exhibit a
   satisfying assignment: give every element the integer id of its class root. Then `a == b` holds
   exactly when they share a root (true by construction) and `a != b` holds exactly when they do
   not (true because pass 2 found no violation). So "no violation" ⟹ "satisfiable", which is the
   direction that is easy to get wrong.
5. Constraints check: 26 possible variables, so the DSU is size 26 and the whole thing is O(n α).
   The tiny universe means I could also do a 26×26 transitive closure — worth mentioning as a
   sanity fallback, and worth *not* doing, because DSU is shorter.

**b. Brute force.** Try every assignment of ≤ 26 variables to ≤ 26 values: `26²⁶` — astronomical.
Restricting to `k` variables and `k` values is still `k^k`. (The randomised test below uses
exactly this brute force on 4 variables, where `4⁴ = 256` is fine.)

**c. The key observation.** Equalities generate an equivalence relation whose classes are
computable in near-linear time; inequalities are then a pure *check* against those classes, and
they never interact with each other.

**d. Derivation.** DSU over the 26 letters. Pass 1: `union(a, b)` for every `==`. Pass 2:
`return False` if any `!=` has `find(a) == find(b)` (note this also catches `"a!=a"`, since a
node is always in its own class).

**e. Dry run** on `["a==b", "b!=c", "c==a"]`.

| pass | equation | action | classes |
|---|---|---|---|
| 1 | `a==b` | union(a, b) | `{a,b} {c}` |
| 1 | `c==a` | union(c, a) | `{a,b,c}` |
| 2 | `b!=c` | `find(b) == find(c)`? yes → **False** | — |

Answer `False` ✓. Note that in *input* order the `b!=c` came before `c==a` and would have
passed — exactly the failure from step 2.

**f. Final code** (executed; cross-checked against an exhaustive-assignment brute force on 600
random equation sets):

```python
def equationsPossible(equations):
    d = DSU(26)
    for e in equations:                            # pass 1: all the equalities
        if e[1] == '=':
            d.union(ord(e[0]) - 97, ord(e[3]) - 97)
    for e in equations:                            # pass 2: check every inequality
        if e[1] == '!' and d.same(ord(e[0]) - 97, ord(e[3]) - 97):
            return False
    return True


def equationsPossible_brute(equations):
    """exhaustive over assignments; only usable for a handful of variables."""
    from itertools import product
    letters = sorted({e[0] for e in equations} | {e[3] for e in equations})
    k = len(letters)
    for assign in product(range(k), repeat=k):
        m = dict(zip(letters, assign))
        if all((m[e[0]] == m[e[3]]) if e[1] == '=' else (m[e[0]] != m[e[3]])
               for e in equations):
            return True
    return False


assert equationsPossible(["a==b", "b!=a"]) is False
assert equationsPossible(["b==a", "a==b"]) is True
assert equationsPossible(["a==b", "b==c", "a==c"]) is True
assert equationsPossible(["a==b", "b!=c", "c==a"]) is False
assert equationsPossible(["c==c", "b==d", "x!=z"]) is True
assert equationsPossible(["a!=a"]) is False        # a variable differs from itself

import random
random.seed(47)
for _ in range(600):
    eqs = [f"{random.choice('abcd')}{random.choice(['==', '!='])}{random.choice('abcd')}"
           for _ in range(random.randint(1, 6))]
    assert equationsPossible(eqs) == equationsPossible_brute(eqs), eqs
print("LC 990 verified against exhaustive assignment on 600 random equation sets")
```

**g. Complexity.** Time **O(n · α(26))**, i.e. effectively O(n) — two passes over the equations,
each doing O(1) amortised DSU work. Space **O(1)** — the DSU is 26 cells regardless of input
size.

### 5. Correctness / invariant proof

*INV.* After any sequence of unions, `find(x) == find(y)` iff `x` and `y` are in the same class
of the equivalence relation generated by the unions performed.

*Establishment.* Initially every node is its own class and `p[x] = x`.

*Preservation by `union(a, b)`.* Attaching `rb` under `ra` merges exactly the two classes and no
others: any node whose root was `rb` now reaches `ra`, and nodes in other classes are untouched.

*Preservation by `find`.* Path compression re-parents nodes **to their own root**, so it changes
no node's root. It changes the *shape* of the forest, never the partition.

*Termination of `find`.* The parent chain is acyclic: `p[rb] = ra` is set only when `ra ≠ rb`
are distinct roots, and a root's parent is only ever set once (it stops being a root). So the
forest stays a forest.

### 6. Common mistakes, each with a concrete counterexample

**M1. Checking `!=` in input order.** §4's step 2, made concrete:

```python
def equationsPossible_inorder(equations):
    d = DSU(26)
    for e in equations:                            # BUG: one pass, in input order
        a, b = ord(e[0]) - 97, ord(e[3]) - 97
        if e[1] == '=':
            d.union(a, b)
        elif d.same(a, b):
            return False
    return True

print("M1: one-pass says", equationsPossible_inorder(["a!=b", "a==b"]),
      " truth", equationsPossible(["a!=b", "a==b"]))
assert equationsPossible_inorder(["a!=b", "a==b"]) is True
assert equationsPossible(["a!=b", "a==b"]) is False
```

**Input `["a!=b", "a==b"]`. Wrong output `True`. Right output `False`.**

**M2. Comparing `p[x]` instead of `find(x)`.** Two nodes in the same class can have different
*parents*; only roots identify classes:

```python
d = DSU(4)
d.union(0, 1); d.union(2, 3); d.union(1, 3)
raw_equal = (d.p[1] == d.p[3])                     # read BEFORE any find compresses the path
print("M2: p =", d.p, "  raw parents of 1 and 3 equal?", raw_equal,
      "  same(1,3) via find:", d.same(1, 3))
assert raw_equal is False                          # p[1] = 0 but p[3] = 2
assert d.same(1, 3) is True                        # yet they are in the same class
```

**M3. Recursive `find` on a long chain.**

```python
import sys
def find_recursive(p, x):
    if p[x] != x:
        p[x] = find_recursive(p, p[x])
    return p[x]

n = 5000
p = [max(0, i - 1) for i in range(n)]              # a path 4999 -> 4998 -> … -> 0
try:
    find_recursive(p, n - 1)
    print("M3: recursion survived (limit is", sys.getrecursionlimit(), ")")
except RecursionError:
    print("M3: RecursionError at depth", n, "— default limit is", sys.getrecursionlimit())
d = DSU(n)                                          # the iterative version has no such limit
for i in range(1, n):
    d.union(i, i - 1)
assert d.size(0) == n
```

**Input: a 5000-node chain. The recursive `find` raises `RecursionError`; the iterative one
returns.** On LeetCode this shows up as a runtime error on the largest test only.

**M4. Union by size that forgets to update the size.** Then the heuristic silently stops working
and the structure degrades to O(n) per find — correct answers, TLE.

**M5. Using `sz[x]` instead of `sz[find(x)]`.** `sz` is meaningful only at roots:

```python
d = DSU(4)
d.union(0, 1); d.union(1, 2)
print("M4/M5: sz array is", d.sz, " — size(1) must go through find:", d.size(1))
assert d.size(1) == 3
assert d.sz[1] != 3                                 # the raw entry for a non-root is stale
```

**M6. Assuming `union` returns something.** It is easy to write `if d.union(a, b): count += 1` —
which is right for *this* implementation — and then to reuse a version that returns `None`.
Decide once whether `union` reports "a merge happened" and be consistent; Kruskal and
"count redundant edges" both depend on it.

### 7. Interview variations

- **"How many components after each edge?"** Maintain `comps`, decrement on a successful union.
- **"The largest component size at each step?"** Track a running max of `sz[ra]` after each
  union; it only ever grows, so no recomputation.
- **"Undo the last k unions."** Pattern 14.
- **"Elements are strings, not `0..n−1`."** `p` and `sz` become dicts, and `find` needs an
  "insert if absent" step. Same code otherwise (Pattern 15's `WeightedDSU` shows the shape).
- **"Connectivity in a grid as cells are added"** (LC 305 Number of Islands II): map `(r, c)` to
  `r*cols + c`, union with the ≤ 4 already-added neighbours.
- **"Detect a cycle in an undirected graph."** A `union` that returns `False` means both
  endpoints were already connected, i.e. this edge closes a cycle.
- **"Directed graph cycles?"** DSU does **not** work — it models undirected connectivity.
  That is a topological sort / DFS colouring question (file 20).

### 8. Practice — no solutions

**Entry ticket**
- 547. Number of Provinces
- 990. Satisfiability of Equality Equations

**Core**
- 684. Redundant Connection
- 721. Accounts Merge
- 1319. Number of Operations to Make Network Connected
- 305. Number of Islands II

**Stretch**
- 803. Bricks Falling When Hit (process in reverse — deletion becomes insertion)
- 928. Minimize Malware Spread II
- 1697. Checking Existence of Edge Length Limited Paths

---

## Pattern 14 — DSU with rollback

### 1. Intuition, no code

Path compression is what makes DSU fast, and it is also what makes it **irreversible**: a single
`find` can re-parent an unbounded number of nodes, and undoing that would cost as much as doing
it. So the deal is:

> **Drop path compression, keep union by size, and record every structural change on a stack.**
> `find` becomes O(log n) (the union-by-size depth bound is all you have), and `rollback` is O(1)
> per undone union.

You give up α(n) and get back the ability to *un-merge*, which unlocks a whole class of
problems: offline dynamic connectivity, "answer queries on a DFS over a tree of states", and any
search that tries a union, recurses, and backtracks.

Each successful union changes exactly two cells: `p[rb]` (from `rb` to `ra`) and `sz[ra]`. Undo
is therefore two assignments. Unsuccessful unions must **also** be recorded — as a no-op marker
— or `rollback(mark)` cannot know how many entries to pop.

### 2. Recognition — how to spot it in an unseen problem

- edges are added **and removed** over time, with connectivity queries interleaved
- "for each of the q time steps, report the number of components"
- a DFS/backtracking search where a candidate merge must be undone on the way back up
- "offline dynamic connectivity" is the standard name; the standard technique is a **segment
  tree over the time axis**, where each edge is inserted into the O(log q) nodes covering its
  alive-interval, and one DFS with rollback answers every query

**Looks applicable, is not:** problems where edges are only *added*. Then plain DSU with both
heuristics is strictly better — rollback costs you a log factor for nothing.

**Also looks applicable, is not:** *LC 803 Bricks Falling When Hit*. Bricks are **removed**, so
"DSU with rollback" is the reflex — but the standard trick is to process the removals in
**reverse**, which turns every deletion into an insertion and lets plain DSU do it. Always check
for the time-reversal before reaching for rollback: it is simpler and faster.

### 3. Minimal template, derived from the invariant

INV: *the history stack contains one entry per `union` call, in order; entry `(ra, rb)` means
"`rb` was attached under `ra`", and `None` means "the call was a no-op". Popping entries in
reverse order restores the exact forest.*

```python
class DSURollback:
    """union by size, NO path compression -> every change is O(1)-undoable."""
    __slots__ = ('p', 'sz', 'hist', 'comps')

    def __init__(self, n):
        self.p = list(range(n))
        self.sz = [1] * n
        self.hist = []
        self.comps = n

    def find(self, x):
        while self.p[x] != x:                      # no compression: the path must stay intact
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            self.hist.append(None)                 # record the no-op so counts line up
            return False
        if self.sz[ra] < self.sz[rb]:
            ra, rb = rb, ra
        self.p[rb] = ra
        self.sz[ra] += self.sz[rb]
        self.comps -= 1
        self.hist.append((ra, rb))
        return True

    def snapshot(self):
        return len(self.hist)                      # a mark is just the stack height

    def rollback(self, mark):
        while len(self.hist) > mark:
            rec = self.hist.pop()
            if rec is None:
                continue
            ra, rb = rec
            self.sz[ra] -= self.sz[rb]             # undo in the exact reverse order
            self.p[rb] = rb
            self.comps += 1
```

**Why `find` must not compress.** Suppose `find` re-parented `x` from `y` to the root `r`. Then
rolling back the union that attached `y`'s tree would leave `x` pointing at `r`, in a component
it no longer belongs to. Recording compressions too would make `rollback` cost as much as the
`find`s did, destroying the point. So: no compression, and accept O(log n) finds.

Verified by replaying against a fresh DSU built from a snapshot of the partition:

```python
import random
random.seed(44)
for _ in range(400):
    n = random.randint(1, 12)
    d = DSURollback(n)
    ref = DSU(n)
    stack = []
    for _ in range(60):
        z = random.random()
        if z < 0.5:
            a, b = random.randrange(n), random.randrange(n)
            d.union(a, b); ref.union(a, b)
        elif z < 0.7:                                          # take a snapshot
            stack.append((d.snapshot(), [ref.find(i) for i in range(n)]))
        elif z < 0.85 and stack:                               # roll both back to it
            mark, labels = stack.pop()
            d.rollback(mark)
            ref = DSU(n)
            groups = {}
            for i, lb in enumerate(labels):
                groups.setdefault(lb, []).append(i)
            for g in groups.values():
                for x in g[1:]:
                    ref.union(g[0], x)
        else:                                                  # compare the partitions
            for i in range(n):
                for j in range(n):
                    assert (d.find(i) == d.find(j)) == ref.same(i, j)
            assert d.comps == ref.comps
print("DSU with rollback verified against a rebuilt reference, 400 x 60 operations")
```

### 4. Worked example — offline dynamic connectivity (segment tree on time)

**a. Statement.** `n` nodes. A sequence of `q` operations: `("+", u, v)` adds edge `(u, v)`,
`("-", u, v)` removes an existing edge, `("?",)` asks for the current number of connected
components. Answer every `?` — **offline**, i.e. the whole sequence is known in advance.

**Thought process — what actually goes through your head, in order:**

1. Adds and removes with queries in between. Plain DSU cannot remove. So either I find a
   reformulation that removes the removals, or I need rollback.
2. **First idea:** process in reverse, turning removals into additions (the LC 803 trick). It
   fails here because edges can be added *and* removed *and* re-added, so time reversal does not
   make the operation set monotone — it just swaps which half is monotone. Killed, and it is
   worth being explicit about *why*: reversal works only when each element's lifetime is a suffix
   (or a prefix) of the timeline.
3. **Second idea:** recompute connectivity from scratch at each `?`. O(q · (n + m)) — correct
   and hopeless.
4. **The observation that unlocks it:** each edge is alive during a set of **time intervals**.
   If I build a segment tree over the *time axis* `[0, q)` and insert each edge into the O(log q)
   nodes that exactly cover its alive-interval, then the edges alive at time `t` are precisely
   those stored on the root-to-leaf path to `t`. A DFS over that tree that **unions on the way
   down and rolls back on the way up** therefore has, at leaf `t`, exactly the right edge set.
5. **The pattern becomes visible** at "unions on the way down, undo on the way up" — that is
   literally what rollback is for, and it is the reason path compression has to go. Each edge is
   unioned O(log q) times overall, and each union is O(log n), so the total is
   **O((q + m) log q log n)**.
6. One detail I get wrong the first time: an edge added and never removed is alive on
   `[t_add, q)`, so the interval must be closed at `q`, not at the last operation index. And an
   edge added twice without a removal in between should not be double-inserted — keep a dict
   from edge to "time it became alive" and only close the interval on removal.

**b. Brute force.** BFS at every query: O(q(n + m)).

**c. The key observation.** *An edge's existence is an interval in time*, and intervals decompose
into O(log q) segment tree nodes. The DFS turns "which edges are alive at time t" from a query
into a side effect of the traversal.

**d. Derivation.** Build `buckets[node]` for a segment tree over `[0, q)`. For each edge with
alive-interval `[a, b)`, push it into the canonical cover of `[a, b)`. Then

```
dfs(node, l, r):
    mark = dsu.snapshot()
    for (u, v) in buckets[node]: dsu.union(u, v)
    if l == r-1: answer[l] = dsu.comps            # a leaf: this is time l
    else:        dfs(left); dfs(right)
    dsu.rollback(mark)
```

**e. Dry run.** `n = 3`, operations: `0:("+",0,1)`, `1:("?")`, `2:("-",0,1)`, `3:("?")`.
So `q = 4`. Edge `(0,1)` is alive on `[0, 2)`.

Segment tree over `[0,4)`: the cover of `[0,2)` is the single node `[0,2)`.

| DFS step | node | unions applied | comps | answer |
|---|---|---|---|---|
| enter `[0,4)` | — | none | 3 | — |
| enter `[0,2)` | edge (0,1) | union(0,1) | 2 | — |
| leaf `[0,1)` | — | — | 2 | `answer[0] = 2` |
| leaf `[1,2)` | — | — | 2 | `answer[1] = 2` |
| leave `[0,2)` | — | rollback | 3 | — |
| enter `[2,4)` | none | — | 3 | — |
| leaf `[2,3)` | — | — | 3 | `answer[2] = 3` |
| leaf `[3,4)` | — | — | 3 | `answer[3] = 3` |

Queries are at times 1 and 3, so the answers are 2 and 3 ✓ — with the edge present and absent
respectively.

**f. Final code** (executed; cross-checked against a per-query BFS on 400 random scripts):

```python
def offline_connectivity(n, ops):
    """ops: list of ('+', u, v) / ('-', u, v) / ('?',). Returns one count per '?'."""
    q = len(ops)
    alive = {}                                      # edge -> time it became alive
    intervals = []                                  # (start, end, u, v), end exclusive
    for t, op in enumerate(ops):
        if op[0] == '+':
            e = (min(op[1], op[2]), max(op[1], op[2]))
            if e not in alive:
                alive[e] = t
        elif op[0] == '-':
            e = (min(op[1], op[2]), max(op[1], op[2]))
            if e in alive:
                intervals.append((alive.pop(e), t, e[0], e[1]))
    for e, s in alive.items():
        intervals.append((s, q, e[0], e[1]))        # never removed: alive until the end

    size = 1
    while size < max(q, 1):
        size <<= 1
    buckets = [[] for _ in range(2 * size)]

    def insert(a, b, u, v):                         # push into the canonical cover of [a, b)
        a += size; b += size
        while a < b:
            if a & 1:
                buckets[a].append((u, v)); a += 1
            if b & 1:
                b -= 1; buckets[b].append((u, v))
            a >>= 1; b >>= 1

    for a, b, u, v in intervals:
        if a < b:
            insert(a, b, u, v)

    dsu = DSURollback(n)
    comps_at = [0] * q

    stack = [(1, 0, size, False)]                   # iterative DFS: (node, l, r, returning?)
    marks = {}
    while stack:
        node, l, r, returning = stack.pop()
        if returning:
            dsu.rollback(marks.pop(node))
            continue
        marks[node] = dsu.snapshot()
        for u, v in buckets[node]:
            dsu.union(u, v)
        stack.append((node, l, r, True))
        if r - l == 1:
            if l < q:
                comps_at[l] = dsu.comps
        else:
            m = (l + r) // 2
            stack.append((2 * node, l, m, False))
            stack.append((2 * node + 1, m, r, False))

    return [comps_at[t] for t, op in enumerate(ops) if op[0] == '?']


def offline_connectivity_brute(n, ops):
    """ground truth: rebuild the graph and BFS at every query."""
    from collections import deque
    edges = set()
    out = []
    for op in ops:
        if op[0] == '+':
            edges.add((min(op[1], op[2]), max(op[1], op[2])))
        elif op[0] == '-':
            edges.discard((min(op[1], op[2]), max(op[1], op[2])))
        else:
            adj = [[] for _ in range(n)]
            for u, v in edges:
                adj[u].append(v); adj[v].append(u)
            seen = [False] * n
            c = 0
            for s in range(n):
                if seen[s]: continue
                c += 1; seen[s] = True; dq = deque([s])
                while dq:
                    x = dq.popleft()
                    for y in adj[x]:
                        if not seen[y]:
                            seen[y] = True; dq.append(y)
            out.append(c)
    return out


import random
random.seed(90)
for _ in range(400):
    n = random.randint(1, 6)
    ops, present = [], set()
    for _ in range(random.randint(1, 20)):
        z = random.random()
        if z < 0.45:
            u, v = random.randrange(n), random.randrange(n)
            if u != v:
                ops.append(('+', u, v)); present.add((min(u, v), max(u, v)))
            else:
                ops.append(('?',))
        elif z < 0.7 and present:
            u, v = random.choice(sorted(present))
            present.discard((u, v)); ops.append(('-', u, v))
        else:
            ops.append(('?',))
    assert offline_connectivity(n, ops) == offline_connectivity_brute(n, ops), (n, ops)
print("offline dynamic connectivity verified against per-query BFS on 400 random scripts")
```

**g. Complexity.** Time **O((q + m) log q · log n)** — each edge lands in O(log q) tree nodes, and
each of those unions costs O(log n) because `find` has no compression. Space
**O(m log q + n)** — the buckets hold each edge O(log q) times. The brute force is
O(q(n + m)); the crossover is early.

### 5. Correctness / invariant proof

*Rollback restores the forest exactly.* Each successful `union(a, b)` changes exactly two cells:
`p[rb]` from `rb` to `ra`, and `sz[ra]` by `+sz[rb]`. Undoing in **reverse order** restores both:
at the moment of the undo, `sz[rb]` has whatever value it had at the time of the union (nothing
since has changed it, because `rb` has not been a root since, and only roots' sizes are
modified — any later union involving that component modified `ra`'s size or an ancestor's, not
`rb`'s). Therefore `sz[ra] -= sz[rb]` is exact, and `p[rb] = rb` restores the root.

The reverse-order requirement is essential and is why `snapshot`/`rollback` use a **stack**
discipline: rolling back to a mark undoes a contiguous suffix of the history, never a
subsequence.

*No-op records.* Without them, `rollback(mark)` would pop too few entries whenever some unions
in the range were no-ops, silently leaving merges in place. (Alternatively, have `snapshot`
record and `union` push nothing on a no-op — but then `len(hist)` is no longer a valid mark, and
you need a separate counter. The `None` marker is the simplest consistent choice.)

*The DFS invariant.* On entering a segment tree node covering `[l, r)`, the DSU contains exactly
the edges whose alive-interval covers `[l, r)`'s **ancestors' spans** — by induction, since each
node adds its own bucket and removes it on exit. At a leaf `t`, the union of all ancestors'
buckets is exactly the canonical decomposition of every interval containing `t`, i.e. exactly the
edges alive at `t`.

### 6. Common mistakes, each with a concrete counterexample

**M1. Keeping path compression.** The rollback then leaves nodes pointing into components they
have left:

```python
class DSURollbackBroken(DSURollback):
    def find(self, x):                              # BUG: compression, in a rollback DSU
        r = x
        while self.p[r] != r:
            r = self.p[r]
        while self.p[x] != r:
            self.p[x], x = r, self.p[x]
        return r

def script(cls):
    d = cls(4)
    d.union(0, 1)                                    # {0,1} rooted at 0
    d.union(2, 3)                                    # {2,3} rooted at 2  (node 3 is at depth 1)
    mark = d.snapshot()
    d.union(0, 2)                                    # equal sizes -> 2 hangs under 0; 3 is depth 2
    d.find(3)                                        # the only find that has a path to compress
    d.rollback(mark)                                 # undo just the last union
    return d, (d.find(0) == d.find(3))

bad, bad_same = script(DSURollbackBroken)
good, good_same = script(DSURollback)
print("M1: after rollback, same(0,3) — compressed:", bad_same, " correct:", good_same)
print("    parent arrays:  compressed", bad.p, "  correct", good.p)
assert bad_same is True                              # WRONG: 3 belongs with 2, not with 0
assert good_same is False
```

**After rolling back the union that joined the two pairs, the compressed version reports
`same(0, 3) == True`. Correct answer `False`.** `find(3)` had re-parented 3 from 2 directly to
0; the rollback restores `p[2] = 2` but knows nothing about node 3, which is left stranded in
the wrong component.

**M2. Not recording no-op unions.** Then a `rollback` after a mixed run pops the wrong number of
entries:

```python
class NoOpUnrecorded(DSURollback):
    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                             # BUG: nothing pushed
        if self.sz[ra] < self.sz[rb]: ra, rb = rb, ra
        self.p[rb] = ra; self.sz[ra] += self.sz[rb]
        self.comps -= 1; self.hist.append((ra, rb))
        return True

d = NoOpUnrecorded(4)
mark = d.snapshot()                                  # mark = 0
d.union(0, 1)                                        # real   -> hist has 1 entry
d.union(0, 1)                                        # no-op  -> hist STILL has 1 entry
d.union(2, 3)                                        # real   -> 2 entries
# a caller that "did 3 unions" and undoes 3 by popping 3 entries pops one too many...
# but the real damage is subtler: a caller that tracks its own count of unions
n_unions_the_caller_thinks_it_did = 3
print("M2: caller counted", n_unions_the_caller_thinks_it_did,
      "unions; the history has", len(d.hist))
assert len(d.hist) == 2                              # the mark discipline and the count disagree
d.rollback(mark)                                     # rolling back to the MARK is still fine
assert d.comps == 4
```

Rolling back to a *mark* survives (the mark is a stack height, and the height is consistent with
itself). What breaks is any code that pairs "I performed k unions" with "pop k entries" — a
pattern that appears constantly in backtracking searches. Recording the no-op keeps the two
counts in step and costs one `None` append.

**M3. Rolling back out of order.** `rollback` undoes a *suffix*. Interleaving marks from
different branches (rolling back to an older mark and then to a newer one) corrupts the forest.
Use it with strict stack discipline — which a DFS gives you for free.

**M4. Expecting α(n).** `find` here is O(log n), not O(α(n)) — at n = 10⁵ that is up to 17
pointer hops per `find` instead of ~1, and Pattern 13's §3.2 workload B shows it directly
(114,688
hops versus 16,383 for the same 16,384 finds). Do not use rollback unless you need it.

### 7. Interview variations

- **"Undo just the last union."** `rollback(len(hist) - 1)`.
- **"Persistent DSU"** — query the partition as it was at any past time, not just undo the
  latest. Needs a persistent array (a segment tree of parents); O(log²n) per operation.
- **"Dynamic connectivity, online"** (you cannot see the future): the offline trick dies. The
  real answer is Holm–de Lichtenberg–Thorup at O(log²n) amortised — far out of interview scope;
  say the name and move on.
- **"Maximum spanning forest with edge deletions."** Same segment-tree-on-time framework with a
  DSU that also tracks the answer.
- **"Backtracking search that merges candidates."** Snapshot before the recursive call, roll back
  after — the same shape as the DFS above.

### 8. Practice — no solutions

**Entry ticket**
- 803. Bricks Falling When Hit (do it with time reversal, and see why it works there)

**Core**
- 1697. Checking Existence of Edge Length Limited Paths (offline sorting + plain DSU)
- 1970. Last Day Where You Can Still Cross (time reversal again)

**Stretch**
- 2158. Amount of New Area Painted Each Day
- (CP) Codeforces codeforces.com/problemset — "dynamic connectivity offline" is the standard tag

---

## Pattern 15 — Weighted and parity DSU

### 1. Intuition, no code

Plain DSU answers "are `x` and `y` in the same class?". Weighted DSU answers a strictly stronger
question: "**what is the relation between `x` and `y`?**"

Store, at each node, its relation *to its parent*. During `find`, compose the relations along
the path to get the node's relation to the **root**. Then the relation between any two nodes in
the same class is `rel(x, root) ∘ rel(y, root)⁻¹`.

For this to work the relations must form a **group**:
- **ratios** (LC 399: `a / b = 2.0`): the group is the positive reals under multiplication,
  identity 1, inverse `1/w`;
- **parity** ("`x` and `y` are in different halves"): the group is `{0, 1}` under XOR, identity 0,
  each element its own inverse;
- **offsets** ("`x` is 5 more than `y`"): the integers under addition.

Path compression works — and is essential — but it must **update the stored relation** as it
re-parents: after pointing `x` straight at the root, `x`'s stored weight must be `rel(x, root)`,
not `rel(x, old_parent)`.

### 2. Recognition — how to spot it in an unseen problem

- "`a / b = 2.0`, `b / c = 3.0`, what is `a / c`?" — LC 399 Evaluate Division
- "`x` and `y` must be on opposite sides" / "different colours" / "different groups" —
  parity DSU, and an inconsistency means "not bipartite"
- "`x` is exactly `d` units ahead of `y`", with queries about other pairs
- any constraint of the form `f(x) = w · f(y)` or `f(x) = f(y) + w` accumulated online

**Looks applicable, is not:** *LC 990* (Pattern 13). Its relations are only `=` and `≠`, and
`≠` is **not** a group relation — it is not transitive (`a≠b` and `b≠c` do not give `a≠c`).
Trying to model it as parity is a real mistake: parity says "differ" is transitive-with-XOR
(`a≠b, b≠c ⇒ a=c`), which LC 990 does not assert. The correct model there is two passes with a
plain DSU. **The test: is your relation closed under composition and inversion? `≠` is not.**

**Also looks applicable, is not:** a *static* bipartiteness check — BFS 2-colouring is O(V + E)
and simpler than parity DSU. Use the DSU when edges arrive online, or when you also need
component sizes.

### 3. Minimal template, derived from the invariant

**Weighted (multiplicative), for LC 399.** INV: *`w[x] = value(x) / value(parent(x))`; for a
root, `w[root] = 1`.*

`find(x)` returns `(root, value(x)/value(root))` and compresses. The composition during
compression is the whole content of the pattern: if `w[x] = x/parent` and recursion gives
`parent/root`, then `x/root = w[x] · (parent/root)`.

```python
class WeightedDSU:
    """w[x] = value(x) / value(parent(x)). find returns (root, value(x)/value(root))."""
    def __init__(self):
        self.p = {}
        self.w = {}

    def add(self, x):
        if x not in self.p:
            self.p[x] = x; self.w[x] = 1.0

    def find(self, x):
        if self.p[x] == x:
            return x, 1.0
        root, w_parent = self.find(self.p[x])       # w_parent = value(parent)/value(root)
        self.p[x] = root                            # compress...
        self.w[x] *= w_parent                       # ...and COMPOSE, or the weight goes stale
        return root, self.w[x]

    def union(self, a, b, val):                     # asserts value(a) = val * value(b)
        self.add(a); self.add(b)
        ra, wa = self.find(a)                       # wa = a/ra
        rb, wb = self.find(b)                       # wb = b/rb
        if ra == rb:
            return
        # want a/b = val.  a = wa·ra, b = wb·rb  =>  ra = (val·wb/wa)·rb
        self.p[ra] = rb
        self.w[ra] = val * wb / wa

    def query(self, a, b):
        if a not in self.p or b not in self.p:
            return -1.0
        ra, wa = self.find(a)
        rb, wb = self.find(b)
        if ra != rb:
            return -1.0
        return wa / wb                              # (a/root) / (b/root) = a/b
```

The `union` line is the one worth deriving rather than copying. We know `a = wa·ra` and
`b = wb·rb` (reading `ra`, `rb` as the roots' values). We want `a = val·b`, i.e.
`wa·ra = val·wb·rb`, i.e. `ra = (val·wb/wa)·rb`. Attaching `ra` under `rb` means storing
`w[ra] = ra/rb = val·wb/wa`. Every symbol in that line is forced.

**Parity, for bipartiteness and "must differ" constraints.** INV: *`r[x] ∈ {0,1}` is the parity
of `x` relative to its parent; the parity of `x` relative to its root is the XOR along the path.*

```python
class ParityDSU:
    """r[x] = parity of x relative to parent(x). find returns (root, parity to root)."""
    def __init__(self, n):
        self.p = list(range(n))
        self.r = [0] * n
        self.sz = [1] * n

    def find(self, x):
        root, par = x, 0
        while self.p[root] != root:                 # pass 1: root and accumulated parity
            par ^= self.r[root]
            root = self.p[root]
        cur, curpar = x, par                        # pass 2: compress, fixing parities
        while self.p[cur] != root:
            nxt, nxtpar = self.p[cur], curpar ^ self.r[cur]
            self.p[cur] = root
            self.r[cur] = curpar                    # now measured against the root
            cur, curpar = nxt, nxtpar
        return root, par

    def union(self, a, b, rel):                     # rel = 1 means "a and b must DIFFER"
        ra, pa = self.find(a)
        rb, pb = self.find(b)
        if ra == rb:
            return (pa ^ pb) == rel                 # False means a CONTRADICTION
        if self.sz[ra] < self.sz[rb]:
            ra, rb = rb, ra; pa, pb = pb, pa
        self.p[rb] = ra
        self.r[rb] = pa ^ pb ^ rel                  # forced: pb ^ r[rb] must equal pa ^ rel
        self.sz[ra] += self.sz[rb]
        return True
```

`r[rb] = pa ^ pb ^ rel` is derived, not memorised: after the link, `b`'s parity to `ra` will be
`pb ^ r[rb]`, and we require it to equal `pa ^ rel` (since `a`'s parity to `ra` is `pa` and
`a`, `b` must differ by `rel`). Solving for `r[rb]` gives `pa ^ pb ^ rel`.

Both verified:

```python
def calcEquation(equations, values, queries):
    d = WeightedDSU()
    for (a, b), v in zip(equations, values):
        d.union(a, b, v)
    return [d.query(a, b) for a, b in queries]

res = calcEquation([["a", "b"], ["b", "c"]], [2.0, 3.0],
                   [["a", "c"], ["b", "a"], ["a", "e"], ["a", "a"], ["x", "x"]])
assert [round(v, 6) for v in res] == [6.0, 0.5, -1.0, 1.0, -1.0], res

import random
random.seed(45)
for _ in range(500):                                # build equations FROM a ground truth
    names = "abcdefg"
    truth = {c: random.choice([1.0, 2.0, 4.0, 8.0, 0.5]) for c in names}
    comp = {c: random.randrange(3) for c in names}  # three disconnected components
    eqs, vals = [], []
    for _ in range(12):
        a, b = random.choice(names), random.choice(names)
        if comp[a] == comp[b]:
            eqs.append([a, b]); vals.append(truth[a] / truth[b])
    d = WeightedDSU()
    for (a, b), v in zip(eqs, vals):
        d.union(a, b, v)
    for a in names:
        for b in names:
            got = d.query(a, b)
            if got != -1.0:
                assert abs(got - truth[a] / truth[b]) < 1e-9, (a, b, got)
print("weighted DSU (LC 399 ratios) verified against a ground-truth assignment")


def bipartite_dsu(n, edges):
    d = ParityDSU(n)
    return all(d.union(a, b, 1) for a, b in edges)

def bipartite_bfs(n, edges):
    from collections import deque
    adj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b); adj[b].append(a)
    color = [-1] * n
    for s in range(n):
        if color[s] != -1: continue
        color[s] = 0; q = deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if color[v] == -1:
                    color[v] = color[u] ^ 1; q.append(v)
                elif color[v] == color[u]:
                    return False
    return True

random.seed(46)
for _ in range(1500):
    n = random.randint(1, 10)
    edges = [(a, b) for a, b in
             ((random.randrange(n), random.randrange(n)) for _ in range(random.randint(0, 12)))
             if a != b]
    assert bipartite_dsu(n, edges) == bipartite_bfs(n, edges), (n, edges)
print("parity DSU verified against BFS 2-colouring on 1500 random graphs")
```

Note `all(...)` short-circuits, which is what we want: once a contradiction appears, the answer
is `False` and further unions are irrelevant.

### 4. Worked example — LC 399 Evaluate Division

**a. Statement.** Given `equations[i] = [Aᵢ, Bᵢ]` with `values[i] = Aᵢ / Bᵢ`, answer queries
`[Cⱼ, Dⱼ]` with `Cⱼ / Dⱼ`, or `−1.0` if it cannot be determined. Constraints:
`1 ≤ equations.length ≤ 20`, `1 ≤ queries.length ≤ 20`, values in `(0, 20]`, variables are
lowercase words.

**Thought process — what actually goes through your head, in order:**

1. The relation is *transitive with multiplication*: `a/b` and `b/c` give `a/c = (a/b)·(b/c)`.
   So the equations form a weighted graph and a query is "the product along any path from C to
   D". `n ≤ 20` means literally any approach fits — this is a *modelling* problem, not a
   performance one.
2. **First idea, and the correct interview answer:** build the graph with edges `a → b` of weight
   `a/b` and `b → a` of weight `b/a`, then DFS or BFS per query multiplying weights.
   O(queries × (V + E)) = trivially fast here. I would write this. It is also more obviously
   correct, because the "product along a path" is right there in the code.
3. **Why bother with a DSU at all?** Because the follow-up is "10⁵ equations and 10⁵ queries,
   and equations keep arriving". Then per-query traversal is O(q(V+E)) and too slow, and I want
   `find` to *cache* the path product — which is exactly what path compression does.
4. **The wrong turn I have to actively avoid:** treating this as a plain DSU and answering
   `same(a, b)` with the ratio computed... from what? Plain DSU stores no relation, so the answer
   would have to be recomputed by traversal, defeating the point. The relation **must** be
   stored per node, relative to the parent. Once I write `w[x] = value(x)/value(parent(x))`, the
   `find` composition and the `union` formula both follow by algebra.
5. **A consistency check I run mentally:** is the relation invertible and associative? Ratios of
   positive reals: yes, a group. If a value could be 0 it would not be (no inverse) — and indeed
   the constraints say values are in `(0, 20]`. That constraint is not decoration; it is what
   makes the whole approach legal.
6. Numerically: floats accumulate error along compression chains. With `n ≤ 20` and values ≤ 20
   this is irrelevant, but for a CP version with 10⁵ compositions I would store logs and add, or
   store exact rationals with `fractions.Fraction`. Worth saying out loud.

**b. Brute force.** For each query, DFS the graph multiplying edge weights:
O(queries · (V + E)). Perfectly adequate at these constraints.

**c. The key observation.** Ratios form a group, so "the value of `x` relative to the root of its
component" is a well-defined number, and any two nodes in the same component have a ratio
computable in O(1) from those two numbers — no traversal.

**d. Derivation.** §3.

**e. Dry run.** `equations = [["a","b"],["b","c"]]`, `values = [2.0, 3.0]`.

| step | action | `p` | `w` |
|---|---|---|---|
| `union(a, b, 2.0)` | add a, b; both roots; `p[a] = b`, `w[a] = 2·1/1 = 2` | `a→b, b→b` | `a: 2, b: 1` |
| `union(b, c, 3.0)` | `find(b) = (b, 1)`, `find(c) = (c, 1)`; `p[b] = c`, `w[b] = 3·1/1 = 3` | `a→b, b→c, c→c` | `a: 2, b: 3, c: 1` |
| `query(a, c)` | `find(a)`: recurse to `find(b) = (c, 3)`, so `p[a] = c`, `w[a] = 2·3 = 6` | `a→c, b→c` | `a: 6, b: 3` |
| | `find(c) = (c, 1)`; answer `6/1 = 6.0` | | |

`a/c = 6.0` ✓ (`a = 2b`, `b = 3c`, so `a = 6c`). And note the compression left `w[a] = 6`,
so the next `query(a, ·)` is O(1).

**f. Final code.** The `WeightedDSU` and `calcEquation` in §3, executed above against a
ground-truth assignment on 500 random systems, plus the LeetCode sample.

**g. Complexity.** Time **O((E + Q) · α)** amortised after compression — each `find` walks a
path that compression then flattens. Space **O(V)** for the two dicts.

### 5. Correctness / invariant proof

*INV.* `w[x] = value(x)/value(p[x])`, and `w[root] = 1`.

*`find` preserves it.* The recursive call returns `(root, value(p[x])/value(root))`. Then
`w[x] · (value(p[x])/value(root)) = (value(x)/value(p[x])) · (value(p[x])/value(root)) =
value(x)/value(root)`, which is exactly the new `w[x]` after `p[x] := root`. So the invariant
holds with the new parent. (This is the step people omit, producing a structure that is correct
until the first compression.)

*`union` preserves it.* Derived in §3: `w[ra] = val·wb/wa` is the unique value making
`value(ra)/value(rb)` consistent with `value(a) = val·value(b)`.

*`query` is correct.* Both nodes' weights are relative to the same root, so their quotient is
`value(a)/value(b)`, independent of which node is the root.

*Consistency is not checked.* If the input contains contradictory equations (`a/b = 2` and
`a/b = 3`), `union` silently ignores the second (the roots already match). LC 399 guarantees
consistency; a problem that does not would need `union` to compare `val` against
`wa/wb` and report a contradiction — which is exactly what the parity version does.

*Parity version.* Same argument with the group `({0,1}, ⊕)`. `union` returns `False` precisely
when `a` and `b` are already related and the existing relation `pa ⊕ pb` disagrees with the new
constraint `rel`. Since the group is `{0,1}`, "disagrees" is a single comparison, and the graph
is bipartite iff no `union(·, ·, 1)` ever disagrees — the standard odd-cycle characterisation.

### 6. Common mistakes, each with a concrete counterexample

**M1. Compressing without composing the weight.**

```python
class WeightedDSUBadCompress(WeightedDSU):
    def find(self, x):
        if self.p[x] == x:
            return x, 1.0
        root, w_parent = self.find(self.p[x])
        self.p[x] = root                            # compress...
        return root, self.w[x]                      # BUG: w[x] never updated

d = WeightedDSUBadCompress()
d.union('a', 'b', 2.0)                              # a = 2b
d.union('b', 'c', 3.0)                              # b = 3c
print("M1: a/c =", d.query('a', 'c'), " truth 6.0")
assert abs(d.query('a', 'c') - 2.0) < 1e-9          # WRONG: returns a/b, not a/c
```

**Input `a/b = 2`, `b/c = 3`, query `a/c`. Wrong output 2.0. Right output 6.0.** The node was
re-pointed at the root without rescaling its weight, so it now claims a ratio to the wrong
reference.

**M2. Modelling `≠` as parity.** `≠` is not transitive, and parity makes it so:

```python
# parity DSU forced to model "a != b" and "b != c" concludes a == c
pd = ParityDSU(3)
assert pd.union(0, 1, 1) is True                    # 0 != 1
assert pd.union(1, 2, 1) is True                    # 1 != 2
r0, p0 = pd.find(0); r2, p2 = pd.find(2)
print("M2: parity model says 0 and 2 are", "equal" if p0 == p2 else "different")
assert p0 == p2                                     # it CONCLUDES 0 == 2
# but LC 990's semantics allow 0=0, 1=1, 2=5 -- i.e. 0 != 2 is perfectly satisfiable
assert equationsPossible(["a!=b", "b!=c", "a!=c"]) is True
```

**LC 990 semantics: `a≠b`, `b≠c`, `a≠c` is satisfiable (assign 0, 1, 2). The parity model
concludes `a == c` and would call it unsatisfiable.** Parity is the right model only when the
problem says there are *exactly two* groups.

**M3. Zero or negative ratios.** `value(x) = 0` has no multiplicative inverse, and the division
in `query` raises `ZeroDivisionError`. LC 399's constraints exclude it; a variant would need the
additive (log) formulation, and even then `log(0)` is undefined.

**M4. Float drift on long chains.** Storing `w` as a float and composing 10⁵ times accumulates
error. `fractions.Fraction` is exact and slow; storing `log` values and adding is fast and
approximate in a different way. At LC 399's constraints neither matters, but say which you would
use if asked.

**M5. Forgetting that `query(x, x)` must be 1.0 only for *known* variables.** `query('x', 'x')`
for an unseen `x` is `−1.0`, not `1.0` — the variable does not exist, so the ratio is
undetermined. The code's `if a not in self.p` guard handles it; dropping the guard returns `1.0`
and fails the sample.

### 7. Interview variations

- **"Offsets instead of ratios"** — "`x` is `d` more than `y`". Same code with `+`/`−` replacing
  `·`/`/`, identity 0. Exact in integers, so no float worries.
- **"Modular offsets"** — relations mod `k` (`x ≡ y + d (mod k)`). The group is `ℤ_k`; parity is
  the case `k = 2`.
- **"Detect contradictions"** — have `union` compare the implied relation with the asserted one
  when the roots already match, and report. The parity version already does this.
- **"Friends and enemies"** (trick 36) — instead of parity, use `2n` nodes: `x` and `x+n` mean
  "x in group A" and "x in group B". `enemy(x, y)` is `union(x, y+n)` and `union(x+n, y)`. Less
  elegant, harder to get wrong, and it generalises badly past two groups — which is the honest
  trade-off.
- **"More than two groups with 'must differ'"** — that is graph colouring, NP-hard for `k ≥ 3`.
  A very good thing to recognise out loud.

### 8. Practice — no solutions

**Entry ticket**
- 785. Is Graph Bipartite?
- 990. Satisfiability of Equality Equations (the *non*-parity one — know why)

**Core**
- 399. Evaluate Division
- 886. Possible Bipartition
- 1101. The Earliest Moment When Everyone Become Friends

**Stretch**
- 2076. Process Restricted Friend Requests
- 2867. Count Valid Paths in a Tree
- (CP) "parity constraints with contradictions" — Codeforces 1594D

---

## Pattern 16 — Small-to-large merging

### 1. Intuition, no code

You need, for every node of a tree, an aggregate over its whole subtree that **cannot be
summarised by a number** — the set of distinct values, the count of each colour, the sorted
multiset. Merging children's sets naively is O(n) per node and O(n²) overall.

The fix is one line: **always merge the smaller container into the larger, and reuse the larger
one as the parent's container.** The cost of a merge is the size of the *smaller* side, and an
element pays that cost only when it moves — and it only ever moves into a container at least
twice the size of the one it left. So each element moves ≤ log₂n times, and the total is
**O(n log n)** rather than O(n²).

This is the same accounting as union by size in a DSU, and it is worth noticing that they are
the same theorem: *charge the work to the smaller side, and the smaller side's size doubles.*

### 2. Recognition — how to spot it in an unseen problem

- "for every node, the number of **distinct** values in its subtree"
- "for every node, the most frequent colour in its subtree" (LC 1519's shape)
- "count pairs `(u, v)` in the same subtree with property P" — the DSU-on-tree / "sack" family
- merging *maps* or *sets* up a tree, where the aggregate is not a monoid you can add

**Looks applicable, is not:** aggregates that *are* monoids — subtree sum, subtree max, subtree
size. Those merge in O(1), so a plain post-order DFS is O(n) and small-to-large is pure
overhead. The cue is: **is the child's aggregate a single value, or a collection?**

### 3. Minimal template, derived from the invariant

INV: *after processing node `u`, `sets[u]` is the multiset/set of values in `u`'s subtree, and
every descendant's container has been released.*

The swap is the whole algorithm; everything else is an ordinary post-order DFS. And the DFS must
be **iterative** — a 10⁵-node path blows the recursion limit, exactly as in Pattern 13's M3.

```python
def subtree_distinct_counts(n, par, val):
    """for each node, the number of DISTINCT values in its subtree. O(n log n)."""
    kids = [[] for _ in range(n)]
    for v in range(1, n):
        kids[par[v]].append(v)

    order, stack = [], [0]                          # iterative post-order: build, then reverse
    while stack:
        u = stack.pop()
        order.append(u)
        stack.extend(kids[u])

    ans = [0] * n
    sets = [None] * n
    for u in reversed(order):                       # children are processed before parents
        big = {val[u]}
        for c in kids[u]:
            s, sets[c] = sets[c], None              # release the child's reference
            if len(s) > len(big):
                big, s = s, big                     # THE line: always merge small into large
            big |= s
        sets[u] = big
        ans[u] = len(big)
    return ans


def subtree_distinct_brute(n, par, val):
    kids = [[] for _ in range(n)]
    for v in range(1, n):
        kids[par[v]].append(v)
    ans = [0] * n
    def dfs(u):
        s = {val[u]}
        for c in kids[u]:
            s |= dfs(c)
        ans[u] = len(s)
        return s
    dfs(0)
    return ans


import random
random.seed(48)
for _ in range(600):
    n = random.randint(1, 25)
    par = [0] * n
    for v in range(1, n):
        par[v] = random.randrange(v)                # a random rooted tree
    val = [random.randint(0, 4) for _ in range(n)]
    assert subtree_distinct_counts(n, par, val) == subtree_distinct_brute(n, par, val)
print("small-to-large subtree distinct counts verified on 600 random trees")
```

**Why `big, s = s, big` and not `big.update(s)`.** `big |= s` costs O(len(s)) — the *right-hand*
side. Swapping first guarantees the right-hand side is the smaller container. Without the swap
the code is still *correct* and is O(n²) on a path-shaped tree with distinct values.

Measured, on a caterpillar tree engineered to be the bad case:

```python
import time

def _timeit(fn, *args):
    t0 = time.perf_counter(); fn(*args); return time.perf_counter() - t0

def subtree_distinct_noswap(n, par, val):
    kids = [[] for _ in range(n)]
    for v in range(1, n):
        kids[par[v]].append(v)
    order, stack = [], [0]
    while stack:
        u = stack.pop(); order.append(u); stack.extend(kids[u])
    ans = [0] * n
    sets = [None] * n
    for u in reversed(order):
        big = {val[u]}
        for c in kids[u]:
            s, sets[c] = sets[c], None
            big |= s                                 # BUG (for speed): no swap
        sets[u] = big
        ans[u] = len(big)
    return ans

for N in (2000, 4000, 8000, 16000):
    par = [0] + [i - 1 for i in range(1, N)]        # a path: 0 -> 1 -> 2 -> …
    val = list(range(N))                            # all distinct: sets never collapse
    t_small = min(_timeit(subtree_distinct_counts, N, par, val) for _ in range(3))
    t_naive = min(_timeit(subtree_distinct_noswap, N, par, val) for _ in range(3))
    assert (subtree_distinct_counts(N, par, val)
            == subtree_distinct_noswap(N, par, val))   # same answers, wildly different cost
    print(f"path of {N:>6} nodes: small-to-large {t_small*1000:7.1f} ms   "
          f"no-swap {t_naive*1000:8.1f} ms   ratio {t_naive/t_small:5.0f}x")
```

```
path of   2000 nodes: small-to-large     0.7 ms   no-swap     16.5 ms   ratio    24x
path of   4000 nodes: small-to-large     1.5 ms   no-swap     64.8 ms   ratio    42x
path of   8000 nodes: small-to-large     3.0 ms   no-swap    259.5 ms   ratio    85x
path of  16000 nodes: small-to-large     6.7 ms   no-swap   1053.0 ms   ratio   158x
```

On a path, the no-swap version copies a set of size `k` at every level — Θ(n²) set insertions —
while the swap version copies exactly one element per level. **The ratio roughly doubles every
time `n` doubles**, which is the Θ(n²) versus Θ(n log n) gap made visible. Extrapolating to
`n = 10⁵` gives about 1000×: 40 ms versus 40 seconds. (Absolute times are machine-dependent;
the doubling of the ratio is the part that is not.)

### 4. Worked example — "most frequent subtree value", LC 508-flavoured

**a. Statement.** Given a rooted tree with a value on each node, return for every node the
**number of distinct values** in its subtree. (LC 508 asks for the most frequent *subtree sum*
over a binary tree, which is the O(n) monoid case; this is the version that actually needs
small-to-large.) Constraints: `n ≤ 10⁵`.

**Thought process — what actually goes through your head, in order:**

1. Post-order DFS is obviously the skeleton: a subtree's answer needs its children's answers
   first. The question is what to pass upward.
2. **First idea:** pass the *count* of distinct values upward. This is the instinct trained by
   subtree-sum problems, and it is wrong: `distinct(u)` is **not** a function of the children's
   distinct-counts, because the children's value sets can overlap. Concretely, a node with two
   children each having distinct-count 1: if both children hold the value 7, the parent's count
   is 1 (plus its own); if they hold 7 and 8, it is 2. Same inputs, different answers. Killed,
   and the reason is the one from file 24's "is the state Markov?" test: **the number is not a
   sufficient statistic.**
3. **Second idea:** pass the whole *set* upward. Correct, and now the only question is cost. If
   I write `parent_set |= child_set` in the obvious order, a path-shaped tree makes every level
   copy the whole accumulated set — Θ(n²). Measured above: 65 ms at n = 4000 versus 1.5 ms, and
   4000 is a *small* tree.
4. **The pattern becomes visible** at the observation that `A |= B` costs `|B|`, not `|A|` — so
   the direction of the merge is free to choose and one direction is much cheaper. Merge small
   into large. The cue is general: **whenever a merge's cost is the size of one specific side,
   check whether you may choose which side that is.**
5. The amortised bound needs one sentence to be sure of: an element moves only when it is on the
   smaller side, so the container it lands in is at least twice the size of the one it left;
   sizes are bounded by `n`; hence ≤ log₂n moves per element.

**b. Brute force.** For each node, walk its whole subtree and collect values: O(n) per node,
**O(n²)** total — 10¹⁰ at the limits.

**c. The key observation.** A set union's cost is the size of the smaller operand *if you are
free to pick which operand survives*. Reusing the larger container turns O(n²) into O(n log n).

**d. Derivation.** §3.

**e. Dry run** on a 5-node tree: `par = [0, 0, 0, 1, 1]`, `val = [1, 2, 1, 3, 2]`.
So node 0 has children 1 and 2; node 1 has children 3 and 4.

| node (post-order) | own value | children's sets | swap? | merged set | answer |
|---|---|---|---|---|---|
| 3 | 3 | — | — | `{3}` | 1 |
| 4 | 2 | — | — | `{2}` | 1 |
| 2 | 1 | — | — | `{1}` | 1 |
| 1 | 2 | `{3}`, `{2}` | `big={2}`, then merge `{3}` (equal size, no swap); then merge `{2}` from child 4 — already present | `{2, 3}` | 2 |
| 0 | 1 | `{2,3}` (node 1), `{1}` (node 2) | `big={1}` vs `{2,3}`: **swap**, so `big` becomes `{2,3}` and `{1}` is merged in | `{1, 2, 3}` | 3 |

`ans = [3, 2, 1, 1, 1]` ✓. Row `0` is the one that matters: without the swap, the 2-element set
would have been copied into the 1-element one.

**f. Final code.** `subtree_distinct_counts` in §3, executed against the recursive brute force on
600 random trees, plus the timing comparison.

**g. Complexity.** Time **O(n log n)** — each element moves between containers at most ⌊log₂n⌋
times because each move at least doubles its container's size; each move is one set insertion,
O(1) expected. Space **O(n)** — the containers alive at any moment hold at most `n` elements in
total, since each element is in exactly one. Set-hashing makes the constants meaningful but not
asymptotic.

### 5. Correctness / invariant proof

*Correctness.* Independent of the swap: `sets[u]` ends as the union of `{val[u]}` with every
child's set, which by induction is the set of values in `u`'s subtree. The swap only exchanges
which physical object is reused; `|=` is commutative on sets.

*The O(n log n) bound.* Charge each set-insertion to the element inserted. An element `x` is
inserted when it is on the **smaller** side of a merge — i.e. its container has size `s` and the
other has size ≥ `s`, so the resulting container has size ≥ `2s`. Thus every insertion at least
doubles the size of the container holding `x`, and sizes never exceed `n`, so `x` is inserted at
most ⌊log₂n⌋ times. Summing over `n` elements gives O(n log n) insertions. ∎

*Why the bound fails without the swap.* Then an element can be inserted once per ancestor with
no doubling guarantee — Θ(n) times on a path, hence Θ(n²) total. The measurement in §3 is that
gap made visible.

### 6. Common mistakes, each with a concrete counterexample

**M1. Merging in the wrong direction.** §3's measurement: 43× slower at n = 4000, 163× at
n = 16,000, and the ratio doubles with every doubling of `n`. Correct answers, TLE.

**M2. Not releasing the child's reference.** Keeping `sets[c]` alive after merging holds memory
proportional to the *sum* of all subtree sizes, O(n log n) or worse in practice. Setting
`sets[c] = None` lets the object be collected — and on a large tree that is the difference
between passing and an MLE.

**M3. Recursive DFS.** A 10⁵-node path exceeds Python's recursion limit. Use the two-phase
iterative order in §3 (build a pre-order with an explicit stack, then iterate it in reverse —
that reversed pre-order is a valid post-order for the purpose of "children before parents").

**M4. Using it for a monoid aggregate.** Subtree sums merge in O(1); small-to-large adds a set
per node for nothing. The tell is: your merge is `+`, not `|`.

**M5. Assuming the *answer* can be swapped along with the container.** If the aggregate carries
per-node state beyond the container (a running max frequency, say), swapping containers must
also swap that state. The classic bug in "most frequent colour in each subtree": the swap moves
the counter dict but leaves the cached "current max" describing the wrong dict.

### 7. Interview variations

- **"Most frequent value in each subtree."** Containers become `Counter`s; carry `(best_count,
  best_values)` alongside and update it as you merge (and swap it with the container).
- **"Number of pairs in a subtree with the same value."** Merge counters and add
  `cnt_small[v] · cnt_big[v]` *before* inserting — the standard "count cross pairs during the
  merge" trick.
- **"DSU on tree / sack."** The O(n log n) technique for "answer a query per subtree" without
  containers: keep one global counter, recurse into light children and clear, then the heavy
  child and keep. Same bound, different constant, and it needs the heavy-child decomposition.
- **"Merge sorted lists instead of sets."** Same argument, but merging two sorted lists costs
  O(|A| + |B|), not O(min) — so small-to-large does **not** save you and you need a
  mergeable heap or a different decomposition. Worth knowing where the trick stops.
- **"Merging segment trees."** Dynamic segment trees can be merged in O(total nodes destroyed),
  which is O(n log n) amortised — the tree analogue of this pattern.

### 8. Practice — no solutions

**Entry ticket**
- 508. Most Frequent Subtree Sum (the O(n) monoid case — do it first, to feel the difference)

**Core**
- 1519. Number of Nodes in the Sub-Tree With the Same Label
- 2003. Smallest Missing Genetic Value in Each Subtree

**Stretch**
- 2867. Count Valid Paths in a Tree
- (CP) Codeforces 600E "Lomsat gelral" — the canonical DSU-on-tree problem

---

# Part 6 — Order-statistic structures in Python

## The problem: Python has no `std::set`

C++ gives you `std::set` / `std::multiset` (ordered, O(log n) insert/erase/lower_bound) and Java
gives you `TreeMap`/`TreeSet`. **Python's standard library has neither.** `heapq` gives you the
minimum and nothing else; `bisect` gives you O(log n) *search* on a list but O(n) *insertion*;
`dict` and `set` are unordered.

This is the single biggest practical gap between Python and C++ for competitive programming, and
knowing the four workarounds — and which one a given problem actually needs — matters more than
any individual structure in this file.

## The four options

### 6.1 `sortedcontainers.SortedList` — third party, but installed on LeetCode

```
from sortedcontainers import SortedList
sl = SortedList()
sl.add(x); sl.remove(x)          # O(n^(1/3)) in practice, ~O(log n) effective
sl.bisect_left(x)                # rank of x
sl[k]                            # k-th smallest, O(log n)
sl.irange(lo, hi)                # all values in a range
```

It is a list-of-lists (square-root-ish decomposition) with an index tree over the block sizes.
Insert is O(√[3]{n}) amortised in theory and extremely fast in practice, because the per-block
`insort` is a C memmove.

**This is the right answer on LeetCode.** It is available there, it is six lines instead of
forty, and a `SortedList` solution to LC 315 or LC 480 is both faster to write and usually faster
to run than a hand-rolled Fenwick. Use it, and *say* you are using it — an interviewer who knows
Python will nod; one who does not will ask what it is, which is a chance to explain the trade-off.

**Every implementation in this file is stdlib-only**, because the brief for this knowledge base
is stdlib-only and because `sortedcontainers` is not available on every judge. But do not
hand-roll a BIT on LeetCode out of principle.

### 6.2 `bisect.insort` on a plain list — stdlib, O(n) insert, C-speed

```python
from bisect import bisect_left, bisect_right, insort

class SortedListLite:
    """what you write when sortedcontainers is unavailable and n is not huge."""
    def __init__(self):
        self.a = []
    def add(self, v):
        insort(self.a, v)                              # O(log n) search + O(n) memmove
    def remove(self, v):
        self.a.pop(bisect_left(self.a, v))
    def count_less(self, v):
        return bisect_left(self.a, v)
    def kth(self, k):                                  # 1-indexed
        return self.a[k - 1]
    def __len__(self):
        return len(self.a)


import random
random.seed(51)
for _ in range(400):
    s = SortedListLite(); ref = []
    for _ in range(80):
        if random.random() < 0.7 or not ref:
            v = random.randint(0, 30); s.add(v); insort(ref, v)
        else:
            v = random.choice(ref); s.remove(v); ref.pop(bisect_left(ref, v))
        assert s.a == ref
print("bisect.insort list verified against a reference list, 400 x 80 operations")
```

The memmove is `memmove(3)` on a contiguous pointer array — roughly a gigabyte per second — so
"O(n)" here costs about `8n` bytes of copying per insert, not `n` Python operations. That is why
the crossover with a Python-level Fenwick sits as high as n ≈ 10⁴ rather than at n ≈ 100.

### 6.3 A Fenwick over compressed values — stdlib, O(log n), needs the universe offline

Pattern 4's `OrderedMultiset`: `insert`, `erase`, `count_less`, `count_le` and `kth`, all
O(log m) over `m` distinct values. **The catch is that you must know every value that will ever
be inserted, before you start** — which is fine for an offline problem (you are given the array)
and impossible for a true stream.

### 6.4 Two heaps — stdlib, O(log n), but only gives you the median

```python
import heapq

class MedianFinder:
    def __init__(self):
        self.lo = []          # max-heap (values negated): the smaller half
        self.hi = []          # min-heap:                  the larger half
    def addNum(self, num):
        heapq.heappush(self.lo, -num)                  # always in via lo…
        heapq.heappush(self.hi, -heapq.heappop(self.lo))   # …then rebalance across
        if len(self.hi) > len(self.lo):
            heapq.heappush(self.lo, -heapq.heappop(self.hi))
    def findMedian(self):
        if len(self.lo) > len(self.hi):
            return float(-self.lo[0])
        return (-self.lo[0] + self.hi[0]) / 2.0


random.seed(52)
for _ in range(400):
    mf = MedianFinder(); ref = []
    for _ in range(60):
        v = random.randint(-20, 20)
        mf.addNum(v); insort(ref, v)
        n = len(ref)
        want = float(ref[n // 2]) if n % 2 else (ref[n // 2 - 1] + ref[n // 2]) / 2.0
        assert abs(mf.findMedian() - want) < 1e-9
print("two-heap median verified against a sorted reference, 400 x 60 insertions")
```

The push-then-pop-then-rebalance idiom is worth internalising: it guarantees the element is
*compared against both halves* rather than blindly placed, which is where the naive
"push to whichever half looks right" version goes wrong.

Deletion of an *arbitrary* value needs lazy deletion (a `Counter` of pending removals plus a
"clean the tops" loop), and the moment you write that you should ask whether a Fenwick or a
`SortedList` would be simpler. Usually yes.

## The honest trade-off table

| | `SortedList` | `insort` list | Fenwick + compression | dynamic segment tree | two heaps |
|---|---|---|---|---|---|
| stdlib? | **no** (on LeetCode, yes) | yes | yes | yes | yes |
| insert | ~O(log n) | O(log n) search + O(n) memmove | O(log m) | O(log C) | O(log n) |
| erase(value) | ~O(log n) | O(n) memmove | O(log m) | O(log C) | O(log n) + lazy bookkeeping |
| k-th smallest | O(log n) | **O(1)** | O(log m) descent | O(log C) | median only |
| rank(x) | O(log n) | O(log n) | O(log m) | O(log C) | ✗ |
| range count | O(log n) | O(log n) | O(log m) | O(log C) | ✗ |
| needs the universe up front | no | no | **yes** | no | no |
| lines of code | 1 | 10 | 40 | 60 | 15 |
| iterate in order | yes | yes | no (only by rank) | no | ✗ |

**Measured**, inserting `n` random 32-bit values and doing one rank query after each:

```python
import random, time, heapq
from bisect import bisect_left, insort

class _BIT:
    __slots__ = ('n', 't')
    def __init__(self, n):
        self.n = n; self.t = [0] * (n + 1)
    def add(self, i, v):
        i += 1
        while i <= self.n:
            self.t[i] += v; i += i & -i
    def pre(self, k):
        s = 0
        while k > 0:
            s += self.t[k]; k -= k & -k
        return s

def bench(n):
    random.seed(7)
    vals = [random.randrange(10 ** 9) for _ in range(n)]

    t0 = time.perf_counter()                            # insort + bisect
    a = []
    for v in vals:
        insort(a, v); bisect_left(a, v)
    t_insort = time.perf_counter() - t0

    t0 = time.perf_counter()                            # Fenwick over compressed values
    xs = sorted(set(vals)); rank = {v: i for i, v in enumerate(xs)}
    b = _BIT(len(xs))
    for v in vals:
        b.add(rank[v], 1); b.pre(rank[v])
    t_bit = time.perf_counter() - t0

    t0 = time.perf_counter()                            # heappush only, for scale
    h = []
    for v in vals:
        heapq.heappush(h, v)
    t_heap = time.perf_counter() - t0
    return t_insort, t_bit, t_heap

print(f"{'n':>8}{'insort+bisect':>16}{'BIT(compressed)':>18}{'heappush only':>16}")
for n in (10_000, 50_000, 100_000, 200_000):
    ti, tb, th = bench(n)
    print(f"{n:>8}{ti*1000:>14.1f}ms{tb*1000:>16.1f}ms{th*1000:>14.1f}ms")
```

```
       n   insort+bisect   BIT(compressed)   heappush only
   10000          12.1ms            13.5ms           0.7ms
   50000         227.0ms            99.1ms           3.4ms
  100000         906.4ms           224.9ms           7.0ms
  200000        3645.9ms           556.7ms          14.3ms
```

Read this table before choosing (absolute times are machine-dependent; the *shape* is not):

- **At n ≈ 10,000 the two are level**, despite `insort` being O(n) per insert — because the
  memmove is C and the Fenwick loop is Python bytecode. Below that, the list wins outright and
  is a tenth of the code.
- **Past the crossover the list goes quadratic**: 4× the work from n = 10⁵ to 2·10⁵ for the
  Fenwick's O(n log n), but 4× *and* rising for the list. 3.6 s at n = 2·10⁵ is a TLE on any
  judge; the Fenwick's 0.56 s is not.
- `heappush` is 40–250× cheaper than either — a reminder that if you only need the *minimum*,
  neither structure is the right tool.

**So the decision rule is:**

```
Need only min/max, or only the median?        -> heapq (one heap, or two)
On LeetCode?                                  -> sortedcontainers.SortedList
n ≲ 10⁴ and you need ranks or k-th?            -> bisect.insort on a list
n larger, values all known in advance?         -> Fenwick over compressed values
n larger, values arriving online?              -> dynamic segment tree over the value range
Need to iterate in sorted order?               -> SortedList or the insort list, not a Fenwick
```

---

# Part 7 — When NOT to reach for any of this

This section is the most important one in the file for anyone preparing for an SDE interview.

## 7.1 In an interview, a segment tree is almost always the wrong answer

Say it plainly: **if your solution to a 45-minute interview problem is a lazy segment tree, you
have almost certainly missed the intended answer.** The intended answer is nearly always one of:

- a **sorted list plus binary search** (`bisect`), or a sort followed by a linear sweep;
- **prefix sums** or a **difference array** (file 07);
- a **heap** (file 09);
- a **monotonic stack or deque** (file 11);
- a **hash map** (file 04).

There are three concrete reasons, and they are worth having ready as sentences:

1. **Time.** A correct lazy segment tree with a push/pull discipline is 40–60 lines. Typing it
   costs 15 minutes you do not have, and every one of the mistakes in Pattern 8's §6 is
   available to you under pressure.
2. **Signal.** Interviewers read "reached for heavy machinery" as "did not find the simple
   invariant". LC 218's heap sweep is 15 lines and demonstrates a sweep-line insight; the
   segment tree version is 50 lines and demonstrates that you have memorised a segment tree.
3. **Debuggability.** When your segment tree is wrong at minute 38, there is no path back.

**The move that actually scores points** (trick 41) is to *name* the structure and then not use
it: "This is a range-update range-query problem, so a Fenwick or a lazy segment tree would do it
in O(log n) per operation. But since all the updates come before all the queries, a difference
array gives O(n + q) in five lines — let me write that, and I'll come back to the tree if the
constraints change."

That sentence demonstrates the recognition (which is what is being tested) without spending the
15 minutes.

## 7.2 The cases where these structures *are* the answer

Be equally clear about the other side. Reach for this file when:

- you are doing **competitive programming**, where `n, q ≤ 2·10⁵` and O(n√n) will TLE;
- the problem is a specific LeetCode Hard whose editorial is a tree — LC 218, 315, 327, 493,
  699, 715, 850, 2276, 2286, 3161 — and you want to solve it *the intended way*;
- the interviewer explicitly asks for the follow-up: "now suppose the array can be updated";
- you are designing something real where the workload genuinely is interleaved updates and
  range queries at scale (a time-series store, a leaderboard with live scores).

And even then, check the cheaper answers first. The decision table in §0.3 exists to make that
check mechanical rather than a matter of taste.

## 7.3 Structures deliberately not covered here

Referenced, not re-taught:

| Structure | Where it lives | Why not here |
|---|---|---|
| Monotonic stack / deque | file **11** | O(n) for sliding-window extrema and next-greater; strictly better than any tree for those shapes |
| Heaps, k-th largest, intervals | files **09**, **14** | a size-k heap beats an order-statistic tree when k is fixed |
| Tries | file **19** | prefix structures over strings/bits, a different axis entirely |
| Prefix sums, difference arrays | file **07** | the static and batch-update cases these structures generalise |
| DSU basics, Kruskal, components | file **20** | Part 5 covers only the extensions |
| LCA, HLD, Euler tour + RMQ | file **30** | tree decompositions; they *use* sparse tables and segment trees but belong with graphs |
| Mo's algorithm, sqrt decomposition | file **31** | O((n+q)√n) offline range queries — the answer when the aggregate does not decompose at all (distinct counts) |
| Wavelet tree, persistent segment tree | file **31** | k-th-in-range in O(log n); CP-only |
| Segment tree beats | — | range chmin/chmax with sums, amortised O(log²n); genuinely advanced CP |
| Link-cut trees, Euler tour trees | — | online dynamic connectivity; nobody needs these for interviews |

---

# Pattern-to-signal summary

| # | Pattern | Signal in the statement | The move | Cost |
|---|---|---|---|---|
| 1 | Fenwick, point update + prefix query | "update(i, v)" and "sumRange(l, r)" as methods | `i += i&-i` up, `k -= k&-k` down | O(log n) both |
| 2 | Fenwick over the value axis | "count of smaller to the right", "inversions", "sum in `[lo, hi]`" | compress values, sweep, **query then insert** | O(n log n) |
| 3 | Difference-Fenwick / two Fenwicks | "add v to `[l,r]`" interleaved with reads | `add(l,v); add(r+1,-v)`; `pre(k) = k·B1 − B2` | O(log n) |
| 4 | Fenwick descent | "k-th smallest with updates", "first prefix ≥ x" | walk the bits high→low, one node per bit | O(log n) |
| 5 | 2-D Fenwick | "update(r,c)" + "sumRegion" | nest the 1-D loops; inclusion–exclusion | O(log R log C) |
| 6 | Monotone Fenwick (prefix min/max) | a DP `dp[i] = 1 + max{dp[j] : key(j) < key(i)}`; updates only ever improve | `chmax` up the same chain, `pre_max` down it | O(log n); dies if a value moves the wrong way |
| 7 | Iterative segment tree | point update + range query, **no inverse** (min/max/gcd/custom) | leaves at `[n,2n)`, two accumulators | O(log n) |
| 8 | Lazy propagation | range update **interleaved with** range query | tag = "applied to me, owed to my children"; push before descending, pull after | O(log n) |
| 9 | Segment tree descent | "first index with prefix ≥ x" / "first ≥ x to the right" | descend once instead of binary-searching queries | O(log n) not O(log²n) |
| 10 | Merge-sort tree | "how many in `[l,r]` are ≤ x", static | node = sorted list; `bisect` per cover node | O(log²n) |
| 11 | Sparse table | static + **idempotent** (min/max/gcd/and/or) + many queries | two overlapping power-of-two blocks | O(1) query |
| 12 | Coordinate compression | coords to 10⁹, only 10⁵ of them appear | `sorted(set(...))`; weight the gaps if the answer is a length | O(n log n) |
| 13 | DSU + size + compression | "connected **so far**", "how many groups" | union by size, iterative two-pass `find` | O(α(n)) |
| 14 | DSU with rollback | edges added **and removed**; DFS that must backtrack | drop compression, keep an undo stack | O(log n) find |
| 15 | Weighted / parity DSU | "a/b = 2.0, what is a/c", "must be in different groups" | store the relation to the parent, compose during `find` | O(α(n)) |
| 16 | Small-to-large | per-subtree aggregate that is a **set**, not a number | merge the smaller container into the larger | O(n log n) |

---

# The five mistakes most likely to cost points

**1. Reaching for a tree when the problem is static or batched.** Prefix sums answer static
range sums in O(1); difference arrays answer "all updates then all queries" in O(n + q). The
Fenwick version of LC 1109 is correct and ~50× slower (§0.4(d)), and in an interview it reads
as a missed
observation. **Ask "are updates and queries interleaved?" before writing a line.** That single
question routes you between file 07 and this one.

**2. Using a Fenwick where the operator has no inverse.** `pre_min(r+1)` and `pre_min(l)` do not
determine `min(a[l..r])` — §0.3's `[0,5,9]` versus `[0,5,3]` have identical prefix minima and
range minima 5 and 3. And the "fix" of a chmin-Fenwick is silently wrong the first time a value
*increases*: `[5,1,7,9]` with `a[1] = 8` still reports `min = 1` where the truth is 5. If the
merge is min/max/gcd, it is a segment tree.

**3. Pulling before pushing in a lazy segment tree.** The parent recomputes itself from stale
children and the pending tag vanishes. Concretely: `update(0,3,+5)` then a **no-op**
`update(0,0,0)` on four zeros makes `query(0,3)` return **0** instead of **20** — and because
the operation that destroys the data is itself harmless, the failing call tells you nothing.
The discipline is one line: `_push` at the top of every partial branch, `_pull` at the bottom.

**4. Compressing coordinates and then counting cells when the answer is a length.** Intervals
`[1,10]` and `[100,200]` compress to **2 cells** but cover **111 integers**. Points get counted;
lengths and areas must be *weighted* by `xs[i+1] − xs[i]`. The same error in 2-D turns LC 850's
`[[0,0,10⁹,10⁹]]` from 10¹⁸ into 1. Ask "is my answer a count or a measure?" every single time.

**5. Getting the sweep order backwards in a counting Fenwick.** "Query, then insert" is what
makes `i < j` strict. Insert-first plus a `−1` patch gives `[2,2,2] → [2,1,0]` where the truth is
`[0,0,0]`, because duplicates cannot be distinguished from self. The invariant to say out loud
before coding: *"at the moment I query index `i`, the tree contains exactly the elements to its
right, and nothing else."*

**Honourable mentions:** forgetting the `i += 1` shift (`0 & -0 == 0`, infinite loop); a falsy
`if lz[x]:` check on an assign tree (assigning 0 never reaches the children); recursive `find`
on a 10⁵-node chain (`RecursionError`); and merging large-into-small in a subtree aggregation
(correct answers, quadratic time, ~160× slower at n = 16,000 and doubling with every doubling
of n).

---

## Related files

The seven-step protocol that tells you to compute a target complexity and check the cheaper
structure first → **00**. Constraint sizes → target complexity, and the measured Python cost
tables that explain why `insort` beats a Fenwick below n ≈ 10⁴ → **01**.

**Prefix sums and difference arrays — read file 07 first.** This file is the answer to the
question that file ends on: what happens when updates interleave with queries. Its §0.5
"what invertible actually requires" is the same algebra ladder as §0.2 here.

Hash maps for the *equality* version of every counting problem here (LC 560 versus LC 327) →
**04**. Binary search on a monotone predicate, which segment tree descent replaces → **08**.
Heaps, and the lazy-deletion sweep that beats the segment tree on LC 218 → **09**, **14**.
Monotonic stack and deque, which beat sparse tables and segment trees on sliding-window extrema
and next-greater problems → **11**.

Recursion, the divide-and-conquer contract behind every segment tree, and merge sort — the
alternative inversion counter → **16**. Tries, the other "tree over a different axis" →
**19**. Graphs: DSU basics, Kruskal, connectivity, bipartite BFS → **20**, **21**, **22**.
DP, where LC 300's O(n log n) patience-sorting solution lives and where a max-Fenwick gives the
LIS-with-constraints variants (LC 2407) → **24**.

Bit manipulation — `i & -i`, `bit_length`, and why `-i` is `~i + 1` → **26**. Number theory,
where `gcd`'s idempotence comes from and where modular arithmetic for Fenwicks mod p lives →
**27**. String matching structures → **29**. LCA, Euler tour + sparse table RMQ, heavy-light
decomposition, and the graph algorithms that consume these structures → **30**.
Competitive-programming extras — Mo's algorithm, sqrt decomposition, wavelet trees, persistent
segment trees, segment tree beats → **31**. Design problems, where LC 715 and LC 2276 also
belong → **32**.
