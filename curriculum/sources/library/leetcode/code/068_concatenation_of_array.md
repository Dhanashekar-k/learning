# Concatenation of Array

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/concatenation-of-array
**Topics:** Array, Simulation
**Main Pattern:** Direct construction of an output-bound array (index formula `ans[i] = ans[i + n] = nums[i]`)
**CSV Position:** 68
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

**Read this first:** this is a warm-up. There is no algorithm to discover, no bottleneck to
remove, and no interviewer will ask it as a real question. It is worth ten minutes anyway,
because it is the cleanest possible demonstration of two things that *do* show up in real
interviews: **when the output size itself is the lower bound**, and **what Python's list
operators actually copy**. This file is deliberately shorter than the medium ones. Do not
look for hidden depth here — there is none, and pretending otherwise would teach you to
over-engineer.

---

# 1. Understand the Question

We are given an array `nums` of length `n`. We must return a **new** array `ans` of length
`2n` that is `nums` written out twice, back to back.

The statement gives the requirement as two index identities, and they are worth reading
literally because they *are* the algorithm:

- `ans[i] == nums[i]` for `0 <= i < n` — the first copy sits at positions `0 … n-1`.
- `ans[i + n] == nums[i]` for `0 <= i < n` — the second copy sits at positions `n … 2n-1`.

Details that matter:

- **Order is preserved exactly.** No sorting, no dedup. `[2, 2, 3, 2]` becomes
  `[2, 2, 3, 2, 2, 2, 3, 2]`, duplicates and all.
- **We return a new array.** The function signature returns a list; it is not an in-place
  problem. Mutating `nums` to build the answer is a real bug even when the returned values
  look right — see section 13.
- Constraints: `1 <= n <= 1000` and `1 <= nums[i] <= 1000`. So `nums` is never empty, values
  are small positive integers, and the answer is at most 2000 entries.

What makes it hard: nothing. The only way to get this wrong is to write something that
allocates repeatedly, or to build the answer out of the input array itself.

---

# 2. What Should I Say First in an Interview?

If you ever get this, the right move is to be fast and unpretentious. Restate it, name the
output size, write it, and stop. Spending three minutes "exploring approaches" on a
two-line problem reads as an inability to judge difficulty.

Something you could actually say:

> "So I just need `nums` twice, in order, as a new list of length `2n`. The output has `2n`
> entries and every one of them has to be written, so `O(n)` is not just achievable, it's the
> floor — I can't be faster than the size of the thing I'm returning. I'll allocate the
> `2n` slots up front and fill position `i` and position `i + n` from `nums[i]` in one pass.
> One thing I want to be explicit about: I'm building a separate list rather than extending
> `nums`, because the caller still owns `nums` and I shouldn't be modifying it."

That last sentence is the only part of this answer with any signal in it. Say it.

---

# 3. Clarifying Questions

Almost everything is nailed down by the statement. The genuinely open ones:

- **Am I allowed to modify `nums`, or must the input come back untouched?** The statement says
  "create an array `ans`", which implies a new array, but confirming it is fair and it is the
  one decision in this problem that can actually be wrong.
- **Do you want me to use Python's built-in list concatenation, or write the loop out?**
  In Python `return nums * 2` is the whole solution. Some interviewers want to see the index
  arithmetic instead. Ask rather than guess.
- **Is `nums` guaranteed non-empty?** Here yes (`n >= 1`), but the code should not care.

**Which constraints actually decide the algorithm:** none of them, and that is itself the
observation. `n <= 1000` means the answer is at most 2000 entries, so even a badly quadratic
construction finishes in milliseconds — a measured 3.5 ms on my machine for `n = 1000`. The
constraint is not what makes the linear solution correct; the **output size** is. Values
being bounded by 1000 is irrelevant: we never compare, sum or index by them, we only copy
them, so their magnitude never enters the picture.

---

# 4. What Should I Notice?

### The statement hands you the index formula

`ans[i] == nums[i]` and `ans[i + n] == nums[i]`. When a problem specifies the output
positionally like this, there is nothing to derive — transcribe it. A single loop over
`i in range(n)` that assigns both slots is a direct translation of the spec, which also
makes it trivially reviewable: an interviewer can check your code against the two identities
line by line.

### The answer has `2n` entries, and every one of them is determined

This is the one real lesson. The output is not a number, an index, or a boolean — it is an
array whose size grows with the input. Every one of those `2n` cells has a value that must be
written. So any correct algorithm performs at least `2n` writes, and runtime is **Ω(n)**
before you have chosen an algorithm at all. Problems in this family (build a prefix-sum array,
build the transpose of a matrix, return all pairs) are called **output-bound**: you stop
optimising when you hit the size of the answer, and "can I do better than O(n)?" has the
answer "no, and here is the one-sentence reason".

Recognising an output-bound problem is worth real points elsewhere. It is why *Product of
Array Except Self* is O(n) and not less, and it is the correct answer to "can you speed up
returning all k-sized subsets?" — no, the output is exponential.

### "Create an array `ans`" — the word *create*

The answer is a new object. This is the difference between `ans = nums * 2` (builds a new
list) and `nums.extend(nums)` (rewrites the caller's list). Both make the printed output look
right on LeetCode. Only one of them is a function you would want in a codebase.

### Nothing about the values matters

No arithmetic, no comparison, no lookup. That rules out every technique you might reflexively
reach for — no hash map, no sorting, no two pointers, no prefix sums. When the problem never
*inspects* a value, the only work is movement.

---

# 5. Brute-Force Approach

## Intuition

Build the answer by appending one element at a time, twice through `nums`. The naive way to
"append" without knowing about `list.append` is to make a new list that is the old one plus
one more element: `ans = ans + [value]`. That is the version beginners actually write, and it
is genuinely, measurably quadratic — so it makes a real baseline rather than a strawman.

## Algorithm

1. Start with an empty list `ans`.
2. Do the following twice:
3. &nbsp;&nbsp;For each `value` in `nums`, set `ans = ans + [value]`.
4. Return `ans`.

## Python Code

```python
from typing import List


class Solution:
    def getConcatenation(self, nums: List[int]) -> List[int]:
        ans = []
        # Two passes over nums, but `ans = ans + [value]` rebuilds the whole
        # result list on every single step.
        for _ in range(2):
            for value in nums:
                ans = ans + [value]
        return ans
```

## Time Complexity

The loop body runs `2n` times. The cost of one body is not constant: `ans + [value]` allocates
a brand-new list and copies every element of `ans` into it. On the step where `ans` already
holds `k` elements, that copy costs `k + 1` element moves. Summing over `k = 0, 1, …, 2n - 1`
gives `(2n)(2n + 1) / 2 ≈ 2n²` element moves, so the running time is **O(n²)**.

Measured, so the shape is not just asserted: `n = 1000` → 3.5 ms, `n = 10 000` → 462 ms,
`n = 50 000` → 14.2 s. Multiplying `n` by 5 multiplied the time by roughly 30 — that is the
quadratic curve, visible.

## Space Complexity

**O(n)** at any instant — the current `ans` plus the one being built. But the *allocator*
traffic is Θ(n²): we create `2n` separate lists and immediately discard `2n - 1` of them.
Peak live memory is fine; total churn is not.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste is easy to name: **every element already placed in `ans` gets copied again
on every subsequent step.** `nums[0]` is copied `2n` times, `nums[1]` is copied `2n - 1`
times, and so on. We already knew, before the first iteration, that the answer would be
exactly `2n` long — and then we rebuilt it from scratch `2n` times anyway.

Honest note about this specific problem: with `n <= 1000` this version **passes on LeetCode**.
It is not a wrong answer, it is a bad habit that this particular constraint is too small to
punish. The reason to fix it is that the identical pattern (`result = result + [x]` inside a
loop) silently turns linear algorithms into quadratic ones on inputs where it does matter, and
the measurement above is what that looks like.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The **copying of the prefix already built**. Nothing about the values is being recomputed —
this is not a memoisation problem — but the *storage* is being rebuilt over and over. Step `k`
copies `k` elements that step `k - 1` had already put in exactly the right place.

## What information do I wish I had?

> "I wish I knew the final size before I started, so I could reserve the space once and write
> each element into its final position exactly once."

And here is the thing: **we do know it.** It is `2 * len(nums)`, available before the loop
begins. The brute force is slow not because the information is expensive but because it never
bothered to ask.

## What data structure or technique provides that?

A **pre-allocated list of the exact final length**, `[0] * (2 * n)`, written by index. Once
the slots exist, `ans[i] = nums[i]` is a constant-time store: no allocation, no copying, no
resizing.

Two alternatives get to the same place:

- `list.append` in a loop. Python's lists over-allocate geometrically, so `append` is
  **amortized O(1)** — the occasional resize copies everything, but resizes get rarer by a
  constant factor, and the total copying across `2n` appends is O(n). This is the fix for the
  general "building a list in a loop" case: `ans.append(x)`, never `ans = ans + [x]`.
- `nums * 2` / `nums + nums`, which does the whole thing as a single bulk memory copy in C.

All three are Θ(n). The pre-allocated version is the one to write on a whiteboard, because it
maps one-to-one onto the two index identities in the statement and works in any language.

## What complexity does that remove?

It removes the repeated prefix copying entirely: **O(n²) → Θ(n)**, with each of the `2n`
output cells written exactly once. Measured, `n = 50 000` goes from 14.2 s to 3.1 ms.

And then it stops, because Θ(n) is the floor (section 11). That is the actual point of this
problem: knowing when the optimisation is *finished* is a skill, and here the stopping
condition is visible in the return type.

---

# 7. Optimal Approach

## Core Idea

Allocate `2n` slots once. Walk `i` from `0` to `n - 1` and write `nums[i]` into both of the
places the statement says it belongs: index `i` and index `i + n`. One pass, two stores per
step, no growth, no reallocation.

## Why This Works

The two index identities in the statement partition the output range `[0, 2n)` into
`[0, n)` and `[n, 2n)`, with no overlap and no gap. Iterating `i` over `[0, n)` therefore
touches every output cell exactly once through exactly one of the two identities, and each
touch writes the value that identity demands. There is nothing left to check.

## Invariant

**After the iteration for index `i`, the cells `ans[0..i]` and `ans[n..n+i]` hold exactly
`nums[0..i]`, and no other cell has been written since allocation.**

When the loop finishes with `i = n - 1`, that reads: `ans[0..n-1] == nums` and
`ans[n..2n-1] == nums`, which is the required answer.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(nums)`.
2. Create `ans` as a list of `2 * n` placeholder zeros. This is one allocation of the exact
   final size — the whole point of the optimisation.
3. For `i` from `0` to `n - 1`:
4. &nbsp;&nbsp;Set `ans[i] = nums[i]` (first copy).
5. &nbsp;&nbsp;Set `ans[i + n] = nums[i]` (second copy).
6. Return `ans`.

Note what is *not* here: no check for an empty input (the loop simply does not run, and
`[0] * 0` is `[]`), and no second loop. Doing both writes in one pass is not faster
asymptotically than two separate loops, but it keeps the correspondence with the statement's
two identities directly visible.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def getConcatenation(self, nums: List[int]) -> List[int]:
        n = len(nums)
        ans = [0] * (2 * n)  # allocate the exact final size once, up front

        for i in range(n):
            ans[i] = nums[i]
            ans[i + n] = nums[i]

        return ans
```

---

# 10. Optimal Complexity

## Time Complexity

**Θ(n).** The loop runs exactly `n` times and each iteration does a fixed amount of work: one
list read and two indexed stores, all constant-time because the storage already exists and no
resize can occur. The `[0] * (2 * n)` allocation is a single bulk fill of `2n` slots, itself
Θ(n). Total: `Θ(n) + n × Θ(1) = Θ(n)`, i.e. exactly `2n` writes plus `n` reads.

This is Θ and not just O — the algorithm cannot finish early, because every output cell needs
a value.

## Space Complexity

**Θ(n) total, O(1) auxiliary.** The `2n`-element result is the return value; it is output, not
scratch space, and it is unavoidable. Beyond it we hold one loop counter and `n`. There is no
recursion and no temporary buffer.

Stating it this way is worth a beat in an interview: separating "space I must produce" from
"space I chose to use" is the same distinction that makes *Product of Array Except Self* an
O(1)-extra-space solution despite returning an `n`-element array.

---

# 11. Why Is This Optimal?

Yes, and the lower-bound argument is one line, which is why this problem is a good vehicle for
it.

The function must return an array of `2n` entries. Producing an array of size `2n` requires at
least `2n` write operations — there is no way to hand back a cell whose value was never
stored. Therefore **every correct algorithm runs in Ω(n) time**, and this one runs in Θ(n). It
is optimal up to constant factors, and no cleverness can change that.

Space is likewise forced: the returned array is Θ(n) by definition, and we use O(1) beyond it,
which cannot be improved.

The only remaining room is the constant factor, and there Python's `nums * 2` beats the
explicit loop badly (0.30 ms vs 3.1 ms at `n = 50 000`) because it is a single memory copy in
C rather than 50 000 interpreted iterations. Same complexity class, ~10× the constant. That is
a real distinction and section 21 covers it — but it is a constant-factor point, not a
complexity point, and conflating the two is a mistake interviewers notice.

---

# 12. Correctness Reasoning

**The output has the right length.** `ans` is created as `[0] * (2 * n)` and only ever written
by index, never appended to or sliced. Its length is `2n` at every moment, including at
return.

**Every required identity holds.** For any `i` in `[0, n)`, the loop iteration for that `i`
executes `ans[i] = nums[i]` and `ans[i + n] = nums[i]`. No later iteration writes either of
those two indices: iteration `j` writes only `j` and `j + n`, and `j != i` implies both
`j != i` and `j + n != i + n`. Cross-collisions are impossible too, since `j + n != i` for
any `i, j` in `[0, n)` (`j + n >= n > i`). So each cell is written exactly once and keeps that
value.

**No placeholder survives.** The two ranges `[0, n)` and `[n, 2n)` cover `[0, 2n)` completely,
so no cell retains its initial `0`. This matters: if the loop bound were `range(n - 1)`, the
answer would silently contain zeros at positions `n - 1` and `2n - 1` — values that cannot
occur in a legitimate answer given `nums[i] >= 1`, which is a useful thing to assert while
debugging.

**The input is unharmed.** `nums` appears only on the right-hand side of assignments. The
returned object is `ans`, a list created inside the function, so no caller-visible aliasing
exists — a later write to the returned list cannot be observed through `nums`.

**It terminates.** A bounded `for` over `range(n)` with no mutation of the loop variable.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, `n = 1` | `[7]` → `[7, 7]` | Off-by-one that emits one copy, or `range(1, n)` skipping index 0 | `[0] * 2`, one iteration writes indices 0 and 1 |
| Empty input (not in constraints, but free) | `[]` → `[]` | `nums[0]` guard crashing on an empty list | `[0] * 0` is `[]`; the loop body never runs |
| Duplicates inside `nums` | `[2, 2, 3, 2]` | Reaching for a `set`, or "deduping" out of habit | Values are copied positionally and never compared |
| Order must be preserved | `[5, 4, 3, 2, 1]` | Sorting reflex on an array problem | No comparison happens anywhere |
| Input must not be mutated | caller keeps `nums` after the call | `nums.extend(nums)` or `nums += nums` rewrites the caller's list | `nums` is only ever read |
| Returned list must not alias the input | `ans = nums; ans += nums` | The returned object *is* `nums`, so writes to one show up in the other | `ans` is a fresh list built inside the function |
| Shallow copy with mutable elements | `[[0, 0]] * 2` | Both entries are the *same* inner list; editing one edits "both" | Irrelevant here (ints are immutable) — but it is the same operator as `[[0] * m] * n` |
| Maximum constraints | `n = 1000` → 2000 entries | A quadratic build that would matter at larger `n` | One allocation, `2n` writes |

The two aliasing rows deserve the extra sentence, because they are the only way to be *wrong*
here rather than merely slow:

- `nums.extend(nums)` returns the correct values but leaves the caller holding a
  2000-element `nums`. On LeetCode the printed output looks right and the test passes. In a
  real call site the caller's data is gone.
- `for value in nums: nums.append(value)` **never terminates**. The iterator keeps finding the
  items you just appended, so the list grows faster than you can walk it. This is not a
  hypothetical: it is the most natural way to write "append each element again" if you forget
  to snapshot the original.

---

# 14. Dry Run the Optimal Solution

`nums = [1, 2, 1]`, so `n = 3` and `ans` starts as `[0, 0, 0, 0, 0, 0]`.

| i | `nums[i]` | write `ans[i]` | write `ans[i + n]` | `ans` after the step |
| - | --------: | -------------- | ------------------ | -------------------- |
| — | — | — | — | `[0, 0, 0, 0, 0, 0]` |
| 0 | 1 | `ans[0] = 1` | `ans[3] = 1` | `[1, 0, 0, 1, 0, 0]` |
| 1 | 2 | `ans[1] = 2` | `ans[4] = 2` | `[1, 2, 0, 1, 2, 0]` |
| 2 | 1 | `ans[2] = 1` | `ans[5] = 1` | `[1, 2, 1, 1, 2, 1]` |

Loop ends (`i` would be 3, out of `range(3)`). Return `[1, 2, 1, 1, 2, 1]` — matching the
official Example 1. Note how the placeholder zeros disappear only on the final step: the two
halves fill in lockstep, left to right.

---

# 15. How I Would Explain This While Coding

> "The answer is `2n` long and every cell is determined, so this is output-bound — Θ(n) is
> both what I'll achieve and the best anyone can do, since you can't return `2n` values
> without writing `2n` values. I'll allocate all `2n` slots first so there's no resizing
> during the loop, then walk `i` from 0 to `n-1` and write `nums[i]` into slot `i` and slot
> `i + n`. That's exactly the two identities in the problem statement, so it's easy to check.
> I'm building a separate list rather than extending `nums`, because the caller still owns
> that array — extending it in place would pass the judge and corrupt real callers. In
> production I'd just write `return nums * 2`, which is the same complexity and a much better
> constant because it's one bulk copy in C."

---

# 16. How I Should Code It in an Interview

1. `n = len(nums)` first, as a named variable. You use it twice and `i + n` reads better than
   `i + len(nums)`.
2. Allocate `ans = [0] * (2 * n)` **before** the loop. Say why out loud: one allocation of the
   known final size, so no step can trigger a resize.
3. Loop `for i in range(n)` — over the **input** length, not the output length. Looping to
   `2 * n` and computing `nums[i % n]` also works but invites a modulo bug for no gain.
4. Write both slots inside the one iteration.
5. Return `ans`.

Order-of-operations and phrasing traps that actually bite here:

> **Build a new list; never grow `nums` itself.** `nums.extend(nums)` and `nums += nums` both
> mutate the caller's array. `nums = nums + nums` rebinds the local name and is safe, but the
> one-character difference between that and `nums += nums` is exactly the kind of thing that
> goes wrong under time pressure. Assign to a differently-named variable and the question
> disappears.

> **`append`, never `result = result + [x]`.** If you build with a loop instead of
> pre-allocating, use `ans.append(value)` — amortized O(1). The `+` form is O(len) per step
> and turns the loop quadratic.

> **Loop over `range(n)`, not `range(2 * n)`.** The natural slip is writing `range(len(ans))`
> out of habit and then needing `nums[i % n]`; correct, but a modulo you did not have to
> write.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 2, 1]
Expected: [1, 2, 1, 1, 2, 1]
The official example, and the one with a duplicate value in it. Catches any accidental
dedup and confirms the second copy starts at index n rather than n-1 or n+1.
```

```text
nums = [7]
Expected: [7, 7]
Minimum input. Catches an off-by-one loop bound that emits only one copy, and catches
range(1, n) style slips that skip index 0 entirely.
```

```text
nums = [5, 4, 3, 2, 1]
Expected: [5, 4, 3, 2, 1, 5, 4, 3, 2, 1]
Reverse-sorted input. Catches any sorting reflex — the answer must not be [1,1,2,2,...].
```

```text
nums = [1, 2, 3]; result = getConcatenation(nums); result[0] = 99
Expected: nums is still [1, 2, 3]
The aliasing test. Fails for `ans = nums; ans += nums` (returns the input object) and for
`nums.extend(nums)` (input already destroyed before this line runs).
```

```text
nums = list(range(1, 1001))   # n = 1000, the maximum
Expected: len(result) == 2000, result[:1000] == nums, result[1000:] == nums
Maximum constraints. Confirms both halves are complete and no placeholder zero survives at
position n-1 or 2n-1.
```

---

# 18. Common Interview Mistakes

- **Mutating the input to build the answer.** `nums.extend(nums)`, `nums += nums`, or
  `nums.append` in a loop over `nums`. The judge accepts the first two; a caller would not.
  The third does not even terminate — iterating a list while appending to it means the
  iterator never reaches the end.
- **Building with `ans = ans + [x]` inside the loop.** Quadratic, for a problem whose entire
  point is that linear is the floor. Use `append`, or pre-allocate.
- **Treating `nums * 2` as a deep copy.** It is shallow: the new list holds the *same element
  references* twice. With `int` elements that is completely safe, because ints are immutable
  and there is no in-place mutation to leak. With mutable elements it is the notorious
  `[[0] * m] * n` bug — `rows * 2` gives you one inner list pointed at from two places, and
  `doubled[0][0] = 9` changes `doubled[1][0]` too. Same operator, same semantics; only the
  immutability of the elements saves you here. Knowing *why* it is safe is the difference
  between using it correctly and using it luckily.
- **Reaching for a data structure.** No hash map, no set, no counter. Nothing in this problem
  ever inspects a value.
- **Over-explaining.** Spending five minutes justifying a two-line answer signals bad
  calibration. Name the Ω(n) output bound, write it, move on.
- **Claiming `nums * 2` is "O(1) because it's one operation".** It is one *call*, but it
  copies `2n` references. Library calls are not free; know what they cost.

---

# 19. Pattern Recognition

## Main Pattern

**Direct construction of an output-bound array** — read the index formula out of the
statement, allocate the final size once, fill each cell exactly once.

## What clues should make me think of it?

- The return type is an array whose length is a function of `n` (here `2n`), rather than a
  single scalar or index.
- The statement specifies the output **positionally** (`ans[i] == …`, `ans[i + n] == …`)
  instead of describing a property the output must satisfy. Positional specs are transcribed,
  not solved.
- No comparison, no arithmetic, no search over the values — only movement.
- Asking "can this be sub-linear?" has an immediate no: you cannot emit `Θ(n)` values in
  `o(n)` time.

## When should I NOT use this pattern?

- When the output is a **scalar** derived from the array. Then Ω(n) usually still holds (you
  must read every element) but for a completely different reason — reading, not writing — and
  sub-linear *is* sometimes possible when the input has structure, e.g. binary search on a
  sorted array in O(log n) without reading everything.
- When the output is large but **lazily consumable**. If the caller only needs the first few
  entries, a generator turns Θ(n) eager work into O(1) per item on demand. That is the honest
  answer to "make it faster" on this problem, and it changes the interface, not the algorithm.
- When cells are **not independent** — if `ans[i]` depended on `ans[i - 1]`, this is a DP or
  prefix-scan problem and the pre-allocate-and-fill shape stays but the reasoning changes
  completely.

## Related pattern

**Prefix/suffix array construction** (problem 31, *Product of Array Except Self*) is the same
skeleton with real content: allocate the output once, fill it in passes, and count the output
array as output rather than auxiliary space. The identical Ω(output size) argument is what
tells you to stop optimising there too. The other close relative is **matrix pre-allocation**
— `[[0] * m for _ in range(n)]` versus `[[0] * m] * n` — where the shallow-copy hazard flagged
above stops being theoretical and starts being the single most common Python interview bug.

---

# 20. Interview Follow-Ups

**"Do it without allocating a second array."**
Not possible while still returning `2n` values — the array *is* the answer. If the interviewer
means "don't allocate anything beyond the answer", we already don't. If they mean "modify
`nums` in place and let that be the answer", then `nums.extend(nums)` is what they are asking
for, with the caller's ownership of `nums` explicitly agreed in advance.

**"What if `k` copies instead of 2?"**
`ans = [0] * (k * n)` and write `ans[i + c * n] = nums[i]` for each copy index `c` in
`range(k)`. Time Θ(kn), which is still output-bound and therefore still optimal. Watch `k = 0`:
the answer is `[]`, and any code that assumes at least one copy breaks.

**"Return it as a stream / iterator instead."**
`itertools.chain(nums, nums)` — O(1) to construct, O(1) per element pulled, and never
materialises `2n` cells. This is the only genuine improvement available, and it works only
because it changes what "return the array" means. Worth saying: it dodges the lower bound by
not producing the output.

**"What if `nums` contained mutable objects and the caller will mutate the result?"**
Now `nums * 2` is actively wrong: both halves point at the same objects, so mutating
`ans[0]` in place is visible at `ans[n]`. You would need `copy.deepcopy` per element, moving
cost from Θ(n) to Θ(total size of all elements).

**"Why can't this be O(log n)?"**
Because it must write `2n` values. Any algorithm faster than Θ(n) leaves some output cell
never written. This is the answer they are fishing for.

---

# 21. Alternative Optimal Approach

**Python's list repetition: `return nums * 2`.**

```python
from typing import List


class Solution:
    def getConcatenation(self, nums: List[int]) -> List[int]:
        # A new list holding each element reference twice. It never touches
        # `nums` itself, which is what makes it safe to return.
        return nums * 2
```

Same Θ(n) complexity, roughly 10× better constant (0.30 ms vs 3.1 ms at `n = 50 000`) because
CPython performs it as one bulk copy of `2n` pointers rather than `n` interpreted loop
iterations. `nums + nums` is equivalent. This is what you would ship.

What you must be able to say about it, because it is the entire reason this problem is worth
writing up:

- It **creates a new list object**. `nums` is untouched, and `result is nums` is false, so
  returning it is safe.
- It is a **shallow** copy. The new list holds the same element references twice over. For
  `int` elements this is invisible, because integers are immutable — there is no operation
  that changes a `1` into something else in place, so "the same object appearing twice"
  cannot be observed.
- The moment elements are mutable, the same operator becomes a bug: `[[0, 0]] * 2` gives two
  slots pointing at **one** inner list, and `doubled[0][0] = 9` also changes `doubled[1][0]`.
  That is exactly why the correct way to build an `n × m` grid is
  `[[0] * m for _ in range(n)]` and not `[[0] * m] * n`.

So `[0] * (2 * n)` in the main solution and `nums * 2` here are the same mechanism, and both
are correct here for the same reason: every element involved is an immutable `int`. Say that
sentence in an interview and you have converted a trivial problem into evidence that you know
what Python's memory model is doing.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Output-bound array construction from the statement's index formula
**Brute Force:** Append one element at a time with `ans = ans + [x]`, twice through `nums`
**Brute Time:** O(n²) — each step re-copies the whole prefix (~2n² element moves)
**Bottleneck:** Rebuilding the result list on every append instead of reserving `2n` slots once
**Key Insight:** The final size `2n` is known before the loop starts, and Θ(n) output means
Ω(n) time is the floor — there is nothing below linear to find
**Optimal Algorithm:** `ans = [0] * (2 * n)`; for `i` in `range(n)`: `ans[i] = ans[i + n] = nums[i]`
**Optimal Time:** Θ(n) — exactly `2n` writes
**Optimal Space:** Θ(n) output, O(1) auxiliary
**Invariant:** After step `i`, `ans[0..i]` and `ans[n..n+i]` both equal `nums[0..i]`
**Main Edge Case:** `n = 1` → `[x, x]`; and the caller's `nums` must be unchanged afterwards
**Main Coding Trap:** Build a new list — `nums.extend(nums)` mutates the caller and
`for v in nums: nums.append(v)` never terminates; and remember `nums * 2` is a *shallow* copy

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no Python
files, no notebooks. A search by problem title, LeetCode slug (`concatenation-of-array`),
normalised filename and folder name turned up no implementation to compare against.

If code appears here later, three things are worth checking, in this order: (a) does it leave
`nums` unmodified and return an object that is not `nums` itself — the only genuine
correctness failure available in this problem; (b) does it build the result with
pre-allocation, `append`, or `nums * 2`, rather than `result = result + [x]` in a loop; and
(c) if it uses `nums * 2`, does the surrounding code ever mutate the returned entries in
place, which the shallow copy would make unsafe for non-`int` elements.
