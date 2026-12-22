# Find Median from Data Stream

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/find-median-from-data-stream
**Topics:** Two Pointers, Design, Sorting, Heap (Priority Queue), Data Stream
**Main Pattern:** Two Heaps — max-heap of the lower half, min-heap of the upper half
**CSV Position:** 56
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We must design an object that swallows integers one at a time and, whenever asked, reports the
median of everything it has swallowed so far. Two methods:

- `addNum(num)` — absorb one more integer from the stream.
- `findMedian()` — return the median of the whole multiset seen so far, as a float.

The median is defined positionally: sort everything seen so far; if the count is odd the median
is the single middle element, if the count is even it is the **average of the two middle
elements**.

Details that actually change the code:

- **This is a multiset, not a set.** Nothing says values are distinct. `addNum(5)` three times
  means three fives, all of which count toward the position of the median. Any solution that
  de-duplicates is wrong.
- **Even counts return a non-integer.** `[1, 2]` → `1.5`. The return type is a float, and the
  average must be a true division. This is a real trap in Python because `//` on negatives
  floors toward −∞: `(-3 + -2) // 2 == -3`, while the correct median of `[-3, -2]` is `-2.5`.
- **Queries interleave with insertions arbitrarily.** We are not handed the whole stream and
  then asked once. The worst realistic workload is `add, find, add, find, …`, so *both*
  operations have to be cheap; making one O(1) by making the other O(n) just moves the cost.
- **`findMedian` is only called when at least one element exists.** So we do not need an
  "empty" sentinel, though it is worth saying out loud that we are relying on that guarantee.
- **Answers within `10^-5` are accepted.** That is a hint that floating point is expected and
  that we should not be doing anything exotic with exact rational arithmetic.
- Constraints: `-10^5 <= num <= 10^5`, and **at most `5 * 10^4` calls in total** to `addNum`
  and `findMedian` combined. The value range is tiny — only 200 001 distinct possible values —
  and the follow-ups exist precisely to make you notice that.

What makes it hard: the median is an **order statistic** — a query about *position in sorted
order* — but the data arrives in arbitrary order and never stops arriving. Sorting is the
obvious way to answer a positional question, and sorting is exactly what we cannot afford to
redo. The whole problem is finding a structure that keeps just enough order to name the middle
element, without paying to order everything else.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the contract as two methods and pin down the even-count rule, since that is the one
   place the definition can bite.
2. Say out loud that queries and insertions interleave, so both need to be fast — this is the
   observation that shapes the entire design.
3. Walk three or four operations by hand so the even/odd alternation is concrete.
4. Name the naive design (`list` + sort on every query), state its cost, and only then attack it.

Something you could actually say:

> "So I'm building a streaming median. Numbers arrive one at a time and at any moment someone
> can ask for the median of everything so far — middle element if the count is odd, average of
> the middle two if it's even. Let me check one thing: `findMedian` is never called before the
> first `addNum`, right? Good, no empty case.
>
> Concretely: add 1, add 2, median is 1.5; add 3, median is 2. The naive design is to keep a
> list and sort it whenever someone asks — adds are free, queries are O(n log n). Since the
> workload can be add/query/add/query, that's a full sort per element, which is way too slow.
>
> The thing I want to notice before I optimise is that `findMedian` reads *one or two* elements
> out of the whole collection. I'm paying to order n elements to look at two of them. So the
> question is whether I can maintain just the boundary instead of the whole order."

That last paragraph is the interview. Everything after it is implementation.

---

# 3. Clarifying Questions

- Is `findMedian` ever called before any number is added? (LeetCode guarantees not; ask, because
  it decides whether `low[0]` needs a guard.)
- Duplicates — can the same value arrive many times, and do all copies count toward the median?
  (Yes to both. Confirming it rules out a "distinct values" set-based design.)
- Is there ever a `remove`, or is the stream append-only? (Append-only here. If removal were
  allowed the two-heap design needs lazy deletion, which is a different and much fiddlier
  problem — this is worth flagging because it is the classic follow-up.)
- Is the ratio of `addNum` to `findMedian` calls known? (If queries are extremely rare, an O(1)
  add with an expensive query is genuinely better. Asking shows you understand that "optimal"
  depends on the workload.)
- Can I assume 64-bit-safe arithmetic for the even-count sum? (In Python, yes, ints are
  arbitrary precision. In Java/C++ `(a + b) / 2` on two ints near the limit overflows and you
  would write `a + (b - a) / 2` — worth saying, not worth coding here.)
- Does the answer need to be exact, or is floating point acceptable? (`10^-5` tolerance says
  floating point is fine.)

Do **not** ask what the median of an even-length list is — the statement spells it out with an
example.

**Which constraints decide the algorithm:** the binding constraint is **`5 * 10^4` total calls**
paired with the fact that the *split* between adds and queries is not specified. If half of them
are queries, the brute force does 25 000 sorts of an average-length-12 500 list — on the order of
`25000 × 12500 × log(12500) ≈ 4 × 10^9` element comparisons. Dead. Meanwhile
`5 × 10^4 × log2(5 × 10^4) ≈ 8 × 10^5` heap steps is nothing. The other constraint,
`|num| <= 10^5`, does **not** matter for the main solution — but it is the entire content of
both official follow-ups, because 200 001 possible values is small enough to index directly.

---

# 4. What Should I Notice?

### "Median" is a positional query, not a value query

Everything you have trained on hash maps for — "does value `v` exist", "how many `v`s are
there" — is useless here. Nobody asks about a value; they ask *which value sits at index
`n // 2` of the sorted order*. That immediately rules out dicts and sets as the core structure
and pushes you toward things that maintain order: sorted arrays, balanced BSTs, heaps, Fenwick
trees over the value domain.

### The query reads one or two elements out of `n`

This is the observation the whole solution hangs on. `findMedian` does not need the sorted
order — it needs the element at position `⌈n/2⌉ − 1` and possibly the one at `⌈n/2⌉`. If you
find yourself maintaining a total order to serve a two-element query, you are over-paying, and
the fix is always to maintain only the part of the order the query touches.

### "The middle" is an interior element of the whole set, but an *extreme* of each half

A heap is brilliant at one thing: hand me the minimum (or maximum) in O(1), and let me insert
in O(log n). It is useless for interior elements. So one heap cannot serve a median directly.
But if you **cut the multiset in half at the median**, the median stops being interior: it is
the *largest* element of the lower half, or the *smallest* of the upper half, or the average of
the two. Both of those are extremes. That reframing — split the data so that the thing you want
sits at a boundary — is what turns "heaps can't do medians" into "two heaps can".

### Insertions and queries interleave, and the stream never ends

There is no offline phase. Anything that says "sort at the end" or "sort once, then answer many
queries" is off the table. Whatever we build must be *incrementally maintainable*: absorbing one
new element must be cheap, not just possible.

### Both halves are only ever touched at the boundary

When a new number arrives, it either belongs in the lower half or the upper half, and inserting
it can shift the median by at most one position. So repairing the structure after an insert is a
local, constant-sized operation on the boundary — never a global reshuffle. That is why O(log n)
per add is achievable at all.

### `-10^5 <= num <= 10^5` is suspiciously small

Only 200 001 possible values. A plain array of counters indexed by value would fit in memory
comfortably. The main solution does not need this, but the moment you see the follow-ups
("what if all integers are in `[0, 100]`?") this constraint is what they are pointing at. Notice
it during the main solve so the follow-up does not surprise you.

---

# 5. Brute-Force Approach

## Intuition

There is a slower baseline here, so the "pure design problem" escape hatch does not apply: keep
every number in a plain list, and when someone asks for the median, sort a copy and read the
middle. `addNum` becomes trivially cheap and all the work is pushed into `findMedian`.

## Algorithm

1. Keep a list `values`, initially empty.
2. `addNum(num)`: append `num`. Nothing else.
3. `findMedian()`:
   - Sort a copy of `values` into `ordered`.
   - Let `n = len(ordered)` and `middle = n // 2`.
   - If `n` is odd, return `ordered[middle]` as a float.
   - If `n` is even, return `(ordered[middle - 1] + ordered[middle]) / 2.0`.

## Python Code

```python
from typing import List


class MedianFinderSorting:
    def __init__(self):
        self.values: List[int] = []

    def addNum(self, num: int) -> None:
        self.values.append(num)

    def findMedian(self) -> float:
        ordered = sorted(self.values)          # full sort, every single query
        n = len(ordered)
        middle = n // 2
        if n % 2 == 1:
            return float(ordered[middle])
        return (ordered[middle - 1] + ordered[middle]) / 2.0
```

## Time Complexity

`addNum` is **O(1) amortized** — a Python list append is a constant-time write plus an
occasional geometric resize, which amortizes to O(1).

`findMedian` is **O(n log n)** where `n` is the number of elements added so far: `sorted()`
builds a new list (O(n)) and Timsort performs O(n log n) comparisons in the general case.

The number that matters is the **whole workload**, not one call. With `q` operations split as
`q/2` adds and `q/2` queries interleaved, the k-th query sees roughly `k` elements and costs
`k log k`, so the total is `Σ_{k=1}^{q/2} k log k = O(q² log q)`. For `q = 5 × 10^4` that is on
the order of `4 × 10^9` comparisons.

Measured: 3 000 add-then-query pairs take **0.409 s**, while the optimal solution below handles
50 000 add-then-query pairs in **0.049 s** — about 139× more expensive per call, and the gap
widens with `n` because the brute force's per-call cost grows while the optimal's barely does.

## Space Complexity

**O(n)** for the stored list, plus a transient **O(n)** for the sorted copy built inside every
query. So the peak is O(n) but we churn a fresh n-element allocation per query, which is real
work the asymptotic notation hides.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is embarrassingly specific: **between two consecutive queries the multiset
changed by one element, and we re-sort from scratch anyway.** We spend `O(n log n)` establishing
a total order, read exactly one or two elements out of it, then throw the entire order away —
and rebuild it identically on the next call. Every comparison Timsort makes about the
relationship between two old elements was already made, and answered the same way, on the
previous query.

Two separate wastes stack here, and separating them is what leads to the answer:

1. We rebuild an order that was almost entirely still valid.
2. We build a **total** order when the query only inspects the **middle**.

Fixing (1) alone gets you a decent solution. Fixing (2) is what gets you the intended one.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The sort. Concretely: if the stream so far is `[6, 10, 2, 6]` and we query, Timsort determines
the full order `[2, 6, 6, 10]`. Then `5` arrives and we query again — and Timsort re-derives
that `2 < 6`, `6 <= 6`, `6 < 10`, all facts it established one call ago, before slotting `5`
into place. Only the facts *about the new element* are new. Every other comparison is a repeat.

Second, subtler repetition: even a perfect incremental sort would be doing too much. `findMedian`
touches `ordered[middle]` and maybe `ordered[middle - 1]`. The relative order of the smallest
three elements among themselves is never read. Neither is the order of the largest three among
themselves. We are computing an answer to a question nobody asked.

## What information do I wish I had?

Fixing waste (1) first, because it is the obvious move:

> "I wish the list were *already* sorted when the query arrives, so the query is a single index
> read."

That wish is easy to grant with a binary-search insert:

```python
from bisect import insort
from typing import List


class MedianFinderInsort:
    def __init__(self):
        self.ordered: List[int] = []

    def addNum(self, num: int) -> None:
        insort(self.ordered, num)              # O(log n) to find, O(n) to shift

    def findMedian(self) -> float:
        n = len(self.ordered)
        middle = n // 2
        if n % 2 == 1:
            return float(self.ordered[middle])
        return (self.ordered[middle - 1] + self.ordered[middle]) / 2.0
```

Query is now **O(1)** and the total workload drops from `O(q² log q)` to `O(q²)`. Real progress —
and worth saying in an interview, because it shows you can improve incrementally rather than
only recognising a memorised final answer.

But now measure the *new* bottleneck honestly. `insort` does an O(log n) `bisect` and then a
list insertion, and inserting into the middle of a Python list shifts every element after the
insertion point: **O(n) per add**. We have moved the linear cost from the query to the add; we
have not removed it.

So sharpen the wish using waste (2):

> "I don't actually need a sorted array. I need, in O(1): **the largest element of the smaller
> half** and **the smallest element of the larger half** — and I need to be able to absorb one
> new number in far less than O(n) while keeping those two answers correct."

Say that sentence out loud and the data structure names itself.

## What data structure or technique provides that?

A **heap** answers exactly one question in O(1) — "what is the extreme element?" — and supports
insert and extract-extreme in O(log n). It cannot tell you about interior elements at all, which
is why one heap over all the data is useless for a median.

The move is to stop trying to make the median an extreme of the *whole* set and instead **cut
the set in two at the median**:

- `low` = the smaller half of the values, kept as a **max-heap**. Its extreme (the maximum) is
  the element just below the cut.
- `high` = the larger half, kept as a **min-heap**. Its extreme (the minimum) is the element
  just above the cut.

Now the median is always one of those two peeks, or their average. Both peeks are O(1). And
absorbing a new number is O(log n): push it into one heap, and if that made the halves lopsided
or out of order, move one element across the boundary.

Two implementation facts you must know to write this in Python:

- `heapq` is a **min-heap only**. There is no max-heap. The standard trick is to store
  **negated** values in `low`, so the smallest stored value is the largest real value. Every
  push negates going in and every pop/peek negates coming out. Getting this consistent is 90% of
  the bugs in this problem.
- `heapq` operates on a plain `list` in place. `low[0]` is the root, i.e. the peek, and reading
  it does not mutate anything — which is what makes `findMedian` side-effect free.

Why not a balanced BST / order-statistic tree? It would work and gives O(log n) for both, plus
arbitrary rank queries. But Python has no built-in one, hand-rolling an AVL/red-black tree under
interview pressure is a bad trade, and we only need rank `n/2` — not arbitrary ranks. The two
heaps are the minimum structure that answers the actual question.

## What complexity does that remove?

| Design | addNum | findMedian | Whole workload (`q` ops, interleaved) |
| ------ | ------ | ---------- | ------------------------------------- |
| List + sort per query | O(1) | O(n log n) | O(q² log q) |
| `bisect.insort` | O(n) | O(1) | O(q²) |
| **Two heaps** | **O(log n)** | **O(1)** | **O(q log q)** |

The linear factor is gone from *both* operations. We removed it by giving up something we never
needed: the total order. All we maintain now is a **partition** (which half each element is in)
plus heap order *inside* each half — and heap order is much weaker and much cheaper than sorted
order. That trade — maintain the weakest structure the query can be answered from — is the
transferable lesson of this problem.

---

# 7. Optimal Approach

## Core Idea

Split everything seen so far into two halves at the median:

- `low` holds the smaller half as a max-heap (negated values, because `heapq` is a min-heap).
- `high` holds the larger half as a min-heap.

Keep them balanced so the sizes differ by at most one, with `low` holding the extra element when
the total count is odd. Then:

- odd count → the median is `-low[0]` (the max of the smaller half);
- even count → the median is `(-low[0] + high[0]) / 2`.

To absorb `num`, do the same three mechanical steps every time, with no case analysis on the
value:

1. Push `num` into `low`.
2. Move `low`'s maximum into `high`. (This is what guarantees the ordering between the halves —
   whatever the largest of the smaller half now is, it goes up.)
3. If `high` is now larger than `low`, move `high`'s minimum back into `low`.

The reason to push blindly into `low` first, rather than comparing `num` against `low[0]` to pick
a side, is that it removes every branch: no empty-heap guard, no `if num <= low[0] else`, no
asymmetric rebalance logic. Four heap operations at most, always the same shape. Under interview
pressure, the version with no branches is the version you get right.

## Why This Works

Step 2 is doing the real work. After pushing `num` into `low`, the largest element of `low` is
`max(old low ∪ {num})`. Whatever that is, it is greater than or equal to every other element of
`low`, so moving it to `high` restores "everything in `low` ≤ everything in `high`" regardless of
where `num` landed. If `num` was large, `num` itself is the element that moves up; if `num` was
small, it displaces an old element upward and takes its place below. Both outcomes are correct
and the code does not need to know which happened.

Step 3 is pure bookkeeping. After steps 1 and 2 the sizes are `(L, H+1)` starting from `(L, H)`.
Since the invariant guaranteed `L == H` or `L == H + 1`, the result is either `(H, H+1)` — one
too many on the right, fixed by moving one back — or `(H+1, H+1)`, already balanced. Moving
`min(high)` back is always safe because that element is ≤ everything left in `high` and ≥
everything in `low`, so it becomes the new maximum of `low` without disturbing the ordering.

## Invariant

**After every completed `addNum`, with `n` elements absorbed so far:**

1. **Partition.** The multiset `low ∪ high` is exactly the multiset of all `n` numbers added.
   Every number is in exactly one heap; nothing is duplicated or dropped.
2. **Ordering.** Every element of `low` ≤ every element of `high`. Equivalently, since `low` is a
   max-heap stored negated and `high` is a min-heap: `-low[0] <= high[0]` whenever both are
   non-empty.
3. **Balance.** `len(low) == len(high)` when `n` is even, and `len(low) == len(high) + 1` when
   `n` is odd. In both cases `len(low) == ⌈n/2⌉`.

**What the invariant buys us.** Properties 1–3 together say that `low` contains precisely the
`⌈n/2⌉` smallest elements of the stream and `high` the `⌊n/2⌋` largest. Therefore:

- `-low[0]`, the maximum of `low`, is the element at sorted index `⌈n/2⌉ − 1`.
- `high[0]`, the minimum of `high`, is the element at sorted index `⌈n/2⌉`.

For odd `n = 2k + 1`: `len(low) = k + 1`, so `-low[0]` sits at sorted index `k` — the exact
middle. For even `n = 2k`: `-low[0]` is at index `k − 1` and `high[0]` at index `k` — exactly the
two elements the definition asks us to average. The invariant is not decoration; it *is* the
proof that the two peeks are the right numbers.

---

# 8. Step-by-Step Optimal Algorithm

**Constructor**

1. Create `self.low = []` — a max-heap of the smaller half, storing **negated** values.
2. Create `self.high = []` — a min-heap of the larger half, storing values as-is.

**`addNum(num)`**

3. `heapq.heappush(self.low, -num)` — negate on the way in, because `low` is a max-heap.
4. `moved = -heapq.heappop(self.low)` — pop the smallest *stored* value, which is the largest
   *real* value; negate it back to a real value.
5. `heapq.heappush(self.high, moved)` — the ordering between the halves is now restored.
6. If `len(self.high) > len(self.low)`:
   - `heapq.heappush(self.low, -heapq.heappop(self.high))` — take `high`'s minimum, negate it,
     and give it to `low`. Sizes are now equal-or-`low`-heavy again.

   Steps 4–5 are usually written as the single line
   `heapq.heappush(self.high, -heapq.heappop(self.low))`, and step 6's body likewise. Write them
   however you can read them under pressure; the negations are what matter.

**`findMedian()`**

7. If `len(self.low) > len(self.high)`: the count is odd and `low` holds the extra element, so
   return `float(-self.low[0])`.
8. Otherwise the count is even: return `(-self.low[0] + self.high[0]) / 2.0`. Use true division;
   `//` is wrong for odd sums and doubly wrong for negatives.
9. Never pop inside `findMedian`. Peeking is `low[0]` / `high[0]` — an index read, not a
   mutation. A `heappop` here would corrupt the structure for every later call.

---

# 9. Optimal Python Solution

```python
import heapq
from typing import List


class MedianFinder:
    def __init__(self):
        # low  = the smaller half, kept as a MAX-heap by storing negated values.
        # high = the larger half, kept as an ordinary MIN-heap.
        # Invariant: max(low) <= min(high), and
        #            len(low) == len(high)  or  len(low) == len(high) + 1.
        self.low: List[int] = []
        self.high: List[int] = []

    def addNum(self, num: int) -> None:
        # Push into low first, then hand low's largest over to high. Doing it in
        # this fixed order means we never have to compare num against anything.
        heapq.heappush(self.low, -num)
        heapq.heappush(self.high, -heapq.heappop(self.low))

        # That always leaves high one too big when the sizes were equal.
        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))

    def findMedian(self) -> float:
        if len(self.low) > len(self.high):
            return float(-self.low[0])         # odd count: low holds the middle
        return (-self.low[0] + self.high[0]) / 2.0
```

---

# 10. Optimal Complexity

## Time Complexity

Let `n` be the number of elements absorbed so far and `q` the total number of calls.

**`addNum`: O(log n).** The body executes a fixed, small number of heap operations — one
`heappush` and one `heappop` on `low`, one `heappush` on `high`, and in the rebalancing branch
one `heappop` on `high` and one `heappush` on `low`. That is **at most five heap operations, and
never more**, regardless of the input. Each `heappush` sifts a new leaf up toward the root and
each `heappop` sifts the replacement root down; a binary heap of `m` elements has height
`⌊log2 m⌋`, so each operation performs at most `log2 m` comparison-and-swap steps. With
`m <= n`, one `addNum` costs at most about `5 log2 n` steps → **O(log n)**, with a small
constant. Nothing here is amortized — it is a worst-case bound.

**`findMedian`: O(1).** Two length comparisons and one or two list index reads. No loop, no
allocation, no mutation.

**Whole workload:** `q` operations, each at most O(log n) with `n <= q`, gives **O(q log q)**.
For `q = 5 × 10^4` that is roughly `8 × 10^5` heap steps in C-implemented `heapq` — measured at
**0.049 s** for 50 000 add-then-query pairs.

Worth naming: `heapq.heappush`/`heappop` are implemented in C in CPython, so the constant factor
is far better than a hand-written Python heap. That is not an asymptotic argument, but it is why
this solution is comfortable rather than merely correct.

## Space Complexity

**O(n).** Every absorbed element is stored exactly once, in exactly one of the two lists —
property 1 of the invariant is literally the statement that there is no duplication. The two
Python lists together hold `n` integers. There is no recursion, so no stack cost, and
`findMedian` allocates nothing.

The negation trick costs nothing extra in space: we store `-num` instead of `num`, not both.

---

# 11. Why Is This Optimal?

`findMedian` at O(1) obviously cannot be improved — it does a constant number of reads.

For `addNum`, the honest claim is: **this is the standard interview-optimal solution among
comparison-based designs**, and there is a real lower-bound argument behind that qualifier.
Suppose some comparison-based structure supported `addNum` and extraction of order statistics in
`o(log n)` amortized time. Then you could sort `n` arbitrary values by inserting all of them and
then repeatedly reading and removing the current extreme/middle — `O(n)` operations in total,
each `o(log n)`, giving `o(n log n)` comparisons and contradicting the `Ω(n log n)`
comparison-sorting bound. So logarithmic per-insert is the right order of magnitude for anything
that only compares elements.

The qualifier matters, though, and this is exactly where the follow-ups live: **we are not
forced to be comparison-based.** Values are confined to `[-10^5, 10^5]`. A Fenwick tree indexed
by value gives `O(log U)` per add with `U = 2 × 10^5` (about 18 steps — comparable to
`log2 n ≈ 16` here, so no real win), and a plain array of 200 001 counters gives **O(1)** adds at
the cost of an `O(U)` or `O(√U)` query. Which of those is better depends entirely on the
add-to-query ratio. So: the two-heap solution is the right general answer, and it is optimal
among comparison-based structures, but it is not the unique optimum for every workload — and
saying that distinguishes a strong answer from a memorised one.

---

# 12. Correctness Reasoning

**The invariant holds initially.** Both heaps are empty: the partition is trivially the empty
multiset, the ordering condition is vacuous, and `0 == 0` satisfies balance for `n = 0`.

**`addNum` preserves the invariant.** Assume before the call `low` has `L` elements, `high` has
`H`, every element of `low` ≤ every element of `high`, and `L == H` or `L == H + 1`.

*Partition.* Step 3 adds one element; steps 4–5 move one element between the heaps; step 6 moves
one element back. Moves neither create nor destroy elements, so afterwards the union is the old
union plus `num`. ✔

*Ordering.* After step 3, `low` holds `old low ∪ {num}` and may violate the ordering (if `num`
exceeds something in `high`). Step 4 removes `x = max(old low ∪ {num})` and step 5 puts it in
`high`. Two cases:

- **`x == num`** (the new number was the largest of the lower half). Then the new `low` is exactly
  `old low`, whose elements are all ≤ everything in `old high` by hypothesis, and all ≤ `num = x`
  because `x` was the maximum. So every element of the new `low` ≤ every element of the new
  `high`. ✔
- **`x` came from `old low`.** Then `x <= min(old high)` by hypothesis, so inserting `x` into
  `high` keeps `high` above `low`. The new `low` is `(old low \ {x}) ∪ {num}`; its old members are
  fine by hypothesis, and `num` is there only because `num <= x`, and `x <= min(old high)`, so
  `num <= min(old high)` too. ✔

Step 6 moves `y = min(high)` back into `low`. Since `y ≤ everything remaining in high` and
`y ≥ everything in low` (it came from the upper half, which the previous paragraph established
sits above `low`), `y` becomes the new maximum of `low` and the ordering still holds. ✔

*Balance.* After steps 3–5 the sizes are `(L, H + 1)`.
 - If `L == H`, the sizes are `(H, H + 1)`, so `len(high) > len(low)` fires and step 6 makes them
   `(H + 1, H)` — i.e. `len(low) == len(high) + 1`, and the total `n = 2H + 1` is odd. ✔
 - If `L == H + 1`, the sizes are `(H + 1, H + 1)` — already equal, the branch does not fire, and
   the total `n = 2H + 2` is even. ✔

In both cases `len(low) == ⌈n/2⌉`. ✔

**`findMedian` returns the defined value.** By the invariant, `low` is the set of the `⌈n/2⌉`
smallest elements, so `-low[0]` is the element at sorted index `⌈n/2⌉ − 1` and `high[0]` is at
sorted index `⌈n/2⌉`. When `n` is odd, `len(low) > len(high)` and `⌈n/2⌉ − 1 = (n − 1)/2` is the
middle index — we return that element. When `n` is even, the two middle indices are `n/2 − 1` and
`n/2`, which are exactly `⌈n/2⌉ − 1` and `⌈n/2⌉` — we return their average with true division. ✔

**It terminates and never mutates on read.** `addNum` runs a fixed number of heap operations with
no loops of its own. `findMedian` only compares lengths and reads index 0, so repeated queries
between adds are guaranteed to return the same value — asserted directly in the verify script.

**Duplicates need no special handling.** Nothing in the argument assumed distinctness; `≤` is
used throughout rather than `<`, so equal values may sit on either side of the cut and the
positional reasoning still holds.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Exactly one element | `addNum(7)`, `findMedian()` | Returning `7` as an `int`, or averaging with an empty `high` and hitting `IndexError` | After one add the sizes are `(1, 0)`, so the odd branch fires and `high` is never indexed; `float(...)` forces the type |
| Even count, odd sum | `1, 2` → `1.5` | `// 2` integer division returns `1` | True division `/ 2.0` on the two peeks |
| Even count, both negative | `-3, -2` → `-2.5` | `//` floors toward −∞, giving `-3` — wrong in the *other* direction from a truncating language | Same true division; sign never enters the logic |
| Reverse-sorted stream | `10, 9, 8, …, 1` | A "compare `num` to `low[0]` and push to that side, never rebalance" design piles everything into one heap and reads the wrong element | Steps 1–3 run unconditionally; the size check fires whenever `high` overshoots, so the halves can never drift apart |
| All values identical | nine `4`s → `4.0` | Code that assumes strict `<` between the halves, or de-duplicates | The ordering condition is `≤`, so equal values may straddle the cut harmlessly |
| Many queries between adds | `add(5), add(15), add(1)`, then 50 `findMedian()` calls | Using `heappop` instead of `low[0]` to "peek", destroying the structure after the first query | `findMedian` only reads `low[0]`/`high[0]`; the heaps are provably byte-identical before and after |
| Value-range extremes | `-100000`, `100000` → `0.0` | Overflow in a fixed-width language when summing the two middles | Python ints are unbounded; in Java/C++ write `a + (b - a) / 2.0` |
| Median sits between duplicates | `2, 2, 2, 3, 3, 3` → `2.5` | Off-by-one in which heap holds the extra element | `low` is defined to hold the extra one, so `-low[0] = 2`, `high[0] = 3` |

---

# 14. Dry Run the Optimal Solution

Stream: `6, 10, 2, 6, 5, 1`, with `findMedian()` after every add. Heaps are shown as **real
values** (the stored form in `low` is negated); the boldfaced entries are the peeks.

| add | after step 1 (`low` gets `num`) | after step 2 (max of `low` → `high`) | rebalance? | `low` (max first) | `high` (min first) | sizes | median |
| --- | ------------------------------- | ------------------------------------ | ---------- | ----------------- | ------------------ | ----- | ------ |
| 6 | low `{6}`, high `{}` | low `{}`, high `{6}` | yes, 6 → low | **6** | — | (1,0) | `6.0` |
| 10 | low `{6,10}`, high `{}` | low `{6}`, high `{10}` | no | **6** | **10** | (1,1) | `(6+10)/2 = 8.0` |
| 2 | low `{2,6}`, high `{10}` | low `{2}`, high `{6,10}` | yes, 6 → low | 2, **6** | **10** | (2,1) | `6.0` |
| 6 | low `{2,6,6}`, high `{10}` | low `{2,6}`, high `{6,10}` | no | 2, **6** | **6**, 10 | (2,2) | `(6+6)/2 = 6.0` |
| 5 | low `{2,5,6}`, high `{6,10}` | low `{2,5}`, high `{6,6,10}` | yes, 6 → low | 2, 5, **6** | **6**, 10 | (3,2) | `6.0` |
| 1 | low `{1,2,5,6}`, high `{6,10}` | low `{1,2,5}`, high `{6,6,10}` | no | 1, 2, **5** | **6**, 6, 10 | (3,3) | `(5+6)/2 = 5.5` |

Check the last row against the definition: the sorted stream is `[1, 2, 5, 6, 6, 10]`, `n = 6`,
so the median is `(nums[2] + nums[3]) / 2 = (5 + 6) / 2 = 5.5`. ✔

Notice the third row: `2` arrives, is smaller than everything, and yet step 2 still shoves an
element up to `high` before step 3 pulls one back down. That round trip looks wasteful and is —
by one heap operation — but it is what lets the code have zero value-dependent branches.

---

# 15. How I Would Explain This While Coding

> "The naive design keeps a list and sorts on every query — O(n log n) per query, and since adds
> and queries interleave that's a full sort per element. The obvious first fix is `bisect.insort`
> so the list is always sorted; that makes the query O(1) but the insert still shifts elements,
> so it's O(n) per add. I've moved the linear cost, not removed it.
>
> The observation that removes it is that the query reads one or two elements. I don't need a
> total order — I need the boundary. So I'll split the numbers into a lower half and an upper
> half at the median. Then the median is the *max of the lower half* or the *min of the upper
> half*, or their average — and 'max' and 'min' are exactly what heaps give you in O(1).
>
> `low` is a max-heap, `high` is a min-heap. Python's `heapq` is min-only, so `low` stores
> negated values — negate going in, negate coming out.
>
> For `addNum`, rather than branching on which side the number belongs to, I always push into
> `low`, then move `low`'s maximum into `high`. That guarantees the ordering no matter where the
> number landed. That leaves `high` possibly one too big, so I move its minimum back. Three
> lines, no branches on the value, at most four heap operations.
>
> For `findMedian`, if `low` is bigger the count is odd and its max is the answer; otherwise
> average the two peeks — with true division, because `//` would give me `1` for the median of
> `[1, 2]` and `-3` for the median of `[-3, -2]`.
>
> So `addNum` is O(log n), `findMedian` is O(1), and space is O(n)."

---

# 16. How I Should Code It in an Interview

1. Write `__init__` first and **name the two heaps by what they hold**, not by their heap type:
   `self.low` / `self.high`. State the invariant in a comment before writing `addNum` — it is the
   thing you will refer back to when debugging.
2. Write the three lines of `addNum` in the fixed order: push to `low`, move `low`'s max to
   `high`, then rebalance if `high` overshot.
3. Write `findMedian` with the odd case first — `len(low) > len(high)` — so the even case is the
   fallthrough and you never index `high[0]` when `high` is empty.

**Order-of-operations traps that actually bite here:**

- **Rebalance *after* the transfer, never before.** If you check the sizes first and then push,
  the sizes you checked are stale by one. The sequence is: push, transfer, *then* compare.
- **Negate in all three places or none.** `heappush(low, -num)`, `-heappop(low)`, and `-low[0]`.
  Missing the negation on the peek is the single most common bug in this problem, and it is
  silent — you get a plausible-looking wrong number, not a crash. Sanity check while coding: after
  `addNum(5)` on an empty finder, `low` holds `[-5]` and `findMedian()` must be `5.0`.
- **Pick which heap carries the odd element and never waver.** Here it is `low`, which is why
  `findMedian` tests `len(low) > len(high)` and returns `-low[0]`. If you instead let `high`
  carry it, every line changes; mixing the two conventions half-way through is a guaranteed
  off-by-one.
- **Peek, do not pop, in `findMedian`.** `low[0]` reads the root; `heappop(low)` removes it. The
  bug only shows up on the *second* query, so it survives a casual test.
- **True division.** `/ 2.0`, or `/ 2` (Python 3 makes that a float anyway). Never `// 2`, never
  `int(...)`, and do not "simplify" the odd branch to `return -self.low[0]` without `float(...)`
  — LeetCode accepts the int, but stating the return type correctly is free.
- **Do not add a `try/except IndexError`** around the even branch to "handle the empty case." If
  `findMedian` is only called with `n >= 1`, the odd branch covers `n = 1` and `high` is only read
  when it is provably non-empty. Explain that instead of defending against it.

If you find yourself writing `if not self.low or num <= -self.low[0]: ... else: ...`, stop. That
version is correct too, but it needs an empty-heap guard *and* a two-sided rebalance, so it is
roughly twice the code and twice the places to slip.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
["MedianFinder","addNum","addNum","findMedian","addNum","findMedian"]
[[],[1],[2],[],[3],[]]
Expected: [null,null,null,1.5,null,2.0]
The official example. Catches integer division in the even branch (would print 1),
and catches a wrong odd-branch peek (would print 3.0 or 1.0 instead of 2.0).
```

```text
addNum(-3); addNum(-2); findMedian()
Expected: -2.5
Negative even-count median. Python's // floors toward -inf, so a "// 2" bug returns -3.0
here while returning 1.0 for [1,2] — this test catches the direction the positive test misses.
```

```text
addNum(10); addNum(9); addNum(8); ...; addNum(1); findMedian()
Expected: 5.5
A strictly decreasing stream. Catches a design that picks a side by comparing against low[0]
but forgets to rebalance: everything lands in one heap and the peek is the wrong element.
```

```text
addNum(5); addNum(15); addNum(1); findMedian() x 50
Expected: 5.0 every single time
Catches "peeking" with heappop. The first call looks right; the second is wrong.
```

```text
addNum(4) x 9; findMedian()
Expected: 4.0
All duplicates. Catches any design that stores distinct values in a set, and any strict-<
assumption between the two halves.
```

```text
50000 random adds in [-100000, 100000], each followed by findMedian(),
cross-checked against sorted(values) at the end.
Expected: matches the sorted-list oracle; runs in well under a second.
Catches the O(n)-per-op designs (insort/list+sort) blowing the time limit, and catches
slow drift in the invariant that small tests would not reveal.
```

---

# 18. Common Interview Mistakes

- **Dropping a negation.** Storing `-num` but returning `low[0]` instead of `-low[0]` gives the
  negated median with no error. This is the top bug here, by a distance.
- **`heappop` inside `findMedian`.** Queries must be pure reads. Popping "to look at" the root
  destroys the invariant and only fails on the second query.
- **`// 2` in the even branch.** Returns `1` for the median of `[1, 2]` and `-3` for `[-3, -2]`.
- **Branching on the value to pick a heap and then not rebalancing.** `if num <= -low[0]: push low
  else: push high` is a legitimate starting point, but without the size-repair step the halves
  drift and the peeks stop being the middle elements. It also needs an explicit empty-heap guard
  for the very first insert.
- **Checking sizes before the transfer instead of after.** The comparison must be made on the
  post-transfer sizes; comparing first means acting on stale counts.
- **Letting `low` and `high` swap roles mid-solution** — deciding `low` carries the odd element in
  `addNum` but writing `findMedian` as though `high` does. Say the convention out loud once and
  hold it.
- **Reaching for `sortedcontainers.SortedList` as the primary answer.** It is not in the standard
  library, and in a two-heap question the interviewer is asking about the heap reasoning. Mention
  it as an alternative; do not lead with it.
- **Claiming O(1) `addNum` because "heaps are O(1)".** Peeking is O(1); pushing and popping are
  O(log n). Be precise about which is which.
- **Not stating a baseline first.** For a HARD design problem, jumping straight to "two heaps"
  reads as recall. The `sort-per-query → insort → two heaps` chain is what demonstrates
  reasoning, and it takes about ninety seconds to say.
- **Forgetting the multiset.** Using a `set` or a `dict` of counts *without* tracking positions
  loses the ability to answer a positional query.

---

# 19. Pattern Recognition

## Main Pattern

**Two Heaps** — partition a multiset at the point of interest so that the element you need
becomes an *extreme* of one side, then keep each side in a heap and repair the boundary in
O(log n) per update.

## What clues should make me think of it?

- The query is for a **middle / k-th / percentile** element of a collection that **keeps
  changing**. A static collection would just be sorted once; the churn is what forces an
  incremental structure.
- The query touches **O(1) elements**, but the naive solution maintains an order over all `n`.
  Any time the query is far narrower than the structure you are maintaining, look for a cheaper
  structure.
- **Both** insert and query need to be fast, because they interleave. If only one mattered you
  would push all the cost to the other side.
- The words **"data stream"**, **"online"**, or **"at any point"** in the statement. They mean
  there is no offline phase.

## When should I NOT use this pattern?

- **When the collection is static.** Sort once and index, or use quickselect for a one-off k-th
  element in O(n) expected — two heaps would be strictly more work.
- **When you need arbitrary rank queries** ("the 17th smallest", "the 90th percentile", ranks that
  vary per query). Two heaps are pinned to one cut point; moving the cut is O(k log n). Use a
  Fenwick tree / order-statistic tree / `SortedList` instead.
- **When elements are removed by value**, not from the ends. Heaps have no O(log n) delete-by-value;
  you need lazy deletion with a "to remove" counter map, which is the real difficulty of
  *Sliding Window Median* (LC 480).
- **When the value domain is small and adds vastly outnumber queries.** A counting array gives
  O(1) adds — that is exactly what the official follow-ups are steering toward.

## Related pattern

**Heap / priority queue for "top k"** (problem 9, *Top K Frequent Elements*) is the same
primitive used differently: there you keep a *single* size-k heap so its root is the k-th best.
The step up here is recognising that a single heap cannot expose an interior element, and that
*splitting the data* converts an interior element into a boundary one. The general family is
"maintain the minimum structure your query can be answered from" — the same instinct that turns
re-sorting into a monotonic deque in *Sliding Window Maximum* (problem 38).

---

# 20. Interview Follow-Ups

**"What if all integers are in the range `[0, 100]`?" (official follow-up 1)**
Keep `counts = [0] * 101` and a running `total`. `addNum` is `counts[num] += 1; total += 1` —
**O(1)**. `findMedian` walks the 101 buckets accumulating a prefix sum until it passes position
`(total - 1) // 2`, and for even `total` continues to the second middle position — **O(101) =
O(1)** with a fixed constant, and O(1) space. This beats the heaps on both operations because the
bounded domain lets us index by value instead of comparing values. If even that walk is too slow,
put a Fenwick tree over the 101 counters and binary-search the prefix sums in O(log 101).

**"What if 99% of the integers are in `[0, 100]`?" (official follow-up 2)**
Hybrid. Keep the 101-bucket counter for the in-range values plus two ordered containers (or two
heaps) for the outliers: `below` for values `< 0` and `above` for values `> 100`, with their
counts. To find the median, compute the target rank `k` over the total count; if
`k < len(below)` the answer is inside `below`, if `k >= len(below) + in_range_total` it is inside
`above`, and otherwise it is found by the same 101-bucket prefix walk offset by `len(below)`.
Since only 1% of values fall outside, the outlier structures stay tiny and the common path is
still O(1). The key insight to state: **bound the expensive structure by the rare case, not the
common one.**

**"Now support `removeNum(num)`."**
Heaps cannot delete an arbitrary value in O(log n). The standard fix is **lazy deletion**: keep a
`Counter` of values pending removal, and before every peek, pop from the top of a heap while its
root is marked for deletion. Maintain *logical* sizes separately from `len(heap)` so the balance
logic still works. This is exactly the machinery *Sliding Window Median* (LC 480) needs, and it
is a big step up in fiddliness — worth saying so rather than pretending it is a small change.

**"Return the 90th percentile instead of the median."**
Same two-heap idea with the balance ratio changed from 1:1 to 9:1 — keep `len(low) = ⌈0.9n⌉`. It
works, but re-balancing after every add now moves more elements when the ratio target shifts, and
it does not generalise to *arbitrary* percentiles per query. For varying percentiles, switch to a
Fenwick tree over the value domain and binary-search the prefix sums.

**"What if the stream doesn't fit in memory?"**
Exact medians need the data. Switch to an approximate sketch: t-digest or the P² algorithm for
streaming quantiles, or reservoir sampling plus an exact median of the sample. State the accuracy
trade explicitly — the interviewer is testing whether you know that "exact" and "sublinear
memory" are incompatible here.

**"Multiple machines each hold part of the stream."**
Binary-search on the *value* rather than the position: broadcast a candidate value `v`, have each
machine report how many of its elements are `<= v`, sum the counts, and adjust. That is
`O(log(value range))` rounds of `O(1)` communication per machine, which is exactly the
distributed version of "count elements below a threshold".

---

# 21. Alternative Optimal Approach

**One sorted container instead of two heaps.**

```python
from bisect import insort
from typing import List


class MedianFinderSortedList:
    def __init__(self):
        self.ordered: List[int] = []

    def addNum(self, num: int) -> None:
        insort(self.ordered, num)

    def findMedian(self) -> float:
        n = len(self.ordered)
        if n % 2 == 1:
            return float(self.ordered[n // 2])
        return (self.ordered[n // 2 - 1] + self.ordered[n // 2]) / 2.0
```

- Time: `addNum` is O(log n) for the binary search plus **O(n)** for the element shift;
  `findMedian` is O(1).
- Space: O(n).

The honest reason this is worth knowing: the O(n) shift is a single C-level `memmove`, which on
`5 × 10^4` elements is fast enough in practice that this version **passes on LeetCode** — so if
you blank on the heap logic under pressure, write this, say plainly that it is O(n) per insert,
and move on. It is also six lines and essentially impossible to get wrong.

The reason it is not the answer to give: the asymptotics are strictly worse, and the interviewer
asking a HARD design question about a data stream is asking whether you can reason your way to
the two-heap structure. Leading with `insort` skips the entire content of the problem. (The same
applies more strongly to `sortedcontainers.SortedList`, which achieves genuine O(√n)-ish inserts
via a list-of-lists — but it is a third-party package, unavailable in most interview settings, and
using it means the interviewer learns nothing about your reasoning.)

**A third option worth naming: a Fenwick tree (BIT) over the value domain.** Index by
`num + 10^5` so the domain is `[0, 200000]`; `addNum` is a point update in `O(log U)` and
`findMedian` is a binary-search-on-prefix-sums in `O(log U)`. With `U = 2 × 10^5`, `log U ≈ 18` —
comparable to the heaps, and it additionally supports **arbitrary rank queries** and **deletions**,
which the heaps do not. The cost is `O(U)` memory regardless of how few elements you actually
store, and considerably more code. It is the right answer if the follow-ups push toward
percentiles or removals.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Two heaps — max-heap of the lower half, min-heap of the upper half
**Brute Force:** Keep a list, `sorted()` it on every `findMedian`
**Brute Time:** O(1) add, O(n log n) query → O(q² log q) for an interleaved workload
**Bottleneck:** Re-deriving a total order that changed by one element, to read one or two
elements out of it
**Key Insight:** Cut the multiset at the median and the median stops being interior — it is
`max(low)` or `min(high)`, and heaps hand you extremes in O(1)
**Optimal Algorithm:** `addNum`: push into `low`, move `low`'s max into `high`, move `high`'s min
back if `high` is larger. `findMedian`: `-low[0]` if `low` is bigger, else the average of the two
peeks
**Optimal Time:** O(log n) per `addNum` (≤ 5 heap ops), O(1) per `findMedian`
**Optimal Space:** O(n) — every element stored exactly once across the two heaps
**Invariant:** `max(low) <= min(high)`, and `len(low) == ⌈n/2⌉` — so `low` is exactly the
`⌈n/2⌉` smallest elements
**Main Edge Case:** `[-3, -2]` → `-2.5` — `//` floors toward −∞ and returns `-3`
**Main Coding Trap:** Negate in all three places (`push`, `pop`, and the `low[0]` **peek**), and
peek rather than pop inside `findMedian`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`
modules, no notebooks. Searching by problem title, by the LeetCode slug
(`find-median-from-data-stream`), by the class name `MedianFinder` and by the normalised
filename turned up no implementation to audit.

If a solution appears here later, four things decide whether it is correct rather than merely
plausible: (a) does `findMedian` **peek** (`low[0]`) rather than `heappop`, so repeated queries
between adds are stable; (b) is the negation applied consistently on push, pop **and** peek;
(c) does the even branch use true division rather than `//`, which silently returns the wrong
value for `[1, 2]` and the wrong-signed value for `[-3, -2]`; and (d) does `addNum` rebalance
*after* transferring, so the size comparison is made on current counts. A fifth, cheaper check:
run the class against a `sorted()` oracle on a few hundred random interleaved operation
sequences — every one of those four bugs shows up within a handful of operations.
