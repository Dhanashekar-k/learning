# Merge Intervals

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/merge-intervals
**Topics:** Array, Sorting, Quicksort
**Main Pattern:** Sort by start, then a one-pass sweep merging into the last emitted block
**CSV Position:** 7
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given a bag of closed intervals `[start, end]`, in no particular order. Wherever two of
them share any point, they are really describing one stretch of the line, so they must be fused.
Return the resulting collection of stretches, none of which overlaps another.

The cleanest way to state the target: **take the union of all the intervals as sets of real
numbers, and return its maximal connected pieces, each written as a closed interval.** Every
later decision in the algorithm falls out of that sentence.

Details that change the code:

- **Touching counts as overlapping.** Example 2 says `[1,4]` and `[4,5]` merge into `[1,5]`.
  Under the union framing this is automatic: as *closed* intervals they share the point 4, so
  the union is connected. The comparison in the code must therefore be `<=`, not `<`.
- **Integer adjacency does *not* count.** `[1,2]` and `[3,4]` stay separate — as sets of reals
  they miss everything strictly between 2 and 3. Do not let the small integer bounds tempt you
  into treating "next integer" as "touching".
- **The input is unsorted, and Example 3 exists to prove it.** `[[4,7],[1,4]]` must return
  `[[1,7]]`. Any solution that walks the array in given order without sorting fails this.
- **Intervals may be nested.** `[[1,10],[2,3]]` returns `[[1,10]]`, not `[[1,3]]`. Merging must
  take the **maximum** end, never the latest end.
- **`start_i <= end_i` is guaranteed**, so no interval is inverted, but `start_i == end_i` is
  legal — `[5,5]` is a single point and is a perfectly valid interval.
- **Duplicates are allowed** and simply collapse.

Constraints: `1 <= len(intervals) <= 10^4`, `0 <= start_i <= end_i <= 10^4`. Note there is
always at least one interval, so the empty-input case cannot occur (though handling it costs
nothing). The coordinate range being only `10^4` is a real hint and section 21 uses it.

What makes it hard is that overlap is a *geometric*, positional property, while the input is an
*arbitrary permutation*. In the given order, an interval can overlap anything anywhere, so every
check is global. Making the checks local is the entire problem.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it as "connected components of the union", which immediately settles the touching
   question instead of leaving it as a special case.
2. Nail down the touching rule out loud with the `[1,4] / [4,5]` example, and the
   non-touching rule with `[1,2] / [3,4]`.
3. Point out that the input is unsorted, and that nesting is possible.
4. Trace three intervals by hand, deliberately including a nested one.
5. Name the repeat-until-stable brute force and its cost before improving it.

Something you could actually say:

> "The way I'd frame this is: treat each interval as a closed set of points, take the union, and
> report the connected pieces. That framing answers the boundary question for me — `[1,4]` and
> `[4,5]` share the point 4, so they merge, but `[1,2]` and `[3,4]` don't share anything, so they
> don't. Two things I want to flag: the input isn't sorted, so I can't assume anything about
> order, and intervals can be nested — `[1,10]` and `[2,3]` should give `[1,10]`, which means
> when I merge I take the max of the ends, not the newer end. The naive approach is to keep
> scanning for any overlapping pair, merge it, and start over; that's roughly cubic. Let me start
> there and then find the structure that makes overlap a local check."

---

# 3. Clarifying Questions

- Are the intervals closed, so that `[1,4]` and `[4,5]` overlap at the single point 4? (Yes here
  — Example 2 makes it explicit — but this is genuinely open in a real interview and it flips a
  `<=` to a `<`.)
- Is `start <= end` guaranteed, or could an interval arrive reversed?
- Must the output be sorted, or is any order acceptable?
- Am I allowed to sort the input in place, or must the caller's array be left untouched?
- Can intervals be zero-length points like `[5,5]`?
- Are the coordinates integers, and are they bounded? (Both yes here, and the bound opens a
  non-comparison-based route.)

**Which constraints actually decide the algorithm:** `n` up to `10^4` makes the repeat-until-
stable brute force roughly `10^12` operations in the worst case — hopeless — while `O(n log n)`
is about `1.3 × 10^5` comparisons, trivial. So sorting is affordable and is the obvious lever.
The bound `0 <= start_i <= end_i <= 10^4` matters twice: coordinates are small non-negative
integers, so a counting sort by start would give `O(n + C)` and dodge the comparison-sort lower
bound entirely (section 11); and `start_i <= end_i` means we never have to normalise a reversed
interval. The fact that the coordinate bound and `n` are the same order of magnitude is what
makes the coordinate-domain approach in section 21 competitive rather than absurd.

---

# 4. What Should I Notice?

### Overlap is a property of position, but the array is in arbitrary order

Two intervals overlap when `a.start <= b.end and b.start <= a.end`. That condition talks purely
about where they sit on the line. The array index tells us nothing about that. So in the given
order, deciding whether *anything* overlaps requires comparing everything to everything. The
moment you notice that the difficulty comes from the mismatch between array order and line
order, "impose line order" — i.e. sort — becomes the obvious first move rather than a trick.

### The relation "overlaps" is not transitive, but the answer is still a partition

`[1,2]` overlaps `[2,3]`, and `[2,3]` overlaps `[3,4]`, but `[1,2]` and `[3,4]` do not overlap —
yet all three belong in one merged block `[1,4]`. So the output groups are the **transitive
closure** of the overlap relation, not the relation itself. That is exactly why a single pass
that only compares neighbouring pairs is not obviously correct, and why the algorithm must merge
into a *growing block* rather than into a fixed interval. This is also the reason a canonical-key
hash grouping (as in Group Anagrams) is useless here: there is no per-interval key, because
membership depends on the chain.

### Sorting by start makes overlap a *local* check

Once the intervals are ordered by start, an interval can only overlap things that started before
it — and among those, only the current block matters, because everything earlier has already been
absorbed or closed off. The check shrinks from "compare against all `n`" to "compare against
one". This is the single observation the whole solution rests on, and section 12 proves it.

### The merge is asymmetric once sorted

After sorting by start, the block's start is already `<=` the incoming start, so merging only
ever needs to update the **end**. And the end must be updated with `max`, because nesting is
allowed. Half the bugs in this problem live in that one line.

### Coordinates are bounded by 10⁴

The value domain is the same size as `n`. That is a standing invitation to replace the comparison
sort with a counting sort, or to work directly on the coordinate axis — see sections 11 and 21.
It is also why "O(n log n) is optimal" would be an overclaim here.

---

# 5. Brute-Force Approach

## Intuition

Forget structure entirely. Keep merging until nothing can be merged: scan every pair; the moment
you find two that overlap, fuse them into one interval spanning both, delete one of them, and
start the scan over. When a full scan finds no overlapping pair, every remaining interval is
disjoint from every other, which is exactly the stopping condition.

Restarting from scratch after every merge is what makes this a brute force. It is also what makes
it obviously correct, which is the point of a baseline — it handles the transitive-closure issue
by simply iterating to a fixed point.

## Algorithm

1. Copy the input into `merged` (copy the inner lists too — we are going to mutate them).
2. Repeat until a full pass makes no change:
3. &nbsp;&nbsp;For every pair `i < j`, test `merged[i].start <= merged[j].end and merged[j].start <= merged[i].end`.
4. &nbsp;&nbsp;On the first pair that passes, replace `merged[i]` with
   `[min(starts), max(ends)]`, remove `merged[j]`, and restart the whole scan.
5. Return `merged`.

## Python Code

```python
from typing import List


class Solution:
    def merge(self, intervals: List[List[int]]) -> List[List[int]]:
        merged = [list(interval) for interval in intervals]

        changed = True
        while changed:
            changed = False
            for i in range(len(merged)):
                for j in range(i + 1, len(merged)):
                    a, b = merged[i], merged[j]
                    # Closed intervals overlap (or touch) exactly when this holds.
                    if a[0] <= b[1] and b[0] <= a[1]:
                        a[0] = min(a[0], b[0])
                        a[1] = max(a[1], b[1])
                        merged.pop(j)
                        changed = True
                        break
                if changed:
                    break

        return merged
```

## Time Complexity

Each successful merge removes exactly one element from `merged`, and the list starts at size `n`
and can never drop below 1, so at most `n - 1` merges ever happen. Each merge is discovered by a
scan that costs up to `O(n²)` pair tests, and one final `O(n²)` scan is needed to conclude that
nothing is left to merge. So the total is `(n - 1 + 1) × O(n²)` = **O(n³)**.

The `merged.pop(j)` costs O(n) itself because Python lists shift elements, but that is dominated
by the scan and does not change the exponent.

At `n = 10^4` the worst case is on the order of `10^12` operations. Even the single scan that
proves the fixed point has been reached is `5 × 10^7` pair tests.

## Space Complexity

**O(n)** — the working copy of the intervals, which shrinks as merges happen. There is no
recursion and nothing else is allocated per iteration.

## Why This Approach Is Too Slow / Not Ideal

The waste has a precise shape: **after each single merge, the algorithm throws away everything it
learned and re-examines every pair from the beginning.** If intervals `1` and `2` were tested and
found disjoint, that fact is re-derived after every unrelated merge elsewhere in the list.

Underneath that is the deeper problem: because the array is in arbitrary order, "does anything
overlap this interval?" is a **global** question. There is no way to bound the search, so every
question costs O(n) at best and O(n²) as written. Nothing about the input's layout is being
exploited, because there is nothing to exploit — the layout is meaningless.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two layers.

The shallow layer: the outer `while` re-runs the full pairwise scan after every merge, so the same
disjoint pairs are re-tested up to `n` times each. That alone is a factor of `n`.

The deep layer, and the one that actually matters: **every overlap query is a global search.**
Given an interval, the algorithm has no way to narrow down which other intervals *could* touch
it, so it looks at all of them. It does this because the array order carries no information about
position on the line — index 0 might hold `[9000, 9500]` and index 1 might hold `[3, 4]`.

## What information do I wish I had?

> "When I look at an interval, I wish I already knew that everything which could possibly overlap
> it is sitting right next to it — so that checking one neighbour is enough, and the moment a
> neighbour misses, I can stop."

That wish has two halves and it is worth separating them:

1. **Locality**: overlapping intervals should be *near each other* in the traversal order.
2. **Finality**: when a check fails, I want a guarantee that no *later* interval can succeed
   either — otherwise I still have to keep looking, and I am back to a global search.

Locality alone is not enough. Finality is the part that turns a scan into a single pass, and it
is the part you should say out loud, because it is what an interviewer is listening for.

## What data structure or technique provides that?

**Sort the intervals by start.** No data structure at all — just an ordering.

Sorting by start delivers both halves at once. Write the sorted intervals as `I_1, …, I_n` with
`s_1 <= s_2 <= … <= s_n`, and suppose we are building a block that currently spans `[S, E]`.

- *Finality*: if the next interval has `s_k > E`, then every later interval has `s_m >= s_k > E`
  too, so **nothing remaining can reach back** to the current block. The block is finished
  forever and can be emitted immediately.
- *Locality*: if instead `s_k <= E`, then since `S <= s_k` (the block began with an earlier start),
  the point `s_k` lies inside `[S, E]`, so `I_k` genuinely intersects the block and the union
  `[S, E] ∪ [s_k, e_k]` is the single interval `[S, max(E, e_k)]`.

So each interval is compared against exactly one thing — the block currently being built — and
the comparison's outcome is permanent either way.

It is worth stating why **sorting by end does not work**, because it looks equally plausible. Take
`[[3,4],[1,2],[0,10]]`. Sorted by end that is `[1,2], [3,4], [0,10]`. The sweep emits `[1,2]`,
starts a block at `[3,4]`, and then absorbs `[0,10]` into it — producing `[[1,2],[0,10]]`, which
is wrong twice over: the true answer is `[[0,10]]`, and the emitted `[1,2]` has been swallowed
after the fact. Finality fails, because a later interval can start earlier and reach backwards.
(Sorting by end *is* the right move for a different family — activity selection and
*Non-overlapping Intervals* — which is exactly why it is worth being able to say which one you
need and why.)

## What complexity does that remove?

The `while` loop disappears, because no interval ever needs revisiting. The inner pairwise scan
disappears, because each interval is compared against one block. What remains is one sort plus one
linear pass:

| | brute force | sort + sweep |
|---|---|---|
| overlap queries | O(n²) per scan, up to `n` scans | 1 per interval |
| revisits | up to `n` full restarts | none |
| total | O(n³) | O(n log n) sort + O(n) sweep |

**O(n³) → O(n log n)**, with the sort now the only super-linear step — which is why section 11
has to argue about whether the sort itself is avoidable.

---

# 7. Optimal Approach

## Core Idea

Order the intervals by start, then walk them once. Maintain a single "block under construction",
namely the last interval in the output list. For each incoming interval: if it starts at or before
the block's end, stretch the block's end to cover it; otherwise the block is complete, so append
the incoming interval as the new block under construction.

## Why This Works

Sorting makes "reaches back into the current block" equivalent to the single test
`start <= block_end`, and makes a failed test permanent. So one left-to-right pass discovers the
connected components of the union in order, closing each one exactly when the first interval that
cannot reach it arrives.

## Invariant

**After processing the first `i` intervals of the sorted array, `merged` holds exactly the
connected components of the union of those `i` intervals, in increasing order of start, and only
`merged[-1]` can still grow.**

Spelled out, the three properties the code maintains:

1. `merged` is sorted by start, and consecutive blocks are strictly separated:
   `merged[k][1] < merged[k+1][0]` — they do not even touch, which is exactly the output
   requirement.
2. `merged[-1][1]` is the **maximum end** seen among all processed intervals. This follows from
   property 1: a new block is opened only when its start exceeds the previous block's end, and a
   block's end is at least its own start, so block ends strictly increase.
3. Every processed interval is contained in exactly one block of `merged`.

Property 2 is the one people miss, and it is what justifies comparing only against `merged[-1]`
rather than against all blocks: if the incoming start does not reach the largest end so far, it
reaches none of them.

---

# 8. Step-by-Step Optimal Algorithm

1. Sort `intervals` by the start value: `intervals.sort(key=lambda interval: interval[0])`.
   The tie-break on equal starts does not matter — see section 12.
2. Create an empty output list `merged`.
3. For each `(start, end)` in the sorted order:
4. &nbsp;&nbsp;If `merged` is non-empty **and** `start <= merged[-1][1]`:
5. &nbsp;&nbsp;&nbsp;&nbsp;Set `merged[-1][1] = max(merged[-1][1], end)`. Use `max`, never plain
   assignment — the incoming interval may be nested entirely inside the block.
   There is no need to touch `merged[-1][0]`: sorting guarantees the block's start is already the
   smaller one.
6. &nbsp;&nbsp;Otherwise, append a **new list** `[start, end]` as the next block.
7. Return `merged`.

The `merged and ...` guard in step 4 handles the very first interval, where there is no block yet.
The alternative is to seed `merged` with the first sorted interval and loop from index 1; both are
fine, but the guard version has one fewer place to make an indexing mistake.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def merge(self, intervals: List[List[int]]) -> List[List[int]]:
        intervals.sort(key=lambda interval: interval[0])

        merged: List[List[int]] = []
        for start, end in intervals:
            if merged and start <= merged[-1][1]:
                # Overlaps or touches the block being built: extend it.
                # No min() on the start is needed - sorting guarantees it.
                merged[-1][1] = max(merged[-1][1], end)
            else:
                merged.append([start, end])

        return merged
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n log n).**

- The sort is the dominant term. Python's Timsort performs `O(n log n)` comparisons, each
  comparing two integers extracted by the key function. It is worth noting Timsort is adaptive:
  on input that is already sorted or nearly sorted by start it runs in O(n), so the practical
  cost is often much better than the bound.
- The sweep touches each interval exactly once. Per interval the work is one comparison, one
  `max`, and either an in-place field update or a `list.append`. Appends are **amortised** O(1) —
  a Python list occasionally reallocates and copies, but the growth is geometric so `m` appends
  cost O(m) in total. So the sweep is Θ(n).

Total: `O(n log n) + Θ(n) = O(n log n)`, with the sort strictly dominating. At `n = 10^4` this is
roughly `1.3 × 10^5` comparisons.

## Space Complexity

**O(n)** for the output, which in the worst case (no interval overlaps any other) has `n` blocks.
That is required output, not auxiliary.

Auxiliary space is **O(n)** as well, because Timsort's merge step needs up to `n/2` slots of
temporary storage; the sweep itself adds only two loop variables. If the interviewer insists on
auxiliary space excluding the sort, the sweep is O(1) beyond the output.

---

# 11. Why Is This Optimal?

This is the standard interview-optimal solution, and it is worth being precise about the sense in
which it is optimal, because a flat "O(n log n) is optimal" would be an overclaim here.

**In the comparison model, Ω(n log n) is forced.** Reduce element distinctness to this problem:
given `n` numbers `x_1, …, x_n`, feed in the degenerate intervals `[x_i, x_i]`. Two of them merge
if and only if they are equal, so the output has exactly `n` blocks precisely when all the `x_i`
are distinct. Element distinctness has an `Ω(n log n)` lower bound in the algebraic decision tree
model, so no comparison-based merge-intervals algorithm can beat `O(n log n)`. (A second, simpler
reduction: since our algorithm's output comes out sorted, feeding in `n` distinct degenerate
intervals and reading off the block starts *is* a sorting algorithm.)

**But this problem is not in the comparison model.** The constraints say
`0 <= start_i <= end_i <= 10^4`, so the coordinates are small non-negative integers. A counting
sort by start runs in `O(n + C)` with `C = 10^4`, and the sweep is unchanged — giving `O(n + C)`
overall, which for `n = C = 10^4` is a genuine improvement over `O(n log n)`. Section 21 pushes
the same idea further and works directly on the coordinate axis.

So the honest statement is: **`O(n log n)` is optimal among comparison-based algorithms, and the
sweep after the sort is optimal outright** — it does `Θ(n)` work, and `Ω(n)` is forced because
every interval must be read (skip one and an adversary could widen it to swallow the whole line,
changing the answer). Given the bounded coordinates, `O(n + C)` is reachable, and mentioning that
is the difference between reciting the standard answer and reading the constraints.

---

# 12. Correctness Reasoning

**What "correct" means.** Regard each interval `[s, e]` as the closed set of reals `{x : s <= x <= e}`.
Let `U` be the union of all of them. The required output is the list of maximal connected subsets
of `U`, each written as a closed interval. Under this definition touching intervals merge
(`[1,4]` and `[4,5]` share the point 4) and integer-adjacent ones do not (`[1,2]` and `[3,4]`
miss everything in between), which matches all three official examples.

**Step 0 — sorting is safe.** `U` is a union over a set; reordering the operands does not change
it. So sorting cannot change the answer. Ties on equal starts are irrelevant for the same reason,
and concretely: `[[1,5],[1,3]]` and `[[1,3],[1,5]]` both yield `[[1,5]]`, because the second
interval in either order satisfies `start <= block_end` and the `max` picks the larger end.

Write the sorted intervals `I_1, …, I_n`, `I_k = [s_k, e_k]`, with `s_1 <= … <= s_n`.

**Lemma A (extension).** Suppose the current block is `[S, E]` built from a non-empty set of
already-processed intervals, so `S = min` of their starts and, since they were processed in sorted
order, `S <= s_k`. If `s_k <= E`, then `[S, E] ∪ [s_k, e_k] = [S, max(E, e_k)]`.

*Proof.* `S <= s_k <= E`, so `s_k ∈ [S, E]`: the two sets share at least the point `s_k`, hence
their union is connected. A connected union of two closed bounded intervals is the closed interval
from the smaller start to the larger end, which is `[min(S, s_k), max(E, e_k)] = [S, max(E, e_k)]`.
∎

This is exactly the code's `merged[-1][1] = max(merged[-1][1], end)`, and it is why the start is
never touched. It is also why `max` is mandatory: if `e_k < E` (a nested interval) the block must
keep `E`.

**Lemma B (finality).** If `s_k > E`, then for every `m >= k`, `I_m ∩ [S, E] = ∅`.

*Proof.* Sortedness gives `s_m >= s_k > E`. Every point of `I_m` is `>= s_m > E`, while every
point of `[S, E]` is `<= E`. The sets are disjoint. ∎

Lemma B is the load-bearing one. It says a failed comparison is permanent, so the block can be
emitted and never reconsidered — that is what makes one pass sufficient, and it is exactly what
fails when you sort by end (section 6's `[[3,4],[1,2],[0,10]]` counterexample).

**Invariant.** After processing `I_1, …, I_i`, `merged` equals the list of connected components of
`I_1 ∪ … ∪ I_i`, ordered by start, with consecutive blocks strictly separated.

*Base case.* `i = 0`: `merged` is empty, the union is empty. Holds trivially.

*Inductive step.* Assume it holds after `i`, and process `I_{i+1} = [s, e]`.

- If `merged` is empty, the union so far is empty and `[s, e]` is appended as the only component.
  Correct.
- If `s <= merged[-1][1]`: by property 2 of the invariant (section 7), `merged[-1][1]` is the
  maximum end among `I_1..I_i`, and `merged[-1][0] <= s` by sortedness. Lemma A applies, so the
  last component absorbs `[s, e]` and becomes `[S, max(E, e)]`. No earlier component is affected:
  each earlier component ends strictly below `merged[-1][0] <= s`, so it is disjoint from `[s, e]`
  and the extension cannot bridge to it either, since the extended block's start is unchanged.
- If `s > merged[-1][1]`: by Lemma B applied to `merged[-1]`, and since every earlier component
  ends even lower, `[s, e]` is disjoint from all existing components. So it forms a new component
  and is appended. Strict separation holds because `merged[-1][1] < s`.

Invariant preserved. ∎

**Conclusion.** After `i = n`, `merged` is the list of connected components of `U`, ordered by
start and pairwise strictly separated — which is exactly the required output. Nothing is lost
(every interval is either absorbed or opens a block) and nothing spurious is produced (every block
is a union of real input intervals).

**Termination.** A `for` loop over `n` items with O(1) work each, after a sort that terminates.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single interval | `[[1,4]]` → `[[1,4]]` | Starting the loop at index 1 after seeding, then mishandling `n = 1` | `merged` is empty, so the first interval is appended and returned unchanged |
| Touching intervals | `[[1,4],[4,5]]` → `[[1,5]]` | Using `start < merged[-1][1]`; that returns `[[1,4],[4,5]]` | `<=` treats the shared endpoint 4 as an overlap, as closed intervals require |
| Integer-adjacent, not touching | `[[1,2],[3,4]]` → unchanged | "Merge if `start <= end + 1`", imported from integer-range problems | `3 <= 2` is false, so a new block opens — adjacency on ℤ is not intersection on ℝ |
| Input unsorted | `[[4,7],[1,4]]` → `[[1,7]]` | Skipping the sort; the sweep then returns `[[4,7]]` and silently drops `[1,4)` | The sort puts `[1,4]` first, so the block starts at 1 and grows to 7 |
| Fully nested interval | `[[1,10],[2,3]]` → `[[1,10]]` | `merged[-1][1] = end` instead of `max(...)`; that returns `[[1,3]]` | `max(10, 3) = 10` keeps the block at its true extent |
| Degenerate points | `[[1,1],[2,2]]` → two blocks; `[[1,1],[1,1]]` → `[[1,1]]` | Assuming `start < end`, or dividing by the length | Point intervals are ordinary intervals here; `2 <= 1` is false, `1 <= 1` is true |
| Equal starts, different ends | `[[1,3],[1,5]]` and `[[1,5],[1,3]]` → `[[1,5]]` | Relying on a particular tie-break in the sort | Either order merges, because `max` on the end is order-insensitive |
| Chain of touches | `[[1,2],[2,3],[3,4],[4,5]]` → `[[1,5]]` | Comparing only against the original interval instead of the growing block | The block's end is extended each step, so the chain is followed transitively |
| Maximum constraints | `n = 10^4`, coords ≤ `10^4` | O(n³) brute force times out; heavy duplication | Sort plus one linear pass; duplicates simply collapse into the current block |

---

# 14. Dry Run the Optimal Solution

`intervals = [[1,4],[0,2],[3,5],[8,10],[9,9]]`

After `sort(key=start)`: `[[0,2], [1,4], [3,5], [8,10], [9,9]]`

| step | incoming | `merged[-1]` before | test `start <= end` | action | `merged` after |
| ---- | -------- | ------------------- | ------------------- | ------ | -------------- |
| 1 | `[0,2]` | — (empty) | n/a | append new block | `[[0,2]]` |
| 2 | `[1,4]` | `[0,2]` | `1 <= 2` ✓ | extend end to `max(2,4)=4` | `[[0,4]]` |
| 3 | `[3,5]` | `[0,4]` | `3 <= 4` ✓ | extend end to `max(4,5)=5` | `[[0,5]]` |
| 4 | `[8,10]` | `[0,5]` | `8 <= 5` ✗ | close block, append new | `[[0,5],[8,10]]` |
| 5 | `[9,9]` | `[8,10]` | `9 <= 10` ✓ | extend end to `max(10,9)=10` | `[[0,5],[8,10]]` |

Return `[[0,5],[8,10]]`.

Three things this trace is chosen to show. Step 2 needs the sort: in the original order `[1,4]`
came first, and without sorting the block would have started at 1 and `[0,2]` would have been
mangled. Step 3 is the transitive case — `[3,5]` does not overlap `[0,2]` at all, only the
*grown* block `[0,4]`. Step 5 is the nesting case: `[9,9]` is inside `[8,10]`, and plain
assignment instead of `max` would shrink the block to `[8,9]`.

---

# 15. How I Would Explain This While Coding

> "The baseline is to keep scanning for any overlapping pair, merge it, and restart — that's
> cubic, because every merge invalidates the whole scan. The reason it has to scan globally is
> that array order tells me nothing about position on the line. So I'll impose the order I
> actually care about and sort by start. Once it's sorted, two things become true. First, an
> incoming interval can only overlap the block I'm currently building, because that block's end
> is the largest end I've seen. Second — and this is the important half — if the incoming start is
> past that end, then every remaining start is too, since they're sorted. So a failed check is
> permanent and I can close the block for good. That gives me one pass: for each interval, if its
> start is at or before the current block's end, stretch the block's end to the max of the two;
> otherwise start a new block. I use `<=` because touching intervals count as overlapping here,
> and `max` because an interval can be nested inside the block. Sort is O(n log n), the sweep is
> O(n), so O(n log n) overall and O(n) for the output."

---

# 16. How I Should Code It in an Interview

1. `intervals.sort(key=lambda interval: interval[0])` as the very first line, and say why: it is
   what makes the overlap check local. If the interviewer cares about not mutating the caller's
   array, use `intervals = sorted(intervals, key=...)` instead — one word, worth mentioning.
2. `merged = []`.
3. `for start, end in intervals:` — tuple-unpacking in the loop header gives you readable names
   and avoids a screen full of `interval[0]` / `interval[1]`, which is where index typos come from.
4. The condition: `if merged and start <= merged[-1][1]:`.
5. The extend: `merged[-1][1] = max(merged[-1][1], end)`.
6. The else: `merged.append([start, end])`.
7. `return merged`.

The traps, in the order candidates hit them:

> **Sort before sweeping.** Without it, Example 3 `[[4,7],[1,4]]` returns `[[4,7]]` — the interval
> `[1,4]` is absorbed into a block that starts at 4, so the stretch from 1 to 4 vanishes from the
> output entirely. It is a silent loss of coverage, not a crash.

> **Sort by start, not by end.** Sorting by end breaks the finality lemma: on
> `[[3,4],[1,2],[0,10]]` it emits `[1,2]`, then builds `[0,10]` around it, returning
> `[[1,2],[0,10]]` — overlapping blocks in the output. (Sorting by end is right for
> *Non-overlapping Intervals*; know which problem you are in.)

> **`<=`, not `<`.** Touching counts as overlapping. `[[1,4],[4,5]]` with `<` returns
> `[[1,4],[4,5]]` instead of `[[1,5]]`. This is the single most common wrong answer here, and it
> passes Example 1, so it survives a careless test.

> **`max(merged[-1][1], end)`, not `end`.** `[[1,10],[2,3]]` with plain assignment returns
> `[[1,3]]`. Nesting is the case that catches this, and Example 1 does not contain one.

> **Guard `merged` before touching `merged[-1]`.** On the first interval `merged` is empty and
> `merged[-1]` raises `IndexError`. Python's `and` short-circuits, so `if merged and ...` is safe.

> **Append a fresh `[start, end]`, not the original interval object.** Since you mutate
> `merged[-1][1]` in place, appending the caller's list would write through into the input array.
> LeetCode will not catch it; a code reviewer will.

> **Compare against `merged[-1]` only.** Looping over all of `merged` to find an overlap is not
> wrong, but it silently restores O(n²) — and being able to say *why* the last block suffices
> (its end is the maximum end so far) is the point of the question.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
intervals = [[1,3],[2,6],[8,10],[15,18]]
Expected: [[1,6],[8,10],[15,18]]
The official example: one merge, one gap. Catches an inverted comparison and an off-by-one in the
block bookkeeping. Note it passes even with the '<' bug, which is why the next test exists.
```

```text
intervals = [[1,4],[4,5]]
Expected: [[1,5]]
Touching intervals. Catches '<' instead of '<=' — the most common wrong answer on this problem.
```

```text
intervals = [[4,7],[1,4]]
Expected: [[1,7]]
Unsorted input where the later interval starts earlier. Catches a missing sort, which returns
[[4,7]] and loses coverage silently.
```

```text
intervals = [[1,10],[2,3]]
Expected: [[1,10]]
Fully nested interval. Catches assigning the end instead of taking max(), which returns [[1,3]].
```

```text
intervals = [[1,2],[3,4]]
Expected: [[1,2],[3,4]]
Integer-adjacent but non-overlapping. Catches an over-eager merge rule such as
start <= end + 1, imported from integer-range problems.
```

```text
intervals = [[1,2],[2,3],[3,4],[4,5]]
Expected: [[1,5]]
A transitive chain where no two non-consecutive intervals overlap. Catches comparing against the
original interval rather than the growing block.
```

---

# 18. Common Interview Mistakes

- **Forgetting to sort.** The sweep looks correct, passes Example 1, and quietly deletes coverage
  on unsorted input.
- **Sorting by end instead of start**, which breaks the finality argument and can emit a block
  that a later interval swallows.
- **Using `<` for the overlap test**, so touching intervals stay apart.
- **Overwriting the block's end instead of taking the maximum**, which corrupts every nested case.
- **Also taking `min` on the start.** Harmless but revealing: after sorting by start it can never
  fire, and writing it suggests you have not internalised what the sort bought you. Say "the sort
  already guarantees the start" rather than defensively adding the `min`.
- **Indexing `merged[-1]` before checking that `merged` is non-empty.**
- **Mutating the input's inner lists** by appending the original interval objects and then editing
  them in place.
- **Scanning all existing blocks for an overlap** instead of only the last, reintroducing O(n²)
  for no correctness gain.
- **Trying to solve it with a hash map or union-find.** Union-find is genuinely correct here — the
  merged blocks are connected components — but finding which intervals to union is itself the hard
  part, and doing it naively is O(n²). Sorting makes the unions consecutive, at which point the
  union-find structure adds nothing over a running block.
- **Confusing this with "insert an interval into a sorted list" (LC 57) or "count overlaps"
  (LC 253).** They share the vocabulary and need different algorithms; say which problem you are
  solving before you start writing.

---

# 19. Pattern Recognition

## Main Pattern

**Sort by start, then sweep once, merging into the last emitted block.** The general shape:
impose the ordering that makes a global property local, then exploit monotonicity so that a failed
check is final.

## What clues should make me think of it?

- The input is a **collection of intervals / ranges / segments** given in arbitrary order.
- The required answer depends on **relative position on a line**, not on array position — so the
  given order is noise, and reordering is free.
- The brute force needs a **global search** ("does anything overlap this?") that sorting turns into
  a check against one neighbour.
- The answer is the **transitive closure** of a local relation — chains like
  `[1,2] → [2,3] → [3,4]` must fuse — which tells you to merge into a *growing* block rather than
  comparing fixed pairs.
- Constraints comfortably allow `O(n log n)`, so the sort costs nothing you cannot afford.

## When should I NOT use this pattern?

- When intervals **arrive online** and answers are needed between insertions. Re-sorting per query
  is O(n log n) each time; use a balanced BST / sorted container keyed by start (this is
  *My Calendar I/II* territory).
- When you need **how many intervals cover each point**, not the merged extents. A merged block
  loses multiplicity — use an event sweep with a `+1 / -1` counter, or a difference array.
- When the "intervals" are **not on a totally ordered axis** — 2-D rectangles, for instance. There
  is no single start to sort by; you need a sweep line plus a segment tree.
- When you must **not reorder** the input and cannot afford a copy.
- When the objective is to **select** a maximum subset of non-overlapping intervals rather than to
  fuse them. That is activity selection, and it sorts by **end**, greedily keeping the earliest
  finisher — the opposite key, for a genuinely different reason.

## Related pattern

The whole interval family shares this skeleton and differs only in the sort key and the sweep
state: *Insert Interval* (LC 57) is this algorithm with the input already sorted plus one new
interval, so it runs in O(n); *Non-overlapping Intervals* (LC 435) sorts by end and counts
removals; *Meeting Rooms II* (LC 253) sorts starts and ends separately, or uses a min-heap of end
times, to track the maximum simultaneous overlap; *Interval List Intersections* (LC 986) walks two
already-sorted lists with two pointers. Knowing **which key each one sorts by, and why** is the
actual transferable skill.

---

# 20. Interview Follow-Ups

**"Now insert one new interval into an already-merged, sorted list."**
That is LC 57. You do not need to re-sort: copy blocks that end before the new start, merge the
run of blocks that overlap it by taking `min` of starts and `max` of ends, then copy the rest.
O(n), or O(log n + k) with a binary search to find the first affected block.

**"What if intervals stream in and you must answer queries between insertions?"**
Keep the merged blocks in a structure ordered by start — a balanced BST, or `sortedcontainers.SortedList`
in Python. Each insert finds the neighbouring blocks in O(log n) and absorbs the run they overlap.
Each individual insert can absorb many blocks, but every block is deleted at most once, so the
total over `m` inserts is O(m log m) amortised.

**"Return the total length covered by the union."**
Merge first, then sum `end - start` over the blocks. Do not sum over the raw input — overlaps
would be double-counted. If the intervals are meant as sets of integers, use `end - start + 1`
instead, and say which convention you are using.

**"What if touching intervals should NOT merge?"**
Change the single comparison from `start <= merged[-1][1]` to `start < merged[-1][1]`. That is the
half-open `[start, end)` convention, and it is worth showing you know the entire difference is one
character.

**"Can you beat O(n log n) here?"**
Yes, given these constraints. Coordinates are integers in `[0, 10^4]`, so counting-sort the
intervals by start into `C + 1` buckets and run the same sweep: `O(n + C)`. Say explicitly that
this escapes the comparison-model lower bound rather than contradicting it.

**"What if the intervals are 2-D rectangles and you want their merged area?"**
Different problem class. Sweep a vertical line across the x-coordinates of the rectangle edges,
maintaining the covered y-length in a segment tree with lazy counts — the classic
Klee's-measure/area-of-union algorithm, O(n log n).

---

# 21. Alternative Optimal Approach

**Event sweep (start/end events with an active counter).**

Instead of sorting the intervals, sort `2n` events: a `+1` at each start and a `-1` at each end. A
merged block opens when the active count rises from 0 to 1 and closes when it falls back to 0.

```python
from typing import List


class Solution:
    def merge(self, intervals: List[List[int]]) -> List[List[int]]:
        events = []
        for start, end in intervals:
            events.append((start, 0))   # 0 sorts before 1, so a start at x is
            events.append((end, 1))     # processed before an end at the same x

        events.sort()

        merged: List[List[int]] = []
        active = 0
        block_start = 0
        for position, kind in events:
            if kind == 0:
                if active == 0:
                    block_start = position
                active += 1
            else:
                active -= 1
                if active == 0:
                    merged.append([block_start, position])
        return merged
```

- Time: **O(n log n)** — sorting `2n` events instead of `n` intervals, so the same bound with a
  worse constant.
- Space: **O(n)** for the event list, which the block sweep does not need.
- The subtlety worth the whole detour: **ties must put starts before ends.** Encoding a start as
  `0` and an end as `1` makes the tuple sort do this automatically. If ends were processed first,
  `[1,4]` and `[4,5]` would close a block at 4 and open a new one, returning `[[1,4],[4,5]]` —
  the touching bug again, arriving through a completely different door.

Why the block sweep is the better answer for *this* problem: fewer items to sort, no tie-break
convention to get right, less code. Why this one is still worth knowing: the active counter
generalises to questions the block sweep cannot answer — the maximum value of `active` is the
answer to *Meeting Rooms II*, and tracking where `active` changes gives per-point coverage counts.
When a follow-up asks "how many overlap at the busiest moment", you switch to this and change one
line.

Also worth naming, though it is a variation rather than a separate algorithm: replacing the
comparison sort with a **counting sort by start** (legal because `start_i <= 10^4`) turns the main
solution into `O(n + C)`.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Sort by start, then one sweep merging into the last emitted block
**Brute Force:** Repeatedly scan all pairs, fuse the first overlapping pair found, restart until a
full pass changes nothing
**Brute Time:** O(n³) — up to `n-1` merges, each found by an O(n²) scan
**Bottleneck:** Array order carries no positional information, so every overlap query is a global
search, and every merge invalidates the entire scan
**Key Insight:** Sorting by start gives *finality* — if `start > current_end` then every remaining
start also exceeds it, so the block is closed forever and one pass suffices
**Optimal Algorithm:** Sort by start; for each `(start, end)`, if `start <= merged[-1][1]` set
`merged[-1][1] = max(merged[-1][1], end)`, else append `[start, end]`
**Optimal Time:** O(n log n), dominated by the sort (O(n + C) with a counting sort, since
coords ≤ 10⁴)
**Optimal Space:** O(n) output; O(1) sweep beyond it
**Invariant:** After `i` intervals, `merged` is exactly the connected components of their union,
sorted, strictly separated, and `merged[-1][1]` is the maximum end seen so far
**Main Edge Case:** `[[1,4],[4,5]]` → `[[1,5]]` (touching merges) versus `[[1,2],[3,4]]` →
unchanged (integer adjacency does not)
**Main Coding Trap:** Sort by **start** first; use `<=` not `<`; use `max(...)` not plain
assignment, or nested intervals shrink the block

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source tree, no `.py` modules, no
notebooks. Searching by title ("Merge Intervals"), by LeetCode slug (`merge-intervals`), by
problem number (56), and by the snake-case filename convention used for these notes found nothing
to compare against.

If an implementation turns up here later, check it against four inputs rather than reading it:
`[[4,7],[1,4]]` must give `[[1,7]]` (proves it sorts); `[[1,4],[4,5]]` must give `[[1,5]]` (proves
`<=`); `[[1,10],[2,3]]` must give `[[1,10]]` (proves `max` on the end); and `[[1,2],[3,4]]` must
come back unchanged (proves it does not treat integer adjacency as overlap). Also confirm it does
not write through into the caller's inner lists.
