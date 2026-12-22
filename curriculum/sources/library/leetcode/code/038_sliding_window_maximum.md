# Sliding Window Maximum

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/sliding-window-maximum
**Topics:** Array, Queue, Sliding Window, Heap (Priority Queue), Monotonic Queue
**Main Pattern:** Monotonic Deque (decreasing) — amortized O(1) window maximum
**CSV Position:** 38
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an integer array `nums` and a window width `k`. Imagine a frame exactly `k` cells
wide laid over the array, starting flush against the left edge. Slide it right one cell at a
time until its right edge hits the end of the array. At every stop, report the largest value
currently inside the frame. Return those maxima in order.

The mechanical details that matter:

- The window is **contiguous** and its width is **fixed at `k`**. It never grows, never
  shrinks, never skips. Every step moves it by exactly one index. This is *not* the
  "expand-right / shrink-left until a predicate holds" flavour of sliding window; it is a
  fixed-width scan, which is a much more rigid and therefore more exploitable structure.
- The number of stops is `n - k + 1`, so the output length is `n - k + 1`, not `n`. Getting
  this count wrong is the single most common shape error on this problem.
- We report the maximum **value**, not its index.
- Constraints: `1 <= len(nums) <= 10^5`, `-10^4 <= nums[i] <= 10^4`, `1 <= k <= len(nums)`.
  Note `k <= n` is guaranteed, so there is always at least one window — no empty-output case.
  Note also that values can be **negative**, so nothing may be initialised to `0`.

What actually makes this hard: consecutive windows overlap in `k - 1` of their `k` elements,
so obviously we should reuse work between them. But the aggregate we are asked for is
**maximum**, and maximum has no inverse. If the window were asking for a *sum*, the update
would be trivial: `sum += nums[entering] - nums[leaving]`. You cannot "un-max" a value out of
a running maximum. The moment the current maximum slides off the left edge, a naively
maintained running max is worthless and you have no idea what the new maximum is. Everything
interesting in this problem is about solving that one removal problem.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and immediately say the output has `n - k + 1` entries. That shows you read
   carefully and it pins down your loop bounds before you write them.
2. Confirm the fixed-width detail and that `k <= n` is guaranteed.
3. Walk the given example by hand for two or three windows so both of you agree on the shape.
4. State the brute force and its cost, then — critically — say the thing that makes this
   problem click: *max is not invertible*, so the naive incremental trick does not work, and
   that is exactly the obstacle to attack.

Something you could actually say:

> "So I've got a fixed-width window of size `k` walking left to right one step at a time, and I
> need the maximum of each position. With `nums = [1,3,-1,-3,5,3,6,7]` and `k = 3`, the first
> window is `[1,3,-1]` → 3, then `[3,-1,-3]` → 3, then `[-1,-3,5]` → 5, and so on, six windows
> for eight elements. The obvious solution is to take `max()` of each window, which is O(n·k),
> and with n at 10^5 and k around n/2 that's a couple of billion operations, so it won't fly.
> The interesting part is that neighbouring windows share `k-1` elements, so I'd like to update
> incrementally — but the aggregate is max, and unlike a sum I can't subtract the departing
> element out of it. So the real question is: what do I need to remember about the window so
> that when the current maximum leaves, I instantly know the next one?"

That last sentence is the entire problem. Say it out loud before you write any code.

---

# 3. Clarifying Questions

- Should the output contain one entry per window (`n - k + 1`) — I want to confirm the length
  before I write the loop.
- Is `k` guaranteed to be at most `n`, or do I need a "window bigger than the array" case?
- Do you want the maximum values or the indices where they occur?
- Are there duplicate values, and if the maximum appears twice in one window does it matter
  which occurrence I conceptually "use"? (It does not affect the output, but it changes whether
  I pop on ties.)
- Am I allowed O(k) extra space, or are you looking for something tighter?
- Is `nums` available up front, or is this a stream where I only ever see the next element?
  (The deque solution happens to work online; a two-pass block solution does not.)

Do **not** ask "is the array sorted" — it is irrelevant here, and asking wastes a question.

**Which constraints decide the algorithm:** `n` up to `10^5` with `k` free to be anything up to
`n` means the brute force is Θ(n·k), which peaks near `k = n/2` at `n²/4 ≈ 2.5 × 10^9`
comparisons. That is hopeless in Python and bad even in C++. So the target is O(n log n) at
worst, and O(n) if we can get it. The small value range `|nums[i]| <= 10^4` is a red herring:
it tempts you toward a counting array of size 20001 with a "current max" pointer that walks
down when the max is removed, but that pointer can be forced to walk the whole range
repeatedly, so it does not give a real bound. Negative values matter for one concrete reason:
any running maximum must be seeded from an actual element or `-inf`, never `0`.

---

# 4. What Should I Notice?

### "A sliding window of size `k` moving right by one position"

Two consecutive windows differ by exactly two elements: one leaves the left, one joins the
right. That is an enormous amount of shared structure — `k - 1` out of `k` elements — and it is
a direct invitation to maintain state across steps instead of recomputing. Any time a problem
describes a window that moves by one, the first question is always "what can I carry forward?"

### "Return the max" — and max has no inverse

For a sum, carrying state forward is one line: add the new element, subtract the old one. For a
maximum, adding is easy (`best = max(best, new)`) but **removing is not defined**. If the
departing element happened to be the maximum, the new maximum is some other element of the
window and a single scalar cannot tell you which. This asymmetry is the whole problem, and
naming it is what separates "I've seen this before" from "I can derive this". It tells you the
state you carry must be **richer than a single number** — it must be a set of candidates.

### The window is fixed-width and moves monotonically right

This is the clue that makes candidate elimination legal. Because the window's right edge only
ever moves right, and its width is constant, the following is true: if `i < j`, then every
window from now on that contains `i` **also contains `j`**. (A future window is `[e-k+1, e]`
with `e >= j`; if it contains `i` then `e-k+1 <= i < j <= e`, so it contains `j` too.) That
one-line geometric fact is what lets us throw elements away permanently instead of keeping all
`k` of them. In a window whose width *varied*, this would not hold, and the technique would
break.

### `n - k + 1` outputs, each an aggregate over a contiguous range

"Aggregate over every window of fixed width" is the signature of three families: prefix
sums (works for invertible aggregates — sum, xor, count), sparse tables / segment trees (works
for any associative aggregate, O(n log n) build or O(log n) query), and **monotonic deques**
(works for min/max specifically, O(n) total). Since we need max and the windows slide by one,
the deque is both the cheapest and the simplest.

### The clue that says "heap" — and why it is only half right

"Maximum over a collection that changes" is heap-shaped, and a heap is a completely reasonable
first instinct to voice. But a binary heap supports *insert* and *peek-max* well and **arbitrary
deletion badly** — removing the element that just slid off the left edge requires finding it,
which a heap cannot do in better than O(k). Recognising that the heap's weak spot is exactly
the operation this problem needs most is the step that pushes you toward the deque. (It can be
rescued with lazy deletion — see section 21 — at a `log k` factor.)

---

# 5. Brute-Force Approach

## Intuition

The problem statement is already an algorithm: put the window at each of its `n - k + 1`
positions and take the maximum of what is inside. No cleverness, no shared state — just do
literally what was described.

## Algorithm

1. Let `n = len(nums)`. Create an empty `result` list.
2. For each window start `start` from `0` to `n - k` inclusive:
3. &nbsp;&nbsp;Set `current_max = nums[start]` (seed from a real element, **not** `0`).
4. &nbsp;&nbsp;For `j` from `start + 1` to `start + k - 1`:
5. &nbsp;&nbsp;&nbsp;&nbsp;If `nums[j] > current_max`, set `current_max = nums[j]`.
6. &nbsp;&nbsp;Append `current_max` to `result`.
7. Return `result`.

I write the inner scan out by hand rather than calling `max(nums[start:start+k])` because the
slice would also allocate a fresh `k`-element list each iteration, adding O(n·k) memory traffic
on top of the O(n·k) comparisons — and because writing it out makes the wasted work visible.

## Python Code

```python
from typing import List


class BruteForceSolution:
    def maxSlidingWindow(self, nums: List[int], k: int) -> List[int]:
        n = len(nums)
        result = []

        for start in range(n - k + 1):
            current_max = nums[start]
            for j in range(start + 1, start + k):
                if nums[j] > current_max:
                    current_max = nums[j]
            result.append(current_max)

        return result
```

## Time Complexity

The outer loop runs `n - k + 1` times. For each of those the inner loop performs exactly
`k - 1` comparisons. Total comparisons are `(n - k + 1)(k - 1)`, which is **Θ(n·k)**.

It is worth pushing this one step further, because the *shape* of that expression is the
argument for why the brute force is not merely "slow" but catastrophically so at the wrong `k`.
Treat `(n - k + 1)(k - 1)` as a function of `k`: it is zero-ish at `k = 1` and at `k = n`, and
it is maximised in the middle at `k ≈ n/2`, where it equals roughly `n²/4`. So the adversarial
input is not "big `k`" or "small `k`" — it is `k = n/2`. With `n = 10^5` that is
`2.5 × 10^9` comparisons, which in CPython at roughly 10^7 simple loop iterations per second
is on the order of **four minutes**.

## Space Complexity

**O(1)** auxiliary — two loop counters and one scalar `current_max`. The `result` list is
`n - k + 1` entries, but that is the required output, not working space.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is precise and easy to name: **every element in the overlap between two
consecutive windows is re-examined from scratch.** Windows `[start, start+k-1]` and
`[start+1, start+k]` share `k - 1` elements, and the second window's scan looks at every one of
them again with no memory whatsoever of what the first scan concluded. Each individual element
`nums[j]` participates in up to `k` different window scans, and in `k - 1` of them we already
knew everything relevant about it.

Concretely, on `nums = [1,3,-1,-3,5,3,6,7], k = 3`: the scan for window 0 discovers that `3` at
index 1 beats `-1` at index 2. The scan for window 1 discovers exactly the same fact again.
That comparison had a permanent answer the first time we made it.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct kinds of repetition, and it is worth separating them because only one of them has
an obvious fix:

1. **Re-reading shared elements.** Each of the `k - 1` overlapping elements is re-visited on
   the next window's scan.
2. **Re-deciding settled comparisons.** If we ever established that `nums[a] <= nums[b]` for
   `a < b`, that fact is permanent. The brute force re-derives it once per window that contains
   both.

The naive fix for (1) is the standard incremental trick: carry a running maximum, and on each
step do `best = max(best, nums[entering])`. That handles the arrival perfectly in O(1). It
collapses completely on the departure. If `nums[leaving] == best`, the running max is now a
lie and there is nothing in your state to repair it with — you have to rescan the whole window,
O(k), and you are back where you started. On a strictly decreasing array like `[5,4,3,2,1]`
that rescan happens on *every single step*, so the "optimisation" saves nothing at all.

## What information do I wish I had?

> "When the current maximum slides off the left edge, I wish I already knew who the *runner-up*
> was — and the runner-up after that — without looking."

Restated as a data structure requirement, I want a container holding the current window that
supports three operations cheaply:

- `push_right(x)` — an element joined on the right,
- `pop_left()` — an element left on the left,
- `max()` — report the largest thing inside.

That is precisely a **max-queue**, or "queue with maximum". If such a thing exists with O(1)
operations, the whole problem is a five-line loop.

But before reaching for a container, ask a sharper question: *does the window really need to
remember all `k` of its elements?* Most of them are obviously irrelevant. In the window
`[1, 3, -1]`, the value `1` at index 0 is never going to matter again — it is smaller than a
value sitting to its right, so it will die before it could ever be needed.

## What data structure or technique provides that?

Turn that hunch into a theorem, because it is the load-bearing observation:

> **Domination.** Take two indices `i < j` that are both in the current window. Every future
> window that contains `i` also contains `j` — because windows have fixed width and their right
> edge only moves right, so a window `[e-k+1, e]` with `e >= j` that contains `i` satisfies
> `e-k+1 <= i < j <= e`. Therefore, if `nums[i] <= nums[j]`, index `i` can **never** be the
> reported maximum of any future window: `j` is always present alongside it and is at least as
> large. Index `i` is dead. Discard it permanently.

Apply that rule aggressively and ask what survives. An index survives only if its value is
strictly greater than every value to its right inside the window. The survivors, listed in
increasing index order, therefore have **strictly decreasing values** — and the leftmost
survivor is the window's maximum, because it dominates everything to its right and everything
that was discarded was discarded in favour of something in this list.

So the container is: a sequence of indices, increasing in index, decreasing in value, with

- **removals at the back** when a new, larger element arrives and kills the small tail, and
- **removals at the front** when the oldest survivor slides out of the window, and
- **reads at the front** to answer the query.

Both ends are used. A stack (one end) is not enough. A list with `pop(0)` is O(k) per removal
and silently reintroduces the quadratic behaviour. The right structure is a **double-ended
queue** — `collections.deque` in Python, which is a doubly linked list of blocks and gives
genuine O(1) `append`, `appendleft`, `pop`, and `popleft`.

Why **indices** and not values: we must detect "the front has slid out of the window", and that
is a statement about position, not about magnitude. Store values only and you cannot tell a
`7` that is still inside the window from a `7` that left three steps ago. This is the number
one implementation bug in this problem.

Why not a heap: a heap answers `max()` in O(1) and `push` in O(log k), but the departure is
"delete this specific element", which a binary heap cannot locate. You would need an
index-aware heap with a position map (O(log k) but fiddly) or lazy deletion (section 21). The
deque exploits a structural fact a heap cannot see — that elements leave in **exactly the order
they arrived** — and gets O(1) amortized instead of O(log k).

## What complexity does that remove?

It removes the inner loop entirely, in the amortized sense. The brute force does Θ(k) work per
window position, `n - k + 1` times. The deque does one append per element plus at most one
removal per element over the *whole run*, because an index enters the deque exactly once and
leaves at most once, and once gone it never comes back. Total structural work is bounded by
`2n` operations regardless of `k`.

**Θ(n·k) → Θ(n) time, O(1) → O(k) space.** At `n = 10^5, k = 50000` that is `2.5 × 10^9`
operations down to about `2 × 10^5` — a factor of ten thousand, and it is entirely bought by
the single realisation that a small element with a big element to its right is already dead.

---

# 7. Optimal Approach

## Core Idea

Walk `i` from left to right. Maintain a deque of **indices** that are the only elements of the
current window still capable of being a future maximum. At each step:

1. If the front index has fallen out of the window's left edge, drop it.
2. Pop indices off the **back** while their values are `<= nums[i]` — each one is dominated by
   `i`, which is both younger and at least as large.
3. Append `i`.
4. If the window is full (`i >= k - 1`), the answer for the window ending at `i` is
   `nums[deque[0]]`.

## Why This Works

Correctness rests on two claims, both of which follow directly from the domination lemma.

**Nothing needed is ever discarded.** An index `j` is removed from the back only when some
`i > j` has `nums[i] >= nums[j]`. By domination, every window that could still contain `j` also
contains `i`, whose value is at least as large, so `j` could never have been reported. An index
is removed from the front only when it is genuinely outside the current window and therefore
outside every future window too, since the left edge only moves right.

**The front is always the argmax.** Every element of the current window is either in the deque
or was popped in favour of a later element that was at least as large — and that later element
was in turn either kept or popped in favour of something later and larger still, so by
induction every discarded element is `<=` some element currently in the deque. The deque's
values are strictly decreasing front-to-back, so its front holds the largest value among deque
entries, and hence the largest value in the whole window.

**The window is exactly right.** After step 1, no index in the deque is `<= i - k`; every index
in the deque was appended at some step `<= i`, so all of them lie in `[i-k+1, i]`. Combined
with step 3's append of `i`, the deque describes precisely the window ending at `i`.

## Invariant

**After processing index `i` (that is, immediately before the emit in step 4), the deque holds
exactly the indices `j` in the current window `[i-k+1, i]` such that `nums[j] > nums[t]` for
every `t` with `j < t <= i`.** These are the strict suffix maxima of the window. Three
properties follow, and these are what you say out loud:

- **Contents:** indices, never values. Positions are what the left-edge test needs.
- **Order:** the indices are strictly increasing front to back (we only ever append `i`, which
  is larger than everything already inside), and their values are **strictly decreasing** front
  to back (we pop the back while `nums[back] <= nums[i]`, so whatever survives is strictly
  greater than `nums[i]`).
- **Front:** `deque[0]` is the index of the maximum of the current window — the argmax. So the
  answer is always one O(1) read, never a scan.

A corollary worth stating because it bounds the memory: the deque holds only indices inside a
window of width `k`, so `len(deque) <= k` at all times.

---

# 8. Step-by-Step Optimal Algorithm

1. Create an empty `deque` called `window`; it will hold **indices** into `nums`.
2. Create an empty list `result`.
3. Loop over the array with both position and value: `for i, value in enumerate(nums)`.
4. **Expire the front.** While `window` is non-empty and `window[0] <= i - k`, `popleft()`.
   (The window ending at `i` starts at `i - k + 1`, so any index `<= i - k` is outside it. At
   most one index can expire per step, since the left edge moves by one — a `while` is simply
   the safe way to write it and costs nothing.)
5. **Evict the dominated tail.** While `window` is non-empty and `nums[window[-1]] <= value`,
   `pop()`. Every index popped here is both older than `i` and no larger in value, so it is
   dominated and can never be a future maximum. Use `<=`, not `<`, so equal values are also
   evicted — the newer duplicate survives longer and keeps the deque smaller.
6. **Append** `i` to the back of `window`.
7. **Emit if the window is full.** If `i >= k - 1`, append `nums[window[0]]` to `result`.
   The first complete window ends at index `k - 1`; before that we are still filling up.
8. After the loop, return `result`, which now has `n - k + 1` entries.

The ordering of steps 4, 5, 6 and 7 is the whole implementation: **expire, then evict, then
append, then read.** Swap 5 and 6 and you compare `nums[i]` against itself and pop the element
you just added. Skip step 7's guard and you emit `n` answers instead of `n - k + 1`.

---

# 9. Optimal Python Solution

```python
from collections import deque
from typing import List


class Solution:
    def maxSlidingWindow(self, nums: List[int], k: int) -> List[int]:
        window = deque()  # indices; nums[window] is strictly decreasing
        result = []

        for i, value in enumerate(nums):
            # 1. The front index may have just slid out of the left edge.
            while window and window[0] <= i - k:
                window.popleft()

            # 2. Anyone at the back who is no bigger than nums[i] is dominated:
            #    nums[i] is younger AND at least as large, so they can never be
            #    the maximum of any future window.
            while window and nums[window[-1]] <= value:
                window.pop()

            window.append(i)

            # 3. The first full window ends at index k - 1.
            if i >= k - 1:
                result.append(nums[window[0]])

        return result
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n), and the argument has to be amortized — this is the part interviewers probe.**

The `for` loop body runs exactly `n` times. Inside it, everything is O(1) *except* the two
`while` loops, and either of those can run many iterations on a single step. On
`nums = [1,1,1,...,1,10]`, the final step pops `k - 1` indices in one go, so that step alone
costs Θ(k). So you cannot claim "O(1) per step" — that claim is false.

The correct argument is a counting argument over the whole run:

- **Appends.** `window.append(i)` executes exactly once per loop iteration, so exactly `n`
  appends happen in total.
- **Removals.** Every `popleft()` and every `pop()` removes one index from the deque. An index
  can only be removed if it is currently in the deque, and once removed it is never re-added —
  the only `append` in the code appends the *current* `i`, and `i` strictly increases. So each
  of the `n` indices is removed at most once, giving **at most `n` removals in total**, summed
  across every execution of both `while` loops.
- **Emits.** One `if` test per iteration and at most one O(1) list append.

Total: `n` appends + at most `n` removals + `n` constant-time tests and emits ≤ `3n` elementary
operations, i.e. **Θ(n)**. Every index is pushed exactly once and popped at most once — that
sentence is the whole proof, and it is the sentence to say out loud.

Note that `k` does not appear in the bound at all. That is the striking part: the same `10^5`
input costs the same whether `k` is 2 or 50000, whereas the brute force varies by a factor of
25000 across that range.

## Space Complexity

**O(k)** auxiliary. By the corollary in section 7, the deque only ever holds indices lying in a
width-`k` window, so `len(window) <= k`. That bound is tight: on a strictly decreasing array
nothing is ever evicted from the back, and the deque sits at exactly `k` entries.

The `result` list holds `n - k + 1` values, but that is the required output rather than working
space. There is no recursion, so no stack cost.

---

# 11. Why Is This Optimal?

**Time: yes, up to constant factors, and here is the lower-bound argument.** Any correct
algorithm must read every element of `nums`. Suppose it never reads `nums[t]`. Since
`1 <= k <= n`, index `t` belongs to at least one window; pick one, and let `e` be its right
end. An adversary can raise `nums[t]` to `10^4` (or lower it to `-10^4`) after the algorithm
commits, changing the true answer for that window while leaving every value the algorithm
actually read unchanged. So the algorithm would have to produce the same output for two inputs
with different correct answers. Reading all `n` elements is therefore necessary, giving an
**Ω(n)** lower bound. Separately, the output itself has `n - k + 1` entries, which is Ω(n)
whenever `k` is a constant fraction below `n`. Our algorithm is O(n), so it matches.

**Space: O(k) is the standard interview answer, and it is not provably forced.** There is a
well-known two-pass alternative (section 21) that is also O(n) time but uses O(n) auxiliary
arrays, so it is worse. I am not aware of an O(n)-time solution using O(1) auxiliary space
that does not overwrite the input, and I would not claim one exists. What I can say defensibly:
you must be able to hold the candidate set, the candidate set can genuinely need `k` entries
(strictly decreasing input), and O(k) never exceeds the O(n) you are already returning.

**Constant factors are also good**, which matters more than usual in Python: the inner
operations are `deque.append`, `deque.pop`, `deque.popleft` and integer comparisons, all C-level
and all O(1) with small constants. There is no hashing, no sorting, no heap sift.

---

# 12. Correctness Reasoning

**The emitted value is never too small.** Let `M` be the true maximum of the window ending at
`i`, occurring at some index `p` in `[i-k+1, i]`. When the algorithm processed step `p`, index
`p` was appended. Could `p` have been removed before step `i`? A front removal requires
`p <= t - k` for some `t <= i`, which would put `p` outside the window ending at `i` —
contradiction. A back removal requires some `q` with `p < q <= i` and `nums[q] >= nums[p] = M`;
but then `nums[q]` is also a window element with value `>= M`, so `nums[q] = M` and `q` is an
equally valid argmax that is still a candidate. Either way, an index holding the value `M` is
in the deque at step `i`, so the front — the largest value in the deque — is at least `M`.

**The emitted value is never too large.** The front index `f` satisfies `f > i - k` (step 4
removed everything `<= i - k`) and `f <= i` (only indices `<= i` have ever been appended). So
`f` is inside the window ending at `i`, and `nums[f]` is an actual element of that window, hence
at most the true maximum. Combined with the previous paragraph, `nums[f]` equals the maximum.

**The output has the right length and order.** The emit fires exactly on iterations
`i = k-1, k, ..., n-1`, which is `n - k + 1` iterations, in increasing `i`, matching the window
order the problem asks for.

**Termination.** The `for` loop is a bounded iteration over `n` elements with no back-jumps.
Both `while` loops strictly decrease `len(window)` on each iteration and are guarded by
`while window`, so neither can spin.

**Duplicates need no special handling.** If several indices in the window hold the same maximum
value, the `<=` back-eviction keeps only the newest of them — which is exactly the one that
survives longest — and every earlier copy was discarded in favour of a copy at least as large
and strictly younger. Using `<` instead would keep all copies; the front would still be a valid
argmax and the answer would still be correct, just with a fatter deque.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `k == 1` | `nums = [4,-2,7,7,0], k = 1` | Emit guard written as `i >= k` drops the first answer; expiry written as `window[0] < i - k` never fires | `i >= 0` is true from the start; every step expires the previous index (`window[0] <= i - 1`), so the output is the array itself |
| `k == n` (one window) | `nums = [2,9,3,9,1], k = 5` | Emitting more than once, or an off-by-one that emits zero times | The guard fires only at `i = 4`, producing exactly one value, `9` |
| Smallest legal input | `nums = [-10000], k = 1` | Loop that assumes at least two elements; `-inf` seeding forgotten | Single iteration: append 0, emit `nums[0]` |
| All values equal | `nums = [5,5,5,5,5], k = 3` | Using `>=` in the back-eviction (turns it into a min-deque); or fearing that `<=` throws away the answer | `<=` evicts each equal predecessor in favour of the newer copy; the deque stays at size 1 and the front is always a valid argmax |
| Strictly decreasing (nothing ever evicted from the back) | `nums = [5,4,3,2,1], k = 3` | Missing front-expiry entirely — you would return `[5,5,5]` | The deque fills to exactly `k` entries and the front expires on every step, giving `[5,4,3]` |
| All negative values | `nums = [-1,-3,-2,-5,-4], k = 2` | A running maximum seeded with `0`, or `max(0, ...)` anywhere | Nothing is ever compared against a constant; the deque only compares actual elements |
| Duplicate maxima straddling the left edge | `nums = [7,2,7,2,1], k = 3` | Storing values instead of indices — you cannot tell which `7` left | Index 0 expires at `i = 3`; index 2 (also `7`) is still inside, so the answer stays `7` |
| Single peak that then leaves the window | `nums = [9,1,1,1,1], k = 2` | Carrying a scalar running max, which would keep reporting `9` forever | Index 0 expires at `i = 2`; the front becomes a surviving `1` |

---

# 14. Dry Run the Optimal Solution

`nums = [1, 3, -1, -3, 5, 3, 6, 7]`, `k = 3`. Deques are shown as index lists; the values are
in parentheses so the strict decrease is visible.

| i | nums[i] | expire front (`idx <= i-3`) | evict back (`nums[back] <= nums[i]`) | deque after append | emit (`i >= 2`) |
| - | ------: | --------------------------- | ------------------------------------ | ------------------ | --------------- |
| 0 | 1  | — (empty) | — (empty) | `[0(1)]` | — |
| 1 | 3  | — (`0 <= -2`? no) | pop 0 (`1 <= 3`) | `[1(3)]` | — |
| 2 | -1 | — (`1 <= -1`? no) | — (`3 <= -1`? no) | `[1(3), 2(-1)]` | **3** |
| 3 | -3 | — (`1 <= 0`? no) | — (`-1 <= -3`? no) | `[1(3), 2(-1), 3(-3)]` | **3** |
| 4 | 5  | **popleft 1** (`1 <= 1`) | pop 3 (`-3 <= 5`), pop 2 (`-1 <= 5`) | `[4(5)]` | **5** |
| 5 | 3  | — (`4 <= 2`? no) | — (`5 <= 3`? no) | `[4(5), 5(3)]` | **5** |
| 6 | 6  | — (`4 <= 3`? no) | pop 5 (`3 <= 6`), pop 4 (`5 <= 6`) | `[6(6)]` | **6** |
| 7 | 7  | — (`6 <= 4`? no) | pop 6 (`6 <= 7`) | `[7(7)]` | **7** |

Output `[3, 3, 5, 5, 6, 7]` — six values for `n = 8, k = 3`, i.e. `n - k + 1`. ✔

Two things to point at while tracing. At `i = 4` the front index 1 expires *and* two indices are
evicted from the back on the same step — that is the step that costs Θ(k) locally and is exactly
why the bound is amortized rather than per-step. And notice that the total number of pops across
the whole table is 6, while the total number of appends is 8: every index went in once and came
out at most once, which is the O(n) proof in miniature.

---

# 15. How I Would Explain This While Coding

> "The baseline is `max()` per window — O(n·k), worst at `k = n/2` where it's about `n²/4`, so
> 2.5 billion operations at these constraints. Neighbouring windows overlap in `k-1` elements
> so I want to reuse work, but the aggregate is max and max isn't invertible: when the current
> maximum slides off the left edge, a single running scalar can't tell me the runner-up.
>
> So instead of one number I'll keep a *candidate list*. Here's the key fact: because the window
> has fixed width and only moves right, if `i` is left of `j`, then any future window containing
> `i` also contains `j`. That means if `nums[i] <= nums[j]`, index `i` is dead forever — `j` is
> always there and always at least as big. Throwing away every dominated index leaves a
> sequence whose values strictly decrease from left to right, and the leftmost one is the
> window maximum.
>
> That's a deque of indices — indices, not values, because I need to detect when the front has
> slid out of the window, and that's a position question. Each step: drop the front if it's
> outside the window, pop from the back while the back's value is `<=` the new value, push the
> new index, and once `i >= k-1` read `nums[front]` as the answer.
>
> Complexity is O(n), amortized: each index gets appended exactly once and popped at most once,
> so total deque work is bounded by `2n` no matter what the inner `while` loops do on any single
> step. Space is O(k) since the deque only ever holds indices inside one window."

---

# 16. How I Should Code It in an Interview

1. `from collections import deque` at the top. Say why: `list.pop(0)` is O(k) because it shifts
   the whole list, and using it would drag you back to O(n·k) while you claim O(n).
2. Declare `window = deque()` and **say what it holds**: "indices, in increasing index order,
   with strictly decreasing values, front is the argmax of the current window." Saying this
   sentence before writing the loop makes the four lines inside it write themselves.
3. `for i, value in enumerate(nums):` — `enumerate` because you need both, and re-indexing
   `nums[i]` three times inside the body is where typos live.
4. Write the four steps **in this exact order**, narrating each:
   expire front → evict back → append `i` → emit if full.
5. Return `result`.

The order-of-operations traps, stated explicitly because these are the ones candidates actually
hit at the whiteboard:

- **Evict the back *before* appending `i`.** If you append first, the `while nums[window[-1]] <= value`
  test compares `nums[i]` against itself, the condition is true, and you pop the element you
  just pushed. On many inputs the answer still comes out right, which makes this bug
  particularly nasty to spot.
- **Expire the front *before* you read it.** Reading `window[0]` while a stale index is still
  sitting there returns a value that has already left the window. If you prefer to expire after
  the append, that is also correct — but then it must still be before the emit, and you should
  say which order you chose rather than leaving it ambiguous.
- **Get the expiry test right: `window[0] <= i - k`, not `< i - k`.** The window ending at `i`
  is `[i-k+1, i]`, so index `i - k` is the one that just left. Writing `<` keeps a stale index
  for one step too long. If off-by-one worries you, write the equivalent
  `window[0] < i - k + 1`, which reads as "before the window start" and is harder to get wrong.
- **Guard the emit with `i >= k - 1`, not `i >= k` and not `i > k - 1`.** The first full window
  ends at index `k - 1`. Check the output length against `n - k + 1` on your dry run before you
  say "done".
- **Use `<=` in the back-eviction, not `<`.** Both are correct; `<=` keeps the deque smaller by
  dropping stale duplicates. What is *not* correct is `>=`, which builds an increasing deque and
  silently solves sliding-window-minimum instead.
- **Store indices, not values.** If you find yourself writing `window[0] == nums[i - k]` to
  decide whether to expire, you have stored values and you are about to be wrong on duplicates.

If you have spare time, write the emit as `result.append(nums[window[0]])` rather than caching
the front in a variable — one fewer piece of state to keep consistent.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1,3,-1,-3,5,3,6,7], k = 3
Expected: [3,3,5,5,6,7]
The official example and the happy path. Catches a reversed comparison, an emit guard that is
off by one (you would get 8 or 5 outputs instead of 6), and a missing back-eviction.
```

```text
nums = [1], k = 1
Expected: [1]
Smallest legal input. Catches an emit guard of `i >= k` (returns []), a loop that pre-fills
k-1 elements before starting, and any `nums[i-k]` indexing that goes negative.
```

```text
nums = [5,4,3,2,1], k = 3
Expected: [5,4,3]
Strictly decreasing, so the back-eviction never fires and the deque grows to exactly k. This
is the test that isolates the front-expiry logic: drop it and you get [5,5,5].
```

```text
nums = [7,2,7,2,1], k = 3
Expected: [7,7,7]
Duplicate maxima straddling the left edge. Index 0's 7 expires at i = 3 but index 2's 7 is
still inside. Catches storing values instead of indices, and catches an expiry test using `<`
instead of `<=` (which would keep index 0 alive one step too long — same answer here, but it
pairs with the next test).
```

```text
nums = [-1,-3,-2,-5,-4], k = 2
Expected: [-1,-2,-2,-4]
All negative. Catches any running maximum seeded with 0 or any stray max(0, ...).
```

```text
nums = [2,9,3,9,1], k = 5   (k == n)
Expected: [9]
Single window. Catches an emit guard that fires early (would return 5 values) and confirms the
output length formula n - k + 1 = 1.
```

---

# 18. Common Interview Mistakes

- **Storing values in the deque instead of indices.** You then cannot tell whether the front is
  still inside the window, and every attempt to patch it (comparing against `nums[i-k]`) breaks
  on duplicates. This is the defining bug of this problem.
- **Using a plain `list` with `pop(0)`.** `list.pop(0)` shifts every remaining element, so it is
  O(len) per call. Your code looks like the deque solution and runs like the brute force, and
  you will confidently claim O(n) while delivering O(n·k).
- **Appending `i` before evicting the dominated tail**, so `nums[i]` is compared against itself
  and immediately popped.
- **Getting the output length wrong** — returning `n` values by emitting on every step, or
  `n - k` by writing `i > k - 1`. Always sanity-check the count on the example.
- **Reversing the eviction comparison** and building an increasing deque, which computes the
  sliding window *minimum*. It passes the all-equal test and fails everything else.
- **Claiming "O(1) per step".** It is not; a single step can pop `k - 1` indices. The bound is
  amortized O(1) per step and O(n) overall, and you should say "amortized" unprompted — this is
  precisely what the interviewer is listening for on a Hard problem.
- **Using a heap without handling expiry**, so the reported max is an element that left the
  window several steps ago. If you go the heap route you *must* store `(value, index)` and
  discard stale tops (section 21).
- **Recomputing `max(nums[i-k+1:i+1])` "just for the first window"** and then switching to the
  deque — the slice is O(k) and the special case is unnecessary; the same loop handles the
  fill-up phase for free via the `i >= k - 1` guard.
- **Forgetting that `k` can equal 1 or `n`** and adding special-case branches for them. The
  general loop already handles both; extra branches are extra bugs.

---

# 19. Pattern Recognition

## Main Pattern

**Monotonic deque** — maintain a double-ended queue of indices whose values are monotone, so
that the extremum of a sliding range is always at the front, with amortized O(1) per element.

## What clues should make me think of it?

- A **fixed-width window that moves one step at a time**, and a query that is **min or max**
  (not sum, not count — those are prefix-sum problems because they are invertible).
- The brute force is "recompute an extremum over an overlapping range", and the incremental fix
  works for insertion but breaks on **deletion**.
- You can articulate a **domination rule**: "if `a` comes before `b` and `b` is at least as
  good, then `a` is worthless from now on". Whenever you can say that sentence truthfully, some
  monotonic structure applies.
- Elements **expire in arrival order** (FIFO). That is the structural fact a heap cannot
  exploit and a deque can — it is why we beat O(n log k).

## When should I NOT use this pattern?

- **The aggregate is invertible** (sum, xor, count of a fixed alphabet). Prefix sums or a
  running counter are simpler and O(1) with no structure at all.
- **The ranges are arbitrary, not sliding** — e.g. `q` offline queries `[l, r]` in random order.
  There is no FIFO expiry to exploit; use a sparse table (O(n log n) build, O(1) query) or a
  segment tree.
- **The window width varies** in a way that lets the left edge move *left*. Domination depends
  on the left edge being monotone; break that and discarded elements can become relevant again.
- **You need the k-th largest, or the median, of the window** rather than the extremum. A
  monotonic deque only ever exposes one end; use two heaps with lazy deletion or a `SortedList`
  for O(n log k).

## Related pattern

**Monotonic stack** (as in *Trapping Rain Water*, problem 4, or *Largest Rectangle in
Histogram*) is the same domination idea with only one active end: elements are killed by value
but never expire by position. The deque is exactly a monotonic stack **plus a positional expiry
at the other end**. If you already understand "pop while the stack top is smaller than the
current element", this problem is that plus one extra line.

The same deque shows up as an inner accelerator in DP: *Constrained Subsequence Sum* keeps a
decreasing deque of `dp` values over a window of the last `k` states, and *Shortest Subarray
with Sum at Least K* keeps an increasing deque of prefix sums. In both, the deque replaces an
O(k) inner scan with amortized O(1) — the identical trade you just made here.

---

# 20. Interview Follow-Ups

**"Give me the sliding window *minimum* instead."**
Flip one comparison: evict the back while `nums[window[-1]] >= value`, so values increase
front-to-back and the front is the argmin. Nothing else changes. If you need both min and max,
run two independent deques over the same loop.

**"Return the indices of the maxima, not the values."**
`result.append(window[0])` instead of `result.append(nums[window[0]])`. Worth noting that with
`<=` eviction you get the *latest* index achieving the maximum; with `<` you get the earliest.
If the interviewer specifies which, choose the comparison accordingly.

**"Why is this O(n) when the inner loop can run k times?"**
The amortization argument from section 10: exactly `n` appends, at most `n` removals over the
entire run, because an index enters once and leaves at most once. A single step can be Θ(k);
the sum cannot exceed `2n`.

**"What if `nums` is a stream and you cannot store it?"**
The algorithm is already online in `nums` — it never looks ahead. To be fully streaming you
must also stop indexing `nums[...]`, so store `(index, value)` pairs in the deque instead of
bare indices. Memory becomes O(k) with no array at all.

**"What if `k` can change between queries, or the ranges are arbitrary `[l, r]`?"**
The sliding structure is gone, so domination no longer applies. Build a **sparse table**:
`O(n log n)` preprocessing, `O(1)` per query using the two overlapping power-of-two blocks that
cover `[l, r]` — legal because max is idempotent, so overlap is harmless. If the array also
receives updates, use a segment tree at O(log n) per operation.

**"Can you do it with O(1) extra space?"**
Not with any method I would claim in an interview. The block-decomposition approach (section 21)
gets O(n) time but needs two O(n) arrays. If overwriting `nums` were allowed you could reuse it
for one of them, but that changes the contract and I would ask before doing it.

**"Design a queue that supports push, pop and max in O(1)."**
That is this problem with the window boundaries removed: keep the real queue plus a decreasing
deque of candidates. `push(x)` evicts the deque's back while it is `<= x`, then appends `x`.
`pop()` dequeues from the real queue and, if that value equals the deque's front, pops the front
too. `max()` reads the deque's front. All amortized O(1) — the exact same accounting argument.

---

# 21. Alternative Optimal Approach

**Max-heap with lazy deletion — O(n log n), worth knowing because it generalises.**

The obstacle with a heap was that we cannot find and delete the element that just left the
window. Lazy deletion sidesteps it entirely: *don't* delete on expiry. Push every element as a
`(-value, index)` pair (negated because `heapq` is a min-heap) and never remove anything
proactively. When you need an answer, look at the top; if the top's index is outside the current
window it is stale, so pop it and look again. Repeat until the top is in-window — that top is
the true maximum, because everything above it in priority has been discarded as stale and
everything still buried is smaller.

The insight is that a stale entry only matters when it reaches the top. Entries buried in the
heap are harmless and can be left to rot.

```python
import heapq
from typing import List


class HeapSolution:
    def maxSlidingWindow(self, nums: List[int], k: int) -> List[int]:
        heap = []  # (negated value, index) so heapq gives us the maximum
        result = []

        for i, value in enumerate(nums):
            heapq.heappush(heap, (-value, i))

            if i >= k - 1:
                # Lazy deletion: only the top matters, so discard expired
                # entries when they surface, not when they expire.
                while heap[0][1] <= i - k:
                    heapq.heappop(heap)
                result.append(-heap[0][0])

        return result
```

- **Time: O(n log n).** Every element is pushed once (`log` of a heap that can reach size `n`)
  and popped at most once, so there are at most `2n` heap operations, each O(log n). The same
  amortization style as the deque, but each operation costs `log` instead of O(1). Note the heap
  is bounded by `n`, not `k`, because stale entries are never removed until they surface —
  which is why this is `log n` and not `log k`.
- **Space: O(n).** In the worst case (a strictly increasing array, where nothing ever surfaces
  as stale) the heap holds all `n` entries.
- **Why the deque is the better primary answer:** strictly better in both time and space, and
  shorter to write. In Python the gap is large in practice too — `heappush`/`heappop` do real
  sift work while `deque.append`/`pop` are pointer moves.
- **Why the heap is still worth knowing:** lazy deletion is the technique you reach for whenever
  the "remove an arbitrary element" operation is the awkward one — sliding window *median*
  (two heaps, lazy deletion, O(n log n)), scheduling problems, and any Dijkstra variant where
  you push improved distances instead of decreasing keys. The deque trick is specific to
  min/max with FIFO expiry; lazy deletion is general.

**A second alternative worth a sentence: block decomposition.** Split the array into blocks of
size `k` aligned at multiples of `k`. Precompute `left[i]` = max from the start of `i`'s block
up to `i`, and `right[i]` = max from `i` to the end of its block. Then any window `[s, s+k-1]`
spans at most two blocks and its maximum is `max(right[s], left[s+k-1])`. That is O(n) time with
two O(n) passes — asymptotically as fast as the deque, elegant, and genuinely useful when you
want a branch-free vectorisable formulation. It uses O(n) auxiliary space instead of O(k) and it
requires the whole array up front, so it cannot run online.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Monotonic decreasing deque of indices; front = argmax of the current window
**Brute Force:** Take `max()` of each of the `n − k + 1` windows independently
**Brute Time:** Θ(n·k) — worst at `k = n/2`, about `n²/4` ≈ 2.5 × 10⁹ at `n = 10⁵`
**Bottleneck:** Consecutive windows share `k−1` elements, but max is **not invertible** — you
cannot subtract the departing element out of a running maximum
**Key Insight:** Fixed width + right-moving edge ⇒ for `i < j`, every future window containing
`i` also contains `j`; so `nums[i] <= nums[j]` makes index `i` dead forever
**Optimal Algorithm:** Per index: expire front if `window[0] <= i − k` → pop back while
`nums[back] <= nums[i]` → append `i` → if `i >= k − 1` emit `nums[window[0]]`
**Optimal Time:** O(n) amortized — `n` appends, ≤ `n` pops over the whole run
**Optimal Space:** O(k) — the deque only holds indices inside one window
**Invariant:** The deque holds exactly the indices `j` in `[i−k+1, i]` with `nums[j]` strictly
greater than every value after `j` in the window; indices increase, values strictly decrease
**Main Edge Case:** `[5,4,3,2,1], k = 3` — nothing is ever back-evicted, so this isolates the
front-expiry logic (a solution missing it returns `[5,5,5]` instead of `[5,4,3]`)
**Main Coding Trap:** Store **indices, not values**; expire before you read the front; evict the
back **before** appending `i`; guard the emit with `i >= k − 1`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`,
`.java`, `.cpp` or notebook files anywhere. Searching by problem title, by the LeetCode slug
`sliding-window-maximum`, by problem number 239 and by normalised filename found nothing.

If an implementation shows up later, the four things to check it against are: (a) does the deque
hold **indices** rather than values — anything else is wrong on duplicates; (b) is the expiry
test `window[0] <= i - k` (equivalently `< i - k + 1`) rather than an off-by-one variant;
(c) does it use `collections.deque` rather than a list with `pop(0)`, which would quietly make
it O(n·k); and (d) does the output length equal `n - k + 1` on a case where `k` is neither 1
nor `n`.
