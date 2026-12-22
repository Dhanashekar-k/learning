# Range Sum Query - Immutable

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/range-sum-query-immutable
**Topics:** Array, Design, Prefix Sum
**Main Pattern:** Prefix sums (precompute once, answer each query in O(1) by subtraction)
**CSV Position:** 166
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

This is a **design** problem, not a single-function problem. We implement a small class with
two operations:

- `NumArray(nums)` — construct from a fixed integer array.
- `sumRange(left, right)` — return `nums[left] + nums[left+1] + … + nums[right]`, with **both
  endpoints inclusive**.

That changes what "efficient" means. Nobody is grading one call. What is graded is the **total
cost of the whole session**: one construction plus up to `10^4` queries. So the real question
is how much work to do up front versus how much to leave for each query — and the answer
depends on the query count, which the problem helpfully tells us.

The wording detail that licenses everything: the word **Immutable** in the title, and the
absence of any `update` method in the class. The array is fixed at construction and never
changes. Every number we compute in the constructor stays valid forever, so precomputation
is a pure win with no invalidation logic. (Compare LeetCode 307, *Range Sum Query - Mutable*,
which adds `update` and, in doing so, destroys this entire approach — see section 20.)

Constraints:

- `1 <= nums.length <= 10^4` — never empty, so no degenerate-array handling in the constructor.
- `-10^5 <= nums[i] <= 10^5` — **negatives are allowed**, which matters more than it looks:
  the running totals are not monotonic, so nothing can be binary-searched and no
  two-pointer/sliding-window reasoning applies.
- `0 <= left <= right < nums.length` — all queries are valid and non-empty. No bounds checking,
  no empty ranges, and `left` is never greater than `right`.
- **At most `10^4` calls will be made to `sumRange`.** The problem states the query budget
  explicitly. Whenever a design problem tells you how many calls to expect, it is telling you
  that per-call cost is the thing being measured.

What makes it hard: essentially nothing algorithmically — the difficulty is entirely (a)
recognising that the build/query trade is the actual question, and (b) getting the inclusive
index arithmetic right. The `+1` in the query formula is where nearly every wrong submission
comes from.

---

# 2. What Should I Say First in an Interview?

For a design problem, the first thing out of your mouth should be the **cost model**, not the
algorithm:

1. Restate the two operations and confirm that both endpoints are inclusive.
2. Say explicitly that the interesting quantity is total cost across `n` and `q`, and give the
   naive design's total in those terms.
3. Point at the word "immutable" and say what it buys you.
4. Then propose prefix sums, and immediately say where the `+1` goes and why.

Something you could actually say:

> "Two operations — build from a fixed array, then answer inclusive range sums. Since it's a
> class, I should think about the total cost, not one call. The obvious design stores the array
> and loops per query: free to build, O(n) per query. With `n` and `q` both up to 10⁴ that's
> 10⁸ additions in the worst case, which is far too slow in Python.
>
> The thing I want to exploit is the word 'immutable' — there's no `update` method, so anything
> I compute in the constructor is valid for the rest of the object's life. So I'll pay O(n) once
> to build prefix sums, and then every query is a single subtraction.
>
> The definition I'll use is `prefix[k] = sum of the first k elements`, so `prefix[0] = 0` and
> the array has `n + 1` entries. Then `sumRange(left, right)` is `prefix[right + 1] -
> prefix[left]`. The extra zero slot at the front is what makes `left = 0` work without a
> special case, and `right + 1` is because the right end is inclusive. Total cost O(n + q)
> instead of O(n·q)."

---

# 3. Clarifying Questions

- Is `sumRange` inclusive of both endpoints? (Confirm before writing the formula — this is the
  one thing that changes the code, and it costs one sentence to check.)
- Roughly how many queries per instance? (Here we are told: up to 10⁴. If the answer were
  "one", precomputation would be pointless.)
- Will there ever be an `update`? Should I design for it now? (The honest answer is: build the
  simple thing for the stated problem, and know what you would switch to. Designing a segment
  tree for an immutable array is over-engineering.)
- Can I keep a copy of the array, or is memory tight? (Determines whether you can afford an
  `n + 1` array or should accumulate in place.)
- Should the object see later mutations of the caller's list, or take a snapshot at
  construction? (Rarely asked, but the two designs genuinely differ — see section 13.)

Do **not** ask whether `left <= right`, whether indices are in bounds, or whether the array can
be empty. All three are pinned down by the constraints.

**Which constraints decide the algorithm:** `n ≤ 10^4` and `q ≤ 10^4` multiply to `10^8`, which
is the naive design's worst-case total work — measured at roughly **8.4 seconds** in CPython,
so it is not a marginal call. The same two numbers *add* to `2 × 10^4` under prefix sums. And
`n ≤ 10^4` is what rules out the opposite extreme of precomputing every answer: an `n × n`
table is `10^8` entries, which at 8 bytes per Python list slot is about **800 MB** before you
count the integer objects — a memory-limit failure, not a time one. Two constraints, two
designs eliminated, one left.

---

# 4. What Should I Notice?

### "Immutable" in the title, and no `update` method in the class

This is the licensing fact for the whole solution. Precomputed data derived from `nums` can
never go stale, so the constructor can do arbitrary work and the queries can be pure lookups.
Take the word out of the title and add `update(index, val)`, and the prefix array becomes a
liability: changing `nums[k]` invalidates `prefix[k+1 … n]`, costing O(n) to repair per update.
Whenever a design problem stresses immutability, it is telling you to move work into the
constructor.

### "At most 10⁴ calls will be made to `sumRange`"

Design problems that quote a call budget are asking you to reason about **amortised** cost.
The number is there so you can compute `q × (per-query cost)` and compare designs. Notice also
that it is the *same order* as `n`: with `q ≈ n`, the build cost O(n) is amortised down to O(1)
per query, so the prefix array is effectively free.

### Both endpoints inclusive

`sumRange(2, 5)` includes `nums[5]`. Prefix sums are naturally **half-open** (`prefix[k]` is
the sum of `nums[0 … k-1]`, excluding index `k`), so converting between the two conventions is
exactly where the `+1` comes from. Being conscious that you are translating inclusive→half-open
is what turns the formula from something you memorise into something you can re-derive at the
whiteboard.

### `nums[i]` can be negative

Two consequences that kill otherwise-plausible ideas. First, the prefix array is **not sorted**
— for `nums = [-1, -2, -3]` it is `[0, -1, -3, -6]`, strictly decreasing — so you cannot binary
search it, and any "find the range summing to X" instinct from sliding-window problems does not
transfer. Second, a range sum of zero does not mean an empty range: `[5, -5]` sums to 0.

### `left <= right < nums.length`, and `nums.length >= 1`

Every query is valid and non-empty, and the array is never empty. So no defensive branches are
needed — and adding them is a (small) negative signal, because it suggests you did not read the
constraints.

### The answers to the `n²` possible queries are not independent

There are `n(n+1)/2 ≈ 5 × 10^7` distinct `(left, right)` pairs, but they are all determined by
just `n + 1` numbers, because `sum(left … right) = sum(0 … right) − sum(0 … left−1)`. Noticing
that the answer space has far lower "rank" than its size is the actual insight of the problem,
and it is the same insight that powers prefix products, prefix XORs, and 2D prefix sums.

---

# 5. Brute-Force Approach

There is no slower *algorithm* here to speak of — summing a range takes as long as it takes.
What there is instead is a naive **design**, so per the usual convention for design problems
that is the baseline: **store a reference to the array and add the elements up on every call.**

## Intuition

Do nothing at construction time. When a query arrives, walk from `left` to `right` and
accumulate. It is obviously correct — it is a direct transcription of the definition — and it
is the right thing to write first, because it gives you a reference implementation to
differential-test the fast one against.

## Algorithm

1. In the constructor, keep the array: `self.nums = nums`.
2. In `sumRange(left, right)`, set `total = 0`, loop `i` from `left` to `right` **inclusive**
   (`range(left, right + 1)`), adding `self.nums[i]` each time.
3. Return `total`.

Note that the `+ 1` in `range(left, right + 1)` is the *same* inclusive/half-open translation
that will reappear in the optimal formula. Getting it right here is good practice for getting
it right there.

## Python Code

```python
from typing import List


class NumArray:
    def __init__(self, nums: List[int]):
        # Nothing is precomputed, so construction is trivially cheap.
        self.nums = nums

    def sumRange(self, left: int, right: int) -> int:
        total = 0
        for i in range(left, right + 1):
            total += self.nums[i]
        return total
```

## Time Complexity

- **Constructor: O(1).** It binds a reference; it does not copy or scan.
- **`sumRange`: O(right − left + 1)**, which is **O(n)** in the worst case (`left = 0`,
  `right = n − 1`).
- **Total for a session: O(n · q)** — or precisely, the sum of the query lengths.

At the stated maxima that is `10^4 × 10^4 = 10^8` additions inside a Python loop. Measured:
about **8.4 seconds**. For comparison, the prefix design does `2 × 10^4` operations for the
same session.

## Space Complexity

**O(1)** auxiliary. It stores one reference. Worth noting that this is a *reference*, not a
copy — so if the caller mutates the list afterwards, this object's answers change with it.
That is arguably a bug for a class whose name says "immutable", and it is one more small reason
the prefix design is better: it takes a snapshot.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is overlapping ranges. Ask for `sumRange(0, 9999)` twice and the second call
redoes all ten thousand additions the first call already did. Worse, `sumRange(0, 5000)` and
`sumRange(0, 9999)` share five thousand additions, and nothing carries between them. Across a
session, the same prefixes of the array are re-summed over and over, and the object learns
nothing from having been asked before — despite the array being frozen and every one of those
sums being a permanent fact.

That last clause is the tell. When repeated work computes something that **cannot change**, the
fix is always to compute it once.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Every query recomputes a sum over a range that overlaps ranges seen before, on data that never
changes. Concretely, `sumRange(0, r)` for various `r` re-adds the same leading elements every
time. And since `sum(left … right)` is really `sum(0 … right) − sum(0 … left−1)`, *every* query
is secretly built out of two prefix sums — the naive loop just rebuilds both of them from
scratch, from index `left` upward, on every call.

## What information do I wish I had?

> "I wish I could ask, for any index `k`, *what is the total of everything before position `k`?*
> — and get the answer in O(1)."

That single wish is enough, because with a table of prefix totals every range sum is one
subtraction. It is worth pausing on **why one number per index suffices** to answer `n²`
different questions: the query answers are not independent facts. Fix the family
`P[k] = nums[0] + … + nums[k−1]` and every possible answer is a difference of two members of
that family. There are `n + 1` members, `≈ n²/2` questions, and the questions are all
determined by the members. That compression is the entire problem.

To make the design trade concrete, here is the **opposite extreme** — precompute literally
every answer:

```python
from typing import List


class NumArray:
    def __init__(self, nums: List[int]):
        n = len(nums)
        # answer[left][right] = sum of nums[left..right]
        self.answer = [[0] * n for _ in range(n)]
        for left in range(n):
            running = 0
            for right in range(left, n):
                running += nums[right]
                self.answer[left][right] = running

    def sumRange(self, left: int, right: int) -> int:
        return self.answer[left][right]
```

It is correct, and its query time is O(1) — but it costs **O(n²) time and O(n²) space**: at
`n = 10^4` that is `10^8` table slots, roughly **800 MB** just for the Python list pointers,
before the integer objects. It fails on memory. But it is genuinely useful to write down,
because putting it next to the naive design shows the trade as a curve rather than a binary
choice:

| Design | Build time | Build space | Per query | Session total (n = q = 10⁴) |
| ------ | ---------- | ----------- | --------- | --------------------------- |
| Store the array, sum per query | O(1) | O(1) | O(n) | ~10⁸ ops, ≈ 8.4 s |
| Precompute every `(left, right)` | O(n²) | O(n²) | O(1) | ~10⁸ ops **and 800 MB** |
| **Prefix sums** | **O(n)** | **O(n)** | **O(1)** | **~2 × 10⁴ ops** |

The prefix design is not a compromise between the other two — it **dominates** the table
version on both axes and dominates the naive version on total time. That is unusual and worth
saying out loud: normally precomputation is a space-for-time trade, but here the redundancy in
the `n²` table is so extreme that removing it costs nothing.

## What data structure or technique provides that?

A plain **array of running totals**, built with a single pass:

> `prefix[0] = 0`, and `prefix[k] = prefix[k − 1] + nums[k − 1]` for `k = 1 … n`.

Read the definition in words: **`prefix[k]` is the sum of the first `k` elements.** Not "the
sum up to index `k`" — the *first `k` elements*, which excludes index `k` itself. Holding that
sentence in your head is what lets you re-derive the query formula instead of memorising it:

- The sum of the first `right + 1` elements is `nums[0 … right]` → that is `prefix[right + 1]`.
- The sum of the first `left` elements is `nums[0 … left − 1]` → that is `prefix[left]`.
- Subtract: `nums[left … right]`.

The array needs `n + 1` slots, and the extra one is at the **front**. `prefix[0] = 0` is the
sum of zero elements, and it exists so that a query starting at `left = 0` subtracts a real
stored value instead of needing an `if`. Sentinels like this are the standard way to remove a
boundary case from a formula, and this is a textbook example.

Why this and not a hash map, a segment tree, or a Fenwick tree? A hash map buys nothing —
the keys would be dense integers `0 … n`, which is what an array already is, only faster. A
segment tree or Fenwick tree gives O(log n) queries and O(log n) updates; here we never update,
so we would be paying a log factor for flexibility we were explicitly told we do not need. Use
the weakest structure that answers the question.

## What complexity does that remove?

It removes the per-query loop. Each query becomes two array index operations and one
subtraction — genuinely constant, independent of the range length. The session total goes from

> `O(n · q)` = 10⁸ operations   →   `O(n + q)` = 2 × 10⁴ operations,

a factor of about **5000** on the stated constraints. Space goes from O(1) to O(n), which is
the same order as the input we were handed anyway, so in practice it doubles memory rather than
changing its class. And unlike most precomputation, there is no break-even point to worry
about: with `q = 1` the prefix design costs O(n + 1) and the naive design costs O(n), the same
order — so the prefix array is **never asymptotically worse**, and is strictly better from the
second query onward.

---

# 7. Optimal Approach

## Core Idea

In the constructor, build an array of running totals with one left-to-right pass. In
`sumRange`, return the difference of the two running totals that bracket the requested range.

## Why This Works

The sums telescope. Writing `P[k]` for `prefix[k]`:

```
P[right + 1] = nums[0] + nums[1] + … + nums[left - 1] + nums[left] + … + nums[right]
P[left]      = nums[0] + nums[1] + … + nums[left - 1]
```

Every term of `P[left]` appears in `P[right + 1]`, so the subtraction cancels the shared head
exactly and leaves `nums[left] + … + nums[right]`. This works for negative values, zeros and
duplicates without a special thought, because it is ordinary integer arithmetic — subtraction
is the exact inverse of addition regardless of sign. (This is precisely the property that
range-*minimum* queries lack, which is why they need a completely different structure; see
section 19.)

## Invariant

**After the constructor finishes, `prefix` has exactly `len(nums) + 1` entries and, for every
`k` in `0 … n`, `prefix[k]` equals the sum of the first `k` elements of `nums` — with
`prefix[0] = 0` denoting the sum of no elements.**

Three consequences, each of which is a bug if you get it wrong:

- **The array is longer than the input by one.** `prefix[n]` is the total of the whole array
  and must exist, because `sumRange(left, n − 1)` reads `prefix[n]`. Sizing the array at `n`
  is an `IndexError` on the most obvious query anyone will try.
- **The extra slot goes at the front, holding 0.** That is what makes `left = 0` subtract
  `prefix[0] = 0` rather than needing a branch.
- **The invariant is established once and never touched again.** `sumRange` performs no writes,
  so queries cannot interfere with one another or with themselves, and the object is safe to
  call any number of times in any order (and is trivially thread-safe for reads).

---

# 8. Step-by-Step Optimal Algorithm

**Constructor `NumArray(nums)`:**

1. Allocate `prefix` with `len(nums) + 1` entries, all zero.
2. For each index `i` and value `v` in `nums` (left to right):
3. &nbsp;&nbsp;Set `prefix[i + 1] = prefix[i] + v`.
4. Store `prefix` on the instance. Do not store `nums` — it is no longer needed, and not
   storing it makes it obvious that later mutation of the caller's list cannot affect us.

**Query `sumRange(left, right)`:**

5. Return `prefix[right + 1] - prefix[left]`.

Two sanity checks to run in your head before you accept the formula, both of which take five
seconds and catch every off-by-one:

- **Whole array:** `sumRange(0, n − 1)` should be the grand total. The formula gives
  `prefix[n] − prefix[0] = total − 0`. Correct, and it confirms both the array size and the
  sentinel.
- **Single element:** `sumRange(i, i)` should be `nums[i]`. The formula gives
  `prefix[i + 1] − prefix[i]`, which is `nums[i]` straight from the recurrence. Correct, and it
  confirms the `+1` is on the right endpoint and not the left.

If either check fails, you have written one of the two wrong forms in section 16.

---

# 9. Optimal Python Solution

```python
from typing import List


class NumArray:
    def __init__(self, nums: List[int]):
        # prefix[k] = nums[0] + nums[1] + ... + nums[k - 1]
        # prefix[0] = 0 is the empty-prefix sentinel: it is what lets the query
        # formula work with no special case for left == 0.
        self.prefix = [0] * (len(nums) + 1)
        for i, value in enumerate(nums):
            self.prefix[i + 1] = self.prefix[i] + value

    def sumRange(self, left: int, right: int) -> int:
        # sum(nums[left..right]) = sum(nums[0..right]) - sum(nums[0..left - 1])
        return self.prefix[right + 1] - self.prefix[left]
```

---

# 10. Optimal Complexity

## Time Complexity

- **Constructor: O(n).** One pass over `nums`, one addition and one store per element. The
  allocation `[0] * (n + 1)` is also O(n). No nested loop, no sorting, nothing amortised —
  this is a strict Θ(n).
- **`sumRange`: O(1) worst case.** Two list index operations (constant time — a Python list is
  a contiguous array of pointers, not a linked structure) and one subtraction. Independent of
  `right − left`, which is the whole point.
- **Session total: O(n + q).** At the stated maxima, `10^4 + 10^4 = 2 × 10^4` operations,
  against `10^8` for the naive design.
- **Amortised per query: O(n/q + 1)**, which is O(1) whenever `q` is Ω(n) — and the problem
  gives `q` and `n` the same bound, so that is the intended regime.

## Space Complexity

**O(n)** — one integer array with `n + 1` entries. That is the same order as the input itself,
so the object roughly doubles the memory footprint of the data rather than adding a new order
of growth.

If memory is genuinely tight, the extra array can be eliminated: accumulate in place over the
caller's list (`nums[i] += nums[i-1]`) and use the `left == 0` special case from section 21.
That is O(1) *extra* space, at the cost of a branch in the hot path and of destroying the
caller's array — a trade rarely worth making, but a good answer to "can you use less memory?".

Sum magnitudes: with `n = 10^4` and `|nums[i]| ≤ 10^5`, every `prefix[k]` is at most `10^9` in
magnitude. That fits in a signed 32-bit integer (max `2 147 483 647`) with about a 2× margin —
tight enough that in Java or C++ this is worth checking, and a slightly larger `n` would force
`long`. Python integers are arbitrary precision, so there is nothing to do here, but saying it
out loud shows you checked.

---

# 11. Why Is This Optimal?

**Total time is Ω(n + q), and we achieve O(n + q).** Any correct implementation must read every
element of `nums` at least once: if it skipped `nums[k]`, an adversary could change that element
and the answer to `sumRange(k, k)` would change without the implementation being able to notice.
That gives Ω(n). And each of the `q` queries must at minimum produce an answer, giving Ω(q). So
Ω(n + q) is a genuine lower bound on any algorithm, and our O(n) build plus O(1) queries meets
it. There is no asymptotic room left.

**Query time is Ω(1) trivially, and O(1) is achieved.** You cannot beat one subtraction.

**Space: O(n) is essentially forced, though the argument is softer.** To answer arbitrary range
queries in O(1) the object must effectively be able to reproduce every prefix sum, and there
are far more distinct prefix-sum vectors than a sub-linear structure could encode — so O(1)
*stored* space with O(1) queries is not achievable. I would present that as intuition rather
than a theorem in an interview. What is concrete: O(n) here is the same size as the input, and
the in-place variant reduces the *extra* space to O(1), so there is very little on the table.

The one honest caveat: this is optimal **for the immutable version**. It is not the best design
if updates are added, where it degrades to O(n) per update and a Fenwick tree's
O(log n)/O(log n) becomes the right answer (section 20). Optimality here is a statement about
this operation mix, not about range queries in general.

---

# 12. Correctness Reasoning

**The constructor establishes the invariant.** Induction on `k`. For `k = 0`, `prefix[0] = 0`,
which is the sum of the first zero elements. Assume `prefix[i]` is the sum of the first `i`
elements. The loop body sets `prefix[i + 1] = prefix[i] + nums[i]`, which is the sum of the
first `i` elements plus the element at index `i` — that is the sum of the first `i + 1`
elements. Since the loop runs for every `i` from `0` to `n − 1`, every entry `prefix[0 … n]` is
correct when the loop exits.

**Every query index is in range.** The constraints give `0 <= left <= right < n`. Therefore
`left` lies in `[0, n − 1] ⊂ [0, n]`, so `prefix[left]` is valid; and `right + 1` lies in
`[1, n]`, so `prefix[right + 1]` is valid. Both accesses are within the `n + 1` allocated
entries, with no branch required. This is exactly what the extra slot buys.

**The returned value is the requested sum.** By the invariant,
`prefix[right + 1] = Σ_{i=0}^{right} nums[i]` and `prefix[left] = Σ_{i=0}^{left−1} nums[i]`.
Since `left ≤ right`, we have `left ≤ right + 1`, so the second sum is a prefix of the first and
subtracting cancels the terms `i = 0 … left − 1` exactly, leaving `Σ_{i=left}^{right} nums[i]`.
The case `left = right` is included: the difference is a single term. No overflow can occur in
Python, and the arithmetic is exact for integers regardless of sign.

**Queries cannot corrupt state.** `sumRange` performs no assignment to `self`, so the invariant
established at construction holds for the object's entire lifetime, and repeated identical
queries necessarily return identical results.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single-element array | `nums = [42]`, `sumRange(0, 0)` | Sizing `prefix` at `n` instead of `n + 1` → `IndexError` reading `prefix[1]` | `prefix = [0, 42]`; returns `42 − 0` |
| `left == 0` | `sumRange(0, 2)` on `[-2, 0, 3, …]` | Using an `n`-slot prefix and writing `prefix[left − 1]`; in Python `prefix[-1]` **silently** reads the last element, so you get a plausible wrong answer with no crash | `prefix[0] = 0` is a real stored value; no branch, no negative index |
| `right == n − 1` | `sumRange(0, 5)` on a length-6 array | `prefix` of length `n` → `IndexError` on `prefix[n]` | The array has `n + 1` slots; `prefix[6]` is the grand total |
| `left == right` | `sumRange(3, 3)` → `nums[3]` | Writing `prefix[right] − prefix[left]`, which returns 0 for every single-element query | `prefix[4] − prefix[3] = nums[3]` straight from the recurrence |
| Negative values and cancellation | `[5, −5, 5, −5]`, `sumRange(1, 2)` → `0` | Assuming the prefix array increases, or treating a zero sum as "empty range" | Subtraction is sign-agnostic; `prefix = [0, 5, 0, 5, 0]` is non-monotonic and that is fine |
| Maximum magnitudes | `10^4` copies of `10^5` → `10^9` | 32-bit overflow in Java/C++ (fits, but with only a 2× margin) | Python integers are unbounded; the bound is worth stating in a typed language |
| Maximum query load | `10^4` full-range queries | The naive design does `10^8` additions ≈ 8.4 s | Every query is two reads and a subtraction, regardless of range length |
| Caller mutates the source list afterwards | `src = [1,2,3]; obj = NumArray(src); src[0] = 100` | The naive design keeps a **reference**, so its answers silently change to `105` | The constructor reads `nums` once into a new array; the snapshot is frozen at construction, still `6` |

---

# 14. Dry Run the Optimal Solution

`nums = [-2, 0, 3, -5, 2, -1]` — the official example.

**Build** (`prefix` has `6 + 1 = 7` entries):

| `i` | `nums[i]` | `prefix[i]` | `prefix[i + 1] = prefix[i] + nums[i]` |
| --- | --------: | ----------: | ------------------------------------: |
| — | — | `prefix[0] = 0` | (sentinel: the sum of no elements) |
| 0 | −2 | 0 | `prefix[1] = −2` |
| 1 | 0 | −2 | `prefix[2] = −2` |
| 2 | 3 | −2 | `prefix[3] = 1` |
| 3 | −5 | 1 | `prefix[4] = −4` |
| 4 | 2 | −4 | `prefix[5] = −2` |
| 5 | −1 | −2 | `prefix[6] = −3` |

Final: `prefix = [0, −2, −2, 1, −4, −2, −3]`. Note it goes down as well as up — the negatives
make it non-monotonic, which is why nothing here can be binary searched.

**Queries:**

| call | `prefix[right + 1]` | `prefix[left]` | difference | expected |
| ---- | ------------------: | -------------: | ---------: | -------: |
| `sumRange(0, 2)` | `prefix[3] = 1` | `prefix[0] = 0` | **1** | 1 |
| `sumRange(2, 5)` | `prefix[6] = −3` | `prefix[2] = −2` | **−1** | −1 |
| `sumRange(0, 5)` | `prefix[6] = −3` | `prefix[0] = 0` | **−3** | −3 |

And the two wrong formulas on the same data, so the failure mode is concrete:

| wrong formula | `sumRange(0, 2)` gives | why | what it drops |
| ------------- | ---------------------: | --- | ------------- |
| `prefix[right] − prefix[left]` | `prefix[2] − prefix[0] = −2` | sums `nums[0 … right−1]` | `nums[right]`, i.e. the `3` |
| `prefix[right+1] − prefix[left+1]` | `prefix[3] − prefix[1] = 3` | sums `nums[left+1 … right]` | `nums[left]`, i.e. the `−2` |

Both return a number, neither raises, and both are wrong on almost every input — which is why
the two sanity checks in section 8 are worth running before you submit.

---

# 15. How I Would Explain This While Coding

> "This is a design problem, so the thing I care about is the total cost across the constructor
> and all the queries, not one call. The naive design stores the array and loops per query —
> free to build, O(n) per query, so O(n·q) overall, and with both at 10⁴ that's 10⁸ additions.
> Too slow.
>
> The key word is 'immutable': there's no update method, so anything I compute up front stays
> true forever. And the queries aren't independent — the sum from `left` to `right` is the total
> up to `right` minus the total up to just before `left`. So if I know every prefix total, every
> query is one subtraction.
>
> I'll define `prefix[k]` as the sum of the **first k** elements, so `prefix[0]` is 0 and the
> array has `n + 1` entries. That leading zero isn't decoration — it's what makes a query
> starting at index 0 work without a special case, because it subtracts a real stored zero.
>
> Then `sumRange(left, right)` is `prefix[right + 1] - prefix[left]`. The `+1` on the right is
> because the range is inclusive and my prefix definition is half-open. Two checks I always run:
> the whole array should be `prefix[n] - prefix[0]`, and a single element `sumRange(i, i)` should
> be `prefix[i+1] - prefix[i]`, which is `nums[i]` by construction. Both work, so the indices
> are right.
>
> O(n) to build, O(1) per query, O(n) space — and notice it's never worse than the naive version
> even for a single query, so there's no break-even to argue about."

---

# 16. How I Should Code It in an Interview

1. **Write the definition as a comment before you write the loop:**
   `# prefix[k] = sum of the first k elements`. Every index decision below follows from that
   sentence, and having it on the board means you can re-derive the formula if you blank.
2. Allocate `[0] * (len(nums) + 1)`. Say "`n + 1`, because I need a slot for the empty prefix
   at the front and a slot for the whole-array total at the back" — that sentence justifies both
   ends at once.
3. Build with `for i, value in enumerate(nums): self.prefix[i + 1] = self.prefix[i] + value`.
   Writing to `i + 1` and reading from `i` keeps the recurrence visibly aligned with the
   definition. (The alternative, `for i in range(1, n+1): prefix[i] = prefix[i-1] + nums[i-1]`,
   is equally correct and has two `−1`s to get right instead of one `+1`.)
4. Do **not** also store `nums`. You will not need it, and not storing it makes the snapshot
   semantics obvious.
5. Write the query as a single `return`, with the derivation as a comment:
   `# sum(nums[left..right]) = sum(nums[0..right]) - sum(nums[0..left-1])`.
6. Immediately verify with the two checks from section 8 out loud, using the interviewer's own
   example if they gave one.

Order-of-operations and indexing traps to state explicitly:

> **The `+1` goes on `right`, not on `left`.** `prefix[right + 1] - prefix[left]` is correct.
> `prefix[right + 1] - prefix[left + 1]` drops `nums[left]`, and `prefix[right] - prefix[left]`
> drops `nums[right]`. Neither raises an exception; both quietly return a wrong number. The
> single-element check `sumRange(i, i)` catches both instantly.

> **Size the array `n + 1`, not `n`.** With `n` slots, the very first query anybody writes —
> the whole array — is an `IndexError`. If you find yourself writing `min(right + 1, n)` you
> have papered over the real bug.

> **Never write `prefix[left - 1]` on the `n + 1`-slot design.** It is the formula from the
> *other* design (section 21), and mixing the two is the most common way to get this wrong. In
> Python, `prefix[-1]` at `left = 0` does not raise — it reads the **last** element, i.e. the
> total of the whole array — so you get a confidently wrong answer with no stack trace.

> **Build in the constructor, not lazily on the first query**, unless asked. It is simpler, and
> the constructor is where the problem's cost model expects the work.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
NumArray([-2, 0, 3, -5, 2, -1])
sumRange(0, 2) -> 1 ; sumRange(2, 5) -> -1 ; sumRange(0, 5) -> -3
The official sequence. Covers left == 0, right == n-1, and an interior range in
one go, and the negative values catch any abs()/monotonicity assumption.
```

```text
NumArray([42]) ; sumRange(0, 0) -> 42
Minimum array size. Catches sizing prefix at n instead of n + 1 (IndexError on
prefix[1]) and catches an empty-array guard that was never needed.
```

```text
NumArray([1, 2, 3, 4]) ; sumRange(2, 2) -> 3
Single-element interior query. Catches prefix[right] - prefix[left], which
returns 0 here, and catches prefix[right+1] - prefix[left+1], which returns 4.
This one test separates all three candidate formulas.
```

```text
NumArray([5, -5, 5, -5]) ; sumRange(0, 3) -> 0 ; sumRange(1, 2) -> 0
Cancelling negatives. Confirms a zero answer is a legitimate result, and that
the prefix array [0, 5, 0, 5, 0] being non-monotonic breaks nothing.
```

```text
src = [1, 2, 3] ; obj = NumArray(src) ; src[0] = 100 ; obj.sumRange(0, 2) -> 6
Snapshot semantics. The naive design returns 105 here because it aliases the
caller's list. Catches a "prefix" implementation that secretly just kept nums.
```

```text
NumArray(list of 10^4 random values) with 10^4 random queries, checked against
sum(nums[left:right+1])
Full-constraint differential test. Catches an O(n)-per-query implementation on
time, and catches any index bug that only shows up at the array boundaries.
```

---

# 18. Common Interview Mistakes

- **Getting the `+1` on the wrong side.** `prefix[right] − prefix[left]` and
  `prefix[right + 1] − prefix[left + 1]` are the two near-misses, and both fail silently. Fix
  the habit, not the instance: define `prefix[k]` in words first, and the formula becomes
  mechanical.
- **Allocating `n` slots instead of `n + 1`**, then discovering `sumRange(0, n − 1)` crashes and
  "fixing" it with a clamp or a try/except instead of resizing.
- **Mixing the two prefix conventions.** Using the `n + 1` sentinel array but writing
  `prefix[left − 1]`, which in Python wraps to the last element at `left = 0` and returns the
  whole-array total as the thing to subtract. No exception, just wrong answers on exactly the
  queries a grader loves.
- **Summing inside `sumRange` after building the prefix array.** It happens — people build the
  array, then leave the old loop in place, and the O(n) per query survives. If you claim O(1),
  read your query method and check nothing in it is proportional to the range.
- **Storing `nums` and never using it.** Harmless but it doubles memory and muddies the
  snapshot semantics; if it is still there, one of the two designs is left over.
- **Building the prefix array on every `sumRange` call.** Turns O(1) queries into O(n) queries
  and O(n·q) total — the naive design with extra steps.
- **Reaching for a segment tree or Fenwick tree immediately.** They are correct and they are
  over-engineering: O(log n) per query for update support the problem explicitly does not have.
  Naming the right structure for the *stated* operation mix is part of what is being assessed.
- **Not stating the trade at all.** Jumping to `prefix` without saying "O(1) build + O(n) query
  versus O(n) build + O(1) query, and here is why the second wins given `q ≈ n`" loses the point
  of a design question, even with perfect code.
- **Assuming the prefix array is sorted** because prefix arrays usually are in problems with
  positive values. With negatives allowed it is not, and any binary search over it is wrong.

---

# 19. Pattern Recognition

## Main Pattern

**Prefix sums** — precompute cumulative aggregates once so that any range aggregate is the
difference of two stored values. More generally: *when the data is static and the queries
overlap, move the shared work into a one-time build.*

## What clues should make me think of it?

- **Repeated range queries over static data.** The two words that matter are "repeated" and
  "static". Either one alone is not enough; together they force precomputation.
- The problem is packaged as a **class with a constructor plus a query method**, which is the
  API shape of "amortise the build across the queries".
- The problem **states a call budget**. That number exists so you can multiply it by the
  per-query cost.
- The aggregate is **invertible** — sum, product (with care around zeros), XOR, count. Given
  `f(0…r)` and `f(0…l−1)` you can recover `f(l…r)` by applying the inverse.
- The word **immutable**, or the conspicuous absence of an update method.

## When should I NOT use this pattern?

- **When the array is mutable.** A point update invalidates a suffix of the prefix array, so
  each update costs O(n). With interleaved updates and queries, use a Fenwick tree (simple, sum
  only) or a segment tree (general). That is LeetCode 307.
- **When the aggregate has no inverse.** Range **minimum**, **maximum**, or **gcd** cannot be
  recovered by subtracting a prefix — knowing `min(0…r)` and `min(0…l−1)` tells you nothing
  about `min(l…r)`. Those need a sparse table (O(n log n) build, O(1) query for idempotent
  operations) or a segment tree. This is the single most useful discriminator in the family:
  **ask whether the operation can be undone.**
- **When there is exactly one query**, or the array is enormous relative to the query count.
  Building an O(n) table over 10⁹ elements to answer three queries is wasted work; just scan
  the three ranges.
- **When you also need range updates.** Point-update/range-query wants a Fenwick tree;
  range-update/point-query wants a difference array (the *dual* of a prefix array);
  range-update/range-query wants a lazy segment tree.

## Related pattern

The same identity, rearranged, powers a whole family. `sum(l…r) = P[r+1] − P[l]` becomes
`P[l] = P[r+1] − k` when you ask *"how many subarrays sum to exactly `k`?"* — and suddenly you
are doing a complement lookup in a hash map as you scan, which is structurally identical to
*Two Sum* (problem 1 in this list). That is **Subarray Sum Equals K** (LeetCode 560), and it is
the natural next problem after this one. The 2D generalisation is **Range Sum Query 2D -
Immutable** (LeetCode 304), where a rectangle sum is four table lookups combined by
inclusion–exclusion. The dual is the **difference array**, which makes range updates O(1) and
recovers the final array with one prefix pass.

---

# 20. Interview Follow-Ups

**"Now add `update(index, value)`."**
That is *Range Sum Query - Mutable* (LeetCode 307), and the prefix array is the wrong structure
— one update invalidates every later entry, costing O(n). Use a **Fenwick tree (binary indexed
tree)**: O(log n) update, O(log n) prefix query, O(n) space.

```python
from typing import List


class NumArrayMutable:
    def __init__(self, nums: List[int]):
        self.n = len(nums)
        self.values = [0] * self.n
        self.tree = [0] * (self.n + 1)   # 1-indexed Fenwick tree
        for i, value in enumerate(nums):
            self.update(i, value)

    def update(self, index: int, value: int) -> None:
        delta = value - self.values[index]
        self.values[index] = value
        i = index + 1
        while i <= self.n:
            self.tree[i] += delta
            i += i & (-i)          # move to the next node that covers index

    def prefix_sum(self, count: int) -> int:
        """Sum of the first `count` elements."""
        total = 0
        while count > 0:
            total += self.tree[count]
            count -= count & (-count)   # strip the lowest set bit
        return total

    def sumRange(self, left: int, right: int) -> int:
        return self.prefix_sum(right + 1) - self.prefix_sum(left)
```

Note that `sumRange` keeps the **exact same shape** — `prefix(right + 1) − prefix(left)` — with
the O(1) array lookup replaced by an O(log n) tree walk. The index convention does not change;
only the way a prefix sum is obtained does. It is a good demonstration that the *identity* is
the idea and the array was just one implementation of it. `update` takes an absolute value, so
it stores a `values` copy to compute the delta.

**"What about a 2D immutable matrix?"**
*Range Sum Query 2D - Immutable* (304). Build `P[r][c]` = sum of the rectangle from `(0,0)` to
`(r−1, c−1)`, again with a zero row and a zero column as sentinels. Then a rectangle sum is
inclusion–exclusion: `P[r2+1][c2+1] − P[r1][c2+1] − P[r2+1][c1] + P[r1][c1]`. Same idea, one
more dimension, and the sentinel row/column earn their keep even more than in 1D.

**"Range updates instead of point updates?"**
Use a **difference array**: `diff[l] += v`, `diff[r+1] -= v` makes a range update O(1), and one
prefix pass at the end reconstructs the array. If you need range updates *and* range queries
interleaved, that becomes a lazy-propagation segment tree.

**"How many subarrays sum to `k`?"**
Do not enumerate ranges. Scan once keeping the running prefix `P`, and a hash map of how many
times each prefix value has been seen. At each position, the number of subarrays ending here
with sum `k` is `count[P − k]`. O(n) time — and it is the *Two Sum* complement trick applied to
prefix sums.

**"Range minimum instead of range sum?"**
The subtraction trick dies, because `min` has no inverse. Use a sparse table — O(n log n)
build, O(1) query — which works because `min` is idempotent, so overlapping the two covering
blocks is harmless. Being able to say *why* the technique changes (invertible vs idempotent) is
more valuable than knowing the structure's name.

**"What if `nums` arrives as a stream and you don't know `n` in advance?"**
Append as you go: keep `prefix` as a list starting at `[0]` and push `prefix[-1] + value` per
element. Any query whose `right` you have already seen is answerable immediately; the formula
is unchanged. This is the natural online version.

**"Can you use less memory?"**
Accumulate in place over the caller's array — O(1) extra space — and pay for it with the
`left == 0` special case (section 21) and the destruction of the caller's data.

**"What if there are 10⁹ queries instead of 10⁴?"**
Nothing changes: queries are already O(1), and the O(n) build amortises to nothing. This design
scales in exactly the direction the problem is likely to grow, which is the reassuring answer.

---

# 21. Alternative Optimal Approach

**The `n`-slot prefix array, with `prefix[k] = nums[0…k]` and a special case at `left == 0`.**

This is the other convention, and it is worth knowing precisely because so many people write it
— and because knowing both is what stops you from accidentally blending them.

```python
from typing import List


class NumArray:
    def __init__(self, nums: List[int]):
        # prefix[k] = nums[0] + ... + nums[k]   (no empty-prefix slot)
        self.prefix = list(nums)
        for i in range(1, len(nums)):
            self.prefix[i] += self.prefix[i - 1]

    def sumRange(self, left: int, right: int) -> int:
        if left == 0:
            return self.prefix[right]
        return self.prefix[right] - self.prefix[left - 1]
```

Identical complexity — O(n) build, O(1) query, O(n) space — and it saves exactly one array slot.
What it costs is a **branch in the query path**, and that branch is load-bearing: remove it and
`left = 0` evaluates `prefix[-1]`, which in Python silently returns the last element (the total
of the whole array) instead of raising. The bug produces plausible-looking numbers and is
genuinely hard to spot in a code review.

That is the real lesson of the comparison, and it generalises: **an extra sentinel slot is
usually worth it to delete a boundary case from a formula.** The same reasoning gives you the
zero row and column in 2D prefix sums, and the dummy head node in linked-list problems.

Use this variant only when you want to accumulate in place over the caller's array and cannot
afford the extra `n + 1` allocation. Otherwise prefer the sentinel form.

**A more concise build of the same sentinel array:**

```python
from itertools import accumulate
from typing import List


class NumArray:
    def __init__(self, nums: List[int]):
        self.prefix = list(accumulate(nums, initial=0))

    def sumRange(self, left: int, right: int) -> int:
        return self.prefix[right + 1] - self.prefix[left]
```

`accumulate(nums, initial=0)` produces exactly `[0, nums[0], nums[0]+nums[1], …]` — the `n + 1`
sentinel array, built in C rather than in a Python loop, so it is several times faster in
practice with identical asymptotics. (`initial=` requires Python 3.8+.) It is a legitimate
thing to submit, but write the explicit loop first in an interview: the loop shows you
understand the recurrence, and you can offer this as "and in production I'd use
`itertools.accumulate`". Reaching for the library version first invites the interviewer to ask
you to write it out anyway.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Prefix sums — precompute cumulative totals, answer each range query by subtraction
**Brute Force:** Store the array; loop from `left` to `right` on every query
**Brute Time:** O(1) build, O(n) per query → O(n·q) = 10⁸ ops ≈ 8.4 s at the constraints
**Bottleneck:** Overlapping ranges re-summed every call, over data that can never change
**Key Insight:** `sum(left…right) = sum(0…right) − sum(0…left−1)`, so `n + 1` stored numbers
determine all ≈`n²/2` possible answers — and "Immutable" (no `update`) is what makes the
precomputation permanently valid
**Optimal Algorithm:** Build `prefix[k]` = sum of the **first k** elements, size `n + 1`,
`prefix[0] = 0`; query returns `prefix[right + 1] − prefix[left]`
**Optimal Time:** O(n) build, **O(1)** per query, O(n + q) total
**Optimal Space:** O(n) — one array of `n + 1` integers
**Invariant:** For every `k` in `0…n`, `prefix[k]` is the sum of the first `k` elements, fixed
at construction and never rewritten
**Main Edge Case:** `left = 0` and `right = n − 1` — the two ends the sentinel slot and the
extra final slot exist for; and `sumRange(i, i)`, which must return `nums[i]`
**Main Coding Trap:** The `+1` goes on **`right`**: `prefix[right + 1] − prefix[left]`.
`prefix[right] − prefix[left]` drops `nums[right]`; `prefix[left − 1]` on the sentinel design
wraps to `prefix[-1]` at `left = 0` and silently returns the whole-array total

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files,
no notebooks. Searching by title, by the LeetCode slug `range-sum-query-immutable`, by problem
number 303, and by the normalised filename found nothing to compare against.

If an implementation turns up here later, the four things to check are: (a) is the prefix array
sized `n + 1` with `prefix[0] = 0`, or is it the `n`-slot form — and if the latter, is the
`left == 0` branch present; (b) does `sumRange` contain any loop or slice (`sum(nums[left:right+1])`
is O(n) and quietly reinstates the naive design's total cost); (c) is the `+1` on `right` rather
than on `left`, verified by a `sumRange(i, i)` test; and (d) does the constructor snapshot the
data rather than aliasing the caller's list.
