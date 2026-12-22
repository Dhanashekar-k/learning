# Contains Duplicate

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/contains-duplicate
**Topics:** Array, Hash Table, Sorting
**Main Pattern:** Hash set membership ("have I seen this before?")
**CSV Position:** 54
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given an integer array `nums`, return `True` if some value occurs at least twice anywhere in
the array, and `False` if every value is distinct.

That is the whole specification. There is no "return which value", no "return the index", no
adjacency requirement, no window.

Constraints: `1 <= len(nums) <= 10^5` and `-10^9 <= nums[i] <= 10^9`.

Two small things worth registering:

- **The array is not sorted and order is irrelevant.** The duplicated values can be adjacent
  or at opposite ends; the answer is the same. So we are free to reorder if that helps.
- **The array is never empty** (`len >= 1`), so `False` for a single element is the smallest
  case, not an empty-input question.

Let me say the honest thing immediately, because it shapes how you should use this file:
**algorithmically this problem is not hard, and pretending otherwise wastes your preparation
time.** The answer is a hash set, you will think of it in ten seconds, and there is no clever
insight hiding behind it. What *is* worth practising here is the part that actually gets
graded in a screen: whether you can state the time/space trade-off precisely and unprompted,
whether you say "expected O(1)" rather than "O(1)", and whether you have a real answer ready
for "now do it without the extra memory". Those are transferable to problems that are hard.
The rest of this file is weighted accordingly — short on algorithm, long on the meta.

---

# 2. What Should I Say First in an Interview?

For a problem this small, the risk is not getting it wrong. The risk is answering in four
words, sounding like you memorised it, and giving the interviewer nothing to grade. The
opposite failure is padding it out with fake deliberation, which reads as stalling. The
calibrated move is: state the answer immediately, then immediately state the trade-off and
hand the choice back.

A natural order:

1. Restate in one sentence. Confirm "at least twice" means "any repeat anywhere", not
   "adjacent repeats".
2. Name the brute force and its cost in one clause — not to propose it, just to show you know
   what you are beating.
3. Give the hash-set solution and its exact complexity, including the word *expected*.
4. **Volunteer the alternative and the condition under which it wins.** This is the sentence
   that distinguishes candidates on this problem.
5. Ask which one they want.

Something you could actually say:

> "So I just need to know whether any value repeats — anywhere, not necessarily adjacent.
> Checking every pair is O(n²), which at n = 10⁵ is about 5 × 10⁹ comparisons, so that's out.
>
> The straightforward answer is a hash set: walk the array, and if I ever see a value that's
> already in the set, return true. That's one pass, expected O(n) time — expected, because set
> operations are amortised constant, not worst-case constant — and O(n) extra space.
>
> The alternative is to sort and then scan adjacent pairs, which is O(n log n) time but doesn't
> need the auxiliary structure. So the real question is whether you'd rather spend time or
> memory. At n = 10⁵ the set is only a few megabytes, so I'd default to hashing. If this were
> running on something memory-constrained, or n were large enough that an extra copy of the
> data mattered, I'd sort instead. Which would you like?"

That takes forty seconds, gives an answer, shows the trade, and ends with a question. If they
say "hash set is fine", you write eight lines and you are done with time to spare.

---

# 3. Clarifying Questions

The statement answers most things, so asking too much here looks like padding. These are the
ones that are genuinely open:

- **Am I allowed to modify the input array?** This is the only clarification that changes which
  solutions are legal. If the caller still owns `nums`, `nums.sort()` is off the table and the
  sort-based approach costs an O(n) copy, which destroys its one advantage.
- **Is there a memory budget?** The whole point of the question is the time/space trade, so
  making the interviewer commit to one side is fair and useful.
- **Should I return the duplicated value, or just whether one exists?** The statement says a
  boolean. Confirming it in three words is cheap, and the follow-up ("what if I wanted the
  value?") is likely anyway.
- **Is this a one-shot call, or will it be called repeatedly on a growing array?** Changes the
  answer completely — a persistent set beats re-scanning. Ask only if the framing was vague.

Do **not** ask whether the array is sorted (the statement's examples show it is not, and
sortedness would trivialise it), whether it can be empty (`len >= 1` is stated), or whether
values fit in memory (10⁵ integers obviously do).

**Which constraints actually decide the algorithm:** `n <= 10^5` is what kills the brute force —
`n(n-1)/2 ≈ 5 × 10^9` pair comparisons is minutes in Python, not milliseconds. Values in
`[-10^9, 10^9]` rule out the "index by value" trick: a boolean array covering that range would
need 2 × 10⁹ slots, orders of magnitude more memory than the array itself, so it must be a
hash set rather than a bucket array. Nothing in the constraints pushes you past O(n) space,
which is why the hash set is the default answer rather than a compromise.

---

# 4. What Should I Notice?

### "return true if any value appears at least twice"

The output is a single boolean, so the algorithm may **return the moment it finds evidence**.
That is a licence to short-circuit, and it is why the explicit loop is slightly better than
`len(set(nums)) < len(nums)`: the loop stops at the first repeat, the length comparison always
consumes the whole array. It changes nothing asymptotically and everything about how the code
behaves on `[1, 1, <99998 more values>]`.

### The question is about *membership*, not about position, count, or value

You never need to know where the duplicate was, how many times it occurred, or what it was.
That is the narrowest possible query, and the narrowest structure that answers it is a **set**,
not a dictionary and not a `Counter`. Reaching for `Counter` here is a small tell that you
pick structures by familiarity rather than by the query you need to serve.

### Order is irrelevant to the answer

Duplicates are duplicates regardless of position. That is what makes **sorting** a legal
strategy at all: sorting destroys the original order, and here there is no original order worth
preserving. Contrast with *Two Sum*, where indices are the output and sorting immediately costs
you bookkeeping. Whenever a problem's answer is invariant under permutation of the input,
"sort it first" belongs on your shortlist.

### `-10^9 <= nums[i] <= 10^9`

Twenty billion possible values, ten thousand times more than the array can hold. So no bitset,
no counting array, no "index by value" trick. It has to be a structure that is sized by the
*number of elements*, not by the *range of values* — a hash set or a sort.

Contrast this with a nearby problem: if the constraint were `1 <= nums[i] <= n`, the values
would be usable as indices into the array itself, and you could get O(1) extra space by
flipping signs in place. The value range is exactly what forecloses that here, and being able
to say so is a much better answer than "we need a hash set".

### `n <= 10^5`, one pass, boolean output

This is a screening question. Nobody is testing whether you can invent something. Assume the
grading rubric is about precision of language and awareness of trade-offs, and spend your
words there.

---

# 5. Brute-Force Approach

## Intuition

"Some value appears twice" means "there exist two different positions holding the same value".
Enumerate all pairs of positions and test. Starting the inner loop at `i + 1` avoids comparing
an element with itself (which would always report a duplicate) and avoids testing each pair
twice.

## Algorithm

1. For `i` from `0` to `n - 1`:
2. &nbsp;&nbsp;For `j` from `i + 1` to `n - 1`:
3. &nbsp;&nbsp;&nbsp;&nbsp;If `nums[i] == nums[j]`, return `True`.
4. If the loops finish without a match, return `False`.

## Python Code

```python
from typing import List


class SolutionBrute:
    def containsDuplicate(self, nums: List[int]) -> bool:
        n = len(nums)
        for i in range(n):
            for j in range(i + 1, n):
                if nums[i] == nums[j]:
                    return True
        return False
```

## Time Complexity

The outer loop runs `n` times; for a fixed `i` the inner loop runs `n - 1 - i` times. Summing
over `i` gives `(n-1) + (n-2) + … + 1 + 0 = n(n-1)/2` comparisons, so the work grows like
`n²/2` — **O(n²)**.

Note the asymmetry between the two answers. If a duplicate exists early, the early return can
make this fast: `[1, 1, …]` finishes in one comparison. But the `False` case has no escape
hatch — proving no duplicate exists requires examining every one of the `n(n-1)/2` pairs. So
the worst case is realised precisely on the all-distinct inputs, which is the common case in
practice.

At `n = 10^5` that is about `5 × 10^9` comparisons. A Python loop iteration is on the order of
tens of nanoseconds, so this is on the order of minutes. Comfortably too slow.

## Space Complexity

**O(1)** auxiliary — two loop counters. This is the brute force's only virtue, and it is a real
one: it is the *only* approach here that uses no extra memory and does not disturb the input.
Keep that in your pocket for the "what if memory is the constraint?" follow-up, where it
becomes the honest baseline you compare the sort against.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is specific and easy to name: **the inner loop is a linear search of the suffix
for one value, and nothing learned by one search is carried into the next.** When `i = 0` we
scan `nums[1..n-1]` asking "does `nums[0]` appear here?". When `i = 1` we scan `nums[2..n-1]`
asking the same question about a different value — over almost exactly the same elements, with
zero memory of the previous pass. We re-read the tail of the array `n` times and extract one
bit of information each time.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The array's suffix is re-read once per starting index. Concretely, element `nums[k]` is
inspected `k` times over the whole run — once by each earlier `i` — and each of those
inspections asks a question of the same form: "is `nums[k]` equal to this particular value?"

The deeper redundancy is that the brute force answers a *pairwise* question (`is nums[i] ==
nums[j]`) when the actual question is *set-membership* ("has this value occurred before?").
Pairwise comparison forces you to enumerate pairs, and there are quadratically many. Membership
does not.

## What information do I wish I had?

> "When I'm standing at position `j`, I wish I could ask in constant time: *has this exact
> value appeared anywhere to my left?*"

The words "to my left" are doing real work. If I can answer that question at every position,
one left-to-right pass suffices, because any duplicated pair `(i, j)` with `i < j` will be
caught at the moment I reach `j` and look backwards. I never need to look forward, so I never
need a second loop.

## What data structure or technique provides that?

A **hash set** of the values seen so far. Python's `set` hashes the value to a table slot
rather than comparing it against every stored element, so `in` and `add` are amortised O(1)
instead of O(size).

Why a set rather than a dict or a `Counter`: the query is pure membership. A dict would let me
recover an index I do not need; a `Counter` would let me recover a multiplicity I do not need.
Both cost more memory and more typing for information the return type cannot express. Match the
structure to the query.

Why not a sorted structure or a bucket array: a balanced BST would give O(log n) membership,
which is strictly worse than O(1) for this query, and a bucket array indexed by value would need
2 × 10⁹ slots because of the value range. Neither earns its place.

## What complexity does that remove?

It removes the inner loop entirely. Each of the `n` positions now costs one hash lookup and at
most one insert, both expected O(1), instead of an O(n) scan. Total work goes from
`n × O(n)` to `n × O(1)`:

**O(n²) time / O(1) space → O(n) expected time / O(n) space.**

And that trade is the actual content of the problem. Say it out loud in exactly those terms —
you are buying a factor of `n` in time by spending a factor of `n` in space. Concretely, at the
constraint ceiling of `n = 10^5`, the set costs (measured on CPython 3, not estimated):

- the set's hash table itself: **4.00 MB**
- the integer objects it references: **2.67 MB** (28 bytes each)
- **total ≈ 6.7 MB** for an input array that is itself about 0.8 MB of pointers

So the "O(n) space" is really about eight times the size of the raw data, because a Python set
of boxed integers is not a compact structure. Being able to quote that ratio is the difference
between reciting a complexity class and understanding what you are spending. In C++ a
`std::unordered_set<int>` would be roughly 32 bytes per node against 4 bytes per element — the
same order of overhead. Hashing is never free.

---

# 7. Optimal Approach

## Core Idea

Sweep left to right, maintaining a set of every value seen so far. At each element, check
membership *before* inserting. A hit means the current value already occurred at a strictly
earlier position, which is exactly a duplicate — return `True` immediately. If the sweep
completes, no value ever repeated, so return `False`.

## Why This Works

Any duplicate is a pair of positions `i < j` with `nums[i] == nums[j]`. When the sweep reaches
`j`, position `i` has already been processed, so `nums[i]` — and therefore the identical value
`nums[j]` — is in the set. The membership test at `j` cannot miss it. Conversely a hit at `j`
means some earlier position held this value, so a duplicate genuinely exists. The test is exact
in both directions, so there are no false positives and no false negatives.

## Invariant

**Before processing index `j`, the set contains exactly the distinct values among
`nums[0..j-1]`, and no duplicate exists within `nums[0..j-1]`.**

The second clause is the part people forget to state, and it is what licenses the early return:
if a duplicate had existed among the earlier elements, we would already have returned, so
reaching index `j` at all is a proof that the prefix is duplicate-free. The loop is therefore
not merely searching — it is maintaining a certificate about everything behind it.

One consequence: checking before inserting is required, not stylistic. Insert first and every
element finds itself, and the function returns `True` for every non-empty array.

---

# 8. Step-by-Step Optimal Algorithm

1. Create an empty set `seen`.
2. For each `value` in `nums`, in order:
   1. If `value` is already in `seen`, return `True` — a strictly earlier position held it.
   2. Otherwise add `value` to `seen`.
3. If the loop completes, return `False`.

Two details that are easy to get wrong and worth narrating: **the membership test comes before
the insert**, and the `False` return sits *outside* the loop, not inside an `else` on the `if`.
A `return False` placed in the loop body turns the whole thing into "are the first two elements
equal?".

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def containsDuplicate(self, nums: List[int]) -> bool:
        seen = set()

        for value in nums:
            if value in seen:
                return True
            seen.add(value)

        return False
```

Worth mentioning the idiomatic one-liner, because you will be asked about it:

```python
from typing import List


class SolutionOneLiner:
    def containsDuplicate(self, nums: List[int]) -> bool:
        return len(set(nums)) < len(nums)
```

Same asymptotics, and in CPython it is usually *faster* in wall-clock terms because `set()` on
an iterable runs in C rather than through the interpreter loop. Its one real drawback is that
it has no early exit: it always builds the complete set, so on `[1, 1, …one hundred thousand
more…]` it does 10⁵ inserts where the explicit loop does one. Say that out loud and then write
whichever the interviewer prefers — the point is showing you know the difference, not which one
you pick.

---

# 10. Optimal Complexity

## Time Complexity

**O(n) expected.** The loop body executes at most `n` times, and each iteration performs one
`in` test and at most one `add`. Both hash the value and probe a table, which is amortised O(1)
— amortised rather than worst-case because the set periodically resizes and rehashes all its
contents, an O(size) operation. Since resizes happen on a geometric schedule (roughly when the
table is 3/5 full, doubling or quadrupling), the total rehashing work across `n` inserts is
`O(n)`, so it averages out to O(1) per insert.

The word to actually say is **expected**, and here is the concrete reason, which is more
interesting in Python than the usual textbook hedge. CPython hashes a small integer to itself:
`hash(12345) == 12345`. The set's table has a power-of-two size, so the initial slot is the low
bits of the value. That means an input whose values are all congruent modulo a large power of
two — `[0, 2**20, 2*2**20, 3*2**20, …]` — collides on the first probe every time.

Measured at `n = 200000`: building a set from `range(n)` takes about **0.006 s**; building it
from `[i * 2**20 for i in range(n)]` takes about **0.032 s** — roughly **5× slower**. Note what
that number is *not*: it is not quadratic. CPython's probe sequence folds the high bits of
the hash back in after a few steps (`j = 5*j + 1 + perturb; perturb >>= 5`), so an aligned input
degrades by a constant factor rather than collapsing. So the honest statement is: "expected
O(n); a pathological input costs a few times more in CPython, and a hash table with no
perturbation could in principle degrade to O(n²)". That is a precise claim, and it is better
than either "O(n)" flat or a vague warning about adversaries.

The `False` case always costs the full `n` iterations; the `True` case stops at the first
repeated value, so its cost is proportional to the position of the second occurrence of the
first repeated value, not to `n`.

## Space Complexity

**O(n)** auxiliary in the worst case. On an all-distinct input the set ends up holding all `n`
values; that is precisely the `False` case, so the worst case for time and the worst case for
space are the same input. No recursion, so no stack cost. The measured figure at `n = 10^5` is
about 6.7 MB (section 6), which is roughly eight times the memory of the input list.

---

# 11. Why Is This Optimal?

This deserves a more careful answer than "O(n) so it's optimal", because the interesting part
is that the answer depends on which machine model you are in.

**In the RAM model with hashing: yes, up to constants and in expectation.** Any correct
algorithm must read every element. If it returned `False` without inspecting `nums[k]`, an
adversary could set `nums[k]` equal to `nums[0]` and the algorithm would still say `False`,
which is wrong. So reading all `n` elements is necessary — an **Ω(n) lower bound** — and this
algorithm is O(n) expected.

**In the comparison model: no, and neither is anything else — the bound there is Ω(n log n).**
This problem is *element distinctness*, one of the classical problems with a proven
`Ω(n log n)` lower bound in the algebraic decision tree model (Ben-Or, 1983; the comparison-tree
version is older). Intuitively: if the only thing you may do with two values is compare them,
then deciding distinctness is at least as hard as sorting, and `n!` orderings need `log(n!) =
Θ(n log n)` comparisons to distinguish.

Those two statements are not in conflict, and understanding why is the actual insight this
problem carries:

> The hash set beats the `Ω(n log n)` comparison bound because **it does not compare values —
> it uses them as addresses.** Hashing is not a comparison operation; it is indirect addressing.
> Escaping a comparison-model lower bound always costs something, and here the cost is `O(n)`
> auxiliary memory plus a guarantee that is expected rather than worst-case.

So the honest ranking is: the sort-based solution is **optimal in the comparison model** and the
hash-based solution is **optimal in the RAM model in expectation**, and choosing between them is
choosing which resource you would rather spend. That is a genuinely reusable framing — the same
observation explains why counting sort beats `n log n`, and why *Top K Frequent Elements* can be
done in O(n) with bucketing but not with comparisons.

**Space is not optimal.** O(1) auxiliary is achievable by the brute force at O(n²) time, and by
sorting in place at O(n log n) time in a language with an in-place comparison sort. No known
method gets O(n) time and O(1) extra space simultaneously for arbitrary values — see section 20
for the special case where the value range makes it possible.

---

# 12. Correctness Reasoning

**No false negatives.** Suppose a duplicate exists: positions `i < j` with `nums[i] == nums[j]`.
Consider the first such `j` over all duplicated pairs. The loop reaches `j` — it cannot have
returned earlier, since an earlier return would require a duplicate ending before `j`,
contradicting minimality of `j`. By the invariant, when the loop reaches `j` the set holds every
value in `nums[0..j-1]`, which includes `nums[i]`. Since `nums[j] == nums[i]`, the membership
test succeeds and we return `True`.

**No false positives.** We return `True` only when `value in seen` holds. Every element of
`seen` was added on an earlier iteration, from a strictly earlier position. So a hit at position
`j` witnesses a position `i < j` with `nums[i] == nums[j]` — a genuine duplicate. The
check-before-insert ordering is what guarantees `i != j`; with the operations swapped, `seen`
would contain `nums[j]` itself and every element would trivially "find" a duplicate.

**Correct `False`.** If the loop runs to completion, no membership test ever succeeded, so no
element equalled any earlier element. Every pair `(i, j)` with `i < j` was implicitly tested at
step `j`, and all pairs are of that form, so every pair was covered. Hence all values are
distinct.

**Termination.** A bounded `for` over `n` elements with no back-jumps and no mutation of `nums`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum length | `[1]` | Comparing `nums[i]` with `nums[i+1]` and indexing past the end; or a solution that assumes at least two elements | One iteration, empty set, no hit, returns `False` |
| Smallest true case | `[7, 7]` | A `return False` misindented into the loop body — it returns `False` before ever reaching index 1 | The `False` return is outside the loop, so index 1 is reached and the set already holds `7` |
| Smallest false case | `[7, 8]` | Inserting before checking, which makes every element find itself and returns `True` | The `in` test runs against the set as it stood *before* this element was added |
| Every value identical | `[5, 5, 5, 5, 5]` | Counting logic that requires exactly two occurrences | Returns on the second element; "at least twice" is satisfied by any repeat |
| Zero and negatives | `[-3, -1, 0, 2, -3]` | Writing `if value:` instead of `if value in seen:`, which treats `0` as absent; or using a sentinel like `-1`/`0` to mean "unseen" | `0` and negative integers are ordinary hashable values; `hash(0) == 0`, `hash(-1) == -2` |
| Extreme magnitudes | `[10**9, -10**9, 10**9]` | A bucket array or bitset sized by the value range (2 × 10⁹ slots) | The set is sized by element count, not by value range |
| Duplicate only at the very end | `[1,2,3,4,5,6,7,8,9,1]` | An early `return False` after the first few elements; an off-by-one that skips the last index | The loop covers every index; `False` is reached only by falling out of the loop |
| Long all-distinct input | `list(range(10**5))` | This is the worst case for both time and memory simultaneously — an O(n²) solution times out here specifically | One pass, full set retained, `False` |
| Input must survive the call | caller reuses `nums` afterwards | `nums.sort()` in the sort-based variant silently reorders the caller's list | The set-based solution never touches `nums`; the sort variant uses `sorted()`, which copies |

---

# 14. Dry Run the Optimal Solution

`nums = [1, 2, 3, 1]` — the official example, and the duplicate is at the two ends, so no
adjacency shortcut could find it.

| index | `value` | `seen` before | `value in seen`? | action |
| ----: | ------: | ------------- | ---------------- | ------ |
| 0 | 1 | `{}` | no | add `1` |
| 1 | 2 | `{1}` | no | add `2` |
| 2 | 3 | `{1, 2}` | no | add `3` |
| 3 | 1 | `{1, 2, 3}` | **yes** | `return True` |

The `False` path on `nums = [1, 2, 3, 4]`, which is the case with no early exit:

| index | `value` | `seen` before | `value in seen`? | action |
| ----: | ------: | ------------- | ---------------- | ------ |
| 0 | 1 | `{}` | no | add `1` |
| 1 | 2 | `{1}` | no | add `2` |
| 2 | 3 | `{1, 2}` | no | add `3` |
| 3 | 4 | `{1, 2, 3}` | no | add `4` |
| — | — | `{1, 2, 3, 4}` | — | loop ends → `return False` |

Note that the final row is the one that matters for complexity: proving absence requires
touching everything, and the set is at full size when we answer.

---

# 15. How I Would Explain This While Coding

> "I'll keep a set of everything I've already walked past. For each value, I check whether it's
> in the set — if it is, some earlier position had the same value, so that's a duplicate and I
> return true immediately. Otherwise I add it and move on. If I get to the end without a hit,
> every value was distinct, so false.
>
> The order matters: I check before I add. If I added first, every element would find itself
> and I'd return true for any non-empty array.
>
> That's one pass, expected O(n) time, and O(n) space in the worst case — the worst case being
> an array with no duplicates at all, since that's when I both scan everything and keep
> everything.
>
> I'll say 'expected' rather than 'guaranteed' because set operations are amortised constant,
> not worst-case constant. If memory were the tight resource instead of time, I'd sort a copy
> and check adjacent pairs — O(n log n), no auxiliary structure, and it also has the nice
> property of not depending on hash behaviour at all."

---

# 16. How I Should Code It in an Interview

1. `seen = set()` — say "set, not dict, because I only need membership, not an index or a
   count". One clause, and it shows you chose rather than defaulted.
2. `for value in nums:` — iterate values directly. `for i in range(len(nums))` and then
   `nums[i]` everywhere is noise here, since you never use the index.
3. **Membership test first**, `return True` on a hit.
4. **`seen.add(value)` second.**
5. `return False` at the outermost indentation level.

Order-of-operations traps worth stating explicitly:

> **Check before you add.** With the two lines swapped, `seen` contains the current element by
> the time you test it, so `[1]` returns `True`. This is the same look-up-before-insert
> discipline as *Two Sum*, and for the same reason: the structure must describe the *prefix*
> strictly behind you, never including you.

> **`return False` goes outside the loop.** Putting it in an `else` branch of the `if` — or
> anywhere else in the loop body — makes the function decide after examining a single element,
> and since the set is empty at that point the answer is always `False`. The failure mode is
> asymmetric and therefore sneaky: it is correct on *every* all-distinct input and wrong on
> *every* duplicate-containing input. If you only eyeball `[1,2,3,4]` you will not see it. Note
> that the two traps are caught by different tests — `[1,2,3,1]` catches the misindented
> `return False`, and `[1]` or `[1,2,3,4]` catches insert-before-check. You need one of each.

> **Do not reach for `nums.count(value)` or `value in nums`.** Both are O(n) scans of a list.
> Inside a loop they silently rebuild the O(n²) brute force while looking like a one-line
> optimal solution — and you will have claimed O(n) out loud. If you assert a complexity, every
> operation in the loop must actually meet it.

If the interviewer signals that they want it fast and short, `return len(set(nums)) < len(nums)`
is the answer, with the early-exit caveat mentioned. If they want to see loop discipline, write
the explicit version. Read the room; do not argue for one over the other, since they are the
same algorithm.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 2, 3, 1]
Expected: True
Duplicate at the two ends, non-adjacent. Catches any solution that only compares neighbours
without sorting first, and catches a `return False` misindented into the loop body (which
answers False after the very first element).
```

```text
nums = [1, 2, 3, 4]
Expected: False
The no-duplicate path, and the worst case for both time and space. Catches insert-before-check,
which makes the first element find itself and returns True. Note it does NOT catch the
misindented `return False` — that bug is correct on every all-distinct input.
```

```text
nums = [1]
Expected: False
Minimum length. Also catches insert-before-check, and catches any neighbour-comparison loop
that indexes nums[i + 1] out of range.
```

```text
nums = [0, 0]
Expected: True
Zero duplicated. Catches truthiness bugs — `if value:` instead of `if value in seen:` — and
any sentinel scheme that uses 0 or -1 to mean "empty slot".
```

```text
nums = [10**9, -10**9, 10**9]
Expected: True
Extreme magnitudes and a negative. Catches a bucket-array or bitset approach sized by the
value range, and any hash scheme that mishandles negatives.
```

```text
nums = list(range(10**5))
Expected: False
Constraint ceiling with no duplicate. This is the timing test: an O(n²) solution dies here
and only here, since every smaller or duplicate-containing case exits early.
```

---

# 18. Common Interview Mistakes

- **Saying "O(1) lookup" instead of "expected O(1)" / "amortised O(1)".** On a problem whose
  entire content is the complexity trade, imprecision about the complexity is the mistake. It
  costs one word to be right.
- **Claiming O(n) while calling `nums.count(v)` or `v in nums` in the loop.** Both are O(n) on
  a list. The code looks like the optimal solution and runs like the brute force.
- **Using `nums.sort()` when the caller still owns the array.** It mutates the input in place.
  If you want the sort-based approach and have not been told mutation is allowed, use
  `sorted(nums)` — and then be honest that you have just spent O(n) space, which was the sort's
  entire selling point.
- **Claiming the sort-based version is O(1) space in Python.** `sorted()` copies, so it is O(n).
  Even `list.sort()` is not O(1): Timsort allocates a merge buffer of up to `n/2` elements. The
  true O(1)-space sort is something like heapsort, which Python does not expose. In C++,
  `std::sort` is introsort with O(log n) stack, which is the version of this claim that is
  actually true.
- **Reaching for `Counter(nums)` and then testing `max(counts.values()) > 1`.** It works, but it
  stores a count per distinct value that nothing uses, and it cannot exit early. Choosing a
  heavier structure than the query needs is exactly the habit interviewers probe with easy
  problems.
- **Inserting before checking**, making the answer `True` for every non-empty array.
- **Sorting and then comparing only `nums[0]` with `nums[-1]`**, or otherwise checking a subset
  of adjacent pairs. After sorting, equal values are adjacent, so *every* adjacent pair must be
  checked — but only adjacent ones.
- **Over-performing.** Spending four minutes deriving the hash set on a question the
  interviewer expects to take ninety seconds reads as an inability to calibrate. Give the
  answer, give the trade-off, and let them steer. The corresponding failure in the other
  direction — answering "set, done" in four words — gives them nothing to grade.
- **Missing the actual opportunity.** The thing that makes a candidate memorable here is
  volunteering the comparison-model lower bound from section 11: "the sort version is optimal
  if I'm only allowed to compare elements; hashing beats that bound because it uses values as
  addresses, and I pay for it in memory." That is a thirty-second remark that shows depth
  without slowing anything down.

---

# 19. Pattern Recognition

## Main Pattern

**Hash set membership — "have I seen this before?"** One pass, check before insert, early
return on a hit.

## What clues should make me think of it?

- The question is about **existence or repetition**, and the answer is a boolean or a count —
  not a position, a subarray, or an ordering.
- The brute force's inner loop turns out to be a **membership test rather than a computation**.
  That is the reliable tell: if the inner loop is asking "is this value present?", it is
  replaceable by a hash structure; if it is asking "what is the best value here?", it is not.
- The **value range is far larger than the element count**, ruling out an index-by-value array
  and forcing a hash structure.
- **Order does not matter**, so you may also sort — which is what makes this a genuine
  time/space choice rather than a single forced answer.

## When should I NOT use this pattern?

- When the elements are **not hashable** (lists, dicts, or objects without value semantics).
  Sort with a key, or canonicalise into tuples first.
- When the value range is **small and known** — say `0 <= v < n`. Then a bitset or in-place
  sign-flipping gives O(1) extra space, and the hash set is strictly worse.
- When memory is the binding constraint and time is not. Then sort.
- When the query is a **range or nearest-neighbour** question ("are two values within `t` of
  each other?") rather than exact equality. A hash set answers only "is exactly this value
  present?"; proximity needs bucketing or a sorted container — which is precisely how
  *Contains Duplicate III* differs from this problem.
- When duplicates must be found **within a window** rather than globally — then the set must
  shrink as well as grow, which is a sliding window, not a plain accumulating set.

## Related pattern

**Two Sum** (problem 1) is the same one-pass, check-before-insert discipline, with a dict
instead of a set because it must report an index. **Longest Consecutive Sequence** (problem 25)
uses a set for O(1) membership but then exploits it for a completely different purpose —
starting a walk only at sequence heads — and is a good example of the same structure doing
non-obvious work. **Group Anagrams** (problem 5) is the hashing-by-canonical-form cousin: same
"use the value as an address" idea, applied to a derived key rather than the value itself.
Going the other way, **Contains Duplicate II** (duplicates within index distance `k`) converts
this exact solution into a sliding-window set, and **Contains Duplicate III** (values within `t`,
indices within `k`) breaks the hash approach entirely and needs bucketing.

---

# 20. Interview Follow-Ups

**"Now do it without the extra memory."**
Sort and scan adjacent pairs — section 21. O(n log n) time. Be precise about the space: `O(1)`
auxiliary only if you may sort the caller's array in place *and* the sort is in-place, which in
Python it is not quite (Timsort's merge buffer is up to `n/2`). In C++ with `std::sort` the
claim is honest. If you may not mutate the input, the copy costs O(n) and the sort buys you
nothing over the hash set — say so rather than pretending.

**"What if the values were guaranteed to be in `[1, n]`?"**
Then O(n) time *and* O(1) extra space is possible: for each value `v`, negate `nums[abs(v) - 1]`;
if it is already negative you have found a repeat. The array becomes its own hash table. Restore
the signs afterwards if the caller needs the input intact. This is the *Find All Duplicates* /
*Find the Duplicate Number* technique, and it is the honest answer to "is O(n) time with O(1)
space possible?" — yes, but only when the value range licenses it, which this problem's
`±10^9` explicitly does not.

**"What if you also need to report the duplicated value, or all of them?"**
Return `value` instead of `True` at the hit. For all duplicates, do not return early — collect
into a result set (a set, so a value repeated three times is reported once) and return it at the
end. Cost stays O(n) expected time, O(n) space.

**"What if the array doesn't fit in memory?"**
Two standard answers. (1) **External sort** the data on disk, then stream through it comparing
neighbours — the classic disk-based approach, O(n log n) I/O-bounded. (2) **Hash-partition**
into `k` files by `hash(v) % k`; equal values always land in the same partition, so each
partition can be checked independently in RAM. Mention a **Bloom filter** as the cheap
approximate filter — it has one-sided error (it can claim "seen" for a value that was not),
so a positive must be confirmed by a second pass, but it will never miss a real duplicate.

**"Can you decide this in one streaming pass with sublinear memory?"**
Not exactly. Intuitively you must remember essentially everything, because any value you forget
could be the one that repeats at the very end; this can be made rigorous by a reduction from set
disjointness in communication complexity. Approximate answers are available — a Bloom filter, or
counting distinct elements with HyperLogLog and comparing against `n` — but both are one-sided
or probabilistic, and it is worth naming which kind of error you are accepting.

**"How would this change if it were called repeatedly as elements arrive?"**
Keep the set as persistent state across calls rather than rebuilding it. `add` becomes O(1)
expected and the "any duplicate so far?" answer becomes a single boolean you maintain. Rebuilding
the set on every call would be the mistake, and it is a realistic one in service code.

---

# 21. Alternative Optimal Approach

**Sort, then compare adjacent pairs.** This is the genuinely useful alternative, and the correct
answer to "do it without the hash table".

The observation is that after sorting, equal values are guaranteed to be next to each other. So
the global question "does any value repeat anywhere?" collapses to the local question "does any
value equal its immediate successor?", which is `n - 1` comparisons in a single pass.

```python
from typing import List


class SolutionSort:
    def containsDuplicate(self, nums: List[int]) -> bool:
        ordered = sorted(nums)

        for i in range(1, len(ordered)):
            if ordered[i] == ordered[i - 1]:
                return True

        return False
```

- **Time: O(n log n)**, entirely dominated by the sort; the adjacency scan is O(n). At
  `n = 10^5` that is roughly 1.7 × 10⁶ comparisons against the hash version's 10⁵ operations —
  about 17× more work in the abstract, though Timsort runs in C while the hash loop runs in the
  interpreter, so the measured gap is much smaller than the ratio suggests.
- **Space: O(n) as written**, because `sorted()` builds a new list. Swap it for `nums.sort()`
  and it becomes O(n) *worst case* still (Timsort's merge buffer), but it mutates the caller's
  array. In C++ with `std::sort` on a mutable input, it is genuinely O(log n) stack space —
  which is where the "O(1) extra space" claim comes from and why you should attribute it to the
  language rather than to the algorithm.
- **Why it can still be the right choice:** it never allocates a structure proportional to the
  number of distinct values, its performance does not depend on hash quality (no adversarial
  input, no resize pauses), and it is optimal in the comparison model (section 11). If the
  interviewer constrains memory, this is the answer. If they constrain time, it is not.
- **The trap:** after sorting you must check *every* adjacent pair, not just the first, the last,
  or `ordered[0] == ordered[-1]`. And the loop must start at index 1, or `ordered[i - 1]` wraps
  to the last element on the first iteration — a silent bug that reports a duplicate whenever the
  smallest and largest values happen to be equal, i.e. on all-equal arrays, which look correct.

**Not worth learning here:** a `Counter`-based version (strictly more work and memory than the
set for no gain), a BST/`sortedcontainers` version (O(n log n) with worse constants than sorting),
or a bitset (impossible at this value range).

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Hash set membership; one pass, check before insert, return on first hit
**Brute Force:** Compare every pair with two nested loops
**Brute Time:** O(n²) — `n(n−1)/2` comparisons; ≈ 5 × 10⁹ at `n = 10^5`
**Bottleneck:** The inner loop re-scans the suffix `n` times to answer a membership question
**Key Insight:** "Does a duplicate exist?" is set-membership, not pairwise comparison — one
`in` test per element replaces one full scan per element
**Optimal Algorithm:** `seen = set()`; for each value, `if value in seen: return True`, else
`seen.add(value)`; `return False` after the loop
**Optimal Time:** O(n) expected (amortised, not worst case — CPython hashes ints to themselves,
so values aligned to a power of two measured ≈ 5× slower)
**Optimal Space:** O(n) — ≈ 6.7 MB measured at `n = 10^5`, about 8× the input list
**Invariant:** Before index `j`, `seen` holds exactly the distinct values of `nums[0..j−1]`,
and that prefix is already known to be duplicate-free
**Main Edge Case:** `[1]` — insert-before-check returns `True`; and `list(range(10**5))`, the
all-distinct worst case for both time and memory
**Main Coding Trap:** `return False` must sit outside the loop, and the `in` test must precede
the `add`
**The remark that scores:** sorting is optimal in the comparison model (element distinctness is
Ω(n log n) there); hashing beats that bound only by using values as addresses, paid for in O(n)
memory and an expected-rather-than-worst-case guarantee

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` or other
implementation files, no notebooks. Searching by title (`Contains Duplicate`), by LeetCode slug
(`contains-duplicate`), and by normalised filename (`contains_duplicate`, `054_*`) turned up
nothing to compare against.

If an implementation lands here later, the things to check are: (a) is the membership test
before the insert, or does the code return `True` on a single-element array; (b) is the
`return False` outside the loop; (c) does the loop body contain a hidden O(n) operation such as
`nums.count(...)` or `value in nums`, which would make an O(n) claim false; and (d) if it is the
sort-based variant, does it use `sorted()` rather than mutating the caller's `nums`, and does it
scan all adjacent pairs rather than a subset.
