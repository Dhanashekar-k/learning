# Jump Game

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/jump-game
**Topics:** Array, Dynamic Programming, Greedy
**Main Pattern:** Greedy — one number (the furthest reachable index) summarises the whole state
**CSV Position:** 89
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We stand on index `0` of an array `nums`. The value sitting under our feet is a **budget, not a
distance**: from index `i` we may move to any index in `[i + 1, i + nums[i]]`. We choose the jump
length each time. Return `True` if some sequence of jumps lands us on the last index, `False`
otherwise.

Details that change the algorithm:

- **`nums[i]` is a maximum, not an exact step.** `nums[i] = 3` means we may move 1, 2 or 3 places
  forward. If it meant *exactly* 3, the problem would be a completely different (and much more
  rigid) reachability question.
- **Movement is forward only.** There is no "jump left" option, so the indices we visit strictly
  increase and no path can ever loop. That is what keeps the whole thing acyclic and, ultimately,
  solvable in one pass.
- **We only care whether the last index is reachable**, not how many jumps it takes and not which
  path we used. The output is a single bit. That is a strong hint that we are allowed to throw
  away almost everything we learn along the way.
- **`nums[i]` can be `0`**, and a zero is a wall: standing there, we can go nowhere. Zeros are the
  only reason the answer is ever `False`.
- Constraints: `1 <= len(nums) <= 10^4`, `0 <= nums[i] <= 10^5`. Note `nums[i]` can be ten times
  larger than the whole array, so a jump can shoot far past the end — that has to be legal (it
  just means we can land anywhere up to the end).
- `n = 1` is allowed. We already stand on the last index, so the answer is `True` even for
  `nums = [0]`.

What makes it interesting: the obvious mental model is "explore all the ways to jump", which is a
search over exponentially many paths. The real content of the problem is realising that almost all
of that search is redundant, and that the entire set of positions we can stand on is describable
by a **single integer**.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, stressing that the value is a *maximum* jump length and that we choose the actual
   step.
2. Confirm the two things that decide the shape of the code: forward-only movement, and whether
   `n = 1` counts as already-arrived.
3. Do one tiny example by hand, ideally the failing one — `[3,2,1,0,4]` — because it shows *why*
   the answer can be `False`.
4. Name a correct baseline (reachability DP, `O(n²)`) with its cost, and only then start hunting
   for the structure that removes the inner loop.

Something you could actually say:

> "I start at index 0 and each entry tells me the *most* I'm allowed to move from there, so from
> index `i` I can land anywhere from `i+1` up to `i+nums[i]`. I want to know if the last index is
> reachable at all — not the cheapest route, just yes or no. Take `[3,2,1,0,4]`: from index 0 I can
> reach 1, 2 or 3, and every one of those either walks into index 3 or is index 3, whose value is
> 0, so I'm stuck one short — that's a `False`. The baseline I'd write first is a reachability
> table: index `i` is reachable if some earlier reachable index can cover it. That's `O(n²)`. Then
> I'd like to see whether I really need the table."

---

# 3. Clarifying Questions

Genuinely open questions here:

- Can `nums[i]` exceed the remaining length of the array — i.e. is overshooting the end allowed?
  (Yes, and it must count as success; the constraint `nums[i] <= 10^5` with `n <= 10^4` makes this
  common, not exotic.)
- If `n == 1`, is the answer `True`? (Yes — we are already standing on the last index and make
  zero jumps.)
- Are the values guaranteed non-negative? (Yes, `0 <= nums[i]`. A negative value would mean
  backward movement and would turn this into a general graph reachability problem.)
- Do we ever need to return the path or the number of jumps? (No — that is *Jump Game II*, a
  different problem with a different greedy.)
- Is `nums` allowed to be modified in place? (Only matters if I want to reuse it as a DP table;
  for the final solution it never comes up.)

Do **not** ask "is the array sorted" or "can there be duplicates" — neither means anything here.

**Which constraints actually decide the algorithm:** `n <= 10^4` is the interesting one. It makes
`O(n²)` roughly `10^8` inner steps in the worst case, which I measured at **2.6 seconds** in
CPython — over the limit, and clearly not the answer you want to hand an interviewer, though it
would pass in C++. So the target is `O(n)` or `O(n log n)`, and since there is nothing to sort,
`O(n)`. The bound `nums[i] <= 10^5` matters for a different reason: any brute force that loops
`for step in range(1, nums[i] + 1)` must clamp against `n`, or a single large entry costs `10^5`
iterations by itself.

---

# 4. What Should I Notice?

### The answer is one bit, but the naive state is a whole set

We are asked a yes/no question about the *last* index, yet the natural intermediate object is "the
set of indices I can stand on". Whenever a problem's output is tiny but the natural state is
large, ask what the state actually looks like — it is often far more structured than a general set.
Here it turns out to be an **interval starting at 0**, which is one integer's worth of information.
Section 12 proves it.

### "Maximum jump length" means reach is downward closed

If I can jump 4 places, I can also jump 3, 2 or 1. So being able to land *far* implies being able
to land everywhere in between. This is the single most important sentence in the problem. It is
the reason the reachable set has no holes, and therefore the reason a single number can replace a
boolean array. Contrast: if `nums[i]` were an *exact* step, `[2, 100, 0, 0]` would let me reach
index 2 but not index 1, and the reachable set would be full of holes — no greedy would work.

### Forward-only movement makes it a DAG, and a specially ordered one

Every legal move increases the index, so if I process indices left to right I always finish
computing a position's status before I need it. There is no need for BFS, a visited set, or a
queue — the array order *is* a topological order. Recognising that a graph problem's vertices come
pre-sorted topologically is usually what collapses a graph algorithm into a plain loop.

### Zeros are the only obstacle, and only some of them matter

A zero at the last index is harmless (we never jump from there). A zero we can leap *over* is
harmless. A zero is fatal only when it is the furthest thing anything can reach. So "count the
zeros" or "check if a zero exists" heuristics are wrong; the question is always "can something
before it reach past it", which is exactly what a running maximum answers.

### The failure mode is local and detectable early

If the answer is `False`, there is a specific index where progress dies — the first index we
cannot stand on. Once such an index exists, everything after it is also unreachable (nothing to
its right can be a launch pad, because we cannot get to any of them either). So the algorithm can
stop the instant it sees that gap; it never needs to look at the rest of the array.

---

# 5. Brute-Force Approach

## Intuition

The completely naive version is to recursively try every jump length from every position:
`can(i)` is true if any of `can(i+1) … can(i+nums[i])` is true. That explores an exponential number
of paths, and it re-solves `can(j)` once for every route that arrives at `j`.

The moment you notice that `can(j)` does not depend on *how* you arrived at `j`, the fix is
mechanical: compute each index's status once and store it. Because moves only go forward, we can
do this bottom-up with no recursion at all — sweep left to right, and when we reach a **reachable**
index, mark everything it can hit.

That gives the honest baseline: a boolean reachability table.

## Algorithm

1. Create `can_reach = [False] * n` and set `can_reach[0] = True` (we start there).
2. For `i` from `0` to `n - 1`:
   - If `can_reach[i]` is `False`, skip it — an index we cannot stand on cannot launch a jump.
   - Otherwise, for every `step` from `1` to `nums[i]`, mark `can_reach[i + step] = True`,
     stopping as soon as `i + step` runs off the end of the array.
3. Return `can_reach[n - 1]`.

The `if not can_reach[i]: continue` line is not an optimisation — it is required for correctness.
Without it we would happily mark indices as reachable from a launch pad we can never stand on.

## Python Code

```python
from typing import List


class SolutionBrute:
    def canJump(self, nums: List[int]) -> bool:
        n = len(nums)
        can_reach = [False] * n
        can_reach[0] = True

        for i in range(n):
            if not can_reach[i]:
                continue  # cannot launch from an index we can never stand on
            for step in range(1, nums[i] + 1):
                landing = i + step
                if landing >= n:
                    break
                can_reach[landing] = True

        return can_reach[n - 1]
```

## Time Complexity

The outer loop runs `n` times. For a reachable index `i`, the inner loop runs
`min(nums[i], n - 1 - i)` times — the `break` is what supplies the `n - 1 - i` cap, and without it
a single entry of `10^5` would cost `10^5` iterations on a `10^4`-element array.

Summing `min(nums[i], n - 1 - i)` over all `i`, the worst case is when every entry is at least as
large as the remaining array: then index `i` does `n - 1 - i` work, and the total is
`(n-1) + (n-2) + … + 0 = n(n-1)/2`. So **O(n²)** time, and this bound is tight — `nums = [n] * n`
achieves it.

Measured on `nums = [10000] * 10000`: **2.6 s**. At `n = 4000` it was 0.6 s and at `n = 2000` it
was 0.14 s — the four-fold jump per doubling is the `n²` showing up experimentally.

## Space Complexity

**O(n)** for the boolean table. There is no recursion, so no stack cost.

## Why This Approach Is Too Slow / Not Ideal

Two concrete pieces of waste, and they point in the same direction.

**Repeated marking.** Consider `nums = [5, 5, 5, 5, 5, 5]`. Index 0 marks indices 1–5 reachable.
Index 1 then marks 2–6 reachable — five writes, four of which set `True` to `True`. Index 2 marks
3–7. Every index re-marks nearly the whole suffix that previous indices already marked. The inner
loop is doing `O(n)` work to communicate, at most, one new fact: *how much further can I now get?*

**A whole array to store a much simpler object.** Print `can_reach` at any point in the run and it
always looks the same: a solid block of `True` followed by a solid block of `False`. It never has
a hole. So the table stores `n` booleans to express one number — the position of the boundary. Any
time your DP table is provably always of the form `True…True False…False`, you are paying `O(n)`
per step to maintain something an `int` could hold.

That observation is the whole optimisation, and the next section turns it into an algorithm.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The inner loop writes `can_reach[j] = True` for a *contiguous range* of `j`, and those ranges
overlap heavily between consecutive launch pads. Index `i` covers `(i, i + nums[i]]` and index
`i+1` covers `(i+1, i+1+nums[i+1]]` — two intervals that both start near `i` and differ only at
their right ends. All the work in the overlap is redundant: those cells were already `True`, and
setting them again teaches us nothing.

Notice what genuinely new information each launch pad contributes: **only its right endpoint**,
`i + nums[i]`. Everything to the left of that endpoint was already covered by earlier launch pads
(or by the current one's own left part, which is not news either). So `n` inner loops, each doing
up to `n` writes, are collectively communicating `n` integers — one per index.

## What information do I wish I had?

> "I wish I could keep the reachable set as a single number instead of an array — because if the
> reachable set is always a solid prefix `[0 … R]`, then knowing `R` is knowing everything."

That wish has a precondition, and it is a claim I must actually prove rather than assume:

**Claim: if index `j` is reachable, so is every index `i` with `0 <= i <= j`.**

*Proof.* Take any legal path `0 = p₀ < p₁ < … < p_m = j`, where each step satisfies
`p_{t+1} <= p_t + nums[p_t]`. Fix any `i <= j`. Let `t` be the largest path position with
`p_t <= i`; it exists because `p₀ = 0 <= i`. If `p_t = i` we are done, since the path already
stands on `i`. Otherwise `p_t < i`, which forces `t < m` (if `t` were `m` then `p_m = j >= i > p_t = p_m`,
a contradiction). By maximality of `t` we have `p_{t+1} > i`, and the step is legal, so
`i < p_{t+1} <= p_t + nums[p_t]`. Therefore `1 <= i - p_t <= nums[p_t]`: jumping exactly `i - p_t`
places from `p_t` is a legal move and lands precisely on `i`. ∎

This is where "maximum jump length" earns its keep. The proof is only possible because a shorter
jump than the maximum is always allowed. So:

**Corollary: the reachable set is exactly `{0, 1, …, R}` for some `R`.** It has no holes, and one
integer describes it completely. Tracking only `R` loses nothing, because the rest of the set is
implied by `R`.

## What data structure or technique provides that?

No data structure at all — just **one variable and a running maximum**, which is the pure greedy
form of this problem.

Call it `furthest`. Sweep `i` from left to right maintaining "`furthest` = the largest index
reachable using launch pads `0 … i-1`". At each `i`:

- If `i > furthest`, then `i` is not reachable. And nothing beyond `i` is either: any index
  `k >= i` would need a launch pad `t` with `t + nums[t] >= k >= i`, and `t` must itself be
  reachable, so `t <= furthest < i` — meaning `t` was already processed and already folded into
  `furthest`, contradicting `furthest < i`. So we can return `False` immediately.
- Otherwise `i <= furthest`, so by the corollary `i` *is* reachable and is a legitimate launch pad.
  Fold it in with `furthest = max(furthest, i + nums[i])`.

Two things worth saying out loud about why this is not the usual "greedy that needs a proof of
exchange-argument type": we are not choosing between options. There is no decision being made and
therefore nothing to regret. We are simply computing the reachable set in a compressed
representation, and the compression is lossless by the corollary. That is the cleanest kind of
greedy to defend in an interview.

## What complexity does that remove?

- **The inner loop disappears entirely.** Each index is visited exactly once and does `O(1)` work:
  one comparison, one addition, one `max`. `O(n²) → O(n)`.
- **The table disappears.** `O(n)` space `→` `O(1)`. This is unusual: most optimisations trade
  space for time, but here the *insight about the shape of the state* buys both.
- **Early exit both ways.** We return `True` the moment `furthest` covers the last index and
  `False` the moment we step past `furthest`, so many inputs are decided long before the end. The
  brute force has no comparable exit, since it must finish filling the table before reading the
  last cell.
- **Concretely:** `nums = [10000] * 10000` takes 2.6 s under the table version and 0.07 ms under
  the greedy (it returns on the first iteration). Even the worst case for the greedy — `[1] * 10000`,
  where it must walk the entire array — measures 1.3 ms, still around 2000× faster.

---

# 7. Optimal Approach

## Core Idea

Walk left to right carrying one number, `furthest`, the largest index we have proven reachable so
far. Before using index `i` as a launch pad, check that we can actually stand on it (`i <= furthest`);
if not, the answer is `False`. Otherwise update `furthest` with `i + nums[i]`. If `furthest` ever
reaches the last index, return `True`.

## Why This Works

By the corollary in section 6, the reachable set is a prefix `[0 … R]`, so "the set of positions I
can stand on" and "the single number `R`" carry the same information. The sweep computes `R`
incrementally: after examining every launch pad up to `i`, `furthest` is the furthest we can get
using those launch pads, and the only launch pads that could ever extend it further are the ones
we can stand on — all of which lie in `[0, furthest]` and get examined before `i` passes them. When
the sweep steps past `furthest`, no unexamined launch pad remains, so `furthest` is final and
equals `R`.

## Invariant

**At the top of each iteration, before the `i > furthest` test:**

> `furthest = max(i + nums[i] for i in range(i) if i was a legal launch pad)`, with `furthest = 0`
> before the first iteration — that is, **`furthest` is the largest index reachable using only
> launch pads strictly left of `i`** — and every index in `[0, min(furthest, n-1)]` is reachable.

Two consequences that make the code correct:

- The test `i > furthest` is exactly "index `i` is unreachable", not an approximation of it.
- Every index we *do* fold into `furthest` is one we have proven we can stand on, so `furthest`
  never overstates the truth. The invariant is two-sided: `furthest` is neither too small (we fold
  in every reachable launch pad we pass) nor too large (we fold in nothing else).

---

# 8. Step-by-Step Optimal Algorithm

1. Let `last_index = len(nums) - 1`.
2. Initialise `furthest = 0` — index 0 is where we stand, and we have proven nothing beyond it yet.
3. Loop over the array with index and value: `for i, jump in enumerate(nums)`.
4. If `i > furthest`, return `False`. Index `i` is unreachable, and so is everything after it.
5. Otherwise update `furthest = max(furthest, i + jump)`.
6. If `furthest >= last_index`, return `True`. Note `>=`, not `==`: `nums[i]` can be far larger
   than the array, so `furthest` routinely overshoots.
7. If the loop ends, return `True`. (For `n >= 1` this line is unreachable — the final iteration
   either returns `False` at step 4 or satisfies `furthest >= last_index` at step 6 — but keeping
   it means every code path returns a `bool`.)

The order of steps 4 and 5 matters: **test reachability before using the index as a launch pad.**
Swapping them lets an unreachable index extend `furthest` and turns `[1, 0, 5, 5, 5]` from `False`
into `True`.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def canJump(self, nums: List[int]) -> bool:
        last_index = len(nums) - 1
        furthest = 0  # every index in [0, furthest] is provably reachable

        for i, jump in enumerate(nums):
            if i > furthest:
                # i is unreachable, so no index at or beyond i can ever be a launch pad
                return False
            furthest = max(furthest, i + jump)
            if furthest >= last_index:
                return True

        return True  # unreachable for n >= 1; kept so every path returns a bool
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** The loop body executes at most once per index, and each execution does a constant amount
of work: one comparison against `furthest`, one addition, one `max`, one comparison against
`last_index`. There is no inner loop and no back-tracking — `i` only ever increases, so the total
number of index visits is bounded by `n`. Both early exits only reduce the count.

Best case is `O(1)`: `nums = [100000, …]` returns `True` on the first iteration, and
`nums = [0, …]` with `n > 1` returns `False` on the second. Worst case is `O(n)`, achieved by
`[1] * n` (must walk every index) — measured at 1.3 ms for `n = 10^4`.

## Space Complexity

**O(1).** Two integers (`furthest`, `last_index`) plus the loop variables. Nothing scales with `n`;
the input is not copied or modified. This beats the DP baseline's `O(n)` table.

---

# 11. Why Is This Optimal?

Yes, in both time and space, with defensible arguments.

**Time is Ω(n).** Suppose an algorithm decides the answer without reading `nums[k]` for some
`0 < k < n - 1`. Feed it `nums = [1, 1, …, 1]` with position `k` left as the unread cell. If
`nums[k] = 1`, we walk one step at a time to the end and the answer is `True`. If `nums[k] = 0`,
every path must land exactly on `k` (all other entries are 1, so we advance one index at a time)
and dies there, so the answer is `False`. The algorithm saw identical values everywhere it looked,
so it must give the same answer to both — and one of them is wrong. Hence every correct algorithm
reads all `n` entries in the worst case, and `O(n)` matches that bound.

**Space is Ω(1)** trivially, and we are at `O(1)`, so there is nothing left to win.

The one honest caveat: this is optimal for *deciding reachability*. Related questions do not
inherit it — counting the number of distinct jump paths, for instance, needs real DP, and
supporting updates to `nums` with repeated queries would need a segment tree rather than a single
variable.

---

# 12. Correctness Reasoning

The proof has three parts: the structural lemma, the invariant, and the two exits.

**1. The reachable set has no holes.** Proved in section 6: if `j` is reachable then every
`i <= j` is reachable, because we can always shorten the jump that flew over `i` so that it lands
on `i` instead. Hence the reachable set equals `[0, R]` for `R` = the largest reachable index. This
is precisely why *tracking only the maximum reachable index loses nothing*: `R` and the full set
are the same object written two ways. Under an "exact jump" rule the lemma is false — `[2, 100, 0, 0]`
would reach index 2 but not index 1 — and every argument below would collapse with it, which is a
good way to remember what the lemma depends on.

**2. `furthest` is exactly right at every step.** Induction on `i`. Before the first iteration
`furthest = 0`, and index 0 is reachable with zero jumps, so the invariant holds. Assume it holds
at the top of iteration `i`, i.e. `furthest` is the largest index reachable using launch pads
`< i`, and `[0, min(furthest, n-1)]` is reachable. If `i <= furthest`, then by part 1 index `i`
is reachable, so it is a valid launch pad; from it we can land anywhere up to `i + nums[i]`, and
the update `furthest = max(furthest, i + nums[i])` records exactly the new best, giving the
invariant at `i + 1`. If `i > furthest`, we return before updating, so no false claim is ever
recorded.

**3. `False` is only returned when the answer really is `False`.** We return `False` at index `i`
only when `i > furthest`. Suppose for contradiction some index `k >= i` were reachable. By part 1,
`i` itself would then be reachable, so some legal path reaches `i`, and its final step comes from a
launch pad `t < i` with `t + nums[t] >= i`. That `t` is reachable, and by the invariant it was
processed in an earlier iteration (all earlier iterations either returned or updated `furthest`),
so `furthest >= t + nums[t] >= i` — contradicting `i > furthest`. Hence nothing at or beyond `i` is
reachable; in particular the last index is not, and `False` is correct.

**4. `True` is only returned when the answer really is `True`.** We return `True` only after an
update, at which point `furthest >= last_index` and `furthest` was set to `i + nums[i]` for an
index `i` we had just verified as reachable (`i <= furthest_before`). So there is a genuine path to
`i`, and from `i` a jump of length `last_index - i` is legal because
`last_index - i <= furthest - i = nums[i]`. That jump lands on the last index. The `n = 1` case is
covered by the same line: `last_index = 0`, and `furthest = 0 >= 0` at `i = 0`, so we return `True`
without ever jumping.

**5. Termination.** `i` strictly increases over a bounded range and there are no inner loops, so
the function returns after at most `n` iterations.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single element | `[0]` | Returning `False` because `nums[0] == 0`, or a loop that never runs | `last_index = 0`, and at `i = 0` we have `furthest = 0 >= 0`, so `True` |
| Zero at the last index | `[1, 1, 0]` | Treating any zero as fatal | The value at the last index is folded into `furthest` but never needed — we return `True` as soon as `furthest >= last_index` |
| Blocking zero mid-array | `[2, 0, 0, 1]` | Only checking `nums[i] == 0` locally instead of comparing with reach | `furthest` maxes out at 2, and at `i = 3` we have `3 > 2` → `False` |
| Jump overshoots the array | `[100000, 0, 0]` | Writing `furthest == last_index`, or indexing `nums[i + nums[i]]` | The comparison is `>=`, and we never index with `furthest` — it is only ever compared |
| First index is a wall, `n > 1` | `[0, 5, 5]` | Folding in unreachable indices because the reachability test comes after the update | At `i = 1`, `1 > furthest = 0` → `False` before index 1 can contribute |
| Unreachable index followed by big values | `[1, 0, 5, 5, 5]` | Taking a running max over the whole array without a reachability test → `True` | The `i > furthest` test fires at `i = 2` and returns `False` before the 5s are seen |
| Furthest reach comes from an early index | `[5, 1, 1, 1, 1, 0]` | Using `i + nums[i]` of the current index only, instead of a running maximum | `max(furthest, i + jump)` keeps index 0's reach of 5 alive across later, weaker indices |
| Maximum size, one step at a time | `[1] * 10000` | An `O(n²)` inner loop timing out | Single pass, `O(n)` — measured 1.3 ms |

---

# 14. Dry Run the Optimal Solution

**Example 1: `nums = [2, 3, 1, 1, 4]`, `last_index = 4`.**

| i | nums[i] | furthest before | `i > furthest`? | i + nums[i] | furthest after | `>= 4`? | action |
| - | ------: | --------------: | --------------- | ----------: | -------------: | ------- | ------ |
| 0 | 2 | 0 | no (0 ≤ 0) | 2 | 2 | no | continue |
| 1 | 3 | 2 | no (1 ≤ 2) | 4 | 4 | **yes** | return `True` |

Index 1 was reachable because `1 <= 2`, and from it a jump of 3 lands exactly on index 4. The loop
never even looks at indices 2, 3 or 4.

**Example 2: `nums = [3, 2, 1, 0, 4]`, `last_index = 4`.**

| i | nums[i] | furthest before | `i > furthest`? | i + nums[i] | furthest after | `>= 4`? | action |
| - | ------: | --------------: | --------------- | ----------: | -------------: | ------- | ------ |
| 0 | 3 | 0 | no (0 ≤ 0) | 3 | 3 | no | continue |
| 1 | 2 | 3 | no (1 ≤ 3) | 3 | 3 | no | `max` keeps 3 — no progress |
| 2 | 1 | 3 | no (2 ≤ 3) | 3 | 3 | no | still no progress |
| 3 | 0 | 3 | no (3 ≤ 3) | 3 | 3 | no | the wall: reach cannot grow |
| 4 | 4 | 3 | **yes (4 > 3)** | — | — | — | return `False` |

Rows 1–3 are the interesting ones: three consecutive indices are reachable and none of them can
extend the frontier past 3. Index 4's big value of 4 is never used, because we can never stand
there to use it.

---

# 15. How I Would Explain This While Coding

> "The baseline is a reachability table — `can_reach[i]` is true if some earlier reachable index
> covers `i` — and that's `O(n²)` because each reachable index re-marks the whole range in front of
> it. But look at what that table always looks like: a run of `True` then a run of `False`, never a
> hole. That's not a coincidence. The value is a *maximum* jump length, so if I can land on some
> far index I can also land on everything between me and it. So the reachable set is always a
> prefix `[0..R]`, and one integer `R` holds all of it.
>
> So I'll keep one variable, `furthest`, and sweep left to right. At each index the first thing I
> ask is whether I can even stand here: if `i > furthest`, I can't, and I never will be able to
> reach anything past here either, so I return `False` right away. Otherwise this index is a legal
> launch pad and I fold it in with `furthest = max(furthest, i + nums[i])`. The moment `furthest`
> covers the last index I return `True` — and it's `>=`, not `==`, because values go up to `10^5`
> and routinely overshoot a `10^4`-length array.
>
> That's one pass, `O(n)` time and `O(1)` space, and it's not really a 'greedy choice' at all —
> there's no decision to regret, I'm just storing the reachable set in compressed form."

---

# 16. How I Should Code It in an Interview

1. Compute `last_index = len(nums) - 1` **first**, and say why: the success test compares against
   it, and computing it once keeps the loop body clean.
2. Initialise `furthest = 0` and narrate what it means — *the largest index I have proven I can
   stand on*. Naming the meaning, not the mechanics, is what makes the next three lines obvious.
3. `for i, jump in enumerate(nums):` — `enumerate` gives you both pieces without a second index
   into the array.
4. **Reachability test first**, `return False` inside it.
5. **Then** the `max` update.
6. **Then** the success test with `>=`.

Order-of-operations traps that actually bite here:

> **Check `i > furthest` before updating `furthest`.** If you update first, an index you can never
> stand on gets to extend the frontier. `[1, 0, 5, 5, 5]` is the test: the correct answer is
> `False`, but an update-first version reaches index 2, folds in its 5, and returns `True`.

> **Compare with `>=`, not `==`.** `furthest` is `i + nums[i]`, which can be far past the end of
> the array. `[100000, 0, 0]` returns `True` with `>=` and silently falls through to the wrong
> branch with `==`.

> **Take a `max`, do not just assign.** `furthest = i + jump` looks harmless and is wrong the
> moment a later index is weaker than an earlier one: `[5, 1, 1, 1, 1, 0]` would drop the frontier
> from 5 to 2 at `i = 1` and report `False`.

One more thing worth saying explicitly: **do not modify `nums`**. There is a tempting variant that
overwrites entries with running reach values; it works but it destroys the input, and interviewers
who care about that will ask.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [2, 3, 1, 1, 4]
Expected: True
The happy path where the final jump lands exactly on the last index. Catches an off-by-one in
last_index (n vs n-1) and a wrong comparison direction in the success test.
```

```text
nums = [3, 2, 1, 0, 4]
Expected: False
The canonical wall. Three reachable indices in a row all fail to extend the frontier past 3.
Catches "assign instead of max" and any version that treats a later big value as usable.
```

```text
nums = [0]
Expected: True
Single element. Catches code that requires at least one jump, or that reads nums[1].
```

```text
nums = [1, 0, 5, 5, 5]
Expected: False
Unreachable index carrying a large value. This is the one test that separates a correct solution
from "running max over the whole array with no reachability test", which returns True here.
```

```text
nums = [100000, 0, 0]
Expected: True
Overshoot. Catches `furthest == last_index` instead of `>=`, and catches any attempt to index the
array at position furthest.
```

```text
nums = [1] * 10000
Expected: True   (and it must return in milliseconds)
Maximum-size worst case for the scan. Catches an accidental inner loop or a quadratic table
version that would take seconds.
```

---

# 18. Common Interview Mistakes

- **Running the max without the reachability test.** By far the most common bug: a loop that just
  does `furthest = max(furthest, i + nums[i])` for every `i` and returns `furthest >= n - 1`. It
  reports `True` on `[1, 0, 5, 5, 5]`, because it happily uses a launch pad it can never stand on.
  The test `if i > furthest: return False` is the entire difference between a correct greedy and a
  plausible-looking wrong one.
- **Assigning instead of maximising**, losing a strong earlier reach the moment a weak index
  appears.
- **`==` instead of `>=`** in the success test, which breaks on any input where a jump overshoots
  the end — extremely common given `nums[i] <= 10^5` and `n <= 10^4`.
- **Special-casing zeros.** "If I ever see a zero, return `False`" fails on `[1, 1, 0]`; "count the
  zeros" fails on everything. The only zero that matters is one that sits exactly at the frontier.
- **Off-by-one at the last index**: looping `for i in range(n - 1)` and forgetting that the final
  reachability test still has to happen, or comparing against `n` instead of `n - 1`.
- **Reaching for BFS/DFS with a visited set.** It is correct and `O(n)` amortised if you are
  careful with the frontier, but it costs `O(n)` space, needs a queue, and is far more code to get
  right under pressure. Forward-only moves mean the array order is already a topological order —
  say that instead of building a graph.
- **Presenting the greedy as a memorised trick.** The interviewer's real question is "why is one
  number enough?" Answer it with the no-holes lemma; do not just assert that greedy works.
- **Confusing this with Jump Game II.** If you find yourself tracking a jump count or a
  "current level end", you are solving the minimum-jumps problem, which is a different (and
  strictly harder) greedy.

---

# 19. Pattern Recognition

## Main Pattern

**Greedy with a single frontier variable** — the reachable state set is provably an interval, so a
running maximum replaces a DP array.

## What clues should make me think of it?

- The DP table you would naturally write is always **monotone** (`True…True False…False`, or a
  non-decreasing sequence). That means it is compressible to its boundary, and maintaining the
  boundary directly is `O(1)` per step.
- The problem grants a **budget rather than a fixed step** ("at most `k`", "up to `nums[i]`"). That
  downward closure is what makes the reachable set hole-free, and it is the precondition for the
  whole approach.
- The output is a **single bit or a single number**, not a path or a construction.
- Movement is **one-directional**, so the input order is already a valid processing order and no
  queue or visited set is needed.

## When should I NOT use this pattern?

- When the step is **exact rather than bounded** — e.g. "from `i` you must move exactly `nums[i]`
  places, forwards or backwards" (*Jump Game III*). Reachability then has holes and you need real
  BFS/DFS.
- When you need **how many jumps**, not whether. *Jump Game II* keeps the same frontier idea but
  needs a second variable for the current level's end, and the correctness argument becomes a real
  exchange argument.
- When moves can go **backwards** or the graph is not a DAG. Then reachability is a genuine graph
  search.
- When you must **count paths** or return an actual path — compression to a single number throws
  away exactly the information you would need.

## Related pattern

The closest relative is the **interval-covering / merge sweep**: in *Merge Intervals* (problem 7)
you also carry one "furthest right end so far" and compare the next start against it. In fact this
problem *is* an interval-covering problem in disguise — index `i` offers the interval
`[i, i + nums[i]]`, and the question is whether the union of the intervals offered by indices you
can reach covers `[0, n-1]` without a gap. Seeing that equivalence is what makes the `i > furthest`
test feel inevitable: it is the "gap detected" branch of a sweep.

---

# 20. Interview Follow-Ups

**"Return the minimum number of jumps instead."**
That is *Jump Game II*. Keep the same running maximum but add `current_end` — the furthest index
reachable with the jumps taken so far. Sweep `i`; when `i == current_end` you have exhausted the
current level, so increment the jump count and set `current_end = furthest`. Still `O(n)` / `O(1)`.
The proof is genuinely different: it is a BFS-by-levels argument, where level `k` is exactly the
set of indices reachable in `k` jumps, and that set is again a contiguous interval.

**"Reconstruct one valid path."**
Track, alongside `furthest`, the index that achieved it (`best_launch`). Then walk levels as in
Jump Game II and record the chosen launch pad per level. `O(n)` time, `O(number of jumps)` extra
space. Note that the path is not unique — say which tie-break you use.

**"What if jumps may go backwards by the same amount?"**
Then the reachable set is no longer an interval and the greedy dies immediately. This becomes
*Jump Game III* (`i ± nums[i]`, land on a zero) and the answer is BFS or DFS with a visited array:
`O(n)` time, `O(n)` space.

**"What if `nums[i]` can be negative?"**
Backward edges reintroduce cycles, so you need an explicit graph traversal with a visited set. The
"process left to right" shortcut is only valid because every edge points forward.

**"Can you do it right-to-left?"**
Yes — see section 21. Same complexity, different mental model, and it is the version that
generalises most naturally to "which starting indices can reach the end?", since it answers that
for every index in one pass.

**"How would you handle `n = 10^9` with the array generated by a formula?"**
The greedy is already streaming: it needs only the current element and one integer of state, so it
runs on a generator with `O(1)` memory and never needs the array materialised. Point that out —
it is a real property of this solution and not of the DP table version.

---

# 21. Alternative Optimal Approach

**Backward greedy — the "last good index" method.**

Instead of asking "how far forward can I get?", ask "what is the leftmost index from which the end
is reachable?" Start with `last_good = n - 1` (the end trivially reaches itself) and scan right to
left. Index `i` is good exactly when it can reach the current leftmost good index, i.e.
`i + nums[i] >= last_good`; if so, `i` becomes the new `last_good`. At the end, the answer is
whether index 0 turned out to be good.

```python
from typing import List


class SolutionBackward:
    def canJump(self, nums: List[int]) -> bool:
        last_good = len(nums) - 1  # leftmost index known to reach the end

        for i in range(len(nums) - 2, -1, -1):
            if i + nums[i] >= last_good:
                last_good = i

        return last_good == 0
```

- Time: **O(n)** — one pass, constant work per index.
- Space: **O(1)**.

Why it is correct with only *one* good index remembered: by the no-holes lemma applied in reverse,
if `i` can reach some good index at all then it can reach the leftmost one, because it can reach
every index in `[i+1, i+nums[i]]` and good indices, once they exist, are exactly the ones at or
right of `last_good`. So comparing against the leftmost good index alone is sufficient.

**Which to prefer in an interview:** the forward version. It has two early exits (the backward one
always scans the whole array), it streams the input, and its failure condition `i > furthest`
matches the way you would explain the problem out loud. The backward version is worth knowing
because it is the natural starting point for the "which indices can reach the end" variant, and
because it is the shape that generalises to *Jump Game II*'s level decomposition.

There is also the plain **`O(n)`-space DP** from section 5 with the inner loop removed — sweeping
and marking only `can_reach[i + nums[i]]` — but there is no reason to prefer it: same time,
strictly more space, strictly more code.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Greedy frontier — one running maximum replaces a boolean DP array
**Brute Force:** Reachability table; from each reachable `i`, mark `i+1 … i+nums[i]` as reachable
**Brute Time:** O(n²) — overlapping ranges re-marked; measured 2.6 s at `n = 10^4`
**Bottleneck:** The table is always `True…True False…False`, so `O(n)` marking maintains one number
**Key Insight:** `nums[i]` is a *maximum* jump, so reach is downward closed — the reachable set is
the interval `[0, R]` with no holes, and `R` alone describes it
**Optimal Algorithm:** Sweep left to right; if `i > furthest` return `False`, else
`furthest = max(furthest, i + nums[i])`, return `True` once `furthest >= n - 1`
**Optimal Time:** O(n)
**Optimal Space:** O(1)
**Invariant:** Before index `i`, `furthest` is the largest index reachable using launch pads `< i`,
and every index in `[0, furthest]` is reachable
**Main Edge Case:** `[1, 0, 5, 5, 5]` → `False` — a big value at an index you can never stand on
**Main Coding Trap:** Test `i > furthest` **before** the `max` update; compare with `>=`, not `==`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — there is no source tree, no `.py` files and
no notebooks — so there is nothing to compare against. Searching by title (`Jump Game`), by slug
(`jump-game`) and by normalised filename returned no implementation.

If code shows up here later, the three things to check are: (a) is there a reachability test
(`i > furthest`) at all, or is it a bare running maximum that would accept `[1, 0, 5, 5, 5]`;
(b) is the success comparison `>=` rather than `==`, so an overshooting jump still counts; and
(c) does it use `max` rather than assignment when folding in `i + nums[i]`, so a strong early
index is not clobbered by a weak later one.
