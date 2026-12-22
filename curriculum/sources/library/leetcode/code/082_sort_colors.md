# Sort Colors

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/sort-colors
**Topics:** Array, Two Pointers, Sorting, Quicksort, Bubble Sort
**Main Pattern:** Dutch National Flag — one-pass three-way partition with three pointers
**CSV Position:** 82
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an array whose every entry is `0`, `1` or `2` (red, white, blue). We must
rearrange it **in place** so that all the `0`s come first, then all the `1`s, then all the
`2`s. We may not call the library sort.

The details that matter:

- **In place.** The method returns `None`; the caller reads the mutated `nums`. Building a new
  list and returning it fails the judge even if the contents are right, and so does rebinding
  the name (`nums = sorted(nums)` mutates nothing the caller can see).
- **Only three distinct values exist.** That is the entire point of the problem. It is what
  takes it out of the comparison-sort world and its `Ω(n log n)` floor.
- **The library sort is banned**, which includes `nums.sort()` and `sorted()`.
- **The follow-up is the real question:** "could you come up with a one-pass algorithm using
  only constant extra space?" A two-pass counting sort is O(n) time and O(1) space and is a
  perfectly good answer to the *stated* problem — the follow-up exists to push you past it.
- Constraints: `1 <= n <= 300`, `nums[i] ∈ {0, 1, 2}`.

What makes it hard is not finding *an* answer — a hand-written bubble sort passes at `n = 300`.
It is finding the one-pass one, and specifically getting the third pointer's bookkeeping right:
when you pull an element in from the far end, you have not looked at it yet, and the single
most common bug in this problem is treating it as though you have.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and immediately name the fact that does the work: there are only three distinct
   keys, so this is not really a sorting problem, it is a partitioning problem.
2. Confirm the two mechanical requirements: mutate in place, return nothing.
3. Say what the baselines are — a hand-rolled O(n²) sort, then counting sort in two passes —
   and then say you are going to aim for the one-pass version, because that is what is being
   asked.
4. Sketch the three-region picture *before* writing code. The code is ten lines; the picture
   is the answer.

Something you could actually say:

> "So the array only ever holds 0, 1 and 2, and I have to rearrange it in place into that
> order, without calling sort. Since there are only three distinct keys, I don't need
> comparisons between elements at all — I can count how many of each there are and rewrite the
> array. That's two passes, O(n) time, O(1) space, and it's honestly a fine answer.
>
> But the follow-up wants one pass, so let me aim there. The idea is to grow three regions
> from the outside in: confirmed 0s at the front, confirmed 2s at the back, confirmed 1s in the
> middle, and a shrinking band of unexamined elements between the 1s and the 2s. I'll walk a
> pointer through that unexamined band and dispatch each element to whichever region it
> belongs to. Let me draw that and then write it."

---

# 3. Clarifying Questions

- To confirm the contract: mutate `nums` and return `None`, rather than returning a new list?
- Does "cannot use the library's sort" also rule out `sorted()`, `collections.Counter`, and
  `list.count()`? (Counting is the honest heart of the two-pass answer, so it is worth knowing
  whether you are allowed to reach for it.)
- Do you want the two-pass counting version or the one-pass partition? If both, which should I
  write first?
- Are the entries plain integers, or are they objects tagged with a colour where the identity
  of equal-coloured objects matters? That decides whether **stability** is required — and the
  one-pass algorithm is *not* stable, so this is a real fork in the road, not a formality.
- Are writes expensive relative to reads (flash, a networked store)? Counting sort always
  performs exactly `n` writes; the partition performs `0` writes on an all-1s array and up to
  `2n` on an adversarial one.
- Could a value outside `{0, 1, 2}` ever appear, or should the code assume the guarantee?

**Which constraints actually decide the algorithm — and the unusual answer here:** they do not.
`n <= 300` means a hand-written bubble sort finishes in `45,000` comparisons and passes
comfortably. That is worth noticing and saying out loud, because it tells you the interview
signal is *not* in the asymptotics of the stated problem — it is entirely in the follow-up.
The two things that do decide the shape of the code are the **fixed three-symbol alphabet**
(which buys you linear time) and the **one-pass, constant-space** requirement (which forces
partitioning rather than counting).

---

# 4. What Should I Notice?

### The key alphabet has size three

A general sorting algorithm that only compares elements to each other cannot beat `n log n`,
because a decision tree with `n!` leaves needs depth `log2(n!) = Θ(n log n)`. That bound
assumes the keys are arbitrary and only comparisons are available. Here the keys are drawn from
a fixed three-element set and we can **branch on the value itself** — `if nums[mid] == 0` — not
on a comparison between two array elements. That takes us out of the comparison model
entirely, and linear time becomes possible.

Practical version of the same thought: the array's entire content is described by three
numbers — how many 0s, how many 1s, how many 2s. Anything you can compute from those three
numbers, you can compute in one scan.

### "In place" + "constant extra space"

No second array, no output list built up and copied back. Every element must be moved by
swapping or overwriting within `nums`. Combined with the three-symbol alphabet, "constant
extra space" is generous — three counters *are* constant space — so it alone does not force
the partition. The one-pass requirement does.

### "One pass"

Each element may be looked at only O(1) times as the pointers sweep. That rules out
"count, then rewrite", because rewriting is a second traversal. It points directly at the idea
of deciding each element's final region the moment you first see it.

### Three destinations means three regions, which means three pointers

Quicksort's classic partition maintains two regions ("< pivot" on the left, unexplored on the
right) with two pointers. Sorting three values needs **three** regions plus the unexplored
band, so you need one more pointer. This is Dijkstra's **Dutch National Flag** problem, named
for the red-white-blue tricolour, and it is the standard three-way partition that good
quicksort implementations use to survive arrays full of duplicates.

### Two of the three regions grow from the outside in

The 0s accumulate at the front and the 2s at the back. That asymmetry is exactly why the two
swap branches are *not* symmetric: when you swap a 0 towards the front, you are swapping with
something you have already classified; when you swap a 2 towards the back, you are swapping
with something you have **not**. That single asymmetry is the whole difficulty of the problem,
and section 7 is where it gets nailed down.

---

# 5. Brute-Force Approach

## Intuition

The library sort is banned, so write a sort by hand. Selection sort is the easiest to get right
under pressure and satisfies the in-place, constant-space requirements: repeatedly find the
smallest element in the unsorted suffix and swap it into position.

## Algorithm

1. For each position `i` from `0` to `n - 1`:
2. &nbsp;&nbsp;Scan `nums[i..n-1]` and record the index `smallest` of the minimum value.
3. &nbsp;&nbsp;Swap `nums[i]` with `nums[smallest]`.
4. After the outer loop, `nums` is sorted ascending, which is exactly 0s then 1s then 2s.

## Python Code

```python
from typing import List


class BruteForceSolution:
    def sortColors(self, nums: List[int]) -> None:
        n = len(nums)
        for i in range(n):
            smallest = i
            for j in range(i + 1, n):
                if nums[j] < nums[smallest]:
                    smallest = j
            nums[i], nums[smallest] = nums[smallest], nums[i]
```

## Time Complexity

The outer loop runs `n` times; for a fixed `i` the inner scan runs `n - 1 - i` times. Summing
gives `(n-1) + (n-2) + ... + 0 = n(n-1)/2` comparisons, so **O(n²)** — about `45,000`
comparisons at `n = 300`, which runs instantly. It is also `Θ(n²)` regardless of input: there
is no early exit and no best case.

## Space Complexity

**O(1)** auxiliary, and it is genuinely in place. Two loop indices and a running minimum.

## Why This Approach Is Too Slow / Not Ideal

It passes. Saying otherwise would be dishonest, and an interviewer will notice. The real
objections are about wasted information, and they are what motivate everything that follows:

The inner loop spends `n - i` comparisons answering "what is the smallest value in the
suffix?" — a question whose answer is almost free here. With a three-symbol alphabet the
smallest remaining value is `0` if any `0` remains, otherwise `1`, otherwise `2`. There are
only three possible answers, and the scan is burning linear work to discover one of three
things, `n` times over.

Put in information terms: each comparison between two elements of a 3-symbol alphabet yields at
most `log2(3) ≈ 1.58` bits, and most yield **zero** because the two elements are equal — with
only three distinct values, ties are the common case. Selection sort is running a
comparison-based search over data where comparisons are nearly worthless. The fix is to stop
comparing elements to each other and start branching on their values.

And of course O(n²) does not survive the obvious "what if `n` were `10^6`?" question, while
both improved versions do.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The suffix scan. Position `i`'s scan reads `nums[i..n-1]`; position `i+1`'s scan reads
`nums[i+1..n-1]` — the same elements again, with nothing remembered from the previous pass. And
each pass rediscovers a fact ("there is still a 0 left") that the previous pass already
established.

## What information do I wish I had?

Two wishes, and they lead to two different algorithms. It is worth walking through both,
because the first one is genuinely good and the second is what the follow-up is asking for.

> **Wish 1:** "I wish I knew how many 0s, 1s and 2s there are, so I could just write the
> answer out."

That wish costs one pass to satisfy — count the three values — and then one more pass to write
`counts[0]` zeros, `counts[1]` ones and `counts[2]` twos back over the array. Two passes, O(n)
time, O(1) space (three counters). This is **counting sort**, and it is already a complete,
optimal-in-time answer to the stated problem. Do not skip past it in an interview; state it,
give its complexity, and then say why you are going further.

> **Wish 2:** "I wish that, the first time I look at an element, I could send it straight to
> its final region — so I never need a second pass."

This is the harder wish and the one the follow-up is about. To grant it, I need somewhere for
each of the three colours to go at the moment I identify it, and I need those destinations to
be maintained as I go.

## What data structure or technique provides that?

**A three-way partition maintained by three indices, carving the array into four zones:**

```
[ 0 0 0 0 | 1 1 1 | ? ? ? ? ? ? | 2 2 2 ]
           ^       ^             ^
          low     mid           high+1
```

- `nums[0:low]` — settled 0s
- `nums[low:mid]` — settled 1s
- `nums[mid:high+1]` — **unexplored**
- `nums[high+1:n]` — settled 2s

`mid` is the read head: it walks through the unexplored band and dispatches whatever it finds.
A `0` goes to the front (swap with `nums[low]`), a `2` goes to the back (swap with
`nums[high]`), a `1` is already where it belongs and only needs `mid` to step over it.

No extra memory is needed because the destinations are *inside the array* — the 0-region and
1-region boundaries move right, the 2-region boundary moves left, and the unexplored band in
between shrinks to nothing.

## What complexity does that remove?

It removes both the quadratic scan and the second pass at once.

- Against selection sort: **O(n²) → O(n)**, because each iteration classifies one element with
  a constant number of value tests rather than scanning a suffix.
- Against counting sort: **two passes → one**, because each element is dispatched to its final
  region at first sight rather than being counted and then rewritten.

Space stays O(1) in both comparisons. The one-pass version is not asymptotically better than
counting sort — both are O(n) time and O(1) space — so be precise about what it buys: a single
traversal, which matters when the data is streamed, when the array does not fit in cache, or
when the elements are large objects you would rather move than re-derive.

---

# 7. Optimal Approach

## Core Idea

Walk `mid` from left to right through the unexplored band, keeping the four zones above intact
at every step:

- `nums[mid] == 0` → swap it with `nums[low]`, then advance **both** `low` and `mid`.
- `nums[mid] == 1` → it is already in the right zone; advance `mid` only.
- `nums[mid] == 2` → swap it with `nums[high]`, then retreat `high`. **Do not advance `mid`.**

Stop when `mid > high`, i.e. when the unexplored band is empty.

## Why This Works

Every element ends up in exactly one settled region, and the settled regions are laid out in
the order 0s, 1s, 2s by construction. Since the loop only ends when the unexplored band is
empty, and the three settled regions tile the whole array, the array is sorted.

The interesting content is not *that* it works but *why the two swap branches behave
differently*, which is the next subsection.

## Invariant

At the top of every iteration of the loop:

1. `nums[0:low]` contains only `0`s.
2. `nums[low:mid]` contains only `1`s.
3. `nums[high+1:n]` contains only `2`s.
4. `nums[mid:high+1]` has never been examined.
5. `low <= mid` and `mid <= high + 1`.

**Initialisation.** `low = mid = 0` and `high = n - 1` makes zones 1, 2 and 3 empty (vacuously
true) and zone 4 the whole array. Invariant holds.

**Preservation, case `nums[mid] == 0`.** We swap `nums[low]` and `nums[mid]`, then advance both.
Two sub-cases, and both must be checked:

- *`low == mid`* (the 1-region is empty). The swap is a no-op. The `0` at position `mid` is
  absorbed into the 0-region by `low += 1`, and `mid += 1` keeps `low == mid`, so the 1-region
  stays empty. Invariant holds.
- *`low < mid`* (the 1-region is non-empty). By invariant 2, `nums[low]` is a `1`. After the
  swap, position `low` holds the `0` — correct for the 0-region — and position `mid` holds that
  displaced `1`. Advancing `low` extends the 0-region over the new `0`; advancing `mid` extends
  the 1-region over the `1` that just landed at `mid`. The 1-region has slid one place right
  with its length unchanged, and every element in it is still a `1`. Invariant holds.

  **This is why advancing `mid` here is safe: the value that lands at `mid` is known to be a
  `1`.** We are not skipping an unexamined element — we are stepping over an element whose
  value we deduced from invariant 2.

**Preservation, case `nums[mid] == 1`.** The element already satisfies the 1-region's
condition. `mid += 1` extends zone 2 by one and shrinks zone 4 by one. Invariant holds.

**Preservation, case `nums[mid] == 2`.** We swap `nums[mid]` with `nums[high]`, then `high -= 1`.
Position `high` now holds a `2`, so decrementing `high` correctly extends the 2-region
leftwards. But the value swapped *into* position `mid` came out of `nums[high]`, which by
invariant 4 **has never been examined** — it may be a `0`, a `1` or another `2`.

**So `mid` must not advance.** If it did, an unexamined value would be silently absorbed into
the 1-region, breaking invariant 2. Concretely, on `nums = [1, 2, 0]`: at `mid = 1` we swap the
`2` with the `0` at `high = 2`, giving `[1, 0, 2]` and `high = 1`. If `mid` advanced to 2 it
would exceed `high`, the loop would end, and the `0` would be stranded at index 1 —
output `[1, 0, 2]`. Leaving `mid` alone makes the next iteration re-read position 1, see the
`0`, and route it to the front.

**Termination.** Every iteration either increments `mid` or decrements `high`, so the size of
the unexplored band, `high - mid + 1`, strictly decreases by exactly one per iteration. It
starts at `n` and the loop guard is `mid <= high`, so the loop body runs **at most `n` times**
and always terminates.

**At exit,** `mid = high + 1`, so zone 4 is empty and the three settled zones partition the
array as `0`s, then `1`s, then `2`s — which is the required output.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `low = 0`, `mid = 0`, `high = len(nums) - 1`.
2. While `mid <= high` — the `<=` matters: when `mid == high` there is still one unexamined
   element, and it is often the one that decides the answer.
3. Look at `nums[mid]`:
   - **If it is 0:** swap `nums[low]` and `nums[mid]`; then `low += 1` and `mid += 1`.
   - **If it is 1:** `mid += 1`, nothing else.
   - **If it is 2:** swap `nums[mid]` and `nums[high]`; then `high -= 1`, and **leave `mid`
     unchanged**.
4. When the loop ends, `nums` is sorted. Return nothing — the mutation is the result.

Two rules carry the whole algorithm and are worth writing on the whiteboard next to the code:
**`mid <= high`, not `<`**, and **never advance `mid` in the `2` branch**.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def sortColors(self, nums: List[int]) -> None:
        low = 0                    # nums[:low] is all 0s
        mid = 0                    # nums[low:mid] is all 1s; nums[mid:high+1] is unexamined
        high = len(nums) - 1       # nums[high+1:] is all 2s

        while mid <= high:
            if nums[mid] == 0:
                nums[low], nums[mid] = nums[mid], nums[low]
                low += 1
                mid += 1
            elif nums[mid] == 1:
                mid += 1
            else:
                nums[mid], nums[high] = nums[high], nums[mid]
                high -= 1
                # Deliberately do NOT advance mid: the value pulled in from `high`
                # came out of the unexamined region and has not been looked at yet.
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n), and it is genuinely one pass.**

Derive it from the unexplored band rather than from the loop shape. Define `remaining =
high - mid + 1`. Every branch of the `if` either increments `mid` or decrements `high` — never
neither — so `remaining` falls by exactly 1 per iteration. It starts at `n` and the loop runs
while `remaining >= 1`, so the body executes **at most `n` times**. Each execution does two or
three integer comparisons and at most one swap, all O(1).

The bound is tight: an array of all `1`s runs exactly `n` iterations (each advancing `mid`),
and an array of all `2`s also runs exactly `n` (each retreating `high`).

Writes: at most one swap per iteration, so at most `2n` element writes — and often far fewer,
since the `1` branch writes nothing at all. Compare with counting sort, which always performs
exactly `n` writes. Neither dominates; which is cheaper depends on the input.

## Space Complexity

**O(1)**. Three integer indices. No recursion, no auxiliary array, no copy of the input. The
`0`s and `2`s are moved into their regions by swapping within `nums`, which is what makes the
constant-space claim honest rather than nominal.

## A note on the standard complexity floor

The `Ω(n log n)` comparison-sort lower bound does **not** apply here, and it is worth being
able to say why. That bound is proved in the decision-tree model, where the only permitted
operation is comparing two array elements. This algorithm never compares two array elements to
each other — it tests each element against the *constants* `0` and `1`. That extra power is
exactly what the fixed three-symbol alphabet grants, and it is what allows linear time.

---

# 11. Why Is This Optimal?

**Time: yes, up to constant factors.** Any correct algorithm must read every element. If it
never read `nums[m]`, an adversary could change `nums[m]` from `0` to `2` — the correct output
array changes, but the algorithm's behaviour cannot, since it never observed the difference.
So `Ω(n)` reads are necessary, and this is `O(n)`.

**Space: O(1) is the floor**, trivially — you cannot use less than constant extra space, and
this uses three integers.

**Passes: one is the floor** for any algorithm that must write the sorted result, since it must
at minimum read every element once.

So all three of the resources the problem cares about are simultaneously at their lower bounds.
That is stronger than usual, and it is why this specific algorithm — rather than counting sort
— is the canonical answer despite the two having identical asymptotics: counting sort matches
the time and space bounds but not the pass bound.

The tradeoff to name, so the claim is not overstated: **this algorithm is not stable.** Equal
elements can be reordered relative to each other, because the `2` branch flings elements across
the array. For plain integers that is invisible. For objects keyed by colour it is a real
regression, and counting sort — or a stable variant that copies into a second array — would be
the correct choice instead. "Optimal" here means optimal in time, space and passes, not optimal
in every respect.

---

# 12. Correctness Reasoning

**It never loses or duplicates an element.** The only operation that changes the array is a
swap of two positions, which is a permutation. So the output is always a rearrangement of the
input — the multiset of values is preserved by construction, with no counting argument needed.

**It never mis-files an element.** By the case analysis in section 7, each of the three
branches preserves invariants 1–3. An element enters the 0-region only when it was observed to
be `0`; enters the 1-region only when it was observed to be `1` (either directly at `mid`, or
as the displaced `1` from `nums[low]`, whose value is guaranteed by invariant 2); and enters
the 2-region only when it was observed to be `2`.

**It examines everything.** The unexplored band shrinks by exactly one per iteration and the
loop only exits when it is empty, so every index passes through `mid` or through `high` and is
classified. The `mid <= high` guard is what makes this true at the last element: when
`mid == high` the band still holds one element, and a strict `<` would exit leaving it
unclassified. On `nums = [2, 0, 1]` that produces `[1, 0, 2]`.

**The output ordering is correct.** At exit, `nums = [0-region][1-region][2-region]` reading
left to right, because the regions are defined by index ranges `[0, low)`, `[low, mid)` and
`[high+1, n)` with `mid == high + 1`. Those three ranges are adjacent and cover `[0, n)`.

**Termination** is the strictly-decreasing `high - mid + 1` argument from section 7, bounding
the loop at `n` iterations.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `n = 1` | `[2]` | `while mid < high` never runs, leaving the single element untouched | `mid = high = 0` satisfies `mid <= high`, so the element is classified |
| Last element unexamined | `[2, 0, 1]` | Strict `mid < high` exits one step early, giving `[1, 0, 2]` | `<=` runs the final iteration and routes the `0` to the front |
| Unexamined value pulled in from the right | `[1, 2, 0]` | Advancing `mid` after the `high` swap strands the `0`, giving `[1, 0, 2]` | `mid` stays put, so the incoming `0` is re-read on the next iteration |
| Already sorted | `[0, 0, 1, 1, 2, 2]` | Swaps that scramble a correct array | The `0` branch self-swaps while `low == mid`; the `1` branch writes nothing |
| Exactly reversed | `[2, 2, 1, 1, 0, 0]` | Off-by-one on `high` leaving a `2` stranded at the boundary | Each `2` retreats `high` before anything else is read from there |
| A colour missing entirely | `[2, 0, 2, 0]` (no 1s) | Assuming the middle region is non-empty | `low == mid` throughout, so the 1-region simply stays empty |
| All values equal | `[1, 1, 1, 1]` / `[2, 2, 2, 2]` | An infinite loop when no pointer moves | Every branch moves `mid` or `high`, so the band always shrinks |
| Maximum size | `n = 300`, random | Nothing asymptotic — but an O(n²) fallback hides here | One pass of at most 300 iterations |

---

# 14. Dry Run the Optimal Solution

`nums = [2, 0, 2, 1, 1, 0]` (official example 1)

| step | low | mid | high | `nums[mid]` | array before the step | action |
| ---: | --: | --: | ---: | ----------: | --------------------- | ------ |
| 1 | 0 | 0 | 5 | 2 | `[2,0,2,1,1,0]` | swap `mid`↔`high` → `[0,0,2,1,1,2]`, `high = 4`, **`mid` unchanged** |
| 2 | 0 | 0 | 4 | 0 | `[0,0,2,1,1,2]` | swap `low`↔`mid` (self-swap), `low = 1`, `mid = 1` |
| 3 | 1 | 1 | 4 | 0 | `[0,0,2,1,1,2]` | swap `low`↔`mid` (self-swap), `low = 2`, `mid = 2` |
| 4 | 2 | 2 | 4 | 2 | `[0,0,2,1,1,2]` | swap `mid`↔`high` → `[0,0,1,1,2,2]`, `high = 3`, **`mid` unchanged** |
| 5 | 2 | 2 | 3 | 1 | `[0,0,1,1,2,2]` | `mid = 3` |
| 6 | 2 | 3 | 3 | 1 | `[0,0,1,1,2,2]` | `mid = 4` |
| — | 2 | 4 | 3 | — | `[0,0,1,1,2,2]` | `mid > high`, exit |

Result: `[0, 0, 1, 1, 2, 2]`. Note steps 1 and 4: after each `2` swap, `mid` stays where it is
and the *same index* is re-read on the next line. Step 2 re-reads what step 1 pulled in — and
it was a `0`, which is precisely the value that would have been lost had `mid` advanced.

The three-element trace that exposes the loop-guard bug — `nums = [2, 0, 1]`:

| step | low | mid | high | `nums[mid]` | action |
| ---: | --: | --: | ---: | ----------: | ------ |
| 1 | 0 | 0 | 2 | 2 | swap `mid`↔`high` → `[1,0,2]`, `high = 1` |
| 2 | 0 | 0 | 1 | 1 | `mid = 1` |
| 3 | 0 | 1 | 1 | 0 | swap `low`↔`mid` → `[0,1,2]`, `low = 1`, `mid = 2` → exit |

With `while mid < high`, step 3 never runs and the function returns `[1, 0, 2]`.

---

# 15. How I Would Explain This While Coding

> "There are only three distinct values, so I don't need a comparison sort — I can branch on
> the value directly, which puts me outside the `n log n` lower bound. The two-pass version is
> to count the three colours and rewrite the array; that's already O(n) time and O(1) space.
> The follow-up wants one pass, so I'll do a three-way partition instead.
>
> I'm keeping three pointers that carve the array into four zones: everything before `low` is
> a confirmed 0, from `low` to `mid` is confirmed 1s, from `mid` to `high` is unexamined, and
> everything after `high` is confirmed 2s. `mid` is my read head.
>
> If I read a 0, I swap it down to `low` and advance both `low` and `mid`. Advancing `mid` is
> safe because the thing I swapped back was either the same element — when `low` and `mid`
> coincide — or a 1 from the middle region, and either way I know what it is.
>
> If I read a 1 it's already in the right zone, so I just step over it.
>
> If I read a 2, I swap it out to `high` and pull `high` in. And here's the important part:
> I do **not** advance `mid`, because the thing I just pulled in came from the unexamined
> region — I've never looked at it, it could be anything. I have to re-read that same slot next
> iteration. That's the bug everyone hits.
>
> The loop condition is `mid <= high`, not less-than, because when they're equal there's still
> one unexamined element sitting there.
>
> Every iteration either pushes `mid` up or pulls `high` down, so the unexamined band shrinks
> by one each time — at most `n` iterations, O(n) time, O(1) space, one pass. It's not stable,
> which doesn't matter for bare integers but would if these were objects."

---

# 16. How I Should Code It in an Interview

1. Draw the four zones first and label the three pointers on the drawing. Everything else falls
   out of the picture, and having it on the board means you can point at it while debugging.
2. `low = 0`, `mid = 0`, `high = len(nums) - 1`. Note out loud that `low` and `mid` start
   together because both the 0-region and the 1-region begin empty.
3. `while mid <= high:` — say why it is `<=` **as you type it**.
4. Handle the branches in the order `0`, `1`, `2`. Putting the `2` case in the `else` is
   deliberate: it is the branch with the special rule, and having it last keeps the comment
   about not advancing `mid` right next to the `high -= 1`.
5. Write the "do not advance mid" comment into the code. It is the one comment in this function
   that earns its place.
6. Do not return anything. If you find yourself writing `return nums`, you have misread the
   contract.

The order-of-operations traps that actually bite here:

> **Do not advance `mid` after swapping with `high`.** The incoming element is unexamined.
> Counterexample: `[1, 2, 0]` becomes `[1, 0, 2]` instead of `[0, 1, 2]`. This is *the* bug of
> this problem.

> **`while mid <= high`, not `mid < high`.** The element at `mid == high` is still unexamined.
> Counterexample: `[2, 0, 1]` becomes `[1, 0, 2]`.

> **Both bugs silently pass official example 1**, and the `mid`-advance bug passes official
> example 2 as well. `[2, 0, 2, 1, 1, 0]` sorts correctly under either mistake, and `[2, 0, 1]`
> sorts correctly under the `mid`-advance mistake — so a submission carrying that bug matches
> every output printed in the problem statement. That is why section 17 leads with the
> three-element rotations rather than with the samples.

> **Swap first, then move the pointer.** Writing `low += 1` before the swap swaps into the
> wrong slot. Python's tuple-swap idiom makes the correct version a single line, so there is no
> temp-variable ordering hazard, but the *pointer* ordering hazard is still real.

> **In the `0` branch, `mid` advances too.** Forgetting it means the same `0` is read forever
> once `low` and `mid` separate — an infinite loop. Advancing `low` alone is not enough.

> **Do not "optimise" the self-swap away** with an `if low != mid` guard unless asked. It costs
> a branch to save two writes and it gives you one more place to get the index wrong.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 2, 0]
Expected: [0, 1, 2]
The "do not advance mid" test. A version that advances mid after the high swap returns
[1, 0, 2]. That bug reproduces BOTH official examples correctly, so this is the only
test in the set that catches it. Mandatory.
```

```text
nums = [2, 0, 1]
Expected: [0, 1, 2]
The loop-guard test. `while mid < high` returns [1, 0, 2]. This one is official example 2,
which is the single sample that does any real work.
```

```text
nums = [2]
Expected: [2]
Minimum input, n = 1. Catches a loop that never executes because mid == high on entry,
and any code that assumes at least two elements.
```

```text
nums = [0, 0, 1, 1, 2, 2]
Expected: [0, 0, 1, 1, 2, 2]
Already sorted. Catches swaps that damage a correct array and confirms the self-swap
path when low == mid is harmless.
```

```text
nums = [2, 2, 1, 1, 0, 0]
Expected: [0, 0, 1, 1, 2, 2]
Exactly reversed — the maximum-movement case. Catches an off-by-one on `high` and any
pointer that fails to move, which would hang.
```

```text
nums = [2, 0, 2, 0]
Expected: [0, 0, 2, 2]
A colour missing entirely (no 1s), so the middle region stays empty for the whole run.
Catches code that assumes low < mid.
```

---

# 18. Common Interview Mistakes

- **Advancing `mid` after swapping with `high`.** The dominant bug in this problem. The
  incoming element came from the unexamined band; skipping it drops a `0` into the middle of
  the array. Fails on `[1, 2, 0]`.
- **Writing `while mid < high`.** Leaves the final element unclassified. Fails on `[2, 0, 1]`.
- **Testing only the official examples.** The `mid`-advance bug reproduces *both* published
  outputs exactly — `[2, 0, 2, 1, 1, 0] → [0, 0, 1, 1, 2, 2]` and `[2, 0, 1] → [0, 1, 2]` —
  and is only caught by `[1, 2, 0]`. The loop-guard bug reproduces example 1 and is caught by
  example 2. So the samples give you no coverage at all against the harder of the two defects,
  which is exactly why the three-element rotations belong in your own test list.
- **Returning the array.** The signature returns `None`; LeetCode reads the mutated argument.
  Equally fatal: `nums = sorted(nums)`, which rebinds the local name and mutates nothing.
- **Calling `nums.sort()` or `sorted()`** — explicitly banned. Also worth avoiding
  `nums[:] = sorted(nums)`, which is the same violation wearing a disguise.
- **Trying to do it with two pointers.** Three destinations need three boundaries. Attempting a
  quicksort-style two-way partition on `< 1` and `>= 1` leaves the 1s and 2s intermixed and
  needs a second partition — which is two passes again.
- **Forgetting `low += 1` or `mid += 1` in the `0` branch**, producing an infinite loop as soon
  as `low` and `mid` separate.
- **Claiming the algorithm is stable.** It is not — the `2` branch moves elements across
  arbitrary distances. Say so; volunteering the limitation is worth more than hoping nobody
  asks.
- **Overcomplicating the invariant while explaining.** The four-zone picture with the boundary
  indices written on it is the entire proof. Draw it, do not narrate it in prose.

---

# 19. Pattern Recognition

## Main Pattern

**Dutch National Flag — one-pass three-way partition**, maintaining three grown-from-the-edges
regions plus a shrinking unexplored band, with the read head deliberately *not* advancing after
a swap with the far end.

## What clues should make me think of it?

- The number of **distinct output categories is small and fixed** — two, three, sometimes `k`
  for tiny `k`. The moment you can enumerate the categories, partitioning beats sorting.
- The requirement is **in place** and **constant extra space**, so you cannot bucket into
  lists.
- The requirement is **one pass**, which rules out count-then-rewrite.
- More generally: whenever you are asked to *group* rather than to *order*, and the grouping
  key takes few values.
- The two-category version of the same clue — "move all the zeros to the end", "partition
  around a pivot", "move all even numbers before odd ones" — is the two-pointer partition, and
  it is the same machine with one fewer region.

## When should I NOT use this pattern?

- **When stability matters.** DNF reorders equal elements. If the array holds records keyed by
  colour and you must preserve their original relative order, use counting sort into a second
  array (O(n) extra space) or a stable partition.
- **When the key alphabet is large.** With `k` distinct values you would need `k + 1` pointers
  and the code becomes unmanageable past three or four. Counting sort handles arbitrary `k` in
  `O(n + k)` and is the right answer there.
- **When the keys are not known in advance.** The branches compare against the literal
  constants `0` and `1`. If the boundaries are data-dependent you need a pivot, which turns
  this into quicksort's partition step rather than a standalone sort.
- **When a second pass is free.** If you are already touching the data twice for other reasons,
  counting sort is simpler to write and simpler to get right.

## Related pattern

**Three-way quicksort partition (`quicksort with fat pivot`).** This is the same routine with
the constants `0`/`1` replaced by comparisons against a pivot: `< pivot`, `== pivot`,
`> pivot`. It is what makes quicksort robust on arrays with many duplicate keys, which is
exactly the input that makes a naive two-way partition degrade to `O(n²)`. Recognising Sort
Colors as "the partition step with the pivot hard-coded to 1" is what makes that connection
usable. The two-pointer, two-region cousins are **Move Zeroes (#57)** and
**Remove Duplicates from Sorted Array (#21)**.

---

# 20. Interview Follow-Ups

**"What if there were `k` colours instead of 3?"**
DNF does not scale — you would need `k + 1` boundaries and the branch logic becomes hopeless.
Counting sort is the right answer: one pass to build `counts` of length `k`, one pass to
rewrite. `O(n + k)` time, `O(k)` space. For `k` bounded by a constant that is still O(n) time
and O(1) space; for `k` comparable to `n` it is still linear. If you additionally need one pass
and constant space with large `k`, you are out of luck — that combination is what makes `k = 3`
special.

**"Make it stable."**
The one-pass version cannot be, since it moves elements across the array. Counting sort *can*
be made stable, but only by writing into a second array of size `n` (compute prefix sums of the
counts, then place elements from right to left). So stability costs you the constant-space
guarantee. State the tradeoff rather than trying to have both.

**"The elements are large objects tagged with a colour."**
Nothing about the algorithm changes — it only ever swaps whole elements — but the cost model
does. Now the `2n`-writes bound matters, and you would compare it against counting sort's
`n` writes on the actual input distribution. On mostly-`1` data DNF writes almost nothing;
on mostly-`2` data it writes a lot.

**"Minimise the number of writes."**
Add an `if low != mid` guard around the first swap to skip self-swaps, and note that the `1`
branch already writes nothing. In the limit, "minimum writes" means only moving elements that
are out of place, which is a different (cycle-decomposition) problem.

**"Can you do it without swaps — just overwrites?"**
Yes, and it is a neat trick: keep three write pointers `i`, `j`, `k` for the next 0, 1 and 2
slot, and for each value write the appropriate trailing 2, 1 and 0 markers. It is one pass and
constant space but performs more writes and is much easier to get wrong. The counting version
is the clean overwrite-based answer.

**"How does this relate to quicksort?"**
It *is* quicksort's three-way partition with the pivot fixed at 1. That is why it is the
standard fix for quicksort's quadratic blowup on inputs with many equal keys — the classic
Bentley–McIlroy problem.

**"What if the array is already almost sorted?"**
DNF does not exploit that; it always makes exactly `n` iterations. If near-sortedness were
common and worth exploiting, insertion sort is `O(n + inversions)` — but with only three
distinct values, "almost sorted" is not a meaningful savings, since the linear pass is already
the floor.

---

# 21. Alternative Optimal Approach

**Counting sort, in two passes.**

Since the values are `0`, `1` and `2`, three counters describe the array completely. Count
them, then overwrite the array with that many of each in order:

```python
from typing import List


class CountingSortSolution:
    def sortColors(self, nums: List[int]) -> None:
        counts = [0, 0, 0]
        for value in nums:
            counts[value] += 1

        index = 0
        for color in range(3):
            for _ in range(counts[color]):
                nums[index] = color
                index += 1
```

- **Time: O(n).** The first loop is `n` iterations; the second writes each of the `n` positions
  exactly once, since `counts[0] + counts[1] + counts[2] == n`. So `2n` element accesses total.
- **Space: O(1).** A three-element list whose size does not depend on `n`.
- **Passes: two.** This is the only thing it loses on, and it is the only thing the follow-up
  is asking about.

**When each is the right answer.** Counting sort is shorter, essentially impossible to get
wrong, generalises immediately to `k` colours, and performs exactly `n` writes regardless of
input. It is what you should write in production. The three-pointer partition is what you
should write in an interview that asks the follow-up, and it is the one that generalises to
quicksort's partition step rather than to bucketing.

The honest framing to offer: "counting sort answers the stated problem optimally in time and
space; the three-pointer version additionally answers the one-pass follow-up, and it is not
stable, which counting sort could be made to be at the cost of `O(n)` extra space."

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Dutch National Flag — one-pass three-way partition, three pointers
**Brute Force:** Hand-written selection sort (library sort is banned)
**Brute Time:** O(n²) — `n(n-1)/2` comparisons; passes at `n = 300`, which is why the
follow-up, not the constraints, is the real test
**Bottleneck:** The suffix scan burns linear work to learn one of only three possible answers,
and most element-to-element comparisons are ties carrying zero information
**Key Insight:** With three distinct keys you can branch on the value instead of comparing
elements, which escapes the `n log n` bound; three destinations means three regions carved
in place, with an unexplored band in the middle
**Optimal Algorithm:** `low = mid = 0`, `high = n-1`; while `mid <= high`: `0` → swap
`low`↔`mid`, `low++`, `mid++`; `1` → `mid++`; `2` → swap `mid`↔`high`, `high--`, **`mid`
unchanged**
**Optimal Time:** O(n) — the unexplored band shrinks by exactly one per iteration, so at most
`n` iterations
**Optimal Space:** O(1) — three indices, truly in place
**Invariant:** `nums[:low]` all 0s, `nums[low:mid]` all 1s, `nums[mid:high+1]` unexamined,
`nums[high+1:]` all 2s
**Main Edge Case:** `[2, 0, 1]` — with `mid < high` the last element is never examined
**Main Coding Trap:** Do **not** advance `mid` after swapping with `high` — the incoming value
is unexamined; `[1, 2, 0]` exposes it. Both traps pass official example 1.

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files,
no notebooks. Searching by title, by the LeetCode slug (`sort-colors`), by problem number 75,
by "dutch national flag" and by the normalised filename found nothing to audit.

If an implementation appears here later, five checks settle it: (a) does it mutate `nums` and
return `None`, rather than returning a new list; (b) does it avoid `sorted()` / `list.sort()`
in any form, including `nums[:] = sorted(nums)`; (c) does it leave `mid` unchanged in the `2`
branch — test it on `[1, 2, 0]`; (d) is the loop guard `mid <= high` — test it on `[2, 0, 1]`;
(e) is it a single pass, or is it counting sort in disguise, which is correct but does not
answer the follow-up.
