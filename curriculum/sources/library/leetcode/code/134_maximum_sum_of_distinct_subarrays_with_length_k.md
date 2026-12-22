# Maximum Sum of Distinct Subarrays With Length K

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/maximum-sum-of-distinct-subarrays-with-length-k
**Topics:** Array, Hash Table, Sliding Window
**Main Pattern:** Fixed-size sliding window with a frequency map and a rolling sum
**CSV Position:** 134
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an integer array `nums` and an integer `k`. Look at every **contiguous** block
of exactly `k` consecutive elements. Some of those blocks contain a repeated value; throw
those away. Among the ones that survive — the blocks whose `k` values are pairwise distinct —
return the largest sum. If no block survives, return `0`.

The details that actually change the code:

- **Contiguous, and the length is fixed at `k`.** We do not get to pick elements freely, and
  we do not get to pick the length. There are exactly `n - k + 1` candidate blocks and their
  left ends are `0, 1, 2, …, n - k`. Nothing to search over; only something to *filter*.
- **"All the elements … are distinct"** means distinct *values*, not distinct indices. Every
  subarray already has distinct indices, so that reading would make the condition vacuous.
- **Return the sum, not the subarray.** So we never have to remember where the best block was.
- **`1 <= nums[i] <= 10^5`** — every value is strictly positive. This is quietly important:
  it means every valid block has a sum of at least `k >= 1`, so a real answer is never `0`,
  so the sentinel `0` for "nothing found" can never be confused with a legitimate answer.
- **`1 <= k <= nums.length <= 10^5`** — `k` never exceeds `n`, so at least one block of length
  `k` exists. It just may not be valid.

What makes it non-trivial: two things must be tracked at once as the block slides — the
**sum** (easy) and whether the block is **duplicate-free** (less easy). The naive way to
re-check "duplicate-free" is to rebuild a set of `k` elements at every position, and that is
exactly the cost we need to design away.

---

# 2. What Should I Say First in an Interview?

A natural opening order:

1. Restate it, stressing "contiguous", "exactly length `k`", and "distinct values".
2. Confirm the two things that decide the shape of the answer: are the values positive
   (it decides whether `0` is a safe initial best), and is `k <= n` guaranteed.
3. Run the given example by hand for two windows so the interviewer sees you understand the
   filter, not just the sum.
4. Name the brute force and its cost, then say where the waste is before you optimise.

Something you could actually say:

> "So I slide a fixed window of length `k` across the array. For each position I need two
> facts: the sum of the window, and whether all `k` values inside it are different. If they
> are, the window is a candidate; otherwise I skip it, and I want the biggest candidate sum.
> Take `[1,5,4,2,9,9,9]` with `k = 3`: `[1,5,4]` is fine, sum 10; `[5,4,2]` is fine, sum 11;
> `[4,2,9]` is fine, sum 15; `[2,9,9]` has two nines so it's out. Answer 15.
> The obvious solution is to build a set for each of the `n - k + 1` windows, which is O(n·k).
> With `n` at 10⁵ and `k` at 50 000 that's 5×10⁹ operations, so it won't fly — but let me
> write it first and then look at what it recomputes."

---

# 3. Clarifying Questions

- Are the values guaranteed positive, or can they be zero or negative? (Here they are
  positive — and I want to say why I care: with negatives, returning `0` when a valid window
  exists but has a negative sum would be wrong, so the "no valid window" sentinel and the
  running maximum have to be kept apart.)
- Is `k <= n` guaranteed, or do I have to handle `k > n` by returning `0`?
- Do I return the sum or the subarray itself?
- If several windows tie for the best sum, does it matter which one is "the" answer?
  (It does not — we return a number.)
- How large can the values get? This decides whether a plain array indexed by value is
  available as an alternative to a hash map.

**Which constraints decide the algorithm:** `n` up to `10^5` with `k` allowed to be as large
as `n` makes `O(n·k)` up to about `5×10^9` element touches — dead on arrival, so the target is
`O(n)` or at worst `O(n log n)`. Values bounded by `10^5` mean a `10^5 + 1`-slot count array is
a legal (and faster-in-practice) substitute for a dictionary. Values bounded *below* by `1`
are what license `best = 0` as both the initial value and the "nothing found" answer.

---

# 4. What Should I Notice?

### "The length of the subarray is `k`"

The window length is **fixed**, not chosen. That single word removes an entire dimension of
search: once the right end is at index `right`, the left end is forced to `right - k + 1`.
Compare this with the "longest substring without repeating characters" family, where the left
end moves *in response* to a violation. Here the left end moves mechanically, one step per
step, and a violation does not shrink anything — it only disqualifies the current window.
So this is a **fixed-size** window, and fixed-size windows are the easy kind: one element
enters and one element leaves on every step, forever.

### "Subarray sum"

A quantity that is a sum over the window is trivially maintainable: `+= entering`,
`-= leaving`. There is no reason to ever re-add `k` numbers. That is the standard rolling-sum
reflex, and it is half the solution.

### "All the elements of the subarray are distinct"

This is a property of the window's *multiset*, and — crucially — it is a property that can be
**maintained incrementally** rather than recomputed. Whenever a problem asks for a
multiset property of a sliding window, the structure to reach for is a **count map**:
`value -> how many copies are currently inside`. Adding and removing an element are both O(1)
updates to that map.

### The equivalence that makes it cheap: distinct ⟺ `len(freq) == k`

This is the observation the whole solution turns on, so it is worth deriving rather than
asserting. Let `freq` be the count map of a window of length `k`, holding only keys with a
positive count. Then:

- the counts sum to `k`, since every one of the `k` positions contributes exactly 1;
- every key present has a count of at least 1;
- therefore `len(freq) <= k`, since `len(freq)` distinct keys each contributing at least 1
  cannot sum to more than `k` unless there are at most `k` of them;
- and equality `len(freq) == k` forces **every** count to be exactly 1 — if any count were 2
  or more, the remaining `len(freq) - 1` keys would have to cover more than they can, so the
  key count would drop below `k`.

So "all `k` values are distinct" and "the map has exactly `k` keys" are the same statement.
That converts an O(k) check (build a set, compare sizes) into an O(1) check (read `len`).
The catch — and it is the one bug people hit — is that `len(freq)` only means "distinct values
in the window" if keys whose count falls to zero are **deleted**. A `defaultdict` will happily
keep a `9 -> 0` entry around and inflate `len(freq)` forever.

### "Return 0 if no subarray meets the conditions"

Combined with `nums[i] >= 1`, this tells us the answer for "nothing found" is the same as the
identity element of `max` over the positive numbers. So one variable `best = 0` does both jobs.
If the constraint had allowed negatives, it would not, and we would need a separate "found
anything?" flag — worth saying out loud, because it shows you read the constraint rather than
pattern-matched on it.

---

# 5. Brute-Force Approach

## Intuition

There are `n - k + 1` windows. Take each one, ask the two questions directly: are its values
distinct, and what is its sum? Python answers both in one line each — `len(set(window)) == k`
and `sum(window)`. Keep the biggest passing sum.

## Algorithm

1. Set `best = 0`.
2. For each `start` from `0` to `n - k`:
3. &nbsp;&nbsp;Slice out `window = nums[start : start + k]`.
4. &nbsp;&nbsp;If `len(set(window)) == k`, the window is valid; update
   `best = max(best, sum(window))`.
5. Return `best`.

## Python Code

```python
from typing import List


class Solution:
    def maximumSubarraySum(self, nums: List[int], k: int) -> int:
        n = len(nums)
        best = 0

        for start in range(n - k + 1):
            window = nums[start:start + k]
            if len(set(window)) == k:
                best = max(best, sum(window))

        return best
```

## Time Complexity

The loop runs `n - k + 1` times. Each iteration does three things that each cost `Θ(k)`:
copying the slice, building the set, and summing. So the total is
`(n - k + 1) × Θ(k)` — that is `Θ(k·n - k²)`, maximised at `k = n/2`, giving `Θ(n²/4)`.
Written the usual way, **O(n·k)**. At `n = 10^5, k = 5×10^4` that is about
`5×10^4 × 5×10^4 = 2.5×10^9` element touches — minutes, not seconds, in Python.

## Space Complexity

**O(k)** auxiliary: the slice and the set both hold up to `k` elements. They are rebuilt and
discarded each iteration, so the peak is one window's worth, not `n`.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is very concrete. Windows at `start` and `start + 1` share `k - 1` of their
`k` elements. The brute force nevertheless:

- **re-adds** all `k` numbers to compute a sum that differs from the previous sum by exactly
  two terms, and
- **re-hashes** all `k` numbers into a brand-new set to answer a distinctness question whose
  answer differs from the previous one by, again, exactly two element changes.

Every element of the array is copied, hashed and added roughly `k` times. The information
from the previous window is computed, used once, and thrown away.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Fix an index `i` in the middle of the array. How many windows contain it? Exactly `k` of
them (all starts from `i - k + 1` to `i`, clipped at the ends). The brute force does full
work — a copy, a hash, an addition — for `nums[i]` inside **each** of those `k` windows. That
is the `k` factor: not `k` different questions, but the same element re-examined `k` times
because we keep starting from scratch.

And the transition between consecutive windows is tiny. Going from `nums[s … s+k-1]` to
`nums[s+1 … s+k]`:

- one element leaves: `nums[s]`;
- one element enters: `nums[s+k]`;
- the other `k - 1` are untouched, in the same quantities, in the same order.

## What information do I wish I had?

> "When the window shifts by one, I wish I could update both facts I care about — *the sum*
> and *whether the window is duplicate-free* — in O(1), using only the two elements that
> changed, without re-reading the `k - 1` that didn't."

For the sum this wish is obviously grantable: a sum is a running total, so
`sum_new = sum_old + entering - leaving`. There is no cleverness needed.

For distinctness the wish looks harder, because "are these `k` things all different" does not
obviously decompose. But it does, if we stop thinking about "the window" and start thinking
about **how many copies of each value the window holds**. Distinctness is then just
"every count is 1", and counts *are* incrementally updatable: the entering element bumps one
count up, the leaving element bumps one count down, everything else is untouched.

## What data structure or technique provides that?

A **hash map from value to its count inside the current window**, plus a single integer
holding the running sum.

- `freq[entering] += 1`, `window_sum += entering` — O(1).
- `freq[leaving] -= 1`, `window_sum -= leaving`, and delete the key if the count hits 0 — O(1).

Then the validity test needs to be O(1) too, or we have gained nothing. Scanning
`all(c == 1 for c in freq.values())` would be O(k) and would put the `k` factor straight back.
This is where the equivalence from section 4 earns its keep: because the window always holds
exactly `k` elements, **`len(freq) == k` is precisely "all counts are 1"**, and `len()` on a
Python dict is O(1) — it is a stored field, not a walk.

(There is a second bookkeeping style that gets the same O(1) test: keep an integer
`duplicates` counting how many values currently have a count of at least 2, incrementing it
when a count goes `1 -> 2` and decrementing it when a count goes `2 -> 1`, and test
`duplicates == 0`. It is equivalent, and it is what you would use if you replaced the dict
with a plain array of counts, where there is no `len()` to read.)

Why a **map** and not a **set**: a set can tell you a value is present but not how many copies
there are, so when `nums[s]` leaves you cannot tell whether to remove it from the set — another
copy might still be inside the window. Counts are exactly the missing information.

Why not sorting: any sort throws away adjacency, and adjacency *is* the problem — we need
contiguous blocks.

## What complexity does that remove?

It removes the `k` factor entirely. Each of the `n` steps does a constant number of dictionary
operations, one addition, one subtraction and one comparison. Total work goes from
`(n - k) × Θ(k)` to `n × O(1)`: **O(n·k) → O(n)**, with space dropping from a rebuilt-every-step
O(k) to a maintained O(k). The check that was O(k) per window becomes a single `len()` read.

---

# 7. Optimal Approach

## Core Idea

Walk `right` from `0` to `n - 1`, treating `nums[right]` as the element entering the window.
Once the window would be longer than `k` (that is, from `right = k` onwards), evict
`nums[right - k]` — the element that has just fallen off the left end. Maintain, at all times,
`freq` (value → count inside the window) and `window_sum` (sum of the window). From
`right = k - 1` onwards the window is exactly `k` long, and at that moment the window is
valid iff `len(freq) == k`, in which case its sum is a candidate for the answer.

## Why This Works

Every one of the `n - k + 1` length-`k` windows appears exactly once, at the step where its
right end is the current index — `right = k - 1` gives `nums[0 … k-1]`, `right = k` gives
`nums[1 … k]`, and so on up to `right = n - 1` giving `nums[n-k … n-1]`. Nothing is skipped
and nothing is visited twice. For each of them we compute the two facts exactly (not
approximately, not lazily), so the filter is exact and the maximum is over precisely the set
of valid windows.

## Invariant

**After the add-and-evict block of the iteration for index `right`:**

- `freq` maps each value present in `nums[max(0, right-k+1) … right]` to its exact number of
  occurrences in that range, and contains **no** key with count 0;
- `window_sum` equals the sum of that same range;
- consequently `len(freq)` equals the number of distinct values in that range, and once
  `right >= k - 1` the range has exactly `k` elements, so `len(freq) == k` holds if and only if
  those `k` elements are pairwise distinct;
- `best` is the maximum sum over all valid windows whose right end is `<= right`, or `0` if
  there are none yet.

The `del freq[leaving]` line is not cosmetic — it is what makes the third bullet true. Without
it, `len(freq)` counts values that *used to be* in the window, and the validity test silently
becomes "the number of values ever seen in the last few windows equals `k`", which is not the
same predicate at all.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(nums)`. If `k > n` there is no window at all — return `0`. (Unreachable under
   the stated constraints, but it makes the function total and costs one comparison.)
2. Create `freq` as a `defaultdict(int)`, and set `window_sum = 0` and `best = 0`.
3. Loop `right` from `0` to `n - 1`, with `value = nums[right]`:
4. &nbsp;&nbsp;**Add** the entering element: `freq[value] += 1` and `window_sum += value`.
5. &nbsp;&nbsp;**Evict**, but only when the window has grown past `k` — that is, when
   `right >= k`. The element leaving is `nums[right - k]`. Decrement its count, subtract it
   from `window_sum`, and if its count reached 0, `del` the key.
6. &nbsp;&nbsp;**Test**, but only when the window is exactly full — that is, when
   `right >= k - 1`. If `len(freq) == k`, the window is duplicate-free, so
   `best = max(best, window_sum)`.
7. Return `best`.

Two boundaries deserve to be said out loud because they differ by one on purpose:
**evict at `right >= k`, test at `right >= k - 1`.** At `right = k - 1` the window has just
become full and nothing has left yet; the first eviction happens one step later.

---

# 9. Optimal Python Solution

```python
from collections import defaultdict
from typing import List


class Solution:
    def maximumSubarraySum(self, nums: List[int], k: int) -> int:
        n = len(nums)
        if k > n:
            return 0

        freq = defaultdict(int)   # value -> how many copies sit inside the window
        window_sum = 0
        best = 0

        for right, value in enumerate(nums):
            freq[value] += 1
            window_sum += value

            if right >= k:
                leaving = nums[right - k]
                freq[leaving] -= 1
                window_sum -= leaving
                if freq[leaving] == 0:
                    # Drop dead keys, otherwise len(freq) stops meaning
                    # "distinct values currently in the window".
                    del freq[leaving]

            # From here the window is exactly nums[right-k+1 .. right].
            if right >= k - 1 and len(freq) == k:
                best = max(best, window_sum)

        return best
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n) expected.** The loop body executes exactly `n` times. Inside it: one dictionary
increment, one integer add, and — from `right = k` onwards — one dictionary decrement, one
integer subtract, one comparison against zero and at most one `del`. Then one `len()` read
(a stored count on the dict object, not a traversal) and at most one `max`. Every one of those
is O(1) expected, dictionary operations being O(1) on average because they hash the key rather
than compare it against the stored keys. So each element is touched a constant number of
times: once when it enters, once when it leaves. Total **O(n)**.

The honest caveat is the same one that applies to every hash-map solution: dictionary
operations are O(1) *expected*, not worst case. Since the values here are bounded by `10^5`,
you can make it worst-case O(1) by replacing the dict with a `[0] * (10**5 + 1)` list of
counts — but then `len(freq)` is no longer available and you need the `duplicates` counter
described in section 6.

## Space Complexity

**O(k)** auxiliary, and that bound is tight. `freq` never holds more keys than the number of
distinct values inside a `k`-element window, which is at most `k`; the `del` is what keeps
that true, since without it the map would grow towards O(number of distinct values in `nums`),
i.e. O(n). Everything else — `window_sum`, `best`, `right`, `value`, `leaving` — is O(1).
Note this is *strictly better* than the brute force's O(k), which allocates a fresh slice and
a fresh set on every one of the `n - k + 1` iterations; here the same map is reused.

---

# 11. Why Is This Optimal?

Yes, in time, up to constant factors — and the lower-bound argument is easy to defend. Any
correct algorithm must read every element of `nums`. Suppose an algorithm returned an answer
without inspecting `nums[i]`. An adversary can then change `nums[i]`: setting it equal to its
neighbour destroys the validity of up to `k` windows, and setting it to `10^5` can raise the
best sum. Either way the correct answer changes while the algorithm's output cannot, so it was
wrong on one of the two inputs. Reading all `n` elements is therefore necessary, giving an
**Ω(n)** lower bound, and this algorithm is O(n).

Space is not similarly forced. O(k) is what the "distinctness" requirement costs; there is no
O(1)-space method that answers "does this window repeat a value" without some kind of
counting structure, short of re-scanning (which reintroduces the `k` factor).

---

# 12. Correctness Reasoning

**Every valid window is considered.** The set of length-`k` windows is in bijection with their
right ends, which range over `k-1 … n-1`. The loop visits every index in that range, and at
each one the invariant of section 7 says `freq` and `window_sum` describe exactly the window
ending there. So no valid window is skipped.

**No invalid window is ever accepted.** Acceptance requires `len(freq) == k` at a moment when
the window holds exactly `k` elements. By the derivation in section 4 that equality holds if
and only if all counts are 1, i.e. all `k` values are distinct. There is no approximation and
no early exit that could let a repeated value through — a repeat forces some count to 2, which
forces `len(freq) <= k - 1`.

**The reported number is the maximum.** `best` starts at `0` and only ever moves up, via
`max`, and only on accepted windows. So at the end it is `max(0, max of all valid window
sums)`. Because every `nums[i] >= 1`, any valid window sums to at least `k >= 1 > 0`, so the
`0` never masks a real answer: if at least one valid window exists, `best` ends at that
maximum, and if none exists, `best` is still `0`, which is what the problem asks for.

**It terminates.** A single bounded `for` over `n` indices with no back-jumps and no inner
loop.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `k == 1` | `nums = [3,1,4,1,5], k = 1` → `5` | Treating a one-element window as trivially invalid, or an eviction that runs one step too early | A single element is always distinct, so `len(freq) == 1 == k` at every index; eviction starts at `right >= 1`, so index 0 is tested before anything leaves |
| `k == n`, all distinct | `[1,2,3,4], k = 4` → `10` | Loop that stops at `n - k` and never forms the only window | The only test fires at `right = n - 1 = k - 1`, which the loop reaches |
| `k == n` with one repeat | `[1,2,3,1], k = 4` → `0` | Returning the sum anyway, or returning `-inf` | `len(freq) == 3 != 4`, so nothing is accepted and `best` stays `0` |
| All values equal | `[9,9,9,9], k = 2` → `0` | `freq` never shrinking, so `len(freq)` looks right | Counts go to 2, `len(freq) == 1 != 2`; the `del` only fires when a count reaches exactly 0 |
| Best window is invalid, a worse one wins | `[9,9,1,2,3], k = 2` → `10` | Tracking the max sum first and testing validity afterwards | Validity is tested before `best` is updated, so `[9,9]` (sum 18) is never a candidate; `[9,1]` = 10 wins |
| Answer at the first or last position | `[50,40,30,1,1,1], k = 3` → `120`; `[1,1,1,30,40,50], k = 3` → `120` | Off-by-one in either window boundary | Right ends `k-1 … n-1` cover both extremes; the first test happens before the first eviction |
| Duplicate pair farther apart than `k` | `[5,1,2,3,5], k = 3` → `10` | Using a "seen anywhere in the array" set instead of a per-window map | The count of `5` drops back to 0 and its key is deleted when the first `5` leaves the window |
| Long run of one value then a clean tail | `[8]*10 + [1,2,3], k = 3` → `11` | Assuming a run of duplicates permanently poisons the answer | Counts recover as the run scrolls off; the first accepted window is the straddling `[8,1,2]` |

---

# 14. Dry Run the Optimal Solution

`nums = [1, 5, 4, 2, 9, 9, 9]`, `k = 3`

`freq` is shown after both the add and the evict for that step.

| right | value | leaving | `freq` | window_sum | len(freq) | valid? | best |
| ----- | ----: | ------: | ------ | ---------: | --------: | ------ | ---: |
| 0 | 1 | — | `{1:1}` | 1 | 1 | window not full yet | 0 |
| 1 | 5 | — | `{1:1, 5:1}` | 6 | 2 | window not full yet | 0 |
| 2 | 4 | — | `{1:1, 5:1, 4:1}` | 10 | 3 | **yes** (3 == k) | 10 |
| 3 | 2 | 1 | `{5:1, 4:1, 2:1}` | 11 | 3 | **yes** | 11 |
| 4 | 9 | 5 | `{4:1, 2:1, 9:1}` | 15 | 3 | **yes** | 15 |
| 5 | 9 | 4 | `{2:1, 9:2}` | 20 | 2 | no — `9` is doubled | 15 |
| 6 | 9 | 2 | `{9:3}` | 27 | 1 | no | 15 |

Answer: **15**. Notice rows 5 and 6: `window_sum` is 20 and then 27, both larger than 15, and
both correctly rejected because the validity test runs *before* the `max`.

Also notice row 3: `1`'s count fell to 0 and the key vanished from `freq`. Had it stayed as
`1 -> 0`, `len(freq)` would have read 4 at that step and the window would have been rejected
for the wrong reason.

---

# 15. How I Would Explain This While Coding

> "I'm going to slide a window of exactly `k` and keep two things up to date. The first is a
> running sum, which is easy — add the element coming in, subtract the one going out. The
> second is a dictionary counting how many copies of each value are inside the window right
> now. The reason a count map is the right structure is that the window always holds exactly
> `k` elements, so the counts always add up to `k`; and if the counts add up to `k` and there
> are `k` distinct keys, every count has to be 1 — which is exactly 'no duplicates'. So my
> validity test is just `len(freq) == k`, which is O(1).
> One detail I have to get right: when a count drops to zero I delete the key, otherwise
> `len` keeps counting values that already left and the test breaks.
> The other detail is the two boundaries: I evict starting at `right == k` — that's the first
> step where an element actually falls off the left — but I start *testing* one step earlier,
> at `right == k - 1`, because that's when the window first becomes full.
> That's one pass, O(n) time, and the map holds at most `k` keys so O(k) space."

---

# 16. How I Should Code It in an Interview

1. Say the plan in one sentence — fixed window, count map plus rolling sum, validity is
   `len(freq) == k` — *before* typing. It takes ten seconds and it frames everything after.
2. Write the add first: `freq[value] += 1; window_sum += value`. Use `enumerate` so you have
   both `right` and `value` without indexing twice.
3. Write the evict next, guarded by `if right >= k`, and name the outgoing element
   (`leaving = nums[right - k]`) rather than repeating the index expression three times. Then
   decrement, subtract, and **`del` on zero**.
4. Write the test last, guarded by `if right >= k - 1`.

Order-of-operations traps that actually bite here:

> **Evict at `right >= k`, test at `right >= k - 1`.** These two guards are deliberately one
> apart. Using `k` for both silently skips the very first window (`nums[0 … k-1]`), which is
> exactly the window that is the answer in an input like `[50,40,30,1,1,1]`.

> **The element that leaves is `nums[right - k]`, not `nums[right - k + 1]`.** After adding
> `nums[right]` the window spans `right - k … right`, which is `k + 1` elements; the one to
> drop is the leftmost, `right - k`. Getting this wrong shifts every window by one and still
> produces plausible-looking output.

> **Test validity before updating `best`,** not after. `max` first and filter later is a real
> mistake people make when they refactor, and it is invisible on inputs where the best window
> happens to be valid.

> **Delete zero-count keys.** If you find `del` fiddly under pressure, the equivalent
> bookkeeping is an explicit counter of how many values are currently duplicated, which also
> works when `freq` is a plain array of counts rather than a dict:

```python
        for right, value in enumerate(nums):
            freq[value] += 1
            if freq[value] == 2:
                duplicates += 1
            window_sum += value

            if right >= k:
                leaving = nums[right - k]
                if freq[leaving] == 2:
                    duplicates -= 1
                freq[leaving] -= 1
                window_sum -= leaving

            if right >= k - 1 and duplicates == 0:
                best = max(best, window_sum)
```

Note the asymmetry in that variant: on the way *in* you check the count **after**
incrementing (a fresh duplicate is born when a count becomes 2), and on the way *out* you
check **before** decrementing (a duplicate dies when a count of 2 is about to become 1).

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1,5,4,2,9,9,9], k = 3
Expected: 15
The official example. Catches a validity test that runs after the max update: the invalid
windows [2,9,9] and [9,9,9] have sums 20 and 27, both larger than the right answer.
```

```text
nums = [4,4,4], k = 3
Expected: 0
No valid window at all. Catches initialising best to -inf and returning it, and catches a
validity test that is never reached because the loop stops early.
```

```text
nums = [50,40,30,1,1,1], k = 3
Expected: 120
The answer is the very first window. Catches evicting at right >= k-1 instead of right >= k,
which destroys nums[0 .. k-1] before it is ever tested.
```

```text
nums = [5,1,2,3,5], k = 3
Expected: 10   (from [2,3,5])
The two 5s are more than k apart, so no window contains both. Catches using a global "seen"
set instead of per-window counts, and catches forgetting to delete zero-count keys — either
bug makes every window after index 0 look tainted.
```

```text
nums = [3,1,4,1,5], k = 1
Expected: 5
The degenerate window size. Catches an eviction guard that fires at right >= 0, and catches
code that assumes a window needs at least two elements before it can be tested.
```

```text
nums = [8,8,8,8,8,8,8,8,8,8,1,2,3], k = 3
Expected: 11   (from [8,1,2])
A long duplicate run followed by clean values. Catches counts that never recover — e.g. a
frequency map that is only ever incremented — and confirms the first accepted window is the
one straddling the boundary, not the fully-clean [1,2,3] (sum 6).
```

---

# 18. Common Interview Mistakes

- **Keeping `len(set(nums[right-k+1:right+1])) == k` inside the sliding loop.** It looks like
  an optimised solution because the sum is rolling, but the set rebuild is still Θ(k) per
  step, so the whole thing is still O(n·k). If you claim O(n), every operation in the loop
  must actually be O(1).
- **Forgetting `del freq[leaving]`.** The single most common bug here. `len(freq)` then counts
  values that have already left, the test `len(freq) == k` under-fires, and the answer comes
  back too small — often `0` on inputs with any repetition at all.
- **Reaching for the variable-size window template.** This problem *looks* like "longest
  substring without repeating characters", so people write a `while` loop that advances
  `start` past a duplicate. That is solving a different problem: here the length is pinned at
  `k`, a duplicate does not shrink the window, it just disqualifies it. (There *is* a correct
  way to adapt that template — see section 21 — but it needs two separate shrink reasons, and
  people who reach for it by reflex usually implement only one.)
- **Using a set instead of a count map.** A set cannot tell you whether the departing value
  still has another copy inside the window, so removals become guesses.
- **Mixing up the guards** — evicting at `right >= k - 1` (which pre-emptively destroys the
  first window) or testing at `right >= k` (which never tests the first window). Both produce
  correct-looking answers on most random inputs and fail on inputs whose answer sits at the
  start.
- **Initialising `best = float('-inf')`** and returning it unchanged. The problem specifies
  `0` for "nothing found"; the positivity of the values is what makes `0` safe as an initial
  value too, and saying that out loud is better than silently relying on it.
- **Assuming "distinct" means "no two *adjacent* equal elements".** `[1,2,1]` has no adjacent
  repeat and is still invalid for `k = 3`.

---

# 19. Pattern Recognition

## Main Pattern

**Fixed-size sliding window carrying an incrementally-maintained aggregate** — here a rolling
sum plus a frequency map whose key count doubles as an O(1) distinctness test.

## What clues should make me think of it?

- The problem names an **exact length** (`k`) rather than asking you to find the best length.
  That is the signature of the fixed-size variant: one element in, one element out, every step,
  with no `while` loop for shrinking.
- The quantity to optimise is **decomposable over the window** — a sum, a count, an average, a
  min/max — so it can be repaired in O(1) instead of recomputed.
- The validity condition is a property of the window's **multiset** (all distinct, at most `d`
  distinct, contains a given multiset), which is what count maps are for.
- `n` is large enough (`10^5`) that the per-window O(k) work is the thing that has to go.

## When should I NOT use this pattern?

- When the window length is **not fixed** — "longest/shortest subarray such that …". Then you
  need the two-pointer variable window, where the left pointer advances in response to a
  violation, and the loop structure is genuinely different.
- When the array can contain **negative numbers and the condition is about the sum**
  ("shortest subarray with sum at least K"). Extending a window no longer monotonically
  increases the sum, so the window-shrinking logic breaks; that problem needs a monotonic
  deque over prefix sums instead.
- When the elements can be chosen **non-contiguously**. The whole reason a window works is
  that subarrays are contiguous.

## Related pattern

The nearest neighbour in this list is **Maximum Average Subarray I** (problem 43): the same
fixed window with a rolling sum and *no* validity filter — this problem is that one plus a
multiset predicate. The other neighbour is **Longest Substring Without Repeating Characters**
(problem 3), which shares the "no duplicates" condition but makes the length the unknown, so
it uses a variable window. Knowing which of the two you are in — is the length given or
sought? — is the actual decision this problem is testing.

---

# 20. Interview Follow-Ups

**"What if `nums` could contain negative numbers?"**
The window machinery is unchanged, but `best = 0` stops being safe: a valid window could sum
to `-5`, and returning `0` would then be wrong. Track `best = None` (or a separate boolean)
and return `0` only when nothing was ever accepted.

**"What if the window is allowed at most one repeated value?"**
Swap the O(1) test. Keep the `duplicates` counter from section 16 and accept when
`duplicates <= 1`. Generalising further — "at most `d` values may repeat" — is the same
counter with a different threshold, and "at most `d` *distinct* values in the window" is
`len(freq) <= d`, which is problem 29 (*Fruit Into Baskets*) for `d = 2`.

**"Return the actual subarray, not the sum."**
Store `best_right` alongside `best` whenever you improve, then slice
`nums[best_right - k + 1 : best_right + 1]` at the end. O(1) extra bookkeeping and O(k) at the
end for the slice.

**"What if `k` is not fixed — you want the best distinct-valued subarray of any length?"**
Now the length is the unknown, so it becomes the variable-window problem: maintain the longest
duplicate-free window ending at each index and take the best sum. With positive values the
longest such window is also the best-summing one ending there, which makes it a two-pointer
scan; with negatives it is not, and you need prefix sums plus more care.

**"Can you avoid hashing entirely?"**
Yes, because `nums[i] <= 10^5`. Replace the dict with `counts = [0] * (10**5 + 1)` and use the
`duplicates` counter for the test. That trades O(k) space for a fixed 10⁵-slot array and buys
worst-case (not just expected) O(1) per operation, plus a much better constant factor.

**"The array arrives as a stream and you must emit the answer-so-far after every element."**
Nothing changes — the algorithm is already online. It touches `nums[right]` and `nums[right-k]`
only, so it needs a `k`-element ring buffer of history and emits `best` after every step.

---

# 21. Alternative Optimal Approach

**Last-occurrence index with a two-reason shrink.**

Instead of counting, remember where each value was last seen and keep a pointer `start` such
that `nums[start … right]` is always duplicate-free. Two different things can force `start`
forward: a repeat (jump past the previous copy) and overflow past length `k` (step once). When
the maintained window is exactly `k` long, it is a valid candidate.

```python
from typing import List


class Solution:
    def maximumSubarraySum(self, nums: List[int], k: int) -> int:
        last_seen = {}      # value -> most recent index where it occurred
        start = 0           # nums[start .. right] is always duplicate-free
        running = 0
        best = 0

        for right, value in enumerate(nums):
            running += value

            # Reason 1 to shrink: this value already sits inside the window.
            if value in last_seen and last_seen[value] >= start:
                while start <= last_seen[value]:
                    running -= nums[start]
                    start += 1

            last_seen[value] = right

            # Reason 2 to shrink: the window grew past length k.
            if right - start + 1 > k:
                running -= nums[start]
                start += 1

            if right - start + 1 == k:
                best = max(best, running)

        return best
```

- Time: **O(n)** — `start` never moves backwards, so the inner `while` advances a pointer that
  travels at most `n` steps in total across the whole run; that is the standard amortised
  two-pointer argument, not an O(n²) nested loop.
- Space: **O(distinct values in `nums`)**, up to O(n) — worse than the count map's O(k),
  because `last_seen` is never pruned.

Why the frequency-map version is the better interview answer: its space is tied to `k` rather
than to the whole array, its correctness argument is one line (`len(freq) == k` ⟺ distinct),
and it has one shrink rule instead of two. The last-seen version is worth knowing because it
is the template that generalises to the *variable*-length distinct-window problems, where
there is no `k` to test against.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Fixed-size sliding window + frequency map + rolling sum
**Brute Force:** For each of the `n-k+1` starts, slice, `set()`, `sum()`
**Brute Time:** O(n·k) — every element re-hashed and re-added in `k` different windows
**Bottleneck:** Consecutive windows share `k−1` elements, yet both the sum and the
distinctness check are rebuilt from scratch
**Key Insight:** The window always holds exactly `k` elements, so the counts sum to `k`;
therefore `len(freq) == k` ⟺ every count is 1 ⟺ all values distinct — an O(1) validity test
**Optimal Algorithm:** One pass; add `nums[right]`, evict `nums[right-k]` once `right >= k`
(deleting zero-count keys), and from `right >= k-1` accept the window when `len(freq) == k`
**Optimal Time:** O(n) expected
**Optimal Space:** O(k)
**Invariant:** After the add/evict block, `freq` is the exact count map of
`nums[right-k+1 … right]` with no zero entries, and `window_sum` is its sum
**Main Edge Case:** `[4,4,4], k = 3` → `0`; no valid window, and `0` is only a safe sentinel
because all values are ≥ 1
**Main Coding Trap:** `del freq[leaving]` when its count hits 0 — and evict at `right >= k`
while testing at `right >= k - 1`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`
files, no notebooks — so there is nothing to compare against. A lookup by title, by the
LeetCode slug `maximum-sum-of-distinct-subarrays-with-length-k`, and by the normalised
filename found no implementation.

If code turns up here later, the three things to check it against are: (a) does it delete
zero-count keys from the frequency map, or does `len(freq)` silently drift; (b) are the two
guards one apart — evict at `right >= k`, test at `right >= k - 1`; and (c) is the validity
test applied *before* the `max`, so that a high-sum window containing a duplicate can never
win.
