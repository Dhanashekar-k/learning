# Contiguous Array

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/contiguous-array
**Topics:** Array, Hash Table, Prefix Sum
**Main Pattern:** Prefix balance (+1/−1 transform) with a first-occurrence hash map
**CSV Position:** 141
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an array `nums` whose entries are only `0` or `1`. We must return the **length of
the longest contiguous block** of that array containing exactly as many `0`s as `1`s.

Details that actually matter:

- **Contiguous.** A block of consecutive positions. We may not skip elements or reorder them,
  which rules out counting-based answers like "2 × min(total zeros, total ones)". On
  `[1,0,1,1,1,0]` there are two 0s and four 1s, so that formula says 4 — but the only balanced
  blocks are the two `1,0` pairs at the ends, so the real answer is 2.
- **We return a length**, not the block itself and not how many such blocks exist. That choice
  turns out to decide what we store in our lookup structure.
- **Zero is a legal answer.** `[1,1,1]` has no balanced block at all, and the expected output
  is `0`.
- **The answer is always even.** Equal counts of two things means the total is twice one of
  them, so no odd length can ever be the answer. Useful as a sanity check on any output.
- **Constraints:** `1 <= len(nums) <= 10^5`, and every element is exactly `0` or `1`.

What makes it hard: "equal number of 0s and 1s" reads like a condition on *two* quantities, and
two quantities do not obviously fit the prefix-sum machinery. The second trap is that this
looks like a sliding-window problem — "longest subarray such that..." usually is — but the
window approach silently fails here, and understanding *why* is most of the insight.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it with the word "contiguous" stressed, and show you know that distinguishes it from
   a counting answer.
2. Give the tiny example that kills the naive formula.
3. Note that `0` is a valid output and that the answer must be even.
4. Name the brute force, price it against the constraint, and say what you will attack.

Something you could actually say:

> "So it's a binary array and I want the longest run of consecutive positions with as many 0s
> as 1s. Contiguous is the operative word — on `[1,0,1,1,1,0]` there are two 0s and four 1s, so
> if I could cherry-pick I'd get a block of 4, but the zeros are stranded at opposite ends and
> the best contiguous block is just `[1,0]`, so 2. If nothing balances, like `[1,1,1]`, the
> answer is 0. The brute force is every start and
> every end with a running count, which is n² — at n = 10⁵ that's 5×10⁹ steps, so it's not
> going to survive. Before I optimise I want to notice one thing: 'equal counts' only depends
> on the *difference* between the counts, not on both of them, so this is really a
> one-dimensional condition, and one-dimensional conditions over contiguous ranges are what
> prefix sums are for."

---

# 3. Clarifying Questions

- **If several blocks tie for the maximum length, do you want any specific one** (say the
  leftmost) — or is the length genuinely all you need? It changes whether I track indices.
- **Should "no balanced block exists" be `0` or `-1`?** I will assume `0` unless you say
  otherwise, since it is the length of the empty block.
- **Is the array fixed, or will I be asked about many subranges of it?** Repeated range queries
  would push me toward a different structure entirely rather than a single pass.
- **Is there a memory budget?** My plan uses O(n) auxiliary space; if that is a problem I would
  want to know now, because there is no known way to get O(n) time in O(1) space here.
- **Would you like the generalised version** — equal counts of two *given* values inside an
  array that also contains other values? It is the same algorithm with a different encoding,
  and it is a common follow-up.

**Which constraints actually decide the algorithm:** `n` up to `10^5` puts the O(n²) brute
force at about 5×10⁹ inner steps — minutes in Python, so it is not a borderline call, it is
disqualified. That leaves O(n) or O(n log n), and since nothing here is order-dependent, O(n)
is the target. The fact that the values are exactly `{0, 1}` matters twice: it lets me re-encode
each element as ±1 without losing any information, and it bounds the running balance to
`[-n, n]`, which means a plain list can replace the hash map if I ever want worst-case O(1)
lookups instead of expected O(1).

---

# 4. What Should I Notice?

### "equal number of 0 and 1" is a condition on one number, not two

`zeros(i..j) == ones(i..j)` is the same statement as `ones(i..j) - zeros(i..j) == 0`. The
moment you write it that way, a two-dimensional state `(zeros, ones)` collapses into a single
scalar. That collapse is the whole problem — everything after it is standard machinery. Keep an
eye out for it generally: "equal counts", "as many X as Y", "balanced" all mean *difference is
zero*.

### The statistic is additive, and the range is contiguous

Give each element a weight: `1 -> +1`, `0 -> -1`. Then `ones(i..j) - zeros(i..j)` is exactly the
**sum** of the weights over `i..j`. Sums over contiguous ranges are prefix sums:
`sum(i..j) = P[j+1] - P[i]`. So the condition becomes `P[j+1] - P[i] == 0`, i.e.
**`P[j+1] == P[i]`** — two prefix values being *equal*. A search for a pair with a given
difference has just become a search for a *repeat*, and repeats are what hash maps find.

### "maximum length", not "how many"

This is the fork in this family of problems. If the question were "how many balanced
subarrays", the map would store how many times each prefix value has occurred and we would add
that count. Because it asks for the *longest*, the map instead stores the **earliest index** at
which each prefix value occurred — for a fixed right end, the leftmost matching left end gives
the longest block. Same transform, different payload.

### Values restricted to `{0, 1}`

Two consequences. The running balance lives in `[-n, n]`, only `2n + 1` possible values, so a
flat list indexed by `balance + n` is a legitimate replacement for the dictionary. And with only
two symbols, the ±1 encoding is lossless: no information about the array is thrown away by
replacing it with the balance sequence.

### Why the sliding-window instinct fails here

"Longest subarray such that …" is usually a two-pointer window. It does not work here, and the
reason is precise: a window works when the predicate is **monotone** in the window — once a
window is invalid, extending it keeps it invalid, so shrinking from the left is safe. Balance
is not monotone. `[1,1,0,0]` is balanced; `[1,1,0]` is not; `[1,1]` is not; `[1]` is not.
Growing the window can make it balanced, unbalanced, then balanced again. There is no
direction in which to move a pointer, so there is nothing for a window to do. Say this out
loud — recognising that a pattern does *not* apply is worth as much as applying one.

---

# 5. Brute-Force Approach

## Intuition

Enumerate every contiguous block and check it. Fix a start, then walk the end rightwards
keeping a running count of zeros and ones — that way each extension is O(1) instead of
recounting from scratch. Whenever the two counts match, the block is balanced, so record its
length if it beats the best so far.

## Algorithm

1. `best = 0`.
2. For each `start` in `0 .. n-1`:
3. &nbsp;&nbsp;Reset `zeros = 0`, `ones = 0`.
4. &nbsp;&nbsp;For each `end` in `start .. n-1`: bump the count matching `nums[end]`.
5. &nbsp;&nbsp;&nbsp;&nbsp;If `zeros == ones`, update `best` with `end - start + 1`.
6. Return `best`.

Note there is no early `break`: unlike a "sum at least k" problem, a longer block can become
balanced again after being unbalanced, so we must look at every end.

## Python Code

```python
from typing import List


class Solution:
    def findMaxLength(self, nums: List[int]) -> int:
        n = len(nums)
        best = 0

        for start in range(n):
            zeros = 0
            ones = 0
            for end in range(start, n):
                if nums[end] == 1:
                    ones += 1
                else:
                    zeros += 1
                if zeros == ones:
                    best = max(best, end - start + 1)

        return best
```

## Time Complexity

The outer loop runs `n` times; for a fixed `start` the inner loop runs `n - start` times, and
each iteration does one increment and one comparison. Summing gives
`n + (n-1) + … + 1 = n(n+1)/2` iterations, so the work grows like `n²/2` — **O(n²)**.

At `n = 10^5` that is 5×10⁹ inner steps. Even at an optimistic 10⁷ Python operations per
second that is several minutes. It is not close.

## Space Complexity

**O(1)** auxiliary — two counters, two loop variables and the running best. Nothing scales with
`n`.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste is **re-counting shared suffixes**. The pass for `start = 0` counts the
zeros and ones of `nums[0..n-1]` position by position; the pass for `start = 1` counts
`nums[1..n-1]` again from scratch, having learned nothing from the first pass even though it
walks almost exactly the same elements. Every element `nums[k]` is counted `k + 1` separate
times, once per start at or before it.

The subtler waste is structural: we are *enumerating* Θ(n²) candidate blocks when the answer is
a single number. Any solution that touches every (start, end) pair is doomed regardless of how
cheap each touch becomes — a point worth checking before "optimising" the inner test.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two layers, and it is important to peel them in order because the first fix is a trap.

**Layer 1 — recomputing counts.** Each element is counted once per start that precedes it.
The obvious fix is to precompute prefix counts once: `ones_upto[k]` and `zeros_upto[k]` for
every `k`, after which any block's counts are two subtractions.

**Layer 2 — and this is the real one — enumerating pairs.** After the layer-1 fix, the code
still looks like this:

```
for start in range(n):
    for end in range(start, n):
        if ones_upto[end+1] - ones_upto[start] == zeros_upto[end+1] - zeros_upto[start]:
            ...
```

Each test is now O(1) instead of amortised O(1), which is no improvement at all: there are
still Θ(n²) tests, so the total is still O(n²). **Precomputation moved the bottleneck without
removing it.** The lesson to say out loud: when the brute force is "check every pair", making
the check cheaper cannot help; you have to stop looking at pairs.

## What information do I wish I had?

Rearrange the predicate so that the two endpoints separate. Using the ±1 weights and the prefix
balance `B[k] = (number of 1s in nums[0..k-1]) - (number of 0s in nums[0..k-1])`:

```
block (i..j) is balanced
  <=> ones(i..j) - zeros(i..j) == 0
  <=> B[j+1] - B[i] == 0
  <=> B[j+1] == B[i]
```

Everything about `i` is on one side and everything about `j` is on the other. So the wish
becomes concrete and one-sided:

> "Standing at right endpoint `j` with balance `b`, I wish I could ask in O(1): *what is the
> smallest index `i` whose prefix balance also equals `b`?* Then `j - i` is the longest
> balanced block ending at `j`, and I never have to consider any other left endpoint."

Two features of that wish are worth naming. First, it is a **membership/lookup** question about
one specific value, not a search over a range — exactly the shape a hash map answers. Second,
it asks for the **smallest** such index, which is what turns "some balanced block" into "the
longest one".

## What data structure or technique provides that?

A **dictionary from balance value → the first index at which that balance occurred**, built as
we scan. One pass, one lookup per position.

Three details make it correct, and each one is a bug if you get it wrong:

- **Store the first occurrence only.** If a balance value is already a key, do *not* overwrite
  it. A later index with the same balance can only produce a shorter block. Writing
  `first_index[balance] = i` unconditionally is the most common way to break this solution: on
  `[0,1,0,1,0,1,0,1]` it returns 2 instead of 8.
- **Seed the map with `{0: -1}`.** Derive it rather than memorise it. A block that starts at
  index 0 and ends at index `i` is balanced exactly when the running balance after `i` is `0`,
  and its length is `i + 1`. For the formula `length = i - first_index[balance]` to produce
  `i + 1`, the map must report `-1` for balance `0`. And that is not a hack: `-1` is the index
  of the *last element of the empty prefix*, whose balance genuinely is 0. Without the seed,
  every answer anchored at index 0 is lost — `[0,1]` returns 0 instead of 2.
- **Update the balance before the lookup**, so the current element is inside the block being
  measured.

## What complexity does that remove?

It removes the pair enumeration entirely — the `Θ(n²)` candidate blocks are never generated.
For each right endpoint we consult one key and, at most, insert one key.

- **Time:** `n` iterations, each doing one arithmetic update, one dictionary lookup and at most
  one insert, all expected O(1). **O(n²) → O(n) expected.**
- **Space:** **O(1) → O(n)**, because the map can hold up to `n + 1` distinct balance values
  (one per prefix). That is the trade, and it is a good one at these constraints.

The elegance is that a *maximisation over pairs* became a *scan with a memory of firsts*. That
reframe — "for each right end, the best left end is determined, so store enough to look it up" —
is the reusable idea, far more than the specific ±1 trick.

---

# 7. Optimal Approach

## Core Idea

Walk left to right maintaining a single integer `balance`, incremented on a `1` and decremented
on a `0`. Keep a dictionary `first_index` mapping each balance value to the earliest index at
which it was seen, pre-seeded with `{0: -1}` for the empty prefix. At each index `i`:

- If the current `balance` has been seen before at index `p`, then the block
  `nums[p+1 .. i]` has net balance zero, i.e. equal counts — a candidate answer of length
  `i - p`.
- If it has not been seen before, record `first_index[balance] = i`, so future positions can
  measure back to here.

Return the best candidate length found.

## Why This Works

Because every balanced block is *exactly* a pair of positions where the prefix balance repeats,
and vice versa. The map holds the leftmost member of each such pair, so for each right endpoint
the algorithm considers precisely the longest block ending there — and the global maximum is
the maximum over right endpoints of those per-endpoint bests. Nothing is missed and nothing
invalid is produced.

## Invariant

**Just before processing index `i`:**

1. `balance` equals `(number of 1s) - (number of 0s)` over `nums[0..i-1]` — the balance of the
   prefix that stops right before `i`.
2. `first_index` contains a key for **every** balance value achieved by the prefixes ending at
   indices `-1, 0, 1, …, i-1` (index `-1` meaning the empty prefix), and its value is the
   **smallest** such index. No other keys exist.
3. `best` is the length of the longest balanced block lying entirely within `nums[0..i-1]`.

Point 2 is what makes the answer maximal, and it is maintained precisely by the "insert only
when absent" branch: the first write for a key is the smallest index, and it is never
overwritten.

---

# 8. Step-by-Step Optimal Algorithm

1. Create `first_index = {0: -1}` — balance `0` was reached by the empty prefix, whose last
   index is `-1`.
2. Set `balance = 0` and `best = 0`.
3. For each index `i` with value `value` in `nums`:
4. &nbsp;&nbsp;Update the balance: `+1` if `value == 1`, otherwise `-1`.
5. &nbsp;&nbsp;If `balance` is a key of `first_index`:
6. &nbsp;&nbsp;&nbsp;&nbsp;The block from `first_index[balance] + 1` through `i` is balanced;
   its length is `i - first_index[balance]`. Update `best` with the maximum.
7. &nbsp;&nbsp;Else (`balance` is new):
8. &nbsp;&nbsp;&nbsp;&nbsp;Record `first_index[balance] = i`.
9. Return `best`.

Steps 5–8 are an `if/else`, not two independent statements. Inserting on the "already present"
branch as well would destroy the earliest-index invariant.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def findMaxLength(self, nums: List[int]) -> int:
        # balance value -> the earliest index at which that balance was reached.
        # Balance 0 is reached "before" index 0, which is what the -1 seed records.
        first_index = {0: -1}
        balance = 0
        best = 0

        for i, value in enumerate(nums):
            balance += 1 if value == 1 else -1

            if balance in first_index:
                best = max(best, i - first_index[balance])
            else:
                # Only the FIRST index matters: a later one can only give a shorter span.
                first_index[balance] = i

        return best
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n) expected**, where `n = len(nums)`.

Derivation: the loop body executes exactly `n` times — once per element, with no nested loop
and no back-tracking. Inside it we do one comparison and one addition to update `balance`, one
dictionary membership test, and then either one `max` or one dictionary insert. Python
dictionaries hash the key and probe a table, so lookup and insert are O(1) *expected*, not
worst-case; with adversarially colliding keys a hash table can degrade. The keys here are small
integers in `[-n, n]`, which CPython hashes to themselves, so degradation does not occur in
practice — but saying "expected" is the precise claim, and the flat-array variant in section 21
upgrades it to worst-case O(1).

## Space Complexity

**O(n)** auxiliary. There are exactly `n + 1` prefixes (including the empty one), so at most
`n + 1` distinct balance values can ever be inserted; the map is bounded by that, not by the
`2n + 1` values the balance *could* take. The worst case is a strictly monotone array such as
all zeros, where every prefix has a new balance and the map really does reach `n + 1` entries.
No recursion, so no stack term.

---

# 11. Why Is This Optimal?

**Time: yes, up to constants.** Every element must be read. Suppose an algorithm returns
without inspecting `nums[k]` for some `k`, on an input of length `n ≥ 2`. Compare the all-ones
array, whose answer is `0`, with the array that is all ones except a `0` at position `k`, whose
answer is `2` (position `k` pairs with a neighbour). The two inputs differ only at the unread
position, so a deterministic algorithm produces the same output for both and is wrong on one.
Hence Ω(n) reads are necessary, and this algorithm is O(n).

**Space: this is the standard interview-optimal solution, and the trade is real.** The O(n) map
is not provably necessary — but no O(n)-time, O(1)-space method is known for this problem, and
the natural O(1)-space idea (a sliding window) is ruled out by the non-monotonicity argument in
section 4. What you *can* do is swap the hash map for a flat list of size `2n + 1` (section 21):
that keeps the space at O(n) while making every lookup worst-case constant time rather than
expected. So the honest summary is: linear time is optimal, and linear extra space is the price
we do not currently know how to avoid.

---

# 12. Correctness Reasoning

**Every reported length is achievable.** `best` is only updated with `i - p` where
`p = first_index[balance]` and `balance` is the prefix balance through index `i`. By the
invariant, `p` is an index whose prefix balance is also `balance`. Therefore the block
`nums[p+1 .. i]` has net weight `balance - balance = 0`, meaning its `+1`s and `-1`s cancel,
meaning it holds equally many `1`s and `0`s. Its length is `i - (p + 1) + 1 = i - p`, exactly
what we recorded. So no reported value is a fantasy.

**No balanced block is missed.** Let the optimal block be `nums[l .. r]`, with `l ≤ r`. Its
balance is zero, so `B[r+1] = B[l]` in prefix terms — equivalently, the running balance after
processing index `r` equals the running balance after processing index `l - 1` (which is `0` by
definition when `l = 0`). Call that common value `b`. Index `l - 1` is processed strictly before
index `r` (or is the seed when `l = 0`), so by the time the loop reaches `i = r`, the key `b`
exists in the map and `first_index[b] ≤ l - 1` — the map keeps the smallest index for `b`.
Therefore at `i = r` the algorithm computes `r - first_index[b] ≥ r - (l - 1) = r - l + 1`,
which is at least the optimal length. Combined with the previous paragraph (nothing overshoots),
`best` equals the optimum exactly.

**The seed is not a special case, it is the `l = 0` case of that argument.** Blocks starting at
index 0 need the prefix "ending at index −1", and the seed is the only way it is in the map.

**Termination and totality.** A single bounded `for` loop with no early exit; `best` starts at
`0`, so an array with no balanced block returns `0` rather than something undefined.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single element | `[0]` → `0` | Returning `1`, or crashing because the map is empty | Balance becomes `-1`, which is a new key, so `best` stays `0` |
| No balanced block at all | `[1,1,1,1]` → `0` | Initialising `best = 1` or returning `-1` | The balance strictly increases, so every value is new; `best` never updates |
| Answer starts at index 0 | `[0,1,1,0]` → `4` | Missing the `{0: -1}` seed → returns `2` | At `i = 3` the balance is `0`, found at `-1`, giving `3 - (-1) = 4` |
| A balance value repeats many times | `[0,1,0,1,0,1,0,1]` → `8` | Overwriting the stored index each time → returns `2` | The insert lives in the `else` branch, so only the first index survives |
| Odd-length input | `[1,0,1,0,1,0,1]` → `6` | Expecting the whole array; off-by-one that returns `7` | Parity makes a zero balance impossible over an odd span; the map arithmetic returns `6` |
| Best block is strictly interior | `[1,1,0,0,1,1,1]` → `4` | Assuming the answer touches a boundary, or only checking prefixes/suffixes | Every right endpoint is measured against its own earliest match |
| Maximum size, all identical | `[0] * 10**5` → `0` | O(n²) time-out; in C/Java, an `int` balance is fine but a `short` would overflow | One pass; balance reaches `-10^5`, which Python handles natively |
| Maximum size, fully alternating | `[0,1] * 50000` → `100000` | Returning only the first pair (`2`) because the earliest index was overwritten | The seed's `0 → -1` entry is never replaced, so the final index measures back to `-1` |

---

# 14. Dry Run the Optimal Solution

`nums = [0, 1, 1, 0, 1]` — expected answer `4` (the block `[0,1,1,0]` at indices 0–3).

| `i` | `nums[i]` | `balance` after update | in map? | action | `first_index` after | `best` |
| --- | --------- | --------------------- | ------- | ------ | ------------------- | ------ |
| — | — | 0 (seed) | — | seed the empty prefix | `{0: -1}` | 0 |
| 0 | 0 | −1 | no | store `-1 → 0` | `{0: -1, -1: 0}` | 0 |
| 1 | 1 | 0 | **yes**, at `-1` | length `1 - (-1) = 2` | unchanged | **2** |
| 2 | 1 | 1 | no | store `1 → 2` | `{0: -1, -1: 0, 1: 2}` | 2 |
| 3 | 0 | 0 | **yes**, at `-1` | length `3 - (-1) = 4` | unchanged | **4** |
| 4 | 1 | 1 | **yes**, at `2` | length `4 - 2 = 2` | unchanged | 4 |

Return **4**.

Two moments to point at. At `i = 3` the seed did the work — without `{0: -1}` this update never
happens and the answer collapses to 2. At `i = 4` the map already contained balance `1`, and
crucially we did **not** overwrite it with index 4; had we, a later position with balance `1`
would have measured back to 4 instead of 2 and under-reported.

---

# 15. How I Would Explain This While Coding

> "The brute force is every start and every end with running counts — O(n²), and at 10⁵ that's
> 5 billion steps, so it's out. The first thing I'd notice is that 'equal counts' really means
> 'the difference is zero', so I can encode a 1 as +1 and a 0 as −1 and ask for a subarray
> summing to zero. Sums over contiguous ranges are prefix sums, so a block from `i` to `j` sums
> to zero exactly when the prefix balance at `j+1` equals the prefix balance at `i`. That's the
> whole reduction: 'find a balanced block' became 'find two positions where the running balance
> repeats'. Now, I want the *longest* one, so for each position I want the earliest earlier
> position with the same balance — which is a dictionary from balance to first index. I seed it
> with balance 0 at index −1, because the empty prefix has balance zero and lives just before
> index 0; that's what lets a block starting at index 0 be found, and the length formula
> `i - (-1)` gives `i + 1` as it should. Then it's one pass: update the balance, and if I've
> seen this balance before, the distance back to its first occurrence is a candidate answer;
> otherwise record this index as the first occurrence. Never overwrite an existing key — that's
> the bug that silently shortens every answer. One pass with expected O(1) dictionary
> operations, so O(n) time and O(n) space."

---

# 16. How I Should Code It in an Interview

1. Write the seeded dictionary first — `first_index = {0: -1}` — and *say why the −1 is there*
   as you type it. That single line is what the problem is testing.
2. Initialise `balance = 0` and `best = 0` before the loop. `best = 0` is also the correct
   answer for arrays with no balanced block, so no separate "not found" handling is needed.
3. Loop with `enumerate` so you have both the index and the value without indexing twice.
4. **Update `balance` first, before any lookup.** The balance must already include `nums[i]`,
   because the block being measured ends at `i` inclusive.
5. **Look up, then branch with `else`.** Not two statements — an `if/else`.
6. Use `i - first_index[balance]`, with **no `+ 1`**.
7. Return `best`.

Order-of-operations traps to state explicitly:

> **The insert must be in the `else` branch.** If you write `first_index[balance] = i`
> unconditionally after the lookup, every repeated balance is overwritten with the latest
> index, and you end up reporting the *shortest* balanced block ending at each position.
> `[0,1,0,1,0,1,0,1]` returns 2 instead of 8 — and it still passes the small official examples,
> which is what makes it dangerous.

> **The length is `i - first_index[balance]`, not `i - first_index[balance] + 1`.** The stored
> index is the last position *not* included in the block: the block runs from
> `first_index[balance] + 1` to `i`. Adding one is the classic off-by-one and it makes every
> answer odd, which contradicts the parity sanity check.

> **Update the balance before the membership test.** Testing first and updating afterwards
> measures blocks that stop one element short, and it breaks the `-1` seed's meaning.

If you prefer, you can compute the balance as `balance += 2 * value - 1`, which is the same
thing without a branch. Either is fine; the explicit `+1 if value == 1 else -1` narrates better.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [0, 1]
Expected: 2
The smallest balanced input. Catches a missing {0: -1} seed, which returns 0 here.
```

```text
nums = [0, 1, 0]
Expected: 2
Two different balanced blocks of the same length. Catches an off-by-one that returns 3
and any assumption that the answer is unique.
```

```text
nums = [0, 1, 1, 1, 1, 1, 0, 0, 0]
Expected: 6
The official long example: the answer is interior (indices 3..8), not a prefix and not the
whole array. Catches solutions that only test prefixes or that stop at the first match.
```

```text
nums = [0, 1, 0, 1, 0, 1, 0, 1]
Expected: 8
The same balance value recurs repeatedly. Catches overwriting first_index on every hit,
which returns 2.
```

```text
nums = [1, 1, 1, 1]
Expected: 0
No balanced block exists. Catches best initialised to 1, and catches returning -1.
```

```text
nums = [0] * 100000
Expected: 0
Maximum constraint with a strictly monotone balance, so the map really does grow to
n + 1 entries. Catches an O(n^2) solution by timing out and confirms no unbounded memory
growth beyond the prefix count.
```

---

# 18. Common Interview Mistakes

- **Forgetting the `{0: -1}` seed.** Every block anchored at index 0 becomes invisible. It is
  the defining trap of this problem, and it survives the shortest test cases, so it must be
  reasoned about rather than tested into existence.
- **Overwriting the stored index.** Turning the `else` into an unconditional assignment
  silently converts "longest" into "shortest ending here". No exception, no crash — just wrong
  numbers on inputs longer than the samples.
- **Adding `+ 1` to the length.** Produces odd lengths, which are impossible for this problem;
  a parity check on your own output catches it instantly.
- **Storing counts instead of indices.** That is the solution to the *counting* variant of this
  family. If the payload of your map is a frequency, you are answering a different question.
- **Reaching for a sliding window.** "Longest subarray with property P" primes the pattern, but
  the property here is not monotone under extension, so there is no valid pointer movement.
  Being able to explain that is a strong signal.
- **Trying to answer from the totals.** `2 * min(total_zeros, total_ones)` ignores contiguity
  and overshoots on `[1,0,1,1,1,0]` (says 4, truth is 2).
- **Precomputing prefix counts and stopping there.** It makes each pair test O(1) but leaves
  Θ(n²) tests. If you present this as the optimisation, you have not solved the problem.
- **Using two separate maps for zeros and ones.** Redundant: only the difference matters, so
  one integer replaces both counters.
- **Claiming worst-case O(1) for a Python `dict`.** It is expected O(1). Say "expected", or use
  the flat-array version and then the claim is exact.

---

# 19. Pattern Recognition

## Main Pattern

**Re-encode, then prefix-sum, then look up a repeat.** Convert a categorical condition
("equally many 0s and 1s") into an arithmetic one via a ±1 weighting, so that the condition on a
range becomes an equality between two prefix values — then answer it with a hash map keyed by
prefix value.

## What clues should make me think of it?

- Wording like **"equal number of X and Y"**, "as many … as …", "balanced", or "the same count
  of". All of them mean *difference is zero*, and a difference of counts is additive.
- The range is **contiguous**, and the statistic you care about is **additive over elements**.
  Additivity is exactly the property that makes `f(i..j) = P[j+1] - P[i]` legal; without it
  there is no prefix formulation at all.
- The alphabet is **small and fixed** (here just `{0, 1}`), so an encoding exists that loses
  nothing.
- The brute force's inner loop turns out to be **a search for a matching left endpoint**, not a
  computation.

## When should I NOT use this pattern?

- **When the statistic is not additive.** "Number of *distinct* values in `nums[i..j]`" cannot
  be written as a difference of prefixes, so no amount of prefix cleverness helps.
- **When the predicate is monotone under extension** — "sum ≥ k with non-negative values",
  "at most k distinct". Then a two-pointer window is O(1) space and simpler; the map is
  overkill.
- **When the answer must be a *count* of subarrays rather than the longest one.** The transform
  is identical, but the map's payload changes from "first index" to "how many times seen", and
  mixing the two up is the classic error. Problem 129 in this folder is the counting member of
  this family; its section 19 lays out that side, including the `atMost` decomposition that has
  no analogue here.
- **When elements can be negative and you want the shortest/longest sum-bounded window** — a
  plain first-occurrence map is not enough and you end up in monotonic-deque territory
  (problem 130).

## Related pattern

- **Subarray Sum Equals K (LC 560)** — the same prefix map, but keyed on `prefix - k` and
  storing frequencies because it counts.
- **Continuous Subarray Sum (LC 523)** — the closest relative: it also stores **first index**
  rather than a frequency, because it asks for existence of a long-enough block, and it keys on
  `prefix % k` instead of a raw balance. If you understand why 523 and this problem both store
  indices while 560 stores counts, you understand the whole family.
- **Maximum Size Subarray Sum Equals k (LC 325)** — literally this problem with arbitrary
  integers and an arbitrary target: keep the first-occurrence map, look up `balance - k`.
- **Binary Subarrays With Sum (LC 930)** — binary array again, counting instead of maximising,
  which is the other axis of the same 2×2 grid.

---

# 20. Interview Follow-Ups

**"Return the actual subarray, not its length."**
Track `best_start` alongside `best`: whenever you improve `best`, record
`best_start = first_index[balance] + 1`. Return `nums[best_start : best_start + best]`. Same
complexity; only bookkeeping changes.

**"Now the array holds arbitrary integers and you want equal counts of two given values `a` and
`b`."**
Same algorithm with a three-way encoding: `a -> +1`, `b -> -1`, everything else `-> 0`. Zero
weights are harmless — they leave the balance unchanged, so an element that is neither `a` nor
`b` simply extends the block for free, which is the correct semantics.

**"Longest subarray where the count of 1s exceeds the count of 0s by exactly `k`."**
Look up `balance - k` instead of `balance`, and keep seeding with `{0: -1}`. Everything else is
unchanged — this is the general form, of which our problem is the `k = 0` case.

**"How many balanced subarrays are there, rather than the longest?"**
Switch the map's payload to a frequency and add `first_index[balance]` to a running total
before incrementing it. That is the counting sibling of this problem (and of LC 560).

**"What if the data streams and you must answer at any moment?"**
The algorithm is already online — it processes each element once and never looks back — so the
current `best` is always the answer for everything seen so far. Memory is the catch: the map
grows with the number of distinct balances, up to O(n).

**"Can you do it in O(1) extra space?"**
Not by any known technique in linear time. The sliding-window route is ruled out by
non-monotonicity, so the honest answer is: sort-free, window-free, you need the memory of
earlier prefix values.

**"Two-dimensional version: largest submatrix with equally many 0s and 1s."**
Fix a pair of rows, collapse the columns between them into a 1-D balance array, and run this
exact algorithm on it. That is O(m²·n) for an `m × n` matrix — the standard way every 1-D
subarray technique lifts to 2-D.

---

# 21. Alternative Optimal Approach

**Replace the dictionary with a flat list indexed by `balance + n`.**

The balance after any prefix lies in `[-n, n]`, so it can index a list of length `2n + 1` once
shifted by `n`. Direct indexing removes hashing entirely, which makes every lookup **worst-case**
O(1) rather than expected O(1), and in CPython it is meaningfully faster in constant factors.

```python
from typing import List


class Solution:
    def findMaxLength(self, nums: List[int]) -> int:
        n = len(nums)
        # The balance lives in [-n, n], so shift by n and index a flat list.
        # -2 means "not seen yet"; real stored indices are -1 or larger.
        first_index = [-2] * (2 * n + 1)
        first_index[n] = -1
        balance = n
        best = 0

        for i, value in enumerate(nums):
            balance += 1 if value == 1 else -1

            if first_index[balance] != -2:
                best = max(best, i - first_index[balance])
            else:
                first_index[balance] = i

        return best
```

Note the two adaptations: `balance` starts at `n` (the shifted representation of 0), and the
"unseen" sentinel must be `-2` rather than `-1`, because `-1` is a *legitimate* stored value —
it is the seed. Using `-1` as the sentinel silently disables the seed and reintroduces exactly
the bug this problem is built around.

- Time: **O(n)** worst case, same single pass.
- Space: **O(n)** — `2n + 1` slots, which is a larger constant than the dictionary when few
  balances are visited (e.g. a mostly alternating array touches only a handful of values but
  still allocates the whole list).

Which to present: the dictionary version, because it is shorter, generalises immediately to the
"arbitrary integers" follow-up where the balance is unbounded, and is what the interviewer
expects. Bring up the flat list when they ask about worst-case guarantees, hash collisions, or
constant factors — it is the right answer to "can you avoid hashing?".

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** ±1 re-encoding → prefix balance → hash map of first occurrence
**Brute Force:** Every (start, end) pair with running zero/one counters
**Brute Time:** O(n²) — about 5×10⁹ steps at n = 10⁵
**Bottleneck:** Θ(n²) candidate blocks are enumerated; precomputing prefix counts makes each
test O(1) but does not reduce the number of tests
**Key Insight:** Equal counts ⇔ difference is zero ⇔ `prefix_balance[j+1] == prefix_balance[i]`,
so a balanced block is exactly a **repeat** of a prefix value
**Optimal Algorithm:** One pass; `balance += 1 if v == 1 else -1`; if the balance was seen
before at `p`, candidate length is `i - p`; otherwise record `balance -> i`
**Optimal Time:** O(n) expected
**Optimal Space:** O(n) — at most `n + 1` distinct prefix balances
**Invariant:** Before index `i`, the map holds the **smallest** index for every balance achieved
by prefixes ending at `-1 … i-1`
**Main Edge Case:** `[0,1,1,0]` — the answer starts at index 0 and only the `{0: -1}` seed finds
it
**Main Coding Trap:** Insert **only** when the balance is absent (`else` branch), and use
`i - first_index[balance]` with no `+ 1`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no Python or
notebook files. Searching by title ("Contiguous Array"), by LeetCode slug (`contiguous-array`),
and by normalised filename produced no implementation to review.

If code appears here later, four checks decide whether it is right: (a) is the map seeded with
`{0: -1}`, (b) is the insert guarded so an existing balance is never overwritten, (c) is the
length computed as `i - first_index[balance]` with no `+ 1`, and (d) does it return `0` — not
`-1` — when no balanced block exists. A fast smoke test for all four at once is
`[0,1,1,0]` (must give 4) together with `[0,1,0,1,0,1,0,1]` (must give 8).
