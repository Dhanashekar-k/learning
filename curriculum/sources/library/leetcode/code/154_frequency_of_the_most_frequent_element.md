# Frequency of the Most Frequent Element

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/frequency-of-the-most-frequent-element
**Topics:** Array, Binary Search, Greedy, Sliding Window, Sorting, Prefix Sum
**Main Pattern:** Sort + variable-size sliding window with an O(1) budget test
**CSV Position:** 154
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an integer array `nums` and a budget `k`. One operation picks any index and adds 1 to
it. We may perform **at most `k` operations in total** (not per element). Afterwards we look at the
resulting array and ask how many copies the most common value has. Return the largest such count
achievable.

Details that decide the algorithm:

- **Operations only increase values.** There is no decrement. This asymmetry is the whole problem.
  It means an element can be pushed *up* to a target but never pulled *down*, so only elements
  that are already `<= target` can join the target's group.
- **`k` is a shared budget**, spent across all elements however we like. Spending fewer than `k`
  operations is allowed ("at most").
- **We are not told what the final common value must be.** We choose it implicitly by choosing how
  to spend the budget. The final value is not required to be one of the original array values —
  though a key step will show that we may as well assume it is.
- The answer is at least 1, always: any single element is trivially "the most frequent" with
  frequency 1 and zero operations spent.
- Constraints: `1 <= len(nums) <= 10^5`, `1 <= nums[i] <= 10^5`, `1 <= k <= 10^5`.

Restated as a clean optimisation: **choose a target value `t` and a set `S` of elements, all with
value `<= t`, such that `Σ_{v ∈ S} (t - v) <= k`; maximise `|S|`.** Everything after this is about
searching that space efficiently. Notice that the array's *positions* are irrelevant — nothing in
the problem refers to the order of the elements — which quietly tells us that sorting is free.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the operation and stress that it is one-directional and that `k` is a global budget.
2. Reformulate as "pick a target value and a set of elements to raise to it" — this is the step
   that turns a vague optimisation into a searchable space.
3. Point out that positions do not matter, so sorting costs nothing and buys structure.
4. Give the brute force and its cost, then attack it.

Something you could actually say:

> "Each operation adds one to a single element and I have a total budget of k. Afterwards I want
> some value to appear as often as possible. So really I'm choosing a final value `t` and a group
> of elements to raise to `t` — and since I can only increase, every element in the group has to
> start at or below `t`. The price of the group is the sum of the gaps `t - v`, and it has to fit
> in `k`.
>
> With `[1,2,4]` and `k = 5`: raise 1 and 2 up to 4 — that costs 3 + 2 = 5 exactly — and I get
> `[4,4,4]`, frequency 3.
>
> Nothing in the problem cares where elements sit in the array, so I can sort. Once sorted, if I
> pick a target, the cheapest elements to raise to it are the ones closest below it — which after
> sorting is a contiguous block. That turns 'choose a set' into 'choose a window', which is a much
> smaller search space."

---

# 3. Clarifying Questions

- Can I decrement, or only increment? (Only increment — and it is worth confirming, because the
  decrement version is a genuinely different problem with a median-based answer.)
- Is `k` a total budget across all operations, or a per-element cap?
- Must I use exactly `k` operations, or at most `k`?
- Can the final value exceed the original maximum, or `10^5`? (Nothing forbids it; part of the
  reasoning is showing it is never useful.)
- Do you want just the frequency, or also the value that achieves it?
- May I sort the array — i.e. is `nums` allowed to be modified, or should I sort a copy?

**Which constraints actually decide the algorithm:** `n <= 10^5` puts O(n²) at 10¹⁰ operations —
hopeless — so the target is O(n log n) and I should expect a sort or a binary search to be in the
answer. `nums[i] <= 10^5` matters twice: it bounds the number of *candidate target values* to 10⁵
(which is what makes the brute force finite but slow), and it means a counting sort is available if
someone pushes for better than O(n log n). And `nums[i] * n` can reach `10^5 × 10^5 = 10^10`, which
overflows a 32-bit int — irrelevant in Python, but exactly the kind of thing to say aloud in a
Java/C++ interview.

---

# 4. What Should I Notice?

### "Increment an element by 1" — and no way back

One-directional operations create an ordering: an element can only ever move *up*. So for a chosen
target `t`, the elements that can possibly join it are exactly those with value `<= t`. Everything
above `t` is permanently excluded. Whenever operations are one-directional, ask immediately "what
does that exclude?", because the exclusion is usually the structure you exploit.

### The cost of a group is a sum of gaps

If I raise elements `v₁ … v_c` to a common value `t`, the price is `Σ (t - v_i) = c·t - Σ v_i`.
Two things follow at once. First, **`t` should be as small as legally possible** — every unit of
`t` costs `c` operations and buys nothing — and the smallest legal `t` is the maximum of the group.
Second, the price is expressible with just a **count and a sum**, both of which a sliding window can
maintain incrementally in O(1).

### Positions are irrelevant, so sorting is free

Nothing in the statement mentions indices, adjacency, or order. That is permission to sort. And
sorting converts "the elements whose values are closest below `t`" — a value-proximity notion — into
"the elements immediately to the left of `t`" — an index-adjacency notion. Value proximity is
awkward to search; index adjacency is a window. **This conversion is the single most useful move in
the problem**, and the clue for it is the absence of any positional requirement.

### "At most k operations" — a budget, therefore a feasibility test

Budget problems have a natural yes/no predicate: does this candidate fit in `k`? Once you have a
predicate and you can argue it is monotone in some parameter, both sliding windows and binary
search become available. Here it turns out to be monotone in two useful directions at once
(section 6), which is why the problem is tagged both "Sliding Window" and "Binary Search".

### The answer is a count, and it is at least 1

Frequency 1 is always achievable for free. So the code never has to handle an "impossible" case,
and a window that is allowed to shrink to a single element can never become empty.

---

# 5. Brute-Force Approach

## Intuition

Do not assume anything about which target is best — just try them all. For each candidate final
value `t`, the elements that can reach `t` are those with `value <= t`, each at a price of `t -
value`. Given a fixed budget, the way to buy the most items with a fixed budget is to buy the
cheapest ones first, so sort the prices ascending and take them greedily until the budget runs out.
The count reached is the frequency achievable with target `t`; the answer is the best over all `t`.

Which targets are worth trying? Any `t` below `min(nums)` yields no usable elements beyond a single
one, and any `t` above `max(nums)` uses exactly the same set of elements as `t = max(nums)` but
charges more for each — so `t` ranging over `[min(nums), max(nums)]` covers everything. That range
is finite because the values are bounded by 10⁵.

## Algorithm

1. `best = 1` (frequency 1 is always free).
2. For each candidate target `t` from `min(nums)` to `max(nums)`:
3. &nbsp;&nbsp;Build the list of prices `t - value` for every element with `value <= t`, and sort it
   ascending.
4. &nbsp;&nbsp;Walk the prices cheapest-first, subtracting from a copy of the budget, counting how
   many fit; stop at the first price that does not fit (all later ones are at least as expensive).
5. &nbsp;&nbsp;Update `best` with that count.
6. Return `best`.

The greedy in step 4 is correct for the usual exchange reason: if a solution of size `c` skips a
cheaper item in favour of a dearer one, swapping them keeps the size and does not raise the cost.

## Python Code

```python
from typing import List


class SolutionBrute:
    def maxFrequency(self, nums: List[int], k: int) -> int:
        best = 1

        # Any final configuration has some most-frequent value `target`; every
        # element sitting at `target` either started there or was raised to it.
        for target in range(min(nums), max(nums) + 1):
            costs = sorted(target - value for value in nums if value <= target)
            budget = k
            count = 0
            for cost in costs:            # cheapest first: the largest values
                if cost > budget:
                    break
                budget -= cost
                count += 1
            best = max(best, count)

        return best
```

## Time Complexity

**O(V · n log n)** where `V = max(nums) - min(nums) + 1` is the number of candidate targets. The
outer loop runs `V` times; each iteration filters and sorts up to `n` prices at O(n log n) and then
walks them at O(n). With `V` and `n` both up to 10⁵, that is on the order of `10^5 × 10^5 × 17 ≈
10^11` operations. Not "slow" — completely infeasible.

Even the obvious repair — sort `nums` once up front so the prices come out sorted for free — only
gets to **O(V · n) ≈ 10^10**, still two orders of magnitude beyond a time limit.

## Space Complexity

**O(n)** auxiliary for the price list built on each iteration (it is discarded and rebuilt every
time, which is itself part of the waste).

## Why This Approach Is Too Slow / Not Ideal

Two concrete, separable wastes:

1. **Almost every candidate target is pointless.** Consider `t` and `t + 1` where no array element
   equals `t + 1`. The usable set is identical, and every price is exactly one higher, so `t + 1`
   can never buy more elements than `t`. The loop grinds through up to 10⁵ targets when at most `n`
   of them could possibly be optimal — and it re-derives that fact from scratch for each one.
2. **Every target recomputes the same sorted prices.** Going from target `t` to `t + 1` shifts
   every price up by exactly 1 and possibly admits a few new elements. Nothing about the ordering
   changes. Yet each iteration re-filters and re-sorts the entire array, throwing away all the
   structure it just built.

Both wastes have the same root: the brute force treats the candidate targets as unrelated problems
when they are in fact a smoothly varying family.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The brute force answers the same question — "given a target, which elements do I buy?" — about
10⁵ times, and each answer is almost identical to the previous one. It re-sorts an array whose
order never changes, and it evaluates targets that provably cannot beat a smaller target.

## What information do I wish I had?

Three wishes, and each one collapses a dimension of the search.

**Wish 1: "I wish I only had to consider targets that can actually be optimal."**

Grantable, with a short exchange argument. Suppose an optimal solution uses target `t` and set `S`,
with `m = max(S)`. Since every element of `S` had to be `<= t`, we have `m <= t`. Now keep the same
set but lower the target to `m`. The new cost is `Σ (m - v) <= Σ (t - v) <= k`, so it is still
affordable, and `|S|` is unchanged. **Therefore some optimal solution uses a target equal to the
maximum of its own chosen set — which is an element of the array.**

That drops the candidate targets from `V` (up to 10⁵, and in general unbounded) to `n`. More
importantly, it re-anchors the search: instead of "pick a value out of thin air", it becomes "pick
an element, and make it the top of its group".

**Wish 2: "For a fixed target, I wish I knew which elements to pick without searching."**

Also grantable, and also greedy. For a target `t`, each candidate element `v <= t` costs `t - v`.
To fit as many as possible into the budget, take the cheapest — that is, the **largest** values at
or below `t`. Sort the array, and "the largest values at or below `nums[r]`" is exactly the block of
entries immediately to the left of index `r`. **The optimal set for a fixed target is a contiguous
window in sorted order, ending at the target's own index.**

So the whole problem is now: over all right endpoints `r`, find the longest window `[l, r]` whose
levelling cost fits the budget.

**Wish 3: "I wish evaluating a window's cost were O(1)."**

Grantable with a running sum. The cost of raising every element of the sorted window `[l, r]` up to
`nums[r]` is

```
cost(l, r) = Σ_{i=l..r} (nums[r] - nums[i]) = nums[r] · (r - l + 1) − Σ_{i=l..r} nums[i]
```

— a rectangle of height `nums[r]` and width `r - l + 1`, minus the area actually occupied by the
bars. Maintain `window_sum` as `right` advances (add the entering element) and as `left` advances
(subtract the leaving element), and the test is one multiplication and one subtraction.

## What data structure or technique provides that?

**Sorting plus a variable-size sliding window** — no auxiliary structure at all beyond one integer
running sum.

But a window is only legal if the left pointer never needs to move backwards. Two monotonicity
facts justify that here, and both are worth stating explicitly because they are what separates a
correct two-pointer from a hopeful one:

- **(A) For a fixed `r`, `cost(l, r)` is non-increasing as `l` increases.** Moving `l` right drops
  the term `nums[r] - nums[l]`, which is `>= 0`. So the feasible left endpoints for a given `r`
  form a **suffix** `[l*, r]` — once you find the smallest feasible `l`, everything to its right is
  feasible too, and you want the smallest one because it gives the longest window.
- **(B) Extending the right end never rescues an infeasible left end:**
  `cost(l, r+1) >= cost(l, r)`. Proof: `cost(l, r+1) = Σ_{i=l..r+1}(nums[r+1] - nums[i]) >=
  Σ_{i=l..r}(nums[r+1] - nums[i]) >= Σ_{i=l..r}(nums[r] - nums[i]) = cost(l, r)`, using first that
  the dropped term is non-negative and then that `nums[r+1] >= nums[r]` in a sorted array.

(B) is the crucial one: it says an `l` we have already rejected stays rejected forever, so the left
pointer can march forward monotonically and never revisit. That is what makes the scan O(n)
amortized rather than O(n²). Both facts are checked exhaustively on small arrays in the
verification script rather than left as assertions.

## What complexity does that remove?

- Wish 1 removes the factor `V` (up to 10⁵ candidate targets) → `n` candidates.
- Wish 2 removes the "choose a subset" search (2ⁿ subsets, or O(n log n) re-sorting per target) →
  a single window per target.
- Wish 3 plus monotonicity removes the inner scan over left endpoints → amortized O(1) per target.

Total: **O(V · n log n) → O(n log n)**, and the surviving `log n` is the **sort alone** — the window
pass itself is O(n). At `n = 10^5` that is roughly 1.7·10⁶ comparisons plus 2·10⁵ pointer moves,
which runs in a fraction of a second. Auxiliary space drops from O(n) to O(1).

---

# 7. Optimal Approach

## Core Idea

Sort ascending. Sweep `right` from left to right; treat `nums[right]` as the target value for its
group. Maintain a window `[left, right]` and a running `window_sum` of its elements. After adding
`nums[right]`, shrink from the left while the levelling cost exceeds the budget:

```
nums[right] * (right - left + 1) - window_sum > k
```

Once the loop stops, `[left, right]` is the longest affordable window with this target, so its
length is a candidate answer. Take the maximum over all `right`.

## Why This Works

Section 6 established that some optimal solution consists of a target equal to the maximum of its
own group, and a group consisting of the largest elements at or below that target — i.e. a
contiguous window in sorted order, ending at the target. The sweep considers **every** possible
right endpoint, and for each it finds the **longest** feasible window ending there. So the optimal
(target, group) pair is examined by the iteration whose `right` is the index of that target, and
its size is recorded.

The left pointer never needs to move backwards because of fact (B): any left endpoint rejected at
an earlier `right` remains infeasible for every later `right`.

## Invariant

**After the `while` loop of the iteration for index `right`:**

1. `window_sum == sum(nums[left .. right])`;
2. `nums[right] * (right - left + 1) - window_sum <= k` — the current window is affordable;
3. every `l < left` has `cost(l, right) > k` — every wider window ending at `right` is not
   affordable.

Clause (1) is maintained because the only writes to `window_sum` are the `+= nums[right]` on entry
and the `-= nums[left]` immediately before each `left += 1`. Clause (2) is the loop's exit
condition. Clause (3) holds because `left` was only ever advanced past an index `l` after
`cost(l, right')` was measured above `k` for some `right' <= right`, and fact (B) says that cost
only grows as the right end advances.

Together, (2) and (3) say `right - left + 1` is exactly the **maximum frequency achievable with
`nums[right]` as the target**, which is what the answer maximises over.

**The window is never empty.** When `left == right` the cost is `nums[right] · 1 - nums[right] = 0`,
which is `<= k` because `k >= 1 > 0`. So the shrink loop always halts at or before `left == right`,
`left` never overtakes `right`, and the recorded length is always at least 1 — matching the fact
that frequency 1 is always achievable.

---

# 8. Step-by-Step Optimal Algorithm

1. Sort `nums` ascending. Every subsequent step assumes this.
2. Initialise `best = 1`, `window_sum = 0`, `left = 0`.
3. For each `right` from `0` to `n - 1`, with `target = nums[right]`:
4. &nbsp;&nbsp;Add the entering element: `window_sum += target`. **Do this before computing any
   cost**, so that `window_sum` and the width `right - left + 1` describe the same window.
5. &nbsp;&nbsp;While `target * (right - left + 1) - window_sum > k`: the window is unaffordable, so
   drop the smallest (and most expensive to raise) element — `window_sum -= nums[left]`, then
   `left += 1`.
6. &nbsp;&nbsp;Record `best = max(best, right - left + 1)`.
7. Return `best`.

Two details that are easy to get wrong:

- The multiplier is `nums[right]`, the window's **maximum**, never `nums[left]` and never the
  element being removed. The target is the top of the group.
- The comparison is `> k`, strictly. A cost of exactly `k` is affordable — the budget is "at most
  `k`", and example 1 (`[1,2,4]`, `k = 5`) spends exactly 5, so a `>=` here fails the first
  official test.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def maxFrequency(self, nums: List[int], k: int) -> int:
        nums.sort()

        best = 1
        window_sum = 0
        left = 0

        for right, target in enumerate(nums):
            window_sum += target

            # Cost of lifting every element of nums[left..right] up to target.
            while target * (right - left + 1) - window_sum > k:
                window_sum -= nums[left]
                left += 1

            best = max(best, right - left + 1)

        return best
```

`nums.sort()` sorts **in place**, which mutates the caller's list. LeetCode does not care, but say
it out loud — and use `nums = sorted(nums)` instead if the interviewer treats the input as
read-only.

---

# 10. Optimal Complexity

## Time Complexity

**O(n log n), dominated entirely by the sort.**

- The sort is O(n log n) comparisons — about `10^5 × 17 ≈ 1.7·10^6` at the constraint maximum.
- The sweep is **O(n) amortized**. `right` takes exactly `n` values. `left` only ever increases and
  is bounded above by `right < n`, so across the whole run the `while` body executes at most `n`
  times in total — even though a single iteration of the outer loop can run it many times. Every
  execution of either loop body is O(1): one multiply, one subtract, one compare, one add.
- Total: `O(n log n) + O(n) = O(n log n)`.

It is worth being explicit that **the sort is the bottleneck**, because that is what tells you where
to look if asked to go faster: not at the window, which is already linear, but at the sort. Since
`nums[i] <= 10^5`, a counting sort replaces it and makes the whole algorithm **O(n + V)** — which
is better than O(n log n) when `V = O(n)`, as it is here.

## Space Complexity

**O(1) auxiliary** in terms of variables — `left`, `window_sum`, `best`, and the loop variables.
There is no prefix-sum array, no map, no recursion.

The honest footnote: CPython's `list.sort` is Timsort, which can allocate up to O(n) temporary
space in the worst case, so "O(1) extra space" is a statement about the algorithm, not about the
process's peak memory. If the interviewer wants a strict bound, say "O(1) beyond the sort".

---

# 11. Why Is This Optimal?

Reading the whole input is necessary — changing a single element can change the answer (turn one
value of `[5,5,5]` into `10^5` and, for small `k`, the answer drops from 3 to 2) — so **Ω(n)** is a
valid lower bound, and the window pass already matches it.

The `log n` factor is *not* proven necessary, and it would be an overclaim to say this is optimal
full stop:

- With values bounded by 10⁵, replacing the comparison sort with a **counting sort** gives
  **O(n + V)** time and O(V) space. For these constraints (`n, V <= 10^5`) that is a genuine
  asymptotic improvement over O(n log n).
- Without a value bound, a comparison-based algorithm would need Ω(n log n) if it had to sort — but
  the problem does not obviously *require* a full sort, so no clean lower bound follows.

So: **this is the standard interview-optimal solution.** The tradeoff to name is that O(n log n)
with O(1) extra space and six lines of code beats O(n + V) with a 10⁵-entry counting array and
twice the code, unless the interviewer specifically asks to exploit the bounded values.

---

# 12. Correctness Reasoning

The algorithm is correct because four claims chain together.

**Claim 1 — the target may be assumed to be the maximum of its own group.** Given any feasible
solution with target `t` and group `S`, let `m = max(S) <= t`. Retargeting to `m` costs
`Σ(m - v) <= Σ(t - v) <= k` and keeps `|S|`. So no optimum is lost by only considering targets that
are array values, chosen as the maximum of their group.

**Claim 2 — for a fixed target, the optimal group is a contiguous window ending at that target in
sorted order.** Fix target `nums[r]` in the sorted array and suppose an optimal group of size `c`
uses some index `i < r` while skipping some index `j` with `i < j <= r`. Then `nums[j] >= nums[i]`,
so swapping `j` in for `i` changes the cost by `(nums[r] - nums[j]) - (nums[r] - nums[i]) =
nums[i] - nums[j] <= 0` — never worse. Repeating the exchange pushes the group into the `c` indices
immediately at and below `r`. Hence checking only contiguous windows loses nothing.

**Claim 3 — the cost formula is exact.** `Σ_{i=l..r} (nums[r] - nums[i]) = (r - l + 1)·nums[r] −
Σ_{i=l..r} nums[i]`, and the invariant guarantees `window_sum` equals that sum at the moment of
the test. Every term is non-negative because `nums[r]` is the window's maximum in a sorted array —
which is also why this expression cannot silently go negative and mask an error.

**Claim 4 — for each `r`, the algorithm finds the longest feasible window ending at `r`.** By
invariant clause (2) the reported window is feasible, and by clause (3) every longer one ending at
`r` is not. Clause (3) survives the monotone advance of `left` because of fact (B) in section 6:
cost never decreases when the right end moves right, so a rejected left endpoint stays rejected.

**Putting it together.** By Claims 1 and 2 some optimum is a contiguous sorted window `[l*, r*]`
levelled to `nums[r*]`. The iteration with `right = r*` computes the longest feasible window ending
at `r*`, whose length is therefore `>= r* - l* + 1`. And every length the algorithm records is
genuinely achievable (Claims 3 and the feasibility test), so it never overstates. Hence the maximum
recorded is exactly the optimum.

**Termination.** `right` advances `n` times; `left` only increases and is bounded by `right`; the
`while` guard is false whenever `left == right` (cost 0 ≤ k), so the inner loop cannot run past the
right pointer.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single element | `nums = [7], k = 10^5` → `1` | Returning 0, or an empty-window off-by-one | The one iteration has `left == right`, cost 0, length 1 |
| All values equal | `nums = [5,5,5,5], k = 1` → `4` | Assuming budget must be spent, or a cost formula that goes negative | Cost is `5·4 − 20 = 0` for the whole array; nothing shrinks |
| Gap wider than the budget | `nums = [1, 10^5], k = 1` → `1` | Letting the window stay at width 2 with a `>=` comparison | Cost `10^5·2 − (1+10^5) > 1`, so `left` advances and the answer is 1 |
| Budget exactly covers the gap | `nums = [1, 10^5], k = 10^5 − 1` → `2` | Using `>= k` instead of `> k`, rejecting an affordable window | The guard is strict `> k`, so an exactly-`k` cost is kept |
| Reverse-sorted input | `nums = [9,7,5,3,1], k = 6` → `3` | Forgetting to sort — the formula then produces negative "costs" and nonsense windows | The first line sorts; the formula assumes `nums[right]` is the window max |
| Duplicates beating larger values | `nums = [2,2,2,8,8], k = 1` → `3` | Assuming the best target is the largest value or the most frequent value | Every right endpoint is tried, including the run of 2s at cost 0 |
| Answer at the very start / very end | `[1,1,1,2,2,2,3], k = 3` → `6`; `[1,4,4,4,4], k = 1` → `4` | A loop that skips the first or last index, or `best` seeded from the wrong place | `best` is updated on every iteration, including `right = 0` and `right = n-1` |
| Budget larger than anything needed | `nums = [3,3,3,1], k = 10^5` → `4` | An early `break` when the budget "runs out" | The window simply never shrinks; the answer is `n` |
| Maximum magnitudes | `n = 10^5`, `nums[i] = 10^5` | `nums[right] * width` reaching `10^10` — 32-bit overflow in Java/C++ | Python ints are arbitrary precision; in Java use `long` for the product |

---

# 14. Dry Run the Optimal Solution

`nums = [1, 4, 8, 13]`, `k = 5`. Already sorted. Expected answer: **2**.

`cost = target × width − window_sum`, where `target = nums[right]`.

| right | target | window_sum after add | window | width | cost | > k? | action | best |
| ----: | -----: | -------------------: | ------ | ----: | ---: | ---- | ------ | ---: |
| 0 | 1 | 1 | `[1]` | 1 | `1·1−1 = 0` | no | — | 1 |
| 1 | 4 | 5 | `[1,4]` | 2 | `4·2−5 = 3` | no | — | **2** |
| 2 | 8 | 13 | `[1,4,8]` | 3 | `8·3−13 = 11` | **yes** | drop `1` → sum 12, left = 1 | |
| 2 | 8 | 12 | `[4,8]` | 2 | `8·2−12 = 4` | no | — | 2 |
| 3 | 13 | 25 | `[4,8,13]` | 3 | `13·3−25 = 14` | **yes** | drop `4` → sum 21, left = 2 | |
| 3 | 13 | 21 | `[8,13]` | 2 | `13·2−21 = 5` | no | cost equals `k` exactly — affordable | 2 |

Return **2**. The last row is the case that a `>=` comparison would break: cost is exactly the
budget, and the window is legitimately kept.

For contrast, `nums = [1, 2, 4]`, `k = 5` → at `right = 2` the window is the whole array with cost
`4·3 − 7 = 5 <= 5`, so it never shrinks and the answer is **3** — matching the official example
where `[1,2,4]` becomes `[4,4,4]`.

---

# 15. How I Would Explain This While Coding

> "I can only increment, so a group of elements can only be levelled *up* to a common value, and
> that value has to be at least the group's maximum. Raising it any higher just costs more per
> element for no benefit, so the target is exactly the group's maximum — which means I only need to
> consider array values as targets.
>
> Given a target, the cheapest elements to raise are the ones closest below it. Positions don't
> matter in this problem, so I'll sort, and then 'the values closest below the target' is just the
> block of entries to its left. Now every candidate answer is a contiguous window in the sorted
> array, levelled up to its own right end.
>
> The cost of levelling a window is the rectangle minus the bars: `nums[right] × width −
> window_sum`. I keep `window_sum` as a running total, so that test is O(1).
>
> The two pointers are justified because cost only goes down as I move the left end right, and only
> goes up as I move the right end right — so a left endpoint I've already rejected can never become
> affordable again, and left never has to move backwards. That makes the scan linear.
>
> The whole thing is O(n log n) for the sort plus O(n) for the sweep, with constant extra space.
> The one comparison to be careful about is that the cost is allowed to equal k."

---

# 16. How I Should Code It in an Interview

1. **Sort first, on its own line, and say why**: positions are irrelevant, and sorting is what makes
   "the values just below the target" contiguous. Every later line depends on it.
2. Declare `best = 1`, `window_sum = 0`, `left = 0` and state what `window_sum` means
   (`sum(nums[left..right])`).
3. Loop with `for right, target in enumerate(nums)` so the target has a name. Writing `nums[right]`
   three times in the cost expression is how people accidentally type `nums[left]` once.
4. **Add the entering element to `window_sum` before the shrink loop.** The width and the sum must
   describe the same window when the cost is evaluated.
5. Write the shrink as a `while`, not an `if` — one new element can push the cost far over budget
   and require several removals.
6. Inside the shrink, **subtract before advancing**: `window_sum -= nums[left]` then `left += 1`.
   Reversed, you subtract the wrong element and the sum silently drifts.
7. Update `best` after the loop, not inside it.

Order-of-operations traps worth stating out loud:

> **Shrink *after* updating the sum, and update `best` *after* shrinking.** Those two orderings are
> the whole skeleton. Computing the cost before adding `nums[right]` measures a window that does not
> exist; recording `best` before shrinking records an unaffordable window.

> **The multiplier is `nums[right]`, the window maximum.** Using `nums[left]` computes a negative
> "cost", the `while` never fires, and the function returns `n` on every input — a bug that passes
> `[5,5,5,5]` and fails everything else.

> **Use `> k`, not `>= k`.** The budget is "at most `k`", and the first official example spends
> exactly `k`. This single character is the most common wrong answer here.

> **Do not forget that `nums.sort()` mutates the input.** If the caller (or a differential test)
> reuses the list afterwards, sort a copy instead. Mention it; it reads as production sense.

> **In Java/C++, cast the product to 64-bit.** `nums[right] * width` reaches `10^5 × 10^5 = 10^10`,
> which overflows a 32-bit int and produces a garbage (possibly negative) cost. Python is immune,
> but saying it shows you know where the landmine is.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 2, 4], k = 5
Expected: 3
The official example that spends the budget exactly. Catches `>= k` in the shrink condition,
which would reject the full window and return 2.
```

```text
nums = [1, 4, 8, 13], k = 5
Expected: 2
Forces the left pointer to advance twice at different right endpoints. Catches an `if` instead
of a `while`, and catches a sum that drifts because of a subtract/advance ordering bug.
```

```text
nums = [9, 7, 5, 3, 1], k = 6
Expected: 3
Reverse-sorted input. Catches a missing sort outright — without it the cost formula goes
negative, the window never shrinks, and the answer comes back as 5.
```

```text
nums = [2, 2, 2, 8, 8], k = 1
Expected: 3
The best target is neither the largest value nor the last element. Catches an implementation
that only considers the array maximum as the target.
```

```text
nums = [7], k = 100000
Expected: 1
Minimum input with a huge budget. Catches an empty-window off-by-one and a `best` initialised
to 0 that is never updated.
```

```text
nums = [1, 100000], k = 99999   (and k = 99998)
Expected: 2                     (and 1)
The exact-budget boundary at the constraint extremes. Catches an off-by-one in the comparison
and any 32-bit overflow in the product.
```

---

# 18. Common Interview Mistakes

- **Forgetting to sort.** The cost identity `width × nums[right] − window_sum` is only a cost when
  `nums[right]` is the window's maximum. Unsorted, it can be negative, the shrink loop never fires,
  and the function returns `len(nums)` — which passes any test whose answer happens to be `n`.
- **Using `>= k` in the shrink condition.** Off by one in the budget; fails the first official
  example.
- **Levelling to the window's minimum.** A leftover instinct from "make all elements equal"
  problems where decrements are allowed. Here you cannot decrease anything, so the minimum is not a
  legal target for the larger elements.
- **Levelling to the median.** The correct answer for the *absolute-difference* version of this
  problem, and wrong here for the same reason: with increments only, the target must be at least the
  maximum.
- **Using `if` instead of `while` for the shrink.** One new element can require several removals; an
  `if` leaves the window unaffordable and overstates the answer.
- **Recomputing `sum(nums[left:right+1])` inside the loop.** That is O(n) per iteration and quietly
  restores O(n²) — the same trap as calling `nums.index()` inside a "linear" loop.
- **Binary searching the left endpoint for every right** without noticing the two-pointer works.
  It is correct and still O(n log n) overall, but it is more code and it hides the monotonicity
  argument that the interviewer wants to hear.
- **Claiming O(n) time.** The sweep is O(n), but the sort is not; the honest answer is O(n log n)
  unless you actually write the counting sort.
- **Not stating why `left` never moves backwards.** Without fact (B) the two-pointer is a guess.
  Saying it out loud is the difference between "I remember this trick" and "I can derive it".

---

# 19. Pattern Recognition

## Main Pattern

**Sort + variable-size sliding window with an O(1) budget test.** The window's feasibility is
evaluated from a running aggregate (here a sum), and both pointers move forward only.

## What clues should make me think of it?

- A **budget** (`k` operations, `k` coins, `k` changes) that is spent to make elements agree, plus a
  request to maximise how many elements agree.
- **Positions do not matter** — the statement never mentions order, adjacency or indices — which is
  explicit permission to sort. Conversely, if the problem says "subarray", sorting is forbidden and
  this pattern does not apply.
- The cost of a candidate group is a **sum of differences from an extreme**, which a prefix sum or
  running sum evaluates in O(1).
- The feasibility test is **monotone in both pointers**: shrinking helps, extending hurts.

## When should I NOT use this pattern?

- When the problem asks about a **contiguous subarray of the original array** — sorting destroys the
  positions you were asked about.
- When operations are **bidirectional** (increase or decrease). Then the cheapest common value is
  the group's **median**, not its maximum, and the cost function needs prefix sums on both sides of
  the median. The window still works, but the formula is different.
- When the cost is **not monotone** in the window bounds — e.g. if raising an element also had a
  discount past some threshold — because then a rejected left endpoint might become viable again
  and the two-pointer is unsound.
- When you need **which** elements form the answer and there are ties you must resolve by original
  position — the sort has thrown that information away unless you carry indices along.

## Related pattern

**Binary search on the answer** solves the same problem from the other side (section 21): the
predicate "is some window of length `w` affordable?" is monotone in `w`, so you can binary search
`w` instead of sweeping. The same duality appears in 012 *Koko Eating Bananas* and 090 *Capacity To
Ship Packages Within D Days*, where binary-search-on-answer is the primary tool. On the window side,
029 *Fruit Into Baskets* and 080 *Length of Longest Subarray With at Most K Frequency* are the same
two-pointer skeleton with a different feasibility test; 130 *Shortest Subarray with Sum at Least K*
is the cautionary sibling, where negative values break monotonicity and force a monotonic deque
instead.

---

# 20. Interview Follow-Ups

**"What if you could also decrement?"**
Then a group can be levelled to any value, and the cost `Σ|t − v|` is minimised at the group's
**median**, not its maximum. The window structure survives — the group is still contiguous in
sorted order — but the cost needs prefix sums and splits at the median:
`cost = (median·leftCount − leftSum) + (rightSum − median·rightCount)`. The two-pointer monotonicity
has to be re-argued, and binary searching the window length is the safer route.

**"Return the value that achieves the maximum frequency, not just the count."**
Record `nums[right]` whenever `best` improves. Note the value may not be unique; ask which one they
want.

**"What if `k` can be up to 10^18?"**
Python handles it natively. In Java/C++ take `k` as `long` and make sure the product
`nums[right] * width` is computed in 64-bit — with a 10⁹-magnitude value and `n = 10^5`, the product
reaches 10¹⁴, which still fits in `long` but never in `int`.

**"Can you beat O(n log n)?"**
Yes, given the value bound: counting-sort the values into a 10⁵-entry array and run the same window
over the expanded sorted sequence, giving O(n + V) time at the price of O(V) space. Whether that is
an improvement depends on how `V` compares to `n log n`.

**"What if each element had its own increment cost?"**
The greedy "take the largest values below the target" breaks, because cheap-to-raise small elements
may now beat expensive-to-raise large ones. For a fixed target it becomes a knapsack-flavoured
selection — sort by individual cost and take greedily, which no longer coincides with a contiguous
window, so the sliding window is lost.

**"What if you must use exactly `k` operations?"**
The answer is unchanged whenever any leftover budget can be dumped into an element outside the
group (raising it further never lowers the group's frequency). The only awkward case is `n = 1`,
where every operation lands on the single element and the frequency stays 1 regardless.

---

# 21. Alternative Optimal Approach

**Binary search on the window length, with prefix sums.**

The feasibility predicate "some block of `size` sorted elements can be levelled within `k`" is
**downward closed**: if a block of size `w` is affordable, dropping its smallest element leaves a
block of size `w − 1` whose cost is no larger (each remaining element still faces the same or a
smaller maximum). So feasibility is monotone in `size`, and the largest feasible size can be found
by binary search, testing each candidate size with one linear scan over prefix sums.

```python
from itertools import accumulate
from typing import List


class SolutionBinary:
    def maxFrequency(self, nums: List[int], k: int) -> int:
        nums = sorted(nums)
        prefix = [0] + list(accumulate(nums))

        def is_feasible(size: int) -> bool:
            """Can some block of `size` sorted elements be levelled within k?"""
            for right in range(size - 1, len(nums)):
                block_sum = prefix[right + 1] - prefix[right + 1 - size]
                if nums[right] * size - block_sum <= k:
                    return True
            return False

        low, high = 1, len(nums)          # size 1 is always feasible: it costs 0
        while low < high:
            mid = (low + high + 1) // 2   # bias up: low stays feasible
            if is_feasible(mid):
                low = mid
            else:
                high = mid - 1

        return low
```

- **Time: O(n log n)** — the sort, plus `log n` feasibility checks at O(n) each. Asymptotically the
  same as the sliding window, but with a worse constant: it scans the array ~17 times instead of
  once.
- **Space: O(n)** for the prefix-sum array, against O(1) for the window.

Why keep it in your head anyway: the monotonicity it relies on ("shorter is always at least as
affordable") is easier to *see* than the two-pointer's "a rejected left endpoint stays rejected", so
it is a safe fallback if you cannot convince yourself the pointers are sound under pressure. It is
also the version that generalises most smoothly to the decrement-allowed follow-up, where the
two-pointer argument gets delicate. Note the `mid = (low + high + 1) // 2` rounding: searching for
the **largest** feasible value requires biasing `mid` upward, or the loop hangs when
`high == low + 1`.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Sort, then a forward-only sliding window with an O(1) cost test
**Brute Force:** Try every target value from `min` to `max`; greedily buy the cheapest deficits
**Brute Time:** O(V · n log n) ≈ 10¹¹ at the limits — infeasible
**Bottleneck:** Nearly every candidate target is redundant, and each one re-sorts the same prices
from scratch
**Key Insight:** The target may be assumed to be the group's own maximum (raising higher costs more
and buys nothing), and the cheapest elements to raise are the ones just below it — so after sorting,
every candidate group is a contiguous window ending at its target
**Optimal Algorithm:** Sort; sweep `right`; `window_sum += nums[right]`; while
`nums[right]·(right−left+1) − window_sum > k`, drop `nums[left]`; answer is the longest window
**Optimal Time:** O(n log n) — the sort dominates; the sweep is O(n) amortized since neither pointer
moves backwards
**Optimal Space:** O(1) beyond the sort
**Invariant:** after shrinking, `window_sum == sum(nums[left..right])`, the window is affordable,
and every wider window ending at `right` is not — so its length is the best frequency with
`nums[right]` as target
**Main Edge Case:** cost exactly equal to `k` (`[1,2,4]`, `k = 5` → 3) must be accepted
**Main Coding Trap:** Sort first; multiply by `nums[right]` (the window **max**), not `nums[left]`;
and use `> k`, never `>= k`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no Python files, no
notebooks. Searching by problem title, by the LeetCode slug
`frequency-of-the-most-frequent-element`, and by the normalised filename returned nothing to
compare against.

If an implementation turns up later, the four things to check are: (a) is there a sort before the
window; (b) is the cost computed against `nums[right]` rather than `nums[left]`; (c) is the shrink
guard `> k` rather than `>= k`; and (d) is the running `window_sum` updated on both the entering and
the leaving element, with the subtraction happening before `left` advances.
