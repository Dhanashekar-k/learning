# Next Greater Element I

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/next-greater-element-i
**Topics:** Array, Hash Table, Stack, Monotonic Stack
**Main Pattern:** Monotonic decreasing stack — one pass over `nums2` builds a value → next-greater map, then O(1) lookups
**CSV Position:** 94
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Two arrays. `nums2` is the world; `nums1` is a list of queries, and every value in `nums1` is
guaranteed to appear in `nums2`. For each query value, find where it sits in `nums2`, then scan
**rightwards from that position** and report the **first** element strictly greater than it.
Report `-1` if there is none. The output has one entry per element of `nums1`, in `nums1`'s order.

Details that actually matter:

- **"Next greater" is positional, not by value.** It is the first larger element *to the right*
  in `nums2` — not the smallest value larger than `x`, and not the maximum of the suffix. On
  `nums2 = [1, 3, 4, 2]` the answer for 1 is **3**, not 4, even though 4 is bigger.
- **"Greater" is strict.** An equal value does not qualify. Here it never matters, because —
- **All values are unique**, in both arrays. The constraint says so explicitly. This is the fact
  that makes the whole solution shape legal (section 6), and it is the first thing to say out
  loud.
- **`nums1` is a subset of `nums2`**, so `nums2.index(value)` always succeeds — no "not found"
  case.
- The answer array follows `nums1`'s ordering, which may be nothing like `nums2`'s.
- Constraints: `1 <= len(nums1) <= len(nums2) <= 1000`, `0 <= nums1[i], nums2[i] <= 10^4`.
- Values are non-negative, so a real answer is always `>= 1` (it must exceed a value `>= 0`).
  That means `-1` is an unambiguous sentinel and can never collide with a genuine answer.
- The follow-up explicitly asks for **O(len(nums1) + len(nums2))**, which is the tell that the
  intended solution precomputes rather than searching per query.

What makes it interesting despite the EASY tag: the naive solution re-derives the same
information once per query, and the fix — a monotonic stack — is a genuinely non-obvious
technique that shows up everywhere afterwards (daily temperatures, stock spans, largest
rectangle in a histogram, trapping rain water). This problem is where you learn it, so it is
worth learning properly rather than memorising the six lines.

---

# 2. What Should I Say First in an Interview?

A natural order: restate, emphasising that "next greater" means positionally-next, not
value-next; call out the uniqueness guarantee immediately, because it changes what data structure
is legal; separate the problem into "answer the question for every element of `nums2`" plus "look
up the answers", since that decoupling is the whole solution; then give the naive cost and the
target.

Something you could actually say:

> "So for each value in `nums1` I find it in `nums2` and walk right until I see something bigger
> — the first one, not the biggest one. And I should note the guarantee that all values are
> distinct and `nums1` is a subset of `nums2`, because that means I can index things by value
> rather than by position, which I couldn't otherwise.
>
> The obvious version is: per query, find the position (a linear scan) and then scan right
> (another linear scan) — O(m·n), about 10⁶ operations here, which would actually pass. But the
> follow-up asks for O(m + n), and there's an obvious structural reason to want it: the queries
> don't interact, so I'm re-deriving facts about `nums2` once per query. I'd rather compute the
> next-greater element for *every* position of `nums2` in one pass and then answer each query by
> lookup. Let me start with the brute force and then work out how to get that one pass."

---

# 3. Clarifying Questions

- **Is "greater" strict, or does an equal value count?** (Strict. It happens not to matter under
  the uniqueness guarantee, but the answer changes the comparison operator, and it matters
  enormously in the follow-up where duplicates are allowed.)
- Are the values really distinct in *both* arrays, or only within each one? (Both — and this is
  what licenses a value-keyed map.)
- Is `nums1` guaranteed to be a subset of `nums2`, or should I handle a query that is missing?
- Should the output be values or positions? (Values.)
- Can `nums1` contain the same query twice? (Not under the uniqueness constraint — but if it
  could, a precomputed map handles it for free while a per-query scan repeats work.)
- Are negative values possible? (Not here: `0 <= nums[i]`. Worth confirming, because it is what
  makes `-1` a safe sentinel.)

**Which constraints actually decide the algorithm.** `n <= 1000` means the O(m·n) brute force is
about `10^6` operations and would pass comfortably — so the constraint is *not* what forces the
stack. What forces it is the stated follow-up, O(m + n). The constraint that genuinely shapes the
solution is **uniqueness**: it is the reason a `value → answer` dictionary is well-defined. Values
bounded by `10^4` would even allow an array indexed by value instead of a hash map, which is a
nice micro-optimisation to mention but not a different algorithm. And `0 <= value` guarantees a
real answer is at least 1, so `-1` cannot be confused with one.

---

# 4. What Should I Notice?

### The queries are independent, and they all ask about the same array

Nothing in `nums1` affects `nums2`. Every query is a question about a fixed structure, so the
work naturally splits into **precompute once, answer many**. Whenever you see "for each of these
`m` things, look something up in this one fixed structure of size `n`", the shape to aim for is
`O(n)` preprocessing plus `O(1)` per query, and the only question is whether the preprocessing is
possible in linear time. That reframing is the whole problem, and it is worth stating before you
know what the preprocessing looks like.

### "The first greater element to the right" is asked of every position, not just some

Once you decide to precompute, you are solving a strictly larger problem: *next greater element
for every index of `nums2`*. That is LeetCode 739 / 503 territory, and it is a well-defined
standalone task. Recognising that the harder-looking generalisation is the easier thing to
compute — because it can be done in one sweep — is the interesting move here.

### The answer for a position is decided by a *later* position, so scanning left to right leaves debts

Reading `nums2` forwards, an element cannot be answered when you meet it; it has to wait for
something bigger. So the natural data structure is a collection of **pending, unanswered
elements**, and the question becomes: what order do they get answered in, and how many can be
pending at once?

### Uniqueness is what makes a value-keyed map legal

The plan is "map each value to its answer". That only works if a value has exactly one answer.
Take `nums2 = [2, 5, 2, 1]`: the 2 at index 0 has next greater 5, while the 2 at index 2 has
none. A dictionary keyed on the value 2 cannot hold both. So the uniqueness guarantee is not
decoration — it is the precondition for the entire approach, and if the interviewer removes it,
the map must be keyed on **index** and `nums1`'s queries become ambiguous. Say this before you
write the dictionary, not after.

### Values fit in `[0, 10^4]`

Small enough that the map could be a plain list of length 10001 indexed by value, trading the
hash constant for a fixed array. Same asymptotics; worth one sentence, not a rewrite.

---

# 5. Brute-Force Approach

## Intuition

Answer each query independently and literally: find the query value's position in `nums2` with a
linear scan, then walk right from there and return the first element that is bigger. If the walk
falls off the end, the answer is `-1`.

## Algorithm

1. For each `value` in `nums1`:
2. &nbsp;&nbsp;Find `position` = the index of `value` in `nums2` (linear scan).
3. &nbsp;&nbsp;Set `greater = -1`.
4. &nbsp;&nbsp;For `k` from `position + 1` to the end: if `nums2[k] > value`, set
   `greater = nums2[k]` and stop.
5. &nbsp;&nbsp;Append `greater` to the answer.
6. Return the answer.

## Python Code

```python
from typing import List


class Solution:
    def nextGreaterElement(self, nums1: List[int], nums2: List[int]) -> List[int]:
        answer = []

        for value in nums1:
            position = nums2.index(value)          # where this value sits in nums2
            greater = -1
            for k in range(position + 1, len(nums2)):
                if nums2[k] > value:
                    greater = nums2[k]
                    break
            answer.append(greater)

        return answer
```

## Time Complexity

Let `m = len(nums1)` and `n = len(nums2)`. For each of the `m` queries we do two linear passes
over `nums2` in the worst case: `nums2.index(value)` is O(n), and the rightward walk is O(n) when
the answer is far away or absent. So the total is **O(m · n)**.

The worst case is real, not hypothetical: take `nums2` strictly decreasing, e.g.
`[1000, 999, …, 1]`, and `nums1` equal to it. Then every query's rightward walk runs to the end of
the array and returns `-1`, so the work is `Θ(n²)` — about `10^6` element comparisons at
`n = m = 1000`. That passes here, but the follow-up rules it out.

## Space Complexity

**O(1)** auxiliary. Two loop variables and the output list, which is output rather than scratch.

## Why This Approach Is Too Slow / Not Ideal

Two distinct pieces of repeated work, and they need different fixes:

1. **The position lookup.** `nums2.index(value)` re-scans `nums2` from the start on every query.
   Nothing about `nums2` changed between queries — we are recomputing a fixed fact `m` times.
2. **The rightward walk.** More importantly, the walks **overlap heavily**. On a decreasing
   `nums2`, the query at index 0 walks over positions `1 … n-1`, the query at index 1 walks over
   `2 … n-1`, and so on. Each walk rediscovers, from scratch, that a long run of elements is too
   small — a fact the previous walk had already established.

The second is the interesting one. The first is fixed by a dictionary in one line; the second
needs an idea.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

**The rightward walks re-traverse the same suffixes.** Concretely on
`nums2 = [5, 4, 3, 2, 1, 9]`: the walk for 5 examines 4, 3, 2, 1, then finds 9. The walk for 4
examines 3, 2, 1, then finds 9. The walk for 3 examines 2, 1, then 9. Every walk re-establishes
that the same descending run is too small, and then all of them find the *same* element 9. Five
walks, `4 + 3 + 2 + 1 + 0 = 10` comparisons, to discover five answers that a single sweep can
produce with five comparisons.

Notice what the descending run has in common: **each of those elements is still waiting for an
answer, and they are waiting in a very particular order.** 5 is waiting, 4 is waiting behind it,
3 behind that. The moment 9 arrives, all of them are answered *at once*, and — this is the key
property — they are answered in the reverse order of arrival: 1 first, then 2, 3, 4, 5. Most
recently added, first answered.

## What information do I wish I had?

> "As I scan `nums2` left to right, I wish I could keep exactly the elements that are still
> unanswered, in an order that lets me hand out answers cheaply when a big element arrives — and
> I want each element to leave the collection permanently the moment it is answered."

Two properties are being asked for, and both need justifying rather than asserting:

**Property A — an element that finds its next greater is finished forever.** The question "what
is the first element to my right that exceeds me?" has exactly one answer. Once found, that
element never needs to be reconsidered: no later element can be *earlier* than the one just
found, so nothing can displace it. So an element is written to the answer map exactly once and
then vanishes from the pending collection. This is what makes the total work linear — every
element is retired once and never revisited.

**Property B — the pending elements are always in decreasing order.** Suppose two elements are
still pending, `a` earlier than `b`. If `b > a`, then `b` would have answered `a` when it
arrived, so `a` would not be pending. Contradiction. Hence every pending element is strictly
greater than every pending element after it: the pending collection, read from oldest to newest,
is **strictly decreasing**.

Property B is what makes the retirement cheap. When a new value `v` arrives, the pending elements
it answers are exactly the ones smaller than `v` — and by B those are precisely a *contiguous
block at the newest end*. So we do not have to search the collection; we peel from one end and
stop at the first element that is `>= v`, knowing everything behind it is even larger.

## What data structure or technique provides that?

A **stack** — last in, first out — holding the pending values, which by Property B is
automatically a **monotonic decreasing stack**. The algorithm falls out:

```text
for each value in nums2:
    while the stack is non-empty and its top is smaller than value:
        that top element's answer is value   -> record it and pop
    push value
```

Everything left on the stack at the end never met a larger element, so its answer is `-1`.

Then the second waste — the position lookup — is fixed by the same structure: instead of
recording answers by position, record them in a dictionary **keyed by value**, which is legal
precisely because the values are unique (section 4). The query phase becomes
`next_greater.get(value, -1)` per element of `nums1`, using `.get` with a default so that the
elements still stranded on the stack need no separate cleanup pass.

Why a stack and not a queue: the answering order is newest-first. A queue would hand out the
oldest pending element first, but the oldest pending element is the *largest*, and the arriving
value is least likely to exceed it. LIFO is not a stylistic choice here — it is dictated by
Property B.

## What complexity does that remove?

The inner `while` looks like it could make this quadratic, but count operations globally rather
than per iteration: **each element of `nums2` is pushed exactly once and popped at most once**,
so pushes plus pops are bounded by `2n` over the entire run, no matter how the values are
arranged. Each loop iteration also performs at most one failed comparison (the one that stops the
`while`), adding at most `n` more. That is the amortized argument, and it is worth giving in
exactly that form — "total operations, not per-step operations" — because it is the argument that
transfers to every other monotonic-stack problem.

```text
time    O(m · n)   →   O(m + n)
space   O(1)       →   O(n)      (map + stack)
```

The verification script measures this: on a strictly decreasing `nums2` of 1000 elements there
are 1000 pushes and 0 pops; on a strictly increasing one, 1000 pushes and 999 pops; on a
decreasing run followed by one huge value, 1001 pushes and 1000 pops — a single element popping a
thousand others, which is precisely the case that *looks* quadratic and is not, because those
thousand elements are never touched again.

---

# 7. Optimal Approach

## Core Idea

Two phases. **Phase 1:** one left-to-right sweep of `nums2` with a stack of values that have not
yet found a larger element to their right; each arriving value pops and answers everything
smaller than itself, then joins the stack. Record answers in a dictionary keyed by value.
**Phase 2:** map each element of `nums1` through that dictionary, defaulting to `-1`.

## Why This Works

The sweep answers each element of `nums2` at exactly the right moment. An element is popped by
the first arriving value that exceeds it, and "first arriving" means "leftmost to its right",
which is the definition asked for. Elements never popped are exactly those with no larger element
to their right, and `.get(value, -1)` reports them correctly without a separate pass.

Keying the dictionary by value is sound only because `nums2` has distinct values, so each value
denotes exactly one position and therefore has exactly one answer.

## Invariant

**After processing each element of `nums2`, and at the top of every iteration:**

> The stack holds exactly those values seen so far that have not yet met a larger value to their
> right, in the order they were seen, and reading it from bottom to top it is **strictly
> decreasing**. `next_greater` holds an entry for exactly those values that have already met one,
> and each entry is the first larger value to that value's right.

Both halves are maintained by the loop body: the `while` pops precisely the pending values that
this arrival exceeds (and by monotonicity they form a contiguous block at the top), recording
each one's answer; the push then adds the arrival, which is smaller than whatever remains below
it — because the `while` stopped exactly when the top was `>=` the arrival — so strict decrease is
preserved. The verification script asserts the strictly-decreasing property after every single
push across thousands of random arrays.

---

# 8. Step-by-Step Optimal Algorithm

1. Create an empty dictionary `next_greater` mapping a value of `nums2` to its answer, and an
   empty list `waiting` used as a stack.
2. For each `value` in `nums2`, in order:
   1. While `waiting` is non-empty **and** `waiting[-1] < value`: pop the top and record
      `next_greater[popped] = value`. This can pop several elements in one iteration, or none.
   2. Push `value` onto `waiting`.
3. After the sweep, whatever remains in `waiting` never found a larger element. Do **not** iterate
   over it — instead handle it at lookup time with a default.
4. Build the result by mapping each element of `nums1` through `next_greater.get(value, -1)`, in
   `nums1`'s order.
5. Return that list.

The comparison in step 2.1 must be on the stack top versus the current value, and it must pop
while the top is *smaller* — popping while the top is *larger* builds an increasing stack and
answers the wrong question.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def nextGreaterElement(self, nums1: List[int], nums2: List[int]) -> List[int]:
        next_greater = {}   # value in nums2 -> the first larger value to its right
        waiting = []        # values still unanswered, decreasing from bottom to top

        for value in nums2:
            # Every waiting value smaller than this one has just found its answer,
            # and an element that finds its answer is finished forever.
            while waiting and waiting[-1] < value:
                next_greater[waiting.pop()] = value
            waiting.append(value)

        # Whatever is still waiting never met a larger value to its right.
        return [next_greater.get(value, -1) for value in nums1]
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n + m)** where `n = len(nums2)` and `m = len(nums1)`.

Derived by counting operations globally. The `for` loop runs `n` times, and each iteration does
one push, so there are exactly `n` pushes over the whole run. Every pop removes an element that
was pushed and it is never pushed again, so there are **at most `n` pops in total** — not per
iteration. Each iteration additionally performs at most one comparison that *fails* (the one that
terminates its `while`), giving at most `n` more comparisons. Total stack work is therefore
bounded by `3n`, so the sweep is O(n) even though a single iteration can pop many elements. This
is an **amortized** bound: the inner `while` is not O(1) per iteration, but the sum over all
iterations is O(n).

Phase 2 is `m` dictionary lookups at expected O(1) each, so O(m). Total **O(n + m)**, which is
exactly the follow-up's requirement. Building the result list is O(m) output.

The one honest caveat: dictionary operations are expected O(1), not worst case. Since the values
are bounded by `10^4`, you can make it worst-case O(1) by replacing the dictionary with a list of
length 10001 indexed by value — same asymptotics, no hashing assumption.

## Space Complexity

**O(n)** auxiliary. The dictionary holds at most one entry per value of `nums2`, and the stack
holds at most `n` values — both maxima are reached on a strictly decreasing `nums2` followed by
one larger element (`n` entries in the map) and on a strictly decreasing `nums2` (`n` on the
stack). The output list of length `m` is output, not scratch. No recursion.

---

# 11. Why Is This Optimal?

**Time is optimal, with a straightforward lower-bound argument.** Any correct algorithm must read
every element of `nums1` — each contributes an independent output entry — so `Ω(m)`. It must also
read essentially all of `nums2`: if it never examined `nums2[k]`, an adversary could change that
entry from a value smaller than every query to a value larger than all of them, altering some
query's answer without the algorithm noticing. So `Ω(n + m)` reads are necessary, and this
algorithm is O(n + m).

**Space is not forced to be O(n)**, and it is worth being precise about that. The brute force
achieves O(1) auxiliary at O(m·n) time. So the O(n) map and stack are the price of linear time,
not a lower bound. There is no known way to get O(n + m) time with O(1) extra space here.

**A caveat on the constraints.** At `n = 1000` the brute force is around `10^6` operations and
would pass LeetCode. So the stack is not needed to *pass*; it is needed to answer the follow-up
and to demonstrate the technique. That is worth acknowledging honestly rather than pretending the
naive version fails.

---

# 12. Correctness Reasoning

**Phase 1 assigns the correct answer to every element that has one.** Let `nums2[p]` have a next
greater element at position `q > p` — that is, `nums2[q] > nums2[p]` and no index strictly between
them holds a larger value. Two facts combine:

- *`nums2[p]` is still on the stack when the sweep reaches `q`.* It was pushed at step `p`. To
  have been popped earlier, some value at a position in `(p, q)` would have had to exceed it —
  but by the definition of `q` there is no such value. So it survives.
- *When `nums2[q]` arrives, `nums2[p]` is popped and assigned `nums2[q]`.* By the monotonicity
  invariant the stack is strictly decreasing bottom to top, so everything above `nums2[p]` is
  smaller than it and hence also smaller than `nums2[q]`; the `while` pops that whole block and
  reaches `nums2[p]`, which satisfies `waiting[-1] < nums2[q]`, so it is popped and recorded.
  The recorded answer is `nums2[q]`, which is correct.

**Phase 1 never assigns a wrong answer.** A value is recorded only at the moment it is popped, and
only with the value currently being processed — which is by construction to its right and, by the
`while` condition, strictly greater. Because each value is popped at most once, the entry is
written once and never overwritten, so it cannot be corrupted by a later, larger element.

**Elements with no answer get `-1`.** If `nums2[p]` has no larger element to its right, nothing
ever satisfies the pop condition for it, so it remains on the stack forever and never enters the
dictionary. `next_greater.get(value, -1)` then returns `-1`. Since all values are `>= 0`, any
genuine answer is `>= 1`, so `-1` cannot be mistaken for one.

**Phase 2 is well-defined.** `nums1` is a subset of `nums2` and all values are distinct, so each
query names exactly one position of `nums2` and therefore exactly one answer. This is the step
that silently depends on uniqueness: without it, `nums2 = [2, 5, 2, 1]` would need the map to
store both `5` and `-1` under the key `2`, which no single-valued map can do. The verification
script asserts that those two positions genuinely have different answers.

**The output order is right.** The result is built by a comprehension over `nums1` in order, so
entry `i` answers `nums1[i]`, regardless of where those values sit in `nums2`.

**Termination.** The outer `for` is bounded by `n`. The inner `while` strictly shrinks the stack
each iteration and the stack is finite, so it cannot spin.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Smallest legal input | `nums1 = [1]`, `nums2 = [1]` | Crash on an empty stack, or returning `[]` | The `while` guard checks `waiting` first; the map is empty, so `.get` returns `-1` |
| Strictly decreasing `nums2` | `nums1 = nums2 = [4,3,2,1]` → `[-1,-1,-1,-1]` | Iterating the leftover stack incorrectly, or defaulting to 0 instead of `-1` | Nothing is ever popped; every lookup falls through to the `-1` default |
| Strictly increasing `nums2` | `nums1 = nums2 = [1,2,3,4]` → `[2,3,4,-1]` | Recording the *largest* later element instead of the *first* | Each arrival pops only the single pending element and records itself immediately |
| One element answers many | `nums2 = [4,3,2,1,5]`, `nums1 = [1,2,3,4]` → `[5,5,5,5]` | Popping only one element per arrival, leaving the rest unanswered | The `while` drains the whole smaller-than-`value` block in one iteration |
| `nums1` ordered differently from `nums2` | `nums1 = [4,3,2,1]`, `nums2 = [1,2,3,4]` → `[-1,4,3,2]` | Building the output from `nums2`'s order instead of `nums1`'s | The result comprehension iterates `nums1` |
| Query is the global maximum | `nums1 = [5]`, `nums2 = [1,2,3,4,5]` → `[-1]` | Wrapping around to the start of the array (that is *Next Greater Element II*) | The sweep is strictly left to right; the maximum is never popped |
| Zero as a value | `nums1 = [0]`, `nums2 = [0,1]` → `[1]` | Truthiness bugs such as `next_greater.get(value) or -1`, or treating 0 as "missing" | Lookup uses an explicit default; 0 is an ordinary key |
| Duplicates in `nums2` (out of constraints) | `nums2 = [2,5,2,1]` | Silently wrong: one map entry cannot serve two positions with different answers | Guaranteed not to happen — but if the guarantee is lifted, the map must be keyed on index |
| Maximum constraints | `n = m = 1000` | Assuming the `while` makes it quadratic and "optimising" it away | At most 1000 pushes and 1000 pops total; measured in well under a millisecond |

---

# 14. Dry Run the Optimal Solution

`nums2 = [2, 1, 5, 3, 4]`, `nums1 = [4, 1, 5, 3]`.

**Phase 1 — the sweep.** The stack is written bottom → top.

| step | value | popped (each assigned `value`) | `waiting` after | `next_greater` after |
| ---- | ----: | ------------------------------ | --------------- | -------------------- |
| 1 | 2 | — (stack empty) | `[2]` | `{}` |
| 2 | 1 | — (top 2 is not `< 1`) | `[2, 1]` | `{}` |
| 3 | 5 | **1, then 2** — two pops in one step | `[5]` | `{1: 5, 2: 5}` |
| 4 | 3 | — (top 5 is not `< 3`) | `[5, 3]` | `{1: 5, 2: 5}` |
| 5 | 4 | **3** — 5 stops the loop | `[5, 4]` | `{1: 5, 2: 5, 3: 4}` |

`waiting = [5, 4]` at the end: neither 5 nor 4 ever met a larger value, and note the stack is
strictly decreasing at every single step, exactly as the invariant claims.

**Phase 2 — the lookups**, in `nums1`'s order:

| query | in map? | answer |
| ----: | ------- | -----: |
| 4 | no (still waiting) | `-1` |
| 1 | yes | `5` |
| 5 | no (still waiting) | `-1` |
| 3 | yes | `4` |

Result: `[-1, 5, -1, 4]`.

Step 3 is the row that carries the whole idea: one arriving element retires two pending ones at
once, and it does so from the newest end, answering 1 before 2. Step 5 is the complement — the
`while` stops as soon as the top is not smaller, so 5 correctly keeps waiting even though a
smaller element just got answered.

---

# 15. How I Would Explain This While Coding

> "The brute force is per query: find the value in `nums2`, then walk right. That's O(m·n), and
> the waste is that the walks overlap — on a decreasing array every walk re-checks the same run
> of too-small elements and then they all find the same big element at the end.
>
> So instead I'll answer the question once for *every* element of `nums2` in a single pass.
> Scanning left to right, an element can't be answered when I meet it; it has to wait for
> something bigger. So I keep the unanswered ones in a stack. Two facts make this work. First,
> once an element finds its next greater element it's done forever — there's only one answer and
> nothing later can beat it, so it leaves the stack permanently. Second, the elements still
> waiting are always in decreasing order, because if a later one were bigger it would have
> answered the earlier one on arrival. That means when a new value shows up, the elements it
> answers are exactly a contiguous block at the top of the stack, so I just pop while the top is
> smaller.
>
> I'll store the answers in a dictionary keyed by value — that's only legal because the problem
> guarantees all values are distinct; with duplicates I'd have to key on index. Anything still on
> the stack at the end has no answer, and I handle that with `.get(value, -1)` rather than a
> cleanup pass.
>
> On complexity: the inner while loop looks like it could be quadratic, but every element is
> pushed once and popped at most once, so total stack operations are bounded by 2n across the
> whole run. That's O(n) amortized for the sweep, plus O(m) lookups — O(n + m), which is what the
> follow-up asks for."

---

# 16. How I Should Code It in an Interview

1. **Name the two structures for what they hold**, and say it out loud: `next_greater` maps a
   *value* to its answer; `waiting` is the stack of values that have not been answered yet.
   Saying "value, not index" is what shows you noticed the uniqueness guarantee.
2. **Write the loop over `nums2`, not over indices.** Nothing in the sweep needs positions — the
   whole point of storing by value is that positions never appear.
3. **Guard the `while` with the stack first:** `while waiting and waiting[-1] < value:`. Reversing
   the two conditions raises `IndexError` on the very first element.
4. **Pop *while* the top is smaller, not `if`.** A single `if` answers only one pending element
   per arrival and silently leaves the rest wrong: on `nums2 = [4,3,2,1,5]` it answers 1 and
   abandons 2, 3 and 4 with `-1`.
5. **Record and pop in the same expression** — `next_greater[waiting.pop()] = value` — or use a
   temporary. Do not read `waiting[-1]`, record, and then pop separately without care; that
   ordering is where people accidentally record the wrong key.
6. **Push unconditionally after the `while`.** Every element joins the stack, including one that
   just popped a dozen others.
7. **Do not write a cleanup loop over the leftover stack.** `.get(value, -1)` handles it, and the
   cleanup loop is a place to introduce bugs for no gain.
8. **Build the output from `nums1`**, in `nums1`'s order.

Order-of-operations traps worth stating explicitly:

> **`while`, not `if`.** One arriving element can retire an arbitrarily long run of pending ones;
> this is the case that looks quadratic and is not.
>
> **Pop while the top is *smaller* than the arrival.** Popping while it is larger builds an
> increasing stack, which answers "next *smaller* element" — a plausible-looking solution that is
> wrong in a way the official examples do catch, so run them.
>
> **Check `waiting` before indexing `waiting[-1]`.** Python's `and` short-circuits, which is what
> makes the one-line guard safe.
>
> **Key the map by value only after saying why that is legal.** If the interviewer relaxes
> uniqueness, this line is the first thing that breaks, and knowing that in advance is the point
> of the exercise.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums1 = [4, 1, 2], nums2 = [1, 3, 4, 2]
Expected: [-1, 3, -1]
The official example. Catches returning the maximum of the suffix instead of the first
larger element (which would give 4 for the query 1), and catches an off-by-one that
starts the rightward scan at the query's own position.
```

```text
nums1 = [1, 2, 3, 4], nums2 = [4, 3, 2, 1, 5]
Expected: [5, 5, 5, 5]
One element answers four pending ones at once. This is the test that catches `if` instead
of `while` in the pop loop, which would return [5, -1, -1, -1].
```

```text
nums1 = [4, 3, 2, 1], nums2 = [4, 3, 2, 1]
Expected: [-1, -1, -1, -1]
Strictly decreasing: nothing is ever popped and the stack ends up holding everything.
Catches a missing default in the lookup (KeyError) and any leftover-stack cleanup that
writes the wrong sentinel.
```

```text
nums1 = [4, 3, 2, 1], nums2 = [1, 2, 3, 4]
Expected: [-1, 4, 3, 2]
nums1 is in the opposite order to nums2. Catches building the answer from nums2's order,
which would return [2, 3, 4, -1] - a plausible-looking permutation of the right values.
```

```text
nums1 = [0], nums2 = [0, 1]
Expected: [1]
Zero is a legal value. Catches `next_greater.get(value) or -1` and any code that treats a
falsy value as "not present".
```

---

# 18. Common Interview Mistakes

- **Using `if` instead of `while` in the pop loop.** The single most common bug; it answers one
  pending element per arrival and leaves the rest at `-1`.
- **Popping while the stack top is *greater* than the arrival**, which maintains an increasing
  stack and computes the next *smaller* element. Both official examples catch it — run them.
- **Indexing `waiting[-1]` before checking that the stack is non-empty.** `IndexError` on the
  first element.
- **Keying the map by value without noticing that this needs the uniqueness guarantee.** It is
  correct here, but if you cannot explain *why* it is correct, the natural follow-up (allow
  duplicates) will expose it.
- **Returning the maximum of the suffix**, or the smallest value greater than `x` anywhere. The
  question is positional: first larger element to the right.
- **Scanning `nums2` right-to-left with the same pop condition without adjusting the logic.** The
  reversed sweep needs "pop everything smaller, then *read* the top as the answer" — it discards
  rather than records (section 21). Mixing the two directions produces subtly wrong answers.
- **Iterating the leftover stack at the end to write `-1`s into the map.** Harmless but pointless,
  and it is where an off-by-one or a wrong sentinel creeps in.
- **Claiming O(n) without justifying the nested `while`.** State the amortized argument: `n`
  pushes, at most `n` pops, total.
- **Building the answer in `nums2`'s order** and returning a correct-looking but misaligned array.
- **Solving the circular version by accident** (wrapping past the end of `nums2`). That is *Next
  Greater Element II*, where `nums2 = [1,2,1]` gives `[2,-1,2]` rather than `[2,-1,-1]`.

---

# 19. Pattern Recognition

## Main Pattern

**Monotonic stack** — sweep once, keep a stack of elements whose answer is still pending, and let
each arriving element resolve and permanently retire the block of pending elements it dominates.

## What clues should make me think of it?

- The question asked of each position is about the **nearest** element in one direction that
  satisfies a comparison — "next greater", "previous smaller", "how many days until warmer",
  "how far can this bar extend". Nearest plus a comparison is the signature.
- The brute force's inner loop is a **scan that stops at the first qualifying element**, and
  those scans **overlap** across starting positions.
- An element, once answered, can be **discarded forever** — there is exactly one answer and
  nothing later can supersede it. If answers could be revised, a stack would not suffice.
- The pending set stays sorted for free (Property B in section 6), so the elements to retire are
  always a contiguous block at one end.

## When should I NOT use this pattern?

- **When you need the maximum or minimum over a sliding window**, not the nearest qualifying
  element. That is a monotonic *deque* — you must also evict from the far end as the window
  advances (see *Sliding Window Maximum*, problem 38 in this list).
- **When an element's answer can change later**, or when you need the `k`-th greater rather than
  the first. A stack retires elements permanently, so it cannot revisit them; you need a
  segment tree, a heap, or an offline sort.
- **When the comparison is not a total order**, or when "nearest" is defined over a structure
  without a linear scan order.
- **When there is no repeated-suffix waste at all** — if each query looks at O(1) elements, the
  stack is machinery for nothing.

## Related pattern

*Daily Temperatures* (739) is this exact algorithm with the map keyed on index and the answer
being a distance rather than a value — the version you must write once duplicates are allowed.
*Next Greater Element II* (503) adds circularity, handled by sweeping the array twice (or
iterating `2n` positions modulo `n`) while only pushing during the first pass.
*Asteroid Collision* (problem 45 in this list) is the same "let the arriving element fight the
stack top until it dies or the fight ends" skeleton with a destructive resolution rule instead of
a recording one. *Trapping Rain Water* (4) and *Largest Rectangle in Histogram* both use the
monotonic stack to find, for each bar, the nearest smaller bar on each side — the same primitive,
used twice.

---

# 20. Interview Follow-Ups

**"Do it in O(nums1.length + nums2.length)."**
That is the solution above, and the answer to "how?" is the amortized counting argument: `n`
pushes, at most `n` pops, `m` O(1) lookups.

**"What if `nums2` can contain duplicates?"**
The value-keyed map breaks immediately — `[2, 5, 2, 1]` gives the two 2s different answers. Key
the results by **index** instead (a list `answer_at[i]`), pushing indices rather than values onto
the stack and comparing `nums2[stack[-1]] < nums2[i]`. Then `nums1`'s queries become ambiguous
too, so you have to agree with the interviewer on a rule — first occurrence, all occurrences, or
switch the input to indices. Note that the comparison must stay strict (`<`) so that an equal
element does not answer an earlier one.

**"What if `nums1` contains values not present in `nums2`?"**
`.get(value, -1)` already returns `-1`, so the optimal version needs no change — while the brute
force raises `ValueError` from `.index()`. Worth pointing out as an incidental robustness win.

**"Now make `nums2` circular."**
*Next Greater Element II*. Iterate `2n` positions with `value = nums2[k % n]`, but only push
during the first `n` — the second pass exists purely to answer the elements left waiting. Still
O(n), because the doubling is a constant factor.

**"Return the distance to the next greater element instead of its value."**
Push indices, and on a pop write `i - popped_index`. That is *Daily Temperatures* verbatim, and
it is the more common interview phrasing of the same algorithm.

**"What about the *previous* greater element?"**
Same sweep, but read instead of record: before pushing `value`, pop everything `<= value`; the
new top (if any) is the previous greater element. Or equivalently, run the same algorithm on the
reversed array.

**"Can you avoid the hash map?"**
Yes — values are bounded by `10^4`, so use a list of length 10001 indexed by value, pre-filled
with `-1`. Same O(n + m) time, worst-case O(1) lookups instead of expected O(1), at the cost of
memory proportional to the value range rather than to `n`.

**"Why a stack and not a queue or a heap?"**
Because the pending elements are already sorted by construction (Property B), the ones to retire
are always at the newest end. A heap would give O(log n) per operation for an ordering you get
free, and a queue would hand back the least likely candidate first.

---

# 21. Alternative Optimal Approach

**Right-to-left sweep with a monotonic stack — same O(n + m), different mental model.**

Instead of accumulating *debts* and paying them off, scan backwards and keep the stack as a set of
*candidates* — the values to the right that are still visible, i.e. not hidden behind something
larger. For each element, discard the candidates it dominates; whatever remains on top is its
answer.

```python
from typing import List


class Solution:
    def nextGreaterElement(self, nums1: List[int], nums2: List[int]) -> List[int]:
        next_greater = {}
        taller = []         # values already seen to the right, increasing upward

        for value in reversed(nums2):
            # Anything smaller than value is permanently hidden behind it.
            while taller and taller[-1] < value:
                taller.pop()
            next_greater[value] = taller[-1] if taller else -1
            taller.append(value)

        return [next_greater[value] for value in nums1]
```

- **Time:** O(n + m) by the same amortized argument — `n` pushes, at most `n` pops.
- **Space:** O(n).
- **The structural difference:** here the popped elements are **discarded**, not answered; the
  answer is *read* off the stack top. The stack is increasing rather than decreasing, and every
  element gets its entry written immediately, so the map is total and the lookup needs no default.

**Which to present:** the left-to-right version, for two reasons. It is the one that generalises
to *Daily Temperatures* and *Next Greater Element II* without rethinking, and its "an element that
finds its answer is finished forever" story is the cleaner explanation of why the amortized bound
holds. The backwards version is worth knowing because it is the natural shape when the answer
depends on a *suffix* property, and because interviewers sometimes ask you to produce the other
one.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Monotonic decreasing stack over `nums2` building a value → next-greater map, then
O(1) lookups for `nums1`
**Brute Force:** For each query, `nums2.index(value)` then walk right to the first larger element
**Brute Time:** O(m·n) — `Θ(n²)` on a strictly decreasing `nums2`, since every walk runs to the
end
**Bottleneck:** The rightward walks overlap — each one re-establishes that the same descending run
is too small, and they all find the same larger element
**Key Insight:** An element that finds its next greater element is **finished forever** (there is
one answer and nothing later can supersede it), and the still-unanswered elements are therefore
always in decreasing order — so an arrival retires exactly a contiguous block at the newest end.
LIFO is forced, not chosen
**Optimal Algorithm:** Sweep `nums2`; `while stack and stack[-1] < value: map[stack.pop()] = value`;
push; then `map.get(v, -1)` for each `v` in `nums1`
**Optimal Time:** O(n + m) — exactly `n` pushes and at most `n` pops in total (amortized, not
per-iteration), plus `m` lookups
**Optimal Space:** O(n) for the map and the stack
**Invariant:** The stack holds exactly the values seen so far with no larger value yet to their
right, strictly decreasing bottom to top; the map holds the answer for exactly the rest
**Main Edge Case:** `nums2 = [4,3,2,1,5]` — one element retires four pending ones, which is what
`if` instead of `while` gets wrong; and a strictly decreasing `nums2`, where nothing pops and
every answer comes from the `.get` default
**Main Coding Trap:** `while`, not `if`; check the stack is non-empty **before** reading
`stack[-1]`; and the value-keyed map is legal **only** because all values are unique

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` files,
no notebooks. Searching by title (*Next Greater Element I*), by LeetCode slug
(`next-greater-element-i`), by problem number (496) and by normalised filename
(`next_greater_element`, `094_*`) found no implementation.

If one appears later, check it in this order: (a) is the pop loop a `while` rather than an `if` —
verify with `nums2 = [4,3,2,1,5]`, `nums1 = [1,2,3,4]`, which must return `[5,5,5,5]` and returns
`[5,-1,-1,-1]` with an `if`; (b) does it pop while the stack top is **smaller** than the arriving
value, since the reversed comparison computes the next *smaller* element and still returns a
plausible-looking array; (c) is `stack[-1]` read only after a non-empty check, and does the
lookup supply a `-1` default rather than assuming every value is in the map; and (d) is the result
built in **`nums1`'s** order — `nums1 = [4,3,2,1]`, `nums2 = [1,2,3,4]` must give `[-1,4,3,2]`,
and building from `nums2` yields the same four values in the wrong order.
