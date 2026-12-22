# Remove Duplicates from Sorted Array

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/remove-duplicates-from-sorted-array
**Topics:** Array, Two Pointers
**Main Pattern:** Two pointers — slow write / fast read in-place compaction
**CSV Position:** 21
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an integer array sorted in **non-decreasing** order. We must collapse each run of
equal values down to a single copy, doing it **in place**, and return `k` — the number of distinct
values. The caller then reads `nums[0 … k-1]` and ignores everything after that.

The details that decide how this is written:

- **The return value alone is not the answer.** The contract is two-part: `k` must be right *and*
  `nums[0 … k-1]` must hold the distinct values, ascending. The custom judge calls your function,
  then asserts two separate things:
  ```text
  assert k == len(expected)
  assert nums[i] == expected[i]   for every i in 0 .. k-1
  ```
  So `return len(set(nums))` gets the number right and fails, because the array is untouched. Any
  test you write for yourself must check the prefix, not just `k`.
- **The tail is explicitly don't-care.** "The remaining elements beyond index `k - 1` can be
  ignored." That is permission to *overwrite* rather than *delete* — and overwriting is what makes
  this linear.
- **The array is sorted.** This is the load-bearing fact. Equal values are adjacent, so "have I
  already emitted this value?" collapses from a set-membership question into a single comparison
  with the last value kept.
- **In-place** means the caller's array must change. Building and returning a new list is not a
  solution to the problem as posed, even if the values are right.
- Constraints: `1 <= len(nums) <= 3·10⁴`, `-100 <= nums[i] <= 100`. The array is never empty, so
  index 0 always exists. Values are bounded, which matters less than it looks (see section 4).

What makes it interesting is not the logic — it is that the obvious in-place implementation
(`del` / `pop` the duplicates) is quadratic, and seeing *why* is the whole lesson.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the two-part contract out loud, because that is what people get wrong.
2. Say why *sorted* matters before you write anything — it justifies the one-comparison test.
3. Confirm what may happen to the tail.
4. Walk a five-element example by hand.
5. Name a baseline, notice it is quadratic, then fix it.

Something you could actually say:

> "So I have to mutate `nums` so that its first `k` slots are the distinct values in order, and
> return `k` — and the grader checks both the number and the prefix, so I can't just count
> distinct values and hand back the count. Everything past index `k-1` is garbage I don't care
> about, which is a hint: I'm allowed to overwrite rather than actually remove.
>
> The array is sorted, so all the copies of a value sit next to each other. That means I never
> need a set — I just need to compare each element to the last one I decided to keep.
>
> `[0,0,1,1,1,2,2,3,3,4]` should come back as `5` with `[0,1,2,3,4]` in front. The naive thing is
> to walk the array and `pop` any element equal to its predecessor, which is in-place and correct
> — but each `pop` shifts the whole tail, so it's O(n²). Let me write that, then get rid of the
> shifting."

---

# 3. Clarifying Questions

- The grader reads the first `k` slots as well as the return value — confirming that is worth ten
  seconds and changes how I test.
- May the array physically shrink, or must its length stay the same? (In Python I *could*
  `del nums[k:]`; in Java the array is fixed-size, which is why the `k` protocol exists at all.)
- What should end up in the tail — original values, zeros, anything?
- Is the sortedness guaranteed by the caller, or should I validate it?
- Is `nums` ever empty? (Constraints say no; ask anyway, because it decides whether
  `write = 1` is safe.)
- Non-decreasing means duplicates but no descents — confirming "non-decreasing" rather than
  "strictly increasing" is the difference between this problem and a no-op.

**Which constraints actually decide the algorithm:** `n` up to `3·10⁴` means an O(n²) approach
does up to ~9·10⁸ element moves; measured, the `pop`-based version takes **1.14 s** on 30,000
identical elements, which is a timeout in most judges and an obvious red flag in an interview.
So we need O(n).

The phrase **in-place**, plus the `k`-return protocol, is what forces O(1) extra space — otherwise
"collect uniques into a new list, copy back" would be a perfectly good O(n) answer.

And **sorted** is what makes O(n) time *and* O(1) space simultaneously possible. Drop that one
word and you are choosing between a hash set (O(n) space) and sorting first (O(n log n) time).

---

# 4. What Should I Notice?

### "sorted in non-decreasing order"

Equal values form **contiguous runs**. That converts a global question into a local one: instead
of asking "does this value appear anywhere in what I have already emitted?", which needs a set,
you ask "is this value equal to the one immediately before it?", which needs one comparison and
no memory. Whenever an input is sorted and the task involves duplicates, adjacency is the first
thing to exploit.

### "remove the duplicates in-place … return the number of unique elements k"

This exact phrasing — mutate the input, return a count, ignore the tail — is the signature of
**in-place array compaction**, and its canonical implementation is two indices moving in the same
direction at different speeds: a fast one that reads every element, and a slow one that marks
where the next keeper goes. If you have seen *Remove Element* or *Move Zeroes*, this is the same
skeleton with a different keep-predicate.

### "The remaining elements beyond index k - 1 can be ignored"

This is the sentence that kills the `pop` solution. Removal implies closing the gap; the problem
explicitly says there is no gap to close. Once you are allowed to leave debris behind, every
surviving element can be written straight to its final index with a single assignment, and
nothing ever needs to move twice.

### "The relative order of the elements should be kept the same"

On a sorted input this is almost free — but it does rule out any approach that reorders, such as
swapping duplicates to the back. Worth noticing because *Remove Element* (LC 27) explicitly does
**not** require order, and there the swap-with-last trick is legitimate. Same skeleton, different
licence.

### `-100 <= nums[i] <= 100`

A deliberate temptation. There are only 201 possible values, so `k <= 201`, and you *could* keep a
201-slot presence array, then write the present values back — O(n + 201) time and technically
O(1) space. It works, it is not the intended answer, and it is worse: more code, it throws away
the sortedness you were handed, and it evaporates the moment the interviewer says "now values are
arbitrary 64-bit integers". Notice the constraint, say why you are not using it, and move on. That
exchange is worth more than the solution itself.

### `1 <= nums.length`

The array is never empty, so `nums[0]` is always a valid element and is always a keeper. That is
what licenses starting the write pointer at 1 instead of 0 — see section 16, because starting it
at 0 is a genuinely nasty bug in Python.

---

# 5. Brute-Force Approach

## Intuition

Take "remove the duplicates" completely literally. Walk the array; whenever an element equals its
predecessor, delete it; otherwise step forward. The array shrinks as you go, so `len(nums)` at the
end *is* `k`. It is in place, it needs no extra storage, and it is exactly what someone writes
before noticing what `pop` costs.

The one subtlety is the index: after a deletion, the next element slides into the current index,
so you must **not** advance `i` on a deletion. Advancing on both branches skips elements and
breaks on runs of three or more.

## Algorithm

1. Start `i = 1` (index 0 can never be a duplicate of anything before it).
2. While `i < len(nums)`:
3. &nbsp;&nbsp;If `nums[i] == nums[i-1]`, delete index `i` and leave `i` where it is.
4. &nbsp;&nbsp;Otherwise increment `i`.
5. Return `len(nums)`.

## Python Code

```python
from typing import List


class Solution:
    def removeDuplicates(self, nums: List[int]) -> int:
        i = 1
        while i < len(nums):
            if nums[i] == nums[i - 1]:
                nums.pop(i)  # every pop shifts the whole remaining tail left
            else:
                i += 1
        return len(nums)
```

## Time Complexity

The loop body runs at most `2n` times: each iteration either advances `i` (at most `n` times) or
deletes an element (at most `n-1` times). So the *iteration count* is O(n) — the cost is hiding
inside `pop`.

`list.pop(i)` on a CPython list must physically relocate every element after index `i` one slot
to the left. Deleting at index `i` in an array of current length `L` costs `Θ(L - i)`. If the
array contains `d` duplicates, the total relocation work is the sum of those tail lengths.

Worst case: **all `n` elements equal.** Then `i` stays at 1 and we pop index 1 repeatedly, each
time shifting the entire remaining tail — `(n-1) + (n-2) + … + 1 = n(n-1)/2` element moves.
That is **O(n²)**, and at `n = 3·10⁴` it is ~4.5·10⁸ moves. Measured: **1.14 s**.

Second-worst and more insidious: a long duplicate run at the *front* followed by distinct values.
Every element of the distinct suffix gets memmoved once per deletion in the prefix, so an element
near the end is relocated thousands of times before it lands.

## Space Complexity

**O(1)** auxiliary. `pop` shrinks the list in place and allocates nothing. So the brute force is
not wasteful in space — only in time, which is a useful thing to notice: the fix is not about
memory at all.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is exactly this: **each surviving element is relocated once per preceding
deletion, and each of those relocations advances it by exactly one position.** An element whose
final home is index 5 but which starts at index 5,000 is copied 4,995 times, one step at a time,
when a single assignment would have put it there.

And we are paying that cost to maintain a property — "no gaps in the array" — that the problem
explicitly told us it does not care about.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The **relocation of the tail**, once per deletion. Concretely, in `[1,1,1,1,1,2,3,4]` the values
`2, 3, 4` are memmoved four separate times, each move covering one index, before they reach their
final positions. The comparison logic is already optimal — one comparison per element, no
re-reading — so the entire quadratic factor comes from data movement, not from decision-making.

There is a second, quieter repetition: after each `pop`, `len(nums)` changes, so the loop
condition re-derives the boundary against a moving target. That is cheap, but it is a symptom —
we are letting the array's *shape* carry information that a plain integer could carry instead.

## What information do I wish I had?

> "I wish I knew, at the moment I decide to keep an element, exactly which index it belongs at in
> the final answer — so I could write it there once and never touch it again."

Follow that wish through and notice what it implies: the destination index depends only on *how
many keepers I have seen so far*, not on the array's current layout. That number is just a
counter. So the wish is granted by an integer, not by a data structure at all — which is why this
problem ends at O(1) space.

There is a companion wish that makes the whole thing safe:

> "And I wish writing to that destination could never destroy an element I still have to read."

## What data structure or technique provides that?

**Two pointers moving in the same direction at different speeds** — the fast/slow, or read/write,
pattern:

- `read` visits every index once, left to right, and never goes back.
- `write` is the index where the next keeper goes; equivalently, it counts the keepers found so
  far. It advances only when we keep something, so it lags behind `read` by exactly the number of
  elements dropped.

That lag is what makes the second wish come true for free: `write <= read` always, so
`nums[write] = nums[read]` either writes strictly behind the read head — into a slot whose value
has already been consumed — or writes to `read` itself, which is a harmless self-assignment.
No element is ever destroyed before it is read.

And because the array is sorted, deciding whether `nums[read]` is a keeper needs nothing more
than comparing it to `nums[write - 1]`, the last value we committed to. If it is equal, this is a
continuation of the current run; if it differs, a new run has started.

## What complexity does that remove?

The entire memmove factor:

- Brute force: O(n) decisions **plus** up to `Θ(n²)` element relocations.
- Optimal: O(n) decisions **plus** at most `n-1` single assignments, each landing an element in
  its final position permanently.

**O(n²) → O(n)**, and the space stays O(1) — we did not trade memory for time here, which is
unusual and worth pointing out. The improvement came purely from *deleting the requirement to
delete*: we stopped maintaining an invariant (contiguity) the problem never asked for.

---

# 7. Optimal Approach

## Core Idea

Keep one index for reading and one for writing. Index 0 is always a keeper — the array is
non-empty and nothing precedes it — so seed `write = 1` and start reading at index 1. For each
`read`, compare `nums[read]` with `nums[write - 1]`, the last value committed to the answer. If
they differ, `nums[read]` opens a new run: copy it to `nums[write]` and advance `write`. If they
match, it is a duplicate: do nothing at all and let `read` move on. At the end, `write` is the
count of distinct values and `nums[0 … write-1]` is the answer.

## Why This Works

Because the array is sorted, all copies of a value are contiguous. So `nums[read]` differs from
the last committed value **exactly when** `read` is the first index of a new run. Emitting one
element per run, in the order the runs appear, produces every distinct value exactly once, in
ascending order.

The comparison anchor deserves emphasis: `nums[write - 1]` is *the last value we decided to
keep*, which is a fact about the answer being built, not about the array's current bytes. That is
why it is immune to the overwriting going on beside it.

## Invariant

**Prefix invariant.** Before each iteration with a given `read`, `nums[0 … write-1]` contains
exactly the distinct values of the *original* `nums[0 … read-1]`, in ascending order, with no
repeats. Initially `read = 1` and `write = 1`, and `nums[0 … 0]` is trivially the distinct values
of the original `nums[0 … 0]`.

**Lag invariant.** `write <= read` at the top of every iteration. It holds initially (`1 <= 1`).
If we keep, both advance by one; if we drop, only `read` advances. So the gap never shrinks below
zero, which is precisely the guarantee that `nums[write] = nums[read]` never clobbers unread data.

**Anchor invariant.** `nums[write - 1]` always holds the largest value committed so far, and
since the input is sorted that is also the largest value seen so far. So `nums[read] !=
nums[write - 1]` is equivalent to `nums[read] > nums[write - 1]`, i.e. "a strictly larger value has
appeared" — which is another way to see that no distinct value can be missed or emitted twice.

---

# 8. Step-by-Step Optimal Algorithm

1. If `nums` is empty, return `0`. (The constraints forbid it, but the guard makes the function
   total and costs one line.)
2. Set `write = 1`. Index 0 is unconditionally the first element of the answer; we do not need to
   copy it anywhere because it is already in place.
3. For `read` from `1` to `len(nums) - 1`:
4. &nbsp;&nbsp;Compare `nums[read]` with `nums[write - 1]` — the last value committed.
5. &nbsp;&nbsp;If they are **equal**, `nums[read]` is a duplicate of the current run. Do nothing;
   `read` advances on its own.
6. &nbsp;&nbsp;If they **differ**, this starts a new run. Assign `nums[write] = nums[read]` and
   then increment `write`. The order matters: write to the old `write`, then move it.
7. Return `write`. It is both the next free index and the count of distinct values, which is not a
   coincidence — it is the prefix invariant.

Nothing is ever deleted, the list length never changes, and no auxiliary storage is allocated.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def removeDuplicates(self, nums: List[int]) -> int:
        if not nums:
            return 0

        write = 1  # nums[0 .. write-1] is the deduplicated prefix built so far

        for read in range(1, len(nums)):
            # nums[write - 1] is the last value we decided to keep.
            if nums[read] != nums[write - 1]:
                nums[write] = nums[read]
                write += 1

        return write
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** The `for` loop runs exactly `n - 1` times with no inner loop and no back-jumps. Each
iteration performs one integer comparison, and at most one assignment plus one increment — all
O(1) in CPython, since list indexing is a pointer offset and the values are small ints.

Counting exactly: `n - 1` comparisons, and exactly `k - 1` assignments where `k` is the number of
distinct values. So the total is `n - 1 + (k - 1) <= 2n` primitive operations, with no hidden
memmove anywhere. Contrast the brute force, whose operation count is dominated by up to `n²/2`
element relocations that never appear in the source code.

## Space Complexity

**O(1) auxiliary.** Two integers (`write` and the loop's `read`), no allocation, no recursion, no
copy of the input. The list object itself is the caller's and is mutated in place; its length is
unchanged.

---

# 11. Why Is This Optimal?

**Space: provably minimal.** The problem demands the answer be written into the caller's array,
and we allocate nothing beyond two loop variables. There is no room below O(1).

**Time: this is the standard interview-optimal solution, but O(n) is *not* a proven lower bound
— and it is worth knowing why.**

The usual argument — "you must read every element, so Ω(n)" — does **not** hold here, because
sortedness constrains what an adversary can put in an element you skipped. If `nums[3] == 7` and
`nums[9] == 7`, then everything between them is forced to be 7; you can safely never look at it.

So you can do better than reading everything. Emit the value at the current position, then
**exponential-search** forward for the end of its run (probe at distance 1, 2, 4, 8, … until the
value changes, then binary-search inside the last bracket), and jump straight to the next run.
Each run of length `L` costs `O(log L)` probes instead of `L` reads, so with `k` distinct values
the total is `O(k log(n/k))` — genuinely sublinear whenever `k = o(n / log n)`. Section 21 has the
implementation.

Measured on this problem's own maximum (`n = 30000`, `k = 201`, which is the largest `k` the value
constraint permits):

| | element reads | wall clock |
| --- | ---: | ---: |
| Two-pointer scan | 60,198 | 0.00098 s |
| Exponential search | 3,417 | 0.00025 s |

And holding `k = 1` while growing `n` from 1,000 to 32,000: the scan's reads go 1,998 → 63,998
(linear), while the exponential search goes 20 → 30 (logarithmic). That is the asymptotic claim,
demonstrated rather than asserted.

The honest trade: when `k ≈ n` the exponential search loses, because each run costs a Python-level
probe loop instead of one comparison — measured at `n = 30000` all-distinct, the scan takes
0.00175 s and the exponential search 0.00634 s, about 3.6× slower.

So: **O(n) / O(1) is the right answer to give**, it is optimal in space, its constant factor is
excellent, and it is robust to the input distribution. Being able to add "strictly speaking O(n)
isn't a lower bound here, because sortedness lets you gallop over runs in O(k log(n/k))" is the
kind of remark that separates a correct answer from a strong one — as long as you also say why you
are not writing it.

---

# 12. Correctness Reasoning

**Every distinct value is emitted.** Let `v` be a distinct value and let `p` be the first index in
the original array holding it. If `p = 0`, it is already in place and counted by `write = 1`.
Otherwise, sortedness makes `nums[p-1] < v`, and by the anchor invariant the value at
`nums[write-1]` when `read = p` is the largest value committed so far, which is at most
`nums[p-1] < v`. So the comparison at `read = p` finds a difference and `v` is written.

**No value is emitted twice.** Suppose `v` were written at two iterations `read₁ < read₂`. After
the first write, `nums[write-1] == v` and, by the anchor invariant, it stays the last committed
value until something strictly larger arrives. Since the array is sorted, every element between
`read₁` and `read₂` lies in `[v, v]` — i.e. equals `v` — so no larger value can appear in between,
and the test at `read₂` compares `v` against `v` and drops it. Contradiction.

**The prefix is in ascending order.** Values are committed in the order they are first
encountered, and the input is non-decreasing, so first-occurrences appear in strictly increasing
order of value.

**No unread data is destroyed.** By the lag invariant `write <= read`, so `nums[write] =
nums[read]` writes at or behind the read head. Writing at `read` itself is `nums[read] =
nums[read]`. Writing behind it targets an index the loop has already passed.

**The return value is the count.** `write` starts at 1 (one committed value) and increases by
exactly one per commit, so it always equals the number of committed values — which the prefix
invariant identifies with the number of distinct values seen.

**It terminates.** A bounded `for` over `range(1, n)` with no mutation of the loop variable.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single element | `[7]` | Comparing `nums[0]` against something that doesn't exist | `range(1, 1)` is empty; returns `write = 1` with `nums[0]` untouched |
| Two equal elements | `[1, 1]` | Returning 2, or returning `len(nums)` unconditionally | `nums[1] != nums[0]` is false, no write, `k = 1` |
| Two distinct elements | `[1, 2]` | Loop range `range(1, n-1)` skipping the last index | `read = 1` writes `nums[1] = 2`, `k = 2` |
| Every element equal, at the length limit | `[42] * 30000` | Quadratic shifting in a `pop`-based solution (1.14 s measured) | One comparison per element, zero writes; `k = 1` in under a millisecond |
| Every element distinct | `[1, 2, 3, 4, 5]` | Corrupting data when `write == read` | The assignment is a self-assignment; array is byte-identical afterwards, `k = 5` |
| Negatives, zero, and both value bounds | `[-100,-100,-100,0,0,100]` | Using truthiness (`if not nums[read]`) so `0` is mishandled; sign assumptions | Only `!=` is used; sign and zero are irrelevant → `k = 3`, prefix `[-100, 0, 100]` |
| Duplicate run at the very front | `[5, 5, 5, 6, 7]` | Anchoring on `nums[0]` forever instead of the last kept value | The anchor `nums[write-1]` advances with each commit → `k = 3` |
| Duplicate run at the very end | `[1, 2, 3, 3, 3]` | Breaking out early, or forgetting to count the final run | The final run was already committed at its first element; the loop just drops the rest → `k = 3` |

---

# 14. Dry Run the Optimal Solution

`nums = [0, 0, 1, 1, 1, 2, 2, 3, 3, 4]` (official Example 2). Start: `write = 1`.

| read | nums[read] | anchor `nums[write-1]` | equal? | action | write after | array after |
| ---- | ---------: | ---------------------: | ------ | ------ | ----------: | ----------- |
| 1 | 0 | 0 | yes | drop | 1 | `[0,0,1,1,1,2,2,3,3,4]` |
| 2 | 1 | 0 | no | `nums[1] = 1` | 2 | `[0,1,1,1,1,2,2,3,3,4]` |
| 3 | 1 | 1 | yes | drop | 2 | unchanged |
| 4 | 1 | 1 | yes | drop | 2 | unchanged |
| 5 | 2 | 1 | no | `nums[2] = 2` | 3 | `[0,1,2,1,1,2,2,3,3,4]` |
| 6 | 2 | 2 | yes | drop | 3 | unchanged |
| 7 | 3 | 2 | no | `nums[3] = 3` | 4 | `[0,1,2,3,1,2,2,3,3,4]` |
| 8 | 3 | 3 | yes | drop | 4 | unchanged |
| 9 | 4 | 3 | no | `nums[4] = 4` | 5 | `[0,1,2,3,4,2,2,3,3,4]` |

Return **5**, with `nums[0:5] == [0, 1, 2, 3, 4]`. The tail `[2,2,3,3,4]` is leftover debris and
the grader never looks at it.

Two things to point at in this trace. At `read = 2` the write lands on index 1, overwriting a `0`
that had already been read — safe, by the lag invariant. And the anchor column is never the
element just before `read`; at `read = 7` the anchor is `nums[2] = 2` while `nums[6] = 2` as well.
They agree here, but the anchor is tracking the answer, not the array.

---

# 15. How I Would Explain This While Coding

> "Because the array is sorted, every group of equal values is contiguous, so I never need a set —
> I just need to know the last value I decided to keep.
>
> I'll use two indices. `read` walks every element. `write` is where the next keeper goes, and it
> doubles as the count of keepers. Index 0 is always a keeper, so `write` starts at 1 and `read`
> starts at 1.
>
> For each element I compare it with `nums[write - 1]`, which is the last value I committed. Equal
> means it's still the same run, so I skip it entirely — I don't shift anything, I don't delete
> anything, I just let `read` move on. Different means a new run started, so I copy it into
> `nums[write]` and bump `write`.
>
> Writing is always safe because `write` never gets ahead of `read` — it only advances when
> `read` does, and it sits still whenever I drop something. So the slot I'm writing into has
> already been consumed.
>
> At the end `write` is the number of distinct values and the first `write` slots are the answer,
> which is exactly the contract. One pass, O(n) time, O(1) space, nothing allocated."

---

# 16. How I Should Code It in an Interview

1. Guard the empty array, then declare `write = 1` and say out loud what it means: *the index
   where the next unique value goes, which is also how many uniques I have.* Naming it `write`
   rather than `i`/`j` makes the whole narration easier.
2. Write `for read in range(1, len(nums)):` — starting at 1, not 0.
3. Compare against `nums[write - 1]`, not against a stashed `previous` variable you then have to
   remember to update in the right branch.
4. Inside the `if`: assign first, increment second.
5. Return `write`, not `len(nums)`.

The order-of-operations traps candidates actually hit here:

> **`write` must start at 1, not 0.** With `write = 0`, the anchor `nums[write - 1]` is
> `nums[-1]` — which in Python is the *last element of the array*, not an error. On
> `[1, 1, 2]` you would compare against `2` and keep the duplicate `1`, returning `3`. There is no
> exception and no traceback; you just get a wrong answer. If you genuinely want `write = 0`, you
> must special-case the first iteration with `if write == 0 or …`, which is strictly more code.

> **Assign before incrementing.** `write += 1` followed by `nums[write] = nums[read]` writes one
> slot too far right and leaves a hole at the correct index. The prefix then contains stale data
> at exactly the positions the grader checks.

> **Return `write`, not `len(nums)`.** The optimal never changes the list's length, so
> `len(nums)` is still `n`. This is the mirror image of the brute force, where `len(nums)` *is*
> the answer — do not carry the habit across.

> **Do not `del nums[write:]` "to be tidy".** It is not required, it is O(n) extra work, and it
> quietly reintroduces the idea that the array must be contiguous — the very idea we removed. It
> is also impossible in the languages the `k` protocol was designed for.

> **Do not reach for `set` or `sorted`.** `return len(set(nums))` returns the right number and
> fails the grader because the prefix is untouched; `nums[:] = sorted(set(nums))` passes but is
> O(n log n) with O(n) extra space and throws away the one property the problem handed you.

A subtlety worth being able to discuss: `nums[read] != nums[read - 1]` also works here (see
section 21), but `nums[write - 1]` is the anchor that means something. Prefer it.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 1, 2]
Expected: k = 2, nums[:2] == [1, 2]
The official minimum case. Catches `write = 0` (which compares against nums[-1] = 2 and
returns 3) and catches returning len(nums) instead of write.
```

```text
nums = [0, 0, 1, 1, 1, 2, 2, 3, 3, 4]
Expected: k = 5, nums[:5] == [0, 1, 2, 3, 4]
Runs of length 3. Catches an index that advances on both branches of a pop-based solution,
and catches incrementing write before assigning.
```

```text
nums = [7]
Expected: k = 1, nums[:1] == [7]
Minimum length. Catches a loop written as range(0, n) with an unguarded nums[read - 1]
anchor, and any solution that assumes at least one comparison happens.
```

```text
nums = [1, 2, 3, 4, 5]
Expected: k = 5, nums == [1, 2, 3, 4, 5] entirely unchanged
No duplicates at all. Catches an off-by-one that drops the last element, and confirms the
write == read self-assignment is harmless rather than corrupting.
```

```text
nums = [-100, -100, -100, 0, 0, 100]
Expected: k = 3, nums[:3] == [-100, 0, 100]
Negatives, a zero, and both value bounds. Catches truthiness tests like `if not nums[read]`
that treat 0 as absent, and catches an anchor pinned to nums[0] forever.
```

```text
nums = [42] * 30000
Expected: k = 1, nums[0] == 42
The length limit with a single distinct value. This is the case that exposes the pop-based
solution as quadratic — 1.14 s measured, versus well under a millisecond for the two-pointer
version.
```

---

# 18. Common Interview Mistakes

- **Testing only the return value.** The most common way to "pass" locally and fail the grader.
  Every assertion must check `nums[:k]` as well as `k`.
- **`return len(set(nums))`.** Right count, untouched array. It also silently discards order,
  which matters the moment the interviewer removes the sortedness guarantee.
- **Building a new list and returning it.** `return sorted(set(nums))` answers a different
  question; the caller's array is the deliverable.
- **`nums[:] = sorted(set(nums))`.** This one actually passes, and it is still the wrong answer to
  give: O(n log n) time, O(n) space, and it demonstrates none of the reasoning the problem is
  testing. If you write it, write it as a throwaway and then write the real one.
- **`write = 0` and the silent `nums[-1]` wraparound.** Discussed in section 16; it is the single
  nastiest bug available here because Python raises nothing.
- **Deleting inside the loop** (`del nums[i]` or `nums.pop(i)`) and calling it O(n). The loop is
  O(n); the deletions are not.
- **Advancing the index after a deletion** in the pop-based version, which skips the element that
  slid into the vacated slot and breaks on any run of length ≥ 3.
- **Claiming O(1) space while using `set` or a second list.** If you say O(1), every allocation in
  the function must be a scalar.
- **Not saying why "sorted" matters.** On an Easy problem the algorithm is not what is being
  assessed. "Sorted means duplicates are adjacent, so a single comparison replaces a set lookup"
  is the sentence the interviewer is listening for.

---

# 19. Pattern Recognition

## Main Pattern

**Two pointers, same direction, different speeds — in-place compaction.** A `read` head that
visits everything and a `write` head that marks the boundary of the answer being assembled in the
front of the same array.

## What clues should make me think of it?

- The problem says **in-place** and asks for a **length/count** back rather than a new container.
- The tail of the array is explicitly declared don't-care, i.e. you may leave debris.
- The keep-or-drop decision is **local** — decidable from the current element plus a small,
  O(1)-sized summary of what you have already kept. Here that summary is one value.
- Order must be preserved, which rules out the swap-with-last variant and forces the write head to
  move strictly forward.
- Sorted input plus a question about duplicates. Sortedness is what shrinks the "what have I
  already emitted?" state down to O(1).

## When should I NOT use this pattern?

- When the keep-decision is **not local** — unsorted input with duplicates, for instance, needs a
  hash set of everything seen, which is O(n) space and a different pattern entirely.
- When elements must move **rightwards** or the array must grow. Then a forward write head
  overwrites unread data; scan from the back instead (as in *Merge Sorted Array*).
- When you must **preserve** the removed elements rather than discard them — that is a partition
  or a stable-sort problem, not a compaction.
- When the output length is not bounded by the input length, so there is no room to build the
  answer in place.

## Related pattern

**Remove Element** (LC 27) is the same skeleton with the predicate `nums[read] != val` and no
order requirement — which is why it also admits a swap-with-last variant that this problem does
not. **Move Zeroes** (LC 283) is the same skeleton plus a cleanup pass that zero-fills the tail,
because there the tail is *not* don't-care. **Remove Duplicates from Sorted Array II** (LC 80)
keeps at most two copies by anchoring on `nums[write - 2]`; that generalisation is exactly why the
`write`-based anchor is the one to internalise (section 21). And **Remove Duplicates from Sorted
List** (LC 83) is the same idea on a linked list, where the write head disappears entirely because
you can just relink `node.next`.

---

# 20. Interview Follow-Ups

**"Now keep at most two copies of each value."**
That is LC 80. Start `write = 2` and change the test to
`if write < 2 or nums[read] != nums[write - 2]`. One anchor index changes. This is the follow-up
that pays off the `nums[write-1]` choice — see section 21 for a verified counterexample showing
that the `nums[read - 2]` analogue is actually *wrong*.

**"At most `m` copies?"**
Same shape: `if write < m or nums[read] != nums[write - m]`. Still O(n) time, O(1) space, still one
pass. The anchor is always relative to the *answer*, never to the input.

**"What if the array is not sorted?"**
The single comparison stops being sufficient, because equal values are no longer adjacent. Either
keep a `set` of emitted values — O(n) time, O(n) space, order preserved — or sort first at
O(n log n) and reuse this exact code. This is the follow-up that shows what sortedness was buying,
and the right thing to say is *which* of the two costs you would rather pay: if order must be
preserved, the set; if not, sorting keeps the space at O(1) (for an in-place sort) at the cost of
the log factor.

**"Return the run lengths too."**
Carry a parallel counter that resets on each new run, or a second output list. Still one pass;
space becomes O(k) only because the output is that big.

**"Do it on a singly linked list."**
LC 83. No write pointer needed — walk with one pointer and set `node.next = node.next.next`
whenever the next value repeats. O(n) time, O(1) space, and the "tail debris" problem vanishes
because the discarded nodes simply become unreachable.

**"Can you beat O(n)?"**
Yes, in reads: exponential search over runs, `O(k log(n/k))`. Section 21 has the code and section
11 has the measurements. The right framing is "yes asymptotically, and it is actually faster here
at `k = 201`, but it is more code with more places to put an off-by-one, so I'd only reach for it
if profiling said the scan was the bottleneck."

**"What if the array doesn't fit in memory?"**
The algorithm is already a single forward pass with O(1) state, so it streams unchanged: read a
value, emit it only if it differs from the last emitted one. That property — sequential access,
constant state — is worth naming, because it is what makes this pattern the basis of `uniq(1)`
and of merge-phase deduplication in external sorts.

---

# 21. Alternative Optimal Approach

Two alternatives, for two different reasons.

### A. Anchoring on the previous *input* element instead of the last *kept* one

```python
from typing import List


class Solution:
    def removeDuplicates(self, nums: List[int]) -> int:
        if not nums:
            return 0

        write = 1
        for read in range(1, len(nums)):
            # Compare against the ORIGINAL previous element instead of the last
            # kept one. Safe here only because we never overwrite nums[read - 1]
            # with a different value before we read it.
            if nums[read] != nums[read - 1]:
                nums[write] = nums[read]
                write += 1

        return write
```

This is correct — the differential test agrees with the primary version on every random input —
and you will see it in plenty of published solutions. Its correctness rests on a *clobbering
argument*, not on a meaning: writes land at index `write <= read`, and when `write == read` the
write is a self-assignment, so `nums[read - 1]` still holds its original value at the moment it is
read.

That argument is fragile, and it breaks under the most natural generalisation. For the
at-most-two variant (LC 80), the write-anchored test `nums[read] != nums[write - 2]` is correct,
while the read-anchored `nums[read] != nums[read - 2]` **fails** — verified counterexample:

```text
nums = [0, 0, 0, 2, 2]
read-anchored at-most-two  -> k = 3, prefix [0, 0, 2]      (wrong)
write-anchored at-most-two -> k = 4, prefix [0, 0, 2, 2]   (correct)
```

It fails because by `read = 4` the slot `nums[2]` has already been overwritten from `0` to `2`, so
the comparison consults a value that no longer exists in the input. Prefer `nums[write - 1]`: it
names the right concept, and it keeps working when the problem changes.

### B. Exponential search over runs — genuinely sublinear when `k ≪ n`

```python
from typing import List


class Solution:
    def removeDuplicates(self, nums: List[int]) -> int:
        n = len(nums)
        write = 0
        read = 0

        while read < n:
            value = nums[read]
            nums[write] = value
            write += 1

            # Probe forward in doubling steps for the end of this run of `value`.
            step = 1
            while read + step < n and nums[read + step] == value:
                step *= 2

            # nums[low] == value; nums[high] differs, or high is off the end.
            low = read + step // 2
            high = min(read + step, n)
            while low + 1 < high:
                mid = (low + high) // 2
                if nums[mid] == value:
                    low = mid
                else:
                    high = mid

            read = high

        return write
```

For each run it emits the value, doubles a probe distance until it overshoots the run's end, then
binary-searches inside the final bracket `(low, high]` to find the exact boundary, and jumps
there. The bracket is valid because the doubling loop exits with `nums[read + step//2] == value`
(the last successful probe) and either `nums[read + step] != value` or `read + step >= n`.

A run of length `L` costs `O(log L)` probes plus `O(log L)` binary-search steps, so `k` runs cost
`O(k log(n/k))` — beating `O(n)` whenever `k = o(n / log n)`. Measured numbers are in section 11:
17× fewer reads and 4× faster at `n = 30000, k = 201`; about 3.6× *slower* when every element is
distinct, because each run then pays Python-level loop overhead for a single element.

Why it is still not the interview answer: it is four times the code, it has three separate
off-by-one opportunities (`step // 2`, `min(read + step, n)`, and the `low + 1 < high` loop
condition), and the O(n) scan is already fast enough for every constraint on this page. Know it as
the answer to "can you do better than reading everything?" — and because the same
gallop-then-binary-search idea is what makes Timsort's merge fast.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Two pointers, same direction — slow `write` / fast `read` in-place compaction
**Brute Force:** Walk the array and `pop` any element equal to its predecessor; return the new
length
**Brute Time:** O(n²) — the loop is O(n), but each `pop` memmoves the whole tail; 1.14 s on
30,000 identical elements
**Bottleneck:** Every surviving element is relocated once per preceding deletion, one index at a
time, to preserve a contiguity the problem explicitly does not want
**Key Insight:** The tail is don't-care, so stop deleting and start overwriting — a keeper's final
index is just "how many keepers so far", which is an integer, not a data structure
**Optimal Algorithm:** `write = 1`; for each `read` from 1, if `nums[read] != nums[write-1]` then
`nums[write] = nums[read]` and `write += 1`; return `write`
**Optimal Time:** O(n) — exactly `n-1` comparisons and `k-1` assignments, no shifting
**Optimal Space:** O(1) — two integers, nothing allocated
**Invariant:** `nums[0 .. write-1]` holds the distinct values of the original `nums[0 .. read-1]`
in order, and `write <= read` always, so a write never destroys unread data
**Main Edge Case:** `[42] * 30000` — one distinct value at the length limit; where the `pop`
version dies
**Main Coding Trap:** `write` starts at **1**; with `write = 0` the anchor `nums[-1]` silently
reads the last element of the array instead of raising

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` files,
no notebooks. Searching by problem title, LeetCode slug
(`remove-duplicates-from-sorted-array`), numbered filename and topic folder found nothing to
audit against.

If an implementation appears later, five checks decide whether it is right: (a) does it mutate the
caller's array rather than return a new one; (b) does the returned `k` match the number of correct
values actually sitting in `nums[0 … k-1]` — test the prefix, never just the count; (c) does the
write pointer start at 1, or does it start at 0 and quietly compare against `nums[-1]`; (d) is the
assignment before the increment; and (e) is there any `pop`, `del`, `remove`, `insert` or slice
assignment inside the loop, which would make an apparently linear function quadratic. A sixth,
cheaper check: the function must allocate nothing — no `set`, no list comprehension, no `sorted`
— or the O(1) space claim is false.
