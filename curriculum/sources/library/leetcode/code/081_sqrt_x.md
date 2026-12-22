# Sqrt(x)

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/sqrtx
**Topics:** Math, Binary Search, Newton's Method
**Main Pattern:** Binary search on the answer (monotone predicate, no array involved)
**CSV Position:** 81
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given a non-negative integer `x`, return its square root **rounded down** to an integer. So
`sqrt(8) = 2.828...` becomes `2`, and `sqrt(4) = 2` stays `2`.

The details that matter:

- **Rounded down, not rounded to nearest.** `x = 8` answers `2`, not `3`. The answer is
  `floor(sqrt(x))`, which the literature calls the *integer square root*, `isqrt`.
- **The exponent shortcut is explicitly banned.** No `x ** 0.5`, no `pow(x, 0.5)`. The problem
  is deliberately taking away the one-liner, which tells you what it actually wants: a search
  or an iteration built out of `+`, `-`, `*`, `//` and comparisons.
- **`x` can be 0.** `sqrt(0) = 0`, and 0 is a legal input — an easy off-by-one to fall into if
  your search range starts at 1.
- Constraints: `0 <= x <= 2^31 - 1`, i.e. `x <= 2147483647`. So the answer is at most `46340`,
  because `46340² = 2147395600 <= x` while `46341² = 2147488281 > x`.

What makes it (mildly) hard: there is no array here. Binary search normally means "index into
a sorted list", and this problem has nothing to index. The step that has to be made is
recognising that the *answer space* — the integers 0 through `x` — is itself sorted with
respect to the property "does this candidate's square fit inside `x`", and that is all binary
search ever needs.

The second, quieter difficulty is that the obvious escape hatch, `int(math.sqrt(x))`, is a
floating-point computation that happens to be exact in this range and is *not* exact in
general. Section 18 has the counterexample.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it as: find the largest integer `r` with `r * r <= x`. That phrasing *is* the
   algorithm, and saying it early makes everything downstream obvious.
2. Confirm the rounding direction and confirm what counts as banned.
3. Do the `x = 8` case out loud, so the interviewer knows you noticed it floors down.
4. Name the linear scan, note that it is only `√x` steps and would actually pass here, and
   then say why you would not ship it.

Something you could actually say:

> "Let me restate: I want the largest integer `r` such that `r` squared is at most `x` — that's
> exactly what flooring the square root means. So for `x = 8`: 2 squared is 4, which fits;
> 3 squared is 9, which doesn't; answer 2. And `x = 0` should give 0, so my range needs to
> include zero.
>
> The simplest correct thing is to count upward from 0 until the square overflows — that's
> about √x steps, roughly 46,000 for the largest allowed input, so it would actually pass.
> But the predicate 'r squared is at most x' is monotone in `r` — once it's false it stays
> false — and a monotone predicate over a range is exactly a binary search. That takes it from
> 46,000 probes to 31. Let me write the scan first and then convert it."

---

# 3. Clarifying Questions

- The ban is on exponent functions and operators — does it extend to any square-root library
  call? Is `math.sqrt` off the table, and is `math.isqrt` (which would trivially solve it)
  obviously off the table?
- Should the solution stay correct if `x` later grows past 32 bits — say to `10^18` or to
  arbitrary precision? That single answer decides whether a float-based method is acceptable
  at all.
- In a fixed-width language, is `mid * mid` allowed to overflow, or do you want me to write
  the division form that avoids it?
- Do you also want to know *whether* `x` is a perfect square, or only the floored root?
- Is this called once, or in a hot loop where I should think about the constant factor?

**Which constraints decide the algorithm:** `x <= 2^31 - 1` bounds the answer at `46340`, so
the whole search space fits in 31 halvings — `log2(2^31) = 31` probes. It is also the reason
the linear scan is not a *disaster* here (√x ≈ 46341 steps), which means the "too slow"
argument has to be made honestly rather than by hand-waving. And it is exactly the bound that
makes `mid * mid` overflow a signed 32-bit integer in C++/Java: `46341² = 2147488281`, which
is larger than `2^31 - 1`. Python is immune, but the interviewer may well be thinking in C++.

---

# 4. What Should I Notice?

### "Rounded down to the nearest integer" is a maximisation, not a computation

Rewrite the goal as `max { r ∈ ℤ, r >= 0 : r * r <= x }`. Once it is written that way, this
stops being a numerical-methods question and becomes a search question: we are looking for the
largest element of a set defined by a test. That reframing is the whole problem.

### The test is monotone, which is what makes search possible

Define `feasible(r)` as `r * r <= x`. Because squaring is non-decreasing on non-negative
integers, `feasible` looks like this across `r = 0, 1, 2, ...`:

```
r:          0    1    2    3    4    5    6   ...
feasible:   T    T    T    T    F    F    F   ...   (for x = 15)
```

True, true, true, ..., then false forever. A sorted boolean array. Finding the boundary
between the T block and the F block in a sorted boolean array is the definition of binary
search — and crucially, the array does not need to exist in memory. We can evaluate any entry
on demand with one multiplication.

**This is the transferable idea: binary search does not require an array. It requires a
monotone predicate over an ordered candidate space.** The same shape appears in Koko Eating
Bananas (#12) and Split Array Largest Sum (#52), where the candidate space is "eating speed"
and "maximum allowed subarray sum" respectively. Recognising it here, on an Easy problem, is
what makes those Mediums routine later.

### The candidate space is bounded, and known in advance

`r` cannot exceed `x` (for `x >= 1`, `r <= x` since `x² >= x`), so `[0, x]` is a valid search
range with no analysis needed. It is tempting to tighten it to `[0, x // 2]` — and that is a
real trap, because it is wrong for `x = 1`. Tightening to `[0, 46341]` is legal here but bakes
in the constraint, which makes the code brittle if the bound changes.

### "You must not use any built-in exponent function or operator"

Two readings, and both are useful. The shallow one: the problem wants you to implement the
search rather than call a library. The deeper one: it is a nudge that floating point is not
the right tool for an exact integer answer. Even `math.sqrt`, which is not an exponent
operator and would probably be tolerated, is a `double` computation — and doubles carry 53
bits of mantissa, which is enough here and not enough in general.

### `x = 0` is legal

So the loop must handle an empty-ish range gracefully and return 0, not crash on a division by
zero (relevant for Newton's method, which divides by the guess) and not skip the answer
(relevant for any range that starts at 1).

---

# 5. Brute-Force Approach

## Intuition

Test candidates in increasing order and stop at the first failure. Since `feasible` is monotone,
the first `r` whose square exceeds `x` tells us the answer is `r - 1` — nothing after it can
succeed.

(The truly naive version would loop `r` from 0 all the way to `x` and keep the last success.
That is O(x) — up to `2 × 10^9` iterations — and is dead on arrival. Stopping at the first
failure is the first thing anyone notices, and it is already a `√x` algorithm, so that is the
baseline worth writing down.)

## Algorithm

1. `candidate = 0`.
2. While `candidate * candidate <= x`, increment `candidate`.
3. When the loop exits, `candidate` is the smallest integer whose square exceeds `x`, so return
   `candidate - 1`.

## Python Code

```python
class BruteForceSolution:
    def mySqrt(self, x: int) -> int:
        candidate = 0
        while candidate * candidate <= x:
            candidate += 1
        return candidate - 1
```

## Time Complexity

The loop runs once per candidate from 0 up to `floor(sqrt(x)) + 1`, so the number of iterations
is `floor(sqrt(x)) + 2`. Each iteration is one multiplication and one comparison. That is
**O(√x)**.

For the maximum legal input `x = 2^31 - 1`, that is `46342` iterations — milliseconds in
Python.

## Space Complexity

**O(1)**. One integer.

## Why This Approach Is Too Slow / Not Ideal

Being honest here matters, because this brute force *does* pass the judge. Three reasons it is
still the wrong answer to give:

1. **It is exponential in the size of the input.** The input is a number with about 31 bits.
   The work is `2^15.5` steps. Measured against the length of the input — which is how
   complexity is properly defined for numeric problems — `√x` is exponential and `log x` is
   linear. That is not pedantry; it is the reason for point 2.
2. **It dies on the obvious follow-up.** Change the bound to `x <= 10^18` — one character in
   the problem statement — and the scan needs `10^9` iterations while binary search needs 60.
   An interviewer who asks "what if `x` were much bigger?" is checking whether you understood
   this.
3. **The wasted work is concrete and fixable.** Every iteration performs a multiplication and
   learns one bit of information ("is `r` feasible?"), and then uses that bit to eliminate
   exactly **one** candidate. But monotonicity means that same bit could have eliminated
   *half* the remaining range. The scan is throwing away most of the information each test
   gives it.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Strictly speaking nothing is *recomputed* — each square is computed once. The waste is
different in kind from a typical nested-loop problem, and naming it correctly is the point:
the brute force **under-uses each test**.

When the scan evaluates `feasible(1000)` and gets `True`, it has, at that instant, proved that
`0, 1, 2, ..., 999` are all feasible too — monotonicity guarantees it. It then proceeds to test
`1001`, having advanced its knowledge by exactly one candidate. The information was free and
was discarded.

## What information do I wish I had?

> "Each probe already tells me about a whole half of the range, not just one point. I wish I
> were probing in a place where that half is as large as possible."

If I test some `r` and it is feasible, everything below `r` is feasible — so the answer is at
least `r`, and the entire range below `r` can be discarded. If it is infeasible, everything
above `r` is infeasible — so the answer is below `r`, and that entire upper range can be
discarded. Either way one multiplication kills a contiguous chunk of the candidate space.

The chunk killed is largest, in the worst case, when the probe splits the remaining range
evenly — i.e. at the **midpoint**. That is not a trick; it is the minimax choice, and it is
worth being able to say why the midpoint and not, say, the first quarter.

## What data structure or technique provides that?

**Binary search over the answer range `[0, x]`**, with the "array" being the virtual boolean
sequence `feasible(0), feasible(1), ..., feasible(x)` evaluated on demand.

No data structure is needed at all — that is part of what makes this a good teaching problem.
The only state is `low`, `high`, and a record of the best feasible value found. The pattern
name people use is *binary search on the answer*, and its two prerequisites are exactly the two
things established in section 4: an ordered candidate space with known bounds, and a predicate
that is monotone across it.

## What complexity does that remove?

Each probe halves the width of `[low, high]`. Starting from width `x + 1`, after `t` probes the
width is about `(x + 1) / 2^t`, and the loop stops when the width reaches 0 — so
`t ≈ log2(x + 1)` probes.

**O(√x) → O(log x)**. Concretely, for `x = 2^31 - 1` that is **31 probes instead of 46,342** —
a factor of about 1500 — and each probe is still just one multiplication and one comparison.
Space stays O(1); this optimisation costs nothing at all, which is unusual and worth
remarking on.

---

# 7. Optimal Approach

## Core Idea

Keep a candidate range `[low, high]`, initially `[0, x]`, and a variable `best` holding the
largest value proved feasible so far. Repeatedly probe the midpoint:

- if `mid * mid <= x`, then `mid` is achievable — record it in `best` and search the upper half
  for something even better (`low = mid + 1`);
- otherwise `mid` is too big, and so is everything above it (`high = mid - 1`).

Stop when the range is empty. `best` is the answer.

## Why This Works

Monotonicity converts each single test into a statement about a whole half of the range, so
discarding that half never discards the answer. The answer is the largest feasible value; every
value we discard as "too small to be interesting" was proved feasible but is `<= best`, and
every value we discard as "too big" was proved infeasible. Neither kind can be the answer once
`best` is recorded.

## Invariant

Maintained at the top of every iteration:

1. **Everything below `low` is feasible.** `low` only ever moves to `mid + 1` after `mid` was
   shown feasible, and by monotonicity everything `<= mid` is feasible too.
2. **Everything above `high` is infeasible.** `high` only ever moves to `mid - 1` after `mid`
   was shown infeasible, and by monotonicity everything `>= mid` is infeasible too.
3. **`best` is feasible**, since it is only ever assigned a `mid` that passed the test.
4. **The answer lies in `[low - 1, high]`** — it is at least `low - 1` (feasible by 1) and at
   most `high` (everything beyond is infeasible by 2).

At termination `low = high + 1`, so invariant 4 collapses to a single value: the answer is
exactly `low - 1`. And since `low` is only ever set to `mid + 1` at the same moment `best` is
set to `mid`, we always have `best = low - 1` after the first successful probe — which is why
returning `best` and returning `low - 1` are the same thing here.

Keeping `best` explicitly rather than returning `low - 1` is the safer interview choice: it
makes the returned value obviously feasible by construction, so the reader does not have to
re-derive invariant 4 to trust the code.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `low = 0` and `high = x`. The range must include 0 (for `x = 0`) and must include `x`
   itself (for `x = 1`, where the answer *is* `x`).
2. Set `best = 0`.
3. While `low <= high` — note `<=`, so that a range of a single element is still examined:
   - `mid = (low + high) // 2`, using integer division.
   - If `mid * mid <= x`: `mid` is achievable. Set `best = mid` and `low = mid + 1` to hunt for
     a bigger one.
   - Else: `mid` is too large. Set `high = mid - 1`.
4. Return `best`.

The two comparisons that decide correctness are `low <= high` in step 3 and `<=` in
`mid * mid <= x`. A strict `<` in either place breaks the perfect-square cases.

---

# 9. Optimal Python Solution

```python
class Solution:
    def mySqrt(self, x: int) -> int:
        low, high = 0, x
        best = 0                       # largest value seen so far whose square fits

        while low <= high:
            mid = (low + high) // 2
            if mid * mid <= x:
                best = mid             # mid is feasible; try to beat it
                low = mid + 1
            else:
                high = mid - 1         # mid is too big, and so is everything above it

        return best
```

---

# 10. Optimal Complexity

## Time Complexity

**O(log x)**.

Each iteration replaces `[low, high]` by one of its halves — precisely, the new width is at
most `floor(width / 2)` — so the width falls from `x + 1` to 0 in at most `log2(x + 1) + 1`
iterations. Measured directly: for `x = 2^31 - 1` the loop body runs exactly **31 times**.

Each iteration does one addition, one shift-equivalent division, one multiplication and one or
two comparisons. For values that fit in a machine word those are O(1), so the total is
`O(log x)` machine operations.

Worth stating precisely if the interviewer pushes on arbitrary precision: for an `x` with `b`
bits, there are `O(b)` iterations and each does a `b/2`-bit multiplication, so the true cost is
`O(b · M(b))` bit operations, where `M` is the multiplication cost. That is the honest reason
real bignum libraries use Newton's method (section 21) rather than binary search — see section
11.

## Space Complexity

**O(1)**. Three integers, no recursion, no allocation that depends on `x`.

---

# 11. Why Is This Optimal?

**Among comparison-style methods, yes, up to a factor of two.** The answer is an integer in
`[0, 46340]`, so identifying it requires distinguishing between about `√x` possibilities, which
needs `log2(√x) = (1/2) log2(x)` bits of information. Each probe of the form
"is `mid * mid <= x`?" yields one bit. So at least `(1/2) log2 x` probes are necessary, and
binary search uses about `log2 x` — within a factor of two of the information-theoretic floor.

**But "optimal" needs a caveat, and it is an interesting one.** Newton's method converges
quadratically near the root, so once it is close it roughly doubles the number of correct
digits per step. Measured on this problem's inputs, at `x = 2^31 - 1` Newton takes **19**
iterations to binary search's **31**, and at `x = 10^36` it takes **65** to binary search's
**120**. Newton wins on constant factor, and with a good initial guess (seeded from the bit
length of `x` rather than from `x` itself) it wins asymptotically too — `O(log b)` iterations
instead of `O(b)`. That is precisely why `math.isqrt` and GMP use Newton, not bisection.

So the honest framing: **binary search is the standard interview-optimal answer** — it is
O(log x), O(1) space, obviously correct, and impossible to get subtly wrong once the two
boundary comparisons are right. Newton is faster in practice and is the right thing to *mention*,
but its correctness argument (why the iteration terminates at exactly the floor, and never
oscillates) is much harder to defend on a whiteboard.

---

# 12. Correctness Reasoning

**The returned value is feasible.** `best` is assigned only inside the branch guarded by
`mid * mid <= x`, so `best * best <= x` always holds. The initial value `0` is also feasible,
since `x >= 0`. So we can never return something too large.

**The returned value is maximal.** Suppose the true answer is `r`, so `r * r <= x` and
`(r+1)² > x`. By invariant 2, `r` is never excluded by a `high = mid - 1` move: that move only
happens when `mid` is infeasible, and `r` is feasible, so `mid > r` and `high = mid - 1 >= r`.
By invariant 1, `low` never passes `r + 1`: `low = mid + 1` only happens for feasible `mid`,
and every feasible `mid` satisfies `mid <= r`. So `r` stays inside `[low, high]` until it is
itself probed — and the loop only ends when the range is empty, so it *must* be probed. When it
is, it is feasible, so `best = r`. Since `best` is only ever raised (`low` strictly increases,
so each new `best` exceeds the last), the final value is `r`.

**Termination.** Every iteration either strictly increases `low` or strictly decreases `high`,
because `low <= mid <= high` and the assignments are `mid + 1` and `mid - 1`. The interval
`[low, high]` therefore shrinks by at least one on every pass and the loop cannot run more than
`x + 1` times — and by the halving argument, not more than `log2(x + 1) + 1` times.

**Why `mid` is always inside the range.** `mid = (low + high) // 2` with `low <= high` gives
`low <= mid <= high`. Nothing can index out of bounds because nothing is indexed, and
`mid - 1` and `mid + 1` cannot skip the answer because of the two invariants above.

**Why `x = 0` works.** `low = high = 0`, `mid = 0`, `0 <= 0` is true, so `best = 0` and `low`
becomes 1, ending the loop. Returns 0.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `x = 0` | `0` | A range starting at `low = 1`, or Newton dividing by a zero guess | `[0, 0]` is a non-empty range, `mid = 0` passes, returns 0 |
| `x = 1` | `1` | `high = x // 2` gives the range `[0, 0]` and returns **0** | `high = x` keeps 1 in range; `mid` reaches 1, which passes |
| Perfect square | `9`, `10000` | `mid * mid < x` (strict) rejects the exact root, returning `r - 1` | `<=` accepts equality, so `best` reaches the exact root |
| One below a perfect square | `15`, `9999` | Rounding to nearest instead of down, giving 4 and 100 | Only feasible `mid` values are recorded, so 15 → 3, 9999 → 99 |
| One above a perfect square | `17` | An over-eager `high = mid - 1` that skips the found root | 4 is feasible and recorded before the range moves above it |
| Maximum input | `2^31 - 1` | `mid * mid` overflows signed 32-bit at `mid = 46341` (`2147488281`) | Python integers are unbounded; in C++/Java use 64-bit or `mid <= x // mid` |
| Range never shrinks | any | `low = mid` or `high = mid` instead of `mid ± 1` → infinite loop | Both branches move past `mid`, so the interval strictly shrinks every pass |
| Very large `x` beyond the stated bound | `10^18 - 1` | `int(math.sqrt(x))` returns `10^9`; the true answer is `10^9 - 1` | Pure integer arithmetic — no float is ever constructed |

---

# 14. Dry Run the Optimal Solution

`x = 8` (official example 2, answer 2)

| low | high | mid | `mid * mid` | `<= 8`? | action | best |
| --: | ---: | --: | ----------: | ------- | ------ | ---: |
| 0 | 8 | 4 | 16 | no | `high = 3` | 0 |
| 0 | 3 | 1 | 1 | yes | `best = 1`, `low = 2` | 1 |
| 2 | 3 | 2 | 4 | yes | `best = 2`, `low = 3` | 2 |
| 3 | 3 | 3 | 9 | no | `high = 2` | 2 |
| 3 | 2 | — | — | — | `low > high`, exit | **2** |

Four probes for `x = 8`, versus four iterations for the linear scan — the win only shows up at
scale, which is why the complexity argument has to be made in words rather than demonstrated on
a small example.

The one-line trace that catches the most popular bug, `x = 1`:

| low | high | mid | `mid * mid` | `<= 1`? | action | best |
| --: | ---: | --: | ----------: | ------- | ------ | ---: |
| 0 | 1 | 0 | 0 | yes | `best = 0`, `low = 1` | 0 |
| 1 | 1 | 1 | 1 | yes | `best = 1`, `low = 2` | **1** |

With `high = x // 2 = 0`, the second row never happens and the function returns 0.

---

# 15. How I Would Explain This While Coding

> "I'm looking for the largest integer whose square is at most `x`. The naive version counts
> up from zero — about √x steps, which for a 32-bit input is 46,000, so it would pass, but it's
> exponential in the number of bits and it falls apart the second the bound moves to 10^18.
>
> The fix is that the test 'is `r` squared at most `x`' is monotone: true, true, true, then
> false forever. That's a sorted boolean sequence, and I can binary search it without ever
> building it — I just evaluate the test on demand with one multiplication.
>
> So `low = 0`, `high = x`. I use `x` and not `x // 2` because for `x = 1` the answer is 1
> itself, and halving the range would put it out of reach. Each pass I take the midpoint. If
> its square fits, I've found a candidate — I save it and move `low` up past it to look for
> something better. If it doesn't fit, everything above is also too big, so `high` comes down
> below it. Loop while `low <= high`, so a one-element range still gets examined.
>
> I keep an explicit `best` rather than returning `low - 1` at the end. They're the same value,
> but `best` is obviously feasible because I only assign it after the test passes, and that
> makes the code self-evidently correct instead of needing a proof.
>
> That's 31 iterations for the largest legal input, O(log x) time and O(1) space. And notice
> there's no float anywhere — that's on purpose, because `int(math.sqrt(x))` is exact in this
> range but starts returning answers one too large once `x` goes past 2^52."

---

# 16. How I Should Code It in an Interview

1. `low, high = 0, x`. Say why `high = x` and not `x // 2` **as you write it** — that is the
   single most common bug in this problem and volunteering it is free credit.
2. `best = 0` before the loop, so there is a defined return value even in the degenerate case.
3. `while low <= high:` — the `<=` is deliberate; state that a range holding one element must
   still be probed.
4. `mid = (low + high) // 2` — integer division. In Python `/` yields a float and would
   silently reintroduce the very floating-point issue the problem is trying to avoid.
5. `if mid * mid <= x:` — the `<=` is what makes perfect squares come out exact.
6. In the feasible branch: **record `best` first, then move `low`.** Writing `low = mid + 1`
   and forgetting `best = mid` is a real and quiet bug — the loop still terminates, it just
   returns a stale value.
7. `else: high = mid - 1`. Both branches must step *past* `mid`.
8. Return `best`.

Order-of-operations traps that actually bite here:

> **`high = x`, not `x // 2`.** The halving looks like a free optimisation (for `x >= 2` the
> root really is at most `x // 2`) and it is wrong for exactly one input: `x = 1`, where it
> searches `[0, 0]` and returns 0. If you want the tighter bound, you must special-case
> `x < 2` first — which is more code than it saves.

> **`mid - 1` and `mid + 1`, never `mid`.** Writing `low = mid` when `mid` is feasible produces
> an infinite loop the moment `high = low + 1`, because `(low + high) // 2` rounds down to
> `low` and nothing changes. This is the classic binary-search hang.

> **`while low <= high`, not `low < high`.** With `<`, a range that has narrowed to one element
> is never probed, and that element is often the answer.

> **`mid * mid <= x`, not `<`.** A strict comparison makes every perfect square come out one
> too small: `x = 4` would return 1.

> **In C++/Java: `mid * mid` overflows.** `46341² = 2147488281 > 2^31 - 1`. Use `long long`,
> or restructure as `mid <= x / mid`, which never overflows. Mention this even in a Python
> interview — it shows you know why the constraint is `2^31 - 1` specifically.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
x = 0
Expected: 0
The smallest legal input. Catches a search range starting at 1, and catches Newton's
method dividing by a zero guess.
```

```text
x = 1
Expected: 1
The `high = x // 2` killer, and the only input where that bug shows. A buggy version
returns 0. Nothing else in the test set catches it.
```

```text
x = 4
Expected: 2
A perfect square. Catches `mid * mid < x` written with a strict comparison, which
would return 1.
```

```text
x = 8
Expected: 2
The official non-square example. Catches rounding to nearest (which would give 3) and
any accidental use of round() over floor.
```

```text
x = 2147483647   (2^31 - 1)
Expected: 46340
The maximum input. Catches signed 32-bit overflow in `mid * mid` (46341^2 = 2147488281),
and catches a hard-coded range that is too small.
```

```text
x = 2147395600   (46340^2)
Expected: 46340
The largest perfect square in range, immediately below the maximum. Catches an
off-by-one at the very top of the search interval, which x = 2^31 - 1 alone can hide.
```

---

# 18. Common Interview Mistakes

- **`return int(math.sqrt(x))`.** This *passes* — and that is exactly why it is worth
  understanding rather than dismissing. A `double` has a 53-bit mantissa. Every integer below
  `2^53` is representable exactly, IEEE-754 requires `sqrt` to be correctly rounded, and it
  turns out that for every integer `x < 2^52` the correctly-rounded root floors to the right
  answer. Since `2^31 - 1` is far below `2^52`, the shortcut is safe *for this problem*.

  It stops being safe almost exactly at `2^52`. The first failure is
  `x = (2^26 + 1)² - 1 = 4503599761588224`: the true root is `67108864`, but `sqrt` rounds up
  to `67108865.0` and `int()` reports **67108865** — one too large. The round-number version:
  `x = 10^18 - 1` gives `10^9` instead of `999999999`. So the honest summary is "correct here,
  silently wrong the moment the constraint grows, and it dodges the exercise the problem is
  asking for". Say that, rather than pretending it fails when it does not.

- **`return math.isqrt(x)`.** Correct for every `x`, and a completely legitimate thing to write
  in production code — mention that it exists. But it is the answer to the question the
  interviewer asked you *not* to answer.

- **`high = x // 2`.** Wrong for `x = 1`. Discussed above; it is the single most common wrong
  submission for this problem.

- **`low = mid` / `high = mid`** instead of `mid ± 1`, producing an infinite loop.

- **`while low < high`**, leaving a one-element range unexamined.

- **`mid = (low + high) / 2`** in Python 3, which produces a float and then a float `mid * mid`
  — reintroducing precision error through the back door.

- **Overflow in fixed-width languages.** `mid * mid` on 32-bit signed integers wraps negative
  near `mid = 46341`, which makes the comparison succeed and the search run away upward.

- **Returning `low` instead of `low - 1`** when using the terse `return low - 1` form. Keeping
  an explicit `best` sidesteps this entirely.

- **Forgetting `x = 0`.** Newton's method in particular divides by the guess; without the
  `if x == 0: return 0` guard it raises `ZeroDivisionError`.

- **Claiming O(1)** because "it's just a square root". The library call is O(1)-ish; your loop
  is O(log x), and that is what you should be reporting.

---

# 19. Pattern Recognition

## Main Pattern

**Binary search on the answer.** The search space is a range of candidate *answers*, not an
array of data; the "array" is the virtual sequence of predicate values, evaluated on demand.

## What clues should make me think of it?

- The task is phrased as **"largest/smallest value such that some condition holds"**, or as a
  rounding/flooring of a continuous quantity to an integer.
- There is a cheap **feasibility test** for a single candidate — here, one multiplication.
- That test is **monotone**: once it flips, it stays flipped. Test this explicitly by asking
  "if `r` works, does `r - 1` work?" If yes in one direction and no in the other, binary search
  applies.
- The candidate range has **known, computable bounds**.
- There is often *no sorted array anywhere in the input*, which is precisely what stops people
  from seeing it.

## When should I NOT use this pattern?

- When the predicate is **not monotone**. If feasibility can flip back and forth as the
  candidate grows, halving discards valid answers. Always state the monotonicity argument
  before writing the loop — it is the proof obligation, not a formality.
- When you need the answer to **sub-integer precision** and the candidate space is continuous.
  Binary search still works, but the termination condition changes from `low <= high` to a
  tolerance (`while high - low > 1e-9`), and the integer `mid ± 1` steps become `mid`.
- When a **closed form or a faster iteration exists**. Here Newton's method genuinely beats
  bisection, and for problems with algebraic structure (find `n` such that
  `n(n+1)/2 <= x`) the quadratic formula beats both.

## Related pattern

**Koko Eating Bananas (#12)** and **Split Array Largest Sum (#52)** are the same machine with a
more expensive predicate: instead of one multiplication, feasibility costs an O(n) sweep of the
array, so the total becomes `O(n log(range))`. **Valid Perfect Square (LC 367)** is this exact
problem with the return type changed to a boolean. Once you can articulate "monotone predicate
over an ordered candidate space", all four collapse into one idea.

---

# 20. Interview Follow-Ups

**"What if `x` can be up to `10^18`, or arbitrary precision?"**
The binary search is unchanged and still correct — this is the payoff for having avoided
floats. It goes from 31 iterations to 60 (or `O(b)` for a `b`-bit input). Any float-based
solution breaks past `2^52`; give the concrete counterexample from section 18. If performance
on huge inputs really matters, switch to Newton with a bit-length-seeded initial guess.

**"Return whether `x` is a perfect square."**
That is LC 367. Same search; at the end check `best * best == x`. Or stop early: inside the
loop, `if mid * mid == x: return True`.

**"Give me the root to 4 decimal places."**
Two options. Either binary search on real numbers with a tolerance loop
(`while high - low > 1e-9: mid = (low + high) / 2; ...`), or — better, and exact — compute
`isqrt(x * 10^8)` with the same integer algorithm and then insert the decimal point. The second
avoids floating point entirely, which is the whole spirit of this problem.

**"Cube root instead?"**
Identical structure: `feasible(r)` becomes `r**3 <= x` — which you would write as `r * r * r`
given the ban. Monotone for non-negative `r`, so the same search works verbatim. Negative `x`
needs a sign wrapper, since cube roots of negatives exist.

**"Do it without multiplication at all."**
There is a digit-by-digit method (the "long division" square-root algorithm), and a bitwise
variant that builds the answer one bit at a time from the top: try setting each bit of the
result, keep it if the running square still fits. It uses only shifts, additions and
comparisons. Worth knowing it exists; not worth writing on a whiteboard unless asked.

**"Why does the problem ban `**`?"**
So that you demonstrate the search. And because `x ** 0.5` is a float operation whose exactness
is a property of the input range rather than of the code — which is a real bug class, not a
technicality.

---

# 21. Alternative Optimal Approach

**Newton's method (Heron's method), in pure integer arithmetic.**

Newton's iteration for `f(r) = r² - x` is `r_next = (r + x/r) / 2`. Done with integer division
throughout, it converges to exactly `floor(sqrt(x))`:

```python
class NewtonSolution:
    def mySqrt(self, x: int) -> int:
        if x == 0:
            return 0

        guess = x
        while guess * guess > x:
            guess = (guess + x // guess) // 2   # integer Newton step

        return guess
```

**Why it lands exactly on the floor, and does not oscillate.** Two facts do all the work.
First, by AM–GM, `(g + x/g) / 2 >= sqrt(x)` for any positive `g`, and flooring that preserves
`>= floor(sqrt(x))` — so **every guess after the first step is at least the answer**. Second,
while `guess² > x` the update strictly decreases the guess. A strictly decreasing integer
sequence bounded below by `floor(sqrt(x))` must terminate, and it can only terminate when the
loop condition fails, i.e. when `guess² <= x`. Combined with "always `>= floor(sqrt(x))`", the
stopping value is exactly `floor(sqrt(x))`.

- **Time:** `O(log x)` as written, and faster than bisection in practice — **19 iterations at
  `x = 2^31 - 1`** against binary search's 31, and 65 against 120 at `x = 10^36`. The reason it
  is not asymptotically better here is the starting guess: from `guess = x` the first phase is
  just repeated halving, costing about `log2(x)/2` steps before quadratic convergence takes
  over. Seed the guess from the bit length instead (`1 << ((x.bit_length() + 1) // 2)`) and the
  iteration count drops to `O(log log x)` — that is what `math.isqrt` and GMP actually do.
- **Space:** O(1).
- **The `x == 0` guard is mandatory**, not defensive: `x // guess` divides by the guess, and the
  first guess is `x`.

**Why binary search is still the better interview answer:** its correctness argument is two
sentences of monotonicity that anyone can check on the spot, while Newton's requires an AM–GM
bound and a monotone-descent argument that is easy to get wrong under pressure — the
`if x == 0` guard alone is a trap people fall into live. Lead with binary search; offer Newton
as the "and here is what a real library does" follow-up, which is a strong note to end on.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Binary search on the answer — monotone predicate, no array
**Brute Force:** Count `r` upward from 0 while `r * r <= x`, return `r - 1`
**Brute Time:** O(√x) — about 46,000 steps at the maximum input, so it passes, but it is
exponential in the bit-length and dies at `x = 10^18`
**Bottleneck:** Each multiplication proves a whole half of the range but is used to eliminate
only one candidate
**Key Insight:** `r * r <= x` is monotone in `r` — TTTT…FFFF — so the answer space is a sorted
boolean array that can be probed without ever being built
**Optimal Algorithm:** `low, high = 0, x`; while `low <= high`, probe `mid`; feasible → record
`best = mid`, `low = mid + 1`; infeasible → `high = mid - 1`
**Optimal Time:** O(log x) — exactly 31 probes at `x = 2^31 - 1`
**Optimal Space:** O(1)
**Invariant:** Everything below `low` is feasible, everything above `high` is not, and `best`
is the largest value proved feasible so far (`= low - 1`)
**Main Edge Case:** `x = 1` — `high = x // 2` searches `[0, 0]` and returns 0
**Main Coding Trap:** `high = x` (not `x // 2`), `low <= high` (not `<`), `mid * mid <= x`
(not `<`), `mid ± 1` (not `mid`)

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`
files, no notebooks. Searching by title, by the LeetCode slug (`sqrtx`), by problem number 69
and by the normalised filename found nothing to audit.

If an implementation turns up here later, five checks decide it: (a) does it avoid `**`,
`pow`, `math.sqrt` and `math.isqrt` entirely, as the statement requires; (b) does it return 1
for `x = 1` — the `high = x // 2` bug; (c) does it return 2 for `x = 4` — the strict-`<`
bug; (d) does it return 46340 for `x = 2^31 - 1`, and would the same code overflow if
transliterated to 32-bit C++; (e) does it return 0 for `x = 0` without dividing by zero.
