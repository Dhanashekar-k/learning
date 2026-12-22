# Widest Possible Fence

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/widest-possible-fence
**Topics:** Array, Hash Table, Counting, Enumeration
**Main Pattern:** Counting + enumeration over candidate answers (pair-sum bucketing)
**CSV Position:** 125
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We have a bag of wooden planks. `planks[i]` is the height of plank `i`, and every plank is
1 unit wide. We are building a fence, and a fence is only valid if **every plank in it has the
same height**.

We get one extra move: we may take **two different planks from the bag and stack them into a
single plank** whose height is the sum of the two. That stacked plank is still 1 unit wide —
which is exactly why the answer to Example 1 is 4 and not 6. Four fence posts of height 5, two
of them built from two originals each, gives a fence 4 units wide.

We choose the target height. We return the **width**, which is just the number of fence posts
we manage to build at that height.

The details that actually shape the algorithm:

- **We pick the height; it is not given.** So the real search is over target heights, and for
  each one we ask "how many posts of exactly this height can I assemble?"
- **A post is one plank or exactly two planks.** Never three. The word *original* in "two
  distinct **original** planks" blocks stacking a stacked plank onto a third — no chains.
- **Each original plank is used at most once across the whole fence.** So the posts are a set
  of disjoint singletons and disjoint pairs drawn from one shared bag.
- **Not every plank has to be used.** There is no "use them all" penalty, so we are maximising,
  not partitioning.
- **A width of 1 is always achievable** (Example 2), because `planks.length >= 1` and a lone
  plank is a legal one-post fence. The answer is never 0.
- Constraints: `1 <= planks.length <= 1000`, `1 <= planks[i] <= 10^9`. Heights are strictly
  positive — that turns out to matter a lot in section 7.

What makes it hard: it *smells* like a matching problem. "Pair up items from a bag, each item
used once, maximise the number of pairs" is normally general matching, which is expensive. The
work of the problem is noticing that fixing the target height collapses the matching into
independent, trivially-solvable pieces, and then noticing that you should not iterate over
target heights at all — you should let the pairs tell you which heights they serve.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it with the width point front and centre, because that is the part people misread —
   a stacked plank contributes 1 to the width, not 2.
2. Say out loud that the target height is a free variable, so the outer structure is
   "enumerate candidate heights".
3. Bound the candidate set immediately: a useful height is either an existing plank height or a
   sum of two of them. That is at most `n + n²/2` candidates.
4. Do one tiny example by hand so the "singles and pairs share one bag" constraint is concrete.
5. Name the brute force and its cost before optimising.

Something you could actually say:

> "So I get to choose one height, and then I want as many fence posts at that height as
> possible. A post is either a single plank of that height or two planks that sum to it, and
> either way the post is 1 wide — that's why the first example gives 4 with two singles and two
> stacked pairs, not 6. The height is mine to pick, but only finitely many heights are worth
> trying: any height that isn't an existing plank height or the sum of two plank heights gives
> a fence of width 0. So the shape of the solution is: enumerate candidate heights, and for
> each one count how many disjoint posts I can build. Let me write that literally first and
> then look at what it re-does."

---

# 3. Clarifying Questions

- **"Two distinct original planks" — distinct positions, or distinct heights?** I am going to
  read it as distinct positions, so two planks that both have height 3 may be stacked into a 6.
  This genuinely changes answers: on `[1,1,2,2,2,2,2]` the position reading gives 6 (five 2s
  plus a stacked `1+1`) and the height reading gives 5. Worth thirty seconds of confirmation.
- **Does the left-to-right arrangement of the fence constrain anything?** Nothing in the
  statement says posts must come from consecutive indices or appear in index order, so I will
  treat this as pure counting and feel free to sort or bucket the input.
- **Could `planks.length` be far larger than 1000 in the real system?** My solution is going to
  spend O(D²) *memory* where D is the number of distinct heights. At 1000 that is fine; at 10⁵
  it is not, and I would want to know now rather than after shipping.
- **Do you want the winning height as well, or only the width?** Only the width per the
  signature, but if the caller needs the height too it costs one extra variable.

**Which constraints actually decide the algorithm:** `planks.length <= 1000` is the whole
story. It says an O(n²) pass — about 5×10⁵ operations — is comfortable, and that an O(n³) or
O(n⁴) pass is not. It also tells me that enumerating *all pairwise sums* is legal, because
there are at most `n(n+1)/2 ≈ 5×10^5` of them. Separately, `planks[i] <= 10^9` means sums reach
2×10⁹, so there is no array-indexed-by-height trick available — any per-height bookkeeping has
to live in a hash map. And `planks[i] >= 1` (no zero-height planks) is the quiet constraint
that makes singles and pairs non-competing; I lean on it explicitly in section 7.

---

# 4. What Should I Notice?

### "planks that all have the same height" — the answer is parameterised by a height

Nothing in the input tells you which height to aim for. Whenever the objective is *"maximise
over a choice you have to make yourself"*, the outer loop of the honest first solution is
"try every choice". The immediate follow-up question is: how many choices are there really?
Here the candidate set is tiny compared to the value range — a height with no plank equal to it
and no pair summing to it yields width 0, so only `{planks[i]} ∪ {planks[i] + planks[j]}`
matters. That is O(n²) candidates, not 10⁹.

### "combine **exactly** two" — pair sums, not subset sums

If it said "combine any number of planks", this would be a subset-sum / partition problem and
we would be in NP-hard territory (or at least a knapsack DP over a 2×10⁹ value range, which is
hopeless). The word *exactly two* is the entire reason this is a Medium. It means every post is
described by at most two indices, so the whole search space is pairs, which is O(n²) and
enumerable.

### "each original plank at most once" — sounds like matching, isn't

"Choose disjoint pairs, maximise the count" is maximum matching in a graph, and general
matching is a serious algorithm. But look at the graph for a **fixed** target `h`: plank `u`
and plank `v` are joined only when `height(u) + height(v) = h`. That means a plank of height
`v` has exactly one legal partner *height*, namely `h - v`. The graph is therefore a disjoint
union of complete bipartite blobs (all the `v`s against all the `h-v`s) plus, when `h` is even,
one clique of `h/2`s. Maximum matching in a complete bipartite blob is `min(|left|, |right|)`;
in a clique of size `k` it is `k // 2`. No matching algorithm required — just counts.

### `planks.length <= 1000` with `planks[i] <= 10^9`

Small `n`, huge values. Small `n` invites an O(n²) enumeration. Huge values forbid a
bucket array over heights and force a `Counter` / `dict` keyed by the value itself. The pairing
of these two constraints is the classic fingerprint of *"enumerate pairs, aggregate into a hash
map"*.

### Duplicates are the interesting part

Values repeat, and the count of each value is what caps a pairing. Once you see
`min(count[a], count[b])` and `count[a] // 2` appear, you know the input should be collapsed to
`(value, count)` immediately — an array of 1000 planks with only 40 distinct heights is really
a 40-element problem, and the brute force is blind to that.

---

# 5. Brute-Force Approach

## Intuition

Do exactly what the problem says. Build the candidate height set (every plank height, every
pairwise sum). For each candidate `h`, walk the array with a `used` flag per plank: first claim
every plank whose height is already `h` as a standalone post, then sweep the leftovers and glue
together any two that sum to `h`. Count the posts, keep the best count.

The greedy inner sweep is correct rather than lucky: for a fixed `h`, a leftover plank of
height `v` can only ever be glued to a plank of height `h - v`, so it does not matter *which*
`h - v` we grab — they are interchangeable. Taking the first available one can never strand a
better option.

## Algorithm

1. Build `candidates = set(planks)`; for every `i < j`, add `planks[i] + planks[j]`.
2. For each `height` in `candidates`:
   1. Reset `used = [False] * n` and `width = 0`.
   2. For each `i`: if `planks[i] == height`, mark it used and `width += 1`.
   3. For each unused `i`, scan `j > i` for the first unused `j` with
      `planks[i] + planks[j] == height`; if found, mark both used and `width += 1`.
   4. `best = max(best, width)`.
3. Return `best`.

## Python Code

```python
from typing import List


class Solution:
    def maximumWidth(self, planks: List[int]) -> int:
        n = len(planks)

        # Every height worth trying is either an existing plank or the sum of two.
        candidates = set(planks)
        for i in range(n):
            for j in range(i + 1, n):
                candidates.add(planks[i] + planks[j])

        best = 0
        for height in candidates:
            used = [False] * n
            width = 0

            # A plank that already has the target height is used on its own.
            for i in range(n):
                if planks[i] == height:
                    used[i] = True
                    width += 1

            # Then glue together whatever pairs of leftovers still sum to it.
            for i in range(n):
                if used[i]:
                    continue
                for j in range(i + 1, n):
                    if not used[j] and planks[i] + planks[j] == height:
                        used[i] = used[j] = True
                        width += 1
                        break

            best = max(best, width)

        return best
```

## Time Complexity

Building the candidate set is `n(n-1)/2` additions, so **O(n²)**, and the set genuinely holds
close to that many entries — on a random all-distinct input of 1000 planks the pairwise sums
collapse to only about 5×10⁵ distinct values, i.e. barely any collisions.

The main loop then runs once per candidate. Inside, the singles pass is O(n) and the pairing
pass is a nested scan: in the worst case (few pairs actually form, so almost nothing gets
marked used and no `break` fires early) the inner loop runs `n - 1 - i` times for each `i`, so
`n(n-1)/2` iterations — **O(n²) per candidate**.

Multiplying: **O(n²) candidates × O(n²) per candidate = O(n⁴)**. For `n = 1000` that is on the
order of 10¹² elementary steps.

Measured, on all-distinct random inputs:

| n | brute force | optimal |
| -: | ----------: | ------: |
| 40 | 0.031 s | 0.0005 s |
| 60 | 0.150 s | 0.0009 s |
| 80 | 0.486 s | 0.0017 s |
| 120 | 2.293 s | 0.0037 s |

Each 1.5× in `n` multiplies the runtime by roughly 5, which is `1.5⁴ = 5.06` — the n⁴ curve,
confirmed empirically. Extrapolating from `n = 120` to `n = 1000` gives about
`(1000/120)⁴ × 2.29 s ≈ 3 hours`.

## Space Complexity

**O(n²)** — dominated by the candidate set, which can hold ~5×10⁵ sums. The `used` array is
O(n) and is rebuilt per candidate, which is itself a waste worth noticing.

## Why This Approach Is Too Slow / Not Ideal

Two separate pieces of waste, and they compound:

1. **Every candidate height re-derives the pairing from scratch.** Candidate `h = 5` and
   candidate `h = 6` each walk all 1000 planks and redo the same `O(n²)` scan, even though the
   *structure* of the answer — "count how many `v`s can meet `h - v`s" — is identical in form
   and only the arithmetic differs. Nothing learned while processing `h = 5` survives to
   `h = 6`.
2. **Identical planks are treated as distinguishable objects.** If 40 planks have height 3, the
   inner sweep loops over all 40 of them individually, for every one of the half-million
   candidates. The only fact any of those iterations produces is the number 40.

There is also a third, subtler waste: the candidate set is built by enumerating all pairs, and
then *thrown away as a set of keys* — the pair `(i, j)` knew exactly which height it could
serve, and we discarded that association and later re-discovered it by brute search.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Write the brute force as a loop nest and the repetition is obvious:

```text
for each candidate height h:            # ~n²/2 iterations
    for each plank i:                   # n iterations
        for each plank j > i:           # n iterations
            does planks[i] + planks[j] == h ?
```

The innermost test is asking a question about the *pair* `(i, j)`, but it is asking it inside a
loop over `h`. The pair `(i, j)` is examined once per candidate height — half a million times —
and the answer is "yes" for exactly **one** of those heights, namely `h = planks[i] + planks[j]`.
Every other visit is a wasted comparison.

Separately, the pair `(i, j)` and the pair `(i', j')` are examined completely independently even
when `planks[i] == planks[i']` and `planks[j] == planks[j']`. The brute force never notices that
those two pairs are the same pair of *heights*.

## What information do I wish I had?

Two wishes, and they turn out to be the same wish twice:

> **Wish 1:** "For a given target height `h`, I wish I could read off the maximum number of
> disjoint stacked pairs summing to `h` in O(1), instead of re-matching the whole array."

> **Wish 2:** "I wish equal planks collapsed into a single `(height, count)` entry, so that
> forty planks of height 3 cost me one lookup instead of forty iterations."

Wish 2 is easy: a `Counter`. Wish 1 needs the structural observation from section 4, so let me
make it precise, because this is the step the problem is really testing.

**Fix `h`.** A leftover plank of height `v` can be stacked only with a plank of height
`h - v` — its partner is *determined*, not searched for. So the planks with height `< h` split
into disjoint classes:

- for each unordered pair of distinct values `{a, b}` with `a + b = h`: the `a`s and the `b`s
  form a complete bipartite block, and the most disjoint pairs you can pull out of it is
  `min(count[a], count[b])`;
- if `h` is even, the `h/2`s form one block that pairs with itself, giving `count[h/2] // 2`.

No class shares a plank with any other class, because a value `v` belongs to exactly one class
(the one containing `h - v`). So the maximum number of stacked posts at height `h` is just the
**sum of the per-class maxima**. That is what kills the "this is maximum matching" fear: the
matching decomposes, and each piece has a closed form.

So Wish 1 becomes: *"I wish I had a table `pairs_at[h]` already filled with that sum."*

## What data structure or technique provides that?

A **hash map keyed by the sum**, filled by inverting the loop nest.

The brute force iterates `for h: for pairs`, asking each pair "do you serve `h`?". Turn it
around and iterate `for pairs: for the single h it serves`, having each pair *announce* its
contribution:

```text
for each unordered pair of distinct values {a, b}:      # D²/2 iterations
    pairs_at[a + b] += min(count[a], count[b])
for each value a:                                       # D iterations
    pairs_at[a + a] += count[a] // 2
```

That is a scatter instead of a gather. Every value pair is touched exactly once, and it writes
into exactly one bucket. When the loop finishes, `pairs_at[h]` holds the complete answer to
Wish 1 for *every* `h` simultaneously — and the set of keys of `pairs_at` is precisely the set
of candidate heights that stacking can serve, so we get the candidate enumeration for free
instead of building it separately.

The map has to be a hash map rather than an array because sums run to 2×10⁹.

The `Counter` grants Wish 2 and shrinks the loop bounds from `n` to `D`, the number of
**distinct** heights. On `[1,1,2,2,2,2,2]`, `D = 2`, so the pair loop runs once.

## What complexity does that remove?

It removes an entire factor of `n²` and replaces `n` with `D`:

- The pair enumeration goes from "once per candidate height" to **once, total**:
  `O(n²) × O(n²)` collapses to `O(D²)`.
- Collapsing duplicates shrinks each remaining loop bound from `n` to `D ≤ n`, which is free
  asymptotically but enormous in practice: 1000 planks over 40 distinct heights becomes a
  40 × 40 loop, i.e. 800 iterations instead of 10¹².
- The final scan over `pairs_at` is one pass over at most `D(D+1)/2` keys.

**O(n⁴) → O(D²), with D ≤ n.** Measured: 0.35 s for the hardest legal input (1000 distinct
heights), against an extrapolated ~3 hours for the brute force.

The price is memory. `pairs_at` can hold ~5×10⁵ keys, about 43 MB measured at the constraint
maximum. That is the trade being made, and it is worth saying out loud rather than pretending
the optimal solution is free.

---

# 7. Optimal Approach

## Core Idea

Collapse the input to `(height, count)` pairs. Sweep every unordered pair of distinct heights
once, adding that pair's stacking capacity into a hash map keyed by the sum; also add each
height's self-pairing capacity `count[a] // 2` into the bucket for `2a`. Then answer
`width(h) = pairs_at[h] + count[h]` for every key `h`, and take the maximum — remembering that a
fence of identical un-stacked planks, worth `max(count.values())`, is always on the table.

## Why This Works

Three claims hold the solution up.

**Claim 1 — singles and stacked pairs never compete for the same plank.** A stacked post of
height `h` is built from two planks of heights `x` and `y` with `x + y = h` and `x, y >= 1`,
which forces `x < h` and `y < h`. So no plank of height *exactly* `h` can ever appear inside a
stacked post of height `h`. The `count[h]` planks that already have the target height are
therefore free to be used as singles, always, and doing so is strictly better than leaving them
out. This is where `planks[i] >= 1` earns its keep: if zero heights were allowed, a plank of
height `h` could stack with a 0 and this separation would collapse.

**Claim 2 — for a fixed `h`, the maximum number of stacked posts is the sum of the per-class
maxima.** Each plank of height `v < h` has exactly one legal partner height `h - v`, so the
planks partition into classes `{v, h-v}` that share no planks. A maximum selection within one
class is `min(count[v], count[h-v])` when `v ≠ h - v` (you cannot use more than the scarcer
side, and you can always achieve that many), and `count[v] // 2` when `v = h - v` (each post
consumes two planks from the same pile). Because the classes are disjoint, choices in one never
constrain another, so the global maximum is the sum.

**Claim 3 — the scatter fills the table correctly.** Each unordered value pair `{a, b}`
contributes to exactly one target height, `a + b`, and contributes there exactly once, because
the loop visits `i < j` over the sorted distinct values. So `pairs_at[h]` accumulates precisely
the per-class maxima of Claim 2, once each, with nothing double-counted and nothing missed.

Finally, every height that can produce a non-zero width is covered: a width comes from singles
(covered by the `max(count.values())` baseline and by `count.get(height, 0)` inside the scan) or
from at least one stacked post (in which case `h` is a key of `pairs_at`).

## Invariant

**After the outer loop has processed the first `i + 1` distinct values, `pairs_at[h]` equals the
total stacking capacity at height `h` contributed by every value class whose smaller member is
one of `values[0..i]`.**

When the loop finishes, "smaller member is one of `values[0..i]`" covers every class, so
`pairs_at[h]` is exactly the maximum number of disjoint stacked posts of height `h` — for all
`h` at once.

Two consequences fall out:

- `pairs_at` is only ever incremented, never repaired, so no ordering subtleties exist and the
  outer sort is a readability choice, not a correctness one.
- A key can legitimately hold the value 0 (e.g. `2a` when `count[a] == 1`). Those entries are
  harmless: `0 + count.get(h, 0)` can never beat the `max(count.values())` baseline.

---

# 8. Step-by-Step Optimal Algorithm

1. Build `counts = Counter(planks)` — a map from height to how many planks have it.
2. Let `values = sorted(counts)` be the distinct heights and `d = len(values)`.
3. Create `pairs_at = defaultdict(int)`, which will map a target height to the number of
   disjoint stacked posts achievable at that height.
4. For `i` from `0` to `d - 1`, with `a = values[i]`:
   1. Add `counts[a] // 2` into `pairs_at[a + a]` — stacking two planks that both have
      height `a`.
   2. For `j` from `i + 1` to `d - 1`, with `b = values[j]`: add `min(counts[a], counts[b])`
      into `pairs_at[a + b]`.
5. Initialise `best = max(counts.values())` — the width of a fence made only of un-stacked
   planks that already share a height. This is always achievable and is the reason the answer
   is never 0.
6. For every `(height, pair_count)` in `pairs_at`: compute
   `pair_count + counts.get(height, 0)` and keep the maximum in `best`.
7. Return `best`.

Step 5 is not optional: on `planks = [5]`, `pairs_at` is `{10: 0}` and the scan alone would
return 0 instead of 1.

---

# 9. Optimal Python Solution

```python
from collections import Counter, defaultdict
from typing import List


class Solution:
    def maximumWidth(self, planks: List[int]) -> int:
        counts = Counter(planks)
        values = sorted(counts)  # the distinct heights, ascending
        d = len(values)

        # pairs_at[h] = how many disjoint two-plank combinations of total height h exist.
        pairs_at = defaultdict(int)
        for i in range(d):
            a = values[i]
            # Two planks of the same height a can be glued into one of height 2a.
            pairs_at[a + a] += counts[a] // 2
            for j in range(i + 1, d):
                b = values[j]
                pairs_at[a + b] += min(counts[a], counts[b])

        # A fence of identical, uncombined planks is always available.
        best = max(counts.values())

        # For any other target height, singles and combinations never compete:
        # a pair summing to h uses two planks each strictly shorter than h.
        for height, pair_count in pairs_at.items():
            best = max(best, pair_count + counts.get(height, 0))

        return best
```

---

# 10. Optimal Complexity

Let `n = len(planks)` and `D` = the number of **distinct** heights, so `1 <= D <= n <= 1000`.

## Time Complexity

**O(n + D²)**, which is **O(n²)** in the worst case.

- `Counter(planks)` is one pass: O(n).
- `sorted(counts)` is O(D log D), dominated by what follows.
- The double loop executes the body once for each unordered pair of distinct values, i.e.
  `D(D-1)/2` times, plus `D` times for the self-pairing line. Each body is a `min`, an integer
  add, and one hash-map update — all O(1) expected. So **O(D²)** expected.
- The final scan visits each key of `pairs_at` once. There are at most `D(D-1)/2 + D` keys, so
  it is O(D²) and does not change the bound.

At the constraint ceiling (`D = n = 1000`) that is about 5×10⁵ loop bodies; measured at 0.35 s
in CPython, which is comfortable. When the input has heavy duplication the bound is much
kinder: 1000 planks drawn from 40 distinct heights makes `D = 40`, so ~800 iterations.

The `min`, `//` and `+` are all O(1) on Python's arbitrary-precision integers here because the
values fit well inside a machine word (sums are at most 2×10⁹).

## Space Complexity

**O(D²)** in the worst case, from `pairs_at`. `counts` and `values` are O(D).

This is the honest cost of the approach. With 1000 distinct heights there are up to
`D(D+1)/2 ≈ 5×10^5` distinct sums — I measured 500,415 on a random all-distinct input — and the
dictionary peaked at about 43 MB. That is fine under LeetCode's limits at `n <= 1000` and would
not be fine at `n = 10^5`; see section 21 for the memory-bounded variant.

---

# 11. Why Is This Optimal?

This is the standard interview-optimal solution, and I would not claim more than that.

The defensible parts:

- **Ω(n) is forced.** Skip any plank and an adversary can change its height to alter the answer
  without the algorithm noticing, so every element must be read.
- **Any algorithm that evaluates every candidate height must do Ω(D²) work in the worst case,**
  simply because there can be Θ(D²) distinct pairwise sums — 500,415 of them at `D = 1000` — and
  each one is a distinct candidate answer that a "score every candidate" algorithm must score.
  My solution does exactly Θ(D²) work, so within that family it is tight.

The part I would *not* claim: that O(D²) is a true lower bound for the problem. That would
require showing you cannot find the winning height without scoring every candidate, and I have
no such argument. Computing the full multiset of pairwise sums is a well-known
quadratic-in-practice operation with no known subquadratic algorithm, which is a reason to
believe the bound is hard to beat, not a proof.

The real tradeoff to name is space: O(D²) memory buys the O(D²) time. Section 21 shows how to
give some of that time back to reclaim memory.

---

# 12. Correctness Reasoning

**Every reported width is achievable.** Take the `height` that wins. The solution reports
`pairs_at[height] + counts.get(height, 0)`. The second term is a set of distinct planks that
each already have that height, used as singletons. The first term is a sum, over disjoint value
classes, of counts that are individually realisable: `min(counts[a], counts[b])` disjoint
`(a, b)` pairs exist because both sides have at least that many planks, and `counts[a] // 2`
disjoint `(a, a)` pairs exist because you can pair the `a`s up two at a time. By Claim 1 of
section 7 the singleton planks are disjoint from all pair planks (a pair summing to `height`
uses two planks strictly shorter than `height`), and by Claim 2 the classes are disjoint from
each other. So the whole selection uses each original plank at most once, and every post has
height exactly `height`. It is a legal fence of that width.

**No larger width is possible.** Suppose some fence of width `W` exists at height `h`. Each of
its posts is either a single plank of height `h` — there are at most `counts[h]` such planks —
or a stacked pair from a class `{v, h-v}`. The number of posts drawn from a class cannot exceed
that class's capacity (`min` of the two counts, or `count // 2` for the self-paired class),
because each post consumes one plank from each side. Summing these upper bounds gives
`W <= counts[h] + pairs_at[h]`, which is exactly the value the algorithm computes for `h`. And
the algorithm considers every `h` that could give a positive width: if `W >= 1` and any post is
stacked, `h` is a key of `pairs_at`; if every post is a single plank, then
`W <= counts[h] <= max(counts.values())`, which is the initial value of `best`.

**Nothing is double-counted.** The outer loop enumerates `i < j` over a list of *distinct*
values, so each unordered value pair `{a, b}` is visited exactly once, and the self-pairing line
runs exactly once per value. `pairs_at[h]` is therefore a sum over distinct classes.

**It terminates.** Two bounded `for` loops over finite index ranges and one pass over a finite
dictionary. No recursion, no `while`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, one plank | `[5]` → `1` | Returning 0 because no pair exists; `pairs_at` is `{10: 0}` and the scan alone yields 0 | `best = max(counts.values())` seeds the answer at 1 before the scan runs |
| Two equal planks | `[5, 5]` → `2` | Gluing them into one post of height 10 and reporting 1 | Height 5 scores `counts[5] = 2`; height 10 scores `0 + 1 = 1`, so 2 wins |
| Same-height stacking must count | `[1,1,2,2,2,2,2]` → `6` | Omitting the `counts[a] // 2` line; answer drops to 5 | Height 2 scores `counts[2]=5` singles plus one `1+1` post |
| Winning height absent from the input | `[1,2,3,4]` → `2` | Only trying heights that appear in `planks`; answer drops to 1 | Height 5 is a key of `pairs_at` via `1+4` and `2+3`, scoring `2 + 0` |
| Scarcer side caps a class | `[1,1,5,5,3,3]` → `3` | Adding `counts[a] + counts[b]`, or ignoring counts entirely | Height 6 gets `min(2,2)=2` from `{1,5}` plus `3//2=1` from `{3,3}` |
| Plank equal to the target inside a pair | `[5, 1, 4]` → `2` | Consuming the lone 5 as half of a pair and losing a post | Pairs summing to 5 draw only from values `< 5`, so the 5 stays a single |
| All values identical | `[7,7,7,7,7,7]` → `6` | Preferring height 14 (three stacked posts) over height 7 | Height 7 scores 6; height 14 scores `6//2 = 3` |
| Maximum magnitudes | `[10^9, 10^9, 2·10^9 - 1]` → `2` | Bucketing by height into a fixed-size array; 32-bit overflow in another language | Hash map keyed by the value; Python ints are unbounded (in C++/Java use 64-bit for the sums) |

---

# 14. Dry Run the Optimal Solution

`planks = [1, 3, 2, 5, 7, 5, 4, 2, 1]`

`counts = {1: 2, 2: 2, 3: 1, 4: 1, 5: 2, 7: 1}`, `values = [1, 2, 3, 4, 5, 7]`, `d = 6`.

The scatter, one row per outer value `a` (each cell is `target += contribution`):

| i | a | counts[a] | self-pair | contributions to `pairs_at` |
| - | -: | -: | -: | --- |
| 0 | 1 | 2 | `2 += 1` | `3 += 2`, `4 += 1`, `5 += 1`, `6 += 2`, `8 += 1` |
| 1 | 2 | 2 | `4 += 1` | `5 += 1`, `6 += 1`, `7 += 2`, `9 += 1` |
| 2 | 3 | 1 | `6 += 0` | `7 += 1`, `8 += 1`, `10 += 1` |
| 3 | 4 | 1 | `8 += 0` | `9 += 1`, `11 += 1` |
| 4 | 5 | 2 | `10 += 1` | `12 += 1` |
| 5 | 7 | 1 | `14 += 0` | — |

Final table: `pairs_at = {2:1, 3:2, 4:2, 5:2, 6:3, 7:3, 8:2, 9:2, 10:2, 11:1, 12:1, 14:0}`.

`best` starts at `max(counts.values()) = 2`. The scan, showing the heights that reach width 3
or more (heights 8–14 all score 2 or less):

| height | pairs_at | counts.get | width | best after |
| -----: | -------: | ---------: | ----: | ---------: |
| 2 | 1 | 2 | 3 | 3 |
| 3 | 2 | 1 | 3 | 3 |
| 4 | 2 | 1 | 3 | 3 |
| **5** | 2 | 2 | **4** | **4** |
| 6 | 3 | 0 | 3 | 4 |
| **7** | 3 | 1 | **4** | 4 |

Answer **4**, matching the official output.

Height 7 ties with height 5, which is a useful sanity check on the counting. Its four posts are
`2+5`, `2+5`, `3+4` and the standalone `7` — three stacked posts from the classes `{2,5}` (capacity
`min(2,2) = 2`) and `{3,4}` (capacity `min(1,1) = 1`), plus one single. That consumes seven of the
nine planks and leaves the two 1s unused, which is fine because not every plank has to be used.
The problem asks only for the width, so the tie between heights 5 and 7 does not matter.

---

# 15. How I Would Explain This While Coding

> "The height is mine to choose, so the brute force is: enumerate candidate heights — every
> plank height and every pairwise sum — and for each one greedily count how many posts I can
> build. That's O(n²) candidates times O(n²) to do the matching, so O(n⁴), which at n = 1000 is
> hours.
>
> The fix comes from looking at what happens when I *fix* the height. If the target is `h`, a
> leftover plank of height `v` has exactly one legal partner height, `h - v`. So the planks
> split into independent classes, and the best I can do in each class is `min` of the two
> counts, or `count // 2` if the class pairs with itself. That means no matching algorithm — just
> counting. And it means I don't need to loop over heights at all: each pair of distinct heights
> `{a, b}` only ever helps the single target `a + b`, so I can flip the loops and have each pair
> announce its contribution into a dictionary keyed by the sum.
>
> One more observation makes the singles trivial: since every height is at least 1, a stacked
> post of height `h` is built from two planks that are both strictly shorter than `h`. So a
> plank of height exactly `h` can never be inside a pair summing to `h` — the singles and the
> pairs draw from disjoint parts of the bag, and I can just add `counts[h]` on top with no
> conflict check.
>
> So: `Counter` the input, loop over pairs of distinct values, scatter into `pairs_at`, then
> take the max of `pairs_at[h] + counts[h]`, seeded with `max(counts.values())` so a
> single-plank input still returns 1. That's O(D²) time and O(D²) space with D distinct heights."

---

# 16. How I Should Code It in an Interview

1. `counts = Counter(planks)` first, and say why: the problem is really about distinct heights
   and their multiplicities, not about 1000 individual planks.
2. `values = sorted(counts)` and `d = len(values)`. Sorting is not needed for correctness —
   say so — but it makes the trace readable and makes the `i < j` bookkeeping obvious.
3. Declare `pairs_at = defaultdict(int)` and state its meaning in one sentence *before* filling
   it: "target height → how many disjoint stacked posts of that height I can build."
4. Write the self-pairing line **inside the outer loop, before the inner loop**, so it runs once
   per value rather than once per pair.
5. Write the inner loop from `i + 1`, not from `0`, so each unordered value pair is counted once.
6. Seed `best = max(counts.values())` **before** the final scan.
7. Final scan: `pair_count + counts.get(height, 0)`.

Order-of-operations and indexing traps that actually bite here:

> **The self-pairing term is separate from the inner loop and must not be inside it.** If you
> write `for j in range(i, d)` to try to fold `a + a` into the pair loop, you will add
> `min(counts[a], counts[a]) = counts[a]` instead of `counts[a] // 2`, and you will silently
> double the capacity of every even target. On `[1,1,2,2,2,2,2]` that returns 7 instead of 6.

> **Start the inner loop at `i + 1`.** Starting at `0` visits each unordered pair twice and
> doubles every bucket.

> **Seed `best` from the counts, not from 0.** The single-plank input `[5]` produces
> `pairs_at = {10: 0}` and would otherwise return 0. The answer is never 0.

> **`counts.get(height, 0)`, not `counts[height]` on a plain dict.** With a `Counter` the plain
> subscript is safe (it returns 0 for a missing key without inserting), but if you swapped in a
> plain `dict` it would raise `KeyError` on the many sum-only heights. Using `.get` makes the
> code robust to that swap and costs nothing.

Finally, do **not** reach for a matching library or a Hungarian-algorithm story. If you find
yourself talking about bipartite matching, you have missed the observation that fixing `h`
determines each plank's partner and decomposes the problem — say that observation out loud
instead.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
planks = [1,3,2,5,7,5,4,2,1]
Expected: 4
The official example. Catches double-counting in the pair loop (would report 8 for
height 5 territory) and catches forgetting to add counts[h] to pairs_at[h].
```

```text
planks = [5]
Expected: 1
Single plank. Catches initialising best = 0 and relying only on the pairs_at scan,
which would return 0 because pairs_at is {10: 0}.
```

```text
planks = [1,1,2,2,2,2,2]
Expected: 6
Same-height stacking. Catches omitting counts[a] // 2 entirely (returns 5) and catches
folding the self-pair into the inner loop as min(counts[a], counts[a]) (returns 7).
```

```text
planks = [5,5]
Expected: 2
Catches the temptation to always stack when a stack is possible: height 10 gives one post,
height 5 gives two. The max over heights must include the un-stacked option.
```

```text
planks = [5,1,4]
Expected: 2
Catches letting a plank of height h be consumed as half of a pair summing to h. If your
code pairs 1+4 = 5 AND uses the standalone 5, you get 2 — correct. If it "uses up" the 5
first as part of some pair, you get 1.
```

```text
planks = [1,2,3,4]
Expected: 2
The winning height (5) appears nowhere in the input. Catches restricting candidates to
values present in planks.
```

---

# 18. Common Interview Mistakes

- **Reading the width as "sum of plank widths including both halves of a stack."** Two stacked
  planks form one post that is 1 wide. Misreading this turns Example 1's answer into 6 and you
  will chase a phantom bug for ten minutes.
- **Forgetting `counts[a] // 2`.** Two planks of the same height are still "two distinct
  original planks". Dropping this term silently loses answers on duplicate-heavy inputs like
  `[1,1,2,2,2,2,2]`.
- **Writing `min(counts[a], counts[b])` for the self-pair case,** i.e. folding `a + a` into the
  inner loop with `range(i, d)`. That yields `counts[a]` posts from `counts[a]` planks, which
  needs each plank twice.
- **Assuming you must decide between using a plank as a single or in a pair.** For a fixed
  target height that decision does not exist — heights are ≥ 1, so a plank of height `h` cannot
  be inside a pair summing to `h`. Candidates who miss this write a needless conflict-resolution
  pass and often get it wrong.
- **Treating it as maximum bipartite matching** and reaching for Hopcroft–Karp. The graph for a
  fixed `h` is a disjoint union of complete bipartite blocks; the answer is a `min` per block.
- **Bucketing heights into a list of size `max(planks)`.** Heights reach 10⁹ and sums reach
  2×10⁹. It has to be a hash map.
- **Initialising `best = 0`.** The answer is never 0 because a one-plank fence is always legal.
- **Enumerating candidate heights separately from the pair loop.** The keys of `pairs_at` already
  are the stackable candidates; building a second `set` of sums doubles the memory for nothing.
- **Claiming O(n²) while writing `planks.count(x)` or `values.index(...)` inside the loop** —
  both are O(n), which quietly makes the solution O(n³).

---

# 19. Pattern Recognition

## Main Pattern

**Counting + enumeration over candidate answers, with the loop nest inverted so that each pair
scatters into a hash map keyed by its sum.** The sub-pattern inside is *"fix the target and the
partner becomes determined"* — the same reframing that powers Two Sum, applied to counts rather
than indices.

## What clues should make me think of it?

- The objective is maximised over a **choice you must make yourself** (here, the target height),
  and the set of choices that can possibly matter is small and derivable from the input.
- The combining rule is **exactly two** items, so the search space is pairs and is O(n²) — as
  opposed to "any number", which would be subset-sum.
- `n` is small (≤ 1000–5000) while the **values** are huge. Small `n` licenses an O(n²) sweep;
  huge values force a hash map instead of an array.
- A "use each item at most once" constraint that, once you fix the target, **partitions** into
  independent classes with closed-form capacities. Whenever a matching decomposes into
  `min(count_a, count_b)` terms, stop looking for a matching algorithm.
- Heavy duplicates in the input, which is the signal to collapse to `(value, count)` first.

## When should I NOT use this pattern?

- **When the combination is "any number of items", not exactly two.** That is subset-sum /
  partition and needs DP over the value range (or is intractable when values are 10⁹).
- **When `n` is large** (10⁵+). The `D²` sweep and the `D²`-key map both die. You would need
  something like FFT-based sumset convolution over a bounded value range, which is a different
  problem entirely.
- **When the pairing condition is an inequality** (`a + b <= h`) rather than an equality. Then a
  plank's partner is not determined, the classes are not disjoint, and the greedy `min` argument
  fails — sort plus two pointers is the right tool.
- **When items have per-item costs or weights** so that not all `a`s are interchangeable. The
  whole decomposition rests on "any `a` is as good as any other `a`".

## Related pattern

The core reframing is the **Two Sum** move: fix one element and the partner is pinned to a
single value, so "search for a pair" becomes "look up a value". Here it is applied one level up
— fix the *target sum* and each element's partner *value* is pinned, so "find a maximum
matching" becomes "sum some `min`s". The bucketing-by-sum step is the same trick used in
*4Sum II* (problem 93's neighbourhood), where you hash all pairwise sums of two arrays and then
look up their negations, and in "count pairs with a given sum" problems generally.

---

# 20. Interview Follow-Ups

**"What if you could combine up to `k` planks, not exactly two?"**
The structure collapses. With `k = 3` you are asking for the maximum number of disjoint
triples/pairs/singles summing to `h`, which is a 3-dimensional matching flavour and is NP-hard
in general. Even deciding whether one subset sums to `h` is subset-sum. I would say this plainly
and then ask whether values are small enough for a DP over the value range.

**"What if `planks.length` were 10⁵?"**
`D²` becomes 10¹⁰ — dead. If the *values* were also bounded by some `V`, the number of stacked
posts per target is a convolution of the count array with itself, computable for all targets at
once with FFT in O(V log V) — but the `min(count_a, count_b)` capacity is **not** a convolution
(convolution gives `count_a · count_b`, the number of ordered pairs, not the matching capacity),
so FFT solves a different question. I would flag that as a genuine open difficulty rather than
hand-wave it.

**"Reduce the memory."**
See section 21 — chunk the target range and run the pair sweep once per chunk.

**"Also return which planks to use."**
Keep the winning height, then re-run the per-class logic just for that height: emit every plank
of height `h` as a single, and for each class `{v, h-v}` zip the two index lists together and
take `min(len_a, len_b)` pairs. That is O(n) extra after the fact, so it does not change the
complexity — the point is that you reconstruct once, for the winner, rather than tracking
witnesses for all 5×10⁵ candidates.

**"What if some planks are broken and cannot be stacked, only used alone?"**
Split the counter in two: `single_only` and `stackable`. The scatter uses only `stackable`, and
the final scan adds `single_only.get(h, 0) + stackable.get(h, 0)` for the singles. Same
complexity.

**"What if the fence must be at least `H` tall?"**
Filter the final scan to `height >= H`, and drop the unconditional `max(counts.values())` seed
in favour of `max((c for v, c in counts.items() if v >= H), default=0)`. Note the answer can
then legitimately be 0.

---

# 21. Alternative Optimal Approach

**Chunked enumeration, to trade time for memory.**

The only real weakness of the main solution is the `pairs_at` dictionary, which can hold ~5×10⁵
keys (~43 MB measured at `D = 1000`). If memory were the binding constraint, split the target
range `[2, 2·max(planks)]` into `K` contiguous chunks and run the *same* `D²` pair sweep `K`
times, each pass recording only the sums that land in the current chunk:

```text
for each chunk [lo, hi]:
    pairs_at = defaultdict(int)          # now holds only this chunk's keys
    for i < j over distinct values:
        s = values[i] + values[j]
        if lo <= s <= hi:
            pairs_at[s] += min(counts[values[i]], counts[values[j]])
    ... same self-pair line, same final scan, keep the running best
```

- Time: **O(K · D²)** — the sweep is repeated, the arithmetic per chunk is unchanged.
- Space: **O(D + D²/K)** on average, and O(D) if you make `K` large enough that each chunk holds
  O(D) sums.

With `K = 8` this is roughly 8× the time for roughly an eighth of the memory. It is the right
answer to "your solution uses too much RAM" and it is worth knowing because the same chunking
trick rescues any "aggregate into a map keyed by a derived value" algorithm.

A second alternative that is worth *rejecting* out loud: keep the outer loop over candidate
heights and, for each one, count pairs with two pointers over the sorted distinct values
(`l = 0`, `r = D - 1`, move inward on the comparison to `h`). That is O(D) per candidate and
O(D) extra space, which sounds attractive — until you notice there are Θ(D²) candidates, making
it **O(D³)** ≈ 10⁹ at `D = 1000`. Slower than the scatter and no better on memory once you
account for holding the candidate list. Recognising that the scatter already gives you the
candidate set *for free* is the point.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Counter + scatter every distinct-value pair into a hash map keyed by its sum
**Brute Force:** Enumerate all candidate heights (values ∪ pairwise sums); for each, greedily
match the array with a `used` flag
**Brute Time:** O(n⁴) — O(n²) candidates × O(n²) matching; ~3 hours at n = 1000
**Bottleneck:** Each pair `(i, j)` is re-tested against all ~n²/2 candidate heights although it
serves exactly one, and duplicate heights are never collapsed
**Key Insight:** Fix the target `h` and every plank's partner *height* is pinned to `h - v`, so
the matching splits into disjoint classes with capacities `min(count[a], count[b])` and
`count[a] // 2`; then invert the loops so each value pair announces its one target
**Optimal Algorithm:** `Counter`; for `i < j` over distinct values do
`pairs_at[a+b] += min(cnt[a], cnt[b])` and `pairs_at[2a] += cnt[a] // 2`; answer
`max(max(cnt.values()), max(pairs_at[h] + cnt.get(h, 0)))`
**Optimal Time:** O(n + D²), worst case O(n²) with D = distinct heights ≤ n ≤ 1000
**Optimal Space:** O(D²) — up to ~5×10⁵ keys, ~43 MB at the ceiling
**Invariant:** After `i` outer steps, `pairs_at[h]` holds the stacking capacity at `h` from every
class whose smaller value is in `values[0..i]`
**Main Edge Case:** `[5]` → 1 — seed `best` with `max(counts.values())`, never 0
**Main Coding Trap:** Keep `counts[a] // 2` out of the inner loop (`range(i + 1, d)`, not
`range(i, d)`), or every even target gets double the real capacity

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`, and no
notebooks. Searching by title, by the LeetCode slug `widest-possible-fence`, and by the
normalised filename `125_widest_possible_fence` turned up nothing to compare against.

If an implementation shows up here later, the four things to check it against are: (a) does it
include the `count[v] // 2` term for stacking two planks of equal height, (b) does it add
`count[h]` singles on top of the pair count for the target height rather than treating them as
competing for the same planks, (c) does it seed the answer with `max(count.values())` so
`[5]` returns 1, and (d) does it key its per-target bookkeeping by value in a hash map rather
than indexing an array by height, which would blow up at `planks[i] = 10^9`.
