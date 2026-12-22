# Single Number

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/single-number
**Topics:** Array, Bit Manipulation
**Main Pattern:** XOR fold (self-inverse operator cancels duplicates)
**CSV Position:** 147
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed a non-empty integer array in which **every value occurs exactly twice, except one
value which occurs exactly once**. Return that lone value.

The details that shape the solution:

- The guarantee is total, not approximate. There is exactly one loner and every other value has
  multiplicity exactly 2 — not "at most two", not "an even number of times". We never have to
  detect a malformed input or choose between two candidates.
- We return the **value**, not its index. So position is irrelevant, and any algorithm may
  process the elements in whatever order it likes. That freedom is a bigger hint than it looks.
- The array is **unsorted** and may contain negatives and zero (`-3·10⁴ ≤ nums[i] ≤ 3·10⁴`).
- Length is `1 ≤ n ≤ 3·10⁴`, and it is necessarily **odd** — `2k` paired elements plus one.
- The stated requirement is the real problem: **linear runtime and constant extra space.**
  Without that line this is a five-second `Counter` exercise. With it, the two obvious solutions
  — a hash map and a sort — are both explicitly disqualified, and you are being asked to find
  the third thing.

What makes it hard: not the code, which is three lines. What is hard is *arriving* at XOR rather
than recalling it. The reasoning chain is "duplicates must cancel → I need an operator that
undoes itself → what operator is its own inverse?", and being able to walk that chain out loud
is the entire value of this problem in an interview.

---

# 2. What Should I Say First in an Interview?

Order that works:

1. Restate, stressing "exactly twice" and "exactly once" — the exactness is what the trick
   depends on.
2. Point out that we return a value, not a position, so order does not matter. Say why that
   matters: it means the answer is a *fold* over an unordered collection, so whatever operator
   we use must be commutative and associative.
3. Give the O(n²) counting baseline, then immediately give the O(n)-time/O(n)-space hash version
   — and then say why the hash version does not satisfy the stated requirement.
4. Only then reason your way to XOR. Do not produce it as a rabbit from a hat.

Something you could actually say:

> "Every value shows up twice except one, and I want that one — the value, not where it is. So
> position doesn't matter at all, which means I can process the array in any order. The dumb
> version is to count occurrences of each element by scanning for it, which is O(n²). The
> obvious fix is a hash map or a set, which gets me linear time — but that's O(n) space and the
> problem says constant space, so it's out. Sorting and looking at pairs is O(1) space but
> O(n log n) time, so that's out too. So I need something that consumes the array in one pass
> and keeps only a constant amount of state. The key property is that duplicates have to *cancel
> out* — if I could combine values with some operation where combining a value with itself gives
> me back nothing, then folding the whole array would leave exactly the unpaired value. That
> operation is XOR: `a ^ a == 0`, `a ^ 0 == a`, and it's commutative and associative, so I can
> reorder the array however I like. XOR everything together and what's left is the answer."

---

# 3. Clarifying Questions

Genuinely open here:

- Is the "exactly twice" guarantee something I can rely on, or should I handle an element that
  appears three or more times? (This matters — the XOR fold answers "which values appear an odd
  number of times", so it survives multiplicities of 4 or 6 but breaks on 3.)
- Am I allowed to modify `nums`? (Relevant only for the sort-based alternative.)
- Does "constant extra space" mean I may not allocate a set, or may not allocate anything that
  grows with `n`? (Same thing in practice, but asking shows you know sorting in place also costs
  O(log n) stack in most implementations.)
- Should I return the value or its index? (The statement says value; confirming it is cheap.)

Do **not** ask whether values can be negative or whether the array is sorted — the constraints
state the range explicitly and nothing suggests order.

**Which constraints actually decide the algorithm:** `n ≤ 3·10⁴` alone would let O(n²) squeak
by in a fast language but not in Python — measured on this machine, the O(n²) scan takes about
1.0 s at n ≈ 6000 and therefore roughly 26 s at the maximum n ≈ 30000, versus 1.4 ms for the XOR
fold. But the binding constraint is not `n`; it is the **"constant extra space"** requirement,
which single-handedly rules out `Counter`, `set`, and any auxiliary array. The value range
`±3·10⁴` is *not* a useful constraint here — it would permit a 60001-slot counting array, but
that array is O(range) space and would be judged as violating the requirement in spirit, and it
would break the moment values became 32-bit.

---

# 4. What Should I Notice?

### "Every element appears twice except for one"

This is a **parity** statement, not a counting statement. Rephrase it: every value has *even*
multiplicity except one, which has *odd* multiplicity. Once you say the word "parity", you are
one step from mod-2 arithmetic, and mod-2 arithmetic on integers is bitwise XOR. The reframing
from "count occurrences" to "track parity" is the whole insight, and it is worth saying in those
words because it is what generalises (see the mod-3 version in section 20).

### We return a value and never an index

The answer does not depend on where anything sits. So the computation is a **fold** — combine
elements one at a time into an accumulator — and since the array order is arbitrary, the
combining operator must be **commutative and associative** or the result would depend on the
order we happened to receive. That is a genuine structural requirement, not decoration: it is
what licenses the proof in section 12, where we mentally reorder the array to put each pair
side by side.

### "Linear runtime, constant extra space"

Read this as a list of things you are being told *not* to do:

- O(n) space → no `Counter`, no `set`, no dictionary, no auxiliary array, no bucket array.
- O(n log n) time → no sorting.
- That leaves: one pass with O(1) state.

A single pass with constant state can only carry a fixed number of scalars. So the entire array
must be compressible into one accumulator without loss of the one fact we need. Very few
operations do that. This is the point in the reasoning where "bit manipulation" becomes the only
family left standing, and the constraint line is what tells you so.

### The array length is odd

`2k + 1`. Small observation, but it confirms the structure and it is a free sanity check you can
mention: if a candidate implementation ever needs an even-length array, it has misread the
problem.

### Values may be negative and may be zero

Two traps hide here. **Zero as the answer** breaks any implementation that uses a falsy check or
a sentinel like `-1` to mean "not found". **Negatives** break any implementation that reasons
about bits as if they were unsigned — though in this particular solution they are harmless,
because Python models integers as two's complement with infinite sign extension and `a ^ a` is 0
regardless of sign. In a 32-bit language you would say the same thing about `int`. It is the
*mod-3* follow-up where negatives genuinely bite in Python (section 20).

---

# 5. Brute-Force Approach

## Intuition

Take the definition at face value. For each element, count how many times that exact value
occurs in the array by scanning the whole array. Whichever element has a count of exactly 1 is
the loner. No structure exploited, no memory between elements.

## Algorithm

1. For `i` from `0` to `n - 1`:
   1. Set `occurrences = 0`.
   2. For `j` from `0` to `n - 1`: if `nums[j] == nums[i]`, increment `occurrences`.
   3. If `occurrences == 1`, return `nums[i]`.
2. Return `-1` — unreachable under the problem's guarantee, but it keeps the function total.

Note the inner loop starts at `0`, not `i + 1`: we are counting all occurrences of the value,
including the one at index `i` itself, so a count of 1 means "appears nowhere else".

## Python Code

```python
from typing import List


class Solution:
    def singleNumber(self, nums: List[int]) -> int:
        n = len(nums)
        for i in range(n):
            occurrences = 0
            for j in range(n):
                if nums[j] == nums[i]:
                    occurrences += 1
            if occurrences == 1:
                return nums[i]
        return -1  # unreachable given the problem guarantee
```

## Time Complexity

The outer loop runs up to `n` times; each iteration runs the inner loop a full `n` times with
one comparison per step. That is `n × n = n²` comparisons in the worst case, i.e. **O(n²)**.

The worst case is real and easy to construct: put the loner **last**. Then the outer loop
performs `n` full inner scans before it finds a count of 1. The best case — loner first — is
still O(n) because that first inner scan alone reads the whole array, so there is no input on
which this beats linear.

Concretely measured on this machine: n = 3001 takes 0.24 s, n = 6001 takes 1.03 s (a 4×
increase for a 2× input, confirming the quadratic), which extrapolates to roughly 26 s at the
maximum n = 29999.

## Space Complexity

**O(1)** auxiliary — two loop indices and a counter. Ironically the brute force already
satisfies the *space* half of the requirement; it is only the time half it fails. That is worth
noticing, because it means the optimisation must preserve O(1) space rather than buy speed with
memory, which is what rules out the hash-set solution that most candidates reach for first.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is specific and double:

**1. Every element re-derives the same census.** The inner scan at `i = 0` reads all `n`
elements and learns the entire multiset. Then it throws that away, and `i = 1` reads all `n`
elements again. Nothing is carried between outer iterations.

**2. Each paired value gets its census computed twice.** If value `v` appears at indices `p` and
`q`, the algorithm runs a full scan at `i = p` to conclude "count 2", then runs another full
scan at `i = q` to conclude "count 2" again. Half the outer iterations are literally duplicate
computations of an answer already discarded.

The intermediate fix — a `Counter` or a `set` you toggle membership in — kills both wastes and
gets to O(n) time, but at O(n) space. **That solution is correct and would be accepted by most
interviewers, and it is exactly what the problem's follow-up line forbids.** So the real
bottleneck to attack is not time; it is *memory*: how do you keep a census of `n` values in a
constant number of variables?

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Time-wise: the census. Space-wise — and this is the version of the question that actually
matters here — the intermediate hash solution stores **every distinct value it has seen** in
order to answer one yes/no question per value ("have I seen this before?"). At the end, all but
one of those stored entries turn out to be irrelevant: the paired values were inserted, matched,
and removed, and only the loner survives. We are paying O(n) memory to hold information that is
guaranteed to cancel itself out.

Say that precisely: **the set-based solution stores data that it knows in advance will be
deleted.** That is the redundancy to remove.

## What information do I wish I had?

> "I don't actually need to know *which* values I've seen. I only need one thing at the end: the
> value whose count is odd. I wish I could combine every element into a single accumulator in
> such a way that seeing a value a second time **undoes** seeing it the first time — so the
> pairs erase themselves as they arrive and nothing needs to be stored."

Write down what such an operator `⊕` would have to satisfy. Let `e` be the empty accumulator:

1. `a ⊕ a = e` — a value combined with itself vanishes. (Self-inverse.)
2. `a ⊕ e = a` — the empty accumulator changes nothing. (Identity.)
3. `a ⊕ b = b ⊕ a` and `(a ⊕ b) ⊕ c = a ⊕ (b ⊕ c)` — commutative and associative, so the result
   does not depend on the arbitrary input order. (This is not optional; without it the fold's
   answer would depend on how the array happened to be shuffled.)

If such an operator exists, then folding the array gives, after mentally reordering the pairs
next to each other:

```
(x₁ ⊕ x₁) ⊕ (x₂ ⊕ x₂) ⊕ ... ⊕ (x_k ⊕ x_k) ⊕ loner
= e ⊕ e ⊕ ... ⊕ e ⊕ loner
= loner
```

The whole solution falls out of the algebra. Nothing about arrays, nothing about bits — yet.

## What data structure or technique provides that?

Not a data structure — an **operator**. And the search for one is short:

- Addition? `a + a = 2a ≠ 0`. Fails property 1.
- Subtraction? `a - a = 0`, good, but it is neither commutative nor associative. Fails 3.
- Multiplication? `a × a = a²`. Fails 1, and zeros destroy everything.
- Min/max? Idempotent (`min(a,a) = a`), which is the opposite of what we want.
- **Bitwise XOR?** `a ^ a = 0`, `a ^ 0 = a`, and it is both commutative and associative because
  it operates bit-by-bit and each bit is addition modulo 2. **All three properties hold.**

XOR is the operator we designed by requirement, not the one we remembered. In algebraic terms,
the 32-bit integers under XOR form the group `(Z/2)³²` — an elementary abelian 2-group, in which
*every element is its own inverse*. That property is precisely requirement 1, and XOR is
essentially the only natural operation on machine integers that has it.

The bit-level view makes the correctness immediate. Look at one bit position `b` in isolation.
XOR-ing all the numbers computes the **parity** (sum mod 2) of the bits at position `b` across
the whole array. A value that appears twice contributes its bit `b` twice — either `0 + 0` or
`1 + 1` — and both are `0` mod 2. So every paired value contributes nothing to any column. The
loner contributes its own bit `b`. Therefore column `b` of the result equals bit `b` of the
loner, for every `b` — so the result *is* the loner.

## What complexity does that remove?

Against the brute force: the inner loop disappears entirely. `n` scans of `n` elements become
one scan of `n` elements, each doing a single machine-word XOR. **O(n²) → O(n).**

Against the intermediate hash solution: the storage disappears. `n` dictionary entries become
one integer. **O(n) space → O(1) space.** And it removes hashing overhead too — an XOR is a
single CPU instruction, whereas a dict insert computes a hash, probes a table, and occasionally
resizes it.

That second reduction is the one the problem is actually testing. Most candidates get to O(n)
time quickly; the interesting step is recognising that the *memory* is buying you nothing
because the information it holds is self-cancelling.

---

# 7. Optimal Approach

## Core Idea

Fold the array with XOR, starting from 0. Every value that appears an even number of times
cancels itself to 0 somewhere in the fold; 0 is the identity so those contribute nothing; the
one value with odd multiplicity survives untouched.

## Why This Works

Three facts do all the work, and they should be stated as three facts, not as one hand-wave:

1. **`a ^ a == 0`** — XOR is self-inverse. Bit by bit, `0^0 = 0` and `1^1 = 0`.
2. **`a ^ 0 == a`** — 0 is the identity. Bit by bit, `0^0 = 0` and `1^0 = 1`.
3. **XOR is commutative and associative** — because it is defined independently on each bit
   position as addition modulo 2, and addition mod 2 is commutative and associative.

Fact 3 is what permits the rearrangement. The array arrives in arbitrary order, but the value of
`x₀ ^ x₁ ^ ... ^ x_{n-1}` is unchanged by any permutation of the terms. So we may *think of* the
array as sorted with each pair adjacent, even though we never touch it. Then fact 1 collapses
every pair to 0, and fact 2 makes those zeros disappear, leaving the loner alone.

## Invariant

**After processing the first `k` elements, `unique` equals the XOR of `nums[0..k-1]`, which — by
the same cancellation argument applied to the prefix — equals the XOR of exactly those values
that have appeared an *odd* number of times among the first `k` elements.**

The second half of that sentence is the useful form, because it explains the intermediate states
rather than only the final one. Trace `[4,1,2,1,2]`: after 3 elements the odd-multiplicity
values are `{4, 1, 2}` and the accumulator is `4^1^2 = 7`; after 4 elements, `1` has become even
so the odd set is `{4, 2}` and the accumulator is `6`; after 5, `2` becomes even too, the odd
set is `{4}`, and the accumulator is `4`. The invariant holds at every step, and at `k = n` the
odd-multiplicity set is exactly `{loner}` by the problem's guarantee.

Initialisation is `unique = 0`: the XOR of the empty prefix, whose odd-multiplicity set is empty
— consistent, since the XOR of no values is the identity 0.

---

# 8. Step-by-Step Optimal Algorithm

1. Initialise an accumulator `unique = 0`. This is the identity element, and it is also the
   correct answer for an empty array, so it is not an arbitrary choice.
2. For each `value` in `nums`:
   1. Set `unique = unique ^ value` (in Python, `unique ^= value`).
3. After the loop, `unique` holds the XOR of every element. By the cancellation argument this is
   the one value with odd multiplicity.
4. Return `unique`.

There is no early exit, no branching, and no special case for `n = 1` — a single-element array
runs the loop once and returns `0 ^ nums[0] == nums[0]`.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def singleNumber(self, nums: List[int]) -> int:
        unique = 0
        for value in nums:
            unique ^= value  # pairs cancel to 0; 0 ^ x leaves x untouched
        return unique
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n)**, worst case — not merely expected. The loop body executes exactly `n` times, once per
element, with no nesting and no early exit. Each body is a single XOR and a rebind, both O(1) on
machine-word integers. There is no hashing, so there is no expected-versus-worst-case gap of the
kind a dictionary solution would have. Every element is touched exactly once, ever.

(Pedantic note for completeness: Python's ints are arbitrary-precision, so XOR is O(w) in the
number of machine words. Here `|nums[i]| ≤ 3·10⁴` fits in one word, so `w = 1` and the bound is
a genuine O(n). The same caveat applies in any language with big integers.)

## Space Complexity

**O(1)** auxiliary — a single integer accumulator plus the loop variable. Nothing scales with
`n`, nothing is allocated inside the loop, and there is no recursion, so no stack growth. This
is what the problem's follow-up demands, and it is the only common solution that achieves it in
linear time.

---

# 11. Why Is This Optimal?

**Time is asymptotically optimal, with a real adversary argument.** Suppose an algorithm returns
a correct answer without reading some index `k`. Consider a valid input `I` in which the loner
sits at index `k` and has value `v`. The algorithm outputs `v`. Now build `I'` identical to `I`
except that `nums[k] = w` for some value `w` not otherwise present. `I'` is still a valid input
— `w` appears once, everything else still appears twice — and its correct answer is `w ≠ v`. The
algorithm cannot distinguish `I` from `I'` because it never read index `k`, so it outputs `v` for
both and is wrong on one. Hence every correct algorithm must read all `n` elements: **Ω(n)**.
This algorithm is O(n), so it is optimal in time up to constants.

**Space is optimal too**, trivially: O(1) auxiliary space cannot be improved on, and unlike most
problems there is no time/space trade being made — we get the best of both axes simultaneously.
That is unusual and worth remarking on, because in the majority of problems (e.g. *Two Sum*)
linear time is *bought* with linear space. Here the algebraic structure of the input makes the
memory unnecessary rather than merely cheaper.

The one honest caveat: this optimality depends on the exactness of the guarantee. Relax "twice"
to "three times" and XOR's self-inverse property no longer cancels anything, and the O(1)-space
solution becomes substantially more intricate (section 20).

---

# 12. Correctness Reasoning

**Setup.** Let the array contain values `p₁, p₁, p₂, p₂, …, p_k, p_k` (the `k` paired values,
each exactly twice) and one further value `L` (the loner), so `n = 2k + 1`.

**The fold's value is order-independent.** XOR is commutative and associative, so
`x₀ ^ x₁ ^ … ^ x_{n-1}` has the same value under any permutation of the terms. This lets us
evaluate the expression in a convenient order without changing the answer, even though the code
never reorders anything.

**Pairs vanish.** Reordered so each pair is adjacent, the expression is
`(p₁ ^ p₁) ^ (p₂ ^ p₂) ^ … ^ (p_k ^ p_k) ^ L`. By self-inverse, each parenthesised term is `0`,
giving `0 ^ 0 ^ … ^ 0 ^ L`. By identity, all the zeros drop out, leaving `L`.

**The accumulator equals the fold.** By the invariant in section 7, after the loop finishes
`unique` is exactly `nums[0] ^ nums[1] ^ … ^ nums[n-1]`, established by induction: it holds
vacuously at `k = 0` since `unique = 0` is the XOR of nothing, and each iteration extends the
prefix by one term via exactly one XOR. So `unique == L`.

**No initialisation bias.** Seeding with `0` is safe *because* `0` is the identity, not because
`0` is small or "empty". Seeding with any other constant `c` would return `c ^ L`, which is wrong
for every `c ≠ 0`. This is worth stating because seeding with `nums[0]` and iterating from index
1 is also correct — it is just the same fold with the first step done by hand — whereas seeding
with `-1` or `float('inf')` is not.

**Zero is not a special case.** If `L == 0`, the fold returns `0` and that is the correct answer.
Nothing in the code tests the accumulator for truthiness, so there is no path on which `0` is
mistaken for "nothing found".

**Termination.** A bounded `for` over a finite list with no back-jumps.

**What the algorithm actually computes, stated honestly:** the XOR of all values with odd
multiplicity. The problem guarantees that set has exactly one member. If the guarantee were
violated — say two values appeared once each — this code would return their XOR rather than
signalling an error. Knowing the precise thing your code computes, as opposed to the thing the
problem asks for, is what lets you answer the follow-ups in section 20 instantly.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, single element | `[1]` → `1` | Special-casing `n == 1`, or a loop that starts at index 1 after seeding with `nums[0]` and then never runs | `0 ^ 1 == 1`; the general loop needs no special case |
| The loner is `0` | `[0, 1, 1]` → `0` | Using a falsy check (`if not result`) or a `-1` sentinel to mean "not found" | The accumulator is returned unconditionally; `0` is a legitimate result, never a flag |
| Negative values | `[-1, -1, -2]` → `-2` | Assuming bits are unsigned, or shifting/masking without sign handling | Python XORs negatives as infinitely sign-extended two's complement, so `-1 ^ -1 == 0` exactly as for positives |
| Mixed signs with a zero answer | `[-3, 1, 1, -3, 0]` → `0` | Any accumulator seeded with something other than the identity | Seeding with `0` (the identity) is the only choice that leaves the fold unbiased |
| Loner at the very end | `[1, 1, 2, 2, 3]` → `3` | An early `return` inside the loop, or a brute force that gives up before the last index | There is no early exit; the fold consumes every element before returning |
| Loner at the very start | `[3, 1, 1, 2, 2]` → `3` | Seeding with `nums[0]` and then also including index 0 in the loop, double-counting it | The accumulator starts at `0` and each element is XOR-ed exactly once |
| Constraint extremes | `[30000, -30000, 30000]` → `-30000` | Fixed-width overflow when combining extreme magnitudes (a real risk in C/C++ with narrower types) | XOR never overflows — it produces no carries — and Python ints are unbounded regardless |
| Maximum size | ~30001 elements | An O(n²) fallback that times out | One pass, ~1.4 ms measured at this size |

---

# 14. Dry Run the Optimal Solution

`nums = [4, 1, 2, 1, 2]`, expected `4`. Binary shown on 4 bits, since no value exceeds 4.

| step | `value` | `unique` before | binary before | binary of value | `unique` after | odd-multiplicity set so far |
| ---- | ------: | --------------: | ------------- | --------------- | -------------: | --------------------------- |
| init | — | 0 | `0000` | — | 0 | `{}` |
| 1 | 4 | 0 | `0000` | `0100` | 4 | `{4}` |
| 2 | 1 | 4 | `0100` | `0001` | 5 | `{4, 1}` |
| 3 | 2 | 5 | `0101` | `0010` | 7 | `{4, 1, 2}` |
| 4 | 1 | 7 | `0111` | `0001` | 6 | `{4, 2}` — the 1 cancelled |
| 5 | 2 | 6 | `0110` | `0010` | **4** | `{4}` — the 2 cancelled |

Return `4`. Two things to note from the trace. First, the intermediate values (5, 7, 6) are
meaningless as answers — they are only meaningful as "the XOR of the odd-so-far set", which is
why the invariant is phrased that way. Second, the cancellations happen at steps 4 and 5, three
and two positions after the values first appeared: XOR does not need duplicates to be adjacent,
which is exactly the commutativity property being cashed in.

A second trace on the zero trap, `nums = [0, 1, 1]`: `0 ^ 0 = 0`, `0 ^ 1 = 1`, `1 ^ 1 = 0` →
returns `0`. An implementation that treated a zero accumulator as "nothing found" would report
failure on a perfectly valid input.

---

# 15. How I Would Explain This While Coding

> "The property I'm leaning on is that XOR undoes itself — `a ^ a` is zero — and that zero is
> the identity, `a ^ 0` is `a`. Plus XOR is commutative and associative, so the order I see the
> array in doesn't matter. Put those together and folding the whole array with XOR is the same
> as folding it after mentally sorting it so each duplicate pair sits together: every pair
> collapses to zero, all the zeros disappear, and the only thing left standing is the value that
> never had a partner.
>
> So: accumulator starting at zero — and zero specifically because it's the identity, not
> because it's a convenient placeholder. If I seeded with anything else I'd get that value XOR-ed
> into the answer. Then one loop, `unique ^= value`, and return.
>
> No special case for a single-element array: `0 ^ x` is `x`. No special case for the answer
> being zero either, because I never test the accumulator for truthiness — I just return it.
> That's one pass, so O(n) time worst case, not just expected, since there's no hashing anywhere.
> And O(1) space, which is what the problem asked for — a hash set would have been linear time
> too but linear space, and the whole point is that the space isn't needed because the duplicate
> information cancels itself out."

---

# 16. How I Should Code It in an Interview

1. Write `unique = 0` and **say why zero**: it is the XOR identity. Interviewers listen for this
   because it distinguishes understanding from memorisation.
2. Loop over **values**, not indices — `for value in nums:`. There is nothing positional in this
   algorithm, and using `range(len(nums))` invites an off-by-one that has no reason to exist.
3. `unique ^= value`. In Python `^` is XOR; `**` is exponentiation. Do not write `unique ^ value`
   without the assignment — it evaluates and discards, leaving `unique` at 0 and the function
   returning 0 for every input. This is the single most common typo here and it produces a
   *plausible-looking* wrong answer on any input whose loner is 0.
4. Return `unique` unconditionally, outside the loop.

Order-of-operations traps that actually bite here:

> **Do not return inside the loop.** There is no point at which the accumulator is known to be
> the answer before the last element has been consumed. On `[1,1,2,2,3]` the accumulator is 0
> after two elements and 0 again after four — a "return when it looks settled" heuristic returns
> 0, which is not even in the array.

> **Do not seed with `nums[0]` and then loop over the whole array.** That XORs the first element
> twice, cancelling it, and returns `loner ^ nums[0]`. If you want to seed with `nums[0]` — which
> is perfectly valid — you must iterate from index 1: `for value in nums[1:]`. Pick one and be
> consistent; seeding with `0` and looping over everything is the version with fewer moving parts.

> **Do not add a `set` "just to be safe".** It silently converts an O(1)-space solution into an
> O(n)-space one and fails the stated requirement while looking correct.

If you are asked to state the identities before coding, say all three — `a^a=0`, `a^0=a`,
commutative/associative — because the third is the one that makes the unsorted input legal, and
it is the one candidates skip.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [4, 1, 2, 1, 2]
Expected: 4
Official example with duplicates NON-adjacent and the loner first. Catches any solution that
assumes duplicates are next to each other (e.g. a pairwise scan without sorting first).
```

```text
nums = [1]
Expected: 1
Minimum input. Catches seeding with nums[0] and then iterating from index 1 in a way that
never runs the loop, and catches any special-case branch for short arrays.
```

```text
nums = [0, 1, 1]
Expected: 0
The loner is zero. Catches `if not result: return -1`, sentinel-based "not found" logic, and
the `unique ^ value` typo that leaves the accumulator at 0 (which passes this test by accident
but fails the next one — run both).
```

```text
nums = [-1, -1, -2]
Expected: -2
Negatives only. Catches unsigned-bit reasoning and any manual bit-extraction loop that forgets
sign extension. Also catches `abs()` creeping in anywhere.
```

```text
nums = [30000, -30000, 30000]
Expected: -30000
Constraint extremes with mixed signs, and the loner in the middle. Catches fixed-width
assumptions and confirms the fold is order-independent.
```

---

# 18. Common Interview Mistakes

- **Reaching for a `Counter`/`set` and stopping there.** It is correct and linear-time, but it
  is O(n) space and the problem explicitly asks for constant space. Present it as the stepping
  stone, then say why it is disqualified — do not present it as the final answer.
- **Writing `unique ^ value` instead of `unique ^= value`.** Python evaluates and discards; the
  function returns 0 always. It passes any test whose answer happens to be 0, which is why the
  `[-1,-1,-2]` test above matters.
- **Confusing `^` with exponentiation.** In Python `^` is XOR and `**` is power — the opposite
  of some other languages' conventions. Say "XOR" out loud when you type `^`.
- **Seeding the accumulator with `nums[0]` while still iterating over the full array**, which
  cancels the first element and returns `loner ^ nums[0]`.
- **Returning early from inside the loop** on the theory that the accumulator "looks like" the
  answer. The intermediate values are the XOR of the odd-so-far set and carry no such meaning.
- **Treating a zero result as "not found".** Zero is a legal input value and therefore a legal
  answer.
- **Sorting first and scanning pairs.** Correct, and O(1) extra space if the sort is in place —
  but O(n log n) time, which fails the stated requirement, and it mutates the caller's array.
- **Claiming XOR "works because of parity" without being able to say what parity of what.**
  The precise statement is: XOR computes, independently in each bit column, the sum modulo 2 of
  that column's bits. Being able to say that sentence is what makes the mod-3 follow-up tractable.
- **Asserting the solution generalises to "appears three times".** It does not — `a ^ a ^ a == a`,
  so triples do not cancel. That is a different algorithm (section 20).

---

# 19. Pattern Recognition

## Main Pattern

**XOR fold — collapsing a collection with a self-inverse, commutative, associative operator so
that duplicates annihilate and only the odd-multiplicity residue survives.**

## What clues should make me think of it?

- The problem describes multiplicities in terms of **even versus odd** — "appears twice except
  one", "appears an even number of times", "every element is paired". Parity is mod-2 arithmetic,
  and XOR *is* mod-2 arithmetic done bitwise in parallel.
- You are asked for **O(1) extra space alongside O(n) time** on an integer array. That
  combination eliminates hashing and sorting simultaneously, and there are only a handful of
  techniques left: bit tricks, in-place index marking (as in *First Missing Positive*), and
  cycle detection (as in *Find the Duplicate Number*). Which one applies is decided by the next
  clue.
- The answer **does not depend on element order or position**, which means the computation can
  be a fold and the operator must be commutative and associative.
- Values are **integers with no useful range guarantee** — so index-marking tricks that need
  values in `[1, n]` are unavailable, leaving bit manipulation.

## When should I NOT use this pattern?

- When duplicates come in groups of **three or more odd multiples**. `a^a^a = a`, so XOR does not
  cancel triples. Use per-bit counting modulo `k` instead (section 20).
- When you need the **count** or the **position** of the loner rather than its value. XOR
  destroys all positional information by design; recover it with a second pass if needed.
- When the array contains values you cannot XOR meaningfully — strings, floats, objects. The
  operator only exists for integer bit patterns.
- When **more than one** value has odd multiplicity and you need them individually. XOR returns
  their combined XOR, which is not decomposable in general — the two-loner case is solvable only
  because two elements can be separated by a single differing bit (section 20), and three or more
  cannot be separated this way.
- When the guarantee is soft ("at most one element may be unpaired"). XOR cannot distinguish
  "no loner" from "loner is 0"; you would need a separate existence check.

## Related pattern

**In-place index marking** solves the same shape of question (find the odd one out, O(1) space)
when values happen to lie in `[1, n]` — see *Set Mismatch* (problem 128) and *First Missing
Positive*. **Cycle detection** solves it when the array is interpretable as a function on
indices — *Find the Duplicate Number*. All three are answers to the same interview prompt,
"linear time, constant space, integer array"; which one applies is decided by what the values are
guaranteed to look like, and being able to name all three is the actual pattern-recognition win.

---

# 20. Interview Follow-Ups

**"What if every element appears three times except one?"** — *Single Number II, LeetCode 137.*

XOR is useless: `a ^ a ^ a == a`, so triples survive instead of cancelling. But the *bit-column*
view generalises perfectly. For each bit position, sum that column's bits across the whole array
and take the result **modulo 3**. Every tripled value contributes 0 or 3 to a column, both ≡ 0
mod 3, so the surviving residue is exactly the loner's bit.

```python
class SolutionII:
    def singleNumber(self, nums: List[int]) -> int:
        result = 0
        for bit in range(32):
            column = sum((value >> bit) & 1 for value in nums) % 3
            if column:
                result |= 1 << bit
        # Python ints are unbounded, so re-apply the 32-bit sign by hand.
        return result - (1 << 32) if result >= (1 << 31) else result
```

O(32n) = O(n) time, O(1) space. **The Python-specific trap is the last line.** Python integers
have no fixed width and no sign bit, so reassembling bit 31 produces a large *positive* number
(`2³¹`-ish) rather than a negative one. You must subtract `2³²` when the reconstructed value has
bit 31 set. In C++/Java the `int` type does this for you and the line disappears — this is a
genuine language-level difference worth flagging out loud. There is also a constant-space
bitwise state machine (`ones = (ones ^ x) & ~twos; twos = (twos ^ x) & ~ones`) that is slicker
and much harder to derive under pressure; mention it exists, code the bit-counting version.

**"What if exactly two elements appear once and the rest twice?"** — *Single Number III,
LeetCode 260.*

XOR everything: the result is `a ^ b` where `a` and `b` are the two loners. Since `a != b`, that
XOR is non-zero, so **some bit differs between them**. Isolate the lowest such bit with the
standard idiom `lowest_bit = xor_all & -xor_all`. That bit partitions the entire array into two
groups — values with the bit set and values without — and crucially each duplicated pair lands
wholly inside one group (both copies share every bit), while `a` and `b` land in different
groups. So XOR each group separately and each yields one loner.

```python
class SolutionIII:
    def singleNumber(self, nums: List[int]) -> List[int]:
        xor_all = 0
        for value in nums:
            xor_all ^= value

        # xor_all == a ^ b, and a != b, so at least one bit differs.
        lowest_bit = xor_all & -xor_all

        first = second = 0
        for value in nums:
            if value & lowest_bit:
                first ^= value
            else:
                second ^= value
        return [first, second]
```

Two passes, O(n) time, O(1) space. Note this technique does **not** extend to three loners:
one bit splits a set into two parts, and no single bit can isolate three elements.

**"What if you may not use XOR at all?"**
`2 * sum(set(nums)) - sum(nums)`. Each paired value is counted twice in the doubled distinct-sum
and twice in the total, so it cancels; the loner is counted twice and subtracted once, leaving
it. O(n) time but O(n) space for the set — it fails the constant-space requirement, so it is a
puzzle answer rather than a solution. It also risks overflow in fixed-width languages, since the
doubled sum can reach `2n·max`.

**"Prove the order of the array doesn't matter."**
Because XOR is commutative and associative, the fold's value is invariant under permutation of
the terms. That is the licence for the "reorder so pairs are adjacent" step in the proof — the
code never reorders anything, the *argument* does.

**"What if the array could be a stream you see only once?"**
Nothing changes. The algorithm is already a single-pass fold with O(1) state, which makes it a
legal streaming algorithm as written. This is a nice property to point out: hash-based solutions
also stream, but with unbounded memory.

**"Could you detect a malformed input — say, no loner at all?"**
Not with XOR alone: an all-paired array folds to 0, which is indistinguishable from a valid array
whose loner is 0. You would need a second signal, such as checking `n` is odd (a cheap necessary
condition) or a full O(n)-space census (sufficient but defeats the point).

---

# 21. Alternative Optimal Approach

**The distinct-sum identity: `2 × sum(distinct values) − sum(all values)`.**

Every paired value `p` contributes `2p` to the doubled distinct-sum and `2p` to the total, so it
cancels exactly. The loner `L` contributes `2L` to the first term and `L` to the second, leaving
`L`. It is the same cancellation idea as XOR, expressed in ordinary arithmetic rather than mod-2
arithmetic.

```python
class Solution:
    def singleNumber(self, nums: List[int]) -> int:
        return 2 * sum(set(nums)) - sum(nums)
```

- Time: **O(n)** — one pass to build the set, plus two linear sums.
- Space: **O(n)** — the set holds up to `(n + 1) / 2` distinct values.

Why XOR is still the answer to give: this version **fails the stated constant-space
requirement**, and in a fixed-width language the doubled sum can overflow (up to `2n·max`, which
for `n = 3·10⁴` and 32-bit values would need 64 bits). Its value is pedagogical — it shows the
cancellation insight is about *algebraic structure*, not about bits specifically, which is
exactly the framing that lets you invent the mod-3 solution for Single Number II.

The other alternative worth a sentence: **sort, then step through in pairs** — advance `i` by 2
and return `nums[i]` at the first index where `nums[i] != nums[i+1]` (and `nums[-1]` if the scan
runs off the end, which is the case where the loner is the largest value).
O(n log n) time, O(1) extra space if sorted in place — the mirror-image tradeoff to the
distinct-sum version. Both are correct; neither satisfies both halves of the requirement, and
that is precisely what makes XOR the intended answer rather than one option among three.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** XOR fold — self-inverse operator annihilates duplicates
**Brute Force:** For each element, scan the array counting its occurrences; return the one with
count 1
**Brute Time:** O(n²) — `n` full scans of `n` elements (~26 s at n = 30000 in Python)
**Bottleneck:** Not time alone — the hash-set fix reaches O(n) time but stores `n` values it
knows will cancel, violating the O(1)-space requirement
**Key Insight:** "Appears twice except one" is a *parity* statement; find an operator with
`a⊕a = e`, `a⊕e = a`, commutative and associative, and the pairs erase themselves. XOR is that
operator — bitwise addition mod 2
**Optimal Algorithm:** `unique = 0`; `unique ^= value` for every element; return `unique`
**Optimal Time:** O(n) worst case (no hashing, so no expected/worst gap)
**Optimal Space:** O(1) — one integer
**Invariant:** After `k` elements, `unique` is the XOR of the values with odd multiplicity among
the first `k`
**Main Edge Case:** `[0, 1, 1]` → `0` — the loner can be zero, so never treat a zero accumulator
as "not found"
**Main Coding Trap:** `unique ^= value`, not `unique ^ value`; and seed with `0` (the identity) —
seeding with `nums[0]` requires iterating from index 1

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` or
notebook files, nothing implementing this problem. Searches by title, by LeetCode slug
(`single-number`), by the method name `singleNumber`, and by normalised filename all came back
empty.

If an implementation appears later, check it against four things: (a) is the accumulator seeded
with `0` — and if it is seeded with `nums[0]`, does the loop start at index 1; (b) is the
compound assignment `^=` present rather than a discarded `^` expression; (c) is the result
returned unconditionally rather than guarded by a truthiness test that would misreport a loner of
zero; and (d) does it avoid any `set`/`Counter`/sort, which would be correct but would fail the
problem's constant-space requirement. Those four cover every failure mode this problem has.
