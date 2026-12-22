# Merge Sorted Array

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/merge-sorted-array
**Topics:** Array, Two Pointers, Sorting
**Main Pattern:** Two pointers merging **backwards** into the free tail (in-place merge)
**CSV Position:** 40
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given two arrays that are **already sorted** in non-decreasing order, plus two counts.
`nums2` holds `n` real values. `nums1` is longer than it needs to be: its length is exactly
`m + n`, of which the first `m` slots hold real values and the last `n` slots are padding. We
must produce the sorted merge of the two, written **into `nums1` itself**, and return nothing.

The details that actually shape the code:

- **The destination is also one of the sources.** `nums1` is both an input and the output
  buffer. That aliasing is the entire problem. Every write into `nums1` risks destroying a value
  we have not read yet, and avoiding that is what the algorithm is about.
- **The room already exists.** `len(nums1) == m + n`, so we never allocate, never append, never
  resize. The `n` free slots are at the **end**, at indices `m` through `m + n - 1`. Where the
  free space physically sits turns out to decide the whole approach.
- **The padding zeros are padding, not sentinels.** `0` is a perfectly legal value
  (`-10^9 <= nums1[i] <= 10^9`), so you cannot find the boundary by scanning for zeros and you
  cannot treat a `0` you encounter as "empty". `m` is the only source of truth about where the
  real data ends. In fact nothing in the algorithm should ever *read* a padding slot — which
  means it would work identically if the padding held garbage.
- **"Non-decreasing", not "increasing"** — duplicates are allowed, both within an array and
  across the two.
- **In-place, returning `None`.** In Python this has a specific trap: rebinding the parameter
  (`nums1 = something`) changes nothing the caller can see. Only mutation through the existing
  object counts.
- **Both `m` and `n` can be `0`** (`0 <= m, n <= 200`), though not simultaneously
  (`1 <= m + n <= 200`). So "one array is empty" is a real, testable case in both directions.
- The stated follow-up asks for **O(m + n) time**.

What makes it non-trivial despite the EASY tag: everyone knows how to merge two sorted lists —
you take the smaller head repeatedly. The twist is that the standard merge writes into a *fresh*
array, and here there is no fresh array. Doing it in place, without a copy, requires noticing
something about *which end* of `nums1` is safe to write to.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it and stress the two facts that matter: both inputs are already sorted, and the
   output has to land inside one of the inputs.
2. Confirm the shape: `len(nums1) == m + n`, the last `n` slots are spare, and the return value
   is `None`.
3. Say that `0` is a legal value so the padding cannot be used as a marker.
4. Name the simple solution (dump `nums2` into the tail and sort), give its cost, then say
   plainly why you would not stop there — it discards the sortedness you were handed.
5. Then reach for the merge, and immediately hit the aliasing problem out loud. Let the
   interviewer watch you solve it rather than presenting the back-to-front trick as a fact.

Something you could actually say:

> "So both arrays are already sorted, `nums1` has exactly `m + n` slots with the last `n` as
> padding, and the merged result has to end up in `nums1` — I return nothing.
>
> The five-second answer is to copy `nums2` into the padding and call `sort()`, which is
> O((m+n) log(m+n)). It works, but it throws away the fact that both halves are already sorted,
> and the follow-up explicitly asks for O(m+n), so let me do a real merge.
>
> A merge is two pointers taking the smaller head each time — but normally I'd write the output
> into a new array, and here the output goes into `nums1`, which I'm also reading from. If I
> fill from the front, the very first write can clobber a value I still need: with
> `nums1 = [4,5,6,_,_,_]` and `nums2 = [1,2,3]`, writing the 1 into slot 0 destroys the 4.
>
> But look at where the free space is — it's at the *back*. Slots `m` through `m+n-1` hold
> nothing I care about. So if I fill from the back instead, my first few writes are guaranteed
> to be harmless, and to fill the back first I need to produce the *largest* element first. So
> I run the merge in reverse: compare the two largest remaining and put the bigger one in the
> highest free slot. That's O(m+n) time and O(1) space."

---

# 3. Clarifying Questions

- Do you want the result written into `nums1` in place, or may I return a new array? (Confirms
  the `None` return before you write a `return` statement you'd have to delete.)
- Is `len(nums1)` guaranteed to be exactly `m + n`, or could there be more slack?
- Are the padding slots guaranteed to be zeros, or is that just how the examples are printed —
  can I assume nothing about them?
- Can either `m` or `n` be zero? Can both?
- Are duplicate values possible within an array and across the two arrays?
- Am I allowed to modify `nums2`? (I will not, but it is worth establishing.)
- Is there a memory constraint, or is an O(m) scratch copy acceptable? (This is really asking
  "do you want the O(1)-space version?", and the answer is almost always yes.)

**Which constraints decide the algorithm — and the honest answer is: not the size ones.**
`m + n <= 200` is tiny. Every approach on this page finishes in microseconds; you could bubble
sort it. So unlike most problems, performance is *not* what forces the answer. Two other things
do. First, the explicit follow-up asks for O(m + n), which rules out sorting as a final answer.
Second, and more interesting, the *shape* constraint `nums1.length == m + n` is a strong hint:
the problem went out of its way to hand you exactly enough room, inside the array you must write
to. When a problem pre-sizes your output buffer like that, it is telling you the intended
solution writes directly into it with no scratch space. The value range `±10^9` matters for one
narrow reason only — it forbids using any particular number (`0`, `-1`, `float('-inf')` as an
actual stored value) as a sentinel.

---

# 4. What Should I Notice?

### Both inputs are already sorted

Sorting the combination costs O(k log k) and *rediscovers* information you were given for free.
Whenever both inputs to a combine step are already ordered, the operation you want is a
**merge**, not a sort — that is the entire reason merge sort is O(n log n) rather than O(n²).
The moment you see "two sorted arrays" in a problem statement, "two pointers walking them in
parallel" should be the first thing you reach for.

### The output buffer *is* one of the inputs

This is the clue that makes the problem more than a warm-up. Standard merge pseudocode assumes
a third, separate destination. Here `nums1` plays two roles at once, so every write is a
potential self-inflicted wound. Any time you see "do this in place" attached to an operation
whose textbook form uses a scratch buffer, the real question is: **which writes are provably
safe, and in what order do I have to perform them?**

### The free space is at the **back**, and that is not a cosmetic detail

Indices `m .. m+n-1` contain nothing anyone will ever read. That is `n` slots of guaranteed-safe
write space, and it is at the high end of the array. A merge fills its destination in one
consistent direction, so the direction is dictated by where the safe space is: **start where it
is safe.** Since the safe region is the tail, the first thing written must be the value that
belongs at the tail — the **largest** element. So the merge runs in reverse, taking the larger
of the two tails each time. The insight is not "backwards merges are a trick"; it is "fill the
free space first, and the free space happens to be at the back".

### Contrast: why filling from the front forces shifting

Suppose you insist on filling from index 0 up. To write the overall minimum into `nums1[0]`, you
must first do something about whatever `nums1[0]` currently holds. There are only three options,
and all of them cost you something:

- **Shift `nums1[i..m-1]` one slot right** to open a gap. Each insertion of a `nums2` element
  moves up to `m` values, so inserting all `n` of them is O(m·n) — 40,000 moves at the maximum
  constraints, and Θ(m·n) in general. This is insertion sort wearing a disguise.
- **Copy `nums1[:m]` into a scratch array first**, then merge from the front reading the copy.
  That is O(m+n) time — fine — but O(m) extra space, so it fails the spirit of "merge in place".
- **Swap instead of overwrite**, pushing the displaced value into `nums2` or further down
  `nums1`. This destroys the sortedness of whichever array receives the displaced value, so you
  end up needing to re-sort and it is not actually simpler.

Going backwards has none of these problems, because the first `n` writes land in slots nobody
will ever read, and (as section 7 shows) the write pointer provably never catches the read
pointer after that. **The direction is the whole insight.**

### The padding zeros are values, not markers

`nums1 = [0, 2, 0, 0], m = 2, nums2 = [-1, 1]` merges to `[-1, 0, 1, 2]`. The `0` at index 0 is
real data; the `0`s at indices 2 and 3 are padding. Any code that locates the boundary by
scanning for zeros gets `m` wrong here. Trust `m`, never the contents.

### `m + n <= 200`

Small enough that complexity is not the gate. Read this as: the interviewer is judging the
*technique* — specifically whether you spot the backwards fill — not your ability to squeeze
nanoseconds.

---

# 5. Brute-Force Approach

## Intuition

The two arrays need to become one sorted array, and `nums1` already has room for everything. So
put everything in `nums1` and let a sort figure out the order. It ignores the fact that the
inputs are sorted, but it is unambiguously correct and takes two lines.

## Algorithm

1. For `index` from `0` to `n - 1`, copy `nums2[index]` into `nums1[m + index]`. This exactly
   fills the padding region and does not disturb `nums1[0..m-1]`.
2. Call `nums1.sort()` to sort the whole `m + n` array in place.
3. Return nothing — `nums1` has been mutated.

Step 1 must write into the padding, not append: `nums1` already has the right length, and
appending would make it too long.

## Python Code

```python
from typing import List


class BruteForceSolution:
    def merge(self, nums1: List[int], m: int, nums2: List[int], n: int) -> None:
        # Drop nums2 into the padding at the end of nums1, then sort the whole
        # thing and let the sort figure out the ordering.
        for index in range(n):
            nums1[m + index] = nums2[index]

        nums1.sort()
```

## Time Complexity

The copy loop is Θ(n). The sort dominates: a comparison sort on `k = m + n` elements is
**O(k log k) = O((m + n) log(m + n))** in the general worst case, and that is the honest bound to
state for "the algorithm is: sort".

One caveat you should be able to give if pushed, because it is true and interviewers like
precision: CPython's Timsort detects existing ascending runs, and after step 1 the array
contains exactly **two** ascending runs. Timsort will find them and merge them with a single
galloping merge, so *in CPython specifically* this code runs in close to O(k) comparisons. That
is a property of the library's implementation, not of the algorithm you described. If you were
asked to implement the sort yourself you would get O(k log k), and if you claim O(k) you are
really claiming credit for Timsort doing the merge you refused to write.

## Space Complexity

**O(1)** in the sense that nothing is allocated proportional to the input by *your* code — but
Timsort's merge buffer needs up to `O(k)` temporary storage in the worst case, so
"`sort()` is in-place" is not quite the same as "`sort()` is O(1) space". At `k <= 200` this is
irrelevant to correctness; it is worth knowing so you do not overclaim.

## Why This Approach Is Too Slow / Not Ideal

Not "too slow" — at `k <= 200` it finishes instantly, and saying otherwise would be wrong. The
objections are about wasted information and about what the question is testing:

1. **It re-derives facts it was given.** The sort will compare `nums1[0]` against `nums1[1]` in
   order to conclude that `nums1[0] <= nums1[1]` — which the problem statement already told us.
   Across the `m` elements of `nums1` and the `n` elements of `nums2`, we were handed
   `(m-1) + (n-1)` ordering facts for free and then paid to rediscover them. The *only* thing we
   genuinely do not know is how the two runs interleave, and pinning that down needs at most
   `m + n - 1` comparisons.
2. **It fails the stated follow-up**, which explicitly asks for O(m + n).
3. **It does not scale conceptually.** The whole reason merging is a named primitive is that it
   works on data too large to sort, or too large to hold — external merge sort, merging sorted
   log files, merging `k` sorted streams. A solution built on "call sort" cannot be adapted to
   any of those; a two-pointer merge can, unchanged.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The sort spends its comparisons re-establishing order *within* `nums1[0..m-1]` and *within*
`nums2`, which was given. Concretely, an O(k log k) sort makes about `k log₂ k` comparisons —
roughly 1500 at `k = 200` — where a merge needs at most `k - 1`, about 199. The factor of
`log k` is pure re-derivation.

The deeper way to see it: sorting is the wrong *primitive*. Sorting answers "what is the order
of these `k` arbitrary items?"; we are asking the much narrower question "how do these two
already-ordered runs interleave?" A `k log k` algorithm answering a `k`-sized question is doing
work the question does not contain.

## What information do I wish I had?

Here the wish is unusual: **I do not need any information I do not already have.** Both arrays
are sorted, so at any moment the smallest unplaced value is one of two candidates — the head of
whatever remains of `nums1`, or the head of whatever remains of `nums2`. One comparison settles
it. That is the classic two-pointer merge, it is O(m + n), and everyone can write it.

So the wish has to be re-aimed at the actual obstacle:

> "I know exactly which value to place next. What I wish I had is **somewhere safe to put it.**"

That is the real problem. A textbook merge writes into a third array. We have no third array,
and our destination is simultaneously our source.

## What data structure or technique provides that?

Take the obstacle seriously and enumerate the options.

**Option A — merge from the front, in place.** Write the merged minimum into `nums1[0]`, then
`nums1[1]`, and so on. This breaks immediately: with `nums1 = [4,5,6,_,_,_]`, `m = 3`,
`nums2 = [1,2,3]`, the first write puts `1` into slot 0 and the `4` is gone before we ever read
it. The write pointer *leads* the `nums1` read pointer, and in that configuration overwriting is
always destructive.

**Option B — merge from the front, but shift to make room.** Every time a `nums2` element must
be inserted before the current `nums1` element, slide the rest of `nums1` one place right. Each
insertion moves up to `m` elements, so `n` insertions cost **Θ(m·n)** — worse than the sort we
were trying to beat, and a strictly worse algorithm than the brute force. Reject.

**Option C — merge from the front, after copying `nums1[:m]` aside.** Now the sources and the
destination are genuinely separate and the standard merge works verbatim. **O(m + n) time**, but
**O(m) extra space**. This is correct, it is the code you would write for merge sort's merge
step, and it is worth keeping in your pocket (section 21) — but it spends memory to dodge the
problem rather than solving it.

**Option D — look at where the safe space actually is.** Slots `m .. m+n-1` are padding. Nothing
will ever read them. Those are `n` writes that are *free*. They are at the **high** end of the
array. A merge fills its destination monotonically in one direction, so if the guaranteed-safe
region is the tail, fill the tail first — and the value that belongs in the tail is the
**largest**. So compare the two *largest* remaining values instead of the two smallest, and walk
all three pointers **downwards**.

Option D needs no new data structure at all. The technique is just: **three descending indices —
one read pointer per input, one write pointer — moving right to left.**

Why is it safe past the first `n` writes? Because of a counting fact that is worth stating
exactly, since it is the difference between "this seems to work" and "I can prove this works".
Let `write` be the output index and `i` the `nums1` read index. Initially `write = m+n-1` and
`i = m-1`, so `write - i = n`. Every iteration decrements `write` by one. It decrements `i` only
when we take from `nums1`. So:

```
write - i  =  n - (number of elements taken from nums2 so far)
```

Since at most `n` elements can ever be taken from `nums2`, `write >= i` **always**. And before
any `nums2`-take, at most `n - 1` have happened, so `write - i >= 1`, i.e. `write > i` strictly.
Putting those together: when we copy `nums1[i]` to `nums1[write]` we have `write >= i`, so at
worst it is a harmless self-copy; and when we write a `nums2` value we have `write > i`, so the
slot we clobber is strictly beyond the last unread `nums1` element. **No unread value is ever
destroyed.** The gap `write - i` is exactly the count of `nums2` elements still to be placed,
and it is a budget we can never overspend.

## What complexity does that remove?

- Against the brute force: **O((m+n) log(m+n)) → O(m+n)** time. The `log` factor was pure
  re-derivation of given information.
- Against Option B: **Θ(m·n) → Θ(m+n)**, by never moving an element twice.
- Against Option C: **O(m) → O(1)** auxiliary space, by writing into the free tail instead of
  duplicating the prefix.

The optimal version is simultaneously the fastest *and* the most memory-frugal of the four, and
the only thing that bought all of it was choosing to fill the array from the end.

---

# 7. Optimal Approach

## Core Idea

Run the merge backwards. Keep three indices, all moving right to left:

- `i = m - 1` — the last unconsumed real element of `nums1`,
- `j = n - 1` — the last unconsumed element of `nums2`,
- `write = m + n - 1` — the highest slot not yet finalised.

At each step, the largest unplaced value is `max(nums1[i], nums2[j])`. Write it into
`nums1[write]`, step the pointer it came from down by one, and step `write` down by one.

Stop when `nums2` is exhausted (`j < 0`). At that moment whatever remains in `nums1[0..i]` is
already sitting in its final position, so there is nothing left to do — see the invariant below
for why.

## Why This Works

Three things have to be true, and each has a one-line reason.

**We always pick the correct next value.** Both arrays are sorted, so the largest unconsumed
value overall must be the last unconsumed value of one of them — `nums1[i]` or `nums2[j]`.
Nothing else is a candidate. One comparison decides between them.

**Writing there never destroys anything we still need.** By the gap identity from section 6,
`write - i` is exactly the number of `nums2` elements still to be placed, which is `>= 0` always
and `>= 1` immediately before any write of a `nums2` value. So a `nums1` value is only ever
copied to a slot at or above its own index (self-copy at worst), and a `nums2` value only ever
lands strictly above the last unread `nums1` element. The region `nums1[i+1 .. write]` is dead
space that no future read will touch.

**Stopping when `nums2` runs out is correct, not lazy.** When `j` becomes `-1`, all `n` elements
of `nums2` have been placed, so the gap identity gives `write - i = n - n = 0`, i.e.
`write == i`. The unconsumed `nums1` values occupy indices `0..i`, and the slots still to be
filled are `0..write` — the same range. They are already in place, already in order, and they
are already the `i + 1` smallest values overall. Copying them onto themselves would be correct
but pointless. Note the asymmetry: there is no matching shortcut for `nums1` running out first,
which is exactly why the code needs an `i >= 0` guard but no `j >= 0` guard inside the body.

## Invariant

**At the top of every iteration:**

1. `nums1[write+1 .. m+n-1]` holds the largest `(m+n-1-write)` values of the final merged array,
   already in sorted order and already in their final positions.
2. `nums1[0 .. i]` still holds the original, untouched, sorted prefix of `nums1`, and `nums2[0 .. j]`
   is untouched. Together these are exactly the values not yet placed.
3. `write - i == n - 1 - j`, the number of `nums2` elements still unplaced. Hence `write >= i`
   always, and `write > i` whenever the next write will come from `nums2`.
4. Every value in `nums1[0..i]` and `nums2[0..j]` is `<=` every value already written to
   `nums1[write+1 ..]`.
5. `nums1[i+1 .. write]` is dead space — nothing will ever read it.

Property 1 is what makes the answer correct at the end; property 3 is what makes the writes
safe throughout; property 5 is why we may overwrite freely without bookkeeping.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `i = m - 1`, the index of the last real element of `nums1`. If `m == 0` this is `-1`,
   which is correct and needs no special case.
2. Set `j = n - 1`, the index of the last element of `nums2`.
3. Set `write = m + n - 1`, the last slot of `nums1`.
4. Loop **while `j >= 0`** — that is, while `nums2` still has values to place. Do **not** loop on
   `write >= 0`; section 16 explains why that version is actively dangerous in Python.
5. Inside the loop, decide where the next value comes from:
   - If `i >= 0` **and** `nums1[i] > nums2[j]`, the `nums1` value is larger: set
     `nums1[write] = nums1[i]` and decrement `i`.
   - Otherwise take from `nums2`: set `nums1[write] = nums2[j]` and decrement `j`.
     The `else` branch deliberately absorbs three situations at once — `nums1` is exhausted
     (`i < 0`), `nums2`'s value is strictly larger, and the two are equal. All three want the
     same action.
6. Decrement `write`. Do this once, after the `if/else`, not inside both branches.
7. When the loop ends, return nothing. `nums1[0..i]` is already correct and needs no copying.

The short-circuit in step 5 is load-bearing: `i >= 0` must be evaluated **before** `nums1[i]`.
Python's `and` short-circuits left to right, so writing the guard first means `nums1[i]` is never
evaluated when `i == -1` — which would otherwise silently read `nums1`'s *last* element.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def merge(self, nums1: List[int], m: int, nums2: List[int], n: int) -> None:
        i = m - 1           # last real element of nums1
        j = n - 1           # last element of nums2
        write = m + n - 1   # last slot of nums1

        # Once nums2 is exhausted, everything still in nums1[0..i] is already
        # sitting in its final position, so there is nothing left to do.
        while j >= 0:
            if i >= 0 and nums1[i] > nums2[j]:
                nums1[write] = nums1[i]
                i -= 1
            else:
                nums1[write] = nums2[j]
                j -= 1
            write -= 1
```

---

# 10. Optimal Complexity

## Time Complexity

**O(m + n)**, and it is a hard bound, not amortized.

Each iteration of the loop consumes exactly one element — it decrements `i` or `j`, never
neither. `i` can be decremented at most `m` times before it goes negative and the `i >= 0` guard
permanently routes everything to the `else` branch; `j` can be decremented at most `n` times
before the loop condition fails. So the loop body executes at most `m + n` times, and each
execution does a fixed amount of work: at most two array reads, one comparison, one array write,
two decrements.

The bound is often better than `m + n`: the loop stops the moment `nums2` is drained, so if every
`nums2` value is larger than every `nums1` value the loop runs exactly `n` times and the `m`
elements of `nums1` are never touched at all. The worst case (`m + n` iterations) happens when
the smallest overall value comes from `nums2`, forcing the loop to run until `j` hits `-1` at the
very bottom of the array.

## Space Complexity

**O(1)** auxiliary. Three integer indices, nothing else. No copy of `nums1`, no temporary array,
no recursion, so no stack frames either. The mutation of `nums1` is the required output, not
working space, and `nums2` is never modified.

This is the concrete payoff over the forward merge (section 21), which is also O(m + n) time but
needs O(m) scratch space for the snapshot of `nums1[:m]`.

---

# 11. Why Is This Optimal?

**Time: yes, up to constant factors — with two independent arguments.**

*Writes.* Take `nums1 = [n+1, n+2, …, n+m]` padded, and `nums2 = [1, 2, …, n]`. Afterwards every
one of the `m + n` slots of `nums1` must hold a value different from the one it held before. Each
slot must therefore be written at least once, forcing **Ω(m + n)** writes. Our algorithm performs
at most `m + n` writes. Matching.

*Comparisons.* Deciding the merge means identifying which of the `C(m+n, m)` possible
interleavings is the right one. When `m = n`, `log₂ C(2n, n) = 2n − Θ(log n)`, so an
information-theoretic argument forces **Ω(m + n)** comparisons in the worst case for balanced
sizes. Our algorithm uses at most `m + n − 1`. Matching.

**Space: O(1) cannot be beaten.** You cannot use less than a constant amount of extra memory.

**Where I would not overclaim.** The comparison bound above is tight only when `m` and `n` are
comparable. If the arrays are wildly lopsided — say `m = 10`, `n = 10^6` — a *galloping* merge
(binary-search each of the `m` small-array elements into the big one) needs only
`O(m log(n/m))` comparisons, far fewer than `m + n`. That does not make our algorithm
asymptotically wrong, because you still must physically write `Ω(m + n)` slots, so total time
stays Θ(m + n). But "minimum comparisons" and "minimum time" are different objectives here, and
claiming comparison-optimality for all size ratios would be false. (Timsort's galloping mode
exists precisely to exploit this case.)

**One more honest note:** at `m + n <= 200` the practical fastest solution in CPython is almost
certainly `nums1[:] = sorted(nums1[:m] + nums2)`, because it runs entirely in C while our loop
runs in interpreted bytecode. That is a constant-factor statement about the interpreter, not an
algorithmic one, and it is not the answer the question is asking for.

---

# 12. Correctness Reasoning

**Nothing readable is ever overwritten.** By invariant 3, `write - i` equals the number of
`nums2` elements still unplaced, which starts at `n` and decreases by exactly one per
`nums2`-take. Before any `nums2`-take, at most `n − 1` takes have occurred, so `write − i ≥ 1`
and the destination slot is strictly above `i` — beyond the untouched prefix `nums1[0..i]`. On a
`nums1`-take the gap is unchanged, so `write ≥ i` and the copy is either forward or onto itself.
Hence `nums1[0..i]` is intact at every moment, which is exactly what invariant 2 requires.

**Each written value is the correct one.** Suppose invariants 1–4 hold at the top of an
iteration. The unplaced values are precisely `nums1[0..i] ∪ nums2[0..j]`, and both are sorted, so
their maximum is `max(nums1[i], nums2[j])` (or just `nums2[j]` when `i < 0`). That is exactly what
the `if/else` selects. It is written to `nums1[write]`, which by invariant 4 is `<=` everything
already placed above it — so the suffix stays sorted and invariant 1 is re-established with
`write` one smaller.

**Ties are handled and lose nothing.** When `nums1[i] == nums2[j]`, the condition `nums1[i] > nums2[j]`
is false and we take from `nums2`. Both values are equal so the resulting array is identical
either way; using `>` rather than `>=` is nevertheless the better default because it makes the
merge *stable* in the conventional sense — with equal keys, the `nums1` element ends up at the
lower index, i.e. first. That only becomes observable if you generalise to records with keys and
payloads, but it costs nothing to get right now.

**Termination.** Every iteration decrements `i` or `j`. `i` can only be decremented `m` times
before `i < 0` permanently forces the `else` branch, after which every iteration decrements `j`.
So `j` reaches `−1` in at most `m + n` iterations and the loop exits.

**The early exit is correct.** Shown in section 7: when `j < 0`, the gap identity gives
`write == i`, so the unplaced values `nums1[0..i]` already occupy exactly the slots `0..write`
that remain to be filled, in the right order. They are the smallest `i + 1` values overall by
invariant 4. Nothing further is required.

**`m == 0` and `n == 0` need no special case.** With `n == 0`, `j` starts at `−1` and the loop
body never runs; `nums1` is left untouched, which is the correct answer. With `m == 0`, `i`
starts at `−1`, the `i >= 0` guard is false forever, and every iteration copies from `nums2`,
filling `nums1` with `nums2` in order.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `n == 0` (nothing to merge in) | `nums1 = [1], m = 1, nums2 = [], n = 0` | A loop on `write >= 0` reads `nums2[-1]`, which on an **empty** list raises `IndexError` | `j` starts at `-1`, so `while j >= 0` never runs and `nums1` is returned untouched |
| `m == 0` (nums1 is all padding) | `nums1 = [0], m = 0, nums2 = [1], n = 1` | Treating the padding `0` as a real element and merging it in, giving `[0]` or `[0,1]` | `i` starts at `-1`, the `i >= 0` guard is false throughout, and every slot is filled from `nums2` |
| nums2 exhausted first (all its values larger) | `nums1 = [1,2,3,0,0,0], m = 3, nums2 = [4,5,6]` | Looping on `write >= 0`: once `j = -1`, Python's `nums2[-1]` silently wraps to the last element. Measured output: `[6,6,6,4,5,6]` | The loop condition is `j >= 0`, so it stops after 3 writes and leaves `nums1[0..2] = [1,2,3]` exactly where it already was |
| nums1 exhausted first (all its values larger) | `nums1 = [4,5,6,0,0,0], m = 3, nums2 = [1,2,3]` | Dropping the `i >= 0` guard: `nums1[-1]` reads the just-written `6` and the array fills with garbage | The guard short-circuits before `nums1[i]` is evaluated, so the `else` branch drains `nums2` |
| Ties across the two arrays | `nums1 = [2,0], m = 1, nums2 = [2], n = 1` | `>=` vs `>` confusion, or an equality branch that consumes both pointers and drops a value | `>` is false on equality, so exactly one value is taken per iteration; the result is `[2,2]` |
| A real `0` inside the live prefix | `nums1 = [0,2,0,0], m = 2, nums2 = [-1,1]` → `[-1,0,1,2]` | Locating the boundary by scanning for zeros instead of trusting `m` | `m` is the only thing consulted; padding slots are written but never read |
| Negatives and mixed signs | `nums1 = [-3,-1,0,0], m = 2, nums2 = [-5,-2]` → `[-5,-3,-2,-1]` | Initialising a sentinel to `0` or assuming values are non-negative | No sentinels exist; only real elements are ever compared |
| Maximum constraints | `m + n = 200`, values at `±10^9` | Recursion, an O(m·n) shifting insert, or overflow in a fixed-width language | One iterative pass of at most 200 steps; Python ints are arbitrary precision (in C++ these still fit in `int32`) |

---

# 14. Dry Run the Optimal Solution

**Trace 1 — the official example, including a tie and an early exit.**
`nums1 = [1,2,3,0,0,0]`, `m = 3`, `nums2 = [2,5,6]`, `n = 3`.

| step | i | j | write | nums1[i] | nums2[j] | `nums1[i] > nums2[j]`? | wrote | nums1 after |
| ---- | - | - | ----- | -------: | -------: | ---------------------- | ----- | ----------- |
| 1 | 2 | 2 | 5 | 3 | 6 | no → take nums2 | 6 | `[1,2,3,0,0,6]` |
| 2 | 2 | 1 | 4 | 3 | 5 | no → take nums2 | 5 | `[1,2,3,0,5,6]` |
| 3 | 2 | 0 | 3 | 3 | 2 | **yes** → take nums1 | 3 | `[1,2,3,3,5,6]` |
| 4 | 1 | 0 | 2 | 2 | 2 | no (tie) → take nums2 | 2 | `[1,2,2,3,5,6]` |
| — | 1 | −1 | 1 | — | — | `j < 0`, loop exits | — | `[1,2,2,3,5,6]` ✔ |

Two things to point at. At step 3, `write = 3` while `i = 2`, so the write landed strictly above
the untouched prefix — that is the safety gap in action. And after step 3 index 2 briefly held a
stale duplicate `3`; it was dead space (invariant 5) and step 4 overwrote it. At the exit,
`write == i == 1` and `nums1[0..1] = [1,2]` were already final, which is why no copy loop is
needed.

**Trace 2 — nums1 drains first, exercising the `i >= 0` guard.**
`nums1 = [4,5,6,0,0,0]`, `m = 3`, `nums2 = [1,2,3]`, `n = 3`.

| step | i | j | write | source chosen | wrote | nums1 after |
| ---- | -- | -- | ----- | ------------- | ----- | ----------- |
| 1 | 2 | 2 | 5 | nums1 (6 > 3) | 6 | `[4,5,6,0,0,6]` |
| 2 | 1 | 2 | 4 | nums1 (5 > 3) | 5 | `[4,5,6,0,5,6]` |
| 3 | 0 | 2 | 3 | nums1 (4 > 3) | 4 | `[4,5,6,4,5,6]` |
| 4 | −1 | 2 | 2 | nums2 (`i < 0`) | 3 | `[4,5,3,4,5,6]` |
| 5 | −1 | 1 | 1 | nums2 (`i < 0`) | 2 | `[4,2,3,4,5,6]` |
| 6 | −1 | 0 | 0 | nums2 (`i < 0`) | 1 | `[1,2,3,4,5,6]` ✔ |

From step 4 onward, `i == −1` and the `i >= 0` guard short-circuits so `nums1[i]` is never
evaluated. Drop that guard and step 4 reads `nums1[-1]`, which by then holds the `6` we wrote in
step 1 — and the array fills with garbage.

---

# 15. How I Would Explain This While Coding

> "The lazy version is: copy `nums2` into the padding and call `sort()`. That's O(k log k) and it
> re-derives ordering the problem already gave me — I was handed `m−1` plus `n−1` ordering facts
> for free, and the only thing I actually don't know is how the two runs interleave, which is at
> most `k−1` comparisons.
>
> So I want a real merge: two pointers, take the smaller head each time. The catch is that a
> normal merge writes into a *third* array, and here my destination is one of my sources. If I
> fill `nums1` from the front, my first write can destroy a value I haven't read — `[4,5,6]`
> merged with `[1,2,3]`, writing the 1 into slot 0 loses the 4. I'd have to shift, which is
> O(m·n), or copy `nums1[:m]` aside, which is O(m) space.
>
> But the free space is at the *back* — slots `m` through `m+n−1` are padding. Those writes are
> free. So I fill from the back, which means I need the largest element first, which means I
> compare the two *largest* remaining and walk everything downwards.
>
> And that stays safe forever, not just for the first `n` writes: the gap between `write` and `i`
> is exactly how many `nums2` elements I still owe, so it never drops below zero, and it's
> strictly positive whenever I'm about to write a `nums2` value. So I can never clobber an
> unread `nums1` element.
>
> I loop while `j >= 0`, not while `write >= 0` — once `nums2` is drained, the leftovers in
> `nums1` are already exactly where they belong, and looping past that point would read
> `nums2[-1]`, which in Python silently wraps to the last element instead of erroring. Inside, I
> check `i >= 0` before touching `nums1[i]` so the short-circuit protects me when `nums1` drains
> first. O(m+n) time, O(1) space, and `m == 0` and `n == 0` both fall out with no special case."

---

# 16. How I Should Code It in an Interview

1. Write the three index initialisations on three lines with a comment on each. Say out loud
   that all three move **downwards**. Naming `write` rather than `k` makes the narration
   readable.
2. Write `while j >= 0:` and immediately justify it: "once `nums2` is empty, the rest of `nums1`
   is already in place."
3. Write the `if i >= 0 and nums1[i] > nums2[j]:` line and say why the guard comes first.
4. Two-line body in each branch, then a single `write -= 1` below the `if/else`.
5. No `return`. Say "it mutates in place and returns `None`" so nobody wonders.

The order-of-operations traps that actually bite here:

- **Loop on `j >= 0`, not on `write >= 0`.** This is the most damaging bug in the problem and it
  is Python-specific. With `while write >= 0`, once `j` reaches `−1` the expression `nums2[j]`
  becomes `nums2[-1]` — which does **not** raise; it silently wraps to the last element of
  `nums2` and keeps comparing against stale values. On
  `nums1 = [1,2,3,0,0,0], m = 3, nums2 = [4,5,6]` that produces **`[6,6,6,4,5,6]`** instead of
  `[1,2,3,4,5,6]`. And when `n == 0`, `nums2[-1]` on an empty list *does* raise `IndexError`, so
  the same bug fails loudly in one case and silently in the other. If you prefer looping on
  `write`, you must add an explicit `j >= 0` test inside — but the simpler fix is to loop on `j`.
- **Put `i >= 0` before `nums1[i]`, relying on `and` short-circuiting.** Reverse them and
  `nums1[-1]` reads the *last slot of the output* — a value you wrote moments ago. Trace 2 shows
  this failing at step 4.
- **The `else` branch must absorb three cases**: `i < 0`, `nums2[j]` strictly larger, and a tie.
  Writing three separate branches is more code and more chances to consume two pointers in one
  iteration, which silently drops a value.
- **Decrement `write` exactly once, below the `if/else`.** Putting it in both branches works
  until you edit one branch and not the other.
- **Do not write `nums1 = sorted(...)` or `nums1 = merged`.** Rebinding the local parameter name
  has no effect the caller can observe — the test harness inspects the original list object and
  sees it unchanged. If you must assign wholesale, it has to be the slice form `nums1[:] = ...`,
  which mutates in place.
- **Do not append to `nums1`.** It is already length `m + n`; appending makes it too long and the
  padding stays in the middle.
- **Do not add special cases for `m == 0` or `n == 0`.** The general loop already covers both;
  each extra branch is a place for a bug to live.
- **`>` versus `>=` on the comparison:** both give a correct array of integers. Prefer `>`,
  because on a tie it takes from `nums2`, which puts the `nums1` element at the lower index —
  the conventional stable order. Be ready to explain that if asked.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums1 = [1,2,3,0,0,0], m = 3, nums2 = [2,5,6], n = 3
Expected: [1,2,2,3,5,6]
The official example. It contains a tie (2 vs 2) and it exits early once nums2 drains, so it
catches a broken tie-break that consumes both pointers, and a reversed comparison.
```

```text
nums1 = [1,2,3,0,0,0], m = 3, nums2 = [4,5,6], n = 3
Expected: [1,2,3,4,5,6]
nums2 is exhausted first. THE test for this problem: a loop written as `while write >= 0`
reads nums2[-1] after j goes negative and returns [6,6,6,4,5,6]. Nothing else catches this.
```

```text
nums1 = [4,5,6,0,0,0], m = 3, nums2 = [1,2,3], n = 3
Expected: [1,2,3,4,5,6]
nums1 is exhausted first, so the `i >= 0` guard has to fire on the last three iterations.
Without it, nums1[-1] reads a value the algorithm wrote itself and the output is garbage.
```

```text
nums1 = [1], m = 1, nums2 = [], n = 0
Expected: [1]
n == 0. The loop must not execute at all. A `while write >= 0` version raises IndexError here
because nums2[-1] on an empty list is a genuine error, not a wraparound.
```

```text
nums1 = [0], m = 0, nums2 = [1], n = 1
Expected: [1]
m == 0. Catches treating the padding 0 as real data (would give [0]), and confirms that
i = m - 1 = -1 is handled by the guard rather than by a special case.
```

```text
nums1 = [0,2,0,0], m = 2, nums2 = [-1,1], n = 2
Expected: [-1,0,1,2]
A real 0 sits at index 0, immediately followed by padding zeros. Catches any attempt to find
the boundary by scanning for zeros instead of trusting m, and any sentinel logic built on 0.
```

---

# 18. Common Interview Mistakes

- **Filling from the front without a copy.** The single conceptual error this problem exists to
  test. `[4,5,6] + [1,2,3]` loses the `4` on the very first write.
- **Looping on `write >= 0` instead of `j >= 0`.** In Python `nums2[-1]` wraps silently, so the
  bug produces wrong answers rather than crashes on most inputs — and crashes only when `n == 0`.
  Measured failure: `[6,6,6,4,5,6]`.
- **Dereferencing `nums1[i]` before checking `i >= 0`.** `nums1[-1]` is the last output slot, a
  value the algorithm wrote itself, so this fails in a way that looks almost plausible.
- **Rebinding the parameter** — `nums1 = sorted(nums1[:m] + nums2)` — and being surprised the
  test says nothing changed. Only `nums1[:] = ...` or element-wise assignment mutates the
  caller's object.
- **Appending to `nums1`** rather than writing into the existing padding, leaving a length of
  `m + 2n`.
- **Using the padding zeros as a boundary marker.** `0` is a legal value; `m` is the only source
  of truth.
- **Special-casing `m == 0` or `n == 0`.** Both work with no branch; adding one usually
  introduces an off-by-one.
- **Inserting `nums2` elements one at a time with shifting**, which is Θ(m·n) — slower than the
  sort you were trying to improve on.
- **Returning `nums1`.** The signature returns `None`; a returned value is ignored and if you
  built a *new* list you have mutated nothing.
- **Claiming the sort-based version is O(m+n) because CPython's Timsort is fast on two runs.**
  That is the library doing the merge you declined to write. State it as O(k log k) and mention
  Timsort as an aside if you want to show depth.

---

# 19. Pattern Recognition

## Main Pattern

**Two-pointer merge, filled backwards into free tail space** — the in-place variant of merge
sort's merge step.

## What clues should make me think of it?

- **Two (or more) already-sorted sequences that must become one.** Merge, never sort.
- **The output must land inside one of the inputs**, i.e. the destination aliases a source.
  That is the trigger for asking "which end is safe to write to?"
- **The destination is pre-sized with exactly the right amount of slack, and the slack is at one
  end.** Whenever a problem hands you a buffer that is already big enough, it is telling you to
  write into it directly. Fill from whichever end is free.
- More generally: **when the write pointer would otherwise overtake the read pointer, reverse
  the direction of the fill.** That is the transferable lesson, and it is worth stating as a
  rule:
  - If the result is **no longer** than the region you are reading (removal, compaction,
    deduplication), the write pointer naturally *trails* the read pointer — fill from the
    **front**, as in *Remove Element*, *Remove Duplicates from Sorted Array*, *Move Zeroes*.
  - If the result is **longer** than the region you are reading (this problem, or expanding a
    string in place), the write pointer would *lead* the read pointer — fill from the **back**.

## When should I NOT use this pattern?

- **When the inputs are not sorted.** Merging assumes order; without it you must sort first, and
  then you might as well sort the concatenation.
- **When there is no spare room in the destination.** Merging two *full* adjacent sorted blocks
  in O(1) space is a genuinely hard problem — rotation/block-swap algorithms are O(n log n), and
  the O(n)-time O(1)-space solutions (Kronrod's, SymMerge) have punishing constants. The padding
  is exactly what makes this problem Easy; say so if the interviewer asks what happens without
  it.
- **When there are many sorted inputs rather than two.** Pairwise merging `k` arrays is
  O(N·k); use a min-heap of the `k` heads for O(N log k).
- **When the size ratio is extreme and comparisons are the expensive resource** (`m = 10`,
  `n = 10^6`). Then galloping/binary-search merge uses O(m log(n/m)) comparisons instead of
  O(m + n).

## Related pattern

*Squares of a Sorted Array* is the closest cousin: the input is sorted but the *squares* are
largest at the two ends, so you again run two pointers inwards and fill the output **from the
back**. Same reflex, different reason for it.

The merge itself is the core subroutine of merge sort, and this problem is literally its merge
step with the destination aliased onto one input. Recognising that is why "merge two sorted
linked lists" (LeetCode 21) and "merge k sorted lists" (LeetCode 23) feel like the same problem
— they are, minus the aliasing.

---

# 20. Interview Follow-Ups

**"Can you do it in O(m + n)?"** (the stated follow-up)
Yes — that is exactly the backwards two-pointer merge above. Each of the at-most `m + n`
iterations consumes one element and performs O(1) work.

**"What if `nums1` had no extra room?"**
Then you cannot write the answer into it at all, and the question becomes "return a new array":
allocate `m + n` slots and run the ordinary forward merge (section 21) — O(m + n) time, O(m + n)
space. If you must merge two *full* adjacent sorted blocks in place with O(1) space, that is the
hard in-place merge problem: rotation-based algorithms give O(n log n) time, and Kronrod's
block-merge / SymMerge give O(n) time with O(1) space but with large constants and a lot of
code. Worth naming, not worth writing at a whiteboard.

**"What about `k` sorted arrays?"**
Push the head of each array into a min-heap keyed by value, carrying `(value, array_index,
element_index)`. Pop the smallest, write it, push that array's next element. O(N log k) time and
O(k) space for `N` total elements. Repeated pairwise merging instead would be O(N·k).

**"What if `m` is tiny and `n` is enormous?"**
Binary-search (or gallop) each of the `m` `nums1` values into `nums2` to find its insertion
point: O(m log n) comparisons instead of O(m + n). You still have to physically move Ω(m + n)
elements if the merged array must be materialised, so the time bound is unchanged — but if you
only need the *positions*, or the data lives somewhere where comparisons are the expensive part,
this is a real win. It is exactly what Timsort's galloping mode does.

**"What if the padding contained garbage instead of zeros?"**
Nothing changes. The algorithm never reads any slot at index `> i` that it has not itself
written, so the initial contents of the padding are irrelevant. That is a good property to point
out — it proves the solution does not secretly depend on the zeros.

**"What if the elements were records with a key and a payload, and you needed a stable merge?"**
The code already is stable as written, because `nums1[i] > nums2[j]` is false on ties, so the
`nums2` element is placed at the *higher* index and the `nums1` element ends up first. Switching
to `>=` would silently reverse that. Compare keys only.

**"What if the arrays don't fit in memory?"**
Merging is the right primitive precisely because it streams: read one element at a time from each
sorted file, write the smaller, never seek backwards. That is external merge sort's merge phase,
and O(1) working memory per stream is exactly what makes it possible. Note that the *backwards*
trick is the one part that does not carry over — it needs random access.

---

# 21. Alternative Optimal Approach

**Forward merge with an O(m) snapshot.**

Copy the live prefix of `nums1` out of the way, then run the completely standard front-to-back
merge into `nums1`. Once `nums1[:m]` has been snapshotted, the destination no longer aliases a
source and the ordinary textbook merge applies verbatim.

```python
from typing import List


class ForwardMergeSolution:
    def merge(self, nums1: List[int], m: int, nums2: List[int], n: int) -> None:
        left = nums1[:m]  # snapshot of the part we are about to overwrite
        i = 0
        j = 0

        for write in range(m + n):
            if j >= n or (i < m and left[i] <= nums2[j]):
                nums1[write] = left[i]
                i += 1
            else:
                nums1[write] = nums2[j]
                j += 1
```

- **Time: O(m + n).** Exactly `m + n` loop iterations, each O(1); the slice copy is Θ(m). Same
  asymptotic cost as the backwards version.
- **Space: O(m)** for `left` — this is the whole difference, and it is the reason the backwards
  version wins.
- **Note the condition ordering:** `j >= n` is checked first so `nums2[j]` is never evaluated
  once `nums2` is drained, and `i < m` guards `left[i]` for the same reason. Structurally this is
  the mirror image of the `i >= 0` guard in the optimal version — the exhaustion cases just move
  to the other end.
- **Why it is worth knowing anyway:** this is the merge you write inside merge sort, inside
  "merge two sorted linked lists", and any time the destination is genuinely separate. It also
  reads more naturally, which makes it the better thing to write first if you are stuck — get it
  correct with the copy, then say "and I can remove the copy by filling from the back instead",
  which is a strong way to arrive at the optimal answer under pressure.
- **Why it is not the answer here:** the problem deliberately gives you `n` free slots at the end
  of `nums1`. Using O(m) scratch space anyway means you did not notice, or did not use, the one
  affordance the problem statement handed you.

For completeness, the third option — **insert each `nums2` element into `nums1` and shift the
tail right** — is Θ(m·n) and strictly worse than every approach on this page, including the
brute force. It is worth being able to name it and reject it, not worth writing.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Two-pointer merge run **backwards**, writing into `nums1`'s free tail
**Brute Force:** Copy `nums2` into `nums1[m:]`, then `nums1.sort()`
**Brute Time:** O((m+n) log(m+n)) — and it re-derives the `(m−1)+(n−1)` ordering facts the
problem already gave you
**Bottleneck:** Not speed (`m+n ≤ 200`) — it is that the output buffer *is* one of the inputs, so
filling from the front clobbers unread values and forces either Θ(m·n) shifting or an O(m) copy
**Key Insight:** The free space is at the **back**, so fill from the back — which means emitting
the **largest** element first and walking all three pointers downwards
**Optimal Algorithm:** `i=m−1`, `j=n−1`, `write=m+n−1`; `while j >= 0:` take `nums1[i]` if
`i >= 0 and nums1[i] > nums2[j]` else take `nums2[j]`; `write -= 1`
**Optimal Time:** O(m + n) — each iteration consumes exactly one element
**Optimal Space:** O(1) — three indices, no copy, no recursion
**Invariant:** `write − i` = number of `nums2` elements still unplaced, so `write ≥ i` always and
`write > i` before any `nums2` write ⇒ no unread value is ever overwritten; `nums1[write+1:]`
always holds the final sorted suffix
**Main Edge Case:** `nums2` exhausted first (`[1,2,3]` + `[4,5,6]`) — the loop must stop at
`j < 0`; and `n == 0`, where the loop must not run at all
**Main Coding Trap:** Loop on `j >= 0`, **not** `write >= 0` — in Python `nums2[-1]` silently
wraps to the last element and yields `[6,6,6,4,5,6]`; and check `i >= 0` **before** reading
`nums1[i]`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`,
`.java`, `.cpp` or notebook files. Searching by title, by the LeetCode slug `merge-sorted-array`,
by problem number 88 and by normalised filename turned up nothing.

If an implementation appears here later, the four things to check it against are: (a) does it
fill `nums1` from the **back**, or does it copy `nums1[:m]` aside (correct but O(m) space) or
shift (Θ(m·n)); (b) is the loop condition `j >= 0` rather than `write >= 0`, which in Python
silently reads `nums2[-1]` once `nums2` is drained; (c) does it check `i >= 0` **before**
dereferencing `nums1[i]`, relying on `and` short-circuiting; and (d) does it mutate `nums1`
in place rather than rebinding the name or returning a new list.
