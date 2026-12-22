# Product of Array Except Self

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/product-of-array-except-self
**Topics:** Array, Prefix Sum
**Main Pattern:** Prefix/suffix aggregates (complement of an index = left part ∘ right part)
**CSV Position:** 31
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given an integer array `nums`, build an array `answer` of the same length where `answer[i]` is
the product of **every element except `nums[i]`**. Return `answer`.

`nums = [1,2,3,4]` → `answer = [2·3·4, 1·3·4, 1·2·4, 1·2·3] = [24,12,8,6]`.

Details that actually matter:

- **Two explicit requirements in the statement, not suggestions:** the algorithm must run in
  `O(n)` time, and it must **not use division**. Both are part of the problem. The division ban is
  not arbitrary hazing — it removes the one-line answer and forces you to find the decomposition
  the problem is actually teaching. (Section 6 also shows that division is the *fragile* answer
  here, independently of the ban.)
- **A follow-up asks for `O(1)` extra space**, explicitly excluding the output array from the
  accounting. Treat this as part of the problem: the two-array version is a stepping stone, not
  the destination.
- **Zeros are allowed and are the whole difficulty.** `nums = [-1,1,0,-3,3]` → `[0,0,9,0,0]`.
  Every position except the zero's own gets a `0` factor; the zero's own position gets the product
  of the others. Two zeros anywhere and the entire answer is zeros.
- **Negatives are allowed**, so signs flip and no `abs()` reasoning survives.
- Constraints: `2 <= nums.length <= 10^5`, `-30 <= nums[i] <= 30`, and "the input is generated
  such that `answer[i]` is guaranteed to fit in a 32-bit integer" — plus the statement's note that
  the product of any prefix or suffix fits in 32 bits.
- `n >= 2`, so `answer[i]` is never an empty product and there is no single-element special case.
  For `n = 2` the answer is simply `[nums[1], nums[0]]`.

What makes it hard: the obvious `O(n)` idea — total product ÷ `nums[i]` — is banned *and* breaks
on zeros. So you have to see that "everything except position `i`" decomposes into "everything to
the left of `i`" times "everything to the right of `i`", and then notice that both of those are
running products computable in a single sweep each.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the goal and immediately name the two constraints the statement imposes: linear time,
   no division.
2. Say the division idea out loud anyway — and say why you are rejecting it. Naming and killing
   the tempting-but-wrong approach is worth more than pretending you never thought of it.
3. Ask about zeros, because they are what makes the division version genuinely broken rather than
   merely disallowed.
4. Do a tiny example.
5. Name the brute force and its cost.

Something you could actually say:

> "So for each index I want the product of the other `n - 1` elements. The obvious trick is to
> take the total product once and divide by `nums[i]`, which is `O(n)` — but the problem forbids
> division, and it's also the wrong instinct here, because the moment there's a zero in the array
> that division is `0/0` at the zero's own position. I'd have to special-case zero counts.
>
> Are zeros allowed in the input? ... Right, and can there be more than one?
>
> Let me start with the honest brute force: for each `i`, loop over everything else and multiply.
> That's `O(n²)`, which at `n = 10^5` is `10^10` operations, so it's not the answer — but it makes
> the redundancy visible. `answer[3]` and `answer[4]` share almost all their factors, and I'm
> recomputing all of them from scratch each time. That's the thing to fix."

---

# 3. Clarifying Questions

Genuinely open here:

- **Can the array contain zeros, and can it contain more than one?** (Yes and yes. This is the
  question that matters most on this problem.)
- **May I modify the input array?** (Usually no; happily the optimal solution never needs to.)
- **Does the output array count toward the space budget?** (No — the follow-up says so
  explicitly. Confirm it, because "`O(1)` space" is otherwise impossible when you must return
  `n` values.)
- **Is division truly banned, or is it a hint?** (Banned. And ask what they want if the array
  contains a zero — the answer tells you whether they want the case analysis or the clean
  decomposition.)
- **Do I need to worry about overflow?** (Not in Python; the statement guarantees 32-bit answers.
  In Java/C++ this guarantee is exactly what lets you use `int`. Say that out loud — it shows you
  know the guarantee is doing work.)

Do **not** ask whether the array is sorted; order is irrelevant to a product, and asking suggests
you are reaching for a pattern rather than reading.

**Which constraints actually decide the algorithm:** `n` up to `10^5` makes the `O(n²)` brute
force about `10^10` multiplications — completely out, and it is why the statement bothers to
specify `O(n)`. The explicit no-division rule eliminates the total-product shortcut. The `O(1)`
extra-space follow-up is what pushes you from two auxiliary arrays down to two scalars.

One more inference worth making out loud, because it tells you what the test data looks like:
values are capped at `|30|` and *every* prefix product must fit in 32 bits. Since `2^31 ≈ 2.1·10^9`,
an array can contain at most about 31 elements with `|value| >= 2` before some prefix overflows.
With `n` up to `10^5`, that means the input is overwhelmingly made of `1`, `-1` and **`0`**. Zeros
are not an exotic corner case in this problem — they are the common case, and any solution that
special-cases them is special-casing the bulk of the test data.

---

# 4. What Should I Notice?

### "For every `i`, the product of everything except `nums[i]`"

Read the shape: `n` separate answers, each an aggregate over `n - 1` of the same `n` values. The
answers overlap enormously — `answer[i]` and `answer[i+1]` share `n - 2` factors. Whenever you
must produce **many aggregates over heavily overlapping ranges**, there are only a few tools:
running/prefix aggregates, sliding windows, and divide-and-conquer. The right one is decided by
what the ranges look like.

### The ranges here are *complements of a single index*

`{j : j != i}` is not a contiguous range — it is a contiguous range with one hole. But it splits
cleanly into two contiguous ranges:

```text
answer[i] = ( nums[0] · nums[1] · ... · nums[i-1] ) × ( nums[i+1] · ... · nums[n-1] )
          =        prefix product before i         ×        suffix product after i
```

That single line is the entire problem. "Complement of a point = left part ∘ right part" is the
signature of the **prefix/suffix aggregate** pattern, and once you have written that equation the
rest is bookkeeping.

### Both halves are running aggregates, so one pass each

`prefix[i] = prefix[i-1] · nums[i-1]` and `suffix[i] = suffix[i+1] · nums[i+1]`. Each is a single
scan with one accumulator — the exact multiplicative analogue of prefix sums. Two scans give you
every left product and every right product, and then `answer[i]` is one multiplication.

### "Without using the division operation" — read this as a hint, not a handicap

Division would let you compute the complement as `total / nums[i]`, which works only because
multiplication over the rationals has an inverse. The ban is pushing you toward the technique
that **does not need an inverse**, which is the one that generalises: prefix/suffix works for
`max`, `min`, `gcd`, matrix products, string concatenation — operations where "divide it back
out" is meaningless. That is the real lesson of the problem.

And the ban has a practical shadow: the inverse *fails to exist* exactly at `0`. So even where
division is legal, this exact algorithm is where it breaks.

### The follow-up: "`O(1)` extra space, output excluded"

An explicit invitation to fold the two auxiliary arrays away. The fold is mechanical once you see
it: the output array can *hold* the prefix products during pass 1, and the suffix product only
ever needs to be known one value at a time, so it can live in a scalar during pass 2. Any time a
two-array prefix/suffix solution is asked to use `O(1)` space, this is the move.

### `2 <= nums.length` and 32-bit-safe answers

No empty or single-element special cases. And no big-integer or modular machinery — in Python
integers are arbitrary precision anyway, but in a fixed-width language the guarantee is what makes
plain `int` correct.

### Where this sits among problems you already know

*Trapping Rain Water* (problem 4) computes prefix-max and suffix-max arrays and combines them at
each index — same skeleton, `max` instead of `·`, and the same two-arrays-to-two-scalars space
optimisation. *Find Pivot Index* (problem 75) and *Running Sum of 1d Array* (problem 63) are the
additive versions. Recognising the family is what makes this problem fast to solve under pressure.

---

# 5. Brute-Force Approach

## Intuition

Transcribe the definition. For each index `i`, walk the whole array, skip position `i`, and
multiply everything else together. Nothing clever, impossible to get wrong, and it gives you a
reference implementation to differential-test against later.

## Algorithm

1. Create an empty list `answer`.
2. For `i` from `0` to `n-1`:
   1. `product = 1` (the empty product — this is why a `0` initialiser is wrong).
   2. For `j` from `0` to `n-1`: if `j != i`, multiply `product` by `nums[j]`.
   3. Append `product` to `answer`.
3. Return `answer`.

## Python Code

```python
from typing import List


class BruteForceSolution:
    def productExceptSelf(self, nums: List[int]) -> List[int]:
        n = len(nums)
        answer = []

        for i in range(n):
            product = 1
            for j in range(n):
                if j != i:
                    product *= nums[j]
            answer.append(product)

        return answer
```

## Time Complexity

The outer loop runs `n` times, and for each `i` the inner loop runs `n` times with one comparison
and (usually) one multiplication. Total: `n × n = n²` inner steps, so **O(n²)** — exactly
`n(n-1)` multiplications and `n²` comparisons. At `n = 10^5` that is `10^10` inner iterations.
Even at an optimistic `10^8` Python operations per second that is well over a minute; the
statement's demand for `O(n)` is not decorative.

## Space Complexity

**O(1)** auxiliary — one accumulator and two loop indices. The returned array is `O(n)` output,
not auxiliary space. So the brute force already satisfies the space follow-up; it is only the
time that is wrong.

## Why This Approach Is Too Slow / Not Ideal

The waste is precise: **the product of everything to the left of `i` is recomputed from scratch
for every `i`, and so is the product of everything to the right.**

Take `nums` of length 10 and watch two consecutive outer iterations. Computing `answer[5]`
multiplies `nums[0..4]` and then `nums[6..9]`. Computing `answer[6]` multiplies `nums[0..5]` and
then `nums[7..9]`. But `nums[0..5]` is just the previous left product times `nums[5]` — one
multiplication would have produced it, and we performed six. Likewise the right product for `6` is
the previous right product *divided* by... which we cannot do, but which we could have obtained by
having scanned from the right *once*.

So across the whole run we compute `n` left-products and `n` right-products independently, each in
`O(n)`, when the whole family of left-products is a single running product and the whole family of
right-products is another. That is `Θ(n²)` work to produce `Θ(n)` distinct intermediate values.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two nested families of partial products, each recomputed `n` times:

- `L_i = nums[0] · nums[1] · ... · nums[i-1]` (with `L_0 = 1`, the empty product)
- `R_i = nums[i+1] · ... · nums[n-1]` (with `R_{n-1} = 1`)

The brute force computes `L_i` and `R_i` for every `i` at `O(n)` each. But the `L` family is a
*chain*: `L_{i+1} = L_i · nums[i]`. Every member is one multiplication away from its predecessor.
Same for `R`, read right to left. We are paying `O(n)` per element to recompute something that
costs `O(1)` to extend.

## What information do I wish I had?

> "When I'm standing at index `i`, I wish I could ask in `O(1)`: what is the product of everything
> strictly to my **left**, and what is the product of everything strictly to my **right**?"

Because if I had those two numbers, `answer[i]` is a single multiplication —
`answer[i] = L_i · R_i` — and this is exact, not an approximation: multiplication is associative
and commutative, so splitting the product `∏_{j != i} nums[j]` at the hole and multiplying the two
halves back together gives precisely the same value.

### The tempting wrong way to grant that wish: division

There is a second way to get "everything except `i`" in `O(1)`: compute the **total** product once
and divide.

```text
total = nums[0] · nums[1] · ... · nums[n-1]
answer[i] = total / nums[i]
```

Two problems, in increasing order of importance:

1. **The statement forbids it.** That alone settles it for this problem.
2. **It is genuinely broken by zeros, and zeros are everywhere in this input distribution.** If
   `nums[i] == 0` the expression is `total / 0` — and `total` is itself `0`, so it is `0/0`, a
   crash in Python (`ZeroDivisionError`) and undefined behaviour in C. You cannot patch it with a
   guard on `total != 0` either, because when there is exactly one zero the *only* non-zero answer
   in the whole array is at that zero's own position, which is precisely the position where the
   division is undefined.

   Rescuing it means explicit case analysis on the number of zeros:

   - **zero or more than one zero at `i`... more carefully — count the zeros first:**
   - `zeros >= 2` → every position still has at least one zero among the other elements, so the
     entire answer is `0`.
   - `zeros == 1` → `answer[z] = ` product of all non-zero elements, and `answer[i] = 0` for every
     `i != z`.
   - `zeros == 0` → `answer[i] = total / nums[i]` is safe.

   That is three branches, each independently gettable-wrong, guarding an operation the problem
   banned. Section 21 writes it out in full so you can hold it next to the alternative.

3. There is a third objection that applies in general but *not* on this specific problem, and it is
   worth being precise rather than reciting it: in a fixed-width language the total product can
   overflow even when every individual answer fits. Here the statement guarantees that the product
   of any prefix or suffix fits in 32 bits — and the whole array is both a prefix and a suffix — so
   `total` is safe on LeetCode's data. Do not claim overflow as the reason division fails here;
   claim zeros, and mention overflow as the reason it is fragile in general.

## What data structure or technique provides that?

**Prefix and suffix product arrays** — the multiplicative version of prefix sums.

```text
prefix[i] = product of nums[0 .. i-1]     built left to right,  prefix[0] = 1
suffix[i] = product of nums[i+1 .. n-1]   built right to left,  suffix[n-1] = 1
answer[i] = prefix[i] * suffix[i]
```

Each array is one linear scan with a single accumulator. This grants the wish exactly, in `O(n)`
total, with **no division and no case analysis**. That last part deserves emphasis: a zero in the
input is just another factor. It flows into every prefix at or after its position and every suffix
at or before it, and it lands in exactly the products that should be zero — automatically, without
a single `if`.

```python
from typing import List


class TwoArraySolution:
    def productExceptSelf(self, nums: List[int]) -> List[int]:
        n = len(nums)
        prefix = [1] * n   # prefix[i] = product of nums[0 .. i-1]
        suffix = [1] * n   # suffix[i] = product of nums[i+1 .. n-1]

        for i in range(1, n):
            prefix[i] = prefix[i - 1] * nums[i - 1]

        for i in range(n - 2, -1, -1):
            suffix[i] = suffix[i + 1] * nums[i + 1]

        return [prefix[i] * suffix[i] for i in range(n)]
```

## What complexity does that remove?

It removes the inner loop entirely: `O(n²) → O(n)`. Three linear passes, each doing one
multiplication per element.

But it costs two `O(n)` arrays, and the follow-up asks for `O(1)` extra space. So there is a
**second** optimisation step, and it is a different kind of thinking — not "remove repeated work"
but "remove redundant storage":

- **`prefix` does not need its own array.** Pass 1 can write the prefix products straight into
  `answer`, since `answer` has to be allocated anyway and its final values are not needed yet.
- **`suffix` does not need an array at all.** Walking right-to-left, the only suffix value ever
  needed at step `i` is `suffix[i]`, and it is computable from the previous one. So it can live in
  a single scalar that is updated as the loop moves left.

After the fold, the auxiliary state is exactly two integers. Time is unchanged at `O(n)` — in
fact it drops from three passes to two — and space goes `O(n) → O(1)`.

The safety condition for writing into `answer` in place: pass 2 reads `answer[i]` (its prefix
value), multiplies, and writes back to the same slot; it never needs `answer[i]`'s old value again
and it never reads any *other* slot of `answer`. The suffix accumulator is built from `nums`,
which is never modified. So there is no aliasing hazard.

---

# 7. Optimal Approach

## Core Idea

Allocate the output array, then make exactly two sweeps over it:

1. **Left to right.** Carry a running `prefix` (starting at `1`, the empty product). At index `i`,
   first store `answer[i] = prefix`, *then* fold `nums[i]` into `prefix`. After this pass,
   `answer[i]` holds the product of everything strictly left of `i`.
2. **Right to left.** Carry a running `suffix` (starting at `1`). At index `i`, first do
   `answer[i] *= suffix`, *then* fold `nums[i]` into `suffix`. After this pass, `answer[i]` holds
   left product × right product.

The whole algorithm is those two loops. The one thing to get right in both is the **order within
the loop body**: touch `answer[i]` *before* folding `nums[i]` into the accumulator, so that
`nums[i]` is never included in its own answer.

## Why This Works

Because multiplication is associative and commutative, the product over all `j != i` can be split
at the hole and reassembled in any order:

```text
∏_{j != i} nums[j]  =  ( ∏_{j < i} nums[j] ) · ( ∏_{j > i} nums[j] )  =  L_i · R_i
```

Pass 1 computes `L_i` for every `i` in one sweep, because `L_0 = 1` and `L_{i+1} = L_i · nums[i]`.
Pass 2 computes `R_i` in one sweep for the mirrored reason, and multiplies it straight into the
slot that already holds `L_i`.

Zeros need no discussion at all under this formulation, but it is worth checking that the formula
does the right thing so you can say so with confidence:

- **Exactly one zero, at index `z`.** For any `i != z`, the zero is on one side of `i`, so either
  `L_i` or `R_i` is `0` and `answer[i] = 0`. For `i = z`, the zero is excluded from both `L_z` and
  `R_z`, so `answer[z]` is the product of all the non-zero elements. Correct.
- **Two or more zeros.** For any `i`, at least one zero is still among the other `n-1` elements, so
  it appears in `L_i` or `R_i`, and `answer[i] = 0`. The whole array is zeros. Correct.
- **No zeros.** Nothing special happens.

None of that required a branch. Contrast the three-case division version in section 21.

## Invariant

**Pass 1 (ascending `i`):** immediately before the body of iteration `i` runs,
`prefix == nums[0] · nums[1] · ... · nums[i-1]` — the product of all elements strictly to the left
of `i`, equal to `1` when `i == 0`. The body writes exactly that value into `answer[i]` and then
restores the invariant for `i+1` by multiplying in `nums[i]`.

**Pass 2 (descending `i`):** immediately before the body of iteration `i` runs,
`suffix == nums[i+1] · ... · nums[n-1]` — the product of all elements strictly to the right of
`i`, equal to `1` when `i == n-1`; and `answer[i]` still holds `L_i` from pass 1, untouched by any
later iteration. The body multiplies them together and then restores the invariant for `i-1`.

**Across both passes:** `nums` is never written, so both accumulators are built from the original
input, and each slot of `answer` is written exactly twice — once per pass — and read only by the
iteration that owns it.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(nums)`. Allocate `answer = [1] * n`. (The fill value is only a placeholder here,
   since pass 1 assigns every slot — but see the note in section 16 if you prefer `*=` in pass 1.)
2. Set `prefix = 1`.
3. For `i` from `0` to `n-1`:
   1. `answer[i] = prefix` — store the product of everything to the left of `i`.
   2. `prefix *= nums[i]` — now the accumulator covers `0..i`, ready for `i+1`.
4. Set `suffix = 1`.
5. For `i` from `n-1` down to `0`:
   1. `answer[i] *= suffix` — fold in the product of everything to the right of `i`.
   2. `suffix *= nums[i]` — now the accumulator covers `i..n-1`, ready for `i-1`.
6. Return `answer`.

The two rules to say out loud while writing it: **write before you accumulate** (in both loops),
and **the second loop must run all the way down to index `0`** — `range(n - 1, -1, -1)`, not
`range(n - 1, 0, -1)`.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def productExceptSelf(self, nums: List[int]) -> List[int]:
        n = len(nums)
        answer = [1] * n

        # Pass 1 (left to right): answer[i] becomes the product of everything to the LEFT of i.
        prefix = 1
        for i in range(n):
            answer[i] = prefix      # write BEFORE folding nums[i] in, so i is excluded
            prefix *= nums[i]

        # Pass 2 (right to left): fold in the product of everything to the RIGHT of i.
        suffix = 1
        for i in range(n - 1, -1, -1):
            answer[i] *= suffix     # again: multiply BEFORE folding nums[i] in
            suffix *= nums[i]

        return answer
```

---

# 10. Optimal Complexity

## Time Complexity

**Θ(n)** — and it is worth being exact, because the constant is small and that is part of why this
solution is the accepted one.

The first loop runs exactly `n` times; each iteration does one array store and one multiplication.
The second loop also runs exactly `n` times; each iteration does one array read, one multiply, one
store, and one more multiplication. There is no nesting, no recursion, no hashing, and no
data-dependent branching. Total: `2n` iterations and exactly `4n` arithmetic/memory operations, so
`Θ(n)` with a constant of roughly 2 passes. Both passes are sequential walks over contiguous
memory, so they are also cache-friendly — relevant if the interviewer asks why this beats a
"clever" solution with the same asymptotics.

Compare the intermediate two-array version: same `Θ(n)`, but three passes and two extra
allocations.

## Space Complexity

**O(1) auxiliary.** The only state that survives between iterations is `prefix`, `suffix`, `n` and
the loop index — four scalars, independent of `n`. The `answer` array is `Θ(n)`, but it is the
required output, and the problem's follow-up explicitly excludes it from the accounting. There is
no recursion, so no stack.

Be careful to state it as "`O(1)` **extra** space, output excluded" rather than plain `O(1)` —
returning `n` numbers obviously requires `n` cells, and glossing over that reads as imprecision.

---

# 11. Why Is This Optimal?

**Time: yes, with a two-sided argument.**

- *Output bound.* The function must produce `n` values, so it performs `Ω(n)` writes no matter
  what.
- *Input bound.* It must also read every element. Suppose an algorithm never inspects index `k` on
  the input `nums = [1] * n`, whose answer is all `1`s. An adversary sets `nums[k] = 2`; now every
  `answer[j]` with `j != k` becomes `2` while `answer[k]` stays `1`. The algorithm cannot
  distinguish the two inputs, so it is wrong on one of them. Hence `Ω(n)` reads.

Our algorithm is `Θ(n)`, so it is optimal to within a constant factor.

**Space: yes, trivially.** `O(1)` auxiliary cannot be improved on — you cannot use less than a
constant number of registers — and the `Θ(n)` output is mandated by the return type. So the
follow-up's target is met and there is nothing left to give.

The only lever remaining is the constant. You can merge the two passes into a **single loop** that
walks both directions at once — index `i` from the left and `n-1-i` from the right, with both
accumulators updated in the same body. It still performs the same `2n` multiplications and touches
each element twice, so it is not asymptotically different; it just has one loop's worth less
overhead. It is also harder to read and easier to typo. Know it exists; write the two-pass version.

---

# 12. Correctness Reasoning

**Pass 1 establishes `answer[i] = L_i` for every `i`.** By induction on `i`. Before iteration `0`,
`prefix = 1 = L_0` (the empty product). If `prefix = L_i` on entry to iteration `i`, then the body
writes `answer[i] = L_i` and sets `prefix = L_i · nums[i] = L_{i+1}`, re-establishing the
hypothesis. So after the loop every slot holds its left product.

**Pass 2 establishes `answer[i] = L_i · R_i`.** By induction downward. Before iteration `n-1`,
`suffix = 1 = R_{n-1}`. If `suffix = R_i` on entry to iteration `i`, then since `answer[i]` still
holds `L_i` — pass 2 writes only to slot `i` during iteration `i`, so no earlier iteration of pass
2 can have touched it — the body sets `answer[i] = L_i · R_i` and then
`suffix = R_i · nums[i] = R_{i-1}`.

**`L_i · R_i` is the required answer.** `L_i` is the product over `j < i` and `R_i` the product
over `j > i`; these index sets are disjoint and their union is exactly `{j : j != i}`. Since
integer multiplication is associative and commutative, their product equals `∏_{j != i} nums[j]`.

**The in-place write is safe.** Pass 2's read of `answer[i]` happens in the same expression as its
write to `answer[i]` and nowhere else; the accumulator is built purely from `nums`, which is never
modified. So no slot's value is consumed after being overwritten, and the input is left intact for
the caller.

**Zeros need no special handling** — verified case by case in section 7 directly from the formula
`L_i · R_i`, not by inspection of the code.

**Termination and bounds.** Both loops are bounded `for` loops over `range(n)` and
`range(n-1, -1, -1)`; every index in `0 .. n-1` is visited exactly once by each, including index
`0` in the descending loop (`stop = -1` is exclusive).

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, `n = 2` | `[2,3]` → `[3,2]` | Loops written for `n >= 3`; `range(1, n-1)` style bounds | Pass 1 gives `[1,2]`, pass 2 gives `[1·3, 2·1] = [3,2]` |
| Exactly one zero | `[0,1,2,3]` → `[6,0,0,0]` | `ZeroDivisionError` in any division-based version; and it is the zero's *own* slot that carries the only non-zero answer | The zero is excluded from `L_z` and `R_z`, and appears in every other index's `L` or `R` |
| Two or more zeros | `[0,4,0]` → `[0,0,0]` | Zero-count case analysis done wrong — the `>= 2` branch is the one people forget, and without it the division version crashes | Every index still has a zero on one side, so `L_i · R_i = 0` |
| Zero at an end | `[1,2,3,0]` → `[0,0,0,6]` | Off-by-one that skips index `0` or `n-1` in the backward pass | The descending loop stops at `-1`, so index `0` is included |
| Negatives and sign flips | `[-1,-2,-3,-4]` → `[-24,-12,-8,-6]` | `abs()` reasoning, or tracking a "sign" separately from a magnitude | Ordinary signed multiplication; no sign bookkeeping exists |
| All ones | `[1,1,1,1]` → `[1,1,1,1]` | Initialising an accumulator to `0` instead of `1` — the empty product is `1` | `prefix` and `suffix` both start at `1` |
| Input must not be mutated | any | Using `nums` as scratch to save the output allocation | Both passes only read `nums`; all writes go to `answer` |
| Maximum scale, `n = 10^5` | `10^5` mostly-`1` values with a single `0` | `O(n²)` brute force times out (`10^10` steps) | Exactly `2n` iterations, two sequential passes |

---

# 14. Dry Run the Optimal Solution

`nums = [-1, 1, 0, -3, 3]` (official example 2, expected `[0, 0, 9, 0, 0]`). This input is worth
tracing because it has a zero in the middle *and* negatives, so it exercises everything at once.

**Pass 1 — left to right**, `prefix` starts at `1`:

| i | nums[i] | `prefix` before | write `answer[i]` | `prefix` after |
| -: | ------: | --------------: | ----------------: | -------------: |
| 0 | -1 | 1 | **1** | -1 |
| 1 | 1 | -1 | **-1** | -1 |
| 2 | 0 | -1 | **-1** | 0 |
| 3 | -3 | 0 | **0** | 0 |
| 4 | 3 | 0 | **0** | 0 |

`answer = [1, -1, -1, 0, 0]` — each slot holds the product of everything to its left. Note how the
zero at index 2 poisons every prefix *after* it, exactly as it should.

**Pass 2 — right to left**, `suffix` starts at `1`:

| i | nums[i] | `suffix` before | `answer[i]` before | `answer[i]` after | `suffix` after |
| -: | ------: | --------------: | -----------------: | ----------------: | -------------: |
| 4 | 3 | 1 | 0 | **0** | 3 |
| 3 | -3 | 3 | 0 | **0** | -9 |
| 2 | 0 | -9 | -1 | **9** | 0 |
| 1 | 1 | 0 | -1 | **0** | 0 |
| 0 | -1 | 0 | 1 | **0** | 0 |

`answer = [0, 0, 9, 0, 0]` ✓

Row `i = 2` is the payoff: it is the only index whose answer is non-zero, and it got there because
the zero was folded into `suffix` **after** `answer[2]` was multiplied — the write-before-accumulate
rule, doing its job. Swap those two lines and `answer[2]` becomes `-1 · 0 = 0` and the answer is
all zeros.

---

# 15. How I Would Explain This While Coding

> "The definition of `answer[i]` is a product over every index except `i`. That index set isn't
> contiguous, but it splits into two contiguous pieces — everything left of `i` and everything
> right of `i` — and multiplication doesn't care about grouping, so `answer[i]` is
> left-product times right-product.
>
> The brute force recomputes both of those from scratch for each `i`, which is `O(n²)`. But the
> left products form a chain: each one is the previous one times one more element. So a single
> left-to-right sweep with one accumulator gives me all `n` of them, and a right-to-left sweep
> gives me the other `n`.
>
> I'll skip the two auxiliary arrays and write the prefix products straight into the output array,
> then do the backward pass multiplying in a scalar suffix. That's `O(1)` extra space, which is
> what the follow-up asks for.
>
> The one thing I have to get right in both loops is the order: store into `answer[i]` first,
> *then* multiply `nums[i]` into the accumulator. If I do it the other way round, `nums[i]` ends
> up inside its own answer.
>
> And notice I never write an `if` for zeros. A zero is just a factor — it lands in the prefixes
> after it and the suffixes before it, so every index except the zero's own gets a zero
> automatically, and if there are two zeros everything is zero. That's why this is better than
> dividing the total product by `nums[i]`: that version needs three separate zero cases, and it's
> banned anyway."

---

# 16. How I Should Code It in an Interview

1. Say the decomposition — `answer[i] = left(i) · right(i)` — out loud and write it as a comment
   before writing any loop. It is the whole idea and it anchors everything else.
2. Allocate `answer = [1] * n` and say it will temporarily hold prefix products.
3. Write pass 1 with a named `prefix` scalar. Say "store, then accumulate" as you type the two
   lines.
4. Write pass 2 with a named `suffix` scalar and the descending range. Say "same order: multiply,
   then accumulate".
5. Return `answer`. Do not add a zero check anywhere — and say that you are deliberately not
   adding one, and why.

The order-of-operations traps that actually bite on this problem:

- **Store before you accumulate.** `answer[i] = prefix; prefix *= nums[i]` — not the reverse. If
  you accumulate first, `answer[i]` includes `nums[i]` itself and you have computed prefix products
  *inclusive* of `i`. The symptom is loud on the first example: `[1,2,3,4]` returns `[24,24,24,24]`
  instead of `[24,12,8,6]`. This is the same class of mistake as "look up the complement before
  inserting" in *Two Sum* — one line's ordering carries the entire correctness argument.
- **The backward range must reach index `0`:** `range(n - 1, -1, -1)`. Writing
  `range(n - 1, 0, -1)` silently leaves `answer[0]` holding only its prefix (which is `1`), so
  `[1,2,3,4]` returns `[1,12,8,6]` — wrong in exactly one position, which is the kind of bug that
  survives a careless test.
- **Initialise both accumulators to `1`, never `0`.** The product of no elements is `1`. A `0`
  initialiser zeroes the entire output, which at least fails loudly.
- **Do not reuse one variable for both accumulators.** Two separate names, `prefix` and `suffix`.
  Reusing `prefix` for the backward pass without resetting it to `1` carries the whole array's
  product into pass 2 and corrupts everything.
- **Do not write into `nums`.** The accumulators are built from `nums` during both passes; if you
  used it as scratch, pass 2 would read values you already destroyed.
- **Do not add zero special-casing.** It is not needed, it cannot help, and each extra branch is a
  place to be wrong. If you catch yourself typing `if 0 in nums:` you have slipped back into the
  division mindset.

A precision note on `answer = [1] * n`: with the code as written, pass 1 *assigns* every slot, so
the fill value is only an allocation detail and `[0] * n` would work equally well. It becomes
load-bearing the moment you write `answer[i] *= prefix` in pass 1 as well (which some people prefer
for symmetry) — then a `0` fill zeroes everything. Knowing which of your initialisers are
load-bearing is a good habit to demonstrate.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 2, 3, 4]
Expected: [24, 12, 8, 6]
The happy path with no zeros. Catches the store-vs-accumulate ordering bug, which returns
[24, 24, 24, 24] here, and catches a backward loop that stops at index 1, which returns
[1, 12, 8, 6].
```

```text
nums = [-1, 1, 0, -3, 3]
Expected: [0, 0, 9, 0, 0]
Exactly one zero, in the middle, with negatives. The single most important test: it is the case
where division is undefined at precisely the one index whose answer is non-zero.
```

```text
nums = [0, 4, 0]
Expected: [0, 0, 0]
Two zeros. Catches a zero-count special case that handles "exactly one zero" but falls through to
a division for two, which raises ZeroDivisionError.
```

```text
nums = [2, 3]
Expected: [3, 2]
Minimum length. Catches loop bounds written for n >= 3 and confirms the empty-product convention:
each answer is a single element, produced as 1 * other or other * 1.
```

```text
nums = [1, 1, 1, 1]
Expected: [1, 1, 1, 1]
All ones. Catches an accumulator initialised to 0, which would return all zeros.
```

```text
nums = [1] * 100000 with nums[7] = 0
Expected: all zeros except answer[7] == 1
The constraint maximum with the zero case. Catches an O(n^2) solution (10^10 operations) and
confirms the two passes cover the full array.
```

---

# 18. Common Interview Mistakes

- **Using division anyway.** The statement forbids it; ignoring an explicit constraint is a worse
  signal than a slow solution. If you genuinely think it is the better engineering answer, say so
  and *then* write the required one.
- **Dividing without handling zeros**, producing a `ZeroDivisionError` on the second official
  example. And handling one zero but not two, which crashes on `[0,4,0]`.
- **Accumulating before storing**, so each element appears in its own answer.
- **A backward loop that stops at index 1** (`range(n-1, 0, -1)`), leaving `answer[0]` wrong.
- **Initialising `prefix`/`suffix` to `0`** — the empty product is `1`.
- **Building two auxiliary arrays and stopping there.** It is correct and `O(n)`, and it is a fine
  intermediate step to say out loud, but the follow-up explicitly asks for `O(1)` extra space and
  the fold is three lines. Present the two-array version as a stepping stone, not as your answer.
- **Claiming `O(1)` space while allocating `prefix` and `suffix` arrays**, or claiming it without
  the "output excluded" qualifier.
- **Mutating `nums`** to avoid allocating the output, which breaks the second pass and the
  caller's data.
- **Adding zero special-cases to the prefix/suffix solution "for safety".** They are dead code that
  can only introduce bugs; be able to explain why the algorithm is already correct on zeros.
- **Reciting "overflow" as the reason division fails here.** On this problem the whole-array
  product is guaranteed to fit in 32 bits. The reason is zeros (and the explicit ban). Being
  precise about *which* objection applies is exactly the kind of thing interviewers notice.

---

# 19. Pattern Recognition

## Main Pattern

**Prefix/suffix aggregates** — when each answer depends on "everything before me" combined with
"everything after me", precompute both directions in one sweep each and combine per index:

```text
left[i]  = left[i-1]  ∘ a[i-1]        (sweep forwards,  left[0]    = identity)
right[i] = right[i+1] ∘ a[i+1]        (sweep backwards, right[n-1] = identity)
answer[i] = left[i] ∘ right[i]
```

`∘` can be `+`, `·`, `max`, `min`, `gcd`, matrix multiplication, string concatenation — anything
associative with an identity element. When it also has an **inverse** (like `+` for integers, or
XOR), you can shortcut to `total ∘ inverse(a[i])`. When it does not — `max` has no inverse, and
`·` loses its inverse exactly at `0` — the prefix/suffix construction is the general answer. This
problem is engineered to make you feel that distinction.

## What clues should make me think of it?

- The answer for index `i` is an aggregate over **everything except `i`**, or over a *complement*
  of a range — the range with a hole in it.
- You need `n` overlapping aggregates, and consecutive ones differ by only one or two terms.
- The problem says "without division", "without subtraction", or otherwise forbids the inverse
  operation. That phrasing is practically a signature of this pattern.
- The follow-up asks for `O(1)` extra space with the output excluded — that specific phrasing means
  "fold your two arrays into the output plus a scalar".
- The aggregate is associative, so the split at index `i` is legitimate.

## When should I NOT use this pattern?

- **When the operation has a cheap inverse and the input is safe for it.** Sum-except-self is just
  `total - nums[i]`, and XOR-except-self is `total ^ nums[i]`. Building prefix/suffix arrays there
  is over-engineering — unless the interviewer bans subtraction, which is the same lesson wearing a
  different hat.
- **When the array is updated between queries.** Prefix arrays are static; a single point update
  invalidates `O(n)` of them. Use a Fenwick/segment tree, or (for products specifically) maintain
  the running product of non-zero values plus a zero count.
- **When the ranges are arbitrary `[l, r]` rather than complements of a point.** Product over an
  arbitrary range from prefix products would require dividing them, which brings back both the ban
  and the zero problem; a segment tree handles it in `O(log n)` per query.
- **When each answer depends on the *order* of the other elements**, not just their aggregate. The
  split-and-recombine step assumes associativity and commutativity.

## Related pattern

*Trapping Rain Water* (problem 4) is the closest relative: prefix-max and suffix-max arrays
combined per index, then folded into two pointers for `O(1)` space — the identical two-arrays-to-
two-scalars move. *Find Pivot Index* (problem 75), *Running Sum of 1d Array* (problem 63) and
*Range Sum Query - Immutable* (problem 166) are the additive members of the family. *Contiguous
Array* (problem 141) and *Count Number of Nice Subarrays* (problem 129) use prefix sums plus a hash
map for a different job — counting ranges with a property, rather than evaluating one aggregate per
index.

---

# 20. Interview Follow-Ups

**"Now you *are* allowed to use division."**
Count zeros in one pass along with the product of the non-zero elements, then branch on the count:
`>= 2` → all zeros; `== 1` → the product of non-zeros at the zero's index, `0` everywhere else;
`0` → `total // nums[i]`. Same `O(n)` time and `O(1)` space, three branches instead of none. Full
code is in section 21. Point out that in a fixed-width language you would also have to reason about
whether `total` overflows even when the answers do not.

**"Do it in one pass instead of two."**
Walk `i` from the left and `n-1-i` from the right inside the same loop, updating both accumulators
in one body. It performs the same `2n` multiplications — each element is still touched twice — so it
is a constant-factor tweak, not an asymptotic one. Mention it, do not lead with it.

**"What about sum of all elements except self? Or XOR? Or max?"**
This is the question that tests whether you learned the pattern or the trick. Sum has an inverse:
`total - nums[i]`, `O(n)` and no arrays. XOR is its own inverse: `total ^ nums[i]`. **Max has no
inverse**, so max-except-self needs exactly this prefix/suffix construction — or the specialised
trick of tracking the two largest values and their positions. Being able to sort operations into
"invertible" and "not" is the transferable lesson.

**"Elements change over time — support point updates and per-index queries."**
Prefix arrays are dead as soon as `nums` mutates. Two options: a segment tree over products
(`O(log n)` per update and per range query), or, since the query is always "everything except one",
maintain the count of zeros and the running product of all non-zero elements — an update is `O(1)`
and a query is the same three-case zero analysis in `O(1)`.

**"Give me the product of an arbitrary range `[l, r]`, not just the complement of a point."**
Prefix products alone cannot do it without division, and division is unsafe with zeros. Build a
segment tree for `O(log n)` queries; or store prefix products of non-zero values together with a
prefix count of zeros, so a range containing a zero answers `0` and otherwise you divide the two
prefix products — legal only because you have proved no zero is inside.

**"Answers must be taken modulo a prime `p`."**
Division becomes multiplication by a modular inverse (Fermat: `x^(p-2) mod p`), which fails exactly
when `nums[i] ≡ 0 (mod p)` — the zero problem again, in a new costume. Prefix/suffix products
modulo `p` need no inverses at all and stay `O(n)`.

**"Do it without allocating the output array either."**
Not possible — you must return `n` values. What you *can* do is return a generator or fill a
caller-provided buffer, which is the realistic systems answer.

---

# 21. Alternative Optimal Approach

**Total product with division and explicit zero counting.**

Worth writing out precisely because it is the approach the statement forbids, and because seeing it
side by side is the fastest way to understand *why* it is forbidden.

```python
from typing import List


class DivisionSolution:
    def productExceptSelf(self, nums: List[int]) -> List[int]:
        zero_count = 0
        product_of_nonzeros = 1

        for value in nums:
            if value == 0:
                zero_count += 1
            else:
                product_of_nonzeros *= value

        if zero_count >= 2:
            # Every position still has at least one zero on the other side.
            return [0] * len(nums)

        if zero_count == 1:
            # Only the single zero's own position escapes being multiplied by it.
            return [product_of_nonzeros if value == 0 else 0 for value in nums]

        return [product_of_nonzeros // value for value in nums]
```

- **Time:** `O(n)` — one counting pass plus one output pass.
- **Space:** `O(1)` auxiliary.

So it matches the optimal solution's complexity exactly. What it does not match is robustness:

- It **violates the stated rule** against division, which by itself makes it a wrong answer to this
  question.
- It needs **three branches**, and the `zero_count >= 2` branch is the one people omit — dropping
  it does not produce a wrong number, it produces a `ZeroDivisionError` on inputs as ordinary as
  `[0,4,0]`.
- The division must be **exact**. In Python `//` is safe here because the remainder is genuinely
  zero, but writing `/` gives floats and destroys large values silently; in C or Java you rely on
  truncation being exact, which it is only because the division has no remainder. That is one more
  invisible assumption the prefix/suffix version does not make.
- It generalises to nothing. Change the operation from `·` to `max` and this approach has no
  analogue at all, while the prefix/suffix version needs one character changed.

**Which to write in an interview:** the prefix/suffix solution from section 9, every time. Keep this
one in your pocket for the "what if division were allowed" follow-up, and use it to demonstrate
that you rejected division for a reason rather than because you were told to.

The **two-array prefix/suffix version** shown in section 6 is the other alternative worth naming: it
is the same algorithm before the space fold, it is easier to write correctly under pressure, and it
is a perfectly acceptable answer if you then say "and I can drop both arrays by writing the prefixes
into the output and carrying the suffix in a scalar" — which is the answer to the follow-up anyway.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Prefix/suffix aggregates — complement of an index = left product × right product
**Brute Force:** For each `i`, multiply every `j != i`
**Brute Time:** `O(n²)` — `n(n-1)` multiplications, `10^10` at `n = 10^5`
**Bottleneck:** The product of everything left of `i` (and right of `i`) is recomputed from scratch
for every `i`, though consecutive ones differ by a single factor
**Key Insight:** `∏_{j≠i} = (∏_{j<i}) · (∏_{j>i})`; each family is a running product, so one
forward sweep and one backward sweep produce all `2n` of them — and a zero needs no special case
because it simply lands in the products that should be zero
**Optimal Algorithm:** Pass 1 left→right writing `prefix` into `answer[i]` then folding in
`nums[i]`; pass 2 right→left multiplying a scalar `suffix` into `answer[i]` then folding in
`nums[i]`
**Optimal Time:** `Θ(n)` — exactly `2n` iterations, two sequential passes
**Optimal Space:** `O(1)` auxiliary (output excluded, as the follow-up permits)
**Invariant:** Entering iteration `i` of pass 1, `prefix = ∏_{j<i} nums[j]`; entering iteration `i`
of pass 2, `suffix = ∏_{j>i} nums[j]` and `answer[i]` still holds its pass-1 prefix
**Main Edge Case:** Exactly one zero — every other index is `0` and the zero's own index holds the
product of the rest; then two zeros, where everything is `0`
**Main Coding Trap:** Write to `answer[i]` **before** folding `nums[i]` into the accumulator, in
both passes; and let the backward loop run to index `0` (`range(n-1, -1, -1)`)

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`/`.java`/
`.cpp` files, no notebooks. Searches by title ("Product of Array Except Self"), by LeetCode slug
(`product-of-array-except-self`), by problem number (238) and by normalised filename returned
nothing.

If an implementation appears here later, check it against five things: (a) is there any `/` or `//`
in it at all — the statement bans division; (b) does the second loop use `range(n - 1, -1, -1)`
rather than stopping at `1`; (c) in both loops, is `answer[i]` touched *before* `nums[i]` is folded
into the accumulator; (d) does it survive `[-1,1,0,-3,3]` and `[0,4,0]` without a crash or a wrong
non-zero entry; and (e) does it allocate `prefix`/`suffix` arrays, which is correct but forfeits the
`O(1)`-extra-space follow-up.
