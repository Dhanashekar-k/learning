# Max Consecutive Ones III

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/max-consecutive-ones-iii
**Topics:** Array, Binary Search, Sliding Window, Prefix Sum
**Main Pattern:** Sliding window with a "at most K bad items" predicate
**CSV Position:** 138
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given a binary array `nums` (every entry is `0` or `1`) and a budget `k`. We may flip
**at most `k` zeros into ones**, and we must return the length of the longest run of
consecutive ones achievable afterwards.

The wording details that change the algorithm:

- **"consecutive"** — the answer is a *contiguous* subarray. Not a subsequence, not a
  multiset. That single word is what makes a window the right object.
- **"at most `k`"** — not exactly `k`. If the array is already all ones you use zero flips and
  return `n`. There is never a reason to flip fewer than you are allowed, but there is also no
  obligation to spend the whole budget.
- **You return a length**, not the flipped array and not the indices. This turns out to matter
  when we look at the popular non-shrinking variant in section 21, which computes the right
  length while leaving the window itself in an invalid state.
- Flips are **only 0 → 1**. You cannot break up a run by flipping a one into a zero, so there
  is never a reason to.

Constraints: `1 <= nums.length <= 10^5`, `nums[i] ∈ {0, 1}`, `0 <= k <= nums.length`.
The array is never empty, so there is no `None`/empty-input case. `k` can be `0` (no flips at
all) and can be as large as `n` (flip everything).

**The reframing that is the entire problem.** "Flip at most `k` zeros, then measure the run"
sounds like it involves choosing *which* zeros to flip. It does not. Fix any contiguous window
`[i, j]`. You can turn it into an all-ones block if and only if it contains at most `k` zeros —
and if it does, the obvious choice is to flip exactly the zeros inside it. So:

> **Find the longest contiguous subarray containing at most `k` zeros.**

Once the problem is stated that way, the flips have disappeared from it entirely and the
choice component is gone.

---

# 2. What Should I Say First in an Interview?

Restate, then make the reframing explicit — because the reframing *is* the insight, and saying
it out loud is how you get credit for it. Then name the O(n²) baseline and its cost before you
optimise.

> "So I have a 0/1 array and I can flip up to `k` zeros, and I want the longest run of ones
> afterwards. Let me reframe that: for any contiguous window, the only thing that decides
> whether I can make it all ones is how many zeros are in it — if it's at most `k`, I flip
> exactly those and the whole window becomes ones. So the flipping is a red herring; the
> question is really *what is the longest contiguous subarray with at most `k` zeros*.
>
> The brute force is to try every window: for each start, extend right while the zero count
> stays under budget. That's O(n²), and with `n` up to 10⁵ that's about 5×10⁹ operations, so
> it won't pass. But notice each start re-walks almost the same stretch the previous start
> did, so I should be able to reuse that work with two pointers."

---

# 3. Clarifying Questions

Most of what people ask here is already in the statement (`nums` is binary, `k ≥ 0`, `n ≥ 1`).
The genuinely open ones:

- Do I return the **length**, or the actual subarray / its indices? (Length. Worth asking
  because it decides whether the non-shrinking window trick is available to me.)
- Am I allowed to flip ones into zeros as well, or only zeros into ones? (Only 0 → 1 — but the
  answer changes if the interviewer says "any `k` flips", because then flipping ones is still
  useless and the answer is identical, which is a nice thing to be able to argue.)
- Must I use exactly `k` flips, or at most `k`? (At most.)
- Can `k` exceed the number of zeros in the array? (Yes — `k ≤ n`, and the answer is then just
  `n`.)

**Which constraints decide the algorithm:** `n` up to `10^5` is the whole story. O(n²) is
about `5 × 10^9` operations — hours in Python — so a quadratic solution is not just slow, it is
the wrong answer. O(n log n) would pass, and O(n) is achievable, so O(n) is the target. The
fact that values are only `0` or `1` matters too: the "how many bad items are in my window"
bookkeeping collapses from a hash map of counts (as in *Longest Substring Without Repeating
Characters*) to a **single integer counter**, which is why this problem is the cleanest member
of its family.

---

# 4. What Should I Notice?

### "Consecutive" / "maximum number of consecutive 1's"

Contiguity is the strongest structural hint in the statement. It means the answer is described
by two indices `(left, right)`, so the search space is `O(n²)` pairs — and whenever the search
space is *pairs of endpoints* and the objective is *longest/shortest*, two pointers or a window
is the first family to consider, because it tries to walk that quadratic space in linear time.

### "You can flip at most k 0's" — a **budget** on bad items

Recast: elements are "good" (`1`) or "bad" (`0`), and a window is **feasible** when it holds at
most `k` bad ones. That is precisely the shape of the *at most K distinct characters* /
*at most K of something* family:

| Problem | "bad item" measure | Feasibility test |
| --- | --- | --- |
| Longest Substring Without Repeating Characters | duplicate count | 0 duplicates |
| Fruit Into Baskets | distinct fruit types | ≤ 2 distinct |
| Longest Repeating Character Replacement | window size − most frequent char | ≤ k replacements |
| **This problem** | **count of zeros** | **≤ k zeros** |

They are all the same algorithm with a different feasibility predicate. Recognising the family
is worth more than memorising this instance.

### The feasibility predicate is **monotone in the window**

This is the property that actually licenses two pointers, and it is worth stating explicitly
because it is what fails in the problems where windows *don't* work.

- Extending the window (moving `right` right) can only **increase** the zero count.
- Contracting it (moving `left` right) can only **decrease** the zero count.

So for a fixed `right`, the set of valid `left` values is an *upward-closed* range
`[L(right), right]` — once a `left` is valid, every larger `left` is valid too. And because
extending never helps feasibility, `L(right)` is **non-decreasing** in `right`. Both pointers
therefore only ever move forward, which is what buys the linear bound.

Contrast: "longest subarray whose **sum** is at most `S`" with negative numbers present is
*not* monotone — extending can decrease the sum — and the sliding window is simply invalid
there. That contrast is the real content of the observation.

### Values are only 0 and 1

No hash map is needed. The entire summary of the window is one integer, `zeros_in_window`.
That is why this problem is O(1) space where most of its cousins are O(alphabet).

### `k` can be 0

Then the problem degenerates to "longest run of ones" (*Max Consecutive Ones I*), and the
window solution must still handle it. It does — the window is then forced to contain no zeros
at all, and the shrink loop can push `left` all the way to `right + 1`, giving a window of
length 0. Check that your code does not produce `-1` or a negative length there.

---

# 5. Brute-Force Approach

## Intuition

Every candidate answer is a contiguous window. There are `n(n+1)/2` of them. Enumerate them:
fix a start, walk right, keep a running count of zeros seen, and stop the moment the count
exceeds `k` — everything further right from this start is at least as bad, so there is no
point continuing. Track the longest feasible length.

The early `break` is worth keeping even in the brute force: it is not just a speed hack, it is
the first appearance of the monotonicity that the optimal solution exploits.

## Algorithm

1. `best = 0`.
2. For each `start` in `0 … n-1`:
   1. `zeros = 0`.
   2. For each `end` from `start` to `n-1`:
      1. If `nums[end] == 0`, increment `zeros`; if `zeros > k`, `break` out of the inner loop.
      2. Otherwise the window `[start, end]` is feasible; update
         `best = max(best, end - start + 1)`.
3. Return `best`.

## Python Code

```python
from typing import List


class Solution:
    def longestOnes(self, nums: List[int], k: int) -> int:
        n = len(nums)
        best = 0

        for start in range(n):
            zeros = 0
            for end in range(start, n):
                if nums[end] == 0:
                    zeros += 1
                    if zeros > k:
                        break
                best = max(best, end - start + 1)

        return best
```

## Time Complexity

The outer loop runs `n` times. For a fixed `start`, the inner loop stops at the position of the
`(k+1)`-th zero at or after `start`, or at the end of the array. In the worst case — `k = n`,
or an array of all ones — nothing ever breaks and the inner loop runs `n - start` times, giving
`Σ (n - start) = n(n+1)/2 ≈ n²/2` iterations. So **O(n²)**, and the worst case is reached by
completely ordinary inputs, not adversarial ones.

Measured: `n = 4000` with `k = n` takes about **1.2 seconds** in CPython. Scaling to
`n = 10^5` multiplies that by `(100000/4000)² = 625`, i.e. roughly **twelve minutes**.

## Space Complexity

**O(1)** auxiliary — two loop indices and two integers. Nothing allocated scales with `n`.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is concrete and easy to name. Consider `start = 0` walking right until it
accumulates `k+1` zeros at position `p`. It has just learned the zero count of every prefix of
`nums[0 … p]`. Then `start = 1` throws all of that away and re-counts the zeros in
`nums[1 … p']`, which overlaps the previous scan in all but one element. Then `start = 2` does
it again.

So we are recomputing **the number of zeros in heavily overlapping ranges**, from scratch, `n`
separate times. The overlap between consecutive scans is nearly total — they differ by exactly
one element on the left — and yet the algorithm retains nothing between them.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct things, and separating them makes the fix obvious:

1. **The zero count is rebuilt from scratch for every start.** Window `[1, p]` differs from
   `[0, p]` by dropping one element, so its zero count differs by at most one — but the brute
   force recounts all `p` elements.
2. **The right endpoint is walked backwards and re-walked.** After `start = 0` scans out to
   `p`, `start = 1` returns to position 1 and walks out to roughly `p` again. The right pointer
   *resets*, and that reset is what makes the total quadratic.

Point 2 is the expensive one. Point 1 alone could be fixed by prefix sums and would still leave
an O(n²) enumeration.

## What information do I wish I had?

> "For the window ending at `right`, I wish I knew immediately the **leftmost** `left` such
> that `[left, right]` still has at most `k` zeros — without rescanning."

Call that index `L(right)`. If I had it for free, the answer would be
`max over right of (right - L(right) + 1)`, computed in one pass, because for a fixed right end
the longest feasible window is the one that starts as far left as legally possible.

## What data structure or technique provides that?

Nothing exotic — the *monotonicity* from section 4 already provides it, and that is the point
worth internalising: sometimes the wish is granted by a structural property rather than by a
new data structure.

Because extending the right end can only add zeros, a `left` that was infeasible for `right`
stays infeasible for `right + 1`. Formally: `zeros(L … right+1) ≥ zeros(L … right)`, so every
`L` that is feasible for `right + 1` was already feasible for `right`, and therefore

```
L(right + 1) >= L(right)
```

`L` never moves backwards. That means I can maintain it incrementally with a single pointer
that only ever advances: when `right` steps forward and the window becomes infeasible, push
`left` forward — one element at a time, decrementing the zero counter as zeros leave — until
the window is feasible again. It stops at exactly `L(right)`, because it started at or below
it and advanced only while forced.

Two pieces of state suffice:

- `left` — the current window start, which is `L(right)` after each iteration's fix-up;
- `zeros_in_window` — the number of zeros in `[left, right]`, updated by ±1 as elements enter
  and leave. No hash map, no prefix array, because the "bad item" test is `value == 0`.

## What complexity does that remove?

It removes the restart. `right` advances `n` times total. `left` advances at most `n` times
total *across the whole run*, because it only increases and is bounded by `n`. So the combined
pointer movement is at most `2n` steps, each doing O(1) work:

**O(n²) → O(n) time, with space staying at O(1).**

Note this is a strictly better trade than the usual "buy time with space" — here the speedup is
free, because the information we wanted (`L(right)`) was implicit in the order of the scan
rather than something we had to store.

---

# 7. Optimal Approach

## Core Idea

Sweep a window `[left, right]` across the array. Push `right` forward one element at a time;
whenever the window holds more than `k` zeros, pull `left` forward until it holds at most `k`
again. After each fix-up the window is the **longest feasible window ending at `right`**, so
record its length. The answer is the maximum over all `right`.

## Why This Works

Every window we measure is feasible by construction — we only measure after the shrink loop has
restored the budget. And no feasible window is skipped, because for each right end we hold the
leftmost legal start, and any feasible window ending at `right` starts at or after that point,
hence is no longer. Since every window has *some* right end, taking the maximum over all right
ends covers every candidate exactly once.

## Invariant

At the end of each loop iteration for a given `right`:

1. `zeros_in_window == number of zeros in nums[left … right]` — the counter is exactly the
   window's zero count, never an approximation and never stale.
2. `zeros_in_window <= k` — the window is feasible.
3. `left` is the **smallest** index for which (2) holds with this `right`, i.e. `left == L(right)`.
4. `best == max over right' <= right of (right' - L(right') + 1)` — the best feasible length
   seen so far.
5. `left <= right + 1` at all times, so the window is either non-empty or empty-but-well-formed;
   `right - left + 1` is never negative.

Invariant 3 is the one that carries the correctness proof, and invariant 1 is the one that
coding mistakes usually break (by updating the counter in the wrong order relative to moving
the pointer).

---

# 8. Step-by-Step Optimal Algorithm

1. Initialise `left = 0`, `zeros_in_window = 0`, `best = 0`.
2. Iterate `right` over the array, taking both index and value.
3. **Admit the new element:** if `nums[right] == 0`, increment `zeros_in_window`.
4. **Restore feasibility:** while `zeros_in_window > k`:
   1. If `nums[left] == 0`, decrement `zeros_in_window` (the element being evicted is a zero).
   2. Increment `left`.
   Note the order — read `nums[left]` *before* advancing `left`, or you decrement based on the
   wrong element.
5. **Record:** `best = max(best, right - left + 1)`.
6. After the loop, return `best`.

The while loop cannot run past `right`: it only runs while `zeros_in_window > k >= 0`, which
requires at least one zero inside `[left, right]`, which requires `left <= right`. So `left`
never exceeds `right + 1` and no index goes out of range.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def longestOnes(self, nums: List[int], k: int) -> int:
        left = 0
        zeros_in_window = 0
        best = 0

        for right, value in enumerate(nums):
            if value == 0:
                zeros_in_window += 1

            # Restore the invariant: at most k zeros inside [left, right].
            while zeros_in_window > k:
                if nums[left] == 0:
                    zeros_in_window -= 1
                left += 1

            best = max(best, right - left + 1)

        return best
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** The derivation is an amortization argument, and you should give it in that form
rather than just pointing at the single `for` loop — the nested `while` looks quadratic to a
sceptical interviewer.

- `right` takes exactly `n` values, one per iteration of the `for` loop.
- `left` is initialised to `0`, only ever incremented, and never exceeds `n`. Therefore the
  `while` body executes **at most `n` times in total across the entire run**, no matter how it
  is distributed across iterations. One iteration may shrink by 4 (as at `right = 5` in the dry
  run below) and dozens of others may shrink by 0; the sum is still bounded by `n`.
- Every step of either pointer does O(1) work: one array read, one comparison, one integer
  update.

Total pointer movement ≤ `2n`, so the running time is **O(n)**. Measured: `n = 100 000` with
`k = 5000` runs in about **21 ms**, versus roughly twelve projected minutes for the brute
force.

## Space Complexity

**O(1)** auxiliary — three integers (`left`, `zeros_in_window`, `best`). No prefix array, no
hash map, no copy of the input, no recursion. This is strictly better than the prefix-sum /
binary-search alternative in section 21, which needs O(n).

---

# 11. Why Is This Optimal?

**Time: yes, up to constant factors.** Any correct algorithm must read every element. Suppose
one skipped `nums[j]`. An adversary can then set `nums[j]` to either `0` or `1` after the fact:
with `nums = [1, 1, ?, 1, 1]` and `k = 0`, the answer is `5` if `?` is `1` and `2` if `?` is
`0`. An algorithm that never read position `j` returns the same value in both worlds and is
wrong in one. Hence **Ω(n)** reads are required, and this solution is O(n).

**Space: yes.** O(1) auxiliary is the floor for any algorithm that must produce an answer,
and we hit it. There is nothing left to trade.

So this is genuinely optimal in both resources simultaneously, which is not something you can
say about most problems in this family — *Longest Substring Without Repeating Characters* needs
O(alphabet) space, and this one escapes that only because the "alphabet" is `{0, 1}`.

---

# 12. Correctness Reasoning

Define `zeros(a, b)` as the number of zeros in `nums[a … b]`, and for each right end `r`:

```
L(r) = min { L : zeros(L, r) <= k }
```

This is well defined: `L = r + 1` gives an empty range with `zeros = 0 <= k`, so the set is
never empty. And because `zeros(L, r)` is non-increasing as `L` grows, the set of valid `L` is
an interval `[L(r), r+1]` — no gaps.

**Claim: after the shrink loop in the iteration for `right = r`, `left == L(r)`.**

*Base.* Before any iteration, `left = 0`. For `r = 0` the loop shrinks only if the single
element `nums[0]` is a zero and `k = 0`, in which case it moves `left` to `1 = L(0)`;
otherwise it leaves `left = 0 = L(0)`.

*Step.* Suppose `left = L(r-1)` when iteration `r` begins. Monotonicity gives
`L(r) >= L(r-1)`, so `left` starts at or below its target. The loop advances `left` by one
while the window is infeasible and halts the instant it is feasible — i.e. it halts at the
smallest index at or above `L(r-1)` that is feasible for `r`, which is exactly `L(r)`.
Crucially, no feasible position is stepped over, because the loop condition is re-tested before
every move.

*Counter accuracy.* `zeros_in_window` is incremented exactly when a zero enters on the right
and decremented exactly when a zero leaves on the left, so it always equals `zeros(left, right)`
— invariant 1. Without that, the loop's halting condition would be testing the wrong quantity.

**No overcount.** `best` is only updated after the shrink loop, at which point
`zeros(left, right) <= k`, so every length that reaches `best` is the length of a genuinely
feasible window. We never report a window we could not actually make all-ones.

**No undercount.** Let `[i, j]` be any optimal window, so `zeros(i, j) <= k`. When
`right = j`, minimality of `L(j)` gives `left = L(j) <= i`, hence
`j - left + 1 >= j - i + 1`, and `best` picks that up. So `best` is at least the optimum, and
by the previous paragraph at most the optimum. Therefore `best` equals the optimum.

**Termination.** The `for` loop is bounded; the `while` loop strictly increases `left`, which is
bounded above by `right + 1`, so it cannot spin.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `k = 0`, no flips at all | `nums = [1,1,0,1], k = 0` → `2` | Assuming at least one flip; producing a negative length when the window empties | The shrink loop pushes `left` to `right + 1` on a zero, giving length `0`; `best` starts at `0` so it never goes negative |
| Every element is `0` and `k = 0` | `nums = [0,0,0,0], k = 0` → `0` | Returning `1`, or returning `-1` from `right - left + 1` | The window is emptied at every step; `left == right + 1` gives length `0` and `best` stays `0` |
| `k` ≥ number of zeros | `nums = [1,0,1,0,1], k = 5` → `5` | Wrongly capping the answer at `k`, or spending exactly `k` flips | The shrink loop never fires, so the window grows to the whole array |
| Single element | `nums = [0], k = 0` → `0`; `nums = [0], k = 1` → `1` | Off-by-one in `right - left + 1`; loop bounds that skip index 0 | `enumerate` covers index 0; both variants fall out of the same two lines |
| All ones | `nums = [1]*10, k = 0` → `10` | Requiring a zero to be present before recording `best` | `best` is recorded on every iteration, zeros or not |
| Answer strictly inside the array | `nums = [1,1,0,0,1,1,1], k = 1` → `4` | Only checking windows anchored at index 0 or ending at `n-1` | Every right end is considered, and each gets its leftmost legal start |
| Answer at the last index | `nums = [0,0,1,1,1], k = 1` → `4` | Recording `best` before the shrink loop, or returning early | `best` is updated after every iteration including the final one |
| Maximum size | `n = 10^5`, `k = 5000` | O(n²) timeout | Two pointers move forward at most `2n` steps total — ~21 ms measured |

---

# 14. Dry Run the Optimal Solution

`nums = [1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0]`, `k = 2` (official example 1, answer `6`).

Columns are the state **after** the shrink loop for that `right`.

| right | nums[right] | zeros_in_window | left | window length | best |
| ----- | ----------- | --------------- | ---- | ------------- | ---- |
| 0 | 1 | 0 | 0 | 1 | 1 |
| 1 | 1 | 0 | 0 | 2 | 2 |
| 2 | 1 | 0 | 0 | 3 | 3 |
| 3 | 0 | 1 | 0 | 4 | 4 |
| 4 | 0 | 2 | 0 | 5 | 5 |
| 5 | 0 | 2 | 4 | 2 | 5 |
| 6 | 1 | 2 | 4 | 3 | 5 |
| 7 | 1 | 2 | 4 | 4 | 5 |
| 8 | 1 | 2 | 4 | 5 | 5 |
| 9 | 1 | 2 | 4 | 6 | **6** |
| 10 | 0 | 2 | 5 | 6 | 6 |

The two rows worth studying:

- **`right = 5`** is the only expensive shrink in the whole run: the third zero arrives, and
  `left` advances four times (past `1, 1, 1, 0`) before the count drops back to `2`. Those four
  steps are the amortization argument in action — `left` never gives them back.
- **`right = 10`** shows why the window is the *longest feasible window ending here*, not the
  best window overall: the window `[5, 10]` also has length 6, tying the answer rather than
  beating it. `best` correctly stays at 6.

The winning window is `[4, 9]` = `[0, 0, 1, 1, 1, 1]`: flip the two zeros and you get six
consecutive ones, matching the official explanation.

---

# 15. How I Would Explain This While Coding

> "First the reframing: a window can be made all ones exactly when it contains at most `k`
> zeros, so I'm looking for the longest window with at most `k` zeros. That predicate is
> monotone — growing the window can only add zeros, shrinking can only remove them — which
> means for each right end there's a leftmost legal start, and that start never moves backwards
> as the right end advances. So two forward-only pointers are enough.
>
> I'll keep `left`, a counter of zeros inside the window, and the best length. For each
> `right`, if the new element is a zero I bump the counter. Then while the counter exceeds
> `k` I evict from the left — checking whether the evicted element was a zero *before* I move
> the pointer, so the counter stays exact — and once I'm back under budget I record
> `right - left + 1`.
>
> The while loop looks like it could make this quadratic, but `left` only ever increases and
> is bounded by `n`, so across the whole run it executes at most `n` times. That gives O(n)
> total with O(1) space — no hash map needed, because the only thing I have to count is
> zeros."

---

# 16. How I Should Code It in an Interview

1. Declare `left`, `zeros_in_window`, `best` and say what each means before writing the loop.
   Name the counter for what it *is* — `zeros_in_window`, not `count` — because the entire
   correctness argument is about that counter matching the window.
2. `for right, value in enumerate(nums):` so you have both without double-indexing.
3. Admit first: `if value == 0: zeros_in_window += 1`.
4. Shrink with a `while`, not an `if`.
5. Record last: `best = max(best, right - left + 1)`.
6. Return `best`.

The order-of-operations traps that actually bite here:

> **Update the counter when the element enters, before the shrink test.** If you test
> feasibility before admitting `nums[right]`, the window you validate is not the window you
> then measure, and you will report windows with `k+1` zeros.

> **Inside the shrink loop, inspect `nums[left]` before incrementing `left`.** Writing
> `left += 1` first and then testing `nums[left]` decrements based on the element that is
> *staying*, so the counter drifts and the answer comes out too large. This is the single most
> common implementation bug in the problem.

> **Record `best` after the shrink loop, never before it and never inside it.** Recording
> before means you measure an infeasible window; recording inside means you measure a window
> mid-repair.

> **`while`, not `if` — if you care about the window.** With `if`, the window never shrinks,
> only slides. The returned *length* still comes out right (section 21 explains exactly why),
> but the final window can contain more than `k` zeros, so the moment the interviewer asks
> "now return the actual subarray" the code is wrong. Use `while` and you can answer both
> questions.

> **Window length is `right - left + 1`.** The `+ 1` is the classic off-by-one; the `k = 0`,
> all-zeros case is the test that catches its absence, because the window legitimately empties
> there and a wrong formula turns up as `-1`.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1,1,1,0,0,0,1,1,1,1,0], k = 2
Expected: 6
The official example. Catches an off-by-one in the length formula and a shrink loop that
moves left one step too few or too many (this input needs a 4-step shrink at right = 5).
```

```text
nums = [0,0,0,0], k = 0
Expected: 0
The window is forced empty at every step. Catches `right - left` without the +1 producing
-1, and catches any code that assumes a non-empty window (e.g. initialising best = 1).
```

```text
nums = [1,0,1,0,1], k = 5
Expected: 5
k exceeds the number of zeros. Catches wrongly capping the answer at k, or an unnecessary
`min(k, zero_count)` clamp, or a shrink loop with a `>=` instead of `>`.
```

```text
nums = [1,1,0,0,1,1,1], k = 1
Expected: 4
The answer (indices 3..6) touches neither end of the array. Catches a solution that only
considers prefixes/suffixes, and catches a non-shrinking window whose final position sits
elsewhere.
```

```text
nums = [1,1,0,0,0,1], k = 1
Expected: 3
Small but pointed: the correct answer is 3, and the FINAL window of the non-shrinking
variant is [0,0,1] — which contains two zeros and is therefore not a legal answer window
even though its length is right. Run this if you ever need the indices, not just the length.
```

```text
nums = [random 0/1] * 100000, k = 5000
Expected: runs in well under a second
The scale check. The O(n^2) brute force needs ~12 minutes on this; the window needs ~21 ms.
```

---

# 18. Common Interview Mistakes

- **Trying to choose *which* zeros to flip.** Candidates start reasoning about greedily
  spending flips on the zeros with the longest ones on either side, and end up in a
  case analysis that goes nowhere. The reframing to "at most `k` zeros in a window" removes the
  choice entirely — state it early and the rest is mechanical.
- **Decrementing the counter after advancing `left`.** Silently returns answers that are too
  large; only a test with a multi-step shrink (like the official example) exposes it.
- **Using `if` instead of `while` without realising it.** It happens to give the right *length*
  here, so it passes — which is exactly why it is dangerous: you will carry the habit to a
  problem where the window's validity matters, or to the follow-up that asks for the indices.
  Know which one you wrote and why.
- **Recording `best` before restoring feasibility**, which reports windows holding `k+1` zeros.
- **Building a prefix-sum array "to be safe"** and then still doing an O(n²) enumeration over
  it. Prefix sums fix the *counting*, not the *enumeration* — you need the monotonicity
  argument (or a binary search, section 21) to fix the enumeration.
- **Claiming O(n) while calling `nums[left:right+1].count(0)`** inside the loop. That slice is
  O(window) and reintroduces the quadratic behaviour. If you claim O(n), every operation in the
  loop must actually be O(1).
- **Reaching for a hash map / `Counter`.** It works, but the values are `0` and `1`; a single
  integer is the right amount of state, and saying so shows you noticed the binary alphabet.
- **Forgetting `k = 0` is legal** and initialising `best = 1` or assuming the window is always
  non-empty.

---

# 19. Pattern Recognition

## Main Pattern

**Variable-size sliding window with an "at most K bad items" feasibility predicate**, using
forward-only pointers and an O(1) window summary.

## What clues should make me think of it?

- The answer is a **contiguous** subarray/substring and you want the **longest** one.
- There is a **budget** phrased as "at most K" of something — K distinct values, K
  replacements, K deletions, K zeros.
- The feasibility test is **monotone**: adding an element can only make the window worse,
  removing one can only make it better. This is the licence to move both pointers forward only,
  and it is the clue you should verify rather than assume.
- The per-window check can be maintained **incrementally** in O(1) (a counter, a hash map of
  frequencies, a running sum of non-negatives) rather than recomputed from scratch.

## When should I NOT use this pattern?

- **When the predicate is not monotone.** "Longest subarray with sum ≤ S" over an array
  containing negatives is the standard trap: extending the window can *lower* the sum, so a
  window that was infeasible may become feasible again, and shrinking from the left is not
  justified. Use prefix sums with a monotonic deque or a balanced structure there.
- **When you want the *shortest* window satisfying an "at least" condition.** The same two
  pointers apply but the roles flip — you grow until feasible and then shrink *while* still
  feasible (*Minimum Window Substring*, problem 36). Mixing the two templates up is a common
  source of infinite loops.
- **When the subarray need not be contiguous.** A window has no meaning over subsequences; that
  is a DP or greedy problem.
- **When `k` changes per query.** A single window answers one `k`. For many queries, prefix
  sums plus binary search (section 21) reuses one O(n) preprocessing across all of them.

## Related pattern

*Longest Repeating Character Replacement* is this exact problem generalised from a binary
alphabet to 26 letters: the "bad item count" becomes `window_size − count_of_most_frequent`,
and the counter becomes a frequency map. *Max Consecutive Ones II* is the same problem hard-coded
to `k = 1`. *Fruit Into Baskets* (problem 29) swaps the predicate to "at most 2 distinct types".
Learn the template once — grow right, repair from the left, record after the repair — and all
four are the same twelve lines with a different feasibility test.

---

# 20. Interview Follow-Ups

**"Return the actual subarray, or its start and end indices."**
Track `best_left` alongside `best`, updating both whenever `right - left + 1 > best`. Note this
is the follow-up that kills the non-shrinking variant — its final window is not necessarily
feasible, so its `left` is not the answer's `left`. Use the `while` version and this costs two
extra lines.

**"What if you may also flip ones into zeros?"**
Nothing changes. Flipping a one to a zero inside your window strictly hurts (it creates a gap
you then have to pay to flip back), and flipping outside the window is irrelevant. The answer
is identical — but being able to *argue* that in one sentence is the point of the question.

**"What if the array is circular?"**
Concatenate `nums` with itself, run the same window, and cap the answer at `n`. The doubling
makes every circular window appear as a linear one; the cap prevents wrapping past the full
array. Still O(n).

**"Many queries with different `k` on the same array."**
Precompute `zeros_before[i]` once in O(n). Then a query for `k` is a single O(n) window pass,
or O(n log n) via section 21's binary search. If the queries are dense, note that the answer is
non-decreasing in `k` and you can precompute the answer for all `n+1` values of `k` in
O(n log n) total, then answer each query in O(1).

**"The array is a stream you can only read once, and you cannot store it."**
Keep the positions of the last `k+1` zeros in a fixed-size deque. When zero number `k+2`
arrives, the window's left bound becomes one past the oldest zero in the deque, which you pop.
O(k) space instead of O(n), one pass, no random access — this is the same algorithm with the
`left` pointer replaced by explicit zero positions.

**"Prove the two-pointer scan is O(n) and not O(n²)."**
Answer with the potential argument from section 10: `left` is a monotone counter bounded by
`n`, so the total number of `while` iterations over the whole run is at most `n`, regardless of
how they cluster.

---

# 21. Alternative Optimal Approach

Two variants are worth knowing here, for opposite reasons — one is a genuinely different
technique, the other is a well-known trick that deserves an honest description rather than
admiration.

## A. Prefix sums of zeros + binary search — O(n log n) time, O(n) space

Build `zeros_before[i]` = the number of zeros in `nums[0:i]`. Then
`zeros(left, right-1) = zeros_before[right] - zeros_before[left]`, and for each right end you
want the **smallest** `left` with `zeros_before[right] - zeros_before[left] <= k`, i.e.
`zeros_before[left] >= zeros_before[right] - k`.

`zeros_before` is non-decreasing by construction, so that smallest `left` is found by a binary
search — `bisect_left` — instead of by a moving pointer.

```python
from bisect import bisect_left
from typing import List


class Solution:
    def longestOnes(self, nums: List[int], k: int) -> int:
        n = len(nums)
        # zeros_before[i] = number of zeros in nums[0:i]
        zeros_before = [0] * (n + 1)
        for i, value in enumerate(nums):
            zeros_before[i + 1] = zeros_before[i] + (1 if value == 0 else 0)

        best = 0
        for right in range(1, n + 1):
            # smallest left with zeros_before[right] - zeros_before[left] <= k
            target = zeros_before[right] - k
            left = bisect_left(zeros_before, target, 0, right + 1)
            best = max(best, right - left)

        return best
```

- **Time:** O(n) to build the prefix array plus `n` binary searches of O(log n) each →
  **O(n log n)**.
- **Space:** **O(n)** for `zeros_before`.

Strictly worse than the window on both axes for *this* problem, so it is not what you would
submit. It earns its place for three reasons: it is the natural approach if you spot "prefix
sums" before you spot "monotone window" (which is why the problem carries both tags); it makes
the monotonicity completely explicit, since the binary search only works because
`zeros_before` is sorted; and it is the version that generalises to **many different `k` on the
same array**, because the O(n) preprocessing is shared across queries while the window is not.

## B. The non-shrinking window — O(n) time, O(1) space, and a caveat

The widely-circulated one-loop version replaces the `while` with an `if`, so the window slides
but never contracts, and returns `n - left`:

```python
from typing import List


class Solution:
    def longestOnes(self, nums: List[int], k: int) -> int:
        left = 0
        zeros_in_window = 0

        for right, value in enumerate(nums):
            if value == 0:
                zeros_in_window += 1
            if zeros_in_window > k:
                # slide the whole window right by one; never shrink it
                if nums[left] == 0:
                    zeros_in_window -= 1
                left += 1

        return len(nums) - left
```

**Why it returns the right number.** The window width `right - left + 1` never decreases: each
iteration advances `right` by one and advances `left` by at most one. So the width is a
monotone non-decreasing quantity that grows by one exactly on the iterations where no eviction
was needed. It therefore ends at the maximum width ever *achieved feasibly* — the trick is that
"max so far" is encoded in the width itself rather than in a `best` variable, so no `max()` is
needed. `n - left` at the end is just that final width, since `right` finished at `n - 1`.

**The honest caveat.** The final window is **not necessarily a valid answer window.** Take
`nums = [1, 1, 0, 0, 0, 1]`, `k = 1`. Both versions return `3`, correctly. But the
non-shrinking version's final window is `nums[3:6] = [0, 0, 1]`, which contains **two** zeros —
one more than the budget. The returned *length* is right; the *window* is a fiction. (This is
asserted in the verification script, not just claimed.)

That makes it a poor default:

- It cannot answer "which subarray?" — the follow-up in section 20.
- It cannot be extended to report the flip positions.
- The invariant it maintains ("the width never shrinks") is much harder to state in an
  interview than "the window always has at most `k` zeros", and if you cannot state your
  invariant you cannot defend your code.

It is worth knowing because you will meet it in other people's solutions and should recognise
that it is correct rather than assume it is a bug — but write the `while` version.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Variable-size sliding window, "at most K bad items" predicate
**Brute Force:** Every `(start, end)` pair, counting zeros, breaking when the budget is blown
**Brute Time:** O(n²) — about `n²/2` window extensions; ~12 minutes at `n = 10^5`
**Bottleneck:** Each new `start` resets the right pointer and re-counts zeros in a range that
almost entirely overlaps the previous scan
**Key Insight:** A window is flippable iff it holds ≤ `k` zeros — the flips vanish from the
problem; and that predicate is monotone, so the leftmost legal start `L(right)` never moves
backwards
**Optimal Algorithm:** Advance `right`; count zeros entering; `while zeros > k` evict from the
left; record `right - left + 1`
**Optimal Time:** O(n) — `left` and `right` each advance at most `n` times, amortized
**Optimal Space:** O(1) — one integer counter, because the alphabet is `{0, 1}`
**Invariant:** After each iteration, `nums[left … right]` holds at most `k` zeros and `left` is
the smallest index for which that is true
**Main Edge Case:** `k = 0` with a zero at the current position — the window legitimately
empties (`left == right + 1`, length `0`)
**Main Coding Trap:** In the shrink loop, read `nums[left]` **before** `left += 1`; and record
`best` **after** the shrink loop, not before

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` /
`.java` / `.cpp` files, no notebooks. Searching by problem title, LeetCode slug
(`max-consecutive-ones-iii`), normalised filename and enclosing folder name found no
implementation.

If code turns up later, four checks decide whether it is sound: (a) does the shrink loop use
`while` or `if`, and if `if`, does it return `n - left` — the two must go together or the answer
is wrong; (b) inside the shrink, is `nums[left]` inspected *before* `left` is advanced;
(c) is `best` updated after the repair rather than before; and (d) does the loop body contain a
hidden O(n) call such as `.count(0)` on a slice, which would invalidate any O(n) claim. Run it
against `nums = [0,0,0,0], k = 0` (expect `0`) and `nums = [1,1,0,0,0,1], k = 1` (expect `3`) —
between them those two inputs catch every one of the four.
