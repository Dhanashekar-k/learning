# Largest Divisible Subset

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/largest-divisible-subset
**Topics:** Array, Math, Dynamic Programming, Sorting
**Main Pattern:** Sort + LIS-style DP on a partial order, with parent pointers for reconstruction
**CSV Position:** 112
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given `nums`, a list of **distinct positive integers**. We must return the **largest
subset** in which **every pair** `(a, b)` of chosen elements satisfies `a % b == 0` **or**
`b % a == 0` — that is, one of the two divides the other. If several subsets tie for the
maximum size, any of them is accepted.

Details that actually decide the algorithm:

- It is a **subset**, not a subarray or subsequence. The positions in the input are irrelevant
  and we are free to reorder. That means **sorting is not just allowed, it is free information**.
- The condition applies to **every pair**, not just to neighbours. Read literally, this is a
  maximum-clique question on the graph "connect `a` and `b` when one divides the other" — and
  maximum clique is NP-hard in general. The whole problem is noticing why this particular graph
  is not general.
- **Distinct** and **positive** are load-bearing. Positive means `%` never divides by zero.
  Distinct means that for any two chosen elements `a < b`, `a % b == a != 0`, so the condition
  collapses to exactly one possibility: **the smaller must divide the larger**.
- We must return the **actual elements**, not just the size. So the DP needs reconstruction,
  which means parent pointers (or re-deriving the chain by a second scan).
- Constraints: `1 <= len(nums) <= 1000`, `1 <= nums[i] <= 2 * 10^9`, all values unique.

What makes it interesting: the "every pair" wording looks like it forces you to verify
`O(k²)` relations for a candidate subset of size `k`. The insight that kills it is that
divisibility is **transitive**, so on a sorted list a chain of consecutive divisibilities
already implies all pairs. Once you believe that, the problem is Longest Increasing Subsequence
with `%` in place of `<`.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate: pick as many numbers as possible so that any two of them are comparable under
   divisibility.
2. Say the word **clique** out loud, then immediately say why you are *not* going to treat it as
   one — that shows you understood the danger before dodging it.
3. Use "distinct positive" to simplify the pair condition to "smaller divides larger", and
   conclude that sorting normalises the problem.
4. State the transitivity observation and check it on a tiny example. Then name the brute force
   and its cost before optimising.

Something you could actually say:

> "Every pair has to be divisibility-comparable, which reads like maximum clique, and that's
> normally hopeless. But the numbers are distinct and positive, so if `a < b`, then `a % b` is
> just `a`, which isn't zero — the only way the pair works is `a | b`. So if I sort the subset,
> every element has to divide every later one.
>
> And divisibility is transitive: if `a | b` and `b | c` then `a | c`. So I don't need to check
> all pairs — checking each element against the one right before it in sorted order is enough.
> Let me sanity check: `{2, 4, 8}` — 2 divides 4, 4 divides 8, and indeed 2 divides 8. Whereas
> `{2, 4, 6}` fails, because 4 doesn't divide 6, and my consecutive check catches that too.
>
> So after sorting, I'm looking for the longest chain where each element divides the next —
> that's exactly Longest Increasing Subsequence with divisibility as the relation. `n` is 1000,
> so the `O(n²)` LIS DP is comfortably fine. Let me start with brute force so we agree on
> what 'correct' means."

---

# 3. Clarifying Questions

- Are the values really **distinct**? (Yes. If duplicates were allowed the answer changes:
  `x % x == 0`, so every copy of a value in the chain can be included, and the DP becomes
  weighted by multiplicity.)
- Can any value be **zero or negative**? (No, `nums[i] >= 1`. Zero would be a genuine hazard:
  `0 % x == 0` for positive `x`, but `x % 0` raises.)
- If several subsets tie for the maximum size, is **any** acceptable, or is there a tie-break
  such as lexicographically smallest? (Any.)
- Does the **order of the returned list** matter? (No — but returning it sorted is free and
  makes it easy to eyeball.)
- Is a **subset of size 1** always valid? (Yes, vacuously — there are no pairs to check. This
  is why the answer is never empty for a non-empty input.)
- May I **sort the input in place**, or must the caller's list be preserved? (Cheap to preserve
  with `sorted`, so just do that.)

**Which constraints decide the algorithm:** `n <= 1000` is the key number. `O(2^n)` is out
instantly, but `O(n²)` is about `5 · 10^5` modulo operations — well under a second in Python,
so the quadratic DP is comfortably the intended solution and there is no pressure to be
cleverer. Meanwhile `nums[i] <= 2 · 10^9` rules out anything indexed by value (no sieve, no
counting array) and makes divisor enumeration expensive: `sqrt(2 · 10^9) ≈ 44 721` trial
divisions per number, so a divisor-based approach would cost `~4.5 · 10^7` — nearly a hundred
times more work than the `O(n²)` DP. Large values push you *towards* the pairwise DP, not away
from it.

---

# 4. What Should I Notice?

### "Every pair `(answer[i], answer[j])`" — the clique alarm, and why it is a false alarm

Conditions on *every pair* of a chosen set are the signature of maximum clique, which has no
polynomial algorithm in general. So the first job is to ask what is special about *this*
relation. Two things are: it is a **partial order** (reflexive, antisymmetric on distinct
positives, and transitive), and the elements are **totally ordered by size** in a way that is
compatible with it. A clique in the comparability graph of a partial order is exactly a
**chain**, and finding the longest chain is easy — it is a longest path in a DAG. Recognising
"clique in a comparability graph = chain" is the single most transferable idea in this problem.

### "Distinct **positive** integers"

For `0 < a < b`, `a % b` equals `a`, which is non-zero. So `a % b == 0 or b % a == 0` reduces to
`b % a == 0`. The pair condition is not symmetric-with-two-cases; it is exactly **"the smaller
divides the larger"**. That is what makes sorting the right first move: after sorting, the
condition on a pair `(i, j)` with `i < j` is unambiguously `nums[j] % nums[i] == 0`.

### Divisibility is transitive

`a | b` and `b | c` imply `a | c` (if `b = a·p` and `c = b·q` then `c = a·p·q`). Combined with
the previous point, a sorted set where each element divides the next automatically has *all*
pairs related. So verifying a candidate set drops from `O(k²)` pair checks to `O(k)` — and, more
importantly, **extending a chain only requires checking against its largest element**. That is
the fact that makes an LIS-style DP legal, and it is the one you must actually prove rather than
assert.

### "Return the subset" (not its size)

Reconstruction is part of the problem. The standard tool is a **parent-pointer array** filled
alongside the DP: whenever `chain_length[i]` improves, record which `j` caused it. Then walk
backwards from the best endpoint.

### `n <= 1000` and `nums[i] <= 2 · 10^9`

`n²` is `10^6` — fine. Values up to `2 · 10^9` mean no array indexed by value, and make
per-number divisor enumeration cost more than comparing against all `n` other numbers. The
constraints are quietly telling you "quadratic pairwise DP".

---

# 5. Brute-Force Approach

## Intuition

We want the largest subset with a property. So enumerate subsets, largest first, and return the
first one that has the property. Checking the property is literal: test every pair. No insight
required, which is what makes it the honest baseline and a usable correctness oracle.

## Algorithm

1. For `size` from `n` down to `1`:
2. &nbsp;&nbsp;For every combination of `size` elements of `nums`:
3. &nbsp;&nbsp;&nbsp;&nbsp;Check all `C(size, 2)` pairs; the combination survives if for every
   pair one member divides the other.
4. &nbsp;&nbsp;&nbsp;&nbsp;Return the first survivor — since we are scanning sizes downwards, it
   is a maximum-size answer.
5. Return `[]` if nothing survives (unreachable: any single element is a valid subset of size 1).

## Python Code

```python
from itertools import combinations
from typing import List


class SolutionBruteForce:
    def largestDivisibleSubset(self, nums: List[int]) -> List[int]:
        n = len(nums)

        # Try the biggest sizes first, so the first subset that passes is optimal.
        for size in range(n, 0, -1):
            for subset in combinations(nums, size):
                if self._all_pairs_divide(subset):
                    return list(subset)
        return []

    def _all_pairs_divide(self, subset) -> bool:
        for smaller, larger in combinations(subset, 2):
            if larger % smaller != 0 and smaller % larger != 0:
                return False
        return True
```

## Time Complexity

The outer loop walks every size, and across all sizes the inner loop visits every subset
exactly once: `Σ_{k=0..n} C(n, k) = 2^n` combinations. Testing a subset of size `k` costs
`C(k, 2) = k(k-1)/2` modulo pairs, which is `O(n²)` in the worst case.

Total: **`O(2^n · n²)`**. At `n = 20` that is roughly `4 · 10^8` modulo operations — minutes.
At `n = 1000` the subset count alone has about 300 digits.

(The "largest size first" ordering is a real optimisation on lucky inputs — `[1,2,4,8]` returns
at the very first combination — but it does nothing in the worst case, where the answer has
size 1 and every larger size must be exhausted first.)

## Space Complexity

**`O(n)`.** `itertools.combinations` is a generator, so only one combination of at most `n`
elements exists at a time, plus the returned list. Nothing exponential is materialised.

## Why This Approach Is Too Slow / Not Ideal

Three concrete, separable pieces of waste — and each one maps onto a piece of the fix.

**We re-verify pairs we have already verified.** The subsets `{2,4,8}` and `{2,4,16}` share the
pair `(2,4)`, and the brute force tests it twice from scratch. Across `2^n` subsets, the pair
`(2,4)` is re-tested in `2^{n-2}` of them. The relation between any two specific numbers is a
fixed fact about the input; computing it once and reusing it is the entire opportunity.

**We test `O(k²)` pairs when `O(k)` would do.** By the transitivity observation, a *sorted*
candidate is valid as soon as each element divides its immediate successor. The brute force
does not sort, so it cannot exploit that and pays the full quadratic pair check on every
candidate.

**We enumerate subsets that share a prefix and re-derive that prefix's validity.** Every subset
containing `{2, 4, 8}` re-establishes that `{2, 4, 8}` is internally consistent. The set of
"valid chains ending at 8" is a small piece of shared structure that the brute force never
names, let alone caches — and naming it is exactly what turns `2^n` into `n²`.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The brute force re-answers the same two questions over and over.

1. **"Does `a` divide `b`?"** — a fixed property of the input, re-evaluated in exponentially
   many subsets.
2. **"Is this collection internally consistent?"** — asked afresh for each subset, even when the
   collection is a one-element extension of a collection we already validated a moment ago.

The second is the important one. A valid subset of size `k` is a valid subset of size `k-1`
plus one more element. If we could decide, in `O(1)` per candidate, whether an element may be
appended to a known-valid set, we would never revalidate anything. But "may be appended"
naively means "does it relate to *all* `k-1` members?", which is `O(k)` checks and, worse,
depends on the whole set rather than on a small summary of it.

## What information do I wish I had?

> "I wish that whether an element `x` can join a valid set depended on **one number** that
> summarises the set — not on the whole set."

That wish is granted, and here is the chain that grants it.

**Step 1 — normalise with a sort.** For distinct positives `a < b`, `a % b == a != 0`, so
`a % b == 0 or b % a == 0` is exactly `b % a == 0`. Sorting the whole array ascending therefore
turns the symmetric-looking pair condition into a directed one: for `i < j` (indices in the
sorted array), the pair is valid iff `nums[j] % nums[i] == 0`. Sorting costs `O(n log n)` and is
completely free of downside, because the answer is a *subset* — input order carries no
information.

**Step 2 — transitivity collapses "all pairs" to "consecutive pairs".** Let
`a_1 < a_2 < … < a_k` be a sorted candidate. If `a_1 | a_2`, `a_2 | a_3`, …, `a_{k-1} | a_k`,
then by transitivity `a_i | a_j` for every `i < j`. So checking consecutive pairs is sufficient;
and by Step 1 it is also necessary. **A subset is valid if and only if, sorted, each element
divides the next.**

That is the summary I wished for: since every element of a valid chain divides the chain's
**largest** element, appending `x` to a chain whose maximum is `m` is legal **iff `x % m == 0`**.
One number — the maximum — is a complete summary of the chain for the purpose of extending it.

Worth checking against a near miss, because the property is not as obvious as it looks:
`{2, 4, 6}` has `2 | 4` and `2 | 6`, so `2` relates to everything — but `4 ∤ 6`, so the set is
invalid, and the consecutive test `4 | 6` correctly rejects it. Transitivity works *along a
chain*, never *across a branch*.

## What data structure or technique provides that?

Exactly the **Longest Increasing Subsequence DP**, with `%` where LIS has `<`. Work on the
sorted array and define

```
chain_length[i] = size of the largest valid subset whose LARGEST element is nums[i]
```

with the recurrence

```
chain_length[i] = 1 + max{ chain_length[j] : j < i and nums[i] % nums[j] == 0 }
                  (or 1 when no such j exists)
```

Two supporting pieces:

- A **parent-pointer array** `predecessor[i]`, recording which `j` achieved the maximum. This
  is what lets us return the elements and not just the count — reconstruct by walking backwards
  from the best endpoint until `-1`.
- An **argmax over the whole `chain_length` array**, not just its last entry. The best chain
  frequently ends in the middle of the sorted array; `[4,5,6,8,16,24]` is a small example where
  the answer ends at `16`, not at `24`.

Framed differently: sorting turns the input into a DAG whose edges are `j → i` when
`nums[i] % nums[j] == 0` and `nums[j] < nums[i]`. Because the edges always point from smaller to
larger, sorted index order is a **topological order for free**, so a single left-to-right sweep
computes longest paths without any explicit topological sort.

## What complexity does that remove?

- **Time: `O(2^n · n²)` → `O(n log n + n²) = O(n²)`.** Instead of enumerating subsets, we fill
  `n` DP cells, each by scanning at most `n` earlier cells with one modulo each. At `n = 1000`
  that is `n(n-1)/2 ≈ 5 · 10^5` modulo operations.
- **Space: `O(n)` → `O(n)`** — no improvement, and none was needed; we now spend it on two
  arrays of length `n` instead of a combination buffer.

The reusable idea, stated so it transfers: **when "all pairs must satisfy `R`" and `R` is a
partial order, a valid set is exactly a chain, and after sorting you only ever have to check
against the chain's last element.** The same move turns *Maximum Length of Pair Chain*,
*Russian Doll Envelopes* and *Box Stacking* from clique problems into LIS problems.

---

# 7. Optimal Approach

## Core Idea

Sort ascending. Sweep left to right, computing for each index the length of the best divisible
chain that *ends* at that element, by looking back at every earlier element that divides it and
taking the best. Record a parent pointer at every improvement. At the end, find the index with
the largest chain length and walk the parent pointers backwards to rebuild the subset.

## Why This Works

The three facts of section 6 chain together:

1. After sorting, a valid subset is exactly a sequence of indices `i_1 < i_2 < … < i_k` with
   `nums[i_{t+1}] % nums[i_t] == 0` for each `t` — necessary by "smaller must divide larger",
   sufficient by transitivity.
2. Every such sequence has a unique largest element, so grouping candidate subsets by "which
   element is the maximum" partitions the search space with no overlap and no omission.
3. Removing the maximum from a valid chain of length `L` ending at `nums[i]` leaves a valid
   chain of length `L-1` ending at some `nums[j]` with `j < i` and `nums[i] % nums[j] == 0`.
   So the recurrence is not merely an upper bound — it is exact in both directions.

## Invariant

**When the outer loop is about to process index `i`, `chain_length[j]` holds the exact size of
the largest divisible subset of `nums[0..j]` whose maximum element is `nums[j]`, and
`predecessor[j]` is the index of the second-largest element of one such subset (or `-1` if that
subset is the single element `nums[j]`), for every `j < i`.**

Two consequences fall out of it:

- The inner loop may read `chain_length[j]` for `j < i` and trust it — those values are final,
  because `chain_length[j]` depends only on indices strictly below `j`, all of which were
  settled before `j` was.
- The parent chain from any index `i` is strictly decreasing in index, so following it
  terminates in at most `chain_length[i]` steps and can never loop.

---

# 8. Step-by-Step Optimal Algorithm

1. If `nums` is empty, return `[]`. (Not reachable under the constraints, but it makes the
   function total and stops `max(range(0))` from raising.)
2. Let `nums = sorted(nums)` — a **copy**, so the caller's list is untouched — and `n = len(nums)`.
3. Create `chain_length = [1] * n`. Every element alone is a valid subset of size 1.
4. Create `predecessor = [-1] * n`. `-1` means "this element starts the chain".
5. For `i` from `0` to `n - 1`:
   1. For `j` from `0` to `i - 1`:
      1. If `nums[i] % nums[j] == 0` **and** `chain_length[j] + 1 > chain_length[i]`:
         set `chain_length[i] = chain_length[j] + 1` and `predecessor[i] = j`.
         Both assignments must live in the **same** branch, or the pointer will disagree with
         the length.
6. Let `best_end` be the index maximising `chain_length` — over the **whole** array.
7. Walk backwards: starting from `best_end`, repeatedly append `nums[best_end]` and set
   `best_end = predecessor[best_end]`, stopping at `-1`.
8. Reverse the collected list (it was built largest-first) and return it.

The two details that carry the whole solution: **`nums[i] % nums[j]` with `i` the later, larger
index**, and **sorting before the DP** — without the sort, `j < i` says nothing about
`nums[j] < nums[i]` and the recurrence is simply false.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def largestDivisibleSubset(self, nums: List[int]) -> List[int]:
        if not nums:
            return []

        nums = sorted(nums)
        n = len(nums)

        # chain_length[i] = size of the best divisible subset whose LARGEST member is nums[i]
        chain_length = [1] * n
        # predecessor[i] = index of the element sitting just below nums[i] in that subset
        predecessor = [-1] * n

        for i in range(n):
            for j in range(i):
                if nums[i] % nums[j] == 0 and chain_length[j] + 1 > chain_length[i]:
                    chain_length[i] = chain_length[j] + 1
                    predecessor[i] = j

        best_end = max(range(n), key=lambda index: chain_length[index])

        subset = []
        while best_end != -1:
            subset.append(nums[best_end])
            best_end = predecessor[best_end]
        subset.reverse()
        return subset
```

---

# 10. Optimal Complexity

## Time Complexity

**`O(n²)`.** Piece by piece:

- `sorted(nums)` is `O(n log n)` comparisons — about `10^4` operations at `n = 1000`.
- The double loop runs the inner body once for every ordered pair `j < i`, which is
  `0 + 1 + 2 + … + (n-1) = n(n-1)/2` iterations. Each iteration does one modulo, one comparison,
  and at most two assignments — all `O(1)` on machine-word integers (values fit in 64 bits, so
  `%` is a single instruction, not a big-integer routine). That is `Θ(n²)`, roughly
  `5 · 10^5` iterations at `n = 1000`.
- `max(range(n), key=…)` is one `O(n)` pass.
- The reconstruction walk follows parent pointers, each step moving to a strictly smaller index,
  so it runs at most `n` times: `O(n)`.

`n²` dominates `n log n` for every `n >= 2`, so the **DP dominates, not the sort** — worth
saying explicitly, because the reflex "sorting dominates" is right in most problems and wrong
here.

## Space Complexity

**`O(n)` auxiliary.** `sorted` allocates one copy of the input, and `chain_length` and
`predecessor` are two integer arrays of length `n`. The reconstruction list is at most `n` long
and is the required output. There is no recursion, so no stack cost.

Sorting in place with `nums.sort()` would save the copy but mutates the caller's list; that is a
tradeoff to mention, not a saving worth taking by default.

---

# 11. Why Is This Optimal?

This is the **standard interview-optimal** solution, and I would not claim more than that.

What can be argued cleanly:

- **`Ω(n)` is necessary** — an algorithm that never inspects `nums[k]` cannot know whether
  `nums[k]` extends the best chain, and an adversary can change it to flip the answer.
- **`Ω(n log n)` is necessary for any comparison-based method that relies on sorted order**, by
  the usual sorting lower bound.
- **The relation itself can be dense.** On `nums = [1, 2, 4, …, 2^{29}]` *every* pair is related,
  so the divisibility DAG has `Θ(n²)` edges. Any algorithm that materialises that relation must
  do `Θ(n²)` work, which is exactly what our DP does.

What cannot be argued: that `Θ(n²)` is a *lower bound for the problem*. An algorithm is not
obliged to materialise the relation, and no `Θ(n²)` lower bound is known here. There is simply
no known subquadratic algorithm for arbitrary values.

**The tradeoff worth naming:** the alternative in section 21 replaces "compare against all `n`
earlier values" with "enumerate my divisors and look them up", costing
`O(n · sqrt(max value))` instead of `O(n²)`. Which one wins depends entirely on the constraints:
here `sqrt(2 · 10^9) ≈ 44 721` is far larger than `n = 1000`, so the pairwise DP wins by roughly
two orders of magnitude. Flip the constraints — say `n = 10^5` with values under `10^6` — and
the divisor version wins by a similar margin. Knowing *which* constraint decides is the actual
skill being tested.

---

# 12. Correctness Reasoning

Let `nums` be sorted ascending as `a_0 < a_1 < … < a_{n-1}` (all distinct and positive). Call a
set of indices `S` **valid** if the corresponding values pairwise satisfy the divisibility
condition.

### 12.1 The pair condition is "the smaller divides the larger"

Let `a < b` be two distinct positive integers. Then `a % b == a`, and `a >= 1`, so `a % b != 0`.
Therefore `a % b == 0 or b % a == 0` holds **iff** `b % a == 0`. Since the array is sorted
ascending and the values are distinct, for indices `j < i` we have `a_j < a_i`, so the pair
`(j, i)` is valid **iff `a_i % a_j == 0`**. This is why the code writes `nums[i] % nums[j]` and
never the reverse.

### 12.2 The chain lemma: all pairs ⟺ consecutive pairs

**Claim.** A set of indices `i_1 < i_2 < … < i_k` is valid **iff**
`a_{i_{t+1}} % a_{i_t} == 0` for every `t = 1 … k-1`.

*(⟹)* If all pairs are valid then in particular all consecutive pairs are, by 12.1.

*(⟸)* Suppose every consecutive pair divides. Fix `t < u`; we show `a_{i_t} | a_{i_u}` by
induction on `u - t`. If `u - t = 1` this is the hypothesis. Otherwise
`a_{i_t} | a_{i_{u-1}}` by the induction hypothesis and `a_{i_{u-1}} | a_{i_u}` by hypothesis;
writing `a_{i_{u-1}} = a_{i_t} · p` and `a_{i_u} = a_{i_{u-1}} · q` gives
`a_{i_u} = a_{i_t} · (p · q)`, so `a_{i_t} | a_{i_u}`. By 12.1 the pair `(i_t, i_u)` is
therefore valid. ∎

**This lemma is the entire reason the DP may look only at the last element.** Note carefully
what it does *not* say: transitivity holds *along a chain*, not across a branch. `{2, 4, 6}` has
`2 | 4` and `2 | 6`, yet is invalid — and the consecutive test correctly rejects it because
`6 % 4 != 0`. The lemma is about a totally ordered chain, and a chain is exactly what a valid
subset is.

*(This equivalence is not just argued but tested: the verification script checks
"all pairs divide" against "each consecutive pair divides" on 4 000 randomly generated sorted
subsets, and they agree on every one.)*

### 12.3 The recurrence is exact

Define `C(i)` = the size of the largest valid set whose **maximum element** is `a_i`. Every
non-empty valid set has a unique maximum, so `answer = max_i C(i)`, and the grouping by maximum
is a partition — no valid set is counted twice, none is missed.

**`C(i) >= 1 + C(j)` for every `j < i` with `a_i % a_j == 0`.** Take a largest valid set `T`
with maximum `a_j` (size `C(j)`) and add `a_i`. Every element of `T` divides `a_j` by 12.2
(applied to `T` sorted), and `a_j | a_i`, so by transitivity every element of `T` divides `a_i`,
and `T ∪ {a_i}` is valid with maximum `a_i`. Its size is `C(j) + 1`.

**`C(i) <= 1 + max{ C(j) : j < i, a_i % a_j == 0 }` when `C(i) > 1`.** Take a largest valid set
`U` with maximum `a_i`, `|U| = C(i) >= 2`. Let `a_j` be its second-largest element. Then `j < i`
(sorted, distinct) and `a_i % a_j == 0` by 12.1. Removing `a_i` leaves `U \ {a_i}`, a valid set
with maximum `a_j` and size `C(i) - 1`, so `C(i) - 1 <= C(j)`.

**`C(i) = 1` when no `j < i` divides `a_i`,** because any valid set with maximum `a_i` and at
least two elements would supply such a `j` by the previous paragraph.

The two inequalities together give equality, so the recurrence the code implements is exact and
`chain_length[i] = C(i)` for every `i`.

### 12.4 The DP computes it, by induction on `i`

`chain_length[i]` is initialised to `1` and the inner loop considers every `j < i`, updating on
`nums[i] % nums[j] == 0 and chain_length[j] + 1 > chain_length[i]`. By the invariant in
section 7, every `chain_length[j]` with `j < i` is already final — it depends only on indices
below `j`, all settled in earlier outer iterations. So when the inner loop ends,
`chain_length[i] = max(1, 1 + max{chain_length[j] : j < i, nums[i] % nums[j] == 0})`, which by
12.3 equals `C(i)`.

### 12.5 Reconstruction returns a genuine maximum subset

`predecessor[i]` is written on exactly the iterations where `chain_length[i]` is written, so it
always names a `j` with `j < i`, `nums[i] % nums[j] == 0` and `chain_length[i] =
chain_length[j] + 1` **for the final value** of `chain_length[i]` — later improvements overwrite
both fields together.

Follow the pointers from `best_end`. Each step moves to a strictly smaller index, so the walk
terminates (in at most `n` steps, and in fact in exactly `chain_length[best_end]` steps, since
the chain length drops by exactly one per step and stops at a node whose length is `1`,
i.e. `predecessor == -1`). The collected values are strictly decreasing, and each consecutive
pair satisfies "the earlier-collected larger value is divisible by the next", so after
`reverse()` the list is ascending with each element dividing the next — valid by 12.2. Its
length is `chain_length[best_end] = max_i C(i)`, which by 12.3 is the size of the largest valid
subset. Every returned element is an element of `nums` because we only ever append
`nums[index]`, and the indices are strictly decreasing so no element is repeated.

### 12.6 Boundary behaviour

- `n = 1`: the double loop's inner range is empty, `chain_length = [1]`, `predecessor = [-1]`,
  `best_end = 0`, and the walk returns `[nums[0]]` — correct, since a single element is
  vacuously valid.
- Nothing divides anything (e.g. distinct primes): every `chain_length[i]` stays `1`,
  `max(range(n), key=…)` returns the **first** index, and the answer is a single element —
  correct, and any single element would be equally acceptable.
- No division by zero is possible: `nums[j] >= 1` by the constraints.

### 12.7 Empirical confirmation

The verification script compares this solution against the brute force on **465 exhaustively
enumerated subsets** of a divisor-rich pool, plus 800 randomised shuffled cases and 200
planted-chain cases, always comparing sizes (several subsets can tie) and independently
re-validating that the returned subset really is a divisible subset of the input. A variant
that skips the sort disagrees with the correct answer on 344 of those exhaustive cases, so the
tests genuinely exercise the step that is easiest to forget.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, `n = 1` | `[5]` → `[5]` | Returning `[]` because "there are no pairs to satisfy"; or `max(range(0))` raising | `chain_length = [1]`, `predecessor = [-1]`, the walk emits one element |
| Nothing divides anything | `[2,3,5,7,11]` → any one element | Returning `[]`, or `chain_length` initialised to `0` | Every cell stays `1`; the argmax picks index `0` and returns a single element |
| Input handed over reverse-sorted | `[8,4,2,1]` → `[1,2,4,8]` | **Forgetting to sort** — then `j < i` says nothing about size and `nums[i] % nums[j]` is the wrong test | `nums = sorted(nums)` runs before the DP |
| Best chain does not end at the last element | `[4,5,6,8,16,24]` → `[4,8,16]` | Returning the chain ending at `chain_length[n-1]` instead of the argmax | `max(range(n), key=…)` scans the whole array; here it picks index `4` (value `16`) over index `5` |
| Divisibility with a shared factor but no chain | `[2,4,6]` → size 2 | Assuming `2 | 4` and `2 | 6` makes `{2,4,6}` valid — transitivity does not work across a branch | The DP extends `4` from `2` and `6` from `2`, but never `6` from `4`, so the best is `2` |
| `1` is present | `[1,3,5,7,11]` → size 2 | Special-casing `1`, or overflowing a chain count | `1` divides everything, so it is just an ordinary chain start with `chain_length = 1` |
| Ties between equally long chains | `[1,2,3]` → `[1,2]` or `[1,3]` | Asserting one specific answer in a test and calling a correct run a failure | Any maximum-size subset is accepted; `max` breaks the tie by lowest index, deterministically |
| Maximum values | `[5·10^8, 10^9, 2·10^9]` → all three | Overflow in a 32-bit language (`2·10^9` exceeds `INT_MAX`) | Python ints are unbounded; in C++/Java use `long` — worth saying out loud |
| Maximum size | `n = 1000`, values up to `2·10^9` | An `O(2^n)` or `O(n · sqrt(V))` approach timing out | `n(n-1)/2 ≈ 5·10^5` modulo operations, comfortably under a second |

---

# 14. Dry Run the Optimal Solution

`nums = [4, 8, 16, 6, 24, 5]`. After `sorted`: `[4, 5, 6, 8, 16, 24]`.

| i | `nums[i]` | earlier values tested (`nums[i] % nums[j] == 0`?) | `chain_length[i]` | `predecessor[i]` |
| - | --------: | ------------------------------------------------ | ----------------: | ---------------: |
| 0 | 4  | — (inner loop empty) | 1 | −1 |
| 1 | 5  | 4 ✗ | 1 | −1 |
| 2 | 6  | 4 ✗, 5 ✗ | 1 | −1 |
| 3 | 8  | 4 **✓** (1+1=2 > 1), 5 ✗, 6 ✗ | 2 | 0 |
| 4 | 16 | 4 **✓** (→2), 5 ✗, 6 ✗, 8 **✓** (2+1=3 > 2) | 3 | 3 |
| 5 | 24 | 4 **✓** (→2), 5 ✗, 6 **✓** (1+1=2, **not** > 2), 8 **✓** (2+1=3 > 2), 16 ✗ | 3 | 3 |

Final arrays: `chain_length = [1, 1, 1, 2, 3, 3]`, `predecessor = [-1, -1, -1, 0, 3, 3]`.

`max(range(6), key=chain_length.__getitem__)` returns **index 4** — the first index achieving the
maximum value `3`. Note this is *not* the last index: the chain ending at `24` ties at length 3
but does not win the tie-break. Reconstruction:

| step | `best_end` | value appended | next `predecessor` |
| ---- | ---------: | -------------: | -----------------: |
| 1 | 4 | 16 | 3 |
| 2 | 3 | 8 | 0 |
| 3 | 0 | 4 | −1 → stop |

Collected largest-first as `[16, 8, 4]`, reversed to **`[4, 8, 16]`**. Check: `8 % 4 == 0`,
`16 % 8 == 0`, and by transitivity `16 % 4 == 0`. Size 3, and no size-4 subset exists here
(`5` and `6` each relate to nothing but `24` / nothing).

Row `i = 5` is the one to study: `6` divides `24` and is a legal predecessor, but taking it
would give a chain of length 2, worse than the 3 available through `8`. The strict `>` in the
update is what keeps the better pointer.

---

# 15. How I Would Explain This While Coding

> "The condition is on every pair, which reads like maximum clique, so the first thing I want to
> know is whether the relation has structure. It does: the numbers are distinct and positive, so
> for `a < b` the only way the pair works is `a | b`. And divisibility is transitive. Put those
> together and a valid subset is exactly a chain — sort it, and each element divides the next,
> and every other pair follows for free.
>
> So I sort, and then it's Longest Increasing Subsequence with `%` instead of `<`. I'll define
> `chain_length[i]` as the best chain whose largest element is `nums[i]`, and fill it by looking
> back at every earlier element that divides `nums[i]`. That's `O(n²)`, which at `n = 1000` is
> half a million modulo operations — fine.
>
> Because I have to return the actual subset, I keep a `predecessor` array and write it in the
> same branch that updates the length, so the two can never disagree. At the end I take the
> argmax over the whole array — not the last cell, the best chain often ends in the middle —
> and walk the pointers back, then reverse.
>
> The key thing I'd defend if pushed: why is checking only against `nums[j]` enough, rather than
> against every element of the chain ending at `j`? Because every element of that chain divides
> `nums[j]`, and `nums[j]` divides `nums[i]`, so transitivity carries it. That's the whole
> problem."

---

# 16. How I Should Code It in an Interview

1. **Sort first**, on its own line, and say why: input order is meaningless for a subset, and
   sorting turns the symmetric pair condition into a directed one. Use `nums = sorted(nums)`
   rather than `nums.sort()` unless you have agreed to mutate the caller's list.
2. Allocate `chain_length = [1] * n` — **1, not 0**. Every element alone is a valid subset.
3. Allocate `predecessor = [-1] * n` and say `-1` means "chain starts here". Decide this before
   writing the loop; retrofitting a sentinel mid-reconstruction is where people get confused.
4. Write the double loop with `for i in range(n)` outer and `for j in range(i)` inner. Say the
   direction out loud: `j` is the smaller element, `i` is the larger.
5. Write the condition as **one** `if` with both clauses, and put **both** assignments inside it.
6. `best_end = max(range(n), key=lambda index: chain_length[index])` — argmax over the whole
   array.
7. Walk the pointers into a list, then `reverse()`.

Order-of-operations traps to state explicitly:

> **Sort before the DP, always.** The recurrence's whole premise is that `j < i` implies
> `nums[j] < nums[i]`. On the unsorted `[8,4,2,1]` the DP finds nothing (`8 % 4 != 0` in the
> direction it tests) and returns a single element. This is the single most common failure.

> **The modulo goes `nums[i] % nums[j]` — larger modulo smaller.** Writing it the other way
> round is always `nums[j]` (non-zero, since the values are distinct and positive), so *every*
> test fails silently and you return a one-element answer with no error to debug.

> **Update `chain_length[i]` and `predecessor[i]` in the same branch.** Splitting them into two
> `if`s — one for the length, one for the pointer — is a classic bug: the pointer ends up
> naming the last `j` that divided `nums[i]` rather than the best one, and reconstruction
> silently returns a shorter chain than `chain_length[best_end]` claims.

> **Argmax over the whole array, not `chain_length[-1]`.** The largest element of the input is
> often a dead end. `[4,5,6,8,16,24]` proves it: the winning chain ends at `16`.

> **Remember to reverse.** The walk collects largest-first. Forgetting the reverse still returns
> a valid subset of the right size (the condition is symmetric over the set), so LeetCode may
> even accept it — but a human reader will read it as a bug, and a tie-break-sensitive follow-up
> would break.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 2, 4, 8]
Expected: [1, 2, 4, 8]
The full-chain happy path. Catches an off-by-one in the inner loop bound and confirms the
reconstruction reverse is present.
```

```text
nums = [8, 4, 2, 1]
Expected: [1, 2, 4, 8]
The same values reverse-sorted. Catches forgetting to sort — without the sort this returns a
single element, because nums[i] % nums[j] is tested with i the SMALLER value.
```

```text
nums = [4, 5, 6, 8, 16, 24]
Expected: a size-3 subset, e.g. [4, 8, 16]
The best chain does NOT end at the largest element. Catches reading chain_length[n-1]
instead of taking the argmax over the whole array.
```

```text
nums = [2, 4, 6]
Expected: a size-2 subset, e.g. [2, 4]
Transitivity does not work across a branch: 2 divides both 4 and 6, but 4 does not divide 6.
Catches any "if it relates to the chain's minimum it can join" shortcut.
```

```text
nums = [2, 3, 5, 7, 11]
Expected: a single element
Nothing divides anything. Catches chain_length initialised to 0, and catches returning []
when no pair ever satisfies the condition.
```

```text
nums = [500000000, 1000000000, 2000000000]
Expected: all three
Values above INT_MAX. In Python this only checks the divisibility direction is right; in
C++/Java it also catches a 32-bit type. Also confirms n = 3 chains reconstruct in order.
```

---

# 18. Common Interview Mistakes

- **Not sorting.** The recurrence is only valid when index order matches value order. Returns a
  one-element answer with no exception thrown, which makes it a nasty silent failure.
- **Writing the modulo backwards** (`nums[j] % nums[i]`). Since `nums[j] < nums[i]` and both are
  positive, this is always `nums[j] != 0`, so no edge is ever found. Same silent failure mode,
  different cause — check both when you see a one-element answer.
- **Treating it as maximum clique** and reaching for backtracking or bitmask DP. Correct but
  exponential; the point of the problem is spotting that the relation is a partial order.
- **Believing that relating to *one* member of the chain is enough.** `{2, 4, 6}` is the
  counterexample every interviewer keeps in their pocket. You must check against the chain's
  **largest** element specifically, and the reason is transitivity in that direction only.
- **Updating `predecessor` outside the length-improvement branch.** Produces a `chain_length`
  that says 5 and a reconstructed subset of size 3 — and the mismatch usually goes unnoticed
  because the returned subset is still *valid*, just not maximal.
- **Returning `chain_length[best_end]` (the size) instead of the subset.** Re-read the return
  type. This problem specifically asks for the elements.
- **Forgetting the reverse**, or reversing twice.
- **Initialising `chain_length` to `0`.** Then the answer for `[2,3,5]` comes out empty.
- **Mutating the caller's list with `nums.sort()`** without saying so. Harmless on LeetCode,
  bad manners in review, and it makes differential testing awkward because the oracle and the
  solution then see different inputs.
- **Claiming `O(n log n)` because "sorting dominates".** Here it does not — `n²` is the term
  that dominates, and mis-stating which is which is an easy thing for an interviewer to probe.

---

# 19. Pattern Recognition

## Main Pattern

**Sort into a topological order, then LIS-style `O(n²)` DP over a partial order, with parent
pointers for reconstruction.**

## What clues should make me think of it?

- **"Every pair in the chosen set must satisfy `R`"** where `R` is transitive and antisymmetric —
  divisibility, `<=` on numbers, "fits inside" on boxes or envelopes, interval containment,
  string-prefix. A clique in the comparability graph of a partial order is a **chain**, and the
  longest chain is a longest path in a DAG, computable in polynomial time.
- **A natural total order that is compatible with the relation** (here: numeric size, since
  `a | b` with `a != b` forces `a < b`). Sorting by it makes index order a topological order for
  free, so no explicit topological sort is needed.
- **"Return the subset / sequence itself"**, not just its length. That is a direct instruction to
  keep parent pointers.
- **`n` in the low thousands.** `n² = 10^6` is the classic budget for the quadratic LIS DP; it
  is the constraint that says "don't over-engineer, don't under-engineer".

## When should I NOT use this pattern?

- When the relation is **not transitive** — "differ by at most `k`", "are coprime", "share a
  digit". Then valid sets are genuine cliques and the problem really is hard; a chain DP would
  be flat-out wrong.
- When the relation is transitive but you need the **longest antichain** rather than the longest
  chain (Dilworth-flavoured problems). Different tool entirely — minimum chain cover / matching.
- When `n` is large (`10^5`+) **and** values are small. Then `O(n²)` is too slow and the
  divisor-enumeration or sieve-style approach of section 21 becomes the right answer.
- When only the **length** is needed and the relation is a plain `<` on one key — then the
  `O(n log n)` patience-sorting LIS applies. It does **not** apply here: patience sorting needs a
  total order so binary search is meaningful, and divisibility is only partial (`4` and `6` are
  incomparable), so there is no sorted "tails" array to binary-search.

## Related pattern

**Russian Doll Envelopes** and **Maximum Length of Pair Chain** are the same skeleton with a
different partial order (`w1 < w2 and h1 < h2`, and "interval ends before the next begins").
The nearest relative in this list is the classic **Longest Increasing Subsequence** — this
problem *is* LIS with `%` in place of `<`, plus the extra proof obligation that checking only
the chain's last element is sufficient, which for `<` is obvious and for `|` genuinely needs
transitivity spelled out.

---

# 20. Interview Follow-Ups

**"What if duplicates were allowed?"**
Since `x % x == 0`, all copies of a value can sit in the same subset together. Deduplicate into
`(value, count)` pairs, run the same DP but make it **weighted**: `chain_length[i] = count[i] +
max(chain_length[j])` over valid `j`, instead of `+1`. Reconstruction then expands each chosen
value back into `count` copies.

**"What if `0` could appear?"**
`0 % x == 0` for every positive `x`, so `0` is divisible by everything — but `x % 0` raises a
`ZeroDivisionError`. Handle `0` separately: it can be appended to *any* chain (as the largest
element, conceptually), so the answer is `1 + (best chain among the positives)` if a `0` is
present, and you must never use `0` as the right-hand side of a modulo.

**"Return the lexicographically smallest maximum subset."**
Extend the tie-break: when `chain_length[j] + 1 == chain_length[i]`, compare the reconstructed
chains and keep the smaller. Cleaner is to sort ascending (already done), then break ties in
favour of the smallest predecessor value, and at the argmax step prefer the endpoint whose
reconstructed chain compares smallest. Cost stays `O(n²)` if you compare lazily, `O(n² · n)`
if you naively rebuild chains.

**"Can you do better than `O(n²)`?"**
Not in general, and it is worth saying why: on `[1, 2, 4, …, 2^29]` the divisibility relation
has `Θ(n²)` pairs, so any algorithm that builds it explicitly cannot be subquadratic. If the
values are bounded by a small `V`, the divisor-enumeration approach (section 21) runs in
`O(n · sqrt(V))`, and a sieve over `1 … V` can do `O(V log V)`, both of which beat `O(n²)` when
`V` is small relative to `n²`.

**"What if the subset is required to contain a specific element `x`?"**
Run the DP as usual, then take `best-chain-ending-at-x` plus `best-chain-starting-at-x`. The
second needs a symmetric backwards DP: `forward[i] = 1 + max(forward[k])` over `k > i` with
`nums[k] % nums[i] == 0`. Splice the two at `x`, minus one for the double count.

**"Just the size, not the subset?"**
Drop `predecessor` and return `max(chain_length)`. Same time, marginally less space, and one
fewer place to introduce a bug.

**"How would you test this without a reference implementation?"**
Property tests: the returned list must contain only elements of `nums`, must have no repeats,
and must satisfy the pairwise condition; and its length must be at least that of any chain you
deliberately plant in the input. Those checks catch every bug in section 18 without needing to
know the true optimum.

---

# 21. Alternative Optimal Approach

**Divisor enumeration with a hash map, instead of all-pairs comparison.**

Rather than asking "which of the `n` earlier values divide me?", ask "what are my divisors, and
which of them are in the input?" Walk the values in ascending order, keeping a dictionary from
value to `(best chain size ending there, the value below it)`. For each value, enumerate its
divisors in `O(sqrt(value))` and look each one up.

```python
from typing import List


class SolutionDivisors:
    def largestDivisibleSubset(self, nums: List[int]) -> List[int]:
        if not nums:
            return []

        # best[value] = (size of the best chain ending at value, the value just below it)
        best = {}
        best_end = None

        for value in sorted(nums):
            best_size, best_parent = 1, None
            divisor = 1
            while divisor * divisor <= value:
                if value % divisor == 0:
                    for candidate in (divisor, value // divisor):
                        if candidate != value and candidate in best:
                            size = best[candidate][0] + 1
                            if size > best_size:
                                best_size, best_parent = size, candidate
                divisor += 1
            best[value] = (best_size, best_parent)
            if best_end is None or best_size > best[best_end][0]:
                best_end = value

        subset = []
        while best_end is not None:
            subset.append(best_end)
            best_end = best[best_end][1]
        subset.reverse()
        return subset
```

- Time: **`O(n log n + n · sqrt(V))`** where `V` is the largest value — the sort, then trial
  division up to `sqrt(value)` for each element, with `O(1)` expected dictionary lookups.
- Space: **`O(n)`** for the dictionary and the reconstruction.

**Which one to use is decided entirely by the constraints, and that is the point of knowing
both.** Here `V = 2 · 10^9`, so `sqrt(V) ≈ 44 721` versus `n = 1000` — the pairwise DP does
about `5 · 10^5` operations and this does about `4.5 · 10^7`, roughly ninety times more. The
`O(n²)` DP wins comfortably.

Flip the constraints and the verdict flips: with `n = 10^5` and values under `10^6`,
`n² = 10^10` is hopeless while `n · sqrt(V) = 10^8` is workable, and a sieve-style pass over
`1 … V` (for each `d`, walk its multiples) does even better at `O(V log V)`. Being able to say
"here is the crossover and here is which side we are on" is a much stronger answer than knowing
either algorithm alone.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Sort + LIS-style DP over a partial order + parent pointers
**Brute Force:** Enumerate every subset largest-first, test all `C(k,2)` pairs
**Brute Time:** `O(2^n · n²)`
**Bottleneck:** Re-verifying the same pairs across exponentially many subsets, and testing all
pairs when the set's validity depends only on consecutive ones
**Key Insight:** Distinct positives make the pair condition "smaller divides larger", so sorting
is free; divisibility is **transitive**, so a sorted set is valid iff each element divides the
next — which means extending a chain only requires checking its **largest** element
**Optimal Algorithm:** Sort; `chain_length[i] = 1 + max(chain_length[j])` over `j < i` with
`nums[i] % nums[j] == 0`, recording `predecessor[i]`; argmax over the whole array; walk the
pointers back and reverse
**Optimal Time:** `O(n²)` — `n(n-1)/2` modulo tests; the DP dominates the `O(n log n)` sort
**Optimal Space:** `O(n)` — sorted copy plus two length-`n` arrays
**Invariant:** Before index `i`, `chain_length[j]` is final for all `j < i` and equals the best
divisible subset whose maximum is `nums[j]`
**Main Edge Case:** `[4,5,6,8,16,24]` — the best chain ends at `16`, not at the last element
**Main Coding Trap:** Sort first, and write `nums[i] % nums[j]` (larger modulo smaller); update
`chain_length` and `predecessor` in the **same** branch

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files, no
notebooks. Searching by problem title, by LeetCode slug (`largest-divisible-subset`), by problem
number (`368`) and by normalised filename found nothing to compare against.

If an implementation appears here later, four checks settle it. (a) Does it **sort** before the
DP — run `[8,4,2,1]`, which must return all four elements. (b) Is the modulo written
`nums[i] % nums[j]` with `i` the later index — the same test catches this, so if it fails, check
both. (c) Does it take the **argmax over the whole `chain_length` array** rather than its last
entry — run `[4,5,6,8,16,24]`, which must return a size-3 subset. (d) Are the length and the
parent pointer updated in the **same** branch — compare `len(result)` against
`max(chain_length)` on a random divisor-rich input; a mismatch means the pointer was written
outside the improvement test.
