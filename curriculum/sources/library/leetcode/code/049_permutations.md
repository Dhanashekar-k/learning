# Permutations

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/permutations
**Topics:** Array, Backtracking
**Main Pattern:** Backtracking — DFS over partial arrangements with a `used[]` mask
**CSV Position:** 49
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given an array of **distinct** integers, produce **every** ordering of them. Each output row
must use every input element exactly once. The rows may come back in any order.

Details that matter:

- **The output is the answer, and it is huge.** `n` elements have `n!` orderings, each `n` long,
  so we are asked to write `n · n!` integers. At the constraint ceiling `n = 6` that is
  720 rows × 6 = 4320 integers. This is the rare problem where the *size of the answer* is the
  dominant cost, and it changes what "efficient" can even mean.
- **Distinct integers.** No two elements are equal, so no two different sequences of *choices*
  can produce the same row. That is precisely what lets us track "already used" by index with a
  simple boolean array — no de-duplication logic. (Drop the distinctness and you get LeetCode 47,
  *Permutations II*, which needs an extra rule.)
- **Any order.** No lexicographic requirement, so we are free to pick whichever traversal is
  easiest to argue about.
- **Rows must be independent lists.** LeetCode compares the contents, but the natural
  implementation mutates one working list as it explores, so what you append must be a *snapshot*.
  This is the single most common bug in the problem and it is a Python-specific aliasing trap.
- Constraints: `1 <= len(nums) <= 6`, `-10 <= nums[i] <= 10`, all values unique.

What makes it hard is not finding an algorithm — it is (a) organising the enumeration so no
ordering is produced twice and none is missed, and (b) restoring state correctly on the way back
up the recursion so that sibling branches start from a clean slate.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the output shape: a list of `n!` lists, each a rearrangement.
2. **Read the constraint out loud** — `n <= 6` — and say what it implies: the answer itself has
   factorial size, so exponential work is not a failure, it is the requirement. The goal is to
   not do *more* than the output size.
3. Confirm the two things that change the code: values are distinct, and output order is free.
4. Name the naive enumeration, then the pruning.

Something you could actually say:

> "I need every ordering of `n` distinct numbers, and `n` is at most 6, so there are at most 720
> rows — the constraint is basically telling me that exhaustive enumeration is the intended
> answer. That means I shouldn't be trying to beat factorial; I should be making sure I don't do
> asymptotically worse than factorial.
>
> The dumbest correct version is: fill `n` slots where each slot can hold any of the `n` values,
> generate all `n^n` sequences, and throw away the ones that repeat a value. For `n = 6` that's
> 46,656 sequences to find 720 — about 65 times more work than necessary, and the ratio blows up
> fast.
>
> The fix is to check the constraint at the moment I place a value instead of at the end: keep
> track of which elements are already in the prefix and never place one twice. That turns the
> `n^n` tree into the `n!` tree, and every leaf I reach is a real answer."

---

# 3. Clarifying Questions

- **Can the input contain duplicates?** The statement says distinct, but this is the one question
  whose answer changes the algorithm (a `used[]` mask alone would then emit repeated rows), so
  it is worth confirming rather than assuming.
- **Does the order of the rows matter?** (Here: no. If lexicographic order were required I would
  want the input sorted first — see section 13.)
- **May I mutate the input array?** (Decides whether the in-place swap variant of section 21 is
  acceptable.)
- **What should an empty input return, `[]` or `[[]]`?** The constraints say `n >= 1` so it
  cannot happen, but the two answers are genuinely different and the convention (`[[]]`, since
  the empty sequence has exactly one arrangement) is worth agreeing on if the interviewer widens
  the input.
- **Do you want all of them materialised, or would a generator do?** For larger `n` the memory
  for the output dominates everything, and streaming results changes the space analysis
  completely.
- **Is `n` really capped at 6, or should this scale?** At `n = 12` the output alone is
  ~479 million numbers, so the honest answer stops being "return a list".

Do not ask what a permutation is, and do not ask whether elements may be reused — "return all
possible permutations" already answers it.

**Which constraints actually decide the algorithm:** `n <= 6` is the whole story. A bound that
small is a deliberate signal that the intended solution is super-polynomial; nobody writes
`n <= 6` for a problem with an `O(n log n)` answer. It also tells you the recursion depth is at
most 6, so recursion is completely safe here — unlike the tree problems in this list. The value
range `[-10, 10]` is irrelevant: the algorithm never compares or arithmetics on values, it only
tracks *positions*. And "all unique" is what removes the de-duplication requirement.

---

# 4. What Should I Notice?

### "Return **all** the possible permutations"

The output has `n!` rows of `n` numbers. So **no algorithm can be faster than `Θ(n · n!)`** —
just writing the answer costs that. Recognising this early reframes the whole problem: you are
not looking for a clever speedup, you are looking for an enumeration whose overhead is a constant
factor above the output. Say this out loud; it is the single most valuable observation here.

### `1 <= nums.length <= 6`

A ceiling of 6 is a signal, not a detail. Small factorial-sized bounds (`n <= 6`, `n <= 8`,
`n <= 20` for bitmask DP) mean "enumerate". If the bound were `n <= 10^5`, the question being
asked would have to be a different one — count them, or produce the k-th one, or produce a random
one — because listing them is impossible.

### "distinct integers"

Two things follow. First, all `n!` rows are distinct, so the output has no duplicates to remove.
Second, "which values have I already used" can be tracked by *index* with a boolean array; with
duplicates present, two different indices could hold the same value and the same row would be
generated twice.

### The answer is built by a sequence of choices

A permutation is: choose the first element (`n` ways), then the second from what remains (`n - 1`
ways), and so on — `n × (n-1) × … × 1 = n!`. That phrasing *is* a decision tree, and a decision
tree with a partial solution that grows and shrinks is the definition of **backtracking**. The
moment you can describe the answer as "a sequence of choices, each constrained by the previous
ones", reach for DFS with an undo step.

### The constraint is on the prefix, not on the whole row

"No repeated element" can be checked *incrementally*: if the prefix is already duplicate-free,
adding one unused element keeps it duplicate-free. Constraints that are checkable on partial
solutions are exactly the ones where pruning works — that is what separates this from the brute
force below, which waits until the row is complete before checking anything.

---

# 5. Brute-Force Approach

## Intuition

Ignore the "each element once" rule while generating. Build every length-`n` sequence over the
`n` available values — `n` independent choices per slot, so `n^n` sequences — and at the very end
keep only those that happen to use each value exactly once.

This is the least-thought version that is still correct: generate the superset, filter it.

## Algorithm

1. Maintain a working list `candidate`.
2. If `candidate` has length `n`, test it: if `len(set(candidate)) == n` it is a valid
   permutation (all `n` entries distinct, drawn from `n` distinct values), so append a copy to
   the result. Return.
3. Otherwise, for each value in `nums`: append it, recurse, pop it.
4. Return the collected results.

## Python Code

```python
from typing import List


class Solution:
    def permute(self, nums: List[int]) -> List[List[int]]:
        n = len(nums)
        result = []
        candidate = []

        def build_all() -> None:
            if len(candidate) == n:
                # The validity test happens only here, at full length.
                if len(set(candidate)) == n:
                    result.append(candidate[:])
                return
            for value in nums:
                candidate.append(value)
                build_all()
                candidate.pop()

        build_all()
        return result
```

## Time Complexity

The recursion tree branches `n` ways at every level and has depth `n`, so there are `n^n` leaves
and `(n^n − 1)/(n − 1) ≈ n^n/(n−1)` internal nodes — i.e. the node count is dominated by the
leaves. Each leaf pays `O(n)` to build a set and test its size, and the surviving `n!` leaves pay
another `O(n)` to copy.

Total: **`Θ(n^n · n)`**.

Put numbers on the waste, because the ratio is the argument:

| n | leaves explored (`n^n`) | valid permutations (`n!`) | wasted-work factor |
| -: | ----------------------: | ------------------------: | -----------------: |
| 3 | 27 | 6 | 4.5× |
| 5 | 3,125 | 120 | 26× |
| 6 | 46,656 | 720 | **64.8×** |
| 8 | 16,777,216 | 40,320 | 416× |
| 10 | 10,000,000,000 | 3,628,800 | 2,755× |

At `n = 6` it still runs instantly, so it *passes* — but the factor `n^n / n! ≈ e^n / √(2πn)`
grows exponentially, and an interviewer will ask about `n = 10` immediately.

## Space Complexity

**`O(n)`** auxiliary — the `candidate` list and the recursion stack are both depth `n`; the
`set()` built at each leaf is also `O(n)` and transient. The output itself is `Θ(n · n!)`, but
that is the required answer, not overhead.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is concrete and easy to point at: **entire subtrees are explored after they are
already doomed.** For `n = 6`, the prefix `[1, 1]` is invalid at depth 2, yet the algorithm
happily explores all `6^4 = 1296` completions beneath it before rejecting each one individually.
Every prefix that repeats a value drags a full subtree of dead leaves behind it.

There is a second, smaller waste layered on top: `len(set(candidate)) == n` re-examines all `n`
entries at every leaf, re-deriving the distinctness of a prefix that many sibling leaves share.
The information "this prefix is fine so far" is computed over and over and never retained.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct repetitions, and separating them is the whole insight.

1. **Doomed subtrees.** Once a prefix repeats a value, *every* completion of that prefix is
   invalid, yet the brute force enumerates all `n^(n−k)` of them. Summed over all invalid
   prefixes, that is the entire gap between `n^n` and `n!` — 45,936 of the 46,656 leaves at
   `n = 6` are unreachable-from-valid, i.e. 98.5% of the search.
2. **Re-derived prefix validity.** The `set()` test at each leaf rebuilds knowledge about the
   shared prefix that the parent already had. Sibling leaves under the same depth-5 node repeat
   almost the identical computation `n` times.

## What information do I wish I had?

> "At the moment I am about to place a value into the next slot, I wish I knew in `O(1)` whether
> that value is already sitting in my prefix."

If I knew that, I would simply never make the bad choice. The validity check moves from the
**leaf** to the **edge** — from "test the finished row" to "refuse the illegal step" — and every
node I ever visit is guaranteed to lie on a path to at least one real answer.

This is the general shape of every backtracking improvement: *generate-and-test* becomes
*test-while-generating*.

## What data structure or technique provides that?

A **`used` boolean array of length `n`**, indexed by position in `nums`, where `used[i]` means
"`nums[i]` is already in the current prefix". Testing is `used[i]`, `O(1)`. Marking and unmarking
are single assignments, `O(1)`. That is all the machinery required.

Why by *index* and not by value: because it costs the same and it is the version that extends to
duplicates. (With duplicates you keep the index mask and add a sibling-skip rule; a value-keyed
set would silently collapse equal values.) A `set` of used *values* would also work here given
distinctness, but hashing per step is strictly more expensive than a list index, and the array
generalises better.

There is a second, more economical realisation of the same idea, covered in section 21:
**partition the array in place by swapping**. Positions `[0, first)` hold the chosen prefix and
`[first, n)` hold the unchosen rest, so "unused" is encoded by *where an element sits* rather
than by a parallel array. Same pruning, no extra array — at the cost of scrambling the output
order and mutating the input during the recursion.

## What complexity does that remove?

- **Leaves: `n^n` → `n!`.** At `n = 6`, 46,656 → 720. Every leaf is now an output; **the search
  tree contains no dead ends at all.**
- **Per-node cost: `O(n)` set construction at each leaf → `O(1)` per edge.** The only remaining
  `O(n)` operation is the copy of a finished row, which is unavoidable — it is output.
- **Total: `Θ(n^n · n)` → `Θ(n · n!)`**, which equals the size of the required output. In other
  words the improvement takes us from "exponentially worse than the answer" to "the same size as
  the answer".

Counted exactly, the pruned tree has `Σ_{k=0}^{n} n!/(n−k)!` nodes (the number of ordered partial
arrangements) — I measured 16 nodes for `n = 3` and 1957 for `n = 6`, which matches `⌊e · n!⌋`
as the closed form predicts. So the internal overhead over the `n!` leaves is a factor of about
`e ≈ 2.718`: a constant, not a growth term.

---

# 7. Optimal Approach

## Core Idea

Depth-first search over *partial* arrangements. Keep one working list `current` and one boolean
array `used`. At each level, loop over all `n` indices; skip the ones already used; otherwise mark
the index, push its value, recurse one level deeper, then **undo both**. When `current` reaches
length `n`, append a copy to the result.

The undo is not bookkeeping hygiene — it is the mechanism that lets one working list represent
every branch of the tree in turn.

## Why This Works

Every permutation corresponds to exactly one root-to-leaf path in this tree: the path that picks
its elements in the order they appear in the permutation. The loop at each level tries *every*
still-available index, so no path is skipped; and because a path is determined by its sequence of
index choices, and the values at distinct indices are distinct, no two paths produce the same row.
Completeness and non-duplication both fall out of the same statement. Section 12 makes it precise.

## Invariant

Two invariants, both maintained at every point of the recursion:

**(A) Consistency.** At the moment `backtrack()` is entered, `current` holds the values
`nums[i]` for exactly those indices `i` with `used[i] == True`, in the order they were chosen —
so `len(current)` equals the number of `True` entries in `used`, and `current` never contains a
repeated index's value. All `n!` decisions are therefore made from an accurate picture of what
remains.

**(B) Restoration.** Every call leaves `current` and `used` **exactly as it found them**. The
`current.pop()` and `used[i] = False` after the recursive call undo, in the reverse order, the
`current.append(...)` and `used[i] = True` before it. This is what allows sibling iterations of
the `for` loop to start from an identical state, and it is why one shared mutable list can stand
in for the `n!` different rows without any of them interfering.

The consequence worth saying out loud: because `current` is continually mutated and then
restored, the list object appended at a leaf **must be a copy**. Appending `current` itself
stores a reference that will be emptied by the very next undo — the result would be `n!`
references to one list, which by the end is empty. I ran the aliasing bug for `[1, 2, 3]`: it
returns `[[], [], [], [], [], []]`, six references to the same object.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(nums)`. Create `result = []` (the output), `current = []` (the working row), and
   `used = [False] * n`.
2. Define `backtrack()`:
   1. If `len(current) == n`, every position is filled: append `current[:]` — a **copy** — to
      `result` and return.
   2. Otherwise, for `i` from `0` to `n - 1`:
      1. If `used[i]` is `True`, skip this index (`continue`).
      2. Set `used[i] = True` and append `nums[i]` to `current`. (Mark *before* recursing, so the
         deeper levels can see the choice.)
      3. Call `backtrack()`.
      4. Undo: `current.pop()` and `used[i] = False`.
3. Call `backtrack()` once and return `result`.

The two details carrying all the risk: the **copy** in step 2.1, and doing **both** undos in step
2.2.4 after — never before — the recursive call.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def permute(self, nums: List[int]) -> List[List[int]]:
        n = len(nums)
        result = []
        current = []
        used = [False] * n

        def backtrack() -> None:
            if len(current) == n:
                result.append(current[:])  # copy: current keeps mutating
                return

            for i in range(n):
                if used[i]:
                    continue
                used[i] = True
                current.append(nums[i])

                backtrack()

                current.pop()  # undo, in the exact reverse order
                used[i] = False

        backtrack()
        return result
```

---

# 10. Optimal Complexity

## Time Complexity

Count the nodes of the search tree. A node at depth `k` is a duplicate-free ordered choice of `k`
of the `n` indices, and there are `n!/(n−k)!` of those. So the total node count is

`Σ_{k=0}^{n} n!/(n−k)! = ⌊e · n!⌋` for `n >= 1`

— I measured this exactly: 16 nodes for `n = 3`, 1957 for `n = 6`, matching `⌊e·6!⌋ = 1957`.

Work per node:

- Each internal node runs the `for i in range(n)` loop, doing `O(1)` per index, so `O(n)`.
- Each of the `n!` leaves performs a copy of an `n`-element list: `O(n)`.

Total: `O(n) × Θ(n!) = **Θ(n · n!)**`. At `n = 6` that is roughly 4320 copied integers plus
about 12,000 loop steps — microseconds.

Two things worth stating precisely rather than hand-waving:

- The `e` factor is the internal-node overhead, and it is a **constant**, so the enumeration is
  within a constant factor of just printing the answer.
- The `O(n)` scan over `used` at every node can be avoided (keep an explicit list of remaining
  indices and swap-remove), but it does not change the asymptotics, because the `O(n)` copy at
  each leaf already forces `Θ(n · n!)`.

## Space Complexity

**`Θ(n)` auxiliary**: `current` (at most `n` entries), `used` (exactly `n` booleans), and a
recursion stack of depth at most `n + 1`. Nothing else scales.

The returned list is `Θ(n · n!)`, which is output, not working memory — but it is worth naming
explicitly, because for `n = 10` it would be 36 million integers and *that*, not the running time,
is what actually kills the approach. A generator (`yield`) version keeps the auxiliary space at
`Θ(n)` and never materialises the output at all; see section 20.

---

# 11. Why Is This Optimal?

Yes, with a clean and complete argument — this is one of the few problems where the lower bound
is airtight rather than intuitive.

**The output bound.** The function must return `n!` distinct lists of `n` integers each. Merely
writing those `n · n!` integers into memory costs `Ω(n · n!)` time. Our algorithm runs in
`Θ(n · n!)`. Therefore it is optimal **up to a constant factor**, and that constant is roughly
`e` (the ratio of tree nodes to leaves) plus the copy cost.

A sharper way to say it: after pruning, **every leaf of the search tree is an output row and every
output row is a leaf** — a bijection. There is no wasted exploration left to remove. The only
remaining slack is the internal nodes, and those are outnumbered by the leaves by a bounded
factor.

The honest qualifications:

- Constant factors can still be improved. The swap version (section 21) avoids the `used` array
  entirely, and Heap's algorithm generates each successive permutation with a *single* swap from
  the previous one, so it does `Θ(n!)` swaps plus `Θ(n · n!)` output copying — better constants,
  a much harder correctness argument, and no interviewer expects it.
- Optimality here is **for the task of listing them all**. If the real question were "how many
  permutations are there" (answer: `n!`, `O(1)`), "give me the k-th in lexicographic order"
  (`O(n²)` or `O(n log n)` with the factorial number system), or "give me a uniformly random one"
  (`O(n)` Fisher–Yates), then enumerating everything is catastrophically wrong. Recognising which
  question is being asked is more valuable than the enumeration itself.

---

# 12. Correctness Reasoning

Let `n = len(nums)` with all values distinct. Call a state *valid* if invariant (A) of section 7
holds: `current` is the list of `nums[i]` over exactly the indices with `used[i] == True`, in
choice order.

**1. Invariant (A) is maintained.** Initially `current = []` and no index is marked, so it holds.
In the loop body we set `used[i] = True` and append `nums[i]` together, which preserves the
correspondence, and the recursive call preserves it by induction. The undo removes exactly the
same pair. So (A) holds whenever `backtrack()` is entered or returns. ∎

**2. Invariant (B): every call restores the state it was given.** The body performs, per
iteration, `used[i] = True; current.append(nums[i]); backtrack(); current.pop(); used[i] = False`.
By induction the inner call restores its own state, so at `current.pop()` the list ends with
`nums[i]` (the element this iteration pushed), and the two undos cancel the two marks exactly.
Hence the state after an iteration equals the state before it, and by induction over the loop the
call as a whole is state-preserving. ∎ This is what makes sibling branches independent.

**3. Every emitted row is a permutation of `nums`.** Emission happens only when
`len(current) == n`. By (A), `current` lists the values of `n` distinct indices — that is all `n`
indices — each exactly once. So the row is a rearrangement of `nums`. ∎

**4. Every permutation is emitted.** Let `π = (nums[i₁], nums[i₂], …, nums[i_n])` be any
permutation, with `i₁, …, i_n` a distinct index sequence. Induct on depth: at depth 0 the loop
tries every `i`, including `i₁` (unused, since nothing is marked). At depth `k`, having chosen
`i₁…i_k`, the loop tries every index not yet used, and `i_{k+1}` is not among `i₁…i_k` because the
index sequence is distinct, so it is unused and therefore tried. By induction the path
`i₁ → i₂ → … → i_n` is followed to depth `n`, where `current` equals `π` and a copy is emitted. ∎

**5. No row is emitted twice.** Two distinct root-to-leaf paths differ at some first level `k`,
where they choose different indices `i ≠ j`. The values `nums[i] ≠ nums[j]` because the input is
distinct, so the two emitted rows differ at position `k`. Hence distinct paths give distinct rows,
and since each path emits once, the output has exactly `n!` rows with no repetition. ∎

**This step is exactly where the "distinct integers" guarantee is spent.** With duplicates, two
different indices can hold the same value, and step 5 collapses: `[1, 1, 2]` would emit
`[1, 1, 2]` twice (once for each way of ordering the two 1s). The repair is *Permutations II*:
sort the input, then inside the loop skip index `i` when `i > 0 and nums[i] == nums[i-1] and not
used[i-1]` — that is, allow equal values to be chosen only in left-to-right order, so each
multiset arrangement has exactly one representative path.

**6. Rows are independent objects.** `current[:]` allocates a fresh list per emission, so the
later `pop()` operations cannot reach it. I verified this directly: mutating `result[0][0]` after
the call leaves `result[1]` and `result[5]` untouched.

**7. Termination.** Each recursive call increases `len(current)` by one, and the base case fires
at `n`, so the depth is bounded by `n` and each level's loop is finite. ∎

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input (n = 1) | `[1]` → `[[1]]` | Returning `[]` or `[[]]`; a base case keyed on the loop variable rather than on `len(current)` | The first call already satisfies `len(current) == n` after one choice, emitting exactly one row |
| Two elements | `[0, 1]` → `[[0,1], [1,0]]` | Loop bounds that never revisit index 0 as a second choice | Every level loops over **all** `n` indices and filters by `used`, not by position |
| Aliasing on emit | `[1, 2, 3]` | `result.append(current)` instead of `current[:]` — measured output is `[[], [], [], [], [], []]`, six references to one list | The `[:]` snapshot is taken at emission time |
| Forgetting an undo | `[1, 2, 3]` | Omitting `used[i] = False` — measured output is a single row, `[[1, 2, 3]]`, because every index stays permanently consumed | Both undos run immediately after the recursive call returns |
| Negative values and zero | `[-10, 0, 10]` | Using a value as an array index, or `if not value` as a "not used" test — `0` is falsy | `used` is indexed by **position**, and the code never inspects a value's magnitude or sign |
| Maximum input (n = 6) | `[-10,-3,0,2,7,10]` → 720 rows | Believing the output must be deduplicated, or worrying about time | Distinct inputs give distinct rows automatically; 720 × 6 integers is trivial |
| Duplicate values (outside this problem's contract) | `[1, 1, 2]` | Emitting `[1,1,2]` twice — the `used` mask alone cannot tell the two 1s apart | Not handled by design; needs the sort + `not used[i-1]` skip rule of *Permutations II* |
| Empty input (outside the constraints) | `[]` | Returning `[]` when the convention is `[[]]` | The base case fires immediately and emits one empty row — verified as `[[]]` |
| Input must survive the call | `[3, 1, 2]` | The swap variant mutates `nums` during recursion | This version never writes to `nums` at all; the swap variant restores it before returning (also verified) |

---

# 14. Dry Run the Optimal Solution

`nums = [1, 2, 3]`. Columns show the state at each event; `used` is written as three flags in
index order.

| # | event | `current` | `used` | `result` so far |
| - | ----- | --------- | ------ | --------------- |
| 1 | enter, depth 0 | `[]` | `FFF` | — |
| 2 | choose i=0 (value 1) | `[1]` | `TFF` | — |
| 3 | choose i=1 (value 2) | `[1,2]` | `TTF` | — |
| 4 | choose i=2 (value 3) → **length 3, emit** | `[1,2,3]` | `TTT` | `[[1,2,3]]` |
| 5 | undo i=2, loop at depth 2 ends, undo i=1 | `[1]` | `TFF` | `[[1,2,3]]` |
| 6 | choose i=2 (value 3) | `[1,3]` | `TFT` | `[[1,2,3]]` |
| 7 | choose i=1 (value 2) → **emit** | `[1,3,2]` | `TTT` | `+ [1,3,2]` |
| 8 | unwind twice, then undo i=0 | `[]` | `FFF` | 2 rows |
| 9 | choose i=1 (value 2) | `[2]` | `FTF` | 2 rows |
| 10 | subtree under prefix `[2]` → **emits** `[2,1,3]`, `[2,3,1]` | `[]` | `FFF` | 4 rows |
| 11 | choose i=2 (value 3) | `[3]` | `FFT` | 4 rows |
| 12 | subtree under prefix `[3]` → **emits** `[3,1,2]`, `[3,2,1]` | `[]` | `FFF` | **6 rows** |

Final: `[[1,2,3], [1,3,2], [2,1,3], [2,3,1], [3,1,2], [3,2,1]]` — which is exactly LeetCode's
printed output for example 1, and it is in lexicographic order because the input happened to be
sorted (the loop always tries lower indices first).

Two things to read off the trace: at row 5 the state returns to `[1] / TFF`, identical to row 2 —
that is invariant (B), and it is what makes row 6 legal. And at rows 4 and 7 the emitted lists are
snapshots; if they were references, row 8's unwinding would empty both of them.

---

# 15. How I Would Explain This While Coding

> "The output has `n!` rows, so I can't beat factorial — I just have to avoid doing worse than
> factorial. The naive version is to fill each of the `n` slots with any of the `n` values and
> filter at the end, which is `n^n` and about 65 times too much work at `n = 6`.
>
> The waste is that I discover a repeat only at the leaf. So I'll check it at the moment of
> choosing instead: a `used` array of `n` booleans, indexed by position, telling me whether
> `nums[i]` is already in my prefix. Then at every level I loop over all indices, skip the used
> ones, take the rest.
>
> Standard backtracking shape: mark and push, recurse, then pop and unmark. Both of those undos
> have to happen after the recursive call, otherwise my sibling branches start from a corrupted
> state. And when the prefix reaches length `n` I append `current[:]`, not `current` — that's a
> copy, because `current` is the one list I keep mutating; if I appended the list itself I'd end
> up with `n!` references to the same object and it'd be empty by the time I return.
>
> Time is `Θ(n · n!)` — the tree has about `e · n!` nodes and each leaf copies `n` integers —
> which matches the size of the output, so it's optimal up to constants. Auxiliary space is
> `O(n)` for the prefix, the mask and the stack; the result list itself is the factorial part.
>
> One note: this relies on the values being distinct. With duplicates I'd sort first and add a
> skip rule so equal values are only ever chosen left to right."

---

# 16. How I Should Code It in an Interview

1. Write the three pieces of state on three lines — `result`, `current`, `used` — and say what
   each is for. Naming `used` by index (not by value) is worth one sentence.
2. Write the base case first: `if len(current) == n:` → append `current[:]` → `return`. Write the
   `[:]` *as you type the append*, and say "copy" out loud. Coming back to add it later is how it
   gets forgotten.
3. Write the loop `for i in range(n):` and the guard `if used[i]: continue` immediately.
4. Write the three-line mark/recurse/undo block with the recursive call visually separated —
   blank lines around it help you see that the undos mirror the marks.

Order-of-operations traps that actually bite here:

> **Append a snapshot, not the working list.** `result.append(current)` yields `n!` aliases of
> one list, which the unwinding empties: `[1,2,3]` produces `[[], [], [], [], [], []]`. Use
> `current[:]` (or `list(current)`).

> **Undo *after* the recursive call, and undo *both* things.** Dropping `used[i] = False` leaves
> every index permanently consumed, and the whole run returns a single row: `[[1, 2, 3]]`.
> Dropping `current.pop()` leaves the prefix growing forever and the base case never matches on
> the way back down.

> **Mark before recursing, not after.** The deeper levels read `used`; if you mark after the call
> returns, the child sees the index as free and places the same element twice.

> **Base case on `len(current) == n`, not on the loop index.** The loop index restarts at 0 at
> every level, so it says nothing about depth. If you prefer, pass `depth` as a parameter — but
> then be consistent, because mixing the two is a classic source of an off-by-one.

> **Do not add a "have I seen this row" set.** It is tempting insurance, but with distinct inputs
> it can never fire (section 12, step 5), and adding it signals that you have not convinced
> yourself the enumeration is duplicate-free.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 2, 3]
Expected: [[1,2,3],[1,3,2],[2,1,3],[2,3,1],[3,1,2],[3,2,1]] (any order, 6 rows)
The happy path. Catches the aliasing bug (you get six empty lists), catches a missing
used[i] = False (you get one row), and confirms the count is n! rather than n^n.
```

```text
nums = [1]
Expected: [[1]]
Minimum input. Catches a base case that never fires for n = 1, and catches returning [] or [[]]
instead of a one-row answer.
```

```text
nums = [0, 1]
Expected: [[0,1],[1,0]]
Contains 0. Catches any "is this slot filled?" test written as truthiness on the value, since 0
is falsy — a real bug if you track chosen values instead of chosen indices.
```

```text
nums = [-10, -3, 0, 2, 7, 10]
Expected: 720 rows, all distinct, each a rearrangement of the input
The constraint ceiling with negatives. Assert len(result) == 720 and len(set(map(tuple,
result))) == 720 — that pair of asserts catches both under-generation and duplicate generation
in one shot.
```

```text
nums = [3, 1, 2]  (unsorted input)
Expected: 6 rows; and nums itself must still be [3, 1, 2] afterwards
Catches an implementation that mutates the caller's array without restoring it — specifically
the swap variant with a missing swap-back, which also silently loses rows.
```

---

# 18. Common Interview Mistakes

- **Appending the working list instead of a copy.** The one bug everyone writes at least once.
  The symptom is spectacular and unmistakable: the right *number* of rows, all empty.
- **Forgetting `used[i] = False` on the way back up.** Output collapses to one row. Note the
  symmetry that prevents it: two marks going in, two undos coming out.
- **Undoing before recursing**, or marking after recursing — both corrupt what the child sees.
- **Tracking used *values* in a set rather than used *indices*.** It works for distinct integers
  but it is the version that breaks first when the follow-up adds duplicates, and it invites the
  falsy-zero bug if written carelessly.
- **Filtering at the leaf instead of pruning at the edge** — that is, writing the brute force and
  calling it backtracking. Backtracking is defined by the pruning; without it you have plain
  exhaustive generation.
- **Claiming `O(n!)` time.** Each of the `n!` rows costs `O(n)` to copy, so it is `Θ(n · n!)`.
  Interviewers do notice the missing factor, and the derivation (`e · n!` nodes, `O(n)` per leaf)
  is what shows you actually counted.
- **Not saying that the output size forces the complexity.** Without that sentence, an exponential
  answer looks like a failure to optimise rather than a proof that no better exists.
- **Reaching for `itertools.permutations`.** Fine for a sanity check — I used it as the oracle
  when validating this file — but as an interview answer it dodges the entire question. Mention it
  exists, then write the recursion.
- **Sorting "to be safe".** Unnecessary here (the rows may come in any order), and it is only
  meaningful for the *duplicates* variant, where sorting is what makes the skip rule work.

---

# 19. Pattern Recognition

## Main Pattern

**Backtracking**: depth-first search over partial solutions, where each step extends the partial
solution, recurses, and then undoes the extension. The defining feature is the *undo*, and the
thing that makes it efficient is *pruning at the edge* — refusing illegal extensions rather than
testing completed candidates.

## What clues should make me think of it?

- **"Return all …"** — all permutations, all subsets, all combinations, all valid parenthesisations,
  all paths. Any request for the complete set of solutions is an enumeration problem, and
  enumeration over a decision tree is backtracking.
- **Absurdly small constraints** (`n <= 6`, `n <= 8`, `n <= 15`). The bound tells you the intended
  complexity is exponential or factorial. Reading the bound *first* saves you from hunting for a
  polynomial algorithm that does not exist.
- **The answer is a sequence of choices, each constrained by earlier choices.** If choices were
  independent, a product/`itertools`-style loop nest would do; the coupling ("can't reuse an
  element") is what needs the mask and the undo.
- **The constraint is checkable on a prefix.** That is what makes pruning possible. When validity
  can only be judged on a complete candidate, backtracking degenerates into brute force.

## When should I NOT use this pattern?

- **When you only need a count, not the list.** Counting is usually a closed form or a DP — here
  it is just `n!`, computed in `O(n)`. Never enumerate to count.
- **When you need one specific element of the enumeration.** The k-th permutation in lexicographic
  order comes straight from the factorial number system in `O(n²)`, with no search. The *next*
  permutation is an `O(n)` in-place scan (LeetCode 31). A *random* permutation is Fisher–Yates in
  `O(n)`.
- **When `n` is large.** At `n = 13` the output exceeds 6 billion numbers. If the problem still
  makes sense at that size, it is asking a different question.
- **When subproblems repeat and only an optimum is needed.** Then it is dynamic programming or
  branch-and-bound, not full enumeration — e.g. travelling salesman is a permutation search, but
  the `O(2ⁿ·n²)` bitmask DP beats enumerating `n!` tours precisely because it merges states that
  the backtracking tree keeps separate.

## Related pattern

Same skeleton, different constraint at the edge: **Subsets** (problem 30) — include or exclude
each element, `2ⁿ` leaves, no `used` array because the choice is binary; **Letter Combinations of
a Phone Number** (problem 22) — a Cartesian product, so no pruning is needed at all and every leaf
is valid by construction; **Combination Sum** — prune when the running total exceeds the target;
**N-Queens** — prune on column and diagonal conflicts. Learning to see all four as "the same
recursion with a different `if` inside the loop" is worth more than memorising any of them
individually. The direct sequel here is **Permutations II** (LeetCode 47), which keeps everything
and adds one skip condition to handle duplicates.

---

# 20. Interview Follow-Ups

**"What if the input has duplicates?"**
Sort `nums` first, then inside the loop skip index `i` when
`i > 0 and nums[i] == nums[i - 1] and not used[i - 1]`. The rule says: among a run of equal
values, you may only take the next one if its left neighbour is already taken — so each distinct
multiset arrangement has exactly one generating path. Complexity becomes `Θ(n · (number of
distinct arrangements))` = `Θ(n · n!/(m₁!·m₂!·…))` for multiplicities `mᵢ`.

**"Give me only the k-th permutation in lexicographic order."**
Do not enumerate. With `n` elements sorted, the first element is determined by
`k // (n-1)!` — each choice of first element accounts for `(n-1)!` permutations — then recurse on
the remainder with `k % (n-1)!`. That is the factorial number system, `O(n²)` with a list
(`O(n log n)` with an order-statistic tree). This is LeetCode 60.

**"Give me the *next* permutation, in place."**
LeetCode 31: scan from the right for the first `i` with `nums[i] < nums[i+1]`, find the rightmost
`j > i` with `nums[j] > nums[i]`, swap, then reverse the suffix after `i`. `O(n)` time, `O(1)`
space. Repeatedly applying it from the sorted array is an alternative way to list all
permutations in lexicographic order with `O(1)` extra space.

**"Can you avoid storing all `n!` results?"**
Turn the function into a generator: `yield current[:]` at the base case and `yield from
backtrack()` in the loop. Auxiliary space drops to `Θ(n)` and the caller can stop early. This is
the answer to "what if `n` were 12" — the *time* is still hopeless if you consume them all, but
the memory ceases to be the binding constraint.

**"Do it iteratively."**
Two options. Build up level by level: start from `[[]]`, and for each round, insert the next
element into every position of every existing partial row (`n!` rows, `n` insert points, `O(n)`
per copy — same `Θ(n · n!)`). Or use Heap's algorithm, which emits each permutation from the
previous one with a single swap; it is the fastest known constant factor and the least obvious to
prove correct.

**"Generate a single uniformly random permutation."**
Fisher–Yates: for `i` from `n−1` down to `1`, swap `nums[i]` with `nums[randint(0, i)]`. `O(n)`
time, `O(1)` space, exactly uniform. Worth knowing because interviewers like contrasting it with
the naive "shuffle by random swaps", which is *not* uniform.

**"Permutations of a string?"**
Identical algorithm on a list of characters, with `"".join(...)` at emission. If characters repeat
— which they usually do in strings — you need the duplicates rule above.

---

# 21. Alternative Optimal Approach

**In-place swapping, no `used` array.**

```python
from typing import List


class Solution:
    def permute(self, nums: List[int]) -> List[List[int]]:
        n = len(nums)
        result = []

        def backtrack(first: int) -> None:
            if first == n:
                result.append(nums[:])
                return

            for i in range(first, n):
                nums[first], nums[i] = nums[i], nums[first]
                backtrack(first + 1)
                nums[first], nums[i] = nums[i], nums[first]  # swap back

        backtrack(0)
        return result
```

The idea is a re-encoding of the same state: positions `[0, first)` hold the prefix that has
already been fixed, and `[first, n)` hold the elements still available. "Unused" is expressed by
*where an element sits*, so the `used` array and the separate `current` list both disappear —
`nums` plays all three roles.

- Time: **`Θ(n · n!)`**, identical — the same tree, the same copy cost per leaf.
- Space: **`Θ(n)`** for the recursion stack only; no `used`, no `current`. A genuine constant-factor
  saving, not an asymptotic one.

Tradeoffs worth naming:

- **The output order changes.** For `[1,2,3]` this emits
  `[1,2,3], [1,3,2], [2,1,3], [2,3,1], [3,2,1], [3,1,2]` — the last two are swapped relative to
  the `used[]` version, because swapping scrambles the tail of the array as it goes. Both are
  accepted ("any order"), but if lexicographic output is ever required, the `used[]` version gives
  it for free on sorted input and this one does not.
- **It mutates the caller's array** during the recursion. It restores it fully by the end (I
  verified that), but a missing swap-back is both a correctness bug and an invisible side effect
  — measured on `[1,2,3]`, dropping the restore yields six rows of which only four are distinct,
  with `[2,1,3]` and `[2,3,1]` missing entirely and `[1,2,3]`/`[1,3,2]` repeated.
- **It does not extend cleanly to duplicates.** The `Permutations II` skip rule relies on
  comparing `nums[i]` with `nums[i-1]` in a *sorted* array, and swapping destroys the sortedness
  as it descends. The usual repair is a per-level `set` of values already tried at this position,
  which costs back the memory the swap trick saved.

Which to present: the `used[]` version, because the invariant is easier to state and it is the one
that generalises. Mention the swap version as the space-tighter variant, and be ready to write it
if the interviewer asks for `O(1)` auxiliary space beyond the recursion.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Backtracking — DFS over partial arrangements, mark / recurse / undo
**Brute Force:** Generate all `n^n` length-`n` sequences, keep the ones with no repeated value
**Brute Time:** `Θ(n^n · n)` — 46,656 leaves to find 720 answers at `n = 6` (64.8× waste)
**Bottleneck:** Validity is tested at the leaf, so entire doomed subtrees (any prefix with a
repeat) are fully explored
**Key Insight:** Move the test from the leaf to the edge — a `used[]` mask makes "is this value
already in my prefix?" `O(1)`, so every leaf reached is a real answer
**Optimal Algorithm:** Loop all `n` indices, skip used ones, mark + append, recurse, then pop +
unmark; emit `current[:]` when the prefix hits length `n`
**Optimal Time:** `Θ(n · n!)` — `⌊e·n!⌋` tree nodes (1957 at `n = 6`), `O(n)` copy per leaf
**Optimal Space:** `Θ(n)` auxiliary (prefix + mask + stack); the output itself is `Θ(n · n!)`
**Invariant:** `current` holds exactly the values whose indices are marked in `used`, and every
call restores both to the state it received
**Main Edge Case:** `n = 1` → `[[1]]`; and `0` in the input, which breaks any truthiness-based
"is it used" test
**Main Coding Trap:** `result.append(current[:])` — appending `current` itself gives `n!` aliases
of one list, and the unwinding empties all of them

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files, no
notebooks. I checked by title ("Permutations"), by LeetCode slug (`permutations`), by normalised
filename (`permutations`, `049_*`) and by the neighbouring variants (`permutations_ii`,
`permutation_sequence`); nothing matched.

If an implementation appears later, four checks decide whether it is the version worth keeping:
(a) does it append `current[:]` rather than `current` — the aliasing bug is invisible in the code
and obvious in the output; (b) does it undo **both** the mask and the prefix after the recursive
call; (c) does it prune at the edge (`if used[i]: continue`) rather than filtering completed rows,
which is the difference between `Θ(n·n!)` and `Θ(n^n·n)`; and (d) does the complexity comment say
`Θ(n · n!)` rather than `O(n!)` — the missing `n` factor is the copy cost of the output.
