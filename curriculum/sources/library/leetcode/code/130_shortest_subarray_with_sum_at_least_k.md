# Shortest Subarray with Sum at Least K

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/shortest-subarray-with-sum-at-least-k
**Topics:** Array, Binary Search, Queue, Sliding Window, Heap (Priority Queue), Prefix Sum, Monotonic Queue
**Main Pattern:** Monotonic deque over prefix sums (the negative-tolerant replacement for a sliding window)
**CSV Position:** 130
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an integer array `nums` and a positive integer `k`. Among all non-empty
contiguous subarrays whose elements sum to **at least** `k`, return the **length** of the
shortest one. If no subarray reaches `k`, return `-1`.

Details that actually drive the algorithm:

- **`nums` may contain negative numbers.** `-10^5 <= nums[i] <= 10^5`. This one line is the
  entire problem. Delete it — say `nums[i] >= 1` — and you get *Minimum Size Subarray Sum*
  (LC 209), an Easy/Medium two-pointer exercise. Everything hard about this problem is
  downstream of negatives being allowed, and if you do not name that in the first thirty
  seconds you will write the LC 209 solution and it will be wrong.
- **"At least `k`"** is an inequality, not an equality. That matters: for "sum exactly `k`"
  you would reach for a hash map of prefix sums. An inequality needs a *threshold* query, and
  threshold queries need order.
- **We return a length, not the subarray.** So ties do not matter and we never need to track
  which subarray won (though it is a one-line change if asked).
- **Non-empty is required, and `k >= 1`.** The empty subarray has sum 0 and would be useless
  anyway, but the guarantee removes a class of degenerate answers.
- **`-1` is a real outcome**, not a formality: an all-negative array, or `k` larger than any
  achievable sum, genuinely has no answer.
- Constraints: `1 <= len(nums) <= 10^5`, `1 <= k <= 10^9`. Sums can reach
  `10^5 × 10^5 = 10^10`, which overflows 32 bits — irrelevant in Python, but say it out loud
  in a C++/Java interview.

What makes this Hard: the obvious tool is the sliding window, the sliding window is *wrong*,
and the reason it is wrong is subtle enough that most candidates cannot articulate it. The
interview is largely about that articulation.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, then immediately say "the array can contain negatives" and pause on that.
2. Say why it matters — the standard expand/shrink window depends on the sum moving
   monotonically as each pointer moves, and negatives destroy that.
3. Produce a concrete counterexample where the naive window gives the wrong answer. Do not
   just assert it; a small array makes the point unarguably.
4. Move to prefix sums, restate the problem as a query over index pairs, and *then* look for
   the data structure.

Something you could actually say:

> "Shortest contiguous chunk with sum at least `k`, or −1. The thing I want to flag right
> away is that `nums` can be negative — if it couldn't, this is just the standard two-pointer
> window where you grow right until you're over `k` and then shrink from the left, O(n) and
> done. With negatives that breaks, and I want to show you why rather than just say it.
>
> Take `[84, -37, 32, 40, 95]` with `k = 167`. The naive window grows to the whole array —
> sum 214 — then tries to shrink from the left, sees that dropping the 84 leaves 130 which is
> under `k`, and stops, reporting length 5. But `[32, 40, 95]` is exactly 167, length 3. The
> window got stuck because it treated 'the immediately next left boundary is worse' as 'no
> further left boundary is better', and the −37 in the middle makes that false.
>
> So I'll rewrite the problem with prefix sums: I want the minimum `j - i` over pairs with
> `P[j] - P[i] >= k`. That's a cleaner target — for each `j`, find the *largest* `i` whose
> prefix is at most `P[j] - k` — and now I can think about how to answer that query fast."

---

# 3. Clarifying Questions

- Can `nums` contain negative values and zeros? (Yes — the decisive question. Ask it first.)
- Is `k` always positive? (Yes, `k >= 1`.) Would you ever pass `k <= 0`?
- Must the subarray be non-empty? (Yes.)
- Do you want the length, the subarray itself, or its start index?
- What should I return when nothing qualifies — `-1`, `0`, or throw?
- Roughly how large is `n`, and how large can the running sums get? (Needed to decide 32- vs
  64-bit in a typed language.)

**Which constraints actually decide the algorithm:** `n` up to `10^5` makes the O(n²) pairwise
scan about `5 × 10^9` operations — hopeless. So the target is O(n) or O(n log n). The
**possibility of negative values** is what rules out the classic sliding window and forces
either a monotonic deque (O(n)) or a binary-search-plus-window-minimum (O(n log n)). The
inequality **"at least"** rules out hash-map-on-exact-prefix-value; we need a structure that
answers "how far left can I go while staying under this threshold", which requires order. And
`k <= 10^9` with `|nums[i]| <= 10^5` puts sums at up to `10^10`, past 32-bit.

---

# 4. What Should I Notice?

### "shortest subarray" with "sum at least k" — a two-sided optimisation over ranges

Minimise a length subject to a lower bound on a range sum. Write the range sum as a prefix
difference immediately:

```
P[0] = 0,  P[t] = nums[0] + ... + nums[t-1]
sum(nums[i..j-1]) = P[j] - P[i]
```

and the problem becomes:

> **minimise `j - i` over all pairs `0 <= i < j <= n` with `P[j] - P[i] >= k`.**

That single line is worth writing on the whiteboard. It converts a question about subarrays
into a question about *pairs of indices in one array*, and it makes the target query explicit:
**for each right end `j`, find the largest `i < j` with `P[i] <= P[j] - k`.** Largest, because
we are minimising `j - i`. Everything that follows is about answering that query in O(1)
amortised instead of O(j).

### `-10^5 <= nums[i]` — negatives are allowed

The most important clue in the problem. Three consequences, and you should be able to state
all three:

- **`P` is not monotone.** With non-negative elements `P` is non-decreasing; here it wanders
  up and down.
- **Extending a subarray to the right can shrink its sum.** So "grow until valid" is no longer
  a well-founded search.
- **Validity is not monotone in the left boundary.** For a fixed right end, moving the left
  boundary right can *increase* the sum (if you drop a negative). So "shrink while still
  valid, then stop" is unsound — the sound version would have to keep shrinking past invalid
  positions, which is just the O(n²) scan again.

Any time you see "subarray sum" plus "negatives allowed", the sliding window is off the table
and prefix sums plus an ordered structure are on it.

### "at least k" — an inequality, not an equality

"Sum exactly `k`" would be a hash map keyed on `P[j] - k` (that is LC 560 / problem 129 in
this list). "Sum at least `k`" is a *threshold* query — every prefix value `<= P[j] - k`
qualifies, not one specific value — and hash maps cannot answer range queries. The structures
that can: a sorted container with binary search, a Fenwick/segment tree, or a cleverly pruned
monotonic sequence. The last one turns out to be enough, and it is O(n).

### "return -1 if there is no such subarray"

A genuine no-answer case exists, unlike in many problems where the guarantee makes the
sentinel decorative. All-negative arrays and oversized `k` both hit it, so the sentinel must
be deliberate: initialise `best` to something strictly larger than any achievable length and
test at the end.

### `n` up to `10^5`, sums up to `10^10`

O(n²) is out. And in a typed language the prefix array must be 64-bit — `10^10` does not fit
in an `int`. Python does not care, but saying it shows you checked.

---

# 5. Brute-Force Approach

## Intuition

Try every start. For a fixed start, extend the end rightwards maintaining a running sum. The
moment the running sum reaches `k`, we have found the shortest valid subarray *for that
start*, because any longer end gives a longer subarray — so we can stop and move to the next
start. Take the minimum over all starts.

That early stop is legitimate even with negatives: we are minimising length, and for a fixed
left boundary the length grows monotonically with the right boundary regardless of what the
sums do. It is worth pointing out because it is the one place in this problem where a greedy
stop *is* sound, and contrasting it with the place where the greedy stop is unsound (the
window's left pointer) sharpens the whole discussion.

## Algorithm

1. Set `best = n + 1` (larger than any real length).
2. For each `start` in `0 .. n-1`:
   - `running = 0`
   - For each `end` from `start` to `n-1`:
     - `running += nums[end]`
     - If `running >= k`: update `best` with `end - start + 1` and **break**.
3. Return `best` if it is at most `n`, else `-1`.

## Python Code

```python
from typing import List


class Solution:
    def shortestSubarray(self, nums: List[int], k: int) -> int:
        n = len(nums)
        best = n + 1

        for start in range(n):
            running = 0
            for end in range(start, n):
                running += nums[end]
                if running >= k:
                    # For this start, the first end that works is the shortest one.
                    best = min(best, end - start + 1)
                    break

        return best if best <= n else -1
```

## Time Complexity

The outer loop runs `n` times. For a fixed `start` the inner loop runs until the running sum
first reaches `k`, or to the end of the array if it never does. When no start ever reaches
`k` — an all-negative array, or a `k` beyond reach — every inner loop runs to completion,
giving `n + (n-1) + ... + 1 = n(n+1)/2` iterations. So **O(n²)** worst case, and the `break`
only helps on inputs that happen to be easy.

At `n = 10^5` that is `5 × 10^9` iterations. Even at a hundred million simple operations per
second that is close to a minute; in Python, far worse.

## Space Complexity

**O(1)** auxiliary — a running sum and two loop indices. Nothing scales with `n`.

## Why This Approach Is Too Slow / Not Ideal

Two separable kinds of waste:

1. **Recomputed sums.** The running sum for `start = 5` re-adds elements that `start = 4`
   already added. `sum(nums[5..j])` and `sum(nums[4..j])` differ by one element, and we throw
   that relationship away every time. Prefix sums fix this outright, in one O(n) pass.
2. **Re-searching from scratch.** Even with prefix sums in hand, we would still, for each `j`,
   scan every `i < j` looking for a good left boundary. But **most left boundaries are
   permanently useless**, and the brute force rediscovers their uselessness at every single
   `j`. If `P[3] = 50` and `P[7] = 20`, index 3 will never beat index 7 for any right boundary
   past 7 — it is both further left (longer) and higher (weaker) — yet the scan dutifully
   tests it again and again.

Waste (2) is the real target. Fixing (1) alone still leaves an O(n²) pair scan.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Start by killing the arithmetic waste: build `prefix` once, in O(n), so any range sum is a
single subtraction. What remains is pure search:

> for each `j`, find the largest `i < j` with `P[i] <= P[j] - k`.

The brute force answers that query by a linear scan, `n` times over. The repetition is that
each scan re-examines the same candidate left boundaries and re-reaches the same conclusions.

### The reflex that fails, and exactly why

Every candidate's first instinct here is the LC 209 sliding window: grow `right` until the
window sum reaches `k`, then shrink from the `left` while it still reaches `k`, recording the
length. That algorithm is correct **only** because non-negative elements give it two
guarantees:

- for a fixed `left`, the window sum is **non-decreasing** in `right` (so growing is a
  well-founded search for validity), and
- for a fixed `right`, the window sum is **non-increasing** in `left` (so once shrinking
  breaks validity, no further shrink can restore it — you may stop).

With negatives, both fail, and the second failure is fatal. Concretely,
`nums = [84, -37, 32, 40, 95]`, `k = 167`:

| right | window | sum | naive action |
| ----: | ------ | --: | ------------ |
| 0 | `[84]` | 84 | < k, grow |
| 1 | `[84,-37]` | 47 | sum went **down** — guarantee 1 already broken |
| 2 | `[84,-37,32]` | 79 | < k, grow |
| 3 | `[84,-37,32,40]` | 119 | < k, grow |
| 4 | `[84,-37,32,40,95]` | 214 | ≥ k → record length **5**; try to shrink: dropping 84 leaves 130 < k, so stop |

The naive window returns 5. The true answer is 3 (`[32, 40, 95] = 167`). I ran this: the
naive version really does return 5.

The window failed because it interpreted "the next left boundary is worse" as "no later left
boundary is better". The `-37` sitting inside means the prefix sums dip and rise again, so
`left = 2` is excellent even though `left = 1` is bad. **Validity is not monotone in the left
pointer, so there is no valid shrink rule, so there is no sliding window.** That is the
sentence to be able to say.

## What information do I wish I had?

> "Standing at right boundary `j`, I wish I could ask in O(1): what is the **largest** index
> `i < j` whose prefix value is at most `P[j] - k`?"

Largest, because `j` is fixed and we are minimising `j - i`. If I had that oracle, the whole
algorithm is: build prefixes, loop `j`, ask, take the min. O(n) queries.

## What data structure or technique provides that?

Do not jump to a structure — first prune the candidate set, because two observations remove
almost everything.

**Observation 1 — domination (why we pop from the back).**
Suppose `i1 < i2` and `P[i1] >= P[i2]`. Then `i1` is useless for *every* future right boundary
`r > i2`: if `P[r] - P[i1] >= k` then also `P[r] - P[i2] >= P[r] - P[i1] >= k`, so `i2` is
valid whenever `i1` is, and `r - i2 < r - i1`, so `i2` is strictly shorter. `i1` can be
deleted permanently. Consequence: **the only candidates worth keeping are those whose prefix
values strictly increase with index.** Since a newly arriving index `j` sits to the right of
everything already stored, it dominates every stored index with prefix `>= P[j]` — and those
are exactly the ones at the **back** of the stored sequence, because the sequence is
increasing. So new arrivals evict from the back.

**Observation 2 — retirement (why we pop from the front).**
Suppose at right boundary `j` we discover that `i` is valid: `P[j] - P[i] >= k`. Record
`j - i`. Now `i` is useless for every later right boundary `r > j`, because `r - i > j - i`:
even if `(i, r)` is valid it is strictly longer than the answer we just banked. So `i` can be
deleted permanently the moment it is used. Since the kept sequence is increasing in prefix
value, the *smallest* prefix — the one most likely to be valid — is at the **front**. So
consumption happens at the front.

Put those together: we need a container that **appends at the back, evicts at the back, and
consumes at the front**, holding indices whose prefix values are strictly increasing. That is
a **monotonic deque** — `collections.deque` with `append`, `pop`, and `popleft`.

And the oracle becomes trivial: because the deque is increasing, "is any candidate valid?" is
answered by testing the front alone. If the front is not valid, nothing behind it is either
(their prefixes are larger). If the front *is* valid, pop it, record, and test the new front —
which gives an even shorter length, since we moved rightwards. So a `while` loop at the front
naturally walks from the longest valid answer down to the shortest.

## What complexity does that remove?

Every index is appended exactly once and removed at most once, either from the back
(dominated) or from the front (used). So the two inner `while` loops perform at most `n + 1`
removals in total across the entire run — they are amortised O(1) per step, not O(n).

**O(n²) → O(n) time**, paying **O(1) → O(n)** space for the prefix array and the deque.

---

# 7. Optimal Approach

## Core Idea

Build `prefix` with `prefix[0] = 0`. Sweep `j` from `0` to `n`, maintaining a deque of earlier
indices whose prefix values strictly increase from front to back.

At each `j`, do two things in this order:

1. **Consume from the front** while the front is a valid left boundary
   (`prefix[j] - prefix[front] >= k`): record `j - front` and pop it. Each successive pop
   yields a shorter candidate, so the loop naturally ends on the best one for this `j`.
2. **Evict from the back** while the back is dominated (`prefix[back] >= prefix[j]`): pop it.
   Then append `j`.

Return the best length recorded, or `-1` if none was.

## Why This Works

The two pop rules delete only indices that are provably useless — dominated ones (Observation
1) and already-consumed ones (Observation 2) — so the optimal left boundary is guaranteed to
still be in the deque when its optimal right boundary arrives. And because the deque is
increasing, the front test alone decides validity for the whole deque, which is what makes
each step O(1) amortised. Section 12 turns both halves into a proper argument.

The order — consume before evict — is the canonical form. (It is not actually load-bearing
here; see section 12 for why, and why I still write it this way.)

## Invariant

**At the top of the iteration for right boundary `j`, the deque holds indices
`i_0 < i_1 < ... < i_m`, all strictly less than `j`, such that:**

- **(monotone)** `prefix[i_0] < prefix[i_1] < ... < prefix[i_m]` — strictly increasing, so the
  minimum prefix is at the front and a failed front test proves the whole deque fails;
- **(complete)** every index `t < j` that is *not* in the deque is provably useless: it was
  either dominated by some later index still present (Observation 1) or already consumed at an
  earlier right boundary, where it produced a length no worse than anything it could produce
  now (Observation 2);
- **(banked)** `best` is the minimum length over all valid pairs whose right boundary is
  strictly less than `j`, or `n + 1` if there are none.

The strictness in the first bullet comes from using `>=` in the back-pop test rather than `>`.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(nums)`. Build `prefix` of length `n + 1` with `prefix[0] = 0` and
   `prefix[i + 1] = prefix[i] + nums[i]`.
2. Set `best = n + 1` — strictly greater than any achievable length, so it doubles as the
   "nothing found" sentinel.
3. Create an empty `deque` named `candidates`. It will hold **indices into `prefix`**, never
   prefix values — we need `j - i`, so the indices are the point.
4. For `j` from `0` to `n` **inclusive** (there are `n + 1` prefix positions, and skipping
   `j = n` would discard every subarray ending at the last element):
   - **Front loop:** while `candidates` is non-empty and
     `prefix[j] - prefix[candidates[0]] >= k`:
     set `best = min(best, j - candidates.popleft())`.
   - **Back loop:** while `candidates` is non-empty and
     `prefix[candidates[-1]] >= prefix[j]`:
     `candidates.pop()`.
   - Append `j` to `candidates`.
5. Return `best` if `best <= n`, otherwise `-1`.

Note that `j = 0` is a no-op except for the append: the deque is empty, so both loops skip,
and index 0 is seeded as the left boundary for every subarray starting at index 0. That is the
counterpart of "seed the empty prefix" in the hash-map problems.

---

# 9. Optimal Python Solution

```python
from collections import deque
from typing import List


class Solution:
    def shortestSubarray(self, nums: List[int], k: int) -> int:
        n = len(nums)

        prefix = [0] * (n + 1)
        for i, x in enumerate(nums):
            prefix[i + 1] = prefix[i] + x

        best = n + 1
        candidates = deque()  # indices into prefix, prefix values strictly increasing

        for j in range(n + 1):
            # Front holds the smallest prefix value among the candidates. If it already
            # reaches k it gives this j's best answer, and it can never do better for a
            # larger j, so retire it.
            while candidates and prefix[j] - prefix[candidates[0]] >= k:
                best = min(best, j - candidates.popleft())

            # The back is dominated when its prefix is not smaller than prefix[j]:
            # it starts further left (longer) and subtracts no less (weaker sum).
            while candidates and prefix[candidates[-1]] >= prefix[j]:
                candidates.pop()

            candidates.append(j)

        return best if best <= n else -1
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n), amortised.** The prefix pass is `n` steps. The main loop runs `n + 1` times, and its
body does O(1) work *outside* the two `while` loops. The `while` loops are the thing to
justify:

Each index `j` is appended to the deque **exactly once**, on the iteration that creates it.
It can be removed **at most once** — either by a `popleft` in the front loop or by a `pop` in
the back loop; once removed it is never re-inserted, because appends only ever happen for the
current `j` and `j` never repeats. So across the whole run there are at most `n + 1`
insertions and at most `n + 1` removals, meaning the total number of `while`-loop iterations
over the entire algorithm is bounded by `n + 1`, not by `n` per step.

That gives `O(n)` total for all deque manipulation, so the whole algorithm is `O(n)`. This is
an **amortised** bound: an individual `j` can trigger `O(n)` pops (the last index of
`[1,1,1,...,1]` with a large `k` clears everything), but that can only happen once because
those indices are gone for good. Say "amortised" out loud — it is the correct word and
interviewers notice.

`deque.append`, `deque.pop` and `deque.popleft` are all genuine O(1) in CPython — it is a
doubly linked list of blocks, not a list. Using a Python `list` with `pop(0)` instead would
make each front removal O(n) and quietly turn the whole thing back into O(n²).

## Space Complexity

**O(n)** auxiliary: the `prefix` array holds `n + 1` integers and the deque can hold up to
`n + 1` indices (an increasing array like `[1, 2, 3, ...]` with `k` beyond reach never evicts
anything). No recursion, so no stack cost.

You can drop the explicit `prefix` array by storing `(index, running_sum)` pairs in the deque
and tracking the running sum in a scalar, but the deque itself is still O(n) in the worst
case, so the asymptotic bound does not improve. It is not worth the extra bookkeeping in an
interview.

---

# 11. Why Is This Optimal?

**Time: yes, with a defensible lower bound.** Any correct algorithm must read every element.
Suppose one returned an answer without reading `nums[i]`. An adversary can set `nums[i]` to
`k` (creating a length-1 answer) or to `-10^5` (destroying answers that pass through `i`)
without changing anything the algorithm read. The two inputs have different answers and the
algorithm cannot distinguish them, so it is wrong on one. Hence **Ω(n)**, and this algorithm
is O(n) amortised. Optimal up to constant factors.

**Space: probably not forced, but no better bound is known to me.** The algorithm uses O(n),
and I cannot give a sublinear-space algorithm or an argument that O(n) is required. The
honest statement is that **this is the standard interview-optimal solution**: linear time,
linear space, one pass, and it is what the problem is designed to elicit. The alternative in
section 21 is O(n log n) time for the same O(n) space, so it does not buy anything back — it
is worth knowing for its transferable pattern, not because it dominates.

**Worth naming as the tradeoff:** the O(n) deque solution is harder to get right under
pressure than the O(n log n) binary-search version, because its correctness depends on two
non-obvious pruning arguments. If you cannot reconstruct those arguments, the O(n log n)
version is the better thing to write — a solution you can justify beats a faster one you
cannot.

---

# 12. Correctness Reasoning

Set up the target precisely. With `prefix[0] = 0` and `prefix[t] = nums[0] + ... + nums[t-1]`,
the answer is

```
min { j - i  :  0 <= i < j <= n  and  prefix[j] - prefix[i] >= k }
```

or `-1` if that set is empty. The algorithm is correct iff (D) it never records a length that
is not achievable, and (A)–(C) it always records the optimal one.

## (D) Only achievable lengths are recorded

`best` is only ever assigned `j - f` where `f = candidates[0]` and
`prefix[j] - prefix[f] >= k`. Every index in the deque was appended on a strictly earlier
iteration, so `f < j`, so `j - f >= 1` and the subarray `nums[f .. j-1]` is non-empty with sum
`prefix[j] - prefix[f] >= k`. So every recorded value is a genuine valid length, and the final
`best` can never be smaller than the true minimum.

## (A) Popping from the **back** is safe

*Rule:* before appending `j`, remove every back index `b` with `prefix[b] >= prefix[j]`.

*Claim:* such a `b` cannot be the left boundary of an optimal pair with any right boundary
`r > j`.

*Proof:* `b < j < r`. Suppose `(b, r)` is valid, i.e. `prefix[r] - prefix[b] >= k`. Since
`prefix[j] <= prefix[b]`,

```
prefix[r] - prefix[j]  >=  prefix[r] - prefix[b]  >=  k
```

so `(j, r)` is valid too, and its length `r - j` is strictly less than `r - b`. So whenever
`b` would have produced an answer, `j` produces a strictly better one — and `j` is still in
the deque (we are about to append it). Deleting `b` therefore cannot raise the minimum. ∎

*Why `>=` and not `>`:* with `prefix[b] == prefix[j]` the same argument applies verbatim —
`j` is equally valid and strictly shorter — so equal-valued indices are redundant too. Using
`>` is **not incorrect** (I checked: the strict variant agrees on every randomized test in the
audit script), because the front loop would eventually pop both and take the smaller length.
But `>=` keeps the deque strictly increasing, which is what makes the "front is the unique
minimum" reasoning in (B) clean, and it keeps the deque smaller. Use `>=`.

## (B) Popping from the **front** is safe

*Rule:* at right boundary `j`, while `prefix[j] - prefix[f] >= k` for the front index `f`,
record `j - f` and remove `f`.

*Claim:* after recording `j - f`, index `f` cannot contribute a better answer at any later
right boundary.

*Proof:* for any `r > j`, the pair `(f, r)` — valid or not — has length `r - f > j - f`, and
`j - f` has already been folded into `best`. So `f` is strictly worse from now on. Deleting it
loses nothing. ∎

*Why the loop is a `while` and not an `if`:* the deque is increasing, so if the front is valid
the second element may be valid too, and it gives a **shorter** length (`j - i_1 < j - i_0`).
Stopping after one pop records the *longest* valid answer for this `j` instead of the
shortest. This is a real bug, not a style point: on `nums = [1, 2, 6, 9, 5, -7]`, `k = 14`,
the `if` version returns 4 while the answer is 2 (`[6, 9] = 15`). The audit script asserts
both numbers.

*Why testing the front is enough:* the deque is increasing, so `prefix[i_0]` is the minimum.
If `prefix[j] - prefix[i_0] < k` then `prefix[j] - prefix[i_t] < k` for every `t`, since
`prefix[i_t] >= prefix[i_0]`. So a failed front test proves the whole deque fails, and the
loop can stop immediately. This is what makes each step O(1) amortised rather than O(size).

## (C) The optimal pair is never lost

Let `(i*, j*)` be an optimal pair: `prefix[j*] - prefix[i*] >= k` and `j* - i*` is minimum.

- **`i*` gets into the deque.** Every index in `0..n` is appended on its own iteration.
- **`i*` is not back-popped before the front loop at `j*` runs.** A back-pop of `i*` requires
  some `t` with `i* < t <= j*` and `prefix[t] <= prefix[i*]`. Then by the computation in (A),
  `(t, j*)` is valid with length `j* - t < j* - i*` — contradicting optimality. The boundary
  case `t = j*` is handled by the loop order: at `j*` the front loop runs **before** the back
  loop, so even if `prefix[j*] <= prefix[i*]` the front loop has already had its chance.
  (In fact that case cannot arise: `prefix[j*] <= prefix[i*]` would give
  `prefix[j*] - prefix[i*] <= 0 < k`.)
- **`i*` is not front-popped before `j*`.** A front-pop of `i*` at some `j'` with
  `i* < j' < j*` requires `prefix[j'] - prefix[i*] >= k`, making `(i*, j')` valid with length
  `j' - i* < j* - i*` — again contradicting optimality.

So `i*` is present in the deque when the front loop at `j*` begins. Every deque index at or
before `i*` has prefix `<= prefix[i*]` (monotonicity), hence is also valid at `j*`, so the
`while` loop pops through all of them and reaches `i*`, recording `j* - i*`. Combined with (D),
`best = j* - i*` exactly. ∎

## The `-1` case

If no valid pair exists, no assignment to `best` ever happens, so `best` stays at `n + 1`,
and the final test returns `-1`. The sentinel is `n + 1` rather than `n` because a subarray of
length exactly `n` (the whole array) is achievable and must not be mistaken for "not found".

## On the order of the two pop loops

Swapping them does **not** change the answer, and it is worth knowing why rather than
cargo-culting the order. A back-pop removes indices `b` with `prefix[b] >= prefix[j]`; any
such `b` satisfies `prefix[j] - prefix[b] <= 0 < k`, so it could never have been consumed by
the front loop at this `j` anyway. I verified this empirically as well — the back-first
variant agrees with the front-first variant on every randomized case in the audit script.
I still write front-first because it makes the argument in (C) direct (no boundary case to
discuss) and because it is the form you will see everywhere else.

## Termination

One bounded `for` over `n + 1` values. The inner `while` loops each strictly shrink the deque
and the deque is finite, so they terminate; the amortised argument in section 10 bounds their
total cost.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `n = 1`, element reaches `k` | `[1], k=1` → `1` | Looping `j` over `range(n)` instead of `range(n + 1)`, so `prefix[1]` is never a right boundary → returns −1 | `j` runs to `n` inclusive; at `j=1` the front (index 0) is valid |
| `n = 1`, element too small | `[1], k=2` → `-1` | Returning `0` or `n` instead of the sentinel | Nothing is ever recorded; `best` stays `n+1` |
| All negative | `[-5,-4,-3], k=1` → `-1` | Assuming some answer always exists; sentinel confusion | Prefix strictly decreases, so every new index evicts the whole deque and the front test never passes |
| Negatives make the naive window fail | `[84,-37,32,40,95], k=167` → `3` | Writing the LC 209 expand/shrink window → returns 5 | The `-37` dip creates a back-pop that keeps index 2 (prefix 47) as a candidate, which index 1 (prefix 84) had shadowed |
| Answer at the very last index | `[-1,-1,-1,5], k=5` → `1` | Not iterating `j` to `n`, or retiring candidates too eagerly | Index 3 (prefix −3) is the deque back when `j = 4` (prefix 2) arrives; `2 − (−3) = 5 >= k` |
| Answer at the very first index | `[5,-1,-1,-1], k=5` → `1` | Seeding the deque wrongly, or skipping `j = 0` so index 0 is never a left boundary | `j = 0` appends index 0 with prefix 0; at `j = 1` it is consumed |
| Several valid boundaries at one `j` | `[1,2,6,9,5,-7], k=14` → `2` | Front pop as `if` instead of `while` → returns 4 | The `while` keeps popping, and each pop is shorter than the last |
| Zeros in the array | `[0,0,0,1], k=1` → `1` | Back-pop written as `>` keeps all the equal-prefix indices; a `>` on the *front* test would skip exact hits | `>=` on the back removes the redundant equal prefixes; the front test is `>= k`, so an exact hit counts |
| Whole array is the only answer | `[1,1,1], k=3` → `3` | Sentinel initialised to `n`, so a length-`n` answer is reported as −1 | `best` starts at `n + 1` |
| Maximum magnitudes | `[10^5, 10^5], k=10^9` → `-1`; sums to `10^10` | 32-bit overflow in a typed language | Python ints are arbitrary precision; in C++/Java use `long long` for `prefix` |

---

# 14. Dry Run the Optimal Solution

`nums = [84, -37, 32, 40, 95]`, `k = 167` — the input where the naive sliding window returns 5.

`prefix = [0, 84, 47, 79, 119, 214]`, `best` starts at 6.

Deque contents are shown as `index(prefix value)`.

| `j` | `prefix[j]` | front pops (record `j − i`) | back pops (dominated) | deque after | `best` |
| --: | ----------: | --------------------------- | --------------------- | ----------- | -----: |
| 0 | 0 | — (empty) | — (empty) | `0(0)` | 6 |
| 1 | 84 | `84 − 0 = 84 < 167`, none | `0 >= 84`? no | `0(0), 1(84)` | 6 |
| 2 | 47 | `47 − 0 = 47 < 167`, none | `84 >= 47` → **pop 1**; `0 >= 47`? no | `0(0), 2(47)` | 6 |
| 3 | 79 | `79 − 0 < 167`, none | `47 >= 79`? no | `0(0), 2(47), 3(79)` | 6 |
| 4 | 119 | `119 − 0 < 167`, none | `79 >= 119`? no | `0(0), 2(47), 3(79), 4(119)` | 6 |
| 5 | 214 | `214 − 0 = 214 >= 167` → record `5 − 0 = 5`, pop 0; `214 − 47 = 167 >= 167` → record `5 − 2 = **3**`, pop 2; `214 − 79 = 135 < 167`, stop | `119 >= 214`? no | `3(79), 4(119), 5(214)` | **3** |

Return 3.

Two things to take away from row `j = 2` and row `j = 5`:

- The back-pop at `j = 2` is what saves the answer. Index 1 (prefix 84) is *later* than index 0
  but *higher*, so it is worse than index 0 on both counts and gets dropped — while index 2
  (prefix 47) is later than index 0 and lower, so it survives as a genuinely better candidate.
  That surviving index 2 is precisely the left boundary the naive window could never reach.
- The front loop at `j = 5` pops twice. The first pop records 5 — which is exactly the naive
  window's wrong answer — and the second pop improves it to 3. If that loop were an `if`, this
  algorithm would report 5 as well.

---

# 15. How I Would Explain This While Coding

> "First, prefix sums, so a subarray sum is one subtraction: I want the minimum `j - i` with
> `prefix[j] - prefix[i] >= k`. Rearranged, for each right end `j` I want the **largest** `i`
> whose prefix is at most `prefix[j] - k`.
>
> The naive window can't answer that, because with negatives the prefix array isn't monotone
> and 'shrink from the left while still valid' has no stopping rule. So instead I'll keep a
> deque of candidate left boundaries and prune it with two facts.
>
> Fact one: if an earlier index has a prefix that isn't smaller than a later index's, the
> earlier one is dead forever — it's further left, so longer, and higher, so weaker. That
> means the candidates I keep have strictly increasing prefix values, and when a new index
> arrives I pop from the back while the back's prefix is at least the new one's.
>
> Fact two: once I've used a candidate — once its prefix is low enough for the current `j` — I
> record the length and throw it away, because any later `j` only makes it longer.
>
> Increasing values means the smallest prefix is at the front, so I only ever have to test the
> front. If the front doesn't work, nothing does. If it does, I record and pop, and then check
> the new front, which gives a shorter length — that's why it's a `while`, not an `if`.
>
> Loop `j` from 0 to n inclusive — n+1 prefix positions — front loop first, then back loop,
> then append. Each index goes in once and comes out at most once, so the whole thing is O(n)
> amortised, O(n) space. Sentinel is `n + 1` so a full-array answer isn't mistaken for
> 'no answer'."

---

# 16. How I Should Code It in an Interview

1. Build `prefix` with **`n + 1`** entries and `prefix[0] = 0`. Say the reason: index `t`
   means "sum of the first `t` elements", so there are `n + 1` boundaries, not `n`.
2. Initialise `best = n + 1`, not `n` and not `float('inf')` if you want the final test to
   read cleanly. Say it is both the sentinel and a value no real answer can reach.
3. Store **indices** in the deque, never prefix values. You need `j - i` at the end, and once
   you have stored a value you cannot recover its index.
4. Loop `for j in range(n + 1)` — inclusive of `n`. Skipping it silently drops every subarray
   that ends at the last element, which passes `[2,-1,2]` and fails `[1]`.
5. Front loop first, `while` not `if`, and `popleft()` — do not merely peek.
6. Back loop with `>=`, then `append(j)`.
7. Final `return best if best <= n else -1`.

Order-of-operations traps specific to this problem:

> **The front loop must be a `while`.** Each successive pop gives a *shorter* subarray, so
> stopping after one records the worst valid answer rather than the best.
> `[1, 2, 6, 9, 5, -7]` with `k = 14` returns 4 instead of 2 if you write `if`.

> **Actually pop the front, don't just read it.** If you only peek, the same index is retested
> at every future `j`, which is both O(n²) and — because you never advance past it — reports
> lengths that are too long.

> **Pop, then append — never append `j` before the front loop.** If `j` were already in the
> deque it could match itself: `prefix[j] - prefix[j] = 0`, which fails the `>= k` test only
> because `k >= 1`. Relying on that is the same class of mistake as inserting before looking
> up in *Two Sum*. Append last.

> **`collections.deque`, not a list.** `list.pop(0)` is O(n) and turns an O(n) algorithm into
> O(n²) with no visible change to the code's shape.

> **Do not write the LC 209 window and then patch it.** If you find yourself adding special
> cases to a sliding window to handle negatives, stop and switch structures — there is no
> patch, because the shrink rule is unsound at its root.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [84, -37, 32, 40, 95], k = 167
Expected: 3
THE test for this problem. A naive expand/shrink sliding window returns 5 here. If your
solution returns 5, you wrote LC 209 and the negatives beat you.
```

```text
nums = [1, 2, 6, 9, 5, -7], k = 14
Expected: 2
Multiple valid left boundaries at one right endpoint. Returns 4 if the front pop is an
`if` instead of a `while` - i.e. it catches recording the longest valid answer instead
of the shortest.
```

```text
nums = [1], k = 1
Expected: 1
Minimum input. Catches `for j in range(n)` instead of `range(n + 1)`, which never lets
prefix[1] act as a right boundary and returns -1.
```

```text
nums = [-5, -4, -3], k = 1
Expected: -1
No answer exists at all. Catches a missing sentinel test, and catches any code that
assumes the deque is non-empty when it reports.
```

```text
nums = [1, 1, 1], k = 3
Expected: 3
The whole array is the only answer. Catches `best = n` as the sentinel, which reports a
perfectly good length-n answer as -1.
```

```text
nums = [-1, -1, -1, 5], k = 5
Expected: 1
Answer sits at the last index after a long run of negatives. Catches over-eager back
popping and confirms the deque still holds a usable candidate at the very end.
```

---

# 18. Common Interview Mistakes

- **Writing the LC 209 sliding window.** The single most common failure. It is correct only
  for non-negative arrays, and `[84,-37,32,40,95], k=167` exposes it immediately. Worse, it
  passes many small tests, so you may not notice.
- **Front pop as `if` instead of `while`.** Records the longest valid subarray for each right
  endpoint instead of the shortest. `[1,2,6,9,5,-7], k=14` → 4 instead of 2.
- **Peeking at the front without popping it.** Correct answers become long answers, and the
  complexity degrades to O(n²).
- **`for j in range(n)` instead of `range(n + 1)`.** There are `n + 1` prefix boundaries.
  This drops every subarray ending at the last element and fails `[1], k=1`.
- **`best = n` as the sentinel**, so a whole-array answer is misreported as `-1`.
- **Storing prefix values in the deque instead of indices.** You then cannot compute `j - i`
  and end up bolting on a parallel list, which is where the off-by-ones live.
- **Using a Python `list` and `pop(0)`.** Silently O(n) per removal.
- **Appending `j` before running the front loop**, letting an index pair with itself. It
  happens to be harmless because `k >= 1`, which makes it a latent bug rather than a visible
  one — exactly the kind that survives to production.
- **Claiming O(n) without saying "amortised"**, or worse, being unable to explain why the
  nested `while` loops do not make it O(n²). The one-line answer is: each index is inserted
  once and removed at most once.
- **Trying a max-heap of prefix values.** It is a natural instinct — "I want the smallest
  prefix" — but a heap gives you the *minimum*, not the *largest index below a threshold*, and
  it cannot delete dominated interior elements. It leads to an O(n log n) solution that is
  harder to justify than the deque; if you want O(n log n), the binary-search version in
  section 21 is cleaner.
- **Forgetting 64-bit sums in a typed language.** `10^5 × 10^5 = 10^10` overflows `int`.

---

# 19. Pattern Recognition

## Main Pattern

**Monotonic deque over prefix sums.** Reduce a subarray-sum question to a query over pairs of
prefix indices, then maintain the set of *still-useful* left boundaries as a deque whose
prefix values increase — appending at the back, evicting dominated candidates from the back,
and retiring consumed candidates from the front.

## What clues should make me think of it?

- **"Subarray sum" together with "negative values allowed."** That combination is the
  signature. It says "prefix sums, yes; sliding window, no."
- The condition is an **inequality with a threshold** (`>= k`, `<= k`) rather than an
  equality — so you need order, not a hash map.
- You want an **extremal length or an extremal index** subject to a range-sum condition, so
  candidates can be compared pairwise and one of each pair is provably dominated.
- You can articulate a **domination rule**: "candidate A is worse than candidate B on *both*
  axes simultaneously." If you can state such a rule, you can prune to a monotonic sequence,
  and monotonic sequence + append/evict/consume = deque.

## When should I NOT use this pattern?

- When the array is **non-negative**. Then prefix sums are monotone, the classic two-pointer
  window works, and it is O(1) space instead of O(n) — see LC 209. Using a deque there is
  over-engineering.
- When the condition is an **exact equality** on the sum. Then a hash map of prefix values is
  simpler and handles negatives fine — see problem 129 and LC 560.
- When you need **arbitrary order-statistics** over the candidate set, not just "the best
  surviving one". Domination pruning throws away information; if later queries might need a
  discarded candidate, you need a real ordered structure (sorted list, Fenwick tree, segment
  tree) instead.
- When there is **no domination rule**, i.e. every candidate could still win for some future
  query. Then nothing can be pruned and the deque has no advantage.

## Related pattern

- **Minimum Size Subarray Sum (LC 209)** — the same question with non-negative values. Solve
  it first; the contrast is the clearest way to understand what negatives cost you.
- **Sliding Window Maximum (LC 239)** — problem 038 in this list — the other canonical
  monotonic deque. There the deque holds *values* and evicts by *index age*; here it holds
  *prefix indices* and evicts by *use*. Same machine, different eviction rules, and knowing
  both is what makes the pattern feel like a tool rather than a trick.
- **Constrained Subsequence Sum (LC 1425)** — a monotonic deque used to maintain a sliding
  maximum over a DP array; the natural next step after this problem.
- **Subarray Sum Equals K (LC 560)** and **Count Number of Nice Subarrays (problem 129)** —
  the equality-flavoured cousins, where a hash map replaces the deque.

---

# 20. Interview Follow-Ups

**"What if all values were non-negative?"**
Then prefix sums are non-decreasing, the window's shrink rule becomes sound, and the answer
is the standard two-pointer: grow `right`, then shrink `left` while the sum still reaches `k`,
recording the length each time. O(n) time and **O(1)** space — better than this solution,
because you no longer need to remember old candidates at all. That is exactly LC 209.

**"What if I asked for the *longest* subarray with sum at least `k`?"**
The objective flips, so the pruning flips: now I want the **smallest** valid `i` for each `j`,
so a candidate is only useful if its prefix is a running minimum. Build the prefix-minimum
stack left to right (strictly decreasing prefix values), then scan `j` from the **right** and
pop from the top while `prefix[j] - prefix[top] >= k`, recording `j - top`. Still O(n), but
note that the deque becomes a stack and the sweep direction reverses — a good sanity check
that you understand why the original pops in the direction it does.

**"Return the subarray, not the length."**
Keep `best_start` alongside `best`: whenever `j - candidates[0]` improves `best`, also store
`candidates[0]`. The answer is `nums[best_start : best_start + best]`. No complexity change.

**"Shortest subarray with sum at least `k` and at most `L` elements."**
Add a third eviction rule, borrowed from *Sliding Window Maximum*: before the front loop, also
pop from the front while `candidates[0] < j - L`, since those left boundaries are now too far
away to be legal. The two front rules coexist because both only ever remove from the front.

**"Can you do it in O(1) extra space?"**
Not that I know of. The prefix array can be replaced by a running sum, but the deque genuinely
needs to remember up to `n` candidates in the worst case (a strictly increasing array where
`k` is never reached evicts nothing). I would say so plainly rather than guess.

**"Why not a heap?"**
A min-heap on prefix values gives you the smallest prefix, but the smallest is not necessarily
the *largest index* satisfying the threshold, and a heap cannot remove dominated interior
elements — so it does not answer the query we actually need. It can be made to work
(pop-while-valid, lazily), but the argument is messier than the deque's, and it is O(n log n).

**"What about overflow?"**
Sums reach `|nums[i]| × n = 10^10`, which needs 64 bits. Python is fine; in C++/Java the
prefix array must be `long long`/`long`, and forgetting that is a wrong answer, not a crash.

**"What if `k` could be zero or negative?"**
The algorithm still works unchanged: the front test `prefix[j] - prefix[front] >= k` fires at
the first `j` where any candidate qualifies, and with `k <= 0` that is usually `j = 1`. What
changes is the *intent* — with `k <= 0` a single non-negative element already answers it, so
the interesting cases disappear. Worth confirming the sign of `k` before relying on any of it.

---

# 21. Alternative Optimal Approach

**Binary search on the answer length, with a sliding-window minimum as the feasibility test.**

The observation that makes binary search legal: define `exists(L)` = "there is a subarray of
length **at most** `L` whose sum is at least `k`". This is monotone in `L` — a subarray of
length at most `L` is also of length at most `L + 1` — so the values of `exists` form
`False, False, ..., False, True, True, ..., True` and we can binary search for the boundary.

Checking `exists(L)` in O(n): for each right boundary `j`, we need
`max over i in [j - L, j - 1] of (prefix[j] - prefix[i])`, i.e. `prefix[j]` minus the
**minimum prefix in a sliding window of width `L`**. That is *Sliding Window Maximum* (LC 239 /
problem 038) with the comparison flipped — the same monotonic deque, but evicting by index age
rather than by use.

```python
from collections import deque
from typing import List


class Solution:
    def shortestSubarray(self, nums: List[int], k: int) -> int:
        n = len(nums)

        prefix = [0] * (n + 1)
        for i, x in enumerate(nums):
            prefix[i + 1] = prefix[i] + x

        def exists(length: int) -> bool:
            # Is there a subarray of AT MOST `length` elements with sum >= k?
            window = deque()  # indices into prefix, prefix values increasing
            for j in range(n + 1):
                while window and window[0] < j - length:
                    window.popleft()
                if window and prefix[j] - prefix[window[0]] >= k:
                    return True
                while window and prefix[window[-1]] >= prefix[j]:
                    window.pop()
                window.append(j)
            return False

        low, high, answer = 1, n, -1
        while low <= high:
            mid = (low + high) // 2
            if exists(mid):
                answer = mid
                high = mid - 1
            else:
                low = mid + 1

        return answer
```

- **Time:** **O(n log n)** — `log n` binary-search steps, each running one O(n) window pass
  (each index enters and leaves that deque once per pass).
- **Space:** O(n) for the prefix array and the window deque — no better than the main
  solution.
- **Correctness note:** the eviction `window[0] < j - length` keeps exactly the indices in
  `[j - length, j - 1]`, so the subarrays considered at right boundary `j` have lengths
  `1 .. length`. That "at most" reading is essential — it is what makes the predicate
  monotone in `length` and the binary search valid. A version that tested length *exactly*
  would not be monotone and binary search would be unsound.

**Why the deque solution is still the better answer:** it is a single O(n) pass with no outer
search, and it is the solution the problem is designed to teach. But this one is worth
knowing for two reasons. First, "binary search the answer, then write a feasibility check" is
one of the highest-yield patterns in competitive programming, and this is a clean instance
where the check is itself a known algorithm. Second, if you cannot reconstruct the two pruning
arguments for the deque under pressure, this version is much easier to justify line by line —
and a solution you can prove beats a faster one you cannot.

**A third route, briefly:** keep the prefix values in a sorted container and, for each `j`,
binary search for the largest index whose prefix is `<= prefix[j] - k`. That needs
"max index among all prefixes below a threshold", which is an ordered map plus a Fenwick tree
over positions — O(n log n) with a much heavier constant and considerably more code. Mention
it and move on.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Monotonic deque over prefix sums — the negative-tolerant replacement for a sliding window
**Brute Force:** For every start, extend right until the running sum reaches `k`, then break
**Brute Time:** O(n²) — `n(n+1)/2` extensions when nothing ever reaches `k`
**Bottleneck:** For each right end we rescan every left end, rediscovering at every step that the same left boundaries are permanently useless
**Key Insight:** With `prefix[j] − prefix[i] >= k` the task is "for each `j`, find the largest `i` with `prefix[i] <= prefix[j] − k`"; negatives make `prefix` non-monotone, which is exactly why the expand/shrink window has no valid shrink rule (`[84,−37,32,40,95], k=167` → window says 5, truth is 3)
**Optimal Algorithm:** Deque of indices with increasing prefix values; at each `j`, `while` the front satisfies `>= k` record `j − front` and `popleft`; then `while` the back has `prefix >= prefix[j]` `pop`; then append `j`
**Optimal Time:** O(n) amortised — each index appended once, removed at most once
**Optimal Space:** O(n) — prefix array plus deque
**Invariant:** The deque holds every index that could still be an optimal left boundary, with strictly increasing prefix values, so the front is the unique minimum and a failed front test proves the whole deque fails
**Main Edge Case:** `[84,−37,32,40,95], k=167` → 3 (kills the naive window) and `[1], k=1` → 1 (kills `range(n)` instead of `range(n+1)`)
**Main Coding Trap:** The front pop is a `while`, not an `if` — each successive pop is shorter; `[1,2,6,9,5,−7], k=14` returns 4 instead of 2 if you get this wrong

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`/`.java`
/`.cpp` files, no notebooks. Searches by problem title, by LeetCode slug
(`shortest-subarray-with-sum-at-least-k`), by problem number (862) and by normalised filename
returned nothing.

If an implementation appears later, the five things to check it against are: (a) is it a
sliding window in disguise — run `[84,-37,32,40,95], k=167` and see whether it returns 5,
(b) is the front pop a `while` that actually `popleft`s — run `[1,2,6,9,5,-7], k=14` and see
whether it returns 4, (c) does the main loop run `j` to `n` inclusive — run `[1], k=1`,
(d) is the sentinel strictly greater than `n` — run `[1,1,1], k=3`, and (e) does it use
`collections.deque` rather than a list with `pop(0)`, which would keep every answer correct
while quietly being O(n²).
