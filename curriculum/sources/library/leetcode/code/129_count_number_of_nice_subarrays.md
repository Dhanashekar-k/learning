# Count Number of Nice Subarrays

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/count-number-of-nice-subarrays
**Topics:** Array, Hash Table, Math, Sliding Window, Prefix Sum, Two Pointers
**Main Pattern:** Prefix-count hash map for "exactly k" (with the `atMost(k) - atMost(k-1)` sliding-window reduction as the twin)
**CSV Position:** 129
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an integer array `nums` and an integer `k`. A contiguous slice of the array is
called **nice** when it contains **exactly `k` odd numbers**. We must return *how many* nice
slices there are — the count, not the slices themselves.

Details that actually drive the algorithm:

- **"Continuous subarray"** means contiguous. A subarray is fully determined by a
  `(start, end)` pair, and there are `n(n+1)/2` of them. That number is the enemy: at
  `n = 50000` it is about 1.25 billion, so any algorithm that so much as *looks at* each
  subarray is dead on arrival, no matter how cheap the look is.
- **"Exactly `k`"**, not "at least `k`". LeetCode's phrasing ("if there are k odd numbers on
  it") is sloppy, but Example 3 settles it: `[2,2,2,1,2,2,1,2,2,2]` with `k = 2` gives 16,
  and there are more than 16 subarrays containing at least 2 odds. Exactness is the whole
  difficulty of the problem.
- **The actual values are irrelevant.** Only `nums[i] % 2` matters. The problem is really
  "given a 0/1 array, how many subarrays sum to exactly `k`?" Saying that substitution out
  loud costs nothing and immediately connects the problem to *Subarray Sum Equals K*.
- **Every element contributes 0 or 1 — never a negative amount.** So the odd count of a
  window only grows when the right end moves right, and only shrinks when the left end moves
  right. That monotonicity is what makes a sliding window legal here at all, and it is
  precisely what a problem like *Shortest Subarray with Sum at Least K* takes away.
- Constraints: `1 <= len(nums) <= 50000`, `1 <= nums[i] <= 10^5`, `1 <= k <= len(nums)`.
  Note `k >= 1`: the empty subarray (zero odds) can never be an answer, which quietly removes
  an off-by-one that does bite in the `k = 0`-permitting sibling problems.

What makes it hard is not the notion of "odd". It is that the output is a **count over a
quadratic family of objects**, so we must count in batches instead of enumerating.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and immediately reduce it: only parity matters, so this is "count subarrays of
   a 0/1 array whose sum is exactly `k`".
2. Confirm **exactly**, not at least.
3. Do a tiny example by hand where the answer is not 1 — the interesting behaviour only shows
   up when several subarrays qualify.
4. Name the O(n²) baseline and, crucially, say *why* it is not fixable by making the inner
   loop faster: there are Θ(n²) subarrays, so the fix has to be "stop enumerating them".

Something you could actually say:

> "The only thing that matters about each number is whether it's odd, so let me mentally
> replace the array with 0s and 1s — `[2,2,2,1,2,2,1,2,2,2]` becomes `[0,0,0,1,0,0,1,0,0,0]` —
> and now I'm counting subarrays whose sum is exactly `k`. Take `k = 1` on `[2,1,2]`: the
> single odd is at index 1, and any subarray that contains it and nothing else qualifies, so
> I can start at index 0 or 1 and end at index 1 or 2 — that's 4.
>
> That little calculation is actually the shape of the whole problem: once I've fixed which
> odds are inside, the number of subarrays is a *product* of free choices on either side. So
> the brute force enumerates all n²/2 subarrays, which is 1.25 billion here and hopeless, and
> the fix isn't to make each subarray cheaper — it's to count whole batches of starting
> positions at once. Let me write the brute force and then find the batch."

---

# 3. Clarifying Questions

- Exactly `k` odd numbers, or at least `k`? (Exactly — but confirm, because the wording is
  ambiguous.)
- Can `nums` contain zero or negative values? (Here `nums[i] >= 1`, so no. It is still worth
  asking, because in Python `(-3) % 2 == 1` gives the right parity while in C/C++/Java
  `-3 % 2 == -1`, so a negative-tolerant version needs `abs(x) % 2` or `x & 1`.)
- Are subarrays counted by position, so that two equal-looking slices at different offsets
  count twice? (Yes — `[1,1]` with `k = 1` is 2, not 1.)
- Is the empty subarray ever counted? (No, and `k >= 1` makes it moot.)
- Roughly how big can the answer get — do I need a 64-bit accumulator?
- Do you want the count only, or the subarrays themselves?

**Which constraints actually decide the algorithm:** `n` up to `5 × 10^4` makes `n²/2 ≈
1.25 × 10^9` subarrays — hopeless in Python and unpleasant even in C++, so the target is
**O(n)**, or at worst O(n log n). `1 <= k <= n` bounds the number of odds in any prefix to
`[0, n]`, which means the "how many prefixes had this odd count" table can be a **plain list
of `n + 1` slots** instead of a dictionary. And `nums[i] <= 10^5` is a red herring the moment
you take parity — the value range plays no part at all.

On the answer's magnitude: the worst case is a single odd sitting in the middle with `k = 1`,
giving `⌈n/2⌉ × ⌊n/2 + 1⌋ ≈ n²/4 ≈ 6.25 × 10^8`. That fits in a signed 32-bit int, but with
only a factor of three of headroom — in Java or C++ I would accumulate into a `long` and say
so. In Python integers are arbitrary precision, so it is a non-issue here.

---

# 4. What Should I Notice?

### "continuous subarray" plus "return the number of"

Counting over contiguous ranges. The family has quadratic size, and we are asked for a
scalar. That combination — quadratically many objects, one number out — is the standing
signature of **prefix sums** (turn a range query into a difference of two prefix values) or a
**sliding window** (amortise the range as it slides). Any problem that says "count subarrays
such that ..." should make you reach for one of those two before anything else.

### "k odd numbers"

Only parity survives. Substituting `x -> x % 2` turns this into "count subarrays of a 0/1
array with sum exactly `k`", which is literally *Binary Subarrays With Sum* (LC 930) and one
step from *Subarray Sum Equals K* (LC 560). Recognising that you already know this problem in
another costume is worth more than any individual trick.

### "exactly k" — this is the hard word

A sliding window naturally answers **monotone** predicates: "at most k odds" is monotone
(shrink the window and it stays true), "at least k odds" is monotone the other way. "Exactly
k" is neither — the set of window sizes that satisfy it is an interval, not a ray, so a
single two-pointer pass has no valid shrink rule. There are exactly two standard repairs, and
both appear in this file:

- **Prefix counts.** `odds(i..j) = P[j+1] - P[i]`, so "exactly k" becomes an exact equality
  between two prefix values — and equality is what a hash map is for.
- **Difference of two monotone problems.** `exactly(k) = atMost(k) - atMost(k-1)`, where each
  `atMost` is an honest sliding window.

### Every element contributes 0 or 1 — never a negative amount

Two consequences worth stating explicitly:

- The prefix odd count `P` is **non-decreasing**. That is why the brute force can `break`
  once it overshoots `k`, and it is why the sliding window is legal at all.
- If elements could subtract (general integers, some negative), `P` would stop being
  monotone, the window would collapse, and **only the prefix-count map would survive**. That
  is the exact dividing line between this problem and *Shortest Subarray with Sum at Least K*.

### `1 <= k`

The empty subarray has zero odds and can never qualify. In LC 560, where `k = 0` is legal,
the empty prefix causes a real off-by-one; here it cannot. Knowing *why* it cannot is better
than not knowing the hazard exists.

---

# 5. Brute-Force Approach

## Intuition

A subarray is a `(start, end)` pair, so enumerate them. Fixing `start` and sweeping `end`
rightwards lets us maintain the odd count incrementally instead of recounting: extending by
one element adds `nums[end] % 2`. Whenever the running count equals `k`, we have found a nice
subarray.

Because the count only ever goes up as `end` advances, once it exceeds `k` no further `end`
can bring it back down, so we can stop that `start` early. That `break` is not a
micro-optimisation for its own sake — it is the first appearance of the monotonicity that the
optimal sliding window will lean on.

## Algorithm

1. Set `nice = 0`.
2. For each `start` in `0 .. n-1`:
3. &nbsp;&nbsp;Reset `odd_count = 0`.
4. &nbsp;&nbsp;For each `end` from `start` to `n-1`:
5. &nbsp;&nbsp;&nbsp;&nbsp;Add `nums[end] % 2` to `odd_count`.
6. &nbsp;&nbsp;&nbsp;&nbsp;If `odd_count == k`, increment `nice`.
7. &nbsp;&nbsp;&nbsp;&nbsp;Else if `odd_count > k`, break — this `start` can contribute nothing more.
8. Return `nice`.

## Python Code

```python
from typing import List


class Solution:
    def numberOfSubarrays(self, nums: List[int], k: int) -> int:
        n = len(nums)
        nice = 0

        for start in range(n):
            odd_count = 0
            for end in range(start, n):
                odd_count += nums[end] % 2
                if odd_count == k:
                    nice += 1
                elif odd_count > k:
                    break  # more odds than k, and extending only adds more

        return nice
```

## Time Complexity

The outer loop runs `n` times. For a fixed `start`, the inner loop advances `end` until the
odd count exceeds `k`, so it runs until it has passed `k + 1` odd numbers — which, if the
array contains few odds, is the entire remaining suffix. In the worst case (`nums` all even,
or `k` close to the total number of odds) no `break` ever fires and the inner loop runs
`n - start` times, summing to `n(n+1)/2` iterations. So **O(n²)**, and the `break` improves
the constant on favourable inputs without changing the bound.

At `n = 50000` that is 1.25 × 10⁹ iterations of a Python loop — minutes, not seconds.

## Space Complexity

**O(1)** auxiliary: two loop indices and two accumulators. Nothing grows with `n`.

## Why This Approach Is Too Slow / Not Ideal

Two distinct kinds of waste, and it is worth separating them because only one of them is
fixable by "being smarter inside the loop":

1. **Recomputed overlap.** The sweep for `start = 5` re-walks almost exactly the elements the
   sweep for `start = 4` already walked. The odd count of `nums[5..j]` differs from
   `nums[4..j]` by a single element, and we throw that relationship away and recount.
2. **The enumeration itself.** Even if each subarray cost exactly one machine instruction,
   there are Θ(n²) of them. At `n = 5 × 10^4` that is over a billion instructions. So the
   real fix is not "make the inner loop cheaper" — it is **stop visiting subarrays one at a
   time and start counting them in groups**.

Point 2 is the one that matters, and noticing it is what separates a candidate who reaches
O(n) from one who spends the interview shaving constants off O(n²).

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Concretely: the quantity `odds(i..j)` — the number of odd values in a range — is recomputed
from scratch for every `i`, even though all these ranges are nested. But the deeper
repetition is structural. Look at what the inner loop actually produces for a fixed `end`:
across all the outer iterations, we eventually ask *"for how many starts `i <= end` does
`nums[i..end]` contain exactly `k` odds?"* — and we answer it by testing every `i` one at a
time. That question has a **single number** as its answer, and we are paying O(n) to
discover it.

The dry run in section 14 makes this vivid: at the last four positions of Example 3, the
answer to that question is "4 starts" every single time. The brute force rediscovers the
number 4 by four separate linear scans; the optimal solution reads it off in O(1).

## What information do I wish I had?

> "When I stand at right endpoint `j`, I wish I could ask in O(1): *how many start positions
> `i` make `nums[i..j]` contain exactly `k` odd numbers?* — and then add that whole batch to
> the answer at once."

To make that question answerable, get rid of the two-sided range. Define the **prefix odd
count**

```
P[0] = 0
P[t] = number of odd values in nums[0 .. t-1]
```

so that `odds(i..j) = P[j+1] - P[i]`. Now the condition `odds(i..j) == k` becomes

```
P[i] == P[j+1] - k
```

Read that carefully: the right-hand side is a **single number** that I already know once I
reach `j`. The question is no longer "scan all the starts and test each one" — it is
**"how many earlier prefix values equal this one specific number?"** That is a frequency
lookup, and it is answerable in O(1).

## What data structure or technique provides that?

A **histogram of prefix values seen so far**: `prefix_counts[c]` = how many indices `t` with
`t <= j` have `P[t] = c`. Build it incrementally as the scan advances — exactly like the map
in *Two Sum*, except that we store **counts** rather than indices, because we want *how many*
partners exist rather than *where one is*.

Why a list and not a `dict`: every `P[t]` lies in `[0, n]`, a contiguous small range, so a
list of `n + 1` slots is a perfect hash — a pointer offset instead of a hash-and-probe.
(A `dict` is the right answer the moment prefix values become unbounded, as they do in LC 560
with arbitrary integers.)

Seeding matters: `prefix_counts[0] = 1` before the loop starts, representing `P[0] = 0`, the
empty prefix. Without it, every subarray that begins at index 0 is invisible — `[1]` with
`k = 1` would return 0.

**The other route to the same place.** Suppose you get stuck on the exactness and think:
"windows are easy for *at most*; if only the problem said at most." Then take that seriously:

```
exactly(k) = atMost(k) - atMost(k-1)
```

Every subarray with at most `k` odds either has at most `k-1` odds or has exactly `k`, and
the two cases are disjoint, so subtracting the smaller count from the larger leaves exactly
what we want. Each `atMost` is a textbook two-pointer window, so the problem is solved by
running the same easy routine twice. Section 21 develops this fully — it is worth knowing
because it is the *only* route for a whole family of related problems where prefix sums do
not exist.

## What complexity does that remove?

The prefix-count map removes the enumeration, not just the inner loop's constant. Each of the
`n` right endpoints does one increment, one comparison, one list read and one list write —
all O(1). We never touch a `(start, end)` pair individually; we add batches of `4`, of `9`, of
whatever the histogram says, in a single step.

**O(n²) → O(n)** time, paying **O(1) → O(n)** space for the histogram. The `atMost` variant
gets the same O(n) time while keeping O(1) space, at the cost of two passes instead of one.

---

# 7. Optimal Approach

## Core Idea

Walk left to right maintaining `odds_so_far`, the number of odd values seen so far — that is
`P[j+1]` when we have just consumed index `j`. Before recording it, ask the histogram how many
earlier prefixes had value `odds_so_far - k`; every one of those is a legal left boundary, so
add that count to the answer. Then record the current prefix value and move on.

There are two standard ways to handle "exactly k" and both are O(n): this prefix histogram,
and `atMost(k) - atMost(k-1)`. I lead with the histogram because it is a single pass, its
correctness is a one-line bijection argument, and it keeps working when the problem is
generalised to arbitrary integer weights — where the sliding window silently breaks. Section
21 gives the window version and says exactly when it is the better choice.

## Why This Works

Every nice subarray is a pair of prefix boundaries `(i, j+1)` with `i <= j` and
`P[j+1] - P[i] = k`. The scan visits each right boundary `j+1` exactly once, and at that
moment the histogram contains precisely the left boundaries `P[0..j]` — every candidate `i`,
and no candidate that is not yet legal. So each nice subarray is counted once, when its right
end is reached, and nothing else is ever counted.

The guard `if odds_so_far >= k` exists so we never index with a negative number. Note that
`k >= 1` makes the query index `odds_so_far - k` strictly less than `odds_so_far`, which is
why (unlike LC 560 with `k = 0`) it does not matter here whether we query before or after
recording the current prefix — see section 16, where I keep the query-first habit anyway.

## Invariant

**Immediately before the lookup for right endpoint `j`:**

- `odds_so_far == P[j+1]`, the number of odd values in `nums[0..j]`;
- `prefix_counts[c]` equals the number of indices `t` in `[0, j]` with `P[t] == c` — that is,
  the histogram holds every prefix boundary **strictly to the left of the current right
  boundary**, and `sum(prefix_counts) == j + 1`;
- `nice` equals the number of nice subarrays whose right endpoint is strictly less than `j`.

The middle bullet is the one that does the work. "Strictly to the left" is exactly what makes
every counted subarray non-empty and correctly oriented, and it is enforced by recording
`prefix_counts[odds_so_far] += 1` **after** the lookup, not before.

Two facts fall out of the invariant:

- `prefix_counts[0]` starts at 1 because `P[0] = 0` is a legitimate left boundary — the one
  used by every subarray starting at index 0.
- `odds_so_far` is non-decreasing (each step adds 0 or 1), so once it reaches `k` it never
  drops below again — after that point, every iteration performs a real lookup.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `n = len(nums)`.
2. Allocate `prefix_counts = [0] * (n + 1)`. Index `c` will hold "how many prefixes seen so
   far contain exactly `c` odd numbers". Size `n + 1` because a prefix can contain anywhere
   from `0` to `n` odds.
3. Set `prefix_counts[0] = 1` — the empty prefix, which has zero odds.
4. Set `odds_so_far = 0` and `nice = 0`.
5. For each element `x` of `nums`, in order:
   - `odds_so_far += x % 2` (`x & 1` works too and is marginally faster).
   - If `odds_so_far >= k`, add `prefix_counts[odds_so_far - k]` to `nice`. Every prefix with
     that odd count is a valid left boundary for a nice subarray ending here.
   - Increment `prefix_counts[odds_so_far]` to register the current prefix as a future left
     boundary.
6. Return `nice`.

The ordering inside step 5 — update the running count, then look up, then record — is the
shape to memorise. It is the same shape as *Two Sum*'s "look up the complement before
inserting yourself", and it generalises to every prefix-based counting problem.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def numberOfSubarrays(self, nums: List[int], k: int) -> int:
        n = len(nums)
        # prefix_counts[c] = how many prefixes seen so far contain exactly c odds.
        prefix_counts = [0] * (n + 1)
        prefix_counts[0] = 1  # the empty prefix has zero odds

        odds_so_far = 0
        nice = 0

        for x in nums:
            odds_so_far += x % 2
            if odds_so_far >= k:
                nice += prefix_counts[odds_so_far - k]
            prefix_counts[odds_so_far] += 1

        return nice
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** One pass over `nums`. Each iteration does: one modulo and one addition, one
comparison, at most one list read, and one list read-modify-write. Every one of those is
constant time — list indexing in Python is an offset computation, not a search, which is the
thing to verify before claiming linear. There is no inner loop and no operation whose cost
depends on `n` or `k`. Total: `n` iterations of O(1) work.

Note that unlike a hash map this is O(n) **worst case**, not expected — there is no hashing,
so no adversarial-collision caveat. That is a small but genuine advantage of the list-indexed
histogram, and worth a sentence out loud.

## Space Complexity

**O(n)** auxiliary: `prefix_counts` has `n + 1` integer slots. Nothing else scales. No
recursion, so no stack cost.

This is the one place the `atMost` variant in section 21 does better: it is **O(1)**
auxiliary, because a two-pointer window carries only two indices and a counter. If an
interviewer asks for constant space, that is the answer to give.

---

# 11. Why Is This Optimal?

**Time: yes, with a real lower-bound argument.** Any correct algorithm must read every
element. Suppose it returned an answer without reading `nums[i]`. Flip the parity of that
element — change a 2 to a 3 — and the count changes for essentially every input (the flipped
element joins or leaves the odd set, which alters how many subarrays through position `i`
qualify). The algorithm cannot distinguish the two inputs, so it is wrong on one of them.
Hence **Ω(n)**, and this solution is O(n).

**Space: no, and I should not pretend otherwise.** The `atMost(k) - atMost(k-1)` sliding
window achieves the same O(n) time in **O(1)** auxiliary space, so it strictly dominates this
solution on the space axis. I still lead with the histogram because it is one pass rather than
two, because its correctness argument is a clean bijection rather than a subtraction of two
counts, and — the real reason — because it survives generalisation: replace "count of odds"
with "sum of arbitrary integers" and the window becomes invalid while the histogram does not.

So the honest claim is: **time-optimal, and the standard interview answer**, with a known
O(1)-space alternative that trades one pass for two and gives up the generalisation.

---

# 12. Correctness Reasoning

**Every nice subarray is counted at least once.** Let `nums[i..j]` be nice, so
`P[j+1] - P[i] = k` with `0 <= i <= j`. The loop reaches index `j` exactly once. At that
moment `odds_so_far = P[j+1]`, and since `k >= 1` and `P[i] >= 0` we have
`odds_so_far = P[i] + k >= k`, so the guard passes and the lookup happens. By the invariant,
`prefix_counts[P[j+1] - k] = prefix_counts[P[i]]` counts all boundaries `t <= j` with
`P[t] = P[i]`, and `i` is one of them. So this subarray's left boundary is included in the
batch added at step `j`.

**No subarray is counted twice, and nothing invalid is counted.** The batch added at step `j`
counts boundaries `t` in `[0, j]` with `P[t] = P[j+1] - k`. Each such `t` corresponds to
exactly one subarray, `nums[t..j]`, whose odd count is `P[j+1] - P[t] = k`. So every unit
added corresponds to a distinct valid `(t, j)` pair, and pairs added at different `j` differ
in their right endpoint. The map from "units added" to "nice subarrays" is therefore a
bijection.

**Non-emptiness.** The subarray `nums[t..j]` is non-empty exactly when `t <= j`, which the
invariant guarantees because `prefix_counts` only ever contains boundaries recorded on
earlier iterations plus the seeded `P[0] = 0`. The current prefix `P[j+1]` is recorded
*after* the lookup, so it can never serve as its own left boundary.

**Why the `k >= 1` constraint makes the query/record order forgiving here.** The lookup index
is `odds_so_far - k`, and with `k >= 1` that is strictly below `odds_so_far`, so recording
`prefix_counts[odds_so_far]` first could not affect the lookup. I verified this: the
query-first and record-first versions agree on every 0/1 pattern up to length 8 and every
legal `k`. It stops being true the moment `k = 0` is allowed — then record-first counts the
empty subarray at every position. Write it query-first regardless, so the habit transfers.

**Why the `>= k` guard is about portability, not correctness.** Without it, a negative index
`odds_so_far - k` does not raise in Python; it wraps to `prefix_counts[n + 1 + odds_so_far -
k]`. Because `k <= n`, that wrapped index is always strictly greater than `odds_so_far`, and
the histogram is zero at every slot above `odds_so_far` at that moment — so the unguarded
version happens to give the right answer. I checked this exhaustively for `n <= 8`. It is
still a bad line of code: it is correct by an accident of the list's length and one of the
problem's constraints, and the identical code in Java or C++ is an out-of-bounds read. Feed
it `k > n` and it returns 3 where the answer is 0.

**Termination.** A single bounded `for` over `nums`, no back-jumps, no recursion.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single odd element, `k = 1` | `[1], k=1` → `1` | Forgetting `prefix_counts[0] = 1`, so subarrays starting at index 0 are invisible → returns 0 | The seeded empty prefix is the left boundary for `nums[0..0]` |
| Single even element | `[2], k=1` → `0` | Counting the empty subarray, or an unguarded negative index | `odds_so_far = 0 < k`, so the guard skips the lookup entirely |
| All even, any `k` | `[2,2,2,2], k=1` → `0` | Phantom counts from reading `prefix_counts[-1]` | `odds_so_far` never reaches `k`, so nothing is ever added |
| All odd, `k = 1` | `[1,1,1,1,1], k=1` → `5` | Assuming the answer is `n(n+1)/2`, or counting subarrays with more than one odd | Each step finds exactly one prefix with `odds_so_far - 1`, adding 1 five times |
| Evens flanking the odds — the multiplicative case | `[2,2,1,2,2], k=1` → `9` | Adding 1 per right endpoint instead of the batch size, giving 5 | The histogram holds 3 prefixes with count 0, so each of the 3 valid right ends adds 3 |
| Answer anchored at the first or last index | `[1,2,2,2,2], k=1` → `5`; `[2,2,2,2,1], k=1` → `5` | Loop bounds that skip index 0 or index `n-1`; missing empty-prefix seed | Both boundaries are ordinary iterations; the seed covers index 0 |
| `k` exceeds the number of odds present | `[1,3,5,7], k=5` → `0` | Returning a partial count, or an index error | `odds_so_far` peaks at 4 < 5, so the guard never lets a lookup through |
| Maximum constraint | `n = 50000` all odd, `k = 1` → `50000` | O(n²) brute force timing out; 32-bit overflow at `n²/4 ≈ 6.25×10^8` in other languages | One O(n) pass; Python ints are unbounded |

---

# 14. Dry Run the Optimal Solution

Example 3: `nums = [2, 2, 2, 1, 2, 2, 1, 2, 2, 2]`, `k = 2`. Expected answer 16.

`prefix_counts` starts as eleven zeros with slot 0 set to 1. Only slots 0–2 are ever touched,
so the table below shows just those.

| `j` | `nums[j]` | parity | `odds_so_far` | `>= k`? | lookup slot | added | `nice` | `prefix_counts[0,1,2]` after |
| --: | --------: | -----: | ------------: | ------- | ----------: | ----: | -----: | ---------------------------- |
| — | — | — | 0 | — | — | — | 0 | `1, 0, 0` (seed: `P[0]=0`) |
| 0 | 2 | 0 | 0 | no | — | 0 | 0 | `2, 0, 0` |
| 1 | 2 | 0 | 0 | no | — | 0 | 0 | `3, 0, 0` |
| 2 | 2 | 0 | 0 | no | — | 0 | 0 | `4, 0, 0` |
| 3 | 1 | 1 | 1 | no | — | 0 | 0 | `4, 1, 0` |
| 4 | 2 | 0 | 1 | no | — | 0 | 0 | `4, 2, 0` |
| 5 | 2 | 0 | 1 | no | — | 0 | 0 | `4, 3, 0` |
| 6 | 1 | 1 | 2 | **yes** | 0 | **4** | 4 | `4, 3, 1` |
| 7 | 2 | 0 | 2 | **yes** | 0 | **4** | 8 | `4, 3, 2` |
| 8 | 2 | 0 | 2 | **yes** | 0 | **4** | 12 | `4, 3, 3` |
| 9 | 2 | 0 | 2 | **yes** | 0 | **4** | 16 | `4, 3, 4` |

The four rows that pay out are the point of the whole algorithm. At `j = 6` the answer to
"how many starts work?" is 4, because there are four prefixes with zero odds — the empty
prefix and the three prefixes ending inside the leading run of evens. The brute force
discovers that 4 by scanning four candidate starts; here it is one list read. And the same 4
is reused at `j = 7, 8, 9` without any recomputation at all.

---

# 15. How I Would Explain This While Coding

> "Only parity matters, so this is really 'count subarrays of a 0/1 array with sum exactly
> k'. The brute force is every `(start, end)` pair with a running count — O(n²) — and the
> reason that's unfixable by micro-optimising is that there are a quadratic number of
> subarrays, so I have to count them in batches instead of one at a time.
>
> The batching comes from prefix sums. If `P[t]` is the number of odds in the first `t`
> elements, then the odds in `nums[i..j]` is `P[j+1] - P[i]`, so 'exactly k' means
> `P[i] == P[j+1] - k`. Once I'm standing at `j`, that right-hand side is one fixed number,
> and the question becomes 'how many earlier prefixes had that value?' — a frequency lookup.
>
> So I keep a histogram of prefix odd-counts. Prefix counts are between 0 and n, so I can use
> a list of size n+1 instead of a dictionary — no hashing, worst-case O(1) instead of expected
> O(1). I seed slot 0 with 1 for the empty prefix, otherwise every subarray starting at index
> 0 gets lost. Then one pass: update the running count, look up `odds_so_far - k`, add
> whatever the histogram says, and record my own prefix. Recording after the lookup is what
> keeps the left boundary strictly to the left of the right boundary.
>
> That's O(n) time, O(n) space. If you want O(1) space I'd instead compute
> `atMost(k) - atMost(k-1)` with two sliding windows — same time, constant space, two passes."

---

# 16. How I Should Code It in an Interview

1. Say the parity reduction first — "I'm going to treat this as a 0/1 array" — then write the
   code as if it were one. It makes every subsequent line obvious.
2. Allocate `prefix_counts = [0] * (n + 1)`, **not** `[0] * n`. A prefix can contain all `n`
   odds, so slot `n` must exist. Say the reason as you type the `+ 1`.
3. **Seed `prefix_counts[0] = 1` before the loop.** Write this on its own line with the
   comment "the empty prefix". This is the single most commonly forgotten line in every
   prefix-counting problem, and forgetting it silently undercounts rather than crashing.
4. Update `odds_so_far` **first**, then look up, then record. Three statements in that fixed
   order.
5. Guard the lookup with `if odds_so_far >= k`. State why: `odds_so_far - k` can be negative,
   and Python will happily index from the end of the list rather than raising.
6. Return `nice`. Do not try to also collect the subarrays unless asked — there can be
   hundreds of millions of them.

Order-of-operations traps specific to this problem:

> **Record your own prefix *after* the lookup, not before.** Here `k >= 1` makes the two
> orders equivalent (the lookup slot is strictly below the slot you would write), so this one
> will not fail the tests — which is exactly why it is dangerous. Learn it in the order that
> also works for *Subarray Sum Equals K*, where `k = 0` is legal and record-first counts the
> empty subarray at every position.

> **Add the batch, not one.** `nice += prefix_counts[...]`, never `nice += 1`. Writing `+= 1`
> gives 5 instead of 9 on `[2,2,1,2,2], k=1` and 4 instead of 16 on Example 3. If your answer
> is suspiciously close to `n`, this is the bug.

> **Do not fuse the two `atMost` windows into one loop** if you take that route. They need
> independent `left` pointers; sharing one is the classic way that version goes wrong.

> **`x % 2`, not `x % 2 == 1` inside the addition.** You want to add 0 or 1, not compare. And
> if negative values ever become possible, `x & 1` is the safe spelling — in Python `%` is
> already fine, but `&` transfers to languages where it is not.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 1, 2, 1, 1], k = 3
Expected: 2
Official example. The two answers overlap heavily ([1,1,2,1] and [1,2,1,1]), so it catches
any attempt to count non-overlapping or maximal windows only.
```

```text
nums = [2, 2, 2, 1, 2, 2, 1, 2, 2, 2], k = 2
Expected: 16
The batching test. `nice += 1` instead of `nice += prefix_counts[...]` returns 4 here.
Also catches an off-by-one in which prefixes are eligible as left boundaries.
```

```text
nums = [1], k = 1
Expected: 1
Minimum input where the answer starts at index 0. Catches a missing prefix_counts[0] = 1
seed, which returns 0 and is otherwise invisible on longer inputs.
```

```text
nums = [2, 4, 6], k = 1
Expected: 0
No odd numbers at all. Catches an unguarded negative lookup index and any code path that
adds to the answer before the odd count has reached k.
```

```text
nums = [2, 2, 1, 2, 2], k = 1
Expected: 9
One odd with three even-prefixes on the left and three valid right ends. The answer is a
product (3 x 3), so it catches counting right endpoints only (would give 3) or counting
each element once (would give 5).
```

```text
nums = [1] * 50000, k = 1
Expected: 50000
Maximum constraint, all odd. Catches an accidental O(n^2) and confirms the guard does not
misfire once odds_so_far has climbed far past k.
```

---

# 18. Common Interview Mistakes

- **Forgetting `prefix_counts[0] = 1`.** Every subarray beginning at index 0 vanishes.
  `[1], k=1` returns 0. This is the number-one bug in the entire prefix-counting family.
- **Adding 1 instead of the histogram value.** The whole point is to add a batch. If the
  answer looks suspiciously like "the number of positions where the condition held", this is
  why.
- **Reading "exactly k" as "at least k".** Then Example 3 gives something much larger than 16.
  Confirm the reading with the interviewer before you code.
- **Sizing `prefix_counts` as `[0] * n`.** An all-odd array reaches prefix count `n`, and
  slot `n` must exist. `IndexError` on `[1,1,1], k=1`... eventually.
- **Trying to apply a single sliding window directly to "exactly k".** There is no valid
  shrink rule: the window `[left, right]` with exactly `k` odds is not unique for a given
  `right`, and shrinking past the leftmost odd drops to `k-1`. Candidates who try this end up
  with an ad-hoc "count the trailing evens" patch that works but that they cannot justify.
  (That patch is in fact correct and is a third known solution, but if you cannot state its
  invariant, do not write it.)
- **Recomputing parity of the same element repeatedly** inside a nested loop while claiming
  O(n). Any `nums.count(...)` or re-scan inside the loop reintroduces the quadratic term.
- **Returning the subarrays instead of the count** when the answer can be ~6 × 10⁸ items.
- **Using a `dict` reflexively** and never noticing prefix counts are bounded by `n`. It
  works, but you have given up the worst-case guarantee and a chunk of constant factor for
  nothing, and you have missed an observation the interviewer is watching for.
- **In the `atMost` version, forgetting `atMost(k-1)` must return 0 when `k-1 < 0`.** With
  `k >= 1` that case never arises here, but the guard costs one line and makes the helper
  reusable.

---

# 19. Pattern Recognition

## Main Pattern

**Prefix-count hash map** — convert a range condition into an equality between two prefix
values, then count matching earlier prefixes with a running histogram. Paired with its twin,
the **`atMost(k) - atMost(k-1)` decomposition** for turning an exact constraint into two
monotone ones.

## What clues should make me think of it?

- The task is **"count subarrays such that ..."** rather than "find one" or "find the best".
  Counting over a quadratic family means batching, and batching over contiguous ranges means
  prefix sums.
- The property is **additive over elements** — a count of things, a sum, a parity, a
  remainder. Additivity is what makes `f(i..j) = P[j+1] - P[i]` true in the first place.
- The word is **"exactly"**. That is the specific tell that separates this family from the
  plain sliding-window family, and it is what forces either the histogram or the
  `atMost` subtraction.
- The **prefix values are bounded by a small range**, which upgrades the hash map to a plain
  list.

## When should I NOT use this pattern?

- When the statistic is **not additive**. "Number of *distinct* values in `nums[i..j]`" is not
  `P[j+1] - P[i]` for any prefix array, so *Subarrays with K Different Integers* (LC 992) has
  no prefix-map solution at all — there the `atMost` decomposition is the only tool.
- When you need the **best** subarray rather than the count, and the elements can be negative.
  Then you are in monotonic-deque territory, not histogram territory — see problem 130,
  *Shortest Subarray with Sum at Least K*.
- When **memory is the binding constraint**. The histogram is O(n); the two-window version is
  O(1) and just as fast.
- When the condition involves a **length bound as well** ("exactly k odds and at most L
  long"). A flat histogram cannot express the extra positional constraint; you need the
  histogram indexed by position too — a Fenwick tree or a sliding window over prefix indices.

## Related pattern

- **Subarray Sum Equals K (LC 560)** — the same algorithm with a `dict` instead of a list,
  because the sums are unbounded. This problem *is* LC 560 after `x -> x % 2`.
- **Binary Subarrays With Sum (LC 930)** — literally identical once you take parity; both
  standard solutions transfer unchanged.
- **Subarray Sums Divisible by K (LC 974)** — same histogram, keyed on `prefix % k` instead of
  `prefix`, which is the natural next variation.
- **Subarrays with K Different Integers (LC 992)** — the home of the `atMost` trick, and the
  best argument for learning it: there is no prefix formulation to fall back on.
- **Max Consecutive Ones III (LC 1004)** — a pure `atMost` window with no subtraction, useful
  for seeing the window half of this file in isolation.

---

# 20. Interview Follow-Ups

**"What if `k` could be 0?"**
The histogram still works, but the query-before-record order becomes load-bearing: with
`k = 0` the lookup slot equals the write slot, so recording first would count the empty
subarray at every position and inflate the answer by exactly `n`. The `atMost` version needs
`atMost(-1) = 0`, which the `if k < 0: return 0` line already provides.

**"Count subarrays with *at least* `k` odd numbers."**
Two clean answers. Either `total - atMost(k-1)` where `total = n(n+1)/2`, or, with the
histogram, add the number of earlier prefixes with value `<= odds_so_far - k` — which needs a
running cumulative count rather than a point lookup, and is one line more.

**"Return the nice subarrays themselves, not the count."**
The output can be Θ(n²) — about 6 × 10⁸ subarrays in the worst case — so no algorithm can be
sub-quadratic; the honest bound is O(n + output). If they only want *one* example, the
sliding window gives it directly.

**"Exactly `k` odds *and* length at most `L`."**
The flat histogram loses positional information, so it cannot answer this. Two ways out: keep
the prefix indices for each odd-count value in sorted lists and binary search for the ones
within `L` (O(n log n)), or note that for a fixed `k` the valid left boundaries for each right
endpoint form a contiguous index range and maintain it with two pointers over the positions
of the odd numbers (O(n)).

**"What if the elements can be negative and you want sum exactly `k`?"**
The histogram version transfers verbatim — swap the list for a `dict` because prefix sums are
now unbounded, and nothing else changes. The sliding window **breaks**: with negative
elements the running sum is no longer monotone in either endpoint, so "at most k" is not a
monotone predicate and there is no valid shrink rule. This is the single most important
distinction in this file, and it is the bridge to *Shortest Subarray with Sum at Least K*.

**"How large can the answer be? Any overflow concerns?"**
Worst case is one odd in the middle with `k = 1`: about `n²/4 ≈ 6.25 × 10^8`. That fits in a
signed 32-bit int with roughly 3× headroom, which is too little comfort — in Java or C++ I
would accumulate into a `long`. Python's arbitrary-precision ints make it a non-issue.

**"Can you do it in one pass and O(1) space?"**
Not with either solution as written — the histogram is O(n) space, the window version is
O(1) space but two passes. There is a known one-pass O(1)-space variant that tracks the
positions of the last `k+1` odd numbers and counts the even gap on each side, which is
essentially the histogram specialised to a 0/1 array. It is a good answer if you can state
its invariant; otherwise offer the two-window version and say why.

---

# 21. Alternative Optimal Approach

**`exactly(k) = atMost(k) - atMost(k-1)`, with a genuine sliding window.**

The reasoning: a single window cannot answer "exactly k" because that predicate is not
monotone in the window's endpoints. But "at most k odds" *is* monotone — removing elements
from a window can never increase its odd count — so a standard two-pointer window computes it
in one pass. And every subarray with at most `k` odds has either at most `k-1` odds or
exactly `k`, and never both. Subtract, and the exact count falls out.

For `atMost(k)`: advance `right`, add the new element's parity, then advance `left` while the
window holds more than `k` odds. When the loop stops, `[left, right]` is the **longest** window
ending at `right` with at most `k` odds, and every one of its `right - left + 1` suffixes also
has at most `k` odds — so that is exactly the number of valid subarrays ending at `right`.

```python
from typing import List


class Solution:
    def numberOfSubarrays(self, nums: List[int], k: int) -> int:
        return self._at_most(nums, k) - self._at_most(nums, k - 1)

    def _at_most(self, nums: List[int], k: int) -> int:
        if k < 0:
            return 0

        left = 0
        odds = 0
        total = 0

        for right, x in enumerate(nums):
            odds += x % 2
            while odds > k:
                odds -= nums[left] % 2
                left += 1
            # Every subarray ending at `right` and starting at left..right is valid.
            total += right - left + 1

        return total
```

- **Time:** O(n). Each helper call moves `right` forward `n` times and `left` forward at most
  `n` times in total across the whole run — `left` never moves backwards, so the inner `while`
  is amortised O(1) per step, not O(n). Two calls, so 2n amortised steps.
- **Space:** **O(1)** auxiliary — two indices and two counters. This is its advantage over the
  histogram.
- **Cost:** two passes instead of one, and the correctness argument is a subtraction of two
  counts rather than a direct bijection.

**When each generalises better — the real reason to know both:**

- Use the **`atMost` decomposition** when the window statistic is *not* expressible as a
  difference of prefix values. The canonical case is **number of distinct integers in the
  window** (LC 992): there is no array `P` with `distinct(i..j) = P[j+1] - P[i]`, so the
  histogram approach does not exist, while `atMost` works fine because distinctness is still
  monotone under shrinking. The same applies to "at most `k` replacements", "window with at
  most `k` characters", and most window-with-a-budget problems.
- Use the **prefix histogram** when the statistic is additive but the window predicate is
  *not monotone*. The moment elements can be negative — count subarrays summing to exactly
  `k` over arbitrary integers, LC 560 — shrinking a window can *increase* its sum, `atMost` is
  no longer monotone, and the two-pointer approach is simply invalid. The histogram does not
  care about signs at all.
- Both work here because a 0/1 array is simultaneously additive (so prefixes exist) and
  non-negative (so the window is monotone). This problem sits in the intersection, which is
  exactly why it is a good place to learn both.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Prefix-count histogram for "exactly k"; twin solution `atMost(k) − atMost(k−1)`
**Brute Force:** Every `(start, end)` pair with a running odd count, breaking once it exceeds `k`
**Brute Time:** O(n²) — `n(n+1)/2` subarrays, ~1.25×10⁹ at `n = 50000`
**Bottleneck:** There are quadratically many subarrays, so the fix is not a cheaper inner loop but counting whole batches of start positions at once
**Key Insight:** Only parity matters, so this is "sum exactly k over a 0/1 array"; with `P[t]` = odds in the first `t` elements, `odds(i..j) = k` becomes `P[i] = P[j+1] − k` — one fixed number to look up
**Optimal Algorithm:** One pass; update `odds_so_far`, add `prefix_counts[odds_so_far − k]`, then record `prefix_counts[odds_so_far] += 1`; seed slot 0 with 1
**Optimal Time:** O(n) worst case (list indexing, no hashing)
**Optimal Space:** O(n) — the `atMost` window variant is O(1) space in two passes
**Invariant:** Just before the lookup at `j`, the histogram holds exactly the prefix boundaries `P[0..j]`, all strictly left of the current right boundary
**Main Edge Case:** `[1], k=1` → 1 (dies without the `prefix_counts[0] = 1` seed) and `[2,2,1,2,2], k=1` → 9 (dies if you add 1 instead of the batch)
**Main Coding Trap:** Seed the empty prefix, size the list `n + 1`, add the histogram value not 1, and record your own prefix *after* the lookup

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`/`.java`
/`.cpp` files, no notebooks. Searches by problem title, by LeetCode slug
(`count-number-of-nice-subarrays`), by problem number (1248) and by normalised filename
returned nothing.

If an implementation appears later, the four things to check it against are: (a) is
`prefix_counts[0]` seeded to 1 before the loop, (b) does it add the histogram value rather
than 1, (c) is the current prefix recorded *after* the lookup, and (d) if it is the sliding
window version, does `atMost` use two independent `left` pointers across the two calls and
guard `k - 1 < 0`.
