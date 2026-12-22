# Rotate Array

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/rotate-array
**Topics:** Array, Math, Two Pointers
**Main Pattern:** In-place block swap via three reversals (`reverse(X+Y) = reverse(Y)+reverse(X)`)
**CSV Position:** 51
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an integer array `nums` and a non-negative integer `k`. We must rotate the array
**to the right** by `k` positions — the element at index `i` ends up at index `(i + k) % n` —
and we must do it **in place**: the function returns `None`, and the judge inspects the caller's
own list object afterwards.

The details that actually change the code:

- **"To the right."** `[1,2,3,4,5,6,7]` with `k = 3` becomes `[5,6,7,1,2,3,4]`. The *last* `k`
  elements move to the front. Getting this backwards is the most common wrong answer, and it
  looks superficially plausible because the output is still a rotation.
- **`k` can exceed `n`.** The constraints allow `0 <= k <= 10^5` and `1 <= n <= 10^5`
  independently, so `k = 10^5` with `n = 3` is a legal input. Rotating by `n` is the identity,
  so only `k % n` matters — and skipping that reduction is not a mild inefficiency here, it is
  an `IndexError`.
- **`k` may be `0`**, meaning "do nothing".
- **In place, returning nothing.** Writing `nums = something` inside the method rebinds a local
  name and the caller sees no change at all. You must mutate the list object — swap elements, or
  use slice assignment `nums[:] = ...`.
- **`n >= 1`**, so the array is never empty and `k % n` never divides by zero. Worth noticing,
  because if `n` could be `0` the very first line would crash.
- Values span the full signed 32-bit range. In Python that is irrelevant; in C++/Java it means
  "don't do arithmetic on the *values*" — but we never do, we only move them.

The stated follow-up is the real problem: *"Could you do it in-place with O(1) extra space?"*
The `O(n)`-space answer is trivial, so the interview is about the constant-space one.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it and pin down the **direction** with a concrete example — this is the one thing
   worth confirming before writing anything.
2. Point out immediately that `k` can be larger than `n` and that `k % n` is the real rotation
   amount.
3. Name the trivial `O(n)`-space solution so the baseline is on the table, then say you know the
   follow-up wants `O(1)` and go after it.
4. Reframe the problem as a **block swap**, which is what makes the reversal trick discoverable
   rather than memorised.

Something you could actually say:

> "Right rotation by `k`, so index `i` goes to `(i + k) mod n` — with `[1..7]` and `k = 3` I
> should get `[5,6,7,1,2,3,4]`, the last three moving to the front. First thing: `k` can be up
> to `10^5` independently of `n`, and rotating by `n` is a no-op, so I'll reduce `k %= n` up
> front. The dumb version is to rotate one step `k` times, which is `O(n·k)` — with both at
> `10^5` that's `10^10` moves, hopeless. The easy fix is a second array, writing each element
> straight to `(i+k) % n`, which is `O(n)` time but `O(n)` space, and the follow-up specifically
> asks for constant space. So here's how I'd think about it: the answer is just the last `k`
> elements followed by the first `n-k`. That's swapping two adjacent blocks of different lengths
> in place — and the standard way to do that with no extra memory is three reversals."

---

# 3. Clarifying Questions

- Must I mutate the input array, or may I return a new one? (The signature returns `None`, so
  mutation — but confirming it makes the `nums[:] = ...` detail explicit.)
- Is `k` guaranteed non-negative? (Here yes. If negative `k` were allowed, a left rotation, I
  would normalise with `k %= n` — Python's `%` already returns a non-negative result for a
  positive modulus, so `-3 % 7 == 4`, which is exactly right.)
- Should this be optimised for a **single** rotation or for **many** rotations of the same
  array? (Many rotations changes the answer completely — see section 20.)
- Is `O(1)` extra space a hard requirement or a bonus? (If it is hard, the extra-array solution
  is disqualified before I write it.)

**Which constraints decide the algorithm:** `n` up to `10^5` and `k` up to `10^5` together make
the `O(n·k)` brute force about `10^10` element moves — not "slow", but off by four orders of
magnitude, so it is a baseline to name and discard, never to submit. `k` being allowed to exceed
`n` is what forces `k %= n`. And the `O(1)`-space follow-up is what rules out the extra array
and pushes you to either cycle-following or reversals. Notably, the *value* range decides
nothing here: we never compare or add the values, only relocate them, so an `O(n)`-time
solution is available regardless of what the numbers are.

---

# 4. What Should I Notice?

### The output is the input's two halves, swapped

Write the target down explicitly. With `s = n - k`, let `A = nums[0 : s]` (the first `n - k`
elements) and `B = nums[s : n]` (the last `k`). The answer is exactly `B + A`. Verify with the
official example: `n = 7`, `k = 3`, `A = [1,2,3,4]`, `B = [5,6,7]`, answer `[5,6,7,1,2,3,4]`.

This reframing is the whole problem. "Rotate by `k`" sounds like a per-element operation, which
invites you to think about moving elements one at a time. "Swap two adjacent blocks" is a
**structural** operation on two contiguous ranges, and there is a well-known constant-space
technique for exactly that.

### Every element's destination is a closed-form function of its index

`i → (i + k) % n`. There is nothing to search for, no comparison, no data-dependence. That tells
me the answer is a **permutation applied directly**, not a sort, a scan, or a search. Whenever
destinations are computable in `O(1)`, an `O(n)` algorithm exists — the only question is whether
you can apply the permutation without a scratch array.

### "In place" + "O(1) extra space"

Those two phrases together are the signature of a small family of array techniques: two pointers
walking inward, reversal, cycle-following (in-place permutation), and partitioning. Reversal and
cycle-following are the two that apply to a pure rearrangement, and both show up here — reversal
as the primary answer, cycle-following as the alternative.

### `k` is bounded independently of `n`

`0 <= k <= 10^5` while `n` can be as small as `1`. The statement never promises `k < n`. Any
index arithmetic that uses `k` raw — `nums[k]`, `reverse(0, k-1)` — is an out-of-bounds access
waiting to happen. `k %= n` is the first line of the solution, not an afterthought.

### The function returns `None`

That is a hint about mechanics rather than algorithms, but it is the difference between a passing
and a failing submission: the judge reads the caller's array. Rebinding `nums` inside the method
is invisible from outside.

---

# 5. Brute-Force Approach

## Intuition

A rotation by `k` is `k` rotations by `1`. A rotation by `1` is easy to write correctly with no
thought: save the last element, shift everything one slot right, and drop the saved element into
index `0`. Do that `k` times.

This is the version you write to be *sure* you have the direction right, and to have something
to differential-test the clever version against.

## Algorithm

1. Repeat `k` times:
   1. Save `last = nums[n - 1]`.
   2. For `i` from `n - 1` down to `1`, set `nums[i] = nums[i - 1]`. Going **backwards** matters:
      forwards would overwrite each element before it has been read.
   3. Set `nums[0] = last`.

## Python Code

```python
from typing import List


class SolutionBruteForce:
    def rotate(self, nums: List[int], k: int) -> None:
        """Rotate right by one step, k times, in place."""
        n = len(nums)
        for _ in range(k):
            last = nums[n - 1]
            # Shift everything one slot to the right, back to front.
            for i in range(n - 1, 0, -1):
                nums[i] = nums[i - 1]
            nums[0] = last
```

## Time Complexity

The outer loop runs exactly `k` times. Each pass performs one read, `n - 1` assignments in the
inner loop, and one write — so `n + 1` element operations. Total work is `k · (n + 1)`, i.e.
**O(n · k)**.

With `n = 10^5` and `k = 99999` that is roughly `10^10` element moves. A tight C loop does maybe
`10^9` simple operations per second; CPython does perhaps `10^7`–`10^8`. So this is on the order
of **tens of minutes** in Python. It is not "a bit slow", it is the wrong complexity class.

Note that reducing `k %= n` first does **not** rescue it: the worst case after reduction is
`k = n - 1 ≈ 10^5`, which is still `O(n²) ≈ 10^10`.

## Space Complexity

**O(1)** auxiliary — one saved value and a loop index. So the brute force already satisfies the
space follow-up; it is purely the time that is wrong. That is a useful thing to notice, because
it tells you the optimisation you need is about *time*, and any solution you propose must not
trade the space away to get it.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is precise and easy to quantify. Element `nums[i]` needs to end up at
`(i + k) % n`, a single write. The brute force instead writes it **`k` times** — once per outer
pass — walking it one slot at a time all the way to its destination. Out of `k·n` writes, exactly
`n` of them land an element on its final square; the other `(k-1)·n` are intermediate positions
that are immediately overwritten and never read for anything useful.

Put differently: the algorithm's useful-work ratio is `1/k`. It re-derives, `k` separate times,
a shift it could have computed once in closed form.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Every element takes a `k`-step walk to a destination that was known before the first step. The
inner shift loop is re-executed `k` times over the same `n` slots, and between passes the array
holds an intermediate rotation that nobody ever looks at. There are `k·n` writes to accomplish
`n` placements.

Two independent redundancies stack on top of that:

- **Rotations beyond `n` are pure loss.** Rotating `n` times returns the array to its starting
  state. So for `k = 10^5` and `n = 3`, `33333` of the `33333.3` full cycles are literally
  undone. `k % n` is the only part of `k` that matters.
- **Even a single rotation-by-one is a bulk shift.** Moving `n-1` elements one slot each is a
  lot of writes to express a very simple structural change.

## What information do I wish I had?

Two wishes, one after the other, and the second is the productive one.

> **Wish 1:** "I wish I could send every element straight to its final index instead of walking
> it there."

That wish is already granted — `i → (i + k) % n` is closed form. So why is it not immediately an
algorithm? Because applying a permutation in place is not free: if I write `nums[(i+k) % n] = nums[i]`
directly into the same array, I destroy the value that was living at the destination before I
have moved it. The obstacle is not *knowing* the destination, it is *sequencing* the writes.

That gives the second, sharper wish:

> **Wish 2:** "I wish I could reorder the array as a whole-block operation, so that no
> individual write can clobber an unread value."

And that is where the reframing from section 4 pays off. The target is `B + A` where
`A = nums[0 : n-k]` and `B = nums[n-k : n]`. This is not `n` independent element moves — it is
**one swap of two adjacent, unequal-length blocks.**

## What data structure or technique provides that?

Three techniques answer wish 1 or wish 2. It is worth knowing all three and why the third wins.

**(a) A second array.** `rotated[(i + k) % n] = nums[i]` for every `i`, then `nums[:] = rotated`.
The clobbering problem disappears because source and destination are different arrays. `O(n)`
time — but `O(n)` space, which the follow-up forbids.

**(b) Cycle-following ("cyclic replacement").** Answer wish 1 in place by carrying one value at
a time: pick a start index, remember its value, overwrite its destination while picking up the
value that was there, and continue. The permutation `i → (i+k) % n` decomposes into exactly
`gcd(n, k)` disjoint cycles each of length `n / gcd(n, k)`, so a single cycle is generally not
enough and you need an outer loop with a moved-element counter. `O(n)` time, `O(1)` space, and
correct — but the `gcd` argument is easy to get wrong under pressure and the code has a
`while True` with an internal break.

**(c) Three reversals.** Answer wish 2 with an operation that is already known to be safe in
place. Reversal of a contiguous range is the canonical constant-space rearrangement: two pointers
walking toward each other, swapping, each swap touching two slots and losing nothing.

The key identity is:

> **`reverse(X + Y) = reverse(Y) + reverse(X)`**

Reversing a concatenation puts the blocks in the opposite order *and* reverses each block
internally. That is 90% of a block swap — the order is right, only the internals are wrong — and
the internals are fixed by reversing each block back.

So, starting from `nums = A + B` and wanting `B + A`:

| Operation | Range | Array becomes |
| --------- | ----- | ------------- |
| reverse the whole array | `[0, n-1]` | `reverse(B) + reverse(A)` |
| reverse the first `k` slots | `[0, k-1]` | `B + reverse(A)` |
| reverse the last `n-k` slots | `[k, n-1]` | `B + A` ✓ |

The ranges are not a coincidence: after the first reversal, `reverse(B)` occupies exactly the
first `|B| = k` slots and `reverse(A)` occupies exactly the last `|A| = n - k`. That is why the
split index in steps 2 and 3 is `k`, while the split index in the *original* array was `n - k`.
Mixing those two up is the single most common bug in this solution.

## What complexity does that remove?

- **The entire factor of `k`.** `O(n · k)` → `O(n)`. Each element is now touched a small
  constant number of times instead of `k` times.
- **Concretely:** the three reversals perform `⌊n/2⌋ + ⌊k/2⌋ + ⌊(n-k)/2⌋ ≈ n` swaps, so about
  `2n` element writes total. Compare `k·n ≈ 10^10` writes for the brute force at maximum
  constraints against `2 × 10^5` here — a factor of about 50,000.
- **And it removes nothing from the space budget.** Unlike option (a), this stays at `O(1)`
  auxiliary, which is the whole point of the follow-up.

The `k %= n` reduction is what makes all of this well-defined: it guarantees `0 <= k < n`, so
`[0, k-1]` and `[k, n-1]` are both valid (possibly empty) ranges.

---

# 7. Optimal Approach

## Core Idea

Reduce `k` modulo `n`. Then reverse the whole array, reverse its first `k` elements, and reverse
its remaining `n - k` elements. Three linear passes, no extra memory, done.

## Why This Works

Because `reverse` is an involution on a range and it distributes over concatenation by flipping
the block order. The first reversal gets the two blocks into the correct *relative order* at the
cost of scrambling each one internally; the next two reversals undo exactly that internal
scrambling, block by block. Nothing else changes, because reversing a sub-range never moves an
element outside that range.

The `k %= n` line is not a micro-optimisation — it is what keeps the two sub-ranges inside the
array. Without it, `k = n + 1` makes the second reversal address index `n`, which raises
`IndexError` in Python (and silently corrupts memory in C).

## Invariant

The relevant invariant lives inside `_reverse(nums, left, right)`:

> At the top of every iteration, the elements originally at positions `[l₀, left)` and
> `(right, r₀]` have already been swapped into their mirrored positions and are final; the
> elements in `[left, right]` are still in their original relative order and are exactly the
> elements that started there.

Each iteration swaps the two current endpoints, then moves both pointers inward by one, which
restores the invariant with a strictly smaller unfinished region. When `left >= right` the
unfinished region has at most one element (which is already at its own mirror position), so the
range is fully reversed.

At the level of the whole algorithm, the invariant is positional rather than pointer-based:

- After call 1: slots `[0, k-1]` contain the original last `k` elements in reversed order, and
  slots `[k, n-1]` contain the original first `n - k` elements in reversed order.
- After call 2: slots `[0, k-1]` contain the original last `k` elements in **original** order.
- After call 3: slots `[k, n-1]` contain the original first `n - k` elements in original order.

Each call reads and writes only inside its own range, so a completed range is never disturbed
by a later call.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(nums)`.
2. Set `k = k % n`. After this, `0 <= k < n`. (`n >= 1` is guaranteed, so there is no division
   by zero.)
3. If `k == 0`, return immediately — the array is already correct.
4. Reverse the entire array: `_reverse(nums, 0, n - 1)`.
5. Reverse the first `k` positions: `_reverse(nums, 0, k - 1)`.
6. Reverse the remaining positions: `_reverse(nums, k, n - 1)`.
7. Return `None`. The caller's list has been mutated in place.

Helper `_reverse(nums, left, right)`:

1. While `left < right`: swap `nums[left]` and `nums[right]`, then `left += 1` and `right -= 1`.

Two things to hold in your head while writing it:

- The split point in the **original** array is `n - k`, but the split point in the **reversed**
  array is `k`. Steps 5 and 6 use `k`.
- The reversal helper is inclusive on both ends, so the second range is `k` to `n - 1`, not
  `k` to `n`.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def rotate(self, nums: List[int], k: int) -> None:
        """Rotate nums to the right by k steps, in place, using O(1) extra space."""
        n = len(nums)
        k %= n  # rotating by n lands back where we started, so only the remainder matters
        if k == 0:
            return

        self._reverse(nums, 0, n - 1)  # whole array: now it reads tail-reversed + head-reversed
        self._reverse(nums, 0, k - 1)  # un-reverse the k elements that belong at the front
        self._reverse(nums, k, n - 1)  # un-reverse the n - k elements that belong at the back

    def _reverse(self, nums: List[int], left: int, right: int) -> None:
        while left < right:
            nums[left], nums[right] = nums[right], nums[left]
            left += 1
            right -= 1
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).**

Derivation by counting swaps. `_reverse(l, r)` performs `⌊(r - l + 1) / 2⌋` swaps, since the two
pointers start `r - l` apart and close by 2 each iteration. So:

- Call 1 on `[0, n-1]`: `⌊n/2⌋` swaps.
- Call 2 on `[0, k-1]`: `⌊k/2⌋` swaps.
- Call 3 on `[k, n-1]`: `⌊(n-k)/2⌋` swaps.

Total ≈ `n/2 + k/2 + (n-k)/2 = n` swaps, independent of `k`. Each swap is a constant-time tuple
assignment. So the work is linear in `n` with a constant of roughly one swap (two writes) per
element, and — importantly — **`k` has vanished from the cost**. The `k %= n` reduction is `O(1)`.

Every element is read at most twice and written at most twice: once by the whole-array reversal
and once by whichever of the two sub-range reversals covers it. The sub-ranges partition
`[0, n-1]`, so no element is touched by both.

## Space Complexity

**O(1) auxiliary.** Four integers (`n`, `k`, `left`, `right`) and the temporary tuple that
Python builds for the swap, which holds two values. Nothing scales with `n`. There is no
recursion, so no stack growth. The array is mutated in place, so there is no output allocation
either.

---

# 11. Why Is This Optimal?

**Time: yes, with a defensible lower bound.** If `k % n != 0`, the rotation is a permutation
with **no fixed points** — every element moves. So every one of the `n` slots must be written at
least once, and every element must be read at least once, giving `Ω(n)`. We achieve `O(n)`.
Optimal up to constants.

**Space: yes.** `O(1)` auxiliary is the floor for any in-place algorithm and we hit it.

**Constant factor: not quite, and it is worth being honest about.** The triple reversal performs
about `n` swaps, i.e. roughly `2n` element writes, because each element is moved twice — once by
the global reversal and once by its block's reversal. The cycle-following method (section 21)
performs exactly `n` writes, since it places each element directly on its final square. So
cycle-following has half the write traffic in theory.

In practice the reversal usually still wins, for a reason that does not show up in the
asymptotics: reversal accesses memory in two sequential streams and is extremely cache- and
prefetch-friendly, whereas cycle-following jumps in strides of `k` and can miss cache on nearly
every access when `k` is large. And in CPython specifically, both are dominated by interpreter
overhead, so the write count barely matters — but `nums[:] = nums[n-k:] + nums[:n-k]` beats both
by a large constant because the copying happens in C.

So: asymptotically optimal in time and space; the constant is a wash, and the reversal wins on
clarity, which is the deciding factor in an interview.

---

# 12. Correctness Reasoning

**Step 0: what the target actually is.** A right rotation by `k` sends the element at index `i`
to index `(i + k) % n`. Split the original array as `A = nums[0 : n-k]` and `B = nums[n-k : n]`.

- For an element of `B`, write it as `B[t] = nums[n - k + t]` with `0 <= t < k`. Its destination
  is `(n - k + t + k) % n = (n + t) % n = t`. So `B` lands on indices `[0, k-1]`, in order.
- For an element of `A`, write it as `A[t] = nums[t]` with `0 <= t < n - k`. Its destination is
  `(t + k) % n = t + k`, since `t + k <= n - 1`. So `A` lands on indices `[k, n-1]`, in order.

Therefore the correct output is exactly the concatenation **`B + A`**. Everything below shows
the three reversals produce that.

**Step 1: `reverse(A + B) = reverse(B) + reverse(A)`.** Let `C = A + B`, so `C` is the original
array of length `n`, and let `R = reverse(C)`, i.e. `R[j] = C[n - 1 - j]`.

- For `0 <= j <= k - 1`: `n - 1 - j` lies in `[n - k, n - 1]`, which is `B`'s territory. Writing
  `C[n-1-j] = B[(n-1-j) - (n-k)] = B[k - 1 - j]`, and `reverse(B)[j] = B[k - 1 - j]`. So
  `R[j] = reverse(B)[j]`: the first `k` slots of `R` hold `reverse(B)`.
- For `k <= j <= n - 1`: `n - 1 - j` lies in `[0, n - 1 - k]`, which is `A`'s territory, so
  `C[n-1-j] = A[n-1-j]`. And `reverse(A)[j - k] = A[(n - k) - 1 - (j - k)] = A[n - 1 - j]`. So
  `R[j] = reverse(A)[j - k]`: the last `n - k` slots of `R` hold `reverse(A)`.

That is precisely the claim, and it also pins the boundary at index `k`.

**Step 2 and 3: un-reversing each block.** `reverse` restricted to a range is an involution:
applying it twice to the same range restores the original contents of that range, because the
map `j → (l + r) - j` is its own inverse. Call 2 applies it to `[0, k-1]`, whose contents are
`reverse(B)`, yielding `B`. Call 3 applies it to `[k, n-1]`, whose contents are `reverse(A)`,
yielding `A`. Neither call reads or writes outside its own range, so call 3 cannot disturb what
call 2 finished. The final array is `B + A`. ∎

**Why `k %= n` is required, not cosmetic.** With `k >= n`, step 5 calls `_reverse(nums, 0, k-1)`
with `k - 1 >= n - 1`; for `k > n` the first swap indexes `nums[k-1]` with `k - 1 >= n`, which
raises `IndexError`. (For the single value `k == n` it happens to work by accident, because
reversing the whole array twice cancels — do not rely on accidents.) After reduction,
`0 <= k <= n - 1`, so both sub-ranges are in bounds.

**Why the `k == 0` early return is an optimisation, not a correctness requirement.** With
`k = 0`, call 2 is `_reverse(nums, 0, -1)`, whose loop condition `0 < -1` is false, so it is a
no-op; call 3 is `_reverse(nums, 0, n-1)`, which un-does call 1. The array is restored. The
early return simply avoids two pointless linear passes. Saying this out loud is better than
including the guard and not knowing why.

**Termination.** Each `_reverse` iteration decreases `right - left` by exactly 2, so from a
finite starting gap the loop ends after `⌊(r-l+1)/2⌋` iterations. There are exactly three calls.

**In-placeness.** Every write is `nums[index] = value` on the caller's list object. The name
`nums` is never rebound, so the mutation is visible to the caller.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `k = 0` | `[1,2,3], k = 0` | Reversing the whole array and never undoing it | `k %= n` leaves 0 and the early return fires; even without the guard, calls 1 and 3 cancel |
| `k == n` | `[1,2,3], k = 3` | Treating a full cycle as a real rotation | `k %= n` maps it to 0 → identity |
| `k > n` | `[1,..,7], k = 10` | **`IndexError`** from `_reverse(nums, 0, k-1)` touching `nums[k-1]` with `k-1 >= n` | `k %= n` reduces to 3 before any indexing happens |
| `n = 1` | `[7], k = 99999` | `k % 1` mis-handled, or `_reverse(nums, 0, 0)` looping forever | `k %= 1` is always 0 → early return; and `_reverse(l, l)` exits immediately since `l < l` is false |
| `n = 2, k = 1` | `[1,2], k = 1` → `[2,1]` | Off-by-one in the sub-ranges, invisible on longer arrays | Ranges `[0,0]` and `[1,1]` are both single elements; the whole-array reversal does the work |
| `k = n - 1` | `[1,2,3,4,5], k = 4` → `[2,3,4,5,1]` | Confusing right-rotate-by-`n-1` with left-rotate-by-`n-1` | Direction is fixed by the `B + A` derivation, not by intuition |
| Duplicates / all values equal | `[4,4,4,4], k = 2` | A solution that "detects no change" and skips work | Positions are moved unconditionally; equal values simply make the change invisible |
| 32-bit boundary values | `[-2**31, 2**31 - 1, 0], k = 1` | Arithmetic on the *values* (there is none) or a sentinel like `-1` used as "empty" | Only indices are computed; values are moved verbatim |
| `gcd(n, k) > 1` | `[1,..,6], k = 2` | Relevant to the **cyclic** alternative: one cycle covers only `n / gcd` elements | The reversal method is oblivious to `gcd`; the cyclic version in section 21 needs the outer restart loop |

---

# 14. Dry Run the Optimal Solution

`nums = [1, 2, 3, 4, 5, 6, 7]`, `k = 3`. `n = 7`, `k % 7 = 3`, so `A = [1,2,3,4]`, `B = [5,6,7]`,
target `[5,6,7,1,2,3,4]`.

| Phase | left | right | Swap | Array after |
| ----- | ---: | ----: | ---- | ----------- |
| — | — | — | initial | `[1,2,3,4,5,6,7]` |
| 1 · reverse `[0,6]` | 0 | 6 | `1 ↔ 7` | `[7,2,3,4,5,6,1]` |
| 1 | 1 | 5 | `2 ↔ 6` | `[7,6,3,4,5,2,1]` |
| 1 | 2 | 4 | `3 ↔ 5` | `[7,6,5,4,3,2,1]` |
| 1 | 3 | 3 | stop (`left < right` false) | `[7,6,5,4,3,2,1]` |
| 2 · reverse `[0,2]` | 0 | 2 | `7 ↔ 5` | `[5,6,7,4,3,2,1]` |
| 2 | 1 | 1 | stop | `[5,6,7,4,3,2,1]` |
| 3 · reverse `[3,6]` | 3 | 6 | `4 ↔ 1` | `[5,6,7,1,3,2,4]` |
| 3 | 4 | 5 | `3 ↔ 2` | `[5,6,7,1,2,3,4]` |
| 3 | 5 | 4 | stop | `[5,6,7,1,2,3,4]` ✓ |

Read the array after phase 1: `[7,6,5 | 4,3,2,1]` is literally `reverse(B) | reverse(A)`, with
the boundary at index `k = 3`. Phases 2 and 3 just un-scramble each side. Six swaps for seven
elements, matching the `≈ n` count from section 10.

---

# 15. How I Would Explain This While Coding

> "First line is `k %= n`, because `k` can be bigger than the array and rotating by `n` is a
> no-op — without this the sub-range reversals go out of bounds. If the remainder is zero I can
> return straight away.
>
> The insight is that the answer is just the last `k` elements followed by the first `n - k`.
> So I'm not really moving elements, I'm swapping two adjacent blocks. The trick for doing that
> with no extra memory is that reversing a concatenation flips the block order — `reverse(A+B)`
> equals `reverse(B) + reverse(A)`. So if I reverse the whole array, the two blocks are now in
> the right order but each one is internally backwards. Then I reverse each block in place to
> fix it.
>
> The boundary is the bit to be careful about: in the original array the split was at `n - k`,
> but after reversing the whole thing the first block has length `k`, so the second and third
> reversals split at `k`. I'll write a small inclusive `_reverse(left, right)` helper with two
> pointers walking inward so I don't repeat the swap loop three times.
>
> That's three linear passes, about `n` swaps total, `O(n)` time and `O(1)` space — and note
> `k` has completely dropped out of the cost, which is exactly what was wrong with the naive
> shift-`k`-times version."

---

# 16. How I Should Code It in an Interview

1. **Write `n = len(nums)` and `k %= n` before anything else.** Say why: `k` can exceed `n`, and
   every index expression below depends on `0 <= k < n`.
2. Add the `if k == 0: return` guard and say it is an early exit, not a correctness fix.
3. **Write the `_reverse` helper first**, before the three calls, and make it inclusive on both
   ends. Deciding "inclusive or exclusive" once, in one place, is what prevents the three call
   sites from disagreeing.
4. Write the three calls in order, narrating each one's *meaning* rather than its indices:
   whole array, then the block that belongs at the front, then the block that belongs at the
   back.
5. Sanity-check the direction on a 3-element example before you say you are done. Do it out
   loud — `[1,2,3]` with `k = 1` must give `[3,1,2]`, not `[2,3,1]`.

Order-of-operations traps to state explicitly:

> **`k %= n` comes before every index computation.** Not after the first reversal, not "I'll
> handle big `k` at the end". `_reverse(nums, 0, k - 1)` with an unreduced `k` is an
> `IndexError`, and in a language without bounds checking it is silent memory corruption.

> **The three ranges are `[0, n-1]`, `[0, k-1]`, `[k, n-1]` — in that order.** Reversing
> `[0, n-k-1]` and `[n-k, n-1]` after the global reversal is the classic wrong split: it uses
> the *original* array's boundary on the *reversed* array. It produces a left rotation by `k`
> instead of a right rotation, which is subtly wrong and passes about half of casual tests.
> Swapping the order of calls 2 and 3 is harmless (they touch disjoint ranges); using the wrong
> boundary is not.

> **Mutate, never rebind.** If you take the slicing shortcut, it must be
> `nums[:] = nums[n-k:] + nums[:n-k]`. Writing `nums = nums[n-k:] + nums[:n-k]` rebinds a local
> name and the caller's array is untouched — the judge reports a wrong answer while your printed
> output looks perfect, which is a miserable way to lose ten minutes.

One more trap specific to the slicing shortcut: `nums[:] = nums[-k:] + nums[:-k]` still needs
`k %= n`. Python **clamps** out-of-range slice bounds instead of raising, so `k = 7` on a
5-element array silently produces the *unrotated* array rather than an error. The reversal
version at least fails loudly.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1,2,3,4,5,6,7], k = 3
Expected: [5,6,7,1,2,3,4]
The direction test. A left rotation gives [4,5,6,7,1,2,3], so this single case catches
the most common wrong answer — and it also catches using n-k instead of k as the split
point for reversals 2 and 3.
```

```text
nums = [1,2,3,4,5,6,7], k = 10
Expected: [5,6,7,1,2,3,4]   (same as k = 3)
Catches a missing k %= n. Without it, _reverse(nums, 0, 9) raises IndexError.
```

```text
nums = [1,2,3], k = 3   and   nums = [1,2,3], k = 0
Expected: [1,2,3] for both
Full-cycle and zero rotation. Catches a solution that reverses the whole array and never
undoes it, and catches an off-by-one that treats k = n as k = n - 1.
```

```text
nums = [7], k = 99999
Expected: [7]
Minimum array size with a huge k. Catches modulo mistakes at n = 1 and any reverse helper
that loops on a single-element range.
```

```text
nums = [1,2,3,4,5,6], k = 2
Expected: [5,6,1,2,3,4]
gcd(n, k) = 2, so the permutation splits into two disjoint cycles. Irrelevant to the
reversal method but essential if you present the cyclic-replacement version — a single
cycle starting at index 0 touches only indices 0, 2, 4 and leaves 1, 3, 5 unrotated.
```

```text
alias = nums; Solution().rotate(nums, 3); assert alias == expected
Expected: the change is visible through a second reference to the same list
The in-place test. Catches `nums = rotated` instead of `nums[:] = rotated` — a bug that is
completely invisible if you only print the local variable inside the method.
```

---

# 18. Common Interview Mistakes

- **Rotating left instead of right.** `nums[k:] + nums[:k]` is a *left* rotation. The right one
  is `nums[n-k:] + nums[:n-k]`, equivalently `nums[-k:] + nums[:-k]`. Check it on `[1,2,3], k=1`
  before you commit.
- **Forgetting `k %= n`.** Raises `IndexError` in the reversal version and silently returns the
  original array in the slicing version. Both are avoidable with one line.
- **Rebinding `nums` instead of mutating it.** The method returns `None`; the caller reads the
  list object. `nums = ...` does nothing observable.
- **Using the original split point after the global reversal.** Reversing `[0, n-k-1]` and
  `[n-k, n-1]` instead of `[0, k-1]` and `[k, n-1]`. This is the bug that most often survives a
  quick eyeball because the output is *a* rotation, just the wrong one.
- **Writing the cyclic version with a single cycle.** Starting at index 0 and following
  `i → (i+k) % n` until you return to 0 covers only `n / gcd(n, k)` elements. You need either a
  moved-element counter with a restart, or an outer loop over `gcd(n, k)` starting points.
- **Claiming `O(1)` space while calling `nums[:] = nums[-k:] + nums[:-k]`.** That builds two
  temporary lists totalling `n` elements. It is a fine answer — it is `O(n)` time and genuinely
  fast in CPython — but call it `O(n)` space, because it is.
- **Doing the modulo but leaving the brute force in place.** `k %= n` turns `O(n·k)` into
  `O(n²)`, which at `n = 10^5` is still `10^10`. The modulo is necessary, not sufficient.
- **Reaching for `collections.deque(nums).rotate(k)`.** It is correct and `O(k)`, but you then
  have to copy back into `nums`, and more importantly it answers "do you know the library"
  rather than "can you rearrange an array in place", which is the question being asked.
- **Not stating the direction check.** Even a correct solution reads as luck if you never say
  which way the elements move and why the last `k` go first.

---

# 19. Pattern Recognition

## Main Pattern

**In-place block swap by triple reversal.** Rotating right by `k` is swapping the adjacent blocks
`A = nums[0:n-k]` and `B = nums[n-k:n]`, and `reverse(X + Y) = reverse(Y) + reverse(X)` turns
that swap into three linear reversals with no extra memory.

## What clues should make me think of it?

- **"Rotate", "shift cyclically", "move the last `k` to the front"** — anything whose target can
  be written as a **concatenation of two contiguous slices in swapped order**. That is the
  trigger; if you can write the answer as `B + A`, reversal applies.
- **"In place" plus "O(1) extra space" on a pure rearrangement** (no comparisons, no search).
  Reversal is one of only a handful of constant-space rearrangement primitives.
- **The destination of each element is a closed-form function of its index**, so there is no
  algorithmic decision to make — only a sequencing problem, which reversal solves by moving
  whole ranges at a time.
- **A parameter that can exceed the array length.** Seeing `0 <= k <= 10^5` next to
  `1 <= n <= 10^5` should make you write `k %= n` reflexively.

## When should I NOT use this pattern?

- **When extra space is free.** `nums[:] = nums[n-k:] + nums[:n-k]` is one line, obviously
  correct, and in CPython it is faster than any hand-written loop because the copy happens in C.
  If nobody asked for `O(1)` space, that is the better answer — and saying "here's the one-liner,
  and here's the constant-space version if you want it" is stronger than either alone.
- **When you rotate the same array repeatedly.** Then physically moving elements at all is the
  mistake — keep a logical offset instead (section 20).
- **When the two "blocks" are not contiguous.** The identity only works on adjacent ranges.
  Interleaved rearrangements need cycle-following or a scratch array.
- **When the structure is a linked list or a deque.** A list rotation is `O(1)` pointer surgery
  after finding the cut point (LC 61); a deque rotation is `O(k)` pointer updates. Reversal
  would be a strictly worse way to do either.

## Related pattern

**Rotate Image (LC 48)** is the same idea one dimension up: an in-place 90° rotation is
"transpose, then reverse each row" — two simple in-place operations composed to produce a
complicated-looking permutation. **Reverse Words in a String** uses exactly this file's identity:
reverse the whole string, then reverse each word. **Rotate List (LC 61)** is this problem on a
linked list, where the answer is to close the list into a ring and cut it at `n - k % n`. And
**cyclic sort / in-place permutation** problems (LC 41, LC 442) are the cycle-following cousin
in section 21.

---

# 20. Interview Follow-Ups

**"Rotate left by `k` instead."**
A left rotation by `k` is a right rotation by `n - k`, so either call the same routine with
`n - k % n`, or keep the same three reversals and swap the split: reverse the whole array,
reverse `[0, n-k-1]`, reverse `[n-k, n-1]`. Say which one you are doing, because this is exactly
the boundary that causes bugs.

**"What if `k` can be negative?"**
`k %= n` in Python already normalises it: `-3 % 7 == 4`, and rotating right by `-3` *is* rotating
right by `4` when `n = 7`. In C++/Java, `%` can return a negative value, so you need
`k = ((k % n) + n) % n`. This is a good moment to mention that the language matters.

**"The array is rotated thousands of times. Optimise for that."**
Stop moving elements. Keep an integer `offset`, and define `get(i)` as
`nums[(i - offset) % n]` (or store the offset in the other direction — pick one and be
consistent). Then a rotation is `offset = (offset + k) % n`: **O(1) per rotation**, `O(1)` per
access, zero data movement. This is exactly how a ring buffer works, and it is the right answer
whenever rotation is an operation rather than a one-off transformation. Materialise the array
only when someone actually needs it contiguously.

**"Do it in `O(1)` space with exactly `n` writes instead of `2n`."**
That is the cyclic-replacement version in section 21. Mention the `gcd(n, k)` cycle count, and
mention that it usually loses to reversal in wall-clock time despite the better write count
because of its strided memory access.

**"Rotate a linked list right by `k` (LC 61)."**
Walk the list to find its length `n` and its tail, join the tail to the head to form a ring, then
walk `n - k % n` steps from the head and cut. `O(n)` time, `O(1)` space, and no elements move at
all — only two pointer writes. Worth contrasting: on an array, rotation costs `Θ(n)` data
movement; on a ring or a linked list it is `O(1)` structural work.

**"Rotate a 2D matrix by 90° in place (LC 48)."**
Transpose it (swap `m[i][j]` with `m[j][i]` for `j > i`), then reverse each row. Same design
philosophy as this problem: express a complicated permutation as a composition of two trivially
in-place operations.

**"Check whether one string is a rotation of another."**
`len(s) == len(t) and s in (t + t)`. A different use of the same block-decomposition idea:
every rotation of `t` appears as a contiguous substring of `t + t`.

---

# 21. Alternative Optimal Approach

Two alternatives are worth knowing here, for different reasons.

**A. Cyclic replacement — `O(n)` time, `O(1)` space, exactly `n` writes.**

Answer wish 1 from section 6 directly: carry a value in hand, drop it on its destination, and
pick up whatever was there. The permutation `i → (i + k) % n` decomposes into `gcd(n, k)`
disjoint cycles, each of length `n / gcd(n, k)`, so one cycle is generally not enough — hence
the moved-element counter and the restart at the next index.

```python
from typing import List


class SolutionCyclic:
    def rotate(self, nums: List[int], k: int) -> None:
        n = len(nums)
        k %= n
        if k == 0:
            return

        moved = 0
        start = 0
        while moved < n:
            current = start
            carried = nums[start]
            while True:
                target = (current + k) % n
                nums[target], carried = carried, nums[target]
                current = target
                moved += 1
                if current == start:  # the cycle closed
                    break
            start += 1  # next cycle begins at the next untouched slot
```

- **Time: O(n).** The `moved` counter increases by exactly one per inner iteration and the outer
  loop stops at `moved == n`, so there are exactly `n` inner iterations total across all cycles.
- **Space: O(1).** One carried value plus three indices.
- **Why it is worth knowing:** it is the general technique for applying *any* permutation in
  place, not just a rotation, so it transfers to problems where no reversal identity exists.
- **Why it is not my default answer:** the `gcd` reasoning is easy to state wrong under pressure,
  the `while True` with an internal break is easy to get subtly wrong, and its stride-`k` access
  pattern is cache-hostile. It buys `n` writes instead of `2n`, which is rarely the bottleneck.

**B. Extra array — `O(n)` time, `O(n)` space, and the clearest code of the three.**

```python
from typing import List


class SolutionExtraArray:
    def rotate(self, nums: List[int], k: int) -> None:
        n = len(nums)
        k %= n
        rotated = [0] * n
        for i in range(n):
            rotated[(i + k) % n] = nums[i]
        nums[:] = rotated  # slice assignment mutates the caller's list in place
```

- **Time: O(n)** — one pass to fill `rotated`, one `O(n)` slice assignment to copy back.
- **Space: O(n)** — the scratch array. This is precisely what the follow-up asks you to remove.
- The `nums[:] = rotated` line is doing real work: it is what makes this "in place" from the
  caller's perspective. `nums = rotated` would not be.
- Its honest role in an interview: state it in ten seconds as the obvious baseline, confirm the
  interviewer wants `O(1)` space, then move to the reversals. Presenting it as your final answer
  when the follow-up is printed in the problem is leaving the actual question unanswered.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** In-place block swap by three reversals; `reverse(X+Y) = reverse(Y)+reverse(X)`
**Brute Force:** Rotate right by one, `k` times (save last, shift all right, put it at index 0)
**Brute Time:** O(n·k) — about 10¹⁰ moves at the constraint maximum; `k %= n` only gets it to O(n²)
**Bottleneck:** Each element is walked `k` slots one at a time to a destination known in closed
form as `(i + k) % n`; `k·n` writes to accomplish `n` placements
**Key Insight:** The answer is `B + A` with `A = nums[0:n-k]`, `B = nums[n-k:]` — a swap of two
adjacent blocks, and reversing the whole array puts the blocks in the right order at the cost of
scrambling each internally
**Optimal Algorithm:** `k %= n`; reverse `[0, n-1]`, then `[0, k-1]`, then `[k, n-1]`
**Optimal Time:** O(n) — about `n` swaps total, and `k` drops out of the cost entirely
**Optimal Space:** O(1)
**Invariant:** After the global reversal, slots `[0, k-1]` hold `reverse(B)` and `[k, n-1]` hold
`reverse(A)`; each later reversal fixes one block and never touches the other
**Main Edge Case:** `k > n` — without `k %= n` the second reversal indexes past the end and
raises `IndexError`; `k = 0` and `k = n` must both be no-ops
**Main Coding Trap:** The split for reversals 2 and 3 is `k`, **not** `n - k` — `n - k` is the
boundary in the *original* array, `k` is the boundary in the *reversed* one; and mutate `nums`
(`nums[:] = ...`) rather than rebinding it

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no Python,
Java or C++ files, no notebooks. Searching by problem title, by the LeetCode slug
(`rotate-array`), and by normalised filename and folder name returned nothing.

If an implementation shows up here later, the four checks that matter are: (a) is there a
`k %= n` before any index arithmetic — feed it `n = 7, k = 10` and see whether it raises; (b) do
reversals 2 and 3 split at `k` rather than `n - k` — feed it `[1,2,3], k = 1` and confirm
`[3,1,2]` rather than `[2,3,1]`; (c) does it mutate the caller's list or rebind a local name —
check through a second reference to the same object; and (d) if it uses cyclic replacement, does
it have the outer restart loop — feed it `n = 6, k = 2`, where `gcd = 2` means a single cycle
leaves half the array unrotated.
