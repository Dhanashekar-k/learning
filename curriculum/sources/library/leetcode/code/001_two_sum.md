# Two Sum

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/two-sum
**Topics:** Array, Hash Table
**Main Pattern:** Hash Map (complement lookup)
**CSV Position:** 1
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an integer array `nums` and an integer `target`. We must return the **indices**
of the two entries that add up to `target`.

Details that actually matter:

- We return **indices**, not values. That kills the "just sort it" reflex — sorting destroys
  the original positions unless we carry them along.
- Exactly one valid answer is guaranteed. So we never have to decide between two answers, and
  we never have to handle "no answer".
- We may not use the same element twice. `nums = [3, 2, 4], target = 6` must return `[1, 2]`,
  not `[0, 0]`. The two indices must be different; the two *values* may be equal.
- The array is **not sorted** and may contain negatives and duplicates.
- Constraints: `2 <= len(nums) <= 10^4`, `-10^9 <= nums[i], target <= 10^9`.

What makes it (slightly) hard: the obvious solution asks "for this number, does its partner
exist somewhere else in the array?" and answering that question naively costs a full scan.
The difficulty is recognising that this repeated *search* is the thing to optimise.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the problem in your own words, emphasising **indices** and **one answer guaranteed**.
2. Confirm the assumptions that change the code: can values repeat? can they be negative?
   is the array sorted?
3. Walk one tiny example by hand.
4. Name the brute force and its cost *before* you optimise. Interviewers want to see that you
   can produce a correct baseline and then measure it.

Something you could actually say:

> "So I've got an unsorted array and a target, and I need the positions of the two numbers
> that sum to the target — positions, not values, which matters because I can't just sort.
> There's exactly one answer, so I don't need a tie-break rule or a 'not found' case. Let me
> try `[2, 7, 11, 15]` with target 9 — 2 and 7 are at indices 0 and 1, so `[0, 1]`.
> The straightforward thing is to check every pair, which is O(n²). Let me start there and
> then see what work I'm repeating."

---

# 3. Clarifying Questions

- Can the same index be used twice? (Standard answer: no.)
- Is exactly one solution guaranteed, or should I handle zero / multiple?
- Can values be negative or zero?
- Can the array contain duplicate values?
- Does the order of the two returned indices matter?
- Roughly how large can `nums` get?

Do **not** ask whether the array is sorted *and* then ignore the answer — here it is not
sorted, and that single fact is what rules out the two-pointer solution.

**Which constraints decide the algorithm:** `n` up to `10^4` means O(n²) is about 10⁸
comparisons — borderline-to-too-slow in Python, and clearly the wrong answer to give in an
interview. Values up to `10^9` in magnitude rule out any "index by value" array; we need a
hash map, not a bucket array. Negatives are allowed, so no assumptions about sums growing
monotonically.

---

# 4. What Should I Notice?

### "Two numbers that add up to target"

Once you fix one number `x`, the other one is completely determined: it must be
`target - x`. There is nothing to search *over* — there is one specific value to search *for*.
That reframing is the whole problem. It turns "find a pair" into "test membership of a
single known value", and membership testing is exactly what a hash set/map does in O(1).

### "Return indices"

We need to recover the position of the partner, not just know it exists. So a **set** is not
enough — we need a **map** from value → index.

### The array is unsorted

If it were sorted, two pointers from both ends would give O(n) time and O(1) extra space
(that is literally problem #23 in this list, *Two Sum II*). It is not sorted, and sorting
costs O(n log n) *plus* index bookkeeping — so hashing wins.

### Values up to 10⁹ in magnitude

Rules out "use the value as an array index" counting tricks. Hash map, not bucket array.

---

# 5. Brute-Force Approach

## Intuition

The answer is a pair. Enumerate every pair and test it. Nothing to be clever about: for each
`i`, look at every `j > i` and check `nums[i] + nums[j] == target`. Starting `j` at `i + 1`
(rather than 0) both avoids pairing an element with itself and avoids testing each pair twice.

## Algorithm

1. For `i` from `0` to `n - 1`:
2. &nbsp;&nbsp;For `j` from `i + 1` to `n - 1`:
3. &nbsp;&nbsp;&nbsp;&nbsp;If `nums[i] + nums[j] == target`, return `[i, j]`.
4. Return `[]` (unreachable given the guarantee, but keeps the function total).

## Python Code

```python
from typing import List


class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        n = len(nums)
        for i in range(n):
            for j in range(i + 1, n):
                if nums[i] + nums[j] == target:
                    return [i, j]
        return []
```

## Time Complexity

The outer loop fixes `i` and runs `n` times. For a given `i`, the inner loop runs `n - 1 - i`
times. Summing over all `i` gives `(n-1) + (n-2) + ... + 1 + 0 = n(n-1)/2` pairs. Each pair
costs one addition and one comparison, so the work grows like `n²/2`, i.e. **O(n²)**. With
`n = 10^4` that is about 5×10⁷ iterations of a Python loop — seconds, not milliseconds.

## Space Complexity

**O(1)** auxiliary. We allocate two loop variables and the two-element result list; nothing
scales with `n`.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is very specific: **for every `i` we re-scan the entire suffix of the array
looking for one value.** Index 0's scan looks at `nums[1..n-1]`; index 1's scan looks at
`nums[2..n-1]` — largely the same elements, examined again, with no memory of what the
previous scan learned. We are answering the question "does value `v` appear in this array?"
`n` separate times, from scratch, at O(n) each.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The inner loop is a **linear search for one specific value**, `target - nums[i]`. It is run
once per outer index, and each run costs O(n). Every run walks over elements that earlier
runs already walked over. Nothing is retained between runs.

## What information do I wish I had?

> "When I'm standing at index `i`, I wish I could ask in O(1): *has the value
> `target - nums[i]` already appeared to my left, and if so, at which index?*"

Note the phrasing "to my left". That is deliberate, and it is what makes a single pass legal:
every pair `(i, j)` with `i < j` gets considered exactly once — at the moment we reach `j` and
look backwards. We do not need to look forward at all.

## What data structure or technique provides that?

A **hash map from value → index**, built incrementally as we scan. Python's `dict` gives
expected O(1) insert and O(1) lookup by hashing the key rather than comparing it against
every stored key.

Why a map and not a set: a set answers "does this value exist?" but we must return the
partner's **index**, so we store `value -> index`.

Why not sorting + two pointers: sorting is O(n log n) and scrambles the indices, so we would
need to sort `(value, index)` pairs and then map back. That is strictly more work and more
code than the hash map, and it is slower asymptotically.

## What complexity does that remove?

It removes the entire inner loop. Each of the `n` outer steps now does one O(1) lookup and one
O(1) insert instead of an O(n) scan. Total work goes from `n × O(n)` to `n × O(1)`:
**O(n²) → O(n)**, at the cost of **O(1) → O(n)** space. This is the classic
time-for-space trade, and it is the point of the problem.

---

# 7. Optimal Approach

## Core Idea

Scan left to right. At each index `j`, compute the complement `target - nums[j]` and ask the
map whether that value has already been seen. If yes, we have found the pair and can return
immediately. If no, record `nums[j] -> j` so that some future index can find *us*.

## Why This Works

Any valid answer is a pair of indices `i < j`. When the scan reaches `j`, index `i` has
already been processed, so `nums[i]` is in the map. The lookup for `target - nums[j] = nums[i]`
therefore succeeds. So the scan cannot pass over the answer without noticing it.

## Invariant

**Before processing index `j`, the map contains exactly the values `nums[0..j-1]`, each mapped
to an index where that value occurs.**

Two consequences fall out of that invariant:

- The lookup at `j` only ever returns an index strictly less than `j`, so `i != j` is
  automatic — an element can never be paired with itself. This is *because* we look up
  before we insert.
- If a value occurs more than once, the map holds the most recent earlier occurrence. That is
  still a valid index, so duplicates need no special handling. (`nums = [3, 3], target = 6`:
  at `j = 1` the map holds `{3: 0}`, we look up `3`, get `0`, return `[0, 1]`.)

---

# 8. Step-by-Step Optimal Algorithm

1. Create an empty dictionary `seen` that will map a value to the index where it was found.
2. Loop over the array with both index and value: `for j, x in enumerate(nums)`.
3. Compute `complement = target - x`.
4. If `complement` is a key in `seen`, we are done: return `[seen[complement], j]`.
   Put the stored index first so the result is in increasing order.
5. Otherwise, store `seen[x] = j`.
6. If the loop finishes, return `[]`. (Unreachable under the problem's guarantee, but a
   function that always returns something is easier to test.)

The ordering of steps 4 and 5 is the whole trick: **look up first, insert second.**

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        seen = {}  # value -> index of an earlier occurrence

        for j, x in enumerate(nums):
            complement = target - x
            # Look up BEFORE inserting x, so x can never pair with itself.
            if complement in seen:
                return [seen[complement], j]
            seen[x] = j

        return []
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n) expected.** The loop body runs at most `n` times. Inside it we do one subtraction,
one dictionary membership test, and at most one dictionary insert. Python dictionaries hash
the key and probe a table, which is O(1) on average, so each iteration is O(1) expected and
the total is O(n).

The honest caveat: dictionary operations are O(1) *expected*, not worst case. With
adversarially chosen keys that all collide, a hash table can degrade to O(n) per operation
and the whole algorithm to O(n²). For integer keys under normal conditions this does not
happen, and interviewers accept "expected O(n)" — but saying "expected" out loud is a mark of
precision.

## Space Complexity

**O(n)** auxiliary. In the worst case (the answer is the last pair) we insert `n - 1` entries
before returning. There is no recursion, so no stack cost. The returned two-element list is
output, not auxiliary space.

---

# 11. Why Is This Optimal?

Asymptotically, yes — with a defensible argument. Any correct algorithm must at minimum look
at every element: if it skipped `nums[k]` entirely, an adversary could change `nums[k]` to
create or destroy the unique valid pair without the algorithm noticing. So reading all `n`
elements is necessary, giving an **Ω(n) lower bound**, and this algorithm is O(n). It is
therefore optimal in time up to constant factors.

Space is *not* forced to be O(n): a sort-based solution reaches O(n log n) time with O(1)
extra space (ignoring the sort's own space and the need to keep original indices). So O(n)
time with O(1) space is not achievable by any known method here — the O(n) map is the price
of the linear time.

---

# 12. Correctness Reasoning

**It cannot miss the answer.** Let the (guaranteed) answer be `(i, j)` with `i < j`. By the
invariant in section 7, when the loop reaches `j` the map contains `nums[i] -> i'` for some
index `i'` with `nums[i'] == nums[i]` and `i' < j`. The lookup for `target - nums[j]` therefore
hits, and we return `[i', j]`. If `i' != i`, then `nums[i'] == nums[i]`, so `[i', j]` is also a
valid answer — which is fine, since any valid answer is accepted.

**It cannot return a wrong answer.** We only return when `seen[complement] = i'` exists, which
means `nums[i'] = target - nums[j]`, i.e. `nums[i'] + nums[j] = target`. And `i' < j` because
`i'` was inserted on an earlier iteration, so the two indices are distinct.

**It terminates.** The loop is a bounded `for` over `n` elements with no back-jumps.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input (n = 2) | `[1, 2], target = 3` | Loop bounds that skip the last element | `j = 1` looks up `1`, finds index 0, returns `[0, 1]` |
| Same value twice | `[3, 3], target = 6` | Returning `[0, 0]`, or a `set` that loses the index | Look-up-before-insert means the map holds `{3: 0}` when `j = 1` |
| Element equals half the target but appears once | `[3, 2, 4], target = 6` | Pairing index 0 with itself → `[0, 0]` | At `j = 0` the map is empty, so `3` cannot match itself |
| Negative values | `[-3, 4, 3, 90], target = 0` | Assuming sums grow with index; sign errors in `target - x` | Subtraction is sign-agnostic; hashing works for negatives |
| Duplicates that are not the answer | `[5, 5, 1, 2], target = 3` | Overwriting a needed index | Overwriting is safe: only the *latest* earlier index is needed, and any valid index is accepted |
| Answer at the very end | `[1, 2, 3, 4, 5, 9], target = 14` | Early `return []` inside the loop | The return only fires on a successful lookup; the loop runs to completion otherwise |
| Large magnitudes | `[10**9, -10**9], target = 0` | Overflow in a fixed-width language | Python ints are arbitrary precision — worth *saying* in a C++/Java interview, where you would use 64-bit |

---

# 14. Dry Run the Optimal Solution

`nums = [2, 7, 11, 15]`, `target = 9`

| j | nums[j] | complement | `seen` before | in seen? | action |
| - | ------: | ---------: | ------------- | -------- | ------ |
| 0 | 2 | 7 | `{}` | no | insert `2 -> 0` |
| 1 | 7 | 2 | `{2: 0}` | **yes** | return `[0, 1]` |

A case that exercises duplicates — `nums = [3, 2, 4, 3]`, `target = 6`:

| j | nums[j] | complement | `seen` before | in seen? | action |
| - | ------: | ---------: | ------------- | -------- | ------ |
| 0 | 3 | 3 | `{}` | no | insert `3 -> 0` (note: 3 did **not** match itself) |
| 1 | 2 | 4 | `{3: 0}` | no | insert `2 -> 1` |
| 2 | 4 | 2 | `{3: 0, 2: 1}` | **yes** | return `[1, 2]` |

---

# 15. How I Would Explain This While Coding

> "The brute force is every pair — two nested loops, O(n²) — and the reason it's slow is that
> the inner loop is really just a linear search for one particular value, `target - nums[i]`,
> repeated `n` times. So the question is whether I can make that search O(1). I can, if I
> remember the values I've already walked past. I'll keep a dictionary from value to index and
> scan once. At each position I compute the complement and check the dictionary. If it's
> there, the pair is that stored index and my current index, and I return immediately. If it
> isn't, I add my current value and keep going. The important detail is the order: I check
> before I insert, otherwise a value like 3 with a target of 6 would match itself and I'd
> return the same index twice. Dictionary lookups are expected O(1), so one pass gives me
> expected O(n) time and O(n) space in the worst case."

---

# 16. How I Should Code It in an Interview

1. Declare the dictionary and say out loud what it maps: value → index.
2. Write `for j, x in enumerate(nums):` — using `enumerate` rather than `range(len(nums))`
   keeps both pieces of information you need without indexing twice.
3. Compute `complement = target - x` as a named variable. Naming it makes the narration easy
   and prevents you from writing `target - nums[j]` inconsistently later.
4. **Membership check first**, `return` immediately on a hit, returning `[seen[complement], j]`
   in that order so the indices come out ascending.
5. **Insert after** the check.
6. Return `[]` at the end.

Order-of-operations trap to state explicitly:

> Check whether the complement exists **before** adding the current number. If you insert
> first, then for `nums = [3, 2, 4], target = 6` index 0 would find itself and you would
> return `[0, 0]`, which uses the same element twice.

A second, subtler trap: do not "optimise" by pre-building the whole dictionary in one pass and
then scanning in a second pass — that version *does* need an explicit `i != j` guard, and it
also breaks on `[3, 3]` if you build the map with later indices overwriting earlier ones. The
single-pass version has neither problem.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [2, 7, 11, 15], target = 9
Expected: [0, 1]
The basic happy path; catches an off-by-one in the loop or a reversed return order.
```

```text
nums = [3, 2, 4], target = 6
Expected: [1, 2]
The self-pairing trap. If you insert into the map before checking, this returns [0, 0].
```

```text
nums = [3, 3], target = 6
Expected: [0, 1]
Duplicate values that ARE the answer. Catches using a set instead of a map, and catches
overwriting the first 3's index before it can be used.
```

```text
nums = [-1, -2, -3, -4, -5], target = -8
Expected: [2, 4]
Negatives. Catches any accidental abs()/max() reasoning or assumption that sums increase.
```

```text
nums = [1, 2, 3, 4, 5, 9], target = 14
Expected: [4, 5]
Answer is the final pair. Catches a loop that stops at n-1 or an early unconditional return.
```

---

# 18. Common Interview Mistakes

- **Inserting into the map before checking it**, producing `[i, i]` on inputs like
  `[3, 2, 4], target = 6`. This is the single most common bug in this problem.
- **Using a `set` instead of a `dict`** — you then know the partner exists but cannot report
  its index, and you end up doing an O(n) `nums.index(...)` to recover it, silently
  reintroducing O(n²).
- **Sorting first** and returning positions in the sorted array. The problem wants indices in
  the *original* array.
- **Returning values instead of indices.** Re-read the return type before coding.
- **Claiming O(n) while calling `nums.index()` or `in nums`** inside the loop — both are O(n)
  on a list, so the real cost is O(n²). If you say O(n), every operation in the loop must
  actually be O(1).
- **Adding an unnecessary `if i != j` guard** and then convincing yourself the single-pass
  version needs it. It does not, and explaining *why* it does not is a better answer than
  adding the guard.
- **Jumping straight to the dictionary** without stating the brute force and its bottleneck.
  For an Easy problem the algorithm is not what is being tested — the reasoning is.

---

# 19. Pattern Recognition

## Main Pattern

**Hash Map — complement / "have I seen X?" lookup.**

## What clues should make me think of it?

- The condition on a pair collapses to *one determined value*: `a + b = target` means
  `b = target - a`. Whenever fixing one element pins the other exactly, you are searching for
  a value, not exploring a space.
- The inner loop of the brute force is a **membership test**, not a computation.
- The input is unsorted and you are told not to reorder it (or you need original indices).
- The value range is far too large for an index-by-value array.

## When should I NOT use this pattern?

- When the array is **sorted** and you are asked for O(1) extra space — two pointers is
  strictly better there (see problem 23, *Two Sum II*).
- When the condition is an **inequality** (`a + b <= target`) rather than an equality. A hash
  map answers "is exactly this value present?"; it cannot answer range queries. Sorting plus
  two pointers, or a sorted container / BIT, is the right tool then.
- When you need **all** pairs and the count is quadratic — you cannot beat the output size.

## Related pattern

**Two pointers on a sorted array** looks like it solves the same shape of problem, and it does
— but only when order is available for free and indices do not need preserving. The
generalisation of both is *3Sum* (problem 16), which sorts and then runs two pointers inside a
loop precisely because it needs to skip duplicate triples, something a hash map handles badly.

---

# 20. Interview Follow-Ups

**"What if the array were sorted?"**
Two pointers from both ends: move `left` right when the sum is too small, `right` left when
it is too large. O(n) time, O(1) extra space. Valid because at each step one of the two
endpoints provably cannot participate in any remaining pair.

**"What if there is no guaranteed solution?"**
Nothing changes structurally — the final `return []` (or `return None`) already covers it.
Just agree with the interviewer on the sentinel.

**"What if you need *all* pairs, not one?"**
Do not return early; count occurrences with a `Counter` first, then for each distinct value
`v` pair it with `target - v`, halving to avoid double counting and handling `v == target - v`
with `C(count, 2)`. Output size can be Θ(n²) if the array is all the same value, so the
complexity is O(n + output).

**"What if the numbers arrive as a stream and queries come repeatedly?"**
That is *Two Sum III — Data structure design*. Keep a `Counter` of values; `add` is O(1) and
`find(target)` is O(distinct values). If `find` is much hotter than `add`, you can instead
precompute all pairwise sums in a set, making `find` O(1) and `add` O(n).

**"Can you do it in O(1) space?"**
Not in O(n) time by any known method. Sorting a copy of `(value, index)` pairs gives
O(n log n) time; sorting in place would destroy the indices we must return.

---

# 21. Alternative Optimal Approach

**Sort + two pointers, carrying indices.**

Build `pairs = sorted((value, index) for index, value in enumerate(nums))`, then walk
`left = 0`, `right = n - 1`: if the sum is too small increment `left`, if too large decrement
`right`, else return the two stored indices (sorted).

- Time: **O(n log n)**, dominated entirely by the sort; the two-pointer walk itself is O(n).
- Space: **O(n)** for the `(value, index)` array — so it does not even buy back space.

Why the hash map is the better interview answer: it is strictly faster asymptotically, uses
the same space, and is shorter to write. The sort-and-two-pointer version is worth *knowing*
because it is the right answer to the "what if it's sorted / what if I can't use extra space"
follow-up, and because it is the foundation of *3Sum*.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Hash map, value → index, complement lookup
**Brute Force:** Test every pair with two nested loops
**Brute Time:** O(n²) — n(n−1)/2 pairs
**Bottleneck:** The inner loop is a repeated O(n) linear search for one known value
**Key Insight:** Fixing `x` determines the partner exactly as `target − x`, so "find a pair"
becomes "test membership of one value"
**Optimal Algorithm:** One pass; at each `j` check `target − nums[j]` in the map, else insert
`nums[j] → j`
**Optimal Time:** O(n) expected
**Optimal Space:** O(n)
**Invariant:** Before index `j`, the map holds exactly the values at indices `0 … j−1`
**Main Edge Case:** `[3, 2, 4], target = 6` — an element must not pair with itself
**Main Coding Trap:** Look up the complement **before** inserting the current value

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository at `/Users/shekar/Desktop/leetcode` contains only the five problem-list CSV
files — no source directories, no Python/Java/C++ files, no notebooks. A search by title,
LeetCode slug (`two-sum`), normalised filename and folder name found no implementation.

If a solution appears here later, the three things to check it against are: (a) does it return
indices rather than values, (b) does it look up the complement *before* inserting the current
element, and (c) does the loop body avoid any hidden O(n) call such as `list.index()` or
`x in nums`, which would invalidate an O(n) claim.
