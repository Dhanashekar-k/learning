# Maximum Subarray

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/maximum-subarray
**Topics:** Array, Divide and Conquer, Dynamic Programming
**Main Pattern:** Kadane's algorithm — 1-D DP indexed by the subarray's *end*
**CSV Position:** 18
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given an integer array `nums`, consider every **contiguous, non-empty** block of it. Each block
has a sum. Return the largest such sum. We return the sum itself, not the block.

The words that decide the algorithm:

- **Contiguous.** We may not cherry-pick elements. If we could, the answer would be "add up all
  the positive numbers" and there would be no problem. Contiguity is what forces us to decide,
  at every position, whether to keep dragging a bad prefix along or cut it loose.
- **Non-empty.** The empty block, whose sum is 0, is not a candidate. This single word is the
  difference between returning `-1` and returning `0` on `nums = [-3, -1, -2]`, and it is by far
  the most common way to fail this problem.
- **Subarray, not subsequence.** LeetCode uses "subarray" to mean contiguous; "subsequence"
  would mean order-preserving but gappy.
- Constraints: `1 <= len(nums) <= 10^5`, `-10^4 <= nums[i] <= 10^4`. So the array is never empty
  (no zero-length input to worry about), and `n` is large enough that O(n²) is out.
- **Negative values are allowed and expected**, including an array that is entirely negative.

What makes it hard: the answer is a maximum over Θ(n²) candidate blocks, but we are allowed one
pass. The trick is to find a way to describe all Θ(n²) candidates by a recurrence over `n`
states.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and immediately say "contiguous and non-empty" out loud — those are the two words
   you are being tested on.
2. Ask the one question that actually changes the answer: what should an all-negative array
   return?
3. Do a tiny example by hand, including a negative one.
4. Name the O(n²) enumeration and its cost, then say what you want to remove.

Something you could actually say:

> "I want the largest sum over all contiguous non-empty blocks. Let me pin down the corner case
> first: for `[-3, -1, -2]`, since the block has to be non-empty, the answer is `-1` — the best
> single element — not `0`. Is that the intended behaviour? … Good.
>
> Baseline: fix a start, sweep the end, keep a running sum. That's about n²/2 sums, so O(n²) —
> at n = 10⁵ that's five billion additions, nowhere near fast enough. The thing I notice is that
> the sweep from start `s` and the sweep from start `s+1` compute almost the same numbers, so
> there's structure to exploit. Let me set the brute force down and then reorganise it."

---

# 3. Clarifying Questions

- If every element is negative, do I return the largest (least negative) element, or 0 for the
  empty subarray? (Statement says non-empty, so the former — but confirm, because some variants
  of this problem allow the empty subarray.)
- Do you want the sum only, or also the start and end indices of the best block? (Changes the
  code by three lines; see section 20.)
- Are there ties to break if several blocks achieve the maximum? (Not for the sum; only if you
  must return the indices.)
- Can I modify `nums` in place? (Irrelevant here — the optimal solution never writes — but worth
  asking before you assume.)
- Is the O(n) solution enough, or do you specifically want the divide-and-conquer version? (The
  problem's own follow-up asks for D&C, so the interviewer may too.)

**Which constraints decide the algorithm:** `n` up to `10^5` means an O(n²) double loop is about
`5 × 10^9` iterations — dead on arrival in any language, let alone Python — so the target is
O(n) or O(n log n). Values bounded by `10^4` in magnitude tell us the maximum possible answer
magnitude is `10^5 × 10^4 = 10^9`, which fits in a signed 32-bit int (limit ≈ `2.15 × 10^9`) —
a fact worth stating in a C++/Java interview, since it is safe by only a factor of two. In
Python, integers are arbitrary precision so it is a non-issue. Nothing in the constraints
suggests sorting, hashing or extra space; the value range is far too wide for counting.

---

# 4. What Should I Notice?

### "Contiguous" — the candidate set is `(start, end)` pairs, and it is quadratic

There are `n(n+1)/2` contiguous non-empty blocks. Any solution faster than O(n²) cannot look at
each block. So we need a way to *summarise* many blocks with one number. The question becomes:
what is a good way to group the blocks so that each group collapses to a single value?

### The natural grouping is by **end index**, not by start index

Every block ends at exactly one index. So

```
answer = max over e in [0, n-1] of  ( best sum of a block that ends exactly at e )
```

That is only `n` groups. If the per-group value were cheap to get, we would be done in O(n).
Grouping by *start* index is equally valid mathematically, but it points the recurrence
backwards — you would need to know the future. Grouping by *end* lets the recurrence look at
what you have already scanned, which is what a left-to-right pass can supply.

### A block ending at `e` has exactly two shapes

Either it is `[nums[e]]` alone, or it is (a block ending at `e-1`) extended by `nums[e]`. There
is no third possibility, because contiguity forbids gaps. And to maximise the second shape you
should extend the *best* block ending at `e-1`, since appending `nums[e]` adds the same constant
to every candidate. That gives a one-line recurrence with one scalar of state — the definition of
a DP that can be rolled into O(1) space.

### Negatives are the whole difficulty

If all values were positive, the answer would be `sum(nums)` and there would be nothing to
decide. Negatives create the real question: *is the prefix I have been accumulating still worth
carrying?* The recurrence answers it with a single comparison — if the accumulated sum has gone
negative, it is a liability, and starting fresh at `nums[e]` beats dragging it along.

### "Non-empty" forbids the tempting `max(0, ...)` clamp

You will see the variant `current = max(0, current + x)`. That silently allows the empty block
and returns `0` for `[-3, -1, -2]`. The correct clamp is `max(nums[e], current + nums[e])`,
which never lets the running block become empty. Same shape, different semantics — notice which
one the problem statement asks for.

### The Divide-and-Conquer tag is a hint about the *follow-up*, not the main solution

The topic list carries "Divide and Conquer" because the problem's official follow-up asks for
it. The D&C solution is O(n log n) — genuinely worse than the DP. Do not let the tag talk you
out of the linear answer.

---

# 5. Brute-Force Approach

## Intuition

The answer is a maximum over blocks, so enumerate the blocks. Fix the start index, then walk the
end index rightwards while carrying a running sum, and track the largest sum seen. Carrying the
running sum is the one small piece of care worth taking: recomputing `sum(nums[start:end+1])`
from scratch inside the inner loop would make it O(n³) for no reason.

Seed the answer with `nums[0]`, not `0`. Seeding with `0` is exactly the "non-empty" bug in
disguise.

## Algorithm

1. Set `best = nums[0]`.
2. For `start` from `0` to `n - 1`:
   1. Set `running = 0`.
   2. For `end` from `start` to `n - 1`:
      1. `running += nums[end]` (this is now `sum(nums[start..end])`).
      2. If `running > best`, set `best = running`.
3. Return `best`.

## Python Code

```python
from typing import List


class Solution:
    def maxSubArray(self, nums: List[int]) -> int:
        n = len(nums)
        best = nums[0]

        for start in range(n):
            running = 0
            for end in range(start, n):
                running += nums[end]  # extend, don't recompute sum(nums[start:end+1])
                if running > best:
                    best = running

        return best
```

## Time Complexity

The outer loop runs `n` times. For a fixed `start`, the inner loop runs `n - start` times.
Summing gives `n + (n-1) + ... + 1 = n(n+1)/2` iterations, each doing one addition and one
comparison. So the work grows like `n²/2` — **O(n²)**. At `n = 10^5` that is about
`5 × 10^9` inner iterations. Python manages on the order of `10^7` simple loop iterations per
second, so this is several minutes of runtime — and even in C it would be seconds, against a
one-second budget.

(The truly naive version, which calls `sum(nums[start:end+1])` inside the inner loop, is
**O(n³)** — around `10^{14}` operations here. Mentioning that you avoided it, and why, is worth
one sentence.)

## Space Complexity

**O(1)** auxiliary. Two integers (`best`, `running`) and two loop variables, none of which grow
with `n`. The input is never copied — the running sum replaces the `nums[start:end+1]` slice that
the O(n³) version would allocate on every inner iteration. So the brute force is not wasteful in
space at all; its only sin is time, which is why the optimisation in section 6 costs us nothing.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is precise and easy to name. The sweep from `start = s` computes the sums

```
nums[s], nums[s]+nums[s+1], nums[s]+nums[s+1]+nums[s+2], ...
```

and the sweep from `start = s + 1` computes

```
nums[s+1], nums[s+1]+nums[s+2], ...
```

Every value in the second list is a value from the first list minus `nums[s]`. We just spent
O(n) recomputing a list we could have derived from the previous one with a single subtraction —
and we do that `n` times. The information from sweep `s` is discarded the moment sweep `s+1`
begins.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two different repetitions, and it is worth separating them because they suggest different fixes.

**Repetition A — recomputed sums.** As shown above, sweep `s+1` recomputes sums that sweep `s`
already produced, shifted by a constant. The standard fix for "I keep recomputing range sums" is
a **prefix-sum array**: with `P[k] = nums[0] + ... + nums[k-1]`, the sum of `nums[s..e]` is
`P[e+1] - P[s]` in O(1). That kills the additions — but not the loop. We would still enumerate
all `n²/2` pairs `(s, e)`, just faster per pair. Still O(n²). So prefix sums alone are not
enough; they are half the idea.

**Repetition B — re-deciding the same question.** Look at what the inner loop actually does at
each step: it asks "is the block `s..e` better than the best so far?" For a fixed `e`, that
question is asked once for every `s <= e`, and all of those answers are dominated by exactly one
of them — the best `s` for that `e`. The other `e` choices of `s` contribute nothing. That is
where the quadratic lives: **`n` useful answers hidden inside `n²/2` questions.**

## What information do I wish I had?

> "When I arrive at index `e`, I wish I already knew the single number
> `B[e] = the largest sum of a block that ends exactly at e`. Then the whole answer is just
> `max(B[0], B[1], ..., B[n-1])` and I never have to think about start indices at all."

That wish is worth stating precisely because it reorganises the problem: it converts a
two-dimensional search over `(start, end)` into a one-dimensional sequence `B` of length `n`.
The remaining question is whether `B[e]` can be computed from `B[e-1]` cheaply — because if
each `B[e]` still costs O(n), we have gained nothing.

## What data structure or technique provides that?

Not a data structure — a **recurrence**, i.e. dynamic programming. And the recurrence falls out
of section 4's observation that a block ending at `e` has only two shapes:

```
B[e] = max( nums[e] ,  B[e-1] + nums[e] )
     = nums[e] + max(0, B[e-1])
```

Why this is exactly right, in one line: the blocks ending at `e` are `{[e]} ∪ {X + [e] : X is a
block ending at e-1}`. Appending `nums[e]` shifts every sum in the second family by the same
constant, so the maximum of that family is `B[e-1] + nums[e]`. Take the better of the two
families.

Only `B[e-1]` is ever needed, so the DP table collapses to **one scalar**: O(1) space.

The equivalent prefix-sum phrasing is worth carrying in your head too, because it is the version
that generalises:

```
B[e] = P[e+1] - min( P[0], P[1], ..., P[e] )
```

"Best block ending at `e`" = "current prefix sum minus the smallest prefix sum seen so far". The
running minimum replaces the inner loop over `s`, which is the same O(n) → O(1) collapse in
different clothing. Kadane and prefix-min are the same algorithm; the prefix-min form is the one
you extend when a length constraint gets added (section 20).

## What complexity does that remove?

The inner loop, entirely. Instead of `n` sweeps of average length `n/2`, we do one pass with a
constant amount of work per element:

| Version | Time | Space | What it removed |
| ------- | ---- | ----- | --------------- |
| Sum from scratch per block | O(n³) | O(1) | — |
| Running sum per sweep | O(n²) | O(1) | Recomputed additions inside a sweep |
| Prefix sums + all pairs | O(n²) | O(n) | Recomputed additions across sweeps |
| **Kadane / prefix-min** | **O(n)** | **O(1)** | The enumeration of start indices |

Note that the big win was not the arithmetic — it was refusing to enumerate `start` at all.

---

# 7. Optimal Approach

## Core Idea

Walk left to right carrying two numbers:

- `best_ending_here` — the largest sum of a block that ends at the current index;
- `best_overall` — the largest sum of any block seen so far.

At each new value, either extend the previous block or restart at this value, whichever is
larger; then fold the result into the global best. Both start at `nums[0]`, which is the only
seed consistent with "non-empty".

## Why This Works

Every block ends somewhere. The scan considers each possible end index exactly once, and at that
moment `best_ending_here` is the maximum over *all* blocks ending there — not just the one the
algorithm happens to be "holding". So although we never enumerate start indices, no block is
ever missed: each of the `n(n+1)/2` blocks is accounted for inside the group belonging to its
end index, and each group's maximum is computed exactly.

The restart decision needs no lookahead. Whether it pays to carry the accumulated prefix into
the future depends only on its sign, because appending future elements adds the same amount to
every candidate. If `best_ending_here` has gone negative, any future block that includes it
would score strictly better without it, so it can be dropped with no loss. That is why one
comparison suffices, and why the greedy-looking `max` is actually the exact DP transition.

## Invariant

**After the iteration that processes index `e`:**

- `best_ending_here == max{ sum(nums[s..e]) : 0 <= s <= e }` — the exact maximum over all
  non-empty blocks whose last element is `nums[e]`;
- `best_overall == max{ sum(nums[s..t]) : 0 <= s <= t <= e }` — the exact maximum over all
  non-empty blocks lying entirely within the prefix processed so far.

Both are maintained by the two assignments, in that order. `best_ending_here` must be updated
*before* `best_overall` reads it, otherwise `best_overall` is one index stale and the answer is
wrong whenever the optimal block ends at the final index (`[-100, 1, 2, 3]` would return 3
instead of 6).

Because the invariant holds after index `n-1`, `best_overall` at that moment is the maximum over
every block in the array — which is the answer.

---

# 8. Step-by-Step Optimal Algorithm

1. Initialise `best_ending_here = nums[0]` and `best_overall = nums[0]`. Do **not** initialise
   either to `0`; the block must be non-empty, and `0` is the sum of the empty block.
2. Iterate over the remaining values, `nums[1:]`, calling the current one `value`.
3. Compute `best_ending_here = max(value, best_ending_here + value)`.
   - `value` alone means "cut the previous block loose and start fresh here".
   - `best_ending_here + value` means "extend the best block that ended at the previous index".
4. Compute `best_overall = max(best_overall, best_ending_here)`. This must come after step 3.
5. After the loop, return `best_overall`.

The array is guaranteed non-empty (`1 <= len(nums)`), so `nums[0]` is always safe. If you wanted
to be defensive anyway, an empty input should raise or return a documented sentinel — never `0`,
which is indistinguishable from a legitimate answer.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def maxSubArray(self, nums: List[int]) -> int:
        best_ending_here = nums[0]
        best_overall = nums[0]

        for value in nums[1:]:
            # Extend the best subarray ending at the previous index, or start a new one here.
            best_ending_here = max(value, best_ending_here + value)
            best_overall = max(best_overall, best_ending_here)

        return best_overall
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n)**. The loop body executes exactly `n - 1` times. Each execution performs one addition,
two two-argument `max` calls and two assignments — a fixed number of operations that does not
depend on `n` or on the values. Every element of `nums` is read exactly once and never revisited,
so total work is `c · n` for a small constant `c`.

One Python-specific note: `nums[1:]` builds a copy of the tail, which is an O(n) allocation. It
does not change the asymptotics but it does cost `O(n)` extra memory. If you want the O(1)-space
claim to be literally true of the code as written, iterate with
`for index in range(1, len(nums)):` and read `nums[index]`, or use `itertools.islice(nums, 1, None)`.
Say this out loud if the interviewer asks about space — it is the kind of detail that separates
"I memorised Kadane" from "I know what my code does".

## Space Complexity

**O(1)** auxiliary for the algorithm itself: two integer accumulators and a loop variable, none
of which grow with `n`. The DP table `B[0..n-1]` implied by the recurrence never needs to exist,
because `B[e]` depends only on `B[e-1]`. No recursion, so no stack. (With the `nums[1:]` slice as
written, the *code* uses O(n); see the note above.)

---

# 11. Why Is This Optimal?

Asymptotically optimal in time, with a real argument:

Any correct algorithm must read every element. Suppose it returns an answer without inspecting
`nums[k]`. An adversary can then set `nums[k] = 10^4` (which, if the rest of the array is very
negative, makes the answer `10^4`) or `nums[k] = -10^4` (which may break the optimal block in
half and lower the answer), and the algorithm cannot tell the two inputs apart. So `Ω(n)` reads
are necessary, and Kadane is `O(n)`: optimal up to constant factors.

Space is also optimal: `O(1)` auxiliary is the floor, and we hit it. So unlike most
optimisations, there is no time-space tradeoff being made — the O(n²) brute force used O(1)
space too, and Kadane strictly dominates it. The only thing we spent was the insight.

For contrast, the divide-and-conquer follow-up (section 21) is `O(n log n)` time and
`O(log n)` stack. It is worth knowing, but it is not the better algorithm; it is the better
*answer to a different question* (how to parallelise, or how to answer range queries after
building a segment tree).

---

# 12. Correctness Reasoning

**Claim:** after processing index `e`, `best_ending_here = B[e] := max{ sum(nums[s..e]) : s <= e }`.

*Base case (e = 0).* The only block ending at index 0 is `[nums[0]]`, whose sum is `nums[0]`.
The initialisation sets `best_ending_here = nums[0]`. ✔

*Inductive step.* Assume `best_ending_here = B[e-1]` when we begin processing index `e`. The
non-empty blocks ending at `e` split into exactly two families:

1. the single block `nums[e..e]`, with sum `nums[e]`;
2. blocks `nums[s..e]` with `s < e`, each of which equals `nums[s..e-1]` extended by `nums[e]`,
   with sum `sum(nums[s..e-1]) + nums[e]`.

Family 2 is non-empty precisely because `e >= 1`. Its maximum is `B[e-1] + nums[e]`, since
`nums[e]` is a constant added to every member and the maximum over `s < e` of
`sum(nums[s..e-1])` is `B[e-1]` by hypothesis. So
`B[e] = max(nums[e], B[e-1] + nums[e])`, which is exactly the assignment. ✔

**Claim:** after processing index `e`, `best_overall = max(B[0], ..., B[e])`.
It is initialised to `B[0]` and each iteration folds in the newly computed `B[e]` with a `max`.
An easy induction. ✔

**The two claims combine.** Every non-empty block `nums[s..t]` is counted in the group of its end
index `t`, so `max over all blocks = max over t of B[t] = best_overall` after the final
iteration. Nothing is over-counted, because the recurrence only ever forms sums of contiguous
runs, and nothing is missed, because every `(s, t)` pair lies in exactly one group.

**Non-emptiness is preserved.** `best_ending_here` is always the sum of at least one element:
the `max` picks either `nums[e]` (one element) or `B[e-1] + nums[e]` (at least two). It never
takes the value `0` by default. This is why the algorithm returns `-1` rather than `0` on
`[-3, -1, -2]`.

**It terminates.** A bounded `for` loop with no back-jumps.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| All elements negative | `[-3, -1, -2]` → `-1` | Initialising `best_overall = 0`, or clamping `current = max(0, current + x)`, returns `0` | Both accumulators start at `nums[0]`, and the transition is `max(value, ...)`, never `max(0, ...)`, so the block can never become empty |
| Single element | `[1]` → `1`; `[-1]` → `-1` | A loop that starts at index 0 and double-counts `nums[0]`; or a loop over `nums[1:]` that never runs and returns a wrong seed | The seed already *is* the answer for `n = 1`; the loop body simply does not execute |
| Optimal block is the whole array | `[5, 4, -1, 7, 8]` → `23` | Restarting on the `-1` because it is negative — the element being negative is not the test | The test is on the accumulated sum (`9 - 1 = 8 > -1`), not on the element's sign |
| Optimal block ends at the last index | `[-100, 1, 2, 3]` → `6` | Updating `best_overall` *before* `best_ending_here`, leaving it one step stale | The order in the loop body is `best_ending_here` first, then `best_overall` |
| Optimal block is a strict prefix | `[1, 2, 3, -100]` → `6` | Returning `best_ending_here` instead of `best_overall` (that returns `-94`) | `best_overall` is a running max and never decreases |
| A huge negative splits two positive runs | `[4, 3, -100, 1, 2]` → `7` | Carrying the prefix across the dip, or always restarting at the larger run | `best_ending_here` after `-100` is `-93`, so the next step restarts at `1`; the earlier `7` is already banked in `best_overall` |
| All zeros | `[0, 0, 0]` → `0` | An implementation that treats `0` as "the empty subarray" and mishandles it | `0` is a legitimate element sum here; the transitions do not special-case it |
| Maximum size and magnitude | `[10^4] * 10^5` → `10^9` | 32-bit overflow in C++/Java (`10^9` fits, but the headroom is only 2×) | Python ints are unbounded; in other languages use a 64-bit accumulator to be safe |

---

# 14. Dry Run the Optimal Solution

`nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]` — official example 1, expected `6`.

Both accumulators are seeded to `nums[0] = -2`, then the loop starts at index 1.

| e | nums[e] | extend = `best_ending_here + nums[e]` | restart = `nums[e]` | decision | best_ending_here | best_overall |
| - | ------: | -----------------------------------: | ------------------: | -------- | ---------------: | -----------: |
| 0 | −2 | — (seed) | — | seed | **−2** | **−2** |
| 1 | 1 | −1 | 1 | **restart** | 1 | 1 |
| 2 | −3 | −2 | −3 | extend | −2 | 1 |
| 3 | 4 | 2 | 4 | **restart** | 4 | 4 |
| 4 | −1 | 3 | −1 | extend | 3 | 4 |
| 5 | 2 | 5 | 2 | extend | 5 | 5 |
| 6 | 1 | 6 | 1 | extend | 6 | **6** |
| 7 | −5 | 1 | −5 | extend | 1 | 6 |
| 8 | 4 | 5 | 4 | extend | 5 | 6 |

Return `6`, achieved by the block `[4, -1, 2, 1]` that peaked at `e = 6`.

Two rows are worth staring at:

- **Row 2** extends even though the element is negative and the result is negative. Kadane does
  not restart because an element is negative; it restarts only when the accumulated sum is worse
  than starting over. Here `−2 > −3`, so it extends.
- **Rows 7–8** show `best_ending_here` dropping to 1 and then climbing back to 5, while
  `best_overall` stays at 6. This is exactly why two variables are needed: the running block is
  allowed to get worse, but the recorded answer is not.

---

# 15. How I Would Explain This While Coding

> "Brute force is every `(start, end)` pair with a running sum — O(n²), too slow at 10⁵. The
> reason it's wasteful is that for each end index it asks `end + 1` separate questions when only
> one of the answers matters: the best block ending right there.
>
> So I'll define `B[e]` as the best sum of a block ending exactly at index `e`, and the answer is
> the max of those over all `e`. The point is `B[e]` has a one-step recurrence — a block ending
> at `e` is either just `nums[e]`, or something ending at `e-1` extended by `nums[e]`, and
> extending the *best* one is optimal because appending adds the same amount to every candidate.
> So `B[e] = max(nums[e], B[e-1] + nums[e])`. Only the previous value matters, so I keep one
> scalar instead of an array.
>
> I'll seed both variables to `nums[0]` rather than 0, because the subarray has to be non-empty —
> for an all-negative array the answer is the largest element, and seeding with 0 would return 0.
> And inside the loop I update the running best first, then the global best, otherwise the global
> best is stale when the answer ends on the last element. One pass, O(n) time, O(1) space."

---

# 16. How I Should Code It in an Interview

1. Seed **both** variables from `nums[0]`, and say why out loud: "non-empty subarray, so 0 is not
   a valid starting answer." This is the sentence the interviewer is waiting for.
2. Start the loop at index 1, not 0. If you loop from index 0 with the seed above, `nums[0]` is
   counted twice: `best_ending_here` becomes `max(nums[0], 2*nums[0])`, which is wrong for any
   positive first element (`[3]` would return 6).
3. Name your variables. `best_ending_here` and `best_overall` narrate themselves;
   `cur` and `mx` do not, and under pressure you will mix them up.
4. Write the transition as `max(value, best_ending_here + value)`. Resist `max(0, ...)`.
5. Return `best_overall`, not `best_ending_here`.

Order-of-operations traps, stated explicitly:

> **Update `best_ending_here` before `best_overall`.** If you fold into `best_overall` first,
> it is always one index behind, and any input whose optimal block ends at the last position is
> wrong: `[-100, 1, 2, 3]` returns 3 instead of 6.
>
> **Seed before you loop, and skip index 0 in the loop.** Seed-then-loop-from-0 double counts
> the first element; loop-from-0-with-seed-0 breaks all-negative arrays. Only
> seed-from-`nums[0]` + loop-from-1 is correct.
>
> **The restart test is on the accumulated sum, not on the sign of the element.** The
> plausible-looking mutation "reset the running sum to 0 whenever `value < 0`" fails on
> `[5, 4, -1, 7, 8]`: it refuses to absorb the `-1`, so it sees the runs `5+4 = 9` and
> `7+8 = 15` separately and returns 15 instead of 23.

If you finish early, the natural extension to volunteer is tracking the indices (section 20) —
it demonstrates you understand *where* the restart happens, not just that it happens.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
Expected: 6
Official example. Exercises both restarts and extends, and the answer is an interior
block. Catches returning best_ending_here instead of best_overall.
```

```text
nums = [-3, -1, -2]
Expected: -1
All negative. Catches initialising to 0 and catches the max(0, current + x) clamp,
both of which return 0. This is the single most important test for this problem.
```

```text
nums = [5, 4, -1, 7, 8]
Expected: 23
Official example 3. The optimal block spans a negative element. Catches "reset the
running sum whenever an element is negative", which reports 15.
```

```text
nums = [-100, 1, 2, 3]
Expected: 6
Answer ends at the final index after a terrible prefix. Catches updating best_overall
before best_ending_here (returns 3) and catches never dropping the bad prefix.
```

```text
nums = [3]
Expected: 3
Single element. Catches a loop that starts at index 0 and double-counts the seed
(returns 6), and catches an implementation that assumes n >= 2.
```

```text
nums = [4, 3, -100, 1, 2]
Expected: 7
Two positive runs separated by a big dip, with the winner on the LEFT. Catches an
implementation that keeps only the most recent run and forgets to bank the earlier max.
```

---

# 18. Common Interview Mistakes

- **Returning `0` for an all-negative array.** Either from `best = 0` or from
  `current = max(0, current + x)`. The statement says non-empty. This is the mistake that gets
  people rejected on an otherwise-correct answer, because it shows the statement was skimmed.
- **Returning `best_ending_here` instead of `best_overall`.** Fails whenever the optimal block
  is not a suffix. `[1, 2, 3, -100]` → `-94`.
- **Updating the global max before the local one**, leaving it one step stale.
- **Restarting on negative elements rather than on a negative accumulated sum.** Understandable
  intuition, wrong rule — a single `-1` between two big positive runs should be absorbed.
- **Seeding with `float('-inf')` and then claiming an integer return type.** It works in Python
  because `max(-inf, int)` returns the int, but it is sloppy, and if `nums` were empty you would
  return `-inf` from a function annotated `-> int`. Seeding with `nums[0]` is cleaner and makes
  the non-empty requirement explicit.
- **Jumping straight to the divide-and-conquer solution** because the topic tag mentions it.
  O(n log n) when O(n) exists is a downgrade; present Kadane and offer D&C as the follow-up.
- **Claiming O(1) space while writing `for value in nums[1:]`.** The slice copies. Either say so
  or index instead.
- **Not stating the brute force at all.** The recurrence looks like a trick if you produce it
  cold. Deriving it from "group the blocks by end index" is what makes it a reasoning answer
  instead of a memorised one.

---

# 19. Pattern Recognition

## Main Pattern

**Kadane's algorithm — 1-D dynamic programming where the state is indexed by the *end* of the
structure you are optimising, with O(1) rolling state.** The generic shape is:
`best_ending_here = combine(best_ending_here, x) or restart(x)`, plus a separate running global
maximum.

## What clues should make me think of it?

- The objective is an **extremum over all contiguous segments** — max/min sum, max product, max
  length satisfying a property.
- The candidate set is `Θ(n²)` but the answer is a single number, so most candidates must be
  collapsible.
- Extending a segment by one element affects **every candidate ending there identically** (here:
  adding a constant), which is what makes "keep only the best one" lossless.
- There is a natural **restart** move: the accumulated state can become a liability and be
  thrown away with no regret.
- The constraint set says O(n) or O(n log n) but offers no sorting/hashing structure.

## When should I NOT use this pattern?

- When the segment is allowed to be **non-contiguous** — that is a different problem entirely
  ("sum the positives", or a subsequence DP).
- When there is a **length or count constraint** ("subarray of length exactly/at most k", "at
  most one deletion"). The plain restart rule is no longer valid because dropping the prefix may
  violate the constraint. Use prefix sums plus a sliding-window minimum (a monotonic deque), or
  add a dimension to the DP.
- When **extending is not a uniform shift**. Max *product* subarray looks identical but a
  negative element flips the ordering of candidates, so one scalar is not enough — you must
  carry both the running max and the running min.
- When you need **all** maximal segments, or the segment boundaries under a tie-breaking rule
  the single-scalar state cannot express.
- When the array is **circular** — plain Kadane misses wrap-around blocks; see section 20.

## Related pattern

**Prefix sums + running minimum.** `answer = max over e of (P[e+1] − min_{s<=e} P[s])` is the
same algorithm expressed with an explicit prefix-sum array. It is the version to reach for when a
window-length constraint appears, because the running minimum then becomes a **monotonic deque**
over a bounded window (that is *Shortest/Maximum Subarray Sum with length limit*, and
*Constrained Subsequence Sum*). Recognising that Kadane is prefix-min in disguise is what lets
you adapt instead of restarting from scratch.

---

# 20. Interview Follow-Ups

**"Return the subarray itself, not just the sum."**
Track three more variables: `current_start`, and the `best_start` / `best_end` pair. Set
`current_start = e` on every restart (i.e. when `value > best_ending_here + value`), and when
`best_ending_here > best_overall` record `best_start, best_end = current_start, e`. Still O(n)
time and O(1) space. Note the tie-breaking becomes visible here: using `>` keeps the earliest
optimal block, `>=` keeps the latest.

**"What if the array is circular?" (LC 918, Maximum Sum Circular Subarray)**
The answer is either a normal subarray or a wrap-around one. A wrap-around block's sum is
`total − (sum of the complementary contiguous middle block)`, so it is maximised by *minimising*
a normal subarray. Run Kadane twice — once for max, once for min — and return
`max(max_kadane, total − min_kadane)`. The trap: if every element is negative then
`total − min_kadane` is `0` (the empty complement), so you must fall back to `max_kadane`.

**"What about maximum *product* subarray?" (LC 152)**
Multiplication by a negative swaps large and small, so the single scalar breaks. Carry both
`max_ending_here` and `min_ending_here` and swap them when the current element is negative. Same
shape, two-dimensional state.

**"What if I can delete at most one element?" (LC 1186)**
Two DP tracks: `no_deletion[e]` (plain Kadane) and `one_deletion[e] = max(no_deletion[e-1],
one_deletion[e-1] + nums[e])`. Still O(n)/O(1).

**"What if the subarray must have length at most k / at least k?"**
Kadane's restart rule dies. Use prefix sums: the answer is
`max over e of (P[e+1] − min of P[s] for s in the allowed window)`, and maintain that windowed
minimum with a monotonic deque. O(n) time, O(k) or O(n) space.

**"Now do it in 2D — maximum sum rectangle in a matrix."**
Fix a pair of columns `(c1, c2)`, compress each row to the sum of its entries between those
columns, and run Kadane on the resulting 1-D array. O(m · n²) for an `m × n` matrix (choose the
smaller dimension for the column pair loop). The 1-D solution becomes the inner primitive.

**"Could you parallelise it, or answer max-subarray for arbitrary ranges?"**
That is where divide and conquer earns its keep: store, per node, the four values (total sum,
best prefix, best suffix, best inside). Those merge associatively, so you can build a segment
tree for O(log n) range queries, or split the work across cores. Kadane is inherently
sequential; D&C is not.

---

# 21. Alternative Optimal Approach

**Divide and conquer, O(n log n)** — the problem's own stated follow-up.

Split the array at the midpoint. The best block either lies entirely in the left half, entirely
in the right half, or **straddles the split** — and a straddling block must end at `mid` and
start at `mid + 1`, so it is (best suffix of the left half) + (best prefix of the right half),
each computable with one linear scan outward from the middle.

```python
from typing import List


class Solution:
    def maxSubArray(self, nums: List[int]) -> int:
        def solve(lo: int, hi: int) -> int:
            """Best subarray sum strictly inside nums[lo..hi], both ends inclusive."""
            if lo == hi:
                return nums[lo]

            mid = (lo + hi) // 2
            best_left = solve(lo, mid)
            best_right = solve(mid + 1, hi)

            # Best subarray that straddles the gap between mid and mid + 1:
            # it must end at mid on the left and start at mid + 1 on the right.
            running = 0
            best_touching_mid = nums[mid]
            for i in range(mid, lo - 1, -1):
                running += nums[i]
                best_touching_mid = max(best_touching_mid, running)

            running = 0
            best_touching_mid_plus_1 = nums[mid + 1]
            for i in range(mid + 1, hi + 1):
                running += nums[i]
                best_touching_mid_plus_1 = max(best_touching_mid_plus_1, running)

            return max(best_left, best_right, best_touching_mid + best_touching_mid_plus_1)

        return solve(0, len(nums) - 1)
```

- Time: `T(n) = 2T(n/2) + O(n)`, which is **O(n log n)** by the master theorem — the `O(n)` is
  the two outward scans, and there are `log n` levels each doing `O(n)` total work.
- Space: **O(log n)** for the recursion stack. With `n = 10^5` the depth is about 17, safely
  under Python's default recursion limit of 1000.
- Correctness hinges on the case split being exhaustive: any block either avoids the gap between
  `mid` and `mid + 1` (so it is wholly in one half) or contains it (so it is a suffix of the left
  plus a prefix of the right). The crossing scans seed with `nums[mid]` and `nums[mid + 1]` so
  that each side is non-empty, which is what keeps the combined block a genuine subarray.

Why Kadane is still the better interview answer: it is strictly faster, uses O(1) space instead
of O(log n), and is six lines. D&C is worth knowing for the reason given in section 20 — the
four-value merge (sum, best prefix, best suffix, best inside) is associative, so it turns into a
segment tree for range queries and parallelises trivially. Kadane cannot do either.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Kadane — 1-D DP keyed by the subarray's END index, rolled into O(1) state
**Brute Force:** Fix a start, sweep the end with a running sum
**Brute Time:** O(n²) — n(n+1)/2 blocks (O(n³) if you re-sum each block)
**Bottleneck:** For each end index the inner loop asks `e+1` questions when only the best one
matters — `n` useful answers hidden in `n²/2` comparisons
**Key Insight:** A block ending at `e` is either `nums[e]` alone or the best block ending at
`e−1` extended, so `B[e] = max(nums[e], B[e−1] + nums[e])`; equivalently `B[e] = P[e+1] − min
prefix so far`
**Optimal Algorithm:** Seed both accumulators to `nums[0]`; per element,
`best_ending_here = max(value, best_ending_here + value)` then
`best_overall = max(best_overall, best_ending_here)`
**Optimal Time:** O(n)
**Optimal Space:** O(1) (use indexing, not `nums[1:]`, to make that literally true)
**Invariant:** After index `e`, `best_ending_here` is the exact max over blocks ending at `e`,
and `best_overall` the exact max over blocks inside `nums[0..e]`
**Main Edge Case:** All negative — `[-3, -1, -2]` must return `-1`, not `0`
**Main Coding Trap:** Seed from `nums[0]` and loop from index 1; update `best_ending_here`
before `best_overall`; restart on a negative accumulated sum, never on a negative element

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`, `.java`,
`.cpp` or notebook files. Searching by problem title, LeetCode slug (`maximum-subarray`), problem
number (53) and normalised filename turned up nothing, so there is no prior implementation to
audit.

If code appears here later, the four things to check are: (a) does it return the largest element
rather than `0` on an all-negative array — run `[-3, -1, -2]` first, it is the fastest way to
spot the `max(0, ...)` clamp; (b) does it return the *global* running maximum rather than the
current running sum — check `[1, 2, 3, -100]`; (c) is `best_ending_here` updated before
`best_overall` inside the loop — check `[-100, 1, 2, 3]`; and (d) does the loop start at index 1
with both accumulators seeded from `nums[0]`, so `[3]` returns `3` and not `6`. A randomized
differential test against the O(n²) enumeration on a few thousand short arrays — biased toward
all-negative and `{-1, 0, 1}` alphabets — catches all four.
