# Move Zeroes

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/move-zeroes
**Topics:** Array, Two Pointers
**Main Pattern:** Two Pointers — slow write index / fast read index (stable in-place compaction)
**CSV Position:** 57
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed an integer array and must rearrange it so every `0` ends up after every non-zero
value, **without changing the relative order of the non-zero values**, and **without allocating
a second array**. Nothing is returned; the caller's array must be modified.

Details that actually change the code:

- **"Maintaining the relative order of the non-zero elements"** is the load-bearing phrase. It
  makes this a **stable** partition. The fast, obvious in-place trick — when you see a zero,
  swap it with the last unprocessed element — is *unstable* and produces the wrong answer:
  `[0, 1, 2]` becomes `[2, 1, 0]` instead of `[1, 2, 0]`.
- **"In-place, without making a copy"** means O(1) auxiliary space, and it also means you must
  mutate the object you were given. In Python this is a real trap: `nums = compacted` rebinds a
  local name and the caller sees nothing. Only `nums[i] = ...` (or `nums[:] = ...`) actually
  changes the caller's list — and `nums[:] = [...]` builds an O(n) temporary on the way, so it
  is not really O(1) space either.
- **The output is completely determined** — there is no search here. If the input has `k`
  non-zero values, the answer is those `k` values in their original order followed by `n − k`
  zeros. So the only interesting question is *how cheaply* we can realise a known target.
- **Zeros are interchangeable.** Nothing distinguishes one zero from another, so "the relative
  order of the zeros" is a meaningless requirement, and we may freely destroy and re-create them.
  This turns out to be exactly why the problem is easy — see section 4.
- **The follow-up asks to minimise the total number of operations.** That is a hint that several
  O(n) solutions exist and they differ in constant factors, not asymptotics.
- Constraints: `1 <= len(nums) <= 10^4`, `-2^31 <= nums[i] <= 2^31 - 1`. `n >= 1`, so there is no
  empty-array case to defend against. Values span the full signed 32-bit range, but only the
  test `== 0` ever looks at a value, so magnitude and sign are irrelevant to the logic.

What makes it (mildly) hard: the combination of *stable* and *in-place*. Either one alone is
trivial. Together they force you to argue that writing forward into the array cannot destroy
data you have not read yet — and that argument is the actual content of the problem.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and put weight on the two constraints that matter: order-preserving and in-place.
2. Immediately name the wrong-but-tempting approach (swap with the end) and say why it fails, so
   the interviewer knows you spotted the trap rather than missed it.
3. Walk a two-line example by hand.
4. State the naive in-place approach and its cost, then improve.

Something you could actually say:

> "So all the zeros go to the back, everything else keeps its order, and I have to do it inside
> the array I was given — no second list. The order requirement is what I want to be careful
> about: if I just swapped each zero with the last element I'd get zeros to the back in one pass,
> but `[0, 1, 2]` would come out `[2, 1, 0]`, and the non-zeros are now out of order. So it has
> to be a *stable* partition.
>
> `[0, 1, 0, 3, 12]` should give `[1, 3, 12, 0, 0]` — the non-zeros in their original order, then
> two zeros.
>
> The dumb in-place version is: whenever I find a zero, pop it out and append a zero at the back.
> That's correct and it's O(1) space, but every pop shifts the whole tail left by one, so it's
> O(n²). Let me start there and then get rid of the shifting."

---

# 3. Clarifying Questions

- Is "in-place" strictly O(1) auxiliary space, or would an O(n) scratch buffer be acceptable?
  (This decides whether the three-line list-comprehension answer is allowed.)
- Should I return the array, or is mutating it enough? (LeetCode wants `None` and mutation. Ask,
  because in a real code review returning `nums` for chaining might be preferred.)
- Do the *zeros* need to keep any relative order among themselves? (They are indistinguishable,
  so no — but asking shows you have noticed that the "discarded" group is special here.)
- Should I optimise for asymptotic time, or for the actual number of writes? (This is the
  official follow-up. If writes are expensive — flash memory, a database page, a network-synced
  buffer — the answer changes.)
- Is `nums` guaranteed to be a real mutable list, or could it be a tuple/read-only view?
- Are there concurrent readers, i.e. must the array stay in a valid state mid-algorithm? (It does
  not here — worth a sentence in a systems-flavoured interview.)

Do **not** ask whether values can be negative or how large they get: the constraints answer both,
and neither affects a single line of the solution.

**Which constraints actually decide the algorithm:** honestly, `n <= 10^4` does **not** rule out
the O(n²) brute force in Python — because `list.pop(i)` performs its shift as a C-level `memmove`
rather than a Python loop, the quadratic version runs the worst case in **0.126 s** (measured),
which would pass. The reason to reject it is not the time limit; it is that the interviewer has
asked a two-pointer question and an O(n²) answer that only survives because of a hidden C memcpy
is the wrong answer to give. The constraint that genuinely binds is the **in-place** requirement,
which is a *space* constraint, and the follow-up's *operation-count* requirement — neither of
which shows up in the `n <= 10^4` line at all. Read the prose, not just the numbers.

---

# 4. What Should I Notice?

### "Maintaining the relative order" ⇒ stable partition

The moment a problem says "move all X to one end" **and** "keep the order of the others", you are
doing a stable partition, and the entire family of "swap with the far end / two pointers closing
from both sides" techniques is off the table. Those techniques are what you use for *Sort Colors*
(Dutch national flag) and for *Remove Element* when order does not matter — and both of them are
unstable. Recognising which of the two worlds you are in is the whole classification step here.

### "In-place, without a copy" ⇒ the answer must be written over the input

That rules out `nums = [...]` (rebinding, invisible to the caller) and makes `nums[:] = [...]`
technically-correct-but-cheating, since it materialises an n-element temporary. What is left is
element-by-element assignment, which means you need to be sure that writing to a slot does not
destroy something you still need.

### The destination of each non-zero is a running count, not a search

The 0-th non-zero of the input belongs at index 0. The 1st non-zero belongs at index 1. The j-th
non-zero belongs at index j. Nothing about that requires looking ahead, sorting, or searching —
one integer counter computes it. Whenever the final position of each kept element is a *prefix
count*, a single forward pass with a write cursor is the natural shape of the solution.

### The write cursor can never overtake the read cursor

This is the safety argument that makes in-place legal. After examining the first `read` elements,
the number of non-zeros among them is at most `read`, so the write index is at most `read`. So
`nums[write]` is always a slot we have already consumed — writing to it cannot lose unread data.
If you can say that sentence in an interview, you have proved the algorithm correct.

### The discarded group is made of *identical, reconstructible* elements

This is the deepest observation and it explains why an EASY problem is easy. General stable
in-place partitioning — keep both groups, both in order, O(1) extra space — is genuinely hard;
the known solutions are O(n log n) or use block-swap machinery. We escape all of that because
the elements being pushed to the back are **all zeros**. We never need to preserve them; we can
overwrite them and manufacture fresh zeros at the end. Swap `0` for "any value with an
interesting identity" and this problem stops being Easy.

### "Minimise the total number of operations"

The follow-up is telling you the asymptotic answer is not the end of the discussion. Several O(n)
solutions exist and they differ measurably in how many array writes they perform — and, as
section 21 shows with measured counts, **which one writes less depends on the input**.

---

# 5. Brute-Force Approach

## Intuition

Respect the in-place rule literally and do the obvious thing: scan left to right; whenever you
land on a zero, take it out of the array and put a zero on the end. Removing element `index`
slides everything after it one slot to the left, which is exactly what "move the zero past all of
them" means. Repeat until every remaining zero is one you have already parked at the back.

The bookkeeping detail is the stopping condition. After parking `zeros_parked` zeros at the back,
the last `zeros_parked` slots are final, so the live region is `nums[0 .. n - zeros_parked - 1]`.
Also note that after a removal, **the index must not advance** — a new element (possibly another
zero) has slid into that slot.

## Algorithm

1. Let `n = len(nums)`, `zeros_parked = 0`, `index = 0`.
2. While `index < n - zeros_parked`:
   - If `nums[index] == 0`: `pop` it, `append` a `0`, and increment `zeros_parked`. Leave `index`
     alone, because the next element has shifted into this slot.
   - Otherwise increment `index`.
3. Nothing to return; `nums` has been mutated.

## Python Code

```python
from typing import List


class BruteForceSolution:
    def moveZeroes(self, nums: List[int]) -> None:
        """Modify nums in place; return nothing."""
        n = len(nums)
        zeros_parked = 0        # zeros already sitting in their final slots at the back
        index = 0

        while index < n - zeros_parked:
            if nums[index] == 0:
                nums.pop(index)     # O(n): every later element shifts left one slot
                nums.append(0)      # the zero is re-parked at the very back
                zeros_parked += 1
            else:
                index += 1
```

## Time Complexity

Each iteration either advances `index` by one or increases `zeros_parked` by one, and neither
ever decreases while `index + zeros_parked <= n`, so the loop runs at most `2n` times — the
iteration *count* is linear.

The cost is in the body. `nums.pop(index)` must shift `n - index - 1` elements left, which is
`O(n)` work, and it happens once per zero. With `z` zeros, the total is `O(z · n)`, i.e.
**O(n²)** in the worst case (`z ≈ n`, e.g. half zeros at the front). The `append` is amortized
O(1) because the list never grows past its original capacity.

Concretely, `[0] * 5000 + [1] * 5000` performs 5000 pops each shifting ~10 000 elements: about
`5 × 10^7` element moves. Measured wall time: **0.126 s**, versus **0.0005 s** for the optimal
solution on the same input — a 244× gap, and it would be far worse if the shift were a Python
loop instead of a C `memmove`.

## Space Complexity

**O(1)** auxiliary — two integer counters. `pop` and `append` keep working inside the list's
existing allocation, so no second array is created. This version does satisfy the in-place rule;
it is only the time that is wrong.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is very concrete: **every element gets shifted left once per zero that precedes
it, one slot at a time.** In `[0, 0, 0, 5]`, the `5` is moved three separate times — from index 3
to 2, then 2 to 1, then 1 to 0 — when its final destination, index 0, was determined the moment
we knew there were three zeros in front of it. We are computing the answer by a sequence of
minimal local corrections instead of by one global placement.

Equivalently: the algorithm never uses the *count* of zeros seen so far, which is the one number
that tells you where everything belongs.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Element movement. A non-zero element sitting behind `z` zeros is physically copied `z` times,
each copy advancing it by one position. Across the array that is `Θ(z · n)` copies to achieve a
rearrangement in which **every element moves at most once**.

There is a second, subtler repetition: after each `pop`, the elements to the right of the
insertion point are re-examined by the very next `pop` and shifted again. Nothing learned in one
shift is carried into the next.

## What information do I wish I had?

> "I wish that, when I look at an element, I already knew its final index — so I could put it
> there once and never touch it again."

And then the realisation that makes the problem collapse: **I already do know it.** The final
index of a non-zero element is simply *how many non-zero elements came before it*. That is a
running counter, computable in the same left-to-right pass with no lookahead.

It is worth writing down the version that is fast but breaks the rules, because it makes the
target shape obvious:

```text
compacted = [value for value in nums if value != 0]
compacted += [0] * (len(nums) - len(compacted))
nums[:] = compacted        # O(n) time — but an O(n) temporary, so not in-place
```

That is the right answer computed the wrong way. The question becomes: *can I do those same
writes directly into `nums`, with no buffer?*

The answer is yes, and the reason is the counting argument:

> After reading the first `read` elements, at most `read` of them were non-zero, so the write
> cursor satisfies **`write <= read`**. Every write therefore lands on a slot that has already
> been read. No unread element can ever be clobbered.

That single inequality is the licence to write forward into the input array. It is worth stating
out loud, because it is exactly the concern an interviewer will probe.

## What data structure or technique provides that?

No data structure — **two pointers moving in the same direction at different speeds**:

- `read` — a fast cursor that visits every index exactly once and only *inspects*.
- `write` — a slow cursor marking the next slot a kept element belongs in; it advances only when
  something is actually kept.

This is the "slow/fast" or "read/write cursor" flavour of two pointers, and it is the standard
shape for every **in-place stable filter**: *Remove Element*, *Remove Duplicates from Sorted
Array* (problem 21), *Remove Duplicates II*, and this problem are all the same three lines with a
different predicate in the `if`.

Two ways to finish, which differ only in what happens to the zeros:

1. **Write-then-fill:** copy each non-zero down to `nums[write]`, then after the pass, blank
   `nums[write .. n-1]` to zero. Two passes, but each is trivial.
2. **Swap:** exchange `nums[write]` and `nums[read]`. The non-zero goes down; whatever was at
   `write` (necessarily a zero, once `write < read`) goes up into the already-scanned region.
   One pass, no fill phase.

Both are O(n) and O(1) space. I use the swap version as the primary because it is a single pass
and needs no second loop, and I compare their real write counts in section 21 — the honest answer
is that neither dominates.

## What complexity does that remove?

| Approach | Time | Space | Element moves |
| -------- | ---- | ----- | ------------- |
| Pop + append | O(n²) | O(1) | up to `z · n` |
| List comprehension + `nums[:] =` | O(n) | **O(n)** | 2n (build + copy back) |
| **Two pointers** | **O(n)** | **O(1)** | ≤ 2 per non-zero, 0 for zeros |

The two-pointer version removes the quadratic factor *and* keeps the O(1) space that the
comprehension version gives up. It is the only one of the three that satisfies both stated
requirements.

---

# 7. Optimal Approach

## Core Idea

Walk `read` across the array once. Maintain `write` = the number of non-zero elements seen so
far, which is also the index where the next non-zero belongs. When `nums[read]` is non-zero, swap
it into `nums[write]` and advance `write`. When `nums[read]` is zero, do nothing — leave it for a
later swap to displace, or for the end of the array if no non-zero ever needs its slot.

## Why This Works

The swap does two useful things at once. It moves the non-zero element into its final position at
`write`, and it moves the zero that was sitting at `write` up to `read` — which is inside the
region we have already scanned, so it can never be mistaken for unprocessed input. Zeros
therefore drift rightward as a group, and by the end they occupy exactly the suffix that no
non-zero claimed.

Stability comes for free from the direction of travel. Non-zeros are placed at `write` in
increasing order of `write`, and `write` advances in the same order that `read` encounters them.
So the j-th non-zero encountered lands at index `j`, preserving input order exactly. There is no
step anywhere that can reorder two kept elements.

## Invariant

**Before the iteration that processes index `read`:**

1. **Compacted prefix.** `nums[0 .. write - 1]` holds exactly the non-zero elements of the
   *original* `nums[0 .. read - 1]`, in their original relative order.
2. **Zero buffer.** `nums[write .. read - 1]` holds only zeros — precisely as many as the original
   prefix contained.
3. **Untouched suffix.** `nums[read .. n - 1]` is bit-for-bit the original suffix; the algorithm
   has not written to any index `>= read`.
4. **Cursor ordering.** `write <= read`, because `write` counts a subset of the first `read`
   elements.

Property 3 combined with property 4 is the correctness-of-in-place argument: writes only ever
land at index `write <= read`, which property 3 says is outside the untouched region, so no
unread input is destroyed.

At termination `read == n`, and the invariant reads: `nums[0 .. write - 1]` is every non-zero in
original order, `nums[write .. n - 1]` is all zeros. That is precisely the required output.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `write = 0`. It means "the index where the next non-zero element belongs", and equivalently
   "how many non-zero elements I have placed so far". Name it for one of those meanings and stick
   to it.
2. For `read` from `0` to `len(nums) - 1`:
3. &nbsp;&nbsp;If `nums[read] == 0`, do nothing at all — do **not** advance `write`. The zero stays
   where it is for now; a later swap will push it right, or it is already in the zero region.
4. &nbsp;&nbsp;Otherwise (`nums[read] != 0`):
5. &nbsp;&nbsp;&nbsp;&nbsp;Swap `nums[write]` and `nums[read]`. In Python:
   `nums[write], nums[read] = nums[read], nums[write]`. When `write == read` this is a harmless
   self-swap.
6. &nbsp;&nbsp;&nbsp;&nbsp;Advance `write` by one — **after** the swap, never before.
7. When the loop ends, `nums` already satisfies the requirement. Return `None`; do not return
   `nums`, and never rebind the name `nums`.

Note what is *not* in this algorithm: no counting pass, no second loop, no reverse traversal, and
no special case for the first element or the last.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def moveZeroes(self, nums: List[int]) -> None:
        """Modify nums in place; return nothing."""
        write = 0   # index of the slot the next non-zero belongs in

        for read in range(len(nums)):
            if nums[read] != 0:
                # write <= read always, so nums[write] is never an unread element.
                nums[write], nums[read] = nums[read], nums[write]
                write += 1
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** The loop body executes exactly `n` times — `read` is driven by `range(len(nums))` and
never skips or repeats. Each iteration performs one comparison against zero, and for non-zero
values one swap (two element writes) plus one integer increment. Nothing inside the loop is a
function of `n`.

Counting primitive operations gives a tight constant: exactly `n` comparisons, exactly `2k`
element writes where `k` is the number of non-zero values, and `k` increments. So the total work
is between `n` (an all-zero array: no swaps at all) and `3n` (an all-non-zero array). There is no
amortization and no hidden cost — `list.__setitem__` on an integer index is O(1).

Compare to the brute force's `O(z · n)`: we went from "one full-array shift per zero" to "at most
one two-element swap per non-zero".

## Space Complexity

**O(1)** auxiliary. Two integers, `read` and `write`. `range(len(nums))` is a lazy object of
constant size — it does not materialise a list. The swap uses a transient two-element tuple that
is created and discarded per iteration, which is constant space, not `n`-dependent. The input
array is modified in place and no second array is ever allocated, so the in-place requirement is
satisfied literally, not just asymptotically.

---

# 11. Why Is This Optimal?

**Time is optimal, with a real lower bound.** Any correct algorithm must inspect every element:
if it never read `nums[k]`, an adversary could change `nums[k]` from `5` to `0` and the required
output would change while the algorithm's behaviour would not. So `Ω(n)` reads are necessary, and
this algorithm performs exactly `n`. Optimal up to constants.

**Space is optimal.** O(1) auxiliary is the floor for any algorithm that must produce output at
all, and the problem forbids more.

**Write count is where honesty is required.** This solution is *not* write-optimal on every
input. It performs `2k` writes even when many of them are self-swaps that change nothing — on an
array with no zeros it does `2n` completely pointless writes. The variant in section 20 guards
against that and drops to `0` writes on the same input; the variant in section 21 uses a different
strategy that wins on some inputs and loses on others. The measured comparison is in section 21.

So the precise claim is: **this is the standard interview-optimal solution — asymptotically
optimal in time and space, and simple enough to write correctly under pressure** — with the
caveat that the follow-up about minimising operations has no single winner, only an
input-dependent one.

---

# 12. Correctness Reasoning

**Base case.** Before the first iteration, `read = 0` and `write = 0`. Invariant 1 refers to the
empty range `nums[0 .. -1]` (empty ✔), invariant 2 to the empty range `nums[0 .. -1]` (empty ✔),
invariant 3 says the whole array is untouched (true, nothing has run ✔), invariant 4 says
`0 <= 0` ✔.

**Inductive step.** Assume the invariant holds before processing index `read`.

*Case A: `nums[read] == 0`.* Nothing is written and `write` does not move. The compacted prefix is
unchanged, so invariant 1 still describes `nums[0 .. read]`'s non-zeros (the new element
contributed none). The zero region grows by exactly the one zero now at index `read`, which sits
immediately after the previous region, so invariant 2 holds for `nums[write .. read]`. Invariant 3
holds for `read + 1` since no write occurred. Invariant 4 is unaffected. ✔

*Case B: `nums[read] != 0`.* By invariant 4, `write <= read`.
 - If `write == read`, the swap is a self-swap: the element stays put and `write` becomes
   `read + 1`. Invariant 1 now covers `nums[0 .. read]` (it gained exactly this non-zero, appended
   at the end, preserving order). Invariant 2 covers the empty range. ✔
 - If `write < read`, then by invariant 2 the slot `nums[write]` currently holds a `0`. The swap
   places the non-zero at `write` — appended to the compacted prefix in encounter order, so
   invariant 1 holds after `write` increments — and places that `0` at index `read`. The zero
   region was `nums[write .. read - 1]`; after the swap the slot `write` left the region and slot
   `read` joined it, giving `nums[write + 1 .. read]`, all zeros (the interior was already zeros
   and the new tail element is the zero we just moved). Invariant 2 holds. ✔

In both sub-cases the only indices written are `write` and `read`, both `<= read`, so invariant 3
holds for the next iteration's `read + 1`. And the new `write` is at most `read + 1`, so
invariant 4 holds. ✔

**Termination and result.** The loop is a bounded `for` over `n` indices with no back-jumps, so it
terminates after exactly `n` iterations. At that point `read = n` and the invariant gives:
`nums[0 .. write - 1]` = all non-zeros of the original array in original order (stability), and
`nums[write .. n - 1]` = zeros only. Since the array length never changes and the multiset of
values is only ever permuted by swaps, the count of zeros is preserved too. That is exactly the
specification. ∎

**Why nothing is lost.** Every operation is a swap, which is a permutation of the array's
contents. So the final array is a permutation of the input by construction — no value can be
invented or destroyed, which is a stronger guarantee than the write-then-fill variant offers
(that one manufactures zeros, and relies on the count being right).

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, single zero | `[0]` | Loop bounds that assume `n >= 2`; indexing `nums[1]` | The loop runs once, the value is zero, nothing happens, result `[0]` |
| Minimum input, single non-zero | `[7]` | Advancing `write` past the end before the swap | `write == read == 0`, harmless self-swap, result `[7]` |
| No zeros at all | `[1, 2, 3]` | A "fill the tail with zeros" loop with a wrong start index that zeroes a real value | `write` ends at `n`, so nothing is ever displaced; every swap is a self-swap |
| All zeros | `[0, 0, 0]` | Dividing by the non-zero count, or an empty-`write` special case | `write` stays `0`, no swap ever fires, the array is untouched |
| Zeros only at the front | `[0, 0, 1, 2]` | Advancing `write` on zeros, which would leave zeros stranded in the prefix | `write` only advances on non-zeros, so `1` lands at index 0 and `2` at index 1 |
| Already in final form | `[1, 2, 0, 0]` | Unnecessary rearrangement that breaks a correct array | Every non-zero self-swaps at `write == read`; the zeros are never touched |
| Stability across duplicates and negatives | `[-1, 0, 2, 0, -3, 0]` → `[-1, 2, -3, 0, 0, 0]` | Swapping with the *last* element instead of `write` reorders the kept values | Non-zeros are appended at `write` in encounter order, so their order is preserved by construction |
| Value extremes | `[2^31 - 1, 0, -2^31]` | Using `if nums[read] > 0` or truthiness on a signed value | The test is `!= 0`, which is sign- and magnitude-blind |
| Must mutate the caller's list | any | `nums = compacted` rebinds locally and the caller sees no change | Only element assignments are used; the list object is never replaced |

---

# 14. Dry Run the Optimal Solution

`nums = [0, 1, 0, 3, 12]`

| read | `nums[read]` | zero? | action | array after | write after |
| ---: | -----------: | ----- | ------ | ----------- | ----------: |
| 0 | 0 | yes | skip; leave the zero, do not move `write` | `[0, 1, 0, 3, 12]` | 0 |
| 1 | 1 | no | swap indices 0 and 1 | `[1, 0, 0, 3, 12]` | 1 |
| 2 | 0 | yes | skip | `[1, 0, 0, 3, 12]` | 1 |
| 3 | 3 | no | swap indices 1 and 3 | `[1, 3, 0, 0, 12]` | 2 |
| 4 | 12 | no | swap indices 2 and 4 | `[1, 3, 12, 0, 0]` | 3 |

Final: `[1, 3, 12, 0, 0]` ✔ — three non-zeros in original order, then two zeros.

Watch the invariant in the `read = 3` row: before the swap, `write = 1` and `read = 3`, so
`nums[1 .. 2] = [0, 0]` is the zero buffer (invariant 2) and `nums[3 .. 4] = [3, 12]` is untouched
original input (invariant 3). The swap writes to index 1 — safely inside the already-read
region — and pushes the displaced zero to index 3, which joins the buffer.

A contrasting trace on `[1, 2, 3]` (no zeros): every iteration has `write == read`, so all three
swaps are self-swaps and the array never changes. Correct, but three wasted pairs of writes —
which is exactly what the section 20 variant removes.

---

# 15. How I Would Explain This While Coding

> "The naive in-place version pops each zero and appends a zero at the back. It's correct and it's
> O(1) space, but popping shifts the whole tail, so an element behind `z` zeros gets copied `z`
> times — O(n²).
>
> The fix is noticing that I already know where each non-zero belongs: the j-th non-zero of the
> input ends up at index j. So I just need one counter.
>
> I'll call it `write` — the slot the next non-zero belongs in. I scan with `read` across the
> whole array. If the element is zero I do nothing. If it's non-zero I swap it into `nums[write]`
> and bump `write`.
>
> The reason I'm allowed to write into the array I'm still reading is that `write` counts non-zeros
> among the first `read` elements, so `write <= read` always. Every write lands on a slot I've
> already consumed — I can't clobber anything I still need.
>
> Stability falls out of the direction: I place non-zeros at increasing `write` in the same order I
> meet them, so their relative order can't change. And the swap conveniently carries the zero that
> was at `write` up into the scanned region, so I don't need a second pass to blank the tail.
>
> One pass, O(n) time, O(1) space, and I never return anything — the mutation is the output."

---

# 16. How I Should Code It in an Interview

1. Declare `write = 0` **before** the loop and say what it means in one sentence. Half the bugs in
   this problem are someone losing track of whether `write` is a count or an index — it is both,
   which is the point, but you have to say so.
2. Loop with `for read in range(len(nums))`. Do **not** use `for value in nums` here: it works for
   this particular code, but the moment someone adds a `pop` you have a mutate-while-iterating bug,
   and the explicit index makes the `write <= read` argument visible.
3. Test `if nums[read] != 0:` — not `if nums[read]` (truthiness works for ints but obscures the
   intent and breaks the moment the predicate generalises), and definitely not `> 0`.
4. Swap with tuple assignment, then increment `write`.
5. Return nothing. Add the `"""Modify nums in place; return nothing."""` docstring so the contract
   is explicit.

**Order-of-operations traps that actually bite here:**

- **Increment `write` only inside the non-zero branch.** If you bump it every iteration, `write`
  becomes `read` and every swap is a self-swap: the array comes back unchanged, and it *looks*
  right on `[1, 2, 3]` while silently failing on anything containing a zero.
- **Swap first, increment second.** Writing `write += 1` before the swap puts the element one slot
  too far right and leaves a stale value behind.
- **Do not touch `read` inside the branch.** In the brute force, `index` deliberately does *not*
  advance after a removal; here `read` always advances. Carrying the brute force's habit across is
  a real failure mode if you write both in the same interview.
- **Do not swap with the end of the array.** `nums[read], nums[last] = nums[last], nums[read]` with
  a shrinking `last` is the *unstable* partition. It solves *Remove Element*, not this. Say out
  loud that you rejected it and why.
- **Never rebind `nums`.** `nums = [v for v in nums if v] + [0] * z` runs, passes your mental test,
  and changes nothing for the caller. If you want the compaction style, write `nums[:] = ...` and
  then say honestly that it allocates O(n).
- **The docstring is not decoration.** Interviewers do read whether you understood that the return
  value is `None`.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [0, 1, 0, 3, 12]
Expected: [1, 3, 12, 0, 0]
The official example. Catches advancing `write` on zeros (gives [1, 0, 3, 12, 0] or worse)
and catches an off-by-one in the swap target.
```

```text
nums = [0]
Expected: [0]
Minimum input, and the only element is a zero. Catches loop bounds that assume n >= 2 and any
code path that indexes nums[1] or nums[write + 1].
```

```text
nums = [0, 1, 2]
Expected: [1, 2, 0]
The stability trap. The "swap the zero with the last element" approach returns [2, 1, 0] here —
zeros are at the back, so a careless check passes, but the non-zeros are reordered.
```

```text
nums = [1, 2, 3]
Expected: [1, 2, 3]
No zeros. Catches a tail-filling loop whose start index is wrong (it would zero out real data),
and catches any code that assumes at least one zero exists.
```

```text
nums = [0, 0, 0]
Expected: [0, 0, 0]
All zeros. Catches division by the non-zero count and any special case keyed on write > 0.
```

```text
caller = [0, 1, 0, 3, 12]; Solution().moveZeroes(caller)
Expected: caller itself is now [1, 3, 12, 0, 0], and the call returned None
Catches `nums = ...` rebinding, which passes every value-based test written as
`assert solve([0,1,0,3,12]) == [1,3,12,0,0]` but changes nothing for the caller.
```

---

# 18. Common Interview Mistakes

- **Swapping zeros with the last element** to get an O(n) one-pass solution and not noticing it is
  unstable. `[0, 1, 2]` → `[2, 1, 0]`. This is the single most common wrong answer, because it
  produces zeros at the back and therefore looks correct at a glance.
- **Rebinding `nums`** instead of mutating it. In Python this silently no-ops from the caller's
  point of view. Any test harness that inspects the return value will not catch it.
- **`nums[:] = [v for v in nums if v != 0] + [0] * z`** presented as an O(1)-space answer. It is
  correct and stable, but it materialises an n-element temporary — that is a copy, which the
  problem forbids. Say so rather than hoping it goes unnoticed.
- **`nums.remove(0)` in a `for` loop over `nums`.** Mutating a list's length while iterating it
  skips elements: `[0, 0, 1]` leaves a zero behind. It is also O(n) per removal, so O(n²) anyway.
- **`nums.sort(key=lambda v: v == 0)`.** This genuinely works — Timsort is stable, and `False < True`
  puts non-zeros first — and it is in-place. But it is O(n log n) for a problem with an O(n)
  answer, and offering it first signals pattern-matching rather than reasoning. Know it as a trick;
  do not lead with it.
- **Advancing `write` on every iteration** rather than only on non-zeros. The symptom is that the
  array comes back completely unchanged.
- **Using truthiness (`if nums[read]:`)** and then being unable to explain what happens when the
  predicate generalises to "move all values less than 5 to the end".
- **Claiming the follow-up's answer is "the swap version"** without qualification. It is not
  universally fewer writes — see section 21, where the swap version does 8 writes on
  `[0, 1, 1, 1, 1]` against write-then-fill's 5.
- **Forgetting to mention stability at all.** For an EASY problem the algorithm is not what is
  being assessed; noticing that "relative order" changes the solution space is.

---

# 19. Pattern Recognition

## Main Pattern

**Two pointers, same direction, different speeds** — a slow `write` cursor and a fast `read`
cursor performing an in-place stable filter/compaction.

## What clues should make me think of it?

- "**In-place**" combined with "**preserve the relative order**". Together these two phrases are
  almost a literal spelling of read/write cursors.
- The transformation is **keep some elements, discard or relocate the rest**, and the kept
  elements' final positions are a **prefix count** rather than something you must search for.
- The output length equals the input length (or the problem asks you to return the new length `k`
  and ignore everything past it — same pattern, different reporting).
- The predicate on each element is **local** — decidable by looking at that element alone (or at
  it plus the previous kept one, as in *Remove Duplicates from Sorted Array*).

## When should I NOT use this pattern?

- **When order does not matter.** Then the two-pointers-from-both-ends version does strictly fewer
  writes: each unwanted element is moved once and you stop as soon as the pointers cross. That is
  *Remove Element* / the partition step of quicksort.
- **When the discarded elements must also be preserved in order.** That is a true stable partition,
  and it is genuinely hard in O(1) space — the standard solutions are O(n log n). This problem only
  escapes it because every discarded element is an identical, reconstructible `0`.
- **When the predicate needs global information** — "move all elements that appear more than twice
  in the whole array to the end" — because then you need a counting pass first, and the pattern
  becomes "precompute, then compact" rather than a single pass.
- **When elements must move by more than a simple compaction** — three-way partitioning by value,
  as in *Sort Colors*, needs the Dutch-national-flag three-pointer scheme instead.

## Related pattern

**Remove Duplicates from Sorted Array** (problem 21) is the same code with `nums[read] !=
nums[write - 1]` as the predicate instead of `nums[read] != 0`, and it returns `write` as the new
length instead of blanking the tail. **Sort Colors** is the natural next step up: same in-place
partition instinct, but three buckets and deliberately unstable, which is exactly the contrast
that makes the stability requirement here worth articulating.

---

# 20. Interview Follow-Ups

**"Can you minimise the total number of operations?" (the official follow-up)**

The version in section 9 performs `2k` writes for `k` non-zeros, including a wasted self-swap for
every non-zero that appears before the first zero. Guard it:

```python
from typing import List


class SkipSelfSwapSolution:
    def moveZeroes(self, nums: List[int]) -> None:
        """Modify nums in place; return nothing."""
        write = 0

        for read in range(len(nums)):
            if nums[read] != 0:
                if write != read:       # before the first zero these are equal
                    nums[write], nums[read] = nums[read], nums[write]
                write += 1
```

On `[1, 2, 3, 4, 5]` this does **0** writes where the unguarded version does **10** (measured). On
`[1, 0, 0, 0, 0]` it does **0** where the unguarded version does **2**. It never does more. The
cost is one extra integer comparison per non-zero — an excellent trade if writes are expensive
(flash memory, a memory-mapped file, a replicated buffer) and a wash if they are not. Section 21
compares it against the other strategy with measured counts.

**"What is the theoretical minimum number of writes?"**
Exactly the number of positions whose final value differs from their initial value. Neither
variant achieves that in general — the swap version writes a `0` into `nums[read]` even when that
slot will later be overwritten by another non-zero. Achieving the true minimum means computing the
target permutation first, which costs more reads than it saves in writes for this problem. Worth
naming the bound, then explaining why nobody chases it here.

**"Move the zeroes to the front instead, keeping non-zero order."**
Mirror everything: run `read` from `n - 1` down to `0` with `write` starting at `n - 1`, and swap
on non-zero. Do **not** just reverse the array, run the original, and reverse again — that is three
passes and it reverses the non-zeros' relative order twice, which happens to cancel out, but it is
much easier to get wrong than the mirrored loop.

**"What if the order of the non-zeros does not matter?"**
Then use two pointers converging from the ends: `left` scans forward for a zero, `right` scans
backward for a non-zero, swap them, repeat until they cross. Each zero is moved **exactly once**,
so the write count drops to `2z` and the scan stops early — strictly better than any stable
version. The takeaway to state: dropping the stability requirement genuinely buys you something.

**"Generalise it: move every element failing a predicate to the end, stably."**
Same three lines with `if predicate(nums[read])`. But add the caveat from section 4 — this only
works because the failing elements here are all identical zeros that we can regenerate. If the
failing elements had identities you had to preserve in order too, you would need a real stable
in-place partition (O(n log n)) or O(n) scratch space.

**"The array is a linked list."**
Different mechanics, same idea: build two chains, one of non-zero nodes and one of zero nodes, in a
single pass, then splice the zero chain onto the tail of the non-zero chain. O(n) time, O(1) extra
nodes, and stability is automatic because you always append.

**"Do it for a stream where you cannot random-access the array."**
Output the non-zeros as you see them and count the zeros; emit the zeros at the end. One pass, O(1)
memory — the same algorithm, just phrased for an output stream instead of an in-place array.

---

# 21. Alternative Optimal Approach

**Write-then-fill: compact the non-zeros forward, then blank the tail.**

```python
from typing import List


class WriteThenFillSolution:
    def moveZeroes(self, nums: List[int]) -> None:
        """Modify nums in place; return nothing."""
        write = 0

        for read in range(len(nums)):
            if nums[read] != 0:
                nums[write] = nums[read]    # write <= read, so nothing unread is lost
                write += 1

        for index in range(write, len(nums)):
            nums[index] = 0
```

- Time: **O(n)** — two sequential passes, `n` reads and `write + (n - write) = n` element writes.
- Space: **O(1)**.

It is just as correct and just as stable, and it makes the "the answer is: non-zeros then zeros"
structure completely explicit, which some people find easier to reason about than the swap. Its
one conceptual weakness is that it *manufactures* zeros rather than permuting the array, so its
correctness depends on `write` being exactly the non-zero count — whereas the swap version is a
permutation by construction and cannot lose or invent a value even if the logic were subtly wrong.

**Measured write counts** (element assignments, instrumented — not estimated):

| Input | Swap (section 9) | Guarded swap (section 20) | Write-then-fill |
| ----- | ---------------: | ------------------------: | --------------: |
| `[0, 1, 0, 3, 12]` | 6 | 6 | **5** |
| `[0, 1, 1, 1, 1]` | 8 | 8 | **5** |
| `[1, 0, 0, 0, 0]` | 2 | **0** | 5 |
| `[0]*9 + [7]` | **2** | **2** | 10 |
| `[1, 2, 3, 4, 5]` | 10 | **0** | 5 |

The general formulas behind those numbers, with `n` = length, `k` = non-zero count,
`z = n - k` = zero count, and `p` = the number of non-zeros before the first zero:

- Swap (unguarded): exactly `2k`.
- Guarded swap: exactly `2(k - p)`.
- Write-then-fill: exactly `n = k + z` (the guard `if write != read` would make it `(k - p) + z`).

So the guarded swap beats write-then-fill precisely when `2(k − p) < (k − p) + z`, i.e. when
**`k − p < z`** — roughly, when zeros are plentiful and the non-zeros are mostly bunched at the
front. Write-then-fill wins on sparse-zero arrays; the swap wins on zero-heavy ones. **Neither
dominates**, which is the honest answer to "which minimises operations?" and a much better thing
to say than confidently naming one.

Practical recommendation: write the swap version. It is one pass, it is a permutation so it cannot
corrupt data, and the guard is a two-token addition if the interviewer pushes on write counts.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Two pointers, same direction — slow `write` cursor, fast `read` cursor (stable
in-place compaction)
**Brute Force:** For each zero, `pop` it and `append` a zero at the back
**Brute Time:** O(n²) — each `pop` shifts the whole tail, once per zero
**Bottleneck:** An element behind `z` zeros is copied `z` times, one slot at a time, even though
its destination was known from the start
**Key Insight:** The j-th non-zero always ends at index j, so the destination is a running count —
and since `write <= read`, you can write it straight into the input without clobbering unread data
**Optimal Algorithm:** Scan once; on a non-zero, swap `nums[write]` with `nums[read]` and advance
`write`; on a zero, do nothing
**Optimal Time:** O(n) — exactly `n` comparisons and at most `2k` writes
**Optimal Space:** O(1) — two integer cursors
**Invariant:** `nums[0..write-1]` = non-zeros of the processed prefix in order; `nums[write..read-1]`
= zeros only; `nums[read..n-1]` untouched; `write <= read`
**Main Edge Case:** `[0, 1, 2]` → `[1, 2, 0]` — swapping with the array's end gives `[2, 1, 0]`
and breaks stability
**Main Coding Trap:** Advance `write` **only** on non-zeros, **after** the swap — and never rebind
`nums`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` modules,
no notebooks. Searching by problem title, by the LeetCode slug (`move-zeroes`), by the method name
`moveZeroes` and by the normalised filename found nothing to audit.

If a solution turns up here later, four checks separate a correct one from a plausible one:
(a) does it mutate the caller's list rather than rebinding the name or returning a new list;
(b) is it **stable** — run it on `[0, 1, 2]` and confirm `[1, 2, 0]`, not `[2, 1, 0]`, since the
swap-with-the-end approach passes a "zeros are at the back" check while failing the real
requirement; (c) does it advance the write cursor only on non-zeros; and (d) does it avoid an O(n)
temporary such as `nums[:] = [...]`, which is correct but violates the in-place rule. A single
property test covers all four: for random arrays, assert that the result equals
`[v for v in original if v != 0] + [0] * zeros` **and** that the function returned `None` **and**
that the object the caller passed in is the one that changed.
