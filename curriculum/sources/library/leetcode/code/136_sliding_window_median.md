# Sliding Window Median

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/sliding-window-median
**Topics:** Array, Hash Table, Sliding Window, Heap (Priority Queue)
**Main Pattern:** Two heaps split at the median, with **lazy deletion** (a `to_remove` count map) and an explicit live-size balance counter
**CSV Position:** 136
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

A window of fixed width `k` slides across `nums`, one position at a time. For each of the
`n - k + 1` positions we must output the **median** of the `k` values currently inside it: the
middle value when `k` is odd, and the average of the two middle values when `k` is even.
The answers come back as a list of floats and are accepted within `10^-5`.

The details that matter:

- **The median is a middle order statistic**, not an extreme. That single fact is why the
  obvious data structure — a heap — does not directly apply. A heap gives you a minimum or a
  maximum in O(1); it tells you nothing about the middle.
- **Every step is one insertion plus one deletion**, and the deleted element is
  `nums[right - k]` — an *arbitrary* element, not the smallest or the largest. Deleting an
  arbitrary element is precisely what heaps do not support.
- **Duplicates are allowed and are not special-cased away.** So "delete the value 3" is
  ambiguous when several 3s are stored, and the bookkeeping has to survive that ambiguity.
  This is the detail that separates a working solution from one that passes the examples.
- `-2^31 <= nums[i] <= 2^31 - 1` — the values span the whole signed 32-bit range, so the sum
  of the two middle values overflows a 32-bit integer. Python is immune; a Java or C++
  answer needs `long` or `(a + b) / 2.0` rewritten as `a / 2.0 + b / 2.0`.
- `1 <= k <= nums.length <= 10^5`, so both `k = 1` and `k = n` are legal, and `n · k` can reach
  `5 × 10^9`.

If you have already done **Find Median from Data Stream** (problem 56), you have the median
half of this problem: two heaps, lower half and upper half, median read off the two tops.
Everything genuinely new here is the *deletion*, and that is where all the difficulty lives.

---

# 2. What Should I Say First in an Interview?

The right opening is to separate what you already know from what is new, and then to be
explicit that the deletion is the hard part rather than discovering that halfway through.

Something you could actually say:

> "The median of a *static* collection under insertions is a solved shape: keep a max-heap of
> the lower half and a min-heap of the upper half, keep their sizes within one of each other,
> and the median is read off the two tops. That handles insertion.
> What's new here is that every step also *removes* a specific element — the one falling off
> the left end — and that element is usually somewhere in the middle of a heap, not at a top.
> `heapq` has no delete-by-value, and even if I found the entry, removing from the interior of
> a binary heap isn't something the standard library exposes.
> So my brute force is: sort each window, read the middle. That's O(n·k log k), and with
> `n = 10^5` and `k = 5×10^4` that's far too slow.
> The interesting question is how to make the deletion cheap, and I think the answer is that I
> don't have to do it on time — I only ever *read* the two tops, so a stale element only
> matters once it reaches a top. Let me build that up."

---

# 3. Clarifying Questions

- For even `k`, is the median the average of the two middle values, or one of them by
  convention? (Here it is the average — and it means the output type is float, not int.)
- What precision is required, and should I return floats or exact rationals? (`10^-5`, so
  floats.)
- Can `k` equal 1, or equal `n`? Both are legal here and both are worth a test.
- Can the array contain duplicates? (Yes — and I ask specifically because it decides whether
  I can identify a stored element by its value alone.)
- Am I allowed third-party libraries such as `sortedcontainers`? If yes there is a much
  shorter solution; if no — which is the interesting case — I will build the deletion
  machinery myself.
- Should the output be a new list, or streamed / emitted as I go?

**Which constraints decide the algorithm:** `n` up to `10^5` with `k` up to `n` makes any
per-window O(k) work — sorting, copying, linear insertion — up to `5 × 10^9` operations, which
rules the brute force out immediately. That points at O(log k) or O(log n) per step, i.e. a
structure that supports ordered insert, ordered delete, and a middle lookup. The full 32-bit
value range rules out counting/bucketing by value. The `10^-5` tolerance means no exact
arithmetic is needed. And "duplicates allowed" is the constraint that shapes the deletion
bookkeeping — a set of dead values would be enough only if all values were distinct.

---

# 4. What Should I Notice?

### "Median" — a middle order statistic

Sorting the window gives it in O(k log k); a heap gives you an extreme in O(1) but never a
middle. The classic bridge between those two facts is to **split the collection in half and
keep each half in its own heap**: a max-heap for the lower half, whose top is the largest of
the small values, and a min-heap for the upper half, whose top is the smallest of the large
values. Those two tops sit exactly on either side of the median, so if the two halves are
kept balanced in size the median is O(1) to read. That is the standard median structure
(problem 56), and recognising that this problem contains it is step one.

### "A sliding window of size `k`" — an insert *and* a delete every step

A fixed-size window means the transition between consecutive answers is small: one element in,
one element out. If only insertions happened, problem 56's structure would be enough as-is.
The delete is what makes this Hard, and it is worth naming precisely why: `heapq` supports
`push` and `pop-the-top`. It has no `delete(value)`, no `decrease-key`, no handle into the
interior. Searching a heap's list for the value is O(k), and even having found it, splicing it
out is not an operation the standard library gives you.

### The observation that unlocks everything: *you only ever read the tops*

Look at what the algorithm actually consumes from the heaps. Not their contents. Not their
order. Just `small[0]` and `large[0]`, once per step, plus their sizes. An element buried in
the middle of a heap has **no observable effect** on any answer until the moment it surfaces
as a top.

So a deleted element does not have to leave immediately. It only has to be gone by the time
it would be read. That is **lazy deletion**: mark it dead, leave it in place, and physically
discard it if and when it reaches a top. The cost of a delete drops from "impossible" to
O(1) (one counter increment), and the discards are paid for later, at most once per element.

### "Duplicates are allowed" → a *count* map, not a set

If all values were distinct, "dead" could be a `set` of values. With duplicates it cannot: if
the window holds three 5s and one of them leaves, a set would mark the value 5 as dead and the
next 5 to surface would be wrongly discarded. What we need is
`to_remove[value] = how many copies of this value are scheduled for discard` — a count map,
decremented each time one is actually thrown away.

### Lazy deletion breaks `len()`, so sizes need their own counter

Once ghosts are allowed to linger, `len(small)` no longer means "how many live elements are in
the lower half", and the whole two-heap structure depends on comparing exactly those live
sizes. So the algorithm needs an explicit integer — call it `balance` — updated when an element
is *scheduled* for removal, not when it is physically popped. That decoupling of "logical
size" from "physical size" is the second half of the technique, and the part people forget.

### `n` up to 10⁵, so O(log) per step

Heap push/pop are O(log size). With `n` steps and O(1) heap operations per step (amortised),
the whole thing lands at O(n log n) — comfortably inside the limit.

---

# 5. Brute-Force Approach

## Intuition

Do exactly what the problem says. For each window position, take the `k` elements, sort them,
and read the middle one (or average the two middle ones).

## Algorithm

1. Let `middle = k // 2`.
2. For each `start` from `0` to `n - k`:
3. &nbsp;&nbsp;Slice `nums[start : start + k]` and sort the copy.
4. &nbsp;&nbsp;If `k` is odd, append `window[middle]` as a float.
5. &nbsp;&nbsp;If `k` is even, append `(window[middle - 1] + window[middle]) / 2.0`.
6. Return the list of medians.

Note the two indices: for odd `k = 2t + 1`, `middle = t` is the true centre; for even
`k = 2t`, the two middles are at `t - 1` and `t`. Writing `k // 2` once and deriving both from
it avoids the classic off-by-one of using `(k - 1) // 2` in the even branch.

## Python Code

```python
from typing import List


class Solution:
    def medianSlidingWindow(self, nums: List[int], k: int) -> List[float]:
        medians = []
        middle = k // 2

        for start in range(len(nums) - k + 1):
            window = sorted(nums[start:start + k])
            if k % 2 == 1:
                medians.append(float(window[middle]))
            else:
                medians.append((window[middle - 1] + window[middle]) / 2.0)

        return medians
```

## Time Complexity

There are `n - k + 1` windows. Each one costs `Θ(k)` to slice and `O(k log k)` to sort, so the
total is **O((n - k) · k log k)**. The `(n-k)·k` factor peaks at `k = n/2`, giving roughly
`n²/4` element-touches *before* the log factor. At `n = 10^5, k = 5×10^4` that is about
`2.5 × 10^9 × 16 ≈ 4 × 10^{10}` operations — completely out of reach.

Even the smarter brute force — keep one sorted list and use `bisect` to delete the outgoing
value and insert the incoming one — is `O(n · k)`, because `list.insert` and `list.pop` shift
`Θ(k)` bytes even though the *search* is O(log k). It is dramatically faster in practice (the
shifting is a `memmove`), but it is the same complexity class.

## Space Complexity

**O(k)** auxiliary for the sorted copy of one window, rebuilt each iteration. The output list
is `n - k + 1` floats, which is output, not auxiliary.

## Why This Approach Is Too Slow / Not Ideal

The waste is exact and easy to name: **consecutive windows share `k - 1` of their `k` elements,
already in sorted order, and we throw that order away and rebuild it from scratch.** Sorting
window `s + 1` re-establishes an ordering that differs from window `s`'s ordering by exactly
one removal and one insertion. Every element of `nums` participates in `k` different sorts.
We are recomputing an almost-identical answer `n` times instead of repairing it `n` times.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Sorting. Specifically, re-deriving an order that we already had. If I know the sorted window
`W_s` and I know that `nums[s]` leaves and `nums[s+k]` enters, then `W_{s+1}` is completely
determined — it is `W_s` with one element deleted and one inserted, both at positions I could
find by binary search in O(log k). Yet the brute force spends `O(k log k)` rediscovering it.

There is a second, subtler repetition: we compute the **entire** sorted order when all we ever
consume is **one or two values from the middle**. We are producing `k` pieces of information
per step to answer a question that needs 2.

## What information do I wish I had?

> "I wish I had a container over the current window that supports three operations in
> `O(log k)`: insert a value, delete one copy of a given value, and read the element sitting at
> the middle rank."

That is a precise specification, and it is worth writing down in an interview because it makes
the next step a search over known data structures rather than a flash of inspiration.

Which structures satisfy it?

- A **balanced BST with subtree sizes** (an order-statistic tree) does all three in O(log k).
  Python's standard library has no such thing, and implementing one under interview time
  pressure is a bad trade.
- **`sortedcontainers.SortedList`** does all three (insert, remove, index) in O(log k)-ish, but
  it is third-party. Fine on LeetCode, not something to lean on in an interview without
  asking.
- **Two heaps** give the *median* read in O(1) and the insert in O(log k) — but they fail the
  middle requirement, delete-by-value.

So the two-heap structure gets two of the three operations for free using nothing but
`heapq`, and the entire remaining problem is: **how do I delete an arbitrary element from a
binary heap?**

## What data structure or technique provides that?

Here is the reframing that solves it. Do not ask "how do I delete from a heap?". Ask **"when
does a deleted element actually matter?"**

Trace what the algorithm reads from the heaps on each step:

- `-small[0]` — the top of the lower half;
- `large[0]` — the top of the upper half;
- the number of *live* elements on each side, to know whether the halves are balanced.

Nothing else. A stale element sitting at depth 3 of the max-heap influences no output. It only
becomes visible when everything above it has been popped and it reaches the top. Therefore:

**Lazy deletion.** When an element leaves the window, record `to_remove[value] += 1` and leave
the entry where it is. Whenever we are about to look at a top, first discard tops that are
scheduled for removal, decrementing `to_remove` as we go. Each entry is pushed once and popped
at most once, so the total discarding work across the whole run is O(n log n) — amortised
O(log n) per step — instead of an impossible per-step interior deletion.

Three things must then be handled, and they are exactly the three places this solution goes
wrong:

1. **Duplicates make "delete value v" ambiguous.** Hence `to_remove` is a *count* map, and each
   physical discard decrements one unit of the count rather than erasing an entry.
2. **`len(small)` and `len(large)` now lie**, because they count ghosts. But the balancing
   logic depends on the *live* sizes. So maintain an integer `balance = live(small) −
   live(large)`, adjusted at the moment an element is scheduled for removal (which is when we
   know which half it logically belonged to), not at the moment it is physically popped.
3. **Which half did the departing element belong to?** We cannot search the heaps. But we do
   not need to: compare it against the current top of `small`. If `out_value <= -small[0]` it
   lies in the lower half; otherwise in the upper half. That test is correct, and section 12
   proves it.

## What complexity does that remove?

Per step, the brute force does `Θ(k log k)`. The two-heap version does: one push (O(log)),
at most one rebalancing move (one pop + one push), and some number of lazy discards — but the
total number of discards over the entire run is bounded by the total number of pushes, which
is at most `2n`. So each step costs O(log) amortised.

**O(n·k log k) → O(n log n)**, with space going from a rebuilt-every-step O(k) to O(n) in the
worst case (see section 10 — this one is a genuine cost of laziness, not a win).

---

# 7. Optimal Approach

## Core Idea

Keep two heaps that partition the window at its middle:

- `small` — a **max-heap** of the lower half, implemented as a `heapq` min-heap of negated
  values, so `-small[0]` is the largest value in the lower half;
- `large` — a **min-heap** of the upper half, so `large[0]` is the smallest value in the upper
  half.

Keep the *live* sizes balanced so that `small` holds `⌈w/2⌉` of the window's `w` elements and
`large` holds `⌊w/2⌋`. Then for odd `k` the median is `-small[0]`, and for even `k` it is the
average of `-small[0]` and `large[0]`.

Deletions are lazy: an element that leaves the window is counted in `to_remove` and charged
against `balance` immediately, but physically discarded only when it surfaces as a top.

## Why This Works

Correctness rests on the fact that the outputs depend only on the two tops and on the live
sizes, both of which the algorithm maintains exactly. Ghost entries are invisible: they sit
below a live top, they are never counted in `balance`, and they are removed before they can be
read. The bookkeeping is designed so that at the moment any top is read, it is guaranteed
live.

## Invariant

Three invariants hold at the end of every iteration. They are stated here as the algorithm's
contract; section 12 argues each one, and the verification script asserts all three at every
single step of every test.

**(I1) Ordering.** Every value stored in `small` (ghosts included) is `<=` every value stored
in `large`. Pushes respect it by construction, and the only element ever moved between heaps
is a top, which lands on the correct side of the boundary.

**(I2) Accounting.** `to_remove` is always a sub-multiset of what is physically stored, and
`stored − to_remove` is *exactly* the multiset of the current window. Every scheduled ghost has
a real stored copy waiting for it, and no live window element has been discarded.

**(I3) Balance and tops.** `balance = live(small) − live(large)`, it always ends a step in
`{0, 1}` — equal to `w mod 2` for a window of width `w` — and **both tops are live**.
Combined with (I1) and (I2) that pins the tops down exactly: `-small[0]` is the `⌈w/2⌉`-th
smallest value of the window, and `large[0]` is the next one after it.

(I3) is what makes the median read valid, and (I1)+(I2) are what make (I3) maintainable.

---

# 8. Step-by-Step Optimal Algorithm

Initialise `small = []`, `large = []`, `to_remove` as a `Counter`, `balance = 0`.

For each index `right` with `value = nums[right]`:

1. **Insert.** If `small` is non-empty and `value <= -small[0]`, push `-value` onto `small` and
   do `balance += 1`. Otherwise push `value` onto `large` and do `balance -= 1`.
   (When `small` is empty everything goes to `large` and the rebalance in step 4 fixes it.)
2. **Schedule the removal**, but only from `right >= k` — that is the first step at which an
   element actually falls off the left end. Let `out_value = nums[right - k]`.
   Do `to_remove[out_value] += 1`, then decide which half it was counted in:
   if `out_value <= -small[0]` it was in the lower half, so `balance -= 1`; otherwise it was in
   the upper half, so `balance += 1`.
3. **Prune the tops.** While `small`'s top has a pending removal, pop it and decrement its
   `to_remove` count; then do the same for `large`. **`small` must be pruned before `large`** —
   section 12 and section 16 explain why, with a three-element counterexample.
4. **Rebalance.** If `balance > 1`, move `small`'s top to `large` and do `balance -= 2`.
   If `balance < 0`, move `large`'s top to `small` and do `balance += 2`. At most one move is
   ever needed, because `balance` entered the step in `{0, 1}` and changed by at most 1 in
   step 1 and at most 1 in step 2. The move happens *after* step 3 so that what moves is a
   live element and not a ghost.
5. **Prune the tops again.** The move exposed a new top on the heap it came from, and that top
   may itself be a ghost.
6. **Emit**, but only from `right >= k - 1` — the first step at which the window is full.
   For odd `k`, append `-small[0]`. For even `k`, append `(-small[0] + large[0]) / 2.0`.

Note again that steps 2 and 6 have guards one apart: schedule at `right >= k`, emit at
`right >= k - 1`.

---

# 9. Optimal Python Solution

```python
import heapq
from collections import Counter
from typing import List


class Solution:
    def medianSlidingWindow(self, nums: List[int], k: int) -> List[float]:
        # small: max-heap holding the window's lower half, stored negated.
        # large: min-heap holding the window's upper half.
        small: List[int] = []
        large: List[int] = []
        to_remove = Counter()   # value -> copies that left the window but are still stored
        balance = 0             # live size of small minus live size of large

        def prune_tops() -> None:
            # A heap only exposes its top, so only a top can be thrown away.
            # small is pruned first on purpose: the removal test below breaks ties
            # towards small, so a tied value must give up its copy from small.
            while small and to_remove[-small[0]] > 0:
                to_remove[-small[0]] -= 1
                heapq.heappop(small)
            while large and to_remove[large[0]] > 0:
                to_remove[large[0]] -= 1
                heapq.heappop(large)

        medians: List[float] = []

        for right, value in enumerate(nums):
            if small and value <= -small[0]:
                heapq.heappush(small, -value)
                balance += 1
            else:
                heapq.heappush(large, value)
                balance -= 1

            if right >= k:
                out_value = nums[right - k]
                to_remove[out_value] += 1
                if small and out_value <= -small[0]:
                    balance -= 1        # it was counted in the lower half
                else:
                    balance += 1        # it was counted in the upper half

            prune_tops()

            # At most one live element has to change sides. Both tops are clean
            # now, so whatever moves is a real window member, not a ghost.
            if balance > 1:
                heapq.heappush(large, -heapq.heappop(small))
                balance -= 2
            elif balance < 0:
                heapq.heappush(small, -heapq.heappop(large))
                balance += 2

            prune_tops()   # a move can uncover a ghost that was hiding under a top

            if right >= k - 1:
                if k % 2 == 1:
                    medians.append(float(-small[0]))
                else:
                    medians.append((-small[0] + large[0]) / 2.0)

        return medians
```

A small implementation note: `to_remove` is a `Counter` rather than a `defaultdict(int)`
deliberately. `Counter.__missing__` returns `0` **without inserting the key**, so the
`to_remove[-small[0]] > 0` probe in the hot loop never mutates the map. A `defaultdict` would
insert a zero entry on every probe of a clean top.

---

# 10. Optimal Complexity

## Time Complexity

**O(n log n).** Count the heap operations rather than the loop iterations:

- **Pushes.** Each index contributes exactly one push in the insert step: `n` total. Each step
  performs at most one rebalancing move, which is one pop plus one push: at most `n` more.
  So the total number of pushes over the whole run is at most `2n`.
- **Pops.** Every pop — whether it is a prune or the pop half of a move — removes an entry that
  was previously pushed, and no entry is ever pushed back after being pruned. So the total
  number of pops is bounded by the total number of pushes, `2n`.
- **Cost per operation.** A heap holds at most `2n` entries, so each push or pop is
  `O(log n)`.

Total: `O(n log n)`. Per step this is `O(log n)` **amortised**, not worst case: a single step
can prune many ghosts at once (imagine a long run of stale entries surfacing together), but
those pops are paid for by the pushes that created them, and each entry is popped at most once
across the entire run. That is the standard accounting argument for lazy deletion, and it is
worth stating explicitly rather than waving at "amortised".

The `Counter` operations are O(1) expected, and each step performs a constant number of them
plus one per prune, so they do not change the bound.

## Space Complexity

**O(n) in the worst case** — and this is a real cost of lazy deletion, not a loose bound. Be
honest about it in an interview rather than claiming O(k).

A ghost sitting deep inside a heap is only discarded when everything above it has been popped.
If the departing element is always far from the median boundary, its ghost never surfaces.
The clean example is a **strictly increasing array with a small `k`**: the element leaving the
window is always the smallest live value, so it sits at the *bottom* of the max-heap, and the
max-heap's top is never it. I measured this: on `nums = list(range(2000))` with `k = 3`, the
two heaps together end up holding all **2000** entries, while the window itself holds 3. On
`list(range(2000, 0, -1))` with the same `k`, the peak is **3** — ghosts surface immediately
because the departing element is always the largest.

So: `O(k)` on friendly inputs, `Θ(n)` on adversarial ones. If a bounded footprint is required,
see the compaction trick in section 20; a `SortedList` (section 21) gives a true `O(k)`.

---

# 11. Why Is This Optimal?

This is the standard interview-optimal solution for the stated constraints, and it is worth
being precise about what "optimal" does and does not mean here.

**What is defensible.** Every element must be read, so `Ω(n)` is a floor. Beyond that, each
step must locate a *middle* order statistic of a changing multiset, and under a
comparison-based model no known technique does insert + delete + select-the-middle in `o(log
k)` amortised. So `O(n log k)`-ish is the practical target, and this solution reaches
`O(n log n)`.

**What I would not claim.** I would not assert a proved `Ω(n log k)` lower bound — the standard
sorting lower bound does not transfer cleanly, because the output is `n − k + 1` medians rather
than a full sorted order. The honest phrasing is "this is the standard optimal approach; I know
of nothing asymptotically better, and I can prove `Ω(n)`."

**The tradeoff this particular version makes.** Lazy deletion buys O(1) scheduling of a delete
at the price of worst-case `Θ(n)` memory and a `log n` rather than `log k` factor. An
order-statistic tree or `SortedList` gives `O(n log k)` time and `O(k)` space — strictly
better on paper — at the price of either a third-party import or a hundred lines of balanced
tree. For an interview, the two-heap version is the right answer because it is buildable from
`heapq` alone and its correctness is explainable in a couple of minutes.

---

# 12. Correctness Reasoning

Everything reduces to the three invariants of section 7. Take them in order.

**(I1) Ordering is preserved by every operation.**
The insert sends `value` to `small` when `value <= -small[0] = max(small)`, which cannot raise
`max(small)` above `min(large)`; otherwise it sends it to `large`, where `value > max(small)`
keeps `min(large) > max(small)`. The only other structural change is a rebalancing move, which
takes a top and pushes it onto the other heap: moving `max(small)` into `large` makes it the
new `min(large)`, still `>=` the new `max(small)`; symmetrically for the other direction. So
`max(small) <= min(large)` always.

**(I2) Accounting.** Every scheduled ghost is backed by a stored copy, and each physical
discard consumes exactly one scheduled ghost of the same value. Since a step schedules exactly
the element that leaves the window and inserts exactly the element that enters it,
`stored − to_remove` tracks the window exactly.

The load-bearing part of (I2) is the **side-charging lemma**:

> If `out_value <= max(small)` then a copy of `out_value` is stored in `small`; if
> `out_value > max(small)` then a copy is stored in `large`.

*Proof.* `out_value` is in the window, so by (I2) it is stored in one heap or the other.
Suppose `out_value <= max(small)` but `out_value` is only in `large`. Then
`out_value >= min(large) >= max(small) >= out_value` by (I1), so all four are equal; in
particular `max(small) = out_value`, so `small` does hold a copy of `out_value` — contradiction.
Conversely if `out_value > max(small)` then every element of `small` is `< out_value`, so no
copy is there, and it must be in `large`. ∎

That lemma is exactly what licenses step 2 of the algorithm to decide the side by a single
comparison against `-small[0]`, without searching.

**(I3) Balance.** `balance` is adjusted by `+1/-1` on insert (matching the side chosen) and by
`-1/+1` on a scheduled removal (matching the side charged by the lemma), so it tracks the live
sizes exactly. It enters a step in `{0, 1}` and changes by at most 2 in total, so it lands in
`{-2, …, 3}`; a single `±2` move brings any of those back into `{0, 1}`, which is why one
conditional move suffices and no loop is needed. Since the live sizes sum to the window width
`w`, `balance` and `w` have the same parity, forcing `balance = w mod 2` — so for odd `k` the
lower half holds the extra element and `-small[0]` is the median, and for even `k` the halves
are equal and the two tops straddle it.

**Why the tops are live when read.** Step 3 prunes any ghost tops; step 4 removes only a live
top (because step 3 already cleaned it) and pushes a live element onto the other heap; step 5
cleans whatever the move uncovered. Nothing between step 5 and the emit in step 6 touches a
heap. So both tops are live at the moment they are read.

**Why `small` must be pruned before `large`.** This is the one asymmetry in the algorithm, and
it comes directly from the tie-break in step 2. That test, `out_value <= -small[0]`, charges a
*tied* value (one that equals both `max(small)` and `min(large)`) to the **lower** half. So the
physical copy that gets discarded must also come from `small`. Pruning `large` first can
consume that ghost from the wrong heap: `large` then loses a live element that `balance` still
believes it has, and the two halves silently desynchronise.

The smallest counterexample is `nums = [0, 0, 1]`, `k = 2`. After the second step both heaps
hold a `0`. At the third step, `1` is pushed onto `large`, and the departing `0` is charged to
`small` (`0 <= 0`). If `large` is pruned first, the `0` is popped out of `large` instead;
`balance` is then `-2` while `large` holds only the live `1`, the rebalance moves that `1` into
`small`, `large` becomes **empty**, and reading `large[0]` raises `IndexError` on a window whose
correct median is `0.5`. Pruning `small` first consumes the ghost from the heap it was charged
to, and the step completes correctly.

The rule generalises cleanly: **prune first the heap that your removal test breaks ties
towards.** The mirror-image implementation — testing `out_value >= large[0]` to charge ties to
the upper half, and pruning `large` first — is equally correct; I verified both exhaustively.
What is *not* correct is mixing the two.

**Verification actually performed.** The optimal solution was differentially tested against the
sort-every-window brute force on: both official examples; the section 13 edge cases; every
array over `{0,1}` up to length 10 for every `k` (18 434 array/`k` pairs); every array over
`{0,1,2}` up to length 7 for every `k` (21 324 pairs); and 10 000 further random arrays,
biased towards duplicates, sorted and reverse-sorted shapes, and the 32-bit extremes. On the
ternary sweep the mirror-image tie-break was checked to agree as well, and the deliberately
mismatched version (ties charged to `small`, `large` pruned first) was confirmed to fail on
`[0,0,1], k = 2`. In addition, an instrumented replay of the same algorithm asserted (I1),
(I2), (I3), the liveness of both tops, and the exact order-statistic identity of each top
**at every step of every one of those cases**.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `k == 1` | `[5,-2,7], k = 1` → `[5,-2,7]` | Even/odd branch reading `large[0]` when `large` is empty | `k` is odd, so only `-small[0]` is read; the rebalance keeps the single element in `small` |
| `k == n` | `[4,1,3,2], k = 4` → `[2.5]` | Loop emitting zero windows, or an off-by-one in the emit guard | The emit guard `right >= k - 1` fires exactly once, on the last index |
| Even `k` | `[1,2,3,4], k = 2` → `[1.5,2.5,3.5]` | Returning ints, or averaging with `//` | `balance == 0` for even `k`, so both tops exist and are averaged with true division |
| Departing value tied with both tops | `[0,0,1], k = 2` → `[0.0,0.5]` | Pruning `large` before `small`: the ghost is taken from the wrong heap, `large` empties, `IndexError` | Ties are charged to `small` and `small` is pruned first, so the ghost leaves the heap it was charged to |
| All values identical | `[7]*8, k = 3` → `[7.0]*6` | Every removal ties with both tops; a `set`-based `to_remove` erases all copies at once | `to_remove` counts copies, so exactly one copy is discarded per departure |
| Sorted input, small `k` | `list(range(12)), k = 4` | Ghosts never surface, so heaps grow to `Θ(n)`; a solution that asserts `len(small)+len(large) <= k` breaks | Sizes are tracked by `balance`, never by `len()`, so buried ghosts are harmless (at a memory cost) |
| 32-bit extremes | `[2147483647, -2147483648], k = 2` → `[-0.5]` | `a + b` overflowing a 32-bit int in Java/C++ | Python ints are arbitrary precision; the note to make out loud is that a fixed-width language needs `long` or `a/2.0 + b/2.0` |
| Duplicates spanning both halves | `[1,1,1,1,2,2,2,2], k = 4` → `[1,1,1.5,2,2]` | Deciding the departing element's half by searching, or by a stale comparison | The side-charging lemma resolves it with one comparison against `-small[0]` |

---

# 14. Dry Run the Optimal Solution

`nums = [1, 3, -1, -3, 5, 3, 6, 7]`, `k = 3` (odd, so the median is `-small[0]`).

Heaps are shown as their logical contents — `small` largest-first, `large` smallest-first —
**including ghosts**. The `ghosts` column is `to_remove` with zero entries omitted.

| right | in | out | small (max-heap) | large (min-heap) | ghosts | balance | median |
| ----: | -: | --: | ---------------- | ---------------- | ------ | ------: | -----: |
| 0 | 1 | — | `[1]` | `[]` | `{}` | 1 | — (moved L→S) |
| 1 | 3 | — | `[1]` | `[3]` | `{}` | 0 | — |
| 2 | −1 | — | `[1, −1]` | `[3]` | `{}` | 1 | **1.0** |
| 3 | −3 | 1 | `[−1, −3]` | `[3]` | `{}` | 1 | **−1.0** |
| 4 | 5 | 3 | `[−1, −3]` | `[5]` | `{}` | 1 | **−1.0** |
| 5 | 3 | −1 | `[3, −3]` | `[5]` | `{}` | 1 | **3.0** (moved L→S) |
| 6 | 6 | −3 | `[5, 3, −3]` | `[6]` | `{−3: 1}` | 1 | **5.0** (moved L→S) |
| 7 | 7 | 5 | `[6, 3, −3]` | `[7]` | `{−3: 1}` | 1 | **6.0** (moved L→S) |

Output: `[1.0, -1.0, -1.0, 3.0, 5.0, 6.0]` — matching the expected answer.

Two rows are worth pausing on.

- **Row 5.** The departing `−1` was the top of `small`, so the prune discarded it immediately
  and `to_remove` went straight back to empty. That is the easy case.
- **Rows 6 and 7.** The departing `−3` was *not* a top — it sat at the bottom of the max-heap
  under `3` and `5`. So it stayed, as a ghost, for the rest of the run. At row 6 `small`
  physically holds three entries while the lower half logically holds two (`5` and `3`), and
  `balance` correctly says 1 rather than 2. This is lazy deletion doing its job: the ghost is
  never read, never counted, and never pays for itself.

---

# 15. How I Would Explain This While Coding

> "I'm keeping the window split in two: a max-heap for the lower half and a min-heap for the
> upper half, sizes kept within one of each other, so the median is just the tops. Insertion
> into that structure is the easy part — compare against the top of the lower half and push to
> whichever side keeps the ordering.
> The hard part is the removal, because the element leaving the window is usually buried in the
> middle of a heap and `heapq` can't delete from the middle. So I'm not going to delete it on
> time. The only things I ever read out of these heaps are the two tops, so a stale entry is
> invisible until it surfaces — I'll mark it in a `to_remove` counter and physically drop it
> when it reaches a top.
> Because ghosts are now sitting in the heaps, `len(small)` doesn't mean 'size of the lower
> half' any more. So I keep a separate `balance` counter for the live sizes, and I update it at
> the moment I *schedule* the removal, not when I pop. To know which side the departing element
> was counted in, I compare it against the top of the lower half — if it's less than or equal,
> it was down there.
> `to_remove` counts copies rather than storing a set of values, because duplicates are allowed
> and 'the value 3 is dead' would kill all the 3s at once.
> Then the order matters: I prune the tops first, then do at most one rebalancing move, then
> prune again because the move can uncover a ghost. And I prune the lower half before the
> upper half, because my removal test breaks ties toward the lower half — if I pruned the other
> way, a value sitting on top of both heaps would get discarded from the wrong one and the
> sizes would drift.
> Amortised that's O(log n) per step, since every entry is pushed once and popped at most once."

---

# 16. How I Should Code It in an Interview

1. Write the two heaps and say the negation convention out loud once (`small` stores negated
   values, so `-small[0]` is the lower half's maximum). Then use `-small[0]` consistently —
   mixing `small[0]` and `-small[0]` is the single easiest way to lose ten minutes here.
2. Write `prune_tops` as a named helper **before** the main loop, so you can call it twice
   without duplicating four lines. Put the "small first" comment in it as you write it.
3. Write the loop in the fixed order: insert → schedule → prune → rebalance → prune → emit.
   Say each phase's name as you type it.
4. Only then handle the guards: schedule from `right >= k`, emit from `right >= k - 1`.

The order-of-operations traps that actually bite, in the order people hit them:

> **Prune before you move, not after.** If you rebalance first, the element you move across
> may be a ghost. `balance` then records a live element changing sides when nothing live
> moved, and the two halves desynchronise. Symptom: wrong medians a few steps later, or an
> `IndexError` on an empty heap.

> **Prune again after the move.** The move pops a top, and whatever was underneath it may be a
> ghost. Skipping the second prune means you can read a stale value as the median.

> **Prune `small` before `large`.** Your removal test (`out_value <= -small[0]`) charges ties to
> `small`, so ties must be physically discarded from `small`. `nums = [0,0,1], k = 2` is the
> three-element input that exposes the wrong order — it raises `IndexError` on a window whose
> answer is `0.5`. If you prefer to write the test the other way round (`out_value >=
> large[0]` charging to `large`), then prune `large` first. Just keep the two consistent.

> **Update `balance` when you schedule, not when you pop.** Popping a ghost changes nothing
> logical — that element stopped being live at scheduling time. Decrementing on the pop
> double-counts the removal.

> **`to_remove` must count, not merely mark.** With duplicates, a `set` of dead values discards
> every copy of that value the moment any one of them leaves. `[7,7,7,7]` breaks it instantly.

> **Guards one apart:** schedule from `right >= k`, emit from `right >= k - 1`. Using the same
> bound for both either skips the first window or removes an element before anything has left.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1,3,-1,-3,5,3,6,7], k = 3
Expected: [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]
The official example, and it exercises a departing element that is NOT at a top (-3 stays as
a ghost for the last three windows). Catches any attempt to assume removals are always at a
top, and catches sizes tracked by len() instead of by balance.
```

```text
nums = [0,0,1], k = 2
Expected: [0.0, 0.5]
Three elements, and the killer. The departing 0 sits on top of BOTH heaps. Pruning large
before small discards the ghost from the wrong heap; large empties and large[0] raises
IndexError. This is the test that distinguishes a working lazy deletion from a lucky one.
```

```text
nums = [7,7,7,7,7,7,7,7], k = 4
Expected: [7.0, 7.0, 7.0, 7.0, 7.0]
Every value identical, so every removal ties with both tops and every step exercises the
tie-break. Catches a set-based to_remove (which would erase all copies of 7 at once) and any
side-decision that uses strict rather than non-strict comparison inconsistently.
```

```text
nums = [0,1,2,3,4,5,6,7,8,9,10,11], k = 4
Expected: [1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5, 9.5]
Strictly increasing with even k. The departing element is always the smallest live value, so
its ghost is buried and never surfaces: the heaps grow to Theta(n). Catches any assertion or
assumption that len(small)+len(large) stays near k, and confirms even-k averaging.
```

```text
nums = [2147483647, -2147483648], k = 2
Expected: [-0.5]
Both 32-bit extremes in one window. In Python this only checks the averaging; the point of
running it is that in Java or C++ (window[mid-1] + window[mid]) overflows int and returns
roughly +1073741823.5. Say this out loud even in a Python interview.
```

```text
nums = [5,-2,7], k = 1   and   nums = [4,1,3,2], k = 4
Expected: [5.0,-2.0,7.0]   and   [2.5]
The two degenerate window sizes. k = 1 catches reading large[0] on an empty upper half;
k = n catches an emit guard that never fires or fires n times.
```

---

# 18. Common Interview Mistakes

- **Trying to physically delete from the heap.** `small.remove(-value)` followed by
  `heapq.heapify(small)` is O(k) per step — same complexity as the brute force, plus it looks
  like it should be fast. Worse, `list.remove` on the raw heap list without re-heapifying
  corrupts the heap invariant silently.
- **Using a `set` for the dead values instead of a count map.** Works on every example with
  distinct values and fails the moment the window holds two equal elements — which, on random
  data, is most windows.
- **Adjusting the sizes when you pop rather than when you schedule.** The pop is a physical
  event with no logical meaning; the schedule is the logical event. Getting this backwards
  double-counts removals and drifts `balance` by 1 per ghost.
- **Trusting `len(small)` and `len(large)`.** They count ghosts. Every size comparison must go
  through `balance`.
- **Pruning only the heap you are about to read.** Both tops feed the even-`k` median and both
  feed the next step's side decision, so both need cleaning.
- **Pruning in the wrong order relative to your tie-break** — see section 16. This is the bug
  that survives casual testing and dies on `[0,0,1], k = 2`.
- **Forgetting the second prune after the rebalancing move.**
- **Off-by-one in the odd/even median indices.** For `k = 2t` the middles are at `t-1` and `t`;
  for `k = 2t+1` the middle is at `t`. In the heap version this shows up as putting the extra
  element in `large` instead of `small` and then reading the wrong top.
- **Integer division for the even case** (`(a + b) // 2`), which silently floors `2.5` to `2`.
- **Claiming O(k) space.** Ghosts can accumulate to `Θ(n)`; say so rather than being corrected.
- **Reaching for `sortedcontainers` without asking.** It is a fine answer on LeetCode, but if
  the interviewer wanted the heap machinery you have skipped the entire question. Ask, then
  offer the heap solution as the "no third-party libraries" version.

---

# 19. Pattern Recognition

## Main Pattern

**Two heaps split at the median, plus lazy deletion with an explicit live-size counter.**

## What clues should make me think of it?

- The query is for a **middle order statistic** (median, or "the `m`-th smallest") of a
  collection that changes by small increments. Two heaps split at the desired rank is the
  standard structure; for a general `m`-th smallest you simply size the lower heap to `m`.
- The collection changes by **insert plus delete of a specific element**, and the deletes are
  not at an extreme. That combination is the signature of lazy deletion: mark, keep, discard
  on surfacing.
- Only a **bounded amount of state is ever read** from the structure (here: two tops). Lazy
  deletion is only sound when stale entries are invisible until they surface — that condition
  must be checked, not assumed.
- The language's heap library has **no delete-by-value and no decrease-key** — true for
  Python's `heapq`, Java's `PriorityQueue` (its `remove(Object)` is O(n)) and C++'s
  `priority_queue`.

## When should I NOT use this pattern?

- When you need to read **more than the extremes** — arbitrary rank queries, iteration in
  order, range counts. Ghosts corrupt any such read, because they are only cleaned at the
  tops. Use an order-statistic tree or a Fenwick tree over compressed values instead.
- When **memory is tight**, since ghosts can grow to `Θ(n)`.
- When the deletions really are always at an extreme — then a plain heap suffices and the
  bookkeeping is pure overhead.
- When the values are from a **small fixed range**: a counting array plus a Fenwick tree gives
  exact `O(log V)` rank queries with no laziness at all.

## Related pattern

The direct ancestor is **Find Median from Data Stream** (problem 56) — the same two heaps with
insertions only. Reading them side by side is the cleanest way to see what deletion costs.
**Sliding Window Maximum** (problem 38) is the same *shape* of problem (a fixed window, a
per-window extremum) but is solved with a monotonic deque instead, precisely because a maximum
— unlike a median — lets you discard dominated elements outright rather than keep them as
ghosts. Lazy deletion itself recurs far beyond this problem: it is the standard trick for
Dijkstra with `heapq` (push a new distance, ignore stale pops) and for any "priority queue with
cancellation" design.

---

# 20. Interview Follow-Ups

**"Return the `m`-th smallest of each window instead of the median."**
Same structure, different split point: keep `live(small) == m` instead of `⌈k/2⌉`, and the
answer is `-small[0]`. The rebalance target changes from `balance ∈ {0,1}` to
`live(small) == min(m, w)`; nothing else moves.

**"Bound the memory to O(k)."**
Compact periodically. Track the total stored entries; when it exceeds, say, `4k`, rebuild both
heaps from the actual window `nums[right-k+1 : right+1]` — sort it, split it at the middle,
clear `to_remove`, reset `balance`. That costs `O(k log k)`, and since each step adds at most
one net entry it cannot happen more often than once every `2k` steps, so it adds `O(log k)`
amortised per step while capping space at `O(k)`. Total stays `O(n log k)`.

**"What if `k` changes over time?"**
The two heaps handle it: growing `k` means skipping a scheduled removal for a step; shrinking
means scheduling two. The rebalance target becomes `⌈w/2⌉` for the current width `w`, which the
`balance ∈ {0,1}` rule already expresses.

**"Why not use `heapq` with a decrease-key or an index map?"**
`heapq` exposes no handles — an element's position changes on every sift and you would have to
maintain a value→position map inside a custom heap implementation. That is a real solution
(it is how you would implement a proper indexed priority queue), and it gives worst-case
`O(log k)` deletion with `O(k)` space, but it is roughly 80 lines instead of 30.

**"Emit the medians as a stream instead of a list."**
The algorithm is already online: it looks only at `nums[right]` and `nums[right - k]`, so a
`k`-element ring buffer of history is enough and each median can be yielded as it is computed.

**"How would you test this?"**
Differential testing against the sort-each-window brute force, with the random generator biased
towards duplicates (a two-symbol alphabet) and towards sorted inputs — those are the two
regimes that break the lazy bookkeeping and the memory assumption respectively. Then an
exhaustive sweep of all short arrays over a tiny alphabet for every `k`, which is small enough
to run in seconds and catches everything.

---

# 21. Alternative Optimal Approach

**One sorted list, maintained with `bisect`.**

Keep the window as a single sorted Python list. Deleting the outgoing value is a binary search
plus a `pop`; inserting the incoming value is `bisect.insort`. The median is a direct index.

```python
import bisect
from typing import List


class Solution:
    def medianSlidingWindow(self, nums: List[int], k: int) -> List[float]:
        window = sorted(nums[:k])
        middle = k // 2
        medians: List[float] = []

        for right in range(k, len(nums) + 1):
            if k % 2 == 1:
                medians.append(float(window[middle]))
            else:
                medians.append((window[middle - 1] + window[middle]) / 2.0)

            if right == len(nums):
                break

            # Delete the element that leaves, insert the one that enters.
            window.pop(bisect.bisect_left(window, nums[right - k]))
            bisect.insort(window, nums[right])

        return medians
```

- Time: **O(n · k)** in theory — the searches are `O(log k)` but each `pop`/`insort` shifts up
  to `k` elements. In practice that shift is a single `memmove` of contiguous memory running at
  C speed, so for `k` up to a few thousand this beats the heap solution comfortably despite
  the worse complexity. It is the pragmatic answer, and worth saying so.
- Space: **O(k)** exactly — no ghosts, ever.
- Correctness is trivial to argue, which is its real advantage: `bisect_left` finds the
  leftmost copy of the outgoing value, and with duplicates any copy is interchangeable.

If third-party libraries are permitted, `sortedcontainers.SortedList` replaces the list and
turns the `O(k)` shift into an `O(log k)` update over a list-of-lists, giving a genuine
`O(n log k)` with `O(k)` space — the best of the three on paper, in about ten lines.

Why the two-heap version is still the one to be able to write: it uses only the standard
library, it is the answer the question is designed to elicit, and the lazy-deletion technique
it teaches transfers to Dijkstra, to event simulation, and to every "priority queue with
cancellation" problem you will meet later. The `bisect` version teaches nothing beyond
`bisect`.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Two heaps split at the median + lazy deletion (`to_remove` count map) + explicit
`balance` counter for live sizes
**Brute Force:** Sort each window, read the middle
**Brute Time:** O(n·k log k) — the `k−1` shared elements are re-sorted every step
**Bottleneck:** Re-deriving an order that changes by one delete and one insert; heaps give
O(1) medians but no delete-by-value
**Key Insight:** Only the two tops are ever read, so a departed element is invisible until it
surfaces — mark it dead, discard it when it reaches a top
**Optimal Algorithm:** insert → schedule the removal and charge it to a side → prune tops →
at most one rebalancing move → prune tops again → emit
**Optimal Time:** O(n log n) amortised (≤ 2n pushes, ≤ 2n pops, each O(log n))
**Optimal Space:** O(n) worst case — buried ghosts never surface on sorted input; O(k) on
friendly input
**Invariant:** `max(small) <= min(large)`; `stored − to_remove` is exactly the window;
`balance = live(small) − live(large) ∈ {0,1}` and equals `k mod 2` once the window is full,
with both tops live when read
**Main Edge Case:** `[0,0,1], k = 2` — the departing value sits on top of both heaps
**Main Coding Trap:** Prune before *and* after the rebalancing move, and prune `small` first
because the removal test breaks ties towards `small`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files,
no notebooks. A lookup by title, by the LeetCode slug `sliding-window-median`, and by the
normalised filename found nothing to compare against.

If an implementation shows up here later, the four things to check are: (a) is `to_remove` a
**count** map rather than a set, so duplicate values survive; (b) is `balance` (or an
equivalent live-size counter) updated at *scheduling* time rather than at pop time, and is
`len()` never used as a size; (c) are the tops pruned both **before** and **after** the
rebalancing move; and (d) does the prune order match the tie-break direction of the removal
test — run `[0,0,1], k = 2` against it, which raises `IndexError` if it does not.
