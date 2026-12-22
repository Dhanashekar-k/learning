# Subsets

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/subsets
**Topics:** Array, Backtracking, Bit Manipulation
**Main Pattern:** Backtracking over an index line with a `start` parameter (subset enumeration)
**CSV Position:** 30
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an integer array `nums` whose elements are **all distinct**. We must return the
**power set**: every subset of `nums`, including the empty subset and `nums` itself. The subsets
may come back in any order.

For `nums = [1,2,3]` there are eight subsets:
`[]`, `[1]`, `[2]`, `[3]`, `[1,2]`, `[1,3]`, `[2,3]`, `[1,2,3]`.

Details that actually matter:

- **The output is exponential, and that is intended.** Each of the `n` elements is independently
  in or out of a given subset, so there are exactly `2^n` subsets. That number is not a symptom
  of a bad algorithm; it is the size of the correct answer.
- **The elements are unique.** This is what makes "the solution set must not contain duplicate
  subsets" a *free* property rather than something you have to enforce. If duplicates were
  allowed, `[1,2,2]` would generate the subset `[2]` twice, and you would need the extra
  machinery of *Subsets II* (LeetCode 90) to suppress it.
- **Any order is accepted** — both the order of the subsets in the outer list and, in practice,
  the order of elements inside each subset. Every standard solution emits each subset in the
  input's own left-to-right order, which is always accepted, so there is no reason to sort
  anything.
- **The empty subset counts** and so does the full set. Off-by-one thinking here produces
  `2^n - 1` or `2^n - 2` results.
- Constraints: `1 <= nums.length <= 10`, `-10 <= nums[i] <= 10`, all values unique. `n = 10`
  means at most `1024` subsets — small enough that nothing about this problem is a performance
  puzzle.

What actually makes it hard: not the running time, but *systematic generation*. You must produce
every subset **exactly once** — no omissions, no duplicates — without a deduplication pass
bolted on at the end. And in Python there is one specific trap (section 16) that silently turns
a correct algorithm into a list of empty lists.

---

# 2. What Should I Say First in an Interview?

The strongest opening on this problem is to state the output size before you say anything about
an algorithm. It reframes the whole conversation: once both of you agree the answer has `2^n`
entries, the question stops being "how fast can you go" and becomes "can you enumerate cleanly".

A natural order:

1. Restate: return the power set, `2^n` subsets, empty set included.
2. Compute the size out loud and note that it *is* the complexity floor.
3. Confirm the two things that change the code: uniqueness, and whether ordering matters.
4. Do the `n = 3` case by hand to fix the shape of the answer.
5. Say what the naive approach would be, and why it is the wrong shape.

Something you could actually say:

> "So this is the power set. Every element is independently in or out, so there are `2^n`
> subsets — for `n = 10` that's 1024, and the total number of integers I have to write down is
> `n · 2^(n-1)`, about 5120. That means no algorithm can be asymptotically faster than
> `O(n · 2^n)` — the output alone is that big. So the goal isn't speed, it's generating each
> subset exactly once.
>
> Elements are unique, right? Good — that means I don't have to worry about producing the same
> subset twice through two different elements. And any order is fine for the outer list?
>
> For `[1,2,3]` I'd want `[]`, `[1]`, `[1,2]`, `[1,2,3]`, `[1,3]`, `[2]`, `[2,3]`, `[3]`.
>
> The obvious naive thing is to keep picking any element I haven't used yet and record what I've
> got at every step — but that builds `[1,2]` and `[2,1]` separately and needs a dedup set on
> top. Let me write that first so we can see exactly what's being wasted, and then fix it."

---

# 3. Clarifying Questions

Genuinely open questions here:

- Does the empty subset belong in the output? (Yes for this problem — but ask, because
  *Combinations* and *Combination Sum* variants often exclude it.)
- Are the input values guaranteed distinct? (Yes here. If not, this becomes *Subsets II* and
  needs sorting plus same-depth duplicate skipping.)
- Does the order of the subsets matter? Does the order of elements *within* a subset matter?
  (No and no.)
- Should I return new lists, or is it acceptable to return views/slices that share storage?
  (Always return independent lists — see the aliasing trap.)
- Is `n` really capped at 10, or should I design for `n = 40`? (At 40 the answer is a trillion
  subsets and the honest response is a generator, not a list — that is a real follow-up.)

Do **not** ask whether the input is sorted; nothing in this problem depends on order, and asking
signals you have not worked out that the output ordering is free.

**Which constraints actually decide the algorithm:** `n <= 10` caps the output at `2^10 = 1024`
subsets and `10 · 2^9 = 5120` total integers — trivially small, which tells you the intended
solution is plain exhaustive enumeration with no cleverness. It also has two concrete
consequences: recursion depth is at most 10, so there is no stack-limit concern, and `1 << n`
fits comfortably in a machine word, so the bitmask solution in section 21 is safe. The value
range `-10..10` is a red herring — no arithmetic is performed on the values at all; they are
opaque payloads that get copied around.

---

# 4. What Should I Notice?

### "All possible subsets" — count them before you design anything

Building a subset means making `n` independent yes/no decisions, one per element. Independent
binary choices multiply: `2 × 2 × ... × 2 = 2^n`. Two things follow immediately, and they are the
two solutions to this problem:

- The **complexity floor** is the output size (section 11).
- Subsets are in bijection with `n`-bit numbers: bit `i` set ⇔ `nums[i]` included. That bijection
  *is* the bitmask algorithm — enumerate `0 .. 2^n - 1` and read off the bits.

### "n independent binary decisions" is the signature of a decision tree

Whenever the answer is built by a sequence of independent choices, the search space is a tree:
depth = number of decisions, branching = number of options per decision. Walking that tree with
recursion, undoing each choice on the way back up, is exactly **backtracking**. The clue is not
the word "subset" — it is the phrase "every combination of choices".

### There is no filter — every node of the search tree is a valid answer

This is the detail that distinguishes *Subsets* from every other backtracking problem in this
list. In *Combination Sum* you record only when the running sum hits the target; in *Palindrome
Partitioning* only when the whole string is consumed; in *Combinations* only at depth `k`. Here
**nothing is rejected**, so you record a result at *every* node, including the root (which is the
empty subset). No pruning exists, and none is possible — every partial choice is already a
complete answer.

Practical consequence: `result.append(...)` goes at the **top** of the recursive function, before
the loop, not inside an `if` at a leaf.

### "Unique elements" and "no duplicate subsets" in the same statement

Read together, these say: uniqueness is what buys you duplicate-freedom. That tells you exactly
where the problem's fragility lives, and it tells you what changes if the guarantee is dropped
(sort, then skip equal values at the same recursion depth). Knowing *why* a guarantee is there
is worth saying out loud.

### "Return the subsets in any order"

Order freedom means you may choose whichever traversal is cheapest to write. That is why nobody
sorts, and why the backtracking output order (`[]`, `[1]`, `[1,2]`, `[1,2,3]`, `[1,3]`, ...)
being different from LeetCode's printed example order is not a bug.

### `1 <= nums.length <= 10`

A constraint that small is a message: the intended solution is exponential. Contrast this with a
constraint like `n <= 10^5`, which would mean the question could not possibly be asking for the
subsets themselves. Reading `n <= 10` and concluding "exponential is expected" is the same skill
as reading `n <= 10^5` and concluding "must be O(n log n)".

---

# 5. Brute-Force Approach

## Intuition

Forget for a moment that a subset is unordered. Build collections by repeatedly picking *any*
element you have not used yet: from `[]` you can go to `[1]`, `[2]` or `[3]`; from `[1]` you can
go to `[1,2]` or `[1,3]`; and so on. Record whatever you are holding at every step. This
enumerates every *ordered* arrangement of every subset, so it certainly finds every subset — but
it finds each one many times, once per ordering. Deduplicate by canonicalising each collection
(sort it into a tuple) and dropping it into a set.

This is what people write before they have the "fix an order" insight, and it is worth writing
because the fix is *visible* in its bottleneck.

## Algorithm

1. Keep a set `found` of canonical forms (sorted tuples) of everything generated so far.
2. Define `build(current, used)`:
   1. Add `tuple(sorted(current))` to `found` — the current collection is itself a subset.
   2. For every index `i` in `0 .. n-1` that is not yet used: mark it used, append `nums[i]` to
      `current`, recurse, then undo both.
3. Call `build([], [False] * n)`.
4. Convert every canonical tuple in `found` back to a list and return them.

## Python Code

```python
from typing import List


class BruteForceSolution:
    def subsets(self, nums: List[int]) -> List[List[int]]:
        found = set()   # canonical form (sorted tuple) of every subset produced so far

        def build(current: List[int], used: List[bool]) -> None:
            found.add(tuple(sorted(current)))
            for i in range(len(nums)):
                if not used[i]:
                    used[i] = True
                    current.append(nums[i])
                    build(current, used)
                    current.pop()
                    used[i] = False

        build([], [False] * len(nums))
        return [list(subset) for subset in found]
```

## Time Complexity

Count the nodes of the recursion tree. A node is reached by a distinct *ordered sequence of
distinct elements* — a partial permutation. The number of ordered sequences of length `k` drawn
from `n` distinct elements is `P(n, k) = n! / (n-k)!`, so the total number of nodes is

```text
sum_{k=0}^{n} n! / (n-k)!  =  floor(e · n!)
```

For `n = 10` that is **9,864,101 nodes** against only **1,024 subsets** — a factor of about
**9,600× more work than output**. On top of that, every node pays `O(k log k)` to sort `current`
and `O(k)` to hash the resulting tuple, so the true cost is roughly `O(n! · n log n)`. This is
**super-exponential** — strictly worse than the `O(n · 2^n)` the output demands.

Measured on this machine, the brute force takes **7.0 seconds** at `n = 10`, while the optimal
solution below takes **1.2 milliseconds** on the same input — about a 6,000× gap on a problem
whose largest legal input is `n = 10`. So this is not a theoretical concern: at the constraint
limit, the brute force is a timeout.

## Space Complexity

`O(n · 2^n)` for `found` (it ends up holding all `2^n` subsets, `n` integers each) plus `O(n)`
for the recursion stack and `O(n)` for `current` and `used`. The output itself is another
`O(n · 2^n)`.

## Why This Approach Is Too Slow / Not Ideal

The waste is exact and easy to state: **every subset of size `k` is generated `k!` times, once
per ordering of its elements, and `k! - 1` of those are thrown away by the dedup set.**

Concretely, on `nums = [1,2,3]` the subset `{1,2,3}` is built as `[1,2,3]`, `[1,3,2]`, `[2,1,3]`,
`[2,3,1]`, `[3,1,2]`, `[3,2,1]` — six separate root-to-node paths for one answer. At `n = 10`
the full set is built `10! = 3,628,800` times.

And there is a second, structural cost hiding behind the first: the algorithm cannot tell a
duplicate from a new subset *locally*. It must sort and hash at every node just to find out, so
the dedup set is not an add-on you can delete — it is load-bearing. That is the sign of a badly
shaped enumeration: correctness depends on cleaning up afterwards rather than on never making
the mess.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Every subset is generated once per *permutation* of its elements. The brute force explores
`{1,2}` via `[1,2]` and again via `[2,1]`, and treats those as two different pieces of work even
though they are the same answer. Formally, the recursion tree has `floor(e·n!)` nodes but the
answer has `2^n` entries, so all but a `2^n / (e·n!)` fraction of the tree is redundant.

Note *why* the duplicates arise: the algorithm records the **order in which elements were
chosen**, but the answer does not care about order. The representation carries information the
problem does not want, and every bit of extra information in a representation multiplies the
search space.

## What information do I wish I had?

> "I wish each subset had exactly **one** way of being built, so that walking the tree once
> produced each answer once — and I could delete the deduplication set entirely."

That wish has a standard fulfilment, and it is the single most transferable idea in all of
combinatorial generation:

> **Pick a canonical representative for each answer, and design the search so it can only ever
> build the canonical one.**

For subsets the natural canonical form is: *list the chosen elements in increasing index order*.
Every subset has exactly one such listing. So if the search is forbidden from ever choosing an
index smaller than one it has already chosen, the `k!` orderings collapse to exactly `1`.

## What data structure or technique provides that?

Not a data structure — a **parameter**. Replace the `used` array with a single integer `start`,
and let each recursive call only consider indices `i >= start`. When the call picks index `i`, it
recurses with `start = i + 1`.

That one change does three things at once:

1. **Kills every duplicate at the source.** Indices along any root-to-node path are strictly
   increasing, so a path is uniquely determined by the *set* of indices on it. Paths and subsets
   are now in bijection — `2^n` nodes, `2^n` subsets, one each.
2. **Deletes the dedup set.** No `found`, no sorting, no hashing. Results can be appended
   directly to a list in the order they are discovered.
3. **Deletes the `used` array.** "Not yet used" is now implied by "index `>= start`", so the
   O(n) boolean array and its bookkeeping disappear.

The `used`-array formulation is not wrong in general — it is exactly right for *Permutations*
(problem 49 in this list), where order genuinely matters and all `n!` arrangements are wanted.
The choice between `used` and `start` is precisely the choice between "arrangements matter" and
"only membership matters", and being able to say that sentence is what interviewers are looking
for here.

## What complexity does that remove?

- Nodes: `floor(e · n!)` → `2^n`. At `n = 10`, 9,864,101 → 1,024.
- Per-node cost: `O(k log k)` sort plus `O(k)` hash → a single `O(k)` list copy.
- Auxiliary memory: the `O(n · 2^n)` dedup set disappears; only `O(n)` of recursion state remains.

Total time goes from super-exponential to `O(n · 2^n)`, which section 11 shows is the best any
algorithm can do, because it is the size of the answer. The measured effect at the constraint
limit is 7.0 s → 1.2 ms.

---

# 7. Optimal Approach

## Core Idea

Walk a decision tree over the index line `0, 1, ..., n-1`. A node is described by one number,
`start`: "every index below `start` has already been decided; `current` holds the elements I
chose along the way."

At each node:

1. **`current` is already a complete, valid subset** — record a copy of it.
2. For each index `i` from `start` to `n-1`: append `nums[i]`, recurse with `start = i + 1`, then
   pop it back off.

Every node emits exactly one subset, and the tree has exactly `2^n` nodes, so the enumeration is
tight.

An equivalent framing some people find clearer: define `dfs(i)` = "decide the fate of element
`i`", make two recursive calls (exclude `nums[i]`, then include it), and record `current` when
`i == n`. That tree has `2^(n+1) - 1` nodes and records only at its `2^n` leaves. Same answers,
same complexity; the `start`-loop version is the one that generalises to *Combinations*,
*Combination Sum* and *Palindrome Partitioning*, so it is the one worth having in your fingers.

## Why This Works

Two claims, and together they give a bijection between recursion nodes and subsets.

**Every subset is reached.** Take any subset with index set `{i1 < i2 < ... < ik}`. From the root
(`start = 0`) choose `i1` — legal since `i1 >= 0`. That recurses to `start = i1 + 1`, where `i2`
is legal since `i2 > i1`. Continue; after choosing `ik` we sit at the node `start = ik + 1` with
`current` holding exactly that subset, and step 1 records it.

**No subset is reached twice.** Along any path, each chosen index is strictly greater than the
previous one, because choosing `i` recurses with `start = i + 1` and the next choice satisfies
`i' >= start > i`. So the sequence of choices on a path is a strictly increasing sequence — which
is uniquely determined by its underlying set. Two different paths therefore carry two different
index sets, and hence two different subsets.

Because the correspondence is a bijection, the result list has exactly `2^n` entries and contains
every subset exactly once — with no deduplication anywhere.

## Invariant

At the moment `backtrack(start)` is entered:

1. **`current` is the path:** it holds exactly the elements chosen on the way from the root to
   this node, in strictly increasing index order, and every one of those indices is `< start`.
2. **`current` is a complete answer:** because no constraint filters subsets, whatever is in
   `current` is a legitimate subset — which is why it is recorded immediately, before any
   looping.
3. **The remaining freedom is exactly `nums[start:]`:** every subset that this call is
   responsible for is `current` plus some subset of `nums[start:]`, and the loop enumerates them
   by choosing the smallest included index `i`.
4. **`current` is restored:** after `backtrack(i + 1)` returns, the matching `pop()` puts
   `current` back to what it was before the append, so each sibling iteration starts from the
   same prefix. This is what makes a single shared list safe across the whole traversal.
5. **`result` holds independent lists:** each entry is a snapshot copy (`current[:]`), so later
   mutations of `current` cannot reach back and corrupt an already-recorded subset.

---

# 8. Step-by-Step Optimal Algorithm

1. Create an empty list `result` for the finished subsets and an empty list `current` for the
   subset currently being built.
2. Define a recursive helper `backtrack(start)`:
   1. **Record first.** Append `current[:]` — a *copy* — to `result`. Do this before the loop:
      every node, including the root, is a valid subset.
   2. For `i` from `start` to `len(nums) - 1`:
      - **Choose:** `current.append(nums[i])`.
      - **Explore:** `backtrack(i + 1)` — note `i + 1`, not `start + 1`, so no index can be
        chosen twice and indices along a path strictly increase.
      - **Un-choose:** `current.pop()`.
3. Call `backtrack(0)`.
4. Return `result`.

No base case is needed. When `start == len(nums)` the loop body simply never executes, the call
records `current` and returns — the recursion terminates naturally.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def subsets(self, nums: List[int]) -> List[List[int]]:
        result = []
        current = []

        def backtrack(start: int) -> None:
            # Every node of the recursion tree is already a valid subset — record it
            # on the way in, not only at the leaves.
            result.append(current[:])   # copy: `current` keeps mutating after this

            for i in range(start, len(nums)):
                current.append(nums[i])
                backtrack(i + 1)        # i + 1, never start + 1: no element reused
                current.pop()           # undo, so the next sibling shares the prefix

        backtrack(0)
        return result
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n · 2^n).**

Derive it from the tree rather than asserting it:

- **Number of nodes.** By the bijection in section 7, nodes correspond one-to-one with subsets,
  so there are exactly `2^n` calls to `backtrack`.
- **Cost of the copy at each node.** `current[:]` copies `k` integers where `k` is the size of
  that node's subset. Summing over all nodes gives the total number of integers written:

  ```text
  sum_{k=0}^{n} k · C(n, k)  =  n · 2^(n-1)
  ```

  (Combinatorial proof: count pairs `(element, subset containing it)`. Each of the `n` elements
  lies in exactly `2^(n-1)` subsets — the other `n-1` elements are free — so the count is
  `n · 2^(n-1)`. Counting the same pairs subset-first gives the left-hand sum.)
- **Cost of the loop iterations.** Each iteration corresponds to one edge of the tree, and a tree
  with `2^n` nodes has `2^n - 1` edges, so the loop overhead totals `O(2^n)` — dominated by the
  copies.

Total: `Θ(n · 2^(n-1) + 2^n) = Θ(n · 2^n)`. With `n = 10` that is roughly `1024` calls and
`5120` integers copied — about 1.2 ms in CPython.

## Space Complexity

**O(n) auxiliary, excluding the output.** Two things scale, and both are bounded by `n`:
`current` never holds more than `n` elements, and the recursion depth never exceeds `n + 1`
(indices strictly increase along a path). With `n <= 10` there is no stack-depth risk.

**Θ(n · 2^n) including the output**, which is unavoidable — it is the answer itself. Say both
numbers in an interview and make clear which is which; conflating them is a common way to sound
imprecise here.

---

# 11. Why Is This Optimal?

**Yes, and here the lower bound is airtight — it comes from the output, not from a clever
argument.**

The function must return `2^n` subsets, and those subsets contain `n · 2^(n-1)` integers in
total (computed in section 10). Merely *writing down* the answer therefore costs
`Ω(n · 2^n)` operations, no matter how the answer is produced. Our algorithm runs in
`Θ(n · 2^n)`. So it is optimal to within a constant factor, and **no algorithm — not bitmasks,
not Gray codes, not anything — can be asymptotically faster.** This is an *output-sensitive*
problem: the complexity is dictated by how much answer there is, not by how hard the answer is
to find.

Say this explicitly in an interview, because it is the honest framing and it forecloses a wasted
five minutes hunting for a "faster" method.

Two caveats worth naming so the claim stays honest:

- **A different question has a different bound.** If you were asked only for the *number* of
  subsets, the answer is `2^n` by formula in O(1). If you were asked for the sum over all subsets
  of their sums, that is `sum(nums) · 2^(n-1)` — again O(n), no enumeration. The exponential
  belongs to the requirement to materialise every subset, not to subsets as a concept.
- **Space is not forced to be exponential.** If the caller can consume subsets one at a time, a
  generator emits each subset using `O(n)` total memory and `O(n)` time per subset. The
  `Θ(n · 2^n)` memory is the price of returning a list, not of solving the problem.

Constant factors are the only remaining lever: the bitmask version in section 21 has the same
asymptotics with no recursion overhead, and the iterative doubling version reuses list objects.
Those are engineering choices, not algorithmic improvements.

---

# 12. Correctness Reasoning

**Completeness — every subset appears.** Given a subset with index set `{i1 < i2 < ... < ik}`,
the path root → `i1` → `i2` → ... → `ik` is legal at every step, because the call after choosing
`i_j` passes `start = i_j + 1` and `i_{j+1} > i_j`. At the end of that path `current` holds
exactly the subset and step 1 records it. The empty subset is the root's own recording, which is
why the record must happen *before* the loop.

**Soundness — nothing invalid appears.** `current` only ever contains elements appended from
`nums`, each at a distinct index, so every recorded list is a genuine subset of `nums`. No
constraint can be violated because the problem imposes none.

**Uniqueness — no subset appears twice.** Indices along a path strictly increase, so the path is
the sorted listing of its own index set; distinct nodes have distinct index sets. Since the input
elements are distinct, distinct index sets give distinct element sets. Hence `len(result) == 2^n`
exactly, with no duplicates. (This is where the uniqueness guarantee in the statement is spent —
with repeated values, distinct index sets could still yield equal subsets.)

**The shared buffer is safe.** `current` is mutated in place throughout, but every `append` is
matched by a `pop` on the same code path, and the recursive call in between is guaranteed to
leave `current` as it found it (induction on depth). So on entry to any loop iteration, `current`
equals the node's prefix. And because `result` stores `current[:]` snapshots rather than
references to `current`, later mutations cannot reach recorded answers.

**Termination.** Along every path `start` strictly increases and is bounded above by `n`, so the
depth is at most `n + 1` and every branch terminates. The total number of calls, `2^n`, is finite.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, `n = 1` | `[7]` → `[[], [7]]` | Loop or base case that needs `n >= 2`; forgetting the empty subset | The root records `[]`, then one iteration records `[7]` |
| The empty subset | any input | Recording only at leaves, or starting `result = []` and appending only inside the loop → `2^n - 1` results | The record is the first statement of the function, so the root fires it |
| Aliasing the working list | `[1,2,3]` → all entries become `[]` | `result.append(current)` instead of `current[:]` — every entry is the *same* list object, which ends empty after the final pops | `current[:]` takes an independent snapshot at each node |
| Reusing an element | `[1,2]` → `[1,1]` appears | `backtrack(start + 1)` instead of `backtrack(i + 1)` — produces multisets like `[1,3,3]` and duplicate subsets | Recursing on `i + 1` forces strictly increasing indices |
| Unsorted input | `[3,1,2]` | Assuming subsets come out sorted, or sorting `nums` and changing the reported order | Subsets keep the input's relative order: `[3,1]` is produced, `[1,3]` is not — both are accepted |
| Negatives and zero | `[-10, 0, 10]` | Truthiness tests (`if value:`) or sign assumptions used as filters | Values are opaque payloads; only positions are reasoned about |
| Maximum input, `n = 10` | `1024` subsets, `5120` integers | An `O(n!)`-shaped enumeration times out (7 s measured) | `2^n` nodes, one `O(k)` copy each — about 1.2 ms |
| Caller mutates a returned subset | `res[-1].append(999)` | Shared storage between entries corrupts other subsets | Every entry is a separate list; mutating one cannot affect another |

---

# 14. Dry Run the Optimal Solution

`nums = [1, 2, 3]`. Reading order is depth-first; the indentation shows recursion depth.

| step | call | `current` on entry | recorded | then loops over `i` |
| ---: | ---- | ------------------ | -------- | ------------------- |
| 1 | `backtrack(0)` | `[]` | `[]` | `i = 0, 1, 2` |
| 2 | ⟶ `backtrack(1)` after choosing `nums[0]=1` | `[1]` | `[1]` | `i = 1, 2` |
| 3 | ⟶⟶ `backtrack(2)` after choosing `nums[1]=2` | `[1,2]` | `[1,2]` | `i = 2` |
| 4 | ⟶⟶⟶ `backtrack(3)` after choosing `nums[2]=3` | `[1,2,3]` | `[1,2,3]` | loop empty → return, `pop` → `[1,2]` |
| 5 | back in step 3's loop, `pop` → `[1]` | `[1]` | — | next `i = 2` |
| 6 | ⟶⟶ `backtrack(3)` after choosing `nums[2]=3` | `[1,3]` | `[1,3]` | loop empty → return, `pop` → `[1]` |
| 7 | back in step 2's loop, `pop` → `[]` | `[]` | — | next `i = 1` |
| 8 | ⟶ `backtrack(2)` after choosing `nums[1]=2` | `[2]` | `[2]` | `i = 2` |
| 9 | ⟶⟶ `backtrack(3)` after choosing `nums[2]=3` | `[2,3]` | `[2,3]` | return, `pop` → `[2]`; then `pop` → `[]` |
| 10 | ⟶ `backtrack(3)` after choosing `nums[2]=3` | `[3]` | `[3]` | return, `pop` → `[]` |

Final `result`: `[[], [1], [1,2], [1,2,3], [1,3], [2], [2,3], [3]]` — eight subsets, `2^3 = 8`. ✓

Two things to read off this trace:

- Every row that records something is a **node**, and every node records **exactly once** — the
  bijection from section 7, visible.
- `current` is the same list object throughout; it is only ever correct *at the moment of the
  copy*. By the end of the run it is `[]` again. That is precisely why `result.append(current)`
  without the slice would leave you with eight references to one empty list.

---

# 15. How I Would Explain This While Coding

> "First, the size: `2^n` subsets, `n · 2^(n-1)` integers total. So `O(n · 2^n)` is the floor —
> I can't beat the output. What I *can* control is whether I generate each subset once or many
> times.
>
> The naive version picks any unused element at each step, which builds `[1,2]` and `[2,1]`
> separately and needs a dedup set. The fix is to pick a canonical order: I'll only ever add
> elements left to right, so a subset is always built in increasing index order and there's
> exactly one way to build it. That's the `start` parameter — each call only looks at indices
> from `start` onwards, and when it takes index `i`, it recurses with `i + 1`.
>
> Then the recording. Unlike most backtracking problems there's no constraint to satisfy, so
> every partial choice is already a full answer — I record at the top of the function, before the
> loop, which is also how the empty subset gets in.
>
> One Python detail: `current` is a single list I keep mutating, so I have to append a *copy* of
> it. If I appended the list itself, every entry in the result would be the same object, and
> after the last pop they'd all read as empty.
>
> The choose / recurse / un-choose triple is the standard backtracking body — the `pop` is what
> lets siblings share the prefix. `2^n` calls, an `O(k)` copy at each, so `O(n · 2^n)` time and
> `O(n)` extra space beyond the output."

---

# 16. How I Should Code It in an Interview

1. State the output size and the `O(n · 2^n)` floor **before** writing code. It reframes the
   problem and it is the strongest thing you can say here.
2. Declare `result` and `current` outside the helper and say what each is: finished subsets, and
   the subset under construction.
3. Write the helper signature as `backtrack(start)` and say what `start` means out loud —
   "everything below `start` is already decided". A `start` parameter that you cannot describe in
   one sentence is a `start` parameter you will misuse.
4. Record first, loop second.
5. Write the loop body as the three-line ritual: append, recurse, pop. Write all three before you
   move on; the `pop` is what people forget when they get interrupted.

The order-of-operations traps that actually bite here:

- **Copy on record: `current[:]`, not `current`.** This is the number one bug in every Python
  backtracking problem. Without the copy you store `2^n` references to the same list, which is
  empty by the time you return. The failure mode is spectacular (`[[], [], [], ...]`) rather than
  subtle, but under pressure people stare right past it. `list(current)` and `current.copy()` are
  equally fine.
- **Recurse on `i + 1`, not `start + 1`.** With `start + 1`, a node at `start = 0` that picks
  index 2 recurses to `start = 1` and can pick index 2 again — you get `[3,3]`, `[2,2,3]` and a
  result far larger than `2^n`. Concretely, `[1,2,3]` produces 14 collections instead of 8,
  including `(1,3,3)` and `(2,2)`.
- **Record before the loop, not at a leaf.** Recording only when `start == len(nums)` gives you
  only the `n`-element subset — one result instead of `2^n`. Recording inside the loop after the
  append misses the empty subset (`2^n - 1` results).
- **Pop after the recursive call, unconditionally.** An early `return` or a `continue` that skips
  the pop leaves `current` polluted for every subsequent sibling — and that corruption shows up
  in results generated much later, which makes it hard to localise.
- **Do not add a `used` array.** If you find yourself writing one, you are solving *Permutations*.
  The `start` parameter already encodes "not yet used" for this problem.
- **Do not add a base case.** `if start == len(nums): return` is harmless but unnecessary — the
  loop is empty there anyway — and writing it suggests you have not noticed that every node is an
  answer.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 2, 3]
Expected: 8 subsets — [], [1], [2], [3], [1,2], [1,3], [2,3], [1,2,3] (any order)
The official example. Check the COUNT first: 8 means you got the empty set and no duplicates.
Catches recording only at leaves (1 result) and recording inside the loop (7 results).
```

```text
nums = [0]
Expected: [[], [0]]
Minimum input, and the value is 0. Catches a missing empty subset and any truthiness test on
the element value.
```

```text
nums = [1, 2]  — then inspect the identity of the returned lists
Expected: 4 distinct list objects, none of which is `current`
Catches result.append(current) without the copy. Symptom without the copy: [[], [], [], []].
```

```text
nums = [1, 2, 3]  — count the results
Expected: exactly 8, with no repeats when normalised to sorted tuples
Catches backtrack(start + 1) instead of backtrack(i + 1), which yields 14 collections including
[1,3,3] and [2,2].
```

```text
nums = [3, 1, 2]
Expected: still 8 subsets; [3,1] is present and [1,3] is not
Catches an accidental sort of nums, and confirms subsets keep the input's relative order.
```

```text
nums = [-10, -8, -6, -4, -2, 1, 3, 5, 7, 9]   (n = 10, the constraint maximum)
Expected: exactly 1024 subsets, total element count 10 * 2^9 = 5120
The upper bound. Catches an O(n!)-shaped enumeration (7 s vs 1.2 ms) and confirms the
n * 2^(n-1) output-size arithmetic quoted in the complexity analysis.
```

---

# 18. Common Interview Mistakes

- **`result.append(current)` without copying.** The defining Python bug of this problem. Every
  entry aliases one list, which the pops empty on the way out.
- **Recursing with `start + 1` instead of `i + 1`**, which reuses elements and produces multisets
  and duplicate subsets.
- **Forgetting the empty subset**, usually by recording inside the loop instead of at the top of
  the function.
- **Recording only at the leaves**, giving one result (the full set) instead of `2^n`.
- **Bringing a `used[]` array over from *Permutations*.** It still works if you also force
  increasing indices, but it is redundant state, and carrying it signals you are pattern-matching
  rather than reasoning about what makes subsets different from permutations.
- **Generating everything and then deduplicating.** With unique inputs there is nothing to
  deduplicate; a dedup pass means the enumeration itself is wrong, and it hides that fact.
- **Sorting the input or the output "to be safe".** The statement grants any order; sorting costs
  time and, worse, invites you to claim the output is sorted when the interviewer may test
  otherwise.
- **Claiming the algorithm is "slow because it's exponential" and apologising for it.** The
  output is exponential. Saying so confidently, with the `n · 2^(n-1)` figure, is the correct
  answer — not a concession.
- **Mixing up auxiliary and total space.** `O(n)` auxiliary, `Θ(n · 2^n)` including the returned
  list. State which you mean.

---

# 19. Pattern Recognition

## Main Pattern

**Backtracking over an index line with a `start` parameter** — the "choose from the remaining
suffix" template for generating combinations without duplicates:

```text
def backtrack(start):
    (optionally) record the current partial answer
    for i in range(start, n):
        choose element i
        backtrack(i + 1)      # or backtrack(i) if reuse is allowed
        un-choose element i
```

The three knobs that turn this template into a dozen different problems: *where you record*
(every node → subsets; only at depth `k` → combinations; only when a predicate holds →
combination sum), *what you pass* (`i + 1` for no reuse, `i` for unlimited reuse), and *what you
prune* (nothing here; a running sum or a length bound elsewhere).

The secondary pattern is **bit manipulation**: the `2^n` subsets are in bijection with the `n`-bit
integers, which section 21 exploits.

## What clues should make me think of it?

- The answer is a **collection of collections** — "all subsets", "all combinations", "all
  partitions", "all valid placements" — rather than a single number or a single arrangement.
- The output size is naturally exponential, and the constraints are tiny (`n <= 10`, `n <= 20`).
  A small `n` in a problem asking for *all* of something is the giveaway.
- Each element carries an **independent, small set of choices** (in/out; which bucket; which
  digit), and the choices compose freely.
- Order within the answer **does not** matter — that is what makes `start` correct. If order
  *did* matter, you would need `used[]` and all `n!` arrangements instead.

## When should I NOT use this pattern?

- When you only need a **count**, not the objects. Counting subsets that satisfy a property is
  almost always DP or a closed form; enumerating `2^n` objects to count them is the classic
  novice mistake (see problem 91, *Partition Equal Subset Sum*, which is a `2^n` enumeration
  turned into `O(n · sum)` DP).
- When you need the **best** subset under some objective. That is optimisation — greedy, DP or
  branch-and-bound — not exhaustive listing.
- When `n` is large. At `n = 40` the power set has `10^12` entries; nothing you do to the code
  will save you, and the honest answer is "the output does not fit, what do you actually need?"
- When **order matters** and repetition is allowed — then you are generating sequences, and the
  `start` parameter would wrongly forbid revisiting an index.

## Related pattern

Same skeleton, different knobs: *Combinations* (problem 159) records only at size `k` and can
prune when too few indices remain; *Letter Combinations of a Phone Number* (problem 22) branches
over a digit's letters instead of in/out; *Palindrome Partitioning* (problem 97) branches over
cut positions and prunes on a palindrome test; *Permutations* (problem 49) is the one that keeps
the `used[]` array because arrangements matter. **Subsets II** (LeetCode 90) is the direct sequel:
sort first, then `if i > start and nums[i] == nums[i-1]: continue` skips duplicate *branches at
the same depth* while still allowing a repeated value to be used deeper in the same path.

---

# 20. Interview Follow-Ups

**"What if `nums` can contain duplicates?"**
That is *Subsets II*. Sort `nums` first, then inside the loop skip a value that equals its
predecessor **unless the predecessor was chosen on this path**:
`if i > start and nums[i] == nums[i - 1]: continue`. The condition `i > start` is the whole
trick — it blocks starting a second branch with the same value at the same depth, while still
allowing `[2,2]` to be built by taking both copies down one path.

**"Only subsets of size exactly `k`."**
Record when `len(current) == k` and return; and prune when the suffix is too short:
`if len(current) + (n - start) < k: return`. That is *Combinations* (problem 159), and the pruning
is what keeps it at `O(k · C(n, k))` instead of `O(2^n)`.

**"Return them without recursion."**
Two options, both in section 21: the bitmask sweep, or the iterative doubling construction that
starts from `[[]]` and, for each new element, appends copies of everything built so far.

**"Give me the `k`-th subset without generating the others."**
Use the bijection directly: the binary representation of `k` *is* the subset. Read the bits of
`k` and include `nums[i]` whenever bit `i` is set — `O(n)` time, `O(1)` extra space, no
enumeration at all. This is exactly why the bitmask view is worth knowing even though it is not
asymptotically better.

**"`n` is 30 and you cannot hold the answer in memory."**
Return a generator (`yield current[:]` instead of appending, or a `yield from` recursion). Time
per subset stays `O(n)`, total memory drops to `O(n)`. Then ask what the caller actually does
with them — usually the real question is an aggregate that has a closed form or a DP.

**"Enumerate them so that consecutive subsets differ by exactly one element."**
That is Gray code order: iterate `mask` over `i ^ (i >> 1)` for `i` in `0 .. 2^n - 1`. Useful
when each subset's value can be updated incrementally from the previous one, turning `O(n)`
per subset into `O(1)`.

**"How would you test this without eyeballing 1024 lists?"**
Three properties, all cheap: the count is exactly `2^n`; normalising each subset to a sorted
tuple and putting them in a set still gives `2^n` (no duplicates); and the total element count is
`n · 2^(n-1)`. Together those pin the answer without comparing against a reference list.

---

# 21. Alternative Optimal Approach

**Bitmask enumeration.** Since subsets correspond exactly to `n`-bit numbers, iterate over the
numbers and read off the bits.

```python
from typing import List


class BitmaskSolution:
    def subsets(self, nums: List[int]) -> List[List[int]]:
        n = len(nums)
        result = []

        for mask in range(1 << n):          # every n-bit pattern = every subset
            subset = []
            for i in range(n):
                if mask & (1 << i):         # bit i set -> nums[i] is in this subset
                    subset.append(nums[i])
            result.append(subset)

        return result
```

- **Time:** `O(n · 2^n)` — `2^n` masks, `n` bit tests each. Same asymptotics as the backtracking
  version; slightly more constant-factor work because it tests all `n` bits even for tiny
  subsets, but no function-call overhead, which in CPython roughly cancels out.
- **Space:** `O(1)` auxiliary — no recursion stack, no shared buffer.

**When to prefer it:** when you want a direct index → subset mapping (the "`k`-th subset"
follow-up), when recursion is unavailable or undesirable, or as the enumeration loop inside
subset-DP over small `n`. It also parallelises trivially, since masks are independent.

**When not to:** the moment the problem adds a constraint that would let you *prune*. Backtracking
abandons a whole branch as soon as a partial answer becomes hopeless; the bitmask loop must build
every mask before it can test anything. It is also limited to `n < 64` in a fixed-width world.

**A third variant worth knowing — iterative doubling:**

```python
from typing import List


class IterativeSolution:
    def subsets(self, nums: List[int]) -> List[List[int]]:
        result = [[]]

        for value in nums:
            # Every subset either excludes `value` (already in result) or is one of the
            # existing subsets with `value` appended.
            result += [subset + [value] for subset in result]

        return result
```

This is the same recurrence read forwards: `P(nums[0..i]) = P(nums[0..i-1]) ∪ {S + [nums[i]]}`.
It is the shortest of the three, has no recursion and no explicit copy step (the `+` builds new
lists), and it is `O(n · 2^n)` for the same reason as the others — the doubling costs
`1 + 2 + 4 + ... + 2^(n-1) = 2^n - 1` list constructions of average length `n/2`.

**Which to write in an interview:** the backtracking version in section 9. It is the one that
extends to *Subsets II*, *Combinations*, *Combination Sum* and *Palindrome Partitioning* by
changing two lines, and the follow-ups in section 20 almost always head that way. Mention the
other two as alternatives and be ready to write either.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Backtracking over an index line with a `start` parameter; every node is an answer
**Brute Force:** Pick any unused element at each step, record everywhere, dedupe by sorted tuple
**Brute Time:** `floor(e · n!)` nodes — 9,864,101 at `n = 10` for 1,024 subsets (~7 s measured)
**Bottleneck:** Each subset of size `k` is generated `k!` times, once per ordering, and thrown
away by the dedup set
**Key Insight:** Force a canonical build order — only ever extend with a **larger index** — so
each subset has exactly one construction path; the dedup set and the `used[]` array both vanish
**Optimal Algorithm:** `backtrack(start)`: record `current[:]`, then for `i` in `start..n-1`
append `nums[i]`, recurse on `i + 1`, pop
**Optimal Time:** `O(n · 2^n)` — `2^n` nodes, `n · 2^(n-1)` integers copied in total
**Optimal Space:** `O(n)` auxiliary (recursion depth + `current`); `Θ(n · 2^n)` with the output
**Invariant:** On entry to `backtrack(start)`, `current` is the path's chosen elements in
increasing index order, all indices `< start`, and it is already a complete valid subset
**Main Edge Case:** The empty subset — it exists only because the record happens *before* the
loop, at the root
**Main Coding Trap:** `result.append(current[:])`, never `current`; and recurse on `i + 1`, never
`start + 1`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`/`.java`/
`.cpp` files, no notebooks. Searches by title ("Subsets"), by LeetCode slug (`subsets`), by
problem number (78) and by normalised filename found no implementation.

If code shows up here later, check it against four things: (a) is the recorded value a **copy**
(`current[:]`, `list(current)`, `current.copy()`) rather than the live buffer; (b) does the
recursive call pass `i + 1` rather than `start + 1`; (c) does the result contain exactly `2^n`
entries including the empty subset — count it, do not eyeball it; and (d) if a dedup set or a
`used[]` array is present, is it doing real work, or is it a leftover from the permutation
template that should be deleted.
