# Majority Element

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/majority-element
**Topics:** Array, Hash Table, Divide and Conquer, Sorting, Counting, Boyer-Moore Majority Vote Algorithm
**Main Pattern:** Boyer-Moore Majority Vote (pairwise cancellation, O(1) streaming state)
**CSV Position:** 15
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given an integer array `nums` of length `n`, return the value occurring **more than `⌊n/2⌋`
times**. We are promised such a value exists.

Details that actually matter:

- **"More than", strictly.** With `n = 4`, `⌊4/2⌋ = 2` and we need `> 2`, so at least 3. This is
  not "the most common element"; it is a value that alone outnumbers *everything else combined*.
- **The answer is unique when it exists.** Two values each occurring more than `n/2` times would
  need more than `n` elements. So there is never a tie-break decision.
- **We return the value**, not its index or its count.
- `n = 1` is legal: `⌊1/2⌋ = 0`, and the single element occurs `1 > 0` times.
- Constraints: `1 <= n <= 5 * 10^4`, `-10^9 <= nums[i] <= 10^9`. Unsorted, possibly `n` distinct
  values.
- **The existence guarantee is load-bearing.** The optimal algorithm is *only* correct because
  of it; strip it away and the return value is meaningless. Section 20 covers what to add back.

What makes it hard: as stated, essentially nothing — `Counter(nums).most_common(1)` solves it.
The real problem is the **follow-up**: *linear time and O(1) space*. That is what makes it worth
studying, because it forces you to find a property of "majority" that survives being compressed
into a constant amount of memory.

---

# 2. What Should I Say First in an Interview?

A natural order: restate, stressing **strictly more than `⌊n/2⌋`**, not "most frequent"; observe
out loud that this implies uniqueness (worth saying, since it removes a category of tie-break
questions before they are asked); confirm the guarantee, and ask what to do without it — the
highest-value clarifying question here; then give the brute force and its cost, the hash-map
improvement, and say you suspect the real target is O(1) space.

Something you could actually say:

> "Majority here means strictly more than half — with seven elements I need at least four — and
> that also means there can only ever be one such value. The dumb version is: for each value,
> count how many times it appears, O(n²). The obvious fix is to count everything once with a
> hash map, O(n) time and O(n) space. That's probably not the point of the question though — the
> interesting version is constant space, and there's a neat way to get there by thinking about
> cancelling elements against each other. Want me to go straight for that, or write the hash map
> first?"

---

# 3. Clarifying Questions

- Is the majority element **guaranteed** to exist, or should I detect its absence and return a
  sentinel? (LeetCode guarantees it. In a real interview this is the question that changes the
  code — you would add a verification pass.)
- Do you want the O(1)-space version, or is O(n) space acceptable?
- May I **mutate** `nums`? (This decides whether `sort()` is on the table.)
- Is this a stream I can read only once, or an array I can re-scan?
- Is the array sorted? (It is not — but if it were, the answer would just be `nums[n//2]`.)

**Which constraints actually decide the algorithm:** `n <= 5 * 10^4` makes `n²` about
`2.5 × 10^9`, far too slow in Python — so unlike some Easy problems, the brute force here is
genuinely disqualified. Values spanning `[-10^9, 10^9]` rule out a counting array indexed by
value: you would need `2 × 10^9` buckets for at most `5 × 10^4` items, so it must be a hash map
or nothing. And the follow-up's O(1) space rules out even the hash map, because with up to `n`
distinct values the map itself is Θ(n).

---

# 4. What Should I Notice?

### "More than ⌊n/2⌋ times" is a statement about a *balance*, not a count

Read it as: the majority element outnumbers all other elements **put together**. That framing is
far more useful than "it appears a lot", because it suggests an operation that preserves it. If
one side has more members than everyone else combined, you can repeatedly remove one member from
each side and that side still wins. Hold onto that — it is the entire optimal algorithm.

### The guarantee is unusually strong, and strong guarantees enable shortcuts

Problems rarely hand you "the answer definitely exists" for free. When they do, it is normally
because the intended solution would be *wrong* without it. That hints the intended solution does
not verify anything — it converges on the right value and trusts the promise.

### O(1) space is demanded, and there can be n distinct values

With values up to `10^9` and up to `n` of them, O(1) space means holding only a **constant
number of values and counters**, not one per distinct element. So you cannot know the frequency
distribution at the end. Whatever you carry must be a tiny summary that nonetheless pins down
the answer. Ask: *what constant-size state could possibly identify the majority?* The answer is
a single candidate value plus a single integer.

### "Return the value" — position is irrelevant

Nothing depends on where the majority element sits, so any algorithm is free to reorder,
discard, or pair off elements at will, provided the operation preserves majorityhood. Contrast
*Two Sum*, where returning indices is exactly what forbids sorting.

### Sorting is suspiciously effective here

In a sorted array, a value occupying more than half the slots must cover the middle index — you
cannot place more than `n/2` copies without straddling position `n//2`. That gives a two-line
solution. It is a good sanity check, not the target: O(n log n) and it mutates the input.

---

# 5. Brute-Force Approach

## Intuition

The definition is directly checkable. For each candidate value in the array, count its
occurrences in the whole array; if the count exceeds `n // 2`, that is the answer. No insight
required — just apply the definition literally.

## Algorithm

1. Let `n = len(nums)`.
2. For each index `i`: count how many `j` satisfy `nums[j] == nums[i]`, scanning the whole array;
   if that count is `> n // 2`, return `nums[i]`.
3. Return a sentinel (unreachable given the guarantee).

The threshold must be `count > n // 2`, not `>=`. With `n = 4` and two occurrences, `2 >= 2`
would wrongly accept a non-majority.

## Python Code

```python
from typing import List


class Solution:
    def majorityElement(self, nums: List[int]) -> int:
        n = len(nums)
        for i in range(n):
            count = 0
            for j in range(n):
                if nums[j] == nums[i]:
                    count += 1
            if count > n // 2:
                return nums[i]
        return -1   # unreachable: the problem guarantees a majority exists
```

## Time Complexity

The outer loop runs `n` times and each iteration performs a full inner scan of `n` elements, so
the work is `n × n = n²` comparisons — **O(n²)**.

The best case is little comfort: if the majority element sits at index 0 we return after one
inner scan, but an adversary puts all the minority elements first, forcing up to `n/2` full
scans. With `n = 5 × 10^4`, `n²` is `2.5 × 10^9` comparisons in a Python loop — minutes, not
seconds. This one really does time out.

## Space Complexity

**O(1)** auxiliary — two loop indices and a counter, nothing that grows with `n`.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste: **we recount the same value from scratch every time we encounter it.** The
inner loop answers "how many times does value `v` occur?" once per *element* rather than once
per *distinct value*, with no memory between questions. Section 6 takes that apart — and then
finds a second bottleneck hiding behind it.

---

# 6. The Key Interview Step: Brute Force → Optimal

This problem has **two** bottlenecks, removed one after the other. The first gets you to O(n)
time; the second to O(1) space. Do them in that order — the second only becomes visible once the
first is gone.

## What work is being repeated?

**Stage 1 — the time bottleneck.** The inner loop is a frequency query, `count(v)`, recomputed
from scratch for every occurrence of `v`. The array never changes, so `count(v)` is a fixed
number recomputed up to `n` times. If the majority element occupies 30,000 of 50,000 slots, that
is 30,000 separate full scans all computing the identical number.

**Stage 2 — the space bottleneck.** Fix stage 1 with a hash map: one pass tallying counts, then
take the maximum. That is O(n) time — but the map holds one entry per *distinct* value, and
there can be up to `n` of them, so it is Θ(n) space. The repeated work is gone; what remains is
that we are **storing far more than we need**, computing an entire frequency distribution in
order to extract a single value from it.

## What information do I wish I had?

For stage 1: *"I wish I could ask, in O(1), how many times a given value occurs."*

For stage 2 the wish must be sharper, because "the whole distribution" is exactly what we cannot
afford:

> "I don't need the counts. I need one value. Is there a constant-size piece of state I can carry
> through a single left-to-right pass that is guaranteed to end up holding the majority element?"

That question is the whole interview. To answer it, return to section 4: *the majority side
outnumbers everyone else combined.* Now ask what operation preserves that.

**The cancellation observation.** Take any two elements with **different** values and delete
both. Claim: if `m` was a strict majority before, it still is after.

> Before: `count(m) > n/2`. Deleting a pair of unequal values removes at most **one** copy of `m`
> (they cannot both be `m`, since they differ). So afterwards
> `count(m) >= count(m) - 1 > n/2 - 1 = (n - 2)/2`, and the new length is exactly `n - 2`. The
> strict-majority inequality survives intact.

Three lines of algebra, and that is the insight. Now iterate: keep cancelling unequal pairs. The
process must stop (each step removes two elements), and it can only stop when **every remaining
element has the same value** — otherwise two unequal ones would still be available. The
remainder is non-empty, because `m` still holds a strict majority of it and a strict majority of
an empty set is impossible. Therefore **everything left is `m`**, and reading any survivor gives
the answer.

## What data structure or technique provides that?

Almost nothing — and that is the point. To run "cancel unequal pairs" you never need to store
the pairs; you never look at them again. You only track the **un-cancelled leftovers**, and here
is the key structural fact: *the leftovers are always all the same value.* If you were carrying
two un-cancelled elements with different values, you would have cancelled them.

So the entire state is `candidate` (the value of the pile) and `count` (its size). Two
variables. O(1) space. Process left to right; for each new `x`:

- if the pile is empty (`count == 0`), start a new pile with `x`;
- if `x == candidate`, it joins the pile (`count += 1`);
- otherwise `x` cancels against one pile member — throw both away (`count -= 1`).

That is Boyer-Moore, derived rather than recalled. Nothing about it is arbitrary: each branch is
the mechanical consequence of "cancel unequal pairs, keep the leftovers".

## What complexity does that remove?

Stage 1 removed the inner scan: **O(n²) → O(n)** time. Stage 2 removed the per-value storage:
**O(n) → O(1)** space, with the pass count staying at one. The final algorithm reads each
element once, does a comparison and an increment, and never allocates. Both axes are now at
their theoretical floor (section 11 argues why).

---

# 7. Optimal Approach

## Core Idea

Sweep left to right holding a single `candidate` value and a `count` of un-cancelled copies of
it. Matching elements reinforce the candidate; non-matching elements cancel one copy each. When
the count hits zero the candidate is abandoned and the next element starts fresh. The candidate
standing at the end is the majority element.

## Why This Works

Each `count -= 1` is a **paid transaction**: it discards one copy of the candidate *and* one
element that is not the candidate. There are fewer than `n/2` non-majority elements in total and
more than `n/2` majority elements, and every cancellation consumes one from each side — so the
minority side runs out of ammunition first. The majority element can be knocked out of the
candidate slot temporarily, but it cannot be eliminated.

## Invariant

Let `P` be the prefix processed so far, of length `L`, with state `(candidate, count)`. Then:

> **`P` decomposes as `count` copies of `candidate`, plus a residual multiset `D` of size
> `L − count` which can be partitioned into `(L − count)/2` unordered pairs, each pair holding
> two *different* values.**

Two corollaries worth stating out loud:

- `L − count` is always even and never negative — every element either joins the pile or cancels
  one, so its parity never changes from its initial value of 0.
- The residual `D` is "balanced": no value in it can dominate, because it is made entirely of
  unequal pairs. Whatever majority information exists in the prefix is concentrated in the
  `count` copies of `candidate`.

Section 12 proves this by induction and derives the answer from it.

---

# 8. Step-by-Step Optimal Algorithm

1. Initialise `candidate = None` and `count = 0`.
2. For each `x` in `nums`, in order:
   1. **If `count == 0`:** the pile is empty, so adopt `x` — set `candidate = x`, `count = 1`.
      Check this branch **first**; it is the only one safe when `candidate` is still `None`.
   2. **Else if `x == candidate`:** `x` joins the pile, `count += 1`.
   3. **Else:** `x` cancels one pile member, `count -= 1`. Both are conceptually discarded;
      neither is stored.
3. Return `candidate`.

No second pass and no early exit. Do **not** return as soon as `count` gets large — a big count
mid-array proves nothing, since later elements can still cancel it down.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def majorityElement(self, nums: List[int]) -> int:
        candidate = None
        count = 0

        for x in nums:
            if count == 0:
                # Everything before this point has cancelled out; restart here.
                candidate = x
                count = 1
            elif x == candidate:
                count += 1
            else:
                # Pair x off against one copy of the candidate; both are discarded.
                count -= 1

        return candidate
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n)**, and this is a true worst case rather than an expected bound — no hashing is involved.
The loop body executes exactly `n` times, once per element, and each execution does one integer
comparison against zero, at most one equality comparison, and one increment or decrement. All
O(1), with no amortization and no hidden allocation. Every element is touched exactly once and
never revisited, so the total is `n` constant-cost steps.

Compare with the hash-map alternative, which is O(n) *expected*: Boyer-Moore's bound is
stronger, not just equal.

## Space Complexity

**O(1)** auxiliary, and literally so: two scalars, regardless of `n` or of how many distinct
values appear. No map, no sort buffer, no recursion, no copy of the input. The input array is
not modified.

---

# 11. Why Is This Optimal?

**Optimal in time, with a defensible lower bound.** Any correct algorithm must read every
element. Concretely, for odd `n = 2t + 1` and any index `k`, build the other `n − 1` entries as
`t` copies of `a` and `t` copies of `b`. If `nums[k] = a` the array has `t + 1` copies of `a`, a
strict majority; if `nums[k] = b` the majority is `b`. Both are legal inputs satisfying the
guarantee, and they differ *only* at index `k`. An algorithm that never reads index `k` must
return the same answer for both and is therefore wrong on one. Since this holds for every `k`,
all `n` reads are necessary: **Ω(n)**. Boyer-Moore is O(n).

**Optimal in space, trivially.** O(1) auxiliary cannot be beaten.

So unlike most problems, this one hits the floor on both axes simultaneously, and you can say so
with an actual argument rather than a hand wave. What it gives up is generality — see below.

---

# 12. Correctness Reasoning

The claim is that `candidate` at the end equals the majority element `m`. The proof has two
parts: an invariant that holds unconditionally, and a counting argument that uses the majority
guarantee exactly once, at the very end.

**Part 1 — the invariant, by induction on the prefix length `L`.**

> After processing a prefix `P` of length `L` with state `(c, k)`:
> `P = {k copies of c} ⊎ D`, where `|D| = L − k` is even and `D` splits into `(L−k)/2` pairs of
> *unequal* values.

- **Base, `L = 0`:** `k = 0`, `D` empty. Trivially true.
- **`count == 0` branch:** here `k = 0`, so `P = D` entirely, already paired. We set `c = x`,
  `k = 1`. The new prefix is `P ⊎ {x} = {1 copy of x} ⊎ D`, with `D` untouched. Holds.
- **`x == candidate` branch:** the new prefix is `{k+1 copies of c} ⊎ D`, `D` untouched. Holds.
- **`x != candidate` branch (so `k >= 1`):** the new prefix is `{k copies of c} ⊎ D ⊎ {x}`,
  which re-brackets as `{k−1 copies of c} ⊎ (D ∪ {c, x})`. Because `x != c`, the newly added
  `{c, x}` is a legal unequal pair, and the state becomes `(c, k−1)`. Holds.

Each branch adds one to `L` and moves `k` by ±1, so `L − k` changes by 0 or 2 — it starts at 0
and stays even and non-negative throughout.

**Part 2 — why the counter cannot mislead.**

At the end, `L = n` and the state is `(c, k)` with `n = k + |D|`, where `D` is `(n − k)/2`
unequal pairs. Let `m` be the majority element, so `count(m) > n/2`.

Every pair in `D` holds two different values, hence **at most one copy of `m`**. There are
`(n − k)/2` pairs, so `D` contains at most `(n − k)/2` copies of `m`.

Suppose, for contradiction, that `c != m`. Then none of the `k` copies of `c` are copies of `m`,
so *every* occurrence of `m` must live inside `D`:

```
count(m)  <=  (n - k)/2  <=  n/2
```

which contradicts `count(m) > n/2`. Therefore `c = m`, and the algorithm returns the majority
element.

Notice exactly where the guarantee was spent: the final inequality. The invariant itself is
unconditional — it holds for `[1, 2, 3, 4]` just as for `[2, 2, 1]`. What the majority guarantee
buys is the *conclusion*, by making "all of `m` hides in the residual" arithmetically impossible.

**Why a long cancellation streak is not dangerous.** The intuition people struggle with is: "the
count hit zero and the candidate switched to a wrong value — surely that can lose the answer?"
It cannot, for the reason above. Every decrement destroys one candidate *and* one non-candidate.
The minority elements number fewer than `n/2` in total, so they can fund at most `n/2 − 1`
cancellations across the entire run. Since `m` has more than `n/2` copies, at least one copy of
`m` is never paid for. That surplus is what forces `c` to end up as `m`, no matter how the array
is ordered. The counter can be *reset* many times; it can never be reset by minority elements
that do not exist.

**A corollary worth knowing:** `k >= 1` at the end whenever a majority exists. If `k` were 0 the
same inequality gives `count(m) <= n/2`, a contradiction. So the pile is never empty on a valid
input.

**Where it breaks without the guarantee.** On `[1, 2, 3, 4]` the invariant still holds but Part 2
has no majority to appeal to, and the algorithm returns `4` — an arbitrary value with no special
property. The fix is a second O(n) pass counting occurrences of `candidate` and checking
`> n // 2`, keeping O(n) time and O(1) space. See section 20.

**It terminates.** A bounded `for` over `n` elements with no back-jumps.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, `n = 1` | `[5]` | Loop or slice assuming `n >= 2`; using `>=` and rejecting it | `count == 0` on the first element adopts `5`. Note `1 > ⌊1/2⌋ = 0` |
| First element with `candidate = None` | any input | Comparing `x == candidate` before the zero check → `x == None` is `False` → `count` goes to `-1` and never recovers | The `if count == 0` branch is tested **first**, so `None` is never compared |
| All values identical | `[4, 4, 4, 4, 4]` | Implementations that reset the candidate on equality | Every element takes the `x == candidate` branch; `count` climbs to 5 |
| Candidate switches more than once | `[2, 2, 1, 1, 1, 2, 2]` | Returning early when `count` first exceeds `n // 2` | No early exit; the count is re-earned and `2` survives the full pass |
| Majority arrives entirely at the end | `[2, 3, 4, 1, 1, 1, 1, 1]` | Assuming the initial candidate wins; testing only front-loaded inputs | The first four cancel to `count = 0`, then `1` builds an uncancelled pile |
| Long run of distinct values first | `[1,2,3,4,5,6,7,8,8,8,8,8,8,8,8]` | `count` going negative, or `candidate` never being replaced | Each distinct value hits `count == 0` and simply becomes the new candidate |
| Negatives and zero as the answer | `[0, 0, 0, 5, -5]`, `[-1, -1, -1, 2, 3]` | Using `0`/`-1` as a "no candidate" sentinel, colliding with a real answer | `candidate = None` plus a separate `count` flag reserves no value |
| Exactly the minimum majority | `[1, 1, 1, 1, 2, 3, 4]` (4 of 7) | Threshold written `count >= n // 2` instead of `>` | Boyer-Moore never compares against a threshold at all |
| Maximum size, `n = 5 × 10^4` | 25,001 copies among 24,999 others | O(n²) times out; a counting array indexed by value blows up on ±10⁹ | One pass, two scalars, no allocation |

---

# 14. Dry Run the Optimal Solution

`nums = [2, 2, 1, 1, 1, 2, 2]` (official Example 2). `n = 7`, so the majority needs `> 3`
occurrences; `2` appears 4 times. Well chosen, because **the candidate is abandoned twice**
before `2` finally holds.

| step | `x` | branch taken | `candidate` after | `count` after |
| ---- | --- | ------------ | ----------------- | ------------- |
| start | — | — | `None` | 0 |
| 1 | 2 | `count == 0` → adopt | 2 | 1 |
| 2 | 2 | matches candidate | 2 | 2 |
| 3 | 1 | differs → cancel | 2 | 1 |
| 4 | 1 | differs → cancel | 2 | **0** |
| 5 | 1 | `count == 0` → adopt | **1** | 1 |
| 6 | 2 | differs → cancel | 1 | **0** |
| 7 | 2 | `count == 0` → adopt | **2** | 1 |

Return `2`. Correct.

Read the trace as cancellations: steps 3–4 pair the two leading `2`s off against two `1`s; step
6 pairs the third `1` off against a `2`. Four elements were spent cancelling three `2`s against
three `1`s, and the single surviving `2` at step 7 is the surplus the majority guarantee promised
had to exist. Note `count` ends at 1, not 4 — the final count is *not* the frequency.

---

# 15. How I Would Explain This While Coding

> "The definition-checking version is O(n²) because I recount the same value once per occurrence.
> A hash map fixes the time — one pass, tally everything, take the max — but costs O(n) space,
> and I think the follow-up wants constant space. So here's the observation I'll build on: if I
> take any two elements with different values and delete both, the majority element is still the
> majority, because I removed at most one copy of it and shortened the array by two. So I can
> keep cancelling unequal pairs, and when I can't cancel any more, everything left must be equal
> — and it must be the majority element. To implement that in one pass I don't need to store the
> pairs, only the un-cancelled leftovers, and those are always all the same value. So: one
> candidate, one count. Empty pile means adopt the current element; a match grows the pile;
> anything else cancels one off. Whatever's left standing is the answer. One pass, two variables,
> O(n) time and O(1) space. The important caveat is that this is only correct because a majority
> is guaranteed — without that promise I'd add a second pass to verify."

---

# 16. How I Should Code It in an Interview

1. Initialise `candidate = None` and `count = 0`, and say why `None` rather than `nums[0]` or
   `0`: values can be negative or zero, so no integer is safe as a "nothing yet" sentinel. The
   `count` variable tracks emptiness, so `candidate`'s initial value never matters.
2. **Write the `if count == 0` branch first.** This is the order-of-operations trap. If you write
   `if x == candidate: ... elif count == 0: ...`, then on the very first element you evaluate
   `x == None`, get `False`, fall through to the decrement branch, and `count` becomes `-1`. From
   there the `count == 0` branch never fires again and the candidate is frozen at `None` forever
   — a total failure that is easy to write and hard to spot.
3. In the adopt branch set `count = 1`, **not** `count = 0`. Setting it to 0 makes the next
   element re-adopt, and the function degenerates into "return the last element".
4. Use exactly three branches. Merging adopt and match (`if count == 0 or x == candidate: count
   += 1`) is wrong: it increments the count for a *different* value without updating `candidate`.
5. **No early return.** A tempting `if count > len(nums) // 2: return candidate` is unnecessary
   complexity you then have to justify — and if you get the threshold wrong (`>=`) it silently
   breaks. Just run the full pass.
6. Return `candidate` after the loop — not `count`, not `max(...)` of anything.
7. Say the caveat out loud when you finish: "this is correct because a majority is guaranteed;
   without that I'd add a verification pass." Interviewers frequently follow up on exactly this,
   and volunteering it is worth more than being asked.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [3, 2, 3]
Expected: 3
The happy path. Catches an off-by-one in the loop and a return of `count` instead of
`candidate`.
```

```text
nums = [2, 2, 1, 1, 1, 2, 2]
Expected: 2
The candidate is abandoned TWICE before 2 finally holds. Catches any early return
triggered by a large mid-array count, and an implementation that never re-adopts after
the count reaches zero.
```

```text
nums = [1]
Expected: 1
Minimum input. Catches a loop starting at index 1, and a `>=` threshold that would
reject the single element (1 > 0 must hold).
```

```text
nums = [1, 2, 3, 4, 5, 6, 7, 8, 8, 8, 8, 8, 8, 8, 8]
Expected: 8
A long run of distinct values before the majority appears. Catches `count` drifting
negative, and the branch-order bug where `x == candidate` is tested before `count == 0`.
```

```text
nums = [2, 3, 4, 1, 1, 1, 1, 1]     and     nums = [0, 0, 0, 5, -5]
Expected: 1  and  0
The first puts the majority entirely at the END, catching any assumption that the
first-adopted candidate wins. The second uses zero as the answer, catching 0 or -1 used
as a "no candidate yet" sentinel.
```

---

# 18. Common Interview Mistakes

- **Testing `x == candidate` before `count == 0`.** With `candidate = None` the first comparison
  is `x == None`, so `count` goes to `-1` and the algorithm is dead. The most common way to break
  this code.
- **Confusing "majority" with "mode".** Boyer-Moore does **not** find the most frequent element
  in general: on `[1, 1, 2, 2, 3]` the mode is 1 or 2 but the algorithm returns 3. It finds the
  mode only when the mode is a strict majority.
- **Believing the final `count` is the frequency.** In the dry run, `2` occurs four times but
  `count` ends at 1. If you need the frequency, count it in a second pass.
- **Claiming `sorted(nums)[n // 2]` is O(1) space.** Timsort is O(n log n) time and O(n)
  auxiliary in the worst case, and `sort()` mutates the caller's list. Both are fair game.
- **Using a counting array indexed by value**, with `nums[i]` up to `10^9` in magnitude.
- **Writing `count = 0` instead of `count = 1` when adopting**, making the function return the
  last element of the array.
- **Assuming it generalises to "more than n/3" by itself.** It does not — that needs *two*
  candidates, two counters, and a verification pass (Majority Element II).
- **Not mentioning the existence guarantee.** Shipping an algorithm whose correctness rests
  entirely on a precondition, without naming the precondition, reads as luck rather than
  understanding.

---

# 19. Pattern Recognition

## Main Pattern

**Boyer-Moore Majority Vote — pairwise cancellation compressed into O(1) streaming state.** The
general family is *frequent-items summarisation*: maintain a tiny fixed-size summary that
provably retains any element above a frequency threshold.

## What clues should make me think of it?

- The target is defined by a **fraction-of-n threshold** — "more than `n/2`", "more than `n/3`",
  "at least `n/k` times".
- The problem **guarantees** the element exists, or asks you to verify afterwards. Such a
  guarantee usually exists to make a non-verifying algorithm legal.
- **O(1) space is requested** while the value domain is far too large to index directly.
- The data is a **single-pass stream**, or you are told you can read it only once.
- You notice that an operation on the data — deleting two unequal elements — **preserves the
  property you are looking for**. That is the generic trigger for cancellation arguments.

## When should I NOT use this pattern?

- When you need the **actual mode** with no majority guarantee. Boyer-Moore returns garbage, and
  a verification pass tells you only *whether* the candidate is a majority, not what the true
  mode is. Use a `Counter`.
- When you need **frequencies**, not just the identity of one element.
- When the threshold is not "more than `n/k`" for small constant `k` — for large `k` Misra-Gries
  needs `k − 1` counters, which stops being O(1).
- When the array is already **sorted** — `nums[n // 2]` is a one-liner needing no argument.

## Related pattern

**Majority Element II (LeetCode 229)** — elements appearing more than `⌊n/3⌋` times. At most two
can qualify, and the same cancellation idea runs with two candidates and two counters,
cancelling only when the incoming value matches neither; verification is mandatory there because
existence is not guaranteed. That is a special case of **Misra-Gries**, which uses `k − 1`
counters for elements exceeding `n/k`. The shared idea: to survive compression into `k − 1`
slots, an element must be frequent enough that everything else cannot fully cancel it.

---

# 20. Interview Follow-Ups

**"What if a majority is not guaranteed?"**
Add a verification pass: run Boyer-Moore for a `candidate`, then count its occurrences and return
it only if `count > n // 2`, else a sentinel. Still O(n) time (two passes) and O(1) space. The
single most likely follow-up — have the two-line addition ready.

**"What about elements appearing more than ⌊n/3⌋ times?"**
At most two can exist (three would need more than `n` elements). Keep two `(candidate, count)`
pairs; an incoming value increments a matching candidate, fills an empty slot if one exists, and
otherwise decrements *both* counters — cancelling a group of three distinct values at once.
Verification is required at the end. O(n) time, O(1) space. Generalises to `n/k` as Misra-Gries
with `k − 1` counters.

**"The data is a stream you can only read once — what breaks?"**
Nothing about the algorithm; it is already single-pass with constant state. What breaks is
verification, which needs a second read. Without it you can only return the candidate
*conditional on* a majority existing.

**"You have the data split across 10 machines."**
The `(candidate, count)` summary is mergeable: combine two pairs by summing the counts if the
candidates match, or keeping the larger and subtracting the smaller if they differ. A global
majority is a majority somewhere, so it survives the merge — the cancellation argument applied
one level up.

**"Can you do it with divide and conquer?"**
Yes, and the CSV lists it. Recursively find the majority of each half; the global majority must
be the majority of at least one half (otherwise it would hold at most half of each, hence at most
half overall). Then count both candidates across the full range and pick the winner.
`T(n) = 2T(n/2) + O(n)` gives **O(n log n)** time and **O(log n)** stack — worse than
Boyer-Moore, but the right answer if D&C is explicitly requested. A randomized variant (pick a
random index, count it, retry) succeeds with probability `> 1/2` per attempt, giving expected
O(n) time and O(1) space with no worst-case bound.

---

# 21. Alternative Optimal Approach

Two alternatives are worth memorising, because they are what you write when the constraints
differ.

**A. Sort and take the middle — O(n log n) time.**

```python
from typing import List


class Solution:
    def majorityElement(self, nums: List[int]) -> int:
        nums.sort()
        return nums[len(nums) // 2]
```

Correct because more than `n/2` copies of one value, laid out contiguously in sorted order,
cannot avoid covering index `n // 2` — the block is longer than half the array, so wherever it
starts it straddles the midpoint. Two honest caveats: Timsort is O(n) auxiliary in the worst
case, so this is not really O(1); and it mutates the caller's array. Its virtue is being almost
impossible to get wrong under pressure.

**B. Hash counting — O(n) expected time, O(n) space.**

```python
from collections import Counter
from typing import List


class Solution:
    def majorityElement(self, nums: List[int]) -> int:
        counts = Counter(nums)
        return max(counts, key=counts.get)
```

The honest general-purpose answer, and what you would ship in production: it returns the mode
whether or not a majority exists, and gives you the frequencies for free if requirements change.
It is only "beaten" here because the follow-up specifically asks for constant space.

**Which to present:** lead with Boyer-Moore — the only one satisfying the stated follow-up on
both axes, and the one with the interesting argument. Mention `Counter` as what you would write
if the guarantee were removed and you needed the true mode, and sorting as the ten-second sanity
check.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Boyer-Moore majority vote — cancel unequal pairs, carry one candidate and one count
**Brute Force:** For each element, scan the whole array counting its occurrences; return the
first whose count exceeds `n // 2`
**Brute Time:** O(n²) — the same value is recounted once per occurrence
**Bottleneck:** First, repeated frequency queries (fixed by a hash map → O(n) time); then the map
itself being Θ(n) when only one value is wanted
**Key Insight:** Deleting any two elements with different values preserves strict majority
(removes ≤1 copy of `m` while shortening by 2), so cancel until everything left is equal — and
the un-cancelled leftovers are always the same value, so they fit in two variables
**Optimal Algorithm:** `count == 0` → adopt `x`; `x == candidate` → `count += 1`; else
`count -= 1`; return `candidate`
**Optimal Time:** O(n) worst case (no hashing, no amortization)
**Optimal Space:** O(1) — two scalars
**Invariant:** The processed prefix = `count` copies of `candidate` + a residual that splits
entirely into unequal pairs
**Main Edge Case:** Majority arriving only at the end, e.g. `[2,3,4,1,1,1,1,1]`, where the first
candidate is fully cancelled
**Main Coding Trap:** Test `count == 0` **before** `x == candidate`, or the first element compares
against `None` and drives the count to `-1`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no Python files, no
notebooks. Searching by title, by LeetCode slug (`majority-element`), by the classic id `169`,
and by normalised filename found nothing to compare against.

If an implementation lands here later, check three things in order: (a) is the `count == 0`
branch evaluated **before** the equality test against `candidate` — the reversed order passes
`[3,2,3]` and fails `[1,2,3,4,5,6,7,8,8,8,8,8,8,8,8]`; (b) does it claim O(1) space while calling
`sort()` or building a `Counter`, both O(n) auxiliary; and (c) does it state the majority-exists
precondition, or silently return a garbage candidate on inputs with no majority. If it also
handles the no-guarantee case, confirm the verification pass uses `> n // 2`, not `>=`.
