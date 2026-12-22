# Reverse Integer

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/reverse-integer
**Topics:** Math
**Main Pattern:** Digit-by-digit construction with a pre-multiply overflow guard
**CSV Position:** 53
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed one signed 32-bit integer `x`. We must return the number you get by writing
`x`'s decimal digits backwards. If that reversed number does not fit in a signed 32-bit
integer — the range `[-2^31, 2^31 - 1]` = `[-2147483648, 2147483647]` — we return `0`
instead.

The details that change the code:

- **The sign is not part of the reversal.** `-123` reverses to `-321`, not to `321-` or
  `321`. Reverse the magnitude, then reattach the sign.
- **Trailing zeros evaporate.** `120` reverses to `021`, which as a *number* is `21`. This
  needs no special handling if you build the result arithmetically, but it does mean the
  operation is not invertible: `21` reverses back to `12`, not `120`.
- **The input is guaranteed in range; only the output can escape it.** So we never have to
  validate `x`; we have to validate the thing we are constructing.
- **The problem explicitly says the environment cannot store 64-bit integers.** That single
  sentence is the entire problem. Without it, you compute the reversed value in a wider type
  and compare — trivial. With it, the value that would tell you "this overflowed" is exactly
  the value your machine refuses to hold.

So the real question is: **how do I decide that `reversed * 10 + digit` will exceed the limit
without ever performing `reversed * 10 + digit`?**

There is an honesty issue to name up front. Python's integers are arbitrary precision, so in
Python the "no 64-bit storage" restriction cannot actually be enforced — `int(str(abs(x))[::-1])`
just works. An interviewer asking this question is not testing whether you know Python has
bignums. They are testing whether you can reason about a fixed-width machine, which is why
the digit loop with a pre-check is the answer to give even in a Python interview. This file
teaches the pre-check version and treats the string version as the baseline.

Second Python-specific trap, and it is a nasty one: the standard C/C++/Java loop for this
problem uses `x % 10` and `x / 10` on a *negative* `x`. Those two operators do not mean the
same thing in Python that they mean in C, and a straight port produces wrong digits and then
**hangs forever**. Section 6 shows exactly why.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, stressing that the *sign stays put* and that overflow returns `0` rather than
   clamping or throwing.
2. Immediately surface the storage question, because it decides which solution is acceptable:
   "am I allowed to hold the reversed value in something wider than 32 bits, or do I have to
   detect the overflow before it happens?"
3. Do `120` by hand out loud, so the interviewer sees you noticed the trailing zero.
4. Name the two solutions and say which one you think they want.

Something you could actually say:

> "So I take the digits of `x`, write them backwards, keep the sign where it is, and if the
> result doesn't fit in a signed 32-bit int I return zero instead. `120` goes to `21` — the
> trailing zero just disappears, since leading zeros aren't a thing for numbers.
>
> The interesting part is the overflow rule. In Python I could literally reverse the string
> and compare against `2**31 - 1`, because Python ints are unbounded. But the problem says I
> can't store 64-bit values, which is really a C++ constraint, and I think what you want is
> the version that detects the overflow *before* it happens. So let me write the string
> version first to fix the behaviour, then redo it as a digit loop where I check the bound
> before I multiply. And there's one Python-specific thing I want to be careful about — `%`
> and `//` on negative numbers don't behave like C's, so I'm going to strip the sign off
> first rather than loop over a negative value."

That last sentence is worth a lot. It shows you know the language you are writing in, not
just the algorithm.

---

# 3. Clarifying Questions

- **Can I hold the reversed value in a 64-bit type (or Python's unbounded int), or must the
  overflow be detected before the multiplication?** This is the only question that changes
  the solution. Ask it first.
- **On overflow, return `0`, clamp to `INT_MAX`/`INT_MIN`, or raise?** The statement says
  `0`; confirm, because "clamp" is a common variant in real codebases.
- **Is the input itself guaranteed to be in signed-32-bit range?** Yes here, which means I do
  not need an input validation branch.
- **What should `reverse(-2147483648)` do?** Worth asking out loud because `-INT_MIN` is not
  representable in 32 bits — it is the value that breaks a naive `abs()` in C++. (Here the
  answer is `0`, since `8463847412` overflows anyway, but the reason matters.)
- **Does the sign travel with the digits or stay on the left?** Stays on the left. Confirm in
  one sentence rather than assuming.

**Which constraints actually decide the algorithm:** not the input size. There is exactly one
input value with at most 10 decimal digits, so *every* approach here is O(1) for practical
purposes and complexity is not the discriminator. The binding constraint is the **storage
model** — `[-2^31, 2^31 - 1]` with no wider type available. That is unusual: normally
constraints tell you which complexity class to aim for, and here they tell you which
*representation* you are allowed to touch. Recognising that inversion is most of the insight.

A secondary consequence of the range: an input with at most 9 digits has magnitude at most
`999999999`, and its reversal also has at most 9 digits, so it is at most `999999999 < 2^31 - 1`.
**Only 10-digit inputs can possibly overflow.** That is a useful sanity check when you are
constructing test cases — do not waste tests on 3-digit numbers hoping to trip the guard.

---

# 4. What Should I Notice?

### "signed 32-bit integer" appears in the input spec *and* in the output rule

When a range appears twice like that, the problem is about the boundary, not about the
transformation. Reversing digits is grade-school arithmetic; the graded part is the bound
check. Budget your interview time accordingly: get the reversal written in thirty seconds and
spend the rest on the guard.

### "The environment does not allow you to store 64-bit integers"

This sentence rules out the obvious solution, and it does so deliberately. Whenever a problem
forbids the natural intermediate value, the technique is always the same shape: **rearrange
the predicate so it only mentions quantities you are allowed to hold.** You want to test
`reversed * 10 + digit > limit`, which mentions a value that may not exist. Divide both sides
by 10 and you get a test on `reversed` alone — a quantity that is provably `<= limit`, because
the guard on the previous iteration said so.

That "divide the predicate instead of computing the product" move is the same trick used to
check integer multiplication overflow generally (`a > MAX / b`), and it is worth recognising
as a reusable pattern rather than a one-off.

### The rule is "return 0", not "clamp"

Returning `0` means we can bail out the instant we detect trouble — no need to finish the
loop, no partial result to salvage. If the rule were "clamp to `INT_MAX`" the code would be
nearly identical, but if it were "return the low 32 bits" it would be a completely different
problem (a masking problem, not a bounds problem). Read which one you got.

### `120 -> 21`

Trailing zeros disappear. If you were tempted to reverse the string and keep it a string, you
would now need to strip leading zeros manually. If you build the number arithmetically,
`0 * 10 + 0 = 0` handles it for free — leading zeros in a number simply are not represented.
This is a small nudge towards the arithmetic solution over the string solution.

### Negative inputs and Python's `%` / `//`

Nothing in the statement warns you about this, which is precisely why it bites. In C,
`-123 % 10` is `-3` and `-123 / 10` is `-12` (truncation toward zero). In Python,
`-123 % 10` is `7` and `-123 // 10` is `-13` (flooring toward negative infinity). Every
editorial you have read for this problem was written for the C semantics. If you see a digit
loop over a signed value and you are writing Python, either strip the sign first or write your
own truncating division. Do not copy the loop.

### The asymmetry of the 32-bit range

`INT_MIN = -2147483648` but `INT_MAX = 2147483647`. The negative side reaches one further.
So the largest allowed *magnitude* depends on the sign of the answer. Most solutions ignore
this and pass anyway — see section 12 for why it can never actually fire on a valid input —
but noticing it out loud is a strong signal, and it does matter in the 64-bit generalisation.

---

# 5. Brute-Force Approach

## Intuition

Python can hold any integer, so just do the obvious thing: take the digits as a string,
reverse the string, turn it back into a number, reattach the sign, and *then* compare against
the 32-bit bounds. The overflow check happens after the fact, on a value we were technically
not supposed to be able to build.

## Algorithm

1. Record `sign = -1` if `x < 0`, else `+1`.
2. Convert `abs(x)` to a decimal string.
3. Reverse the string with a slice, convert back to `int`, multiply by `sign`.
4. If the result is below `-2^31` or above `2^31 - 1`, return `0`.
5. Otherwise return the result.

## Python Code

```python
class SolutionBrute:
    def reverse(self, x: int) -> int:
        INT_MIN, INT_MAX = -2 ** 31, 2 ** 31 - 1

        sign = -1 if x < 0 else 1
        digits = str(abs(x))
        reversed_value = sign * int(digits[::-1])

        if reversed_value < INT_MIN or reversed_value > INT_MAX:
            return 0
        return reversed_value
```

## Time Complexity

Let `d` be the number of decimal digits in `x`, so `d = floor(log10(|x|)) + 1` for `x != 0`.
`str()` walks the integer's internal limbs and emits `d` characters; the slice `[::-1]`
allocates and fills a new `d`-character string; `int()` parses `d` characters. Each of those
is a separate O(d) pass, so the total is **O(d) = O(log |x|)**. Because the constraint caps
`|x|` at `2^31`, `d <= 10` always, so in practice this is a constant amount of work — call it
O(1) with a fat constant.

## Space Complexity

**O(d)** auxiliary — two strings of length `d` (the forward one and the reversed one) plus the
parsed integer. Again `d <= 10`, so a handful of bytes, but it is genuinely not O(1): the
string version's memory grows with the input's digit count while the loop version's does not.

## Why This Approach Is Too Slow / Not Ideal

It is not slow. That is the unusual thing about this problem, and you should say so plainly
rather than pretending there is a complexity story. The objections are:

1. **It violates the stated model.** The line `int(digits[::-1])` materialises the full
   reversed value — for `x = 1534236469` that is `9646324351`, which needs 34 bits. The
   problem said we cannot hold that. The check on the next line is only meaningful *because*
   we already did the thing we were told we could not do. In C++ with `int`, the equivalent
   code has already lost the information by the time you test it: the multiply wrapped around,
   and `reversed_value < INT_MIN || reversed_value > INT_MAX` is trivially false on a value
   that is by construction an `int`. Signed overflow there is undefined behaviour, so the
   compiler is even allowed to delete the check.
2. **It answers a different question than the one asked.** An interviewer who says "no 64-bit
   integers" and gets back "Python has bignums" has learned nothing about you.
3. **It allocates.** Three heap objects for arithmetic that needs three machine words. Minor,
   but real in a hot path.

The concrete wasted work, stated the way section 6 wants it: **we build a value we are then
going to throw away**, and building it is exactly the illegal step.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Nothing is repeated. Be honest about that — this is not a memoisation problem, there is no
quadratic scan, no recomputed suffix. The brute force already touches each digit once, and so
does the optimal solution. If you try to force the usual "find the repeated work" narrative
here, you will say something false.

The wasted work is of a different kind: **we compute a quantity that is outside the
representable range, purely so that we can look at it and discard it.** The string solution's
cost is not time, it is that its correctness depends on an integer type the problem says we
do not have.

So the question to ask is not "how do I do less work?" but **"how do I make the decision
earlier — before the illegal value comes into existence?"**

## What information do I wish I had?

> "I'm standing in the loop holding `reversed_magnitude`, which I know fits. I'm about to do
> `reversed_magnitude * 10 + digit`. I wish I knew, *before* executing that line, whether its
> result would exceed the limit."

Phrased that way, the answer is immediate: I already know both operands, and I know the limit.
The predicate

```
reversed_magnitude * 10 + digit > limit
```

mentions the forbidden product. But it is a linear inequality, and I can move things across
the inequality sign until the forbidden product is gone:

```
reversed_magnitude * 10 + digit > limit
reversed_magnitude * 10       > limit - digit
reversed_magnitude            > (limit - digit) / 10
```

Since everything in sight is an integer, `reversed_magnitude > (limit - digit) / 10` is
equivalent to `reversed_magnitude > (limit - digit) // 10` — integer division is safe here,
and section 12 proves the equivalence is exact rather than off by one. Now look at what the
new test mentions: `reversed_magnitude` (known to be `<= limit`), `limit` (a constant), and
`digit` (a single digit, `0..9`). **`limit - digit` is smaller than `limit`, so every value in
the test is representable.** The forbidden product is gone.

## What data structure or technique provides that?

No data structure. The technique is **algebraic rearrangement of the overflow predicate** —
test the inverse operation instead of the operation. Three variables (`remaining`,
`reversed_magnitude`, `digit`) and one comparison.

This generalises. Any time you must detect that `a op b` overflows in a fixed-width type,
rewrite the condition using `op`'s inverse so both sides stay in range:

| Operation | Naive (broken) test | Pre-check |
| --------- | ------------------- | --------- |
| `a * b` | `a * b > MAX` | `a > MAX // b` (for `b > 0`) |
| `a * 10 + d` | `a * 10 + d > MAX` | `a > (MAX - d) // 10` |
| `a + b` | `a + b > MAX` | `a > MAX - b` (for `b >= 0`) |

The second Python-specific piece of the answer is **strip the sign before the loop**, so the
digit extraction never sees a negative number. That is not an optimisation; it is a
correctness requirement in this language. Here is the naive port of the standard C++ loop:

```python
reversed_value = 0
remaining = x
while remaining != 0:
    digit = remaining % 10
    remaining //= 10
    reversed_value = reversed_value * 10 + digit
```

Run it on `x = -123` and trace it:

| step | `remaining` before | `remaining % 10` | `remaining // 10` | comment |
| ---- | -----------------: | ---------------: | ----------------: | ------- |
| 1 | `-123` | `7` | `-13` | C would give `-3` and `-12` |
| 2 | `-13` | `7` | `-2` | C would give `-3` and `-1` |
| 3 | `-2` | `8` | `-1` | C would give `-2` and `0`, and stop next |
| 4 | `-1` | `9` | `-1` | **`-1 // 10 == -1`** |
| 5 | `-1` | `9` | `-1` | ... |

The loop never terminates. `-1 // 10` floors `-0.1` to `-1`, so `remaining` is a fixed point
and `while remaining != 0` is an infinite loop that silently grows `reversed_value` forever.
On LeetCode this shows up as "Time Limit Exceeded" on `x = -123`, which is a genuinely
confusing symptom for what is really a language-semantics bug. Even before the hang, the
extracted digits `7, 7, 8, 9, ...` bear no relation to `1, 2, 3`.

The fix is one line: `remaining = abs(x)` up front, and reattach `sign` at the end. Once
`remaining >= 0`, Python's flooring `//` and its `%` agree with C's truncating versions, and
the loop is ordinary.

(Section 21 shows the other fix — keeping the value signed and writing an explicit
truncate-toward-zero division. It is worth knowing, but it is more code and more chances to
get it wrong.)

## What complexity does that remove?

Asymptotically: nothing. Both solutions are O(d) in time with `d <= 10`. Do not claim an
improvement you cannot defend — an interviewer will notice, and rule 5 of good analysis is
not overclaiming.

What it actually buys:

- **Space goes O(d) → O(1).** No strings, three integer variables.
- **The algorithm becomes portable to a fixed-width machine.** The same code, transcribed into
  C++ with `int`, is correct — which is the entire point of the exercise.
- **Constant factor.** Ten integer operations against three string allocations and a decimal
  parse. Irrelevant for one call, real if you are reversing a few hundred million integers.
- **Early exit.** The guard can fire on the last digit and return without finishing, though at
  `d <= 10` that saves nothing measurable.

The honest one-line summary to say out loud: *"this isn't faster, it's legal."*

---

# 7. Optimal Approach

## Core Idea

Peel digits off the right end of `|x|` one at a time and push them onto the right end of an
accumulator. Peeling is `digit = remaining % 10; remaining //= 10`; pushing is
`accumulator = accumulator * 10 + digit`. Before each push, test whether the push would carry
the accumulator past the limit — using the rearranged inequality, so the illegal value is
never formed. If it would, return `0` immediately. At the end, reattach the sign.

Work on the magnitude, not on the signed value, so `%` and `//` behave the way the algorithm
assumes.

## Why This Works

Peeling from the right and pushing on the right is exactly digit reversal. After consuming the
low `t` digits of `|x|`, the accumulator holds those `t` digits in reversed order and
`remaining` holds the rest, still in original order. When `remaining` hits `0` every digit has
moved across, so the accumulator is the full reversal.

The guard is correct because the accumulator only ever grows, and it grows by exactly the push
we are about to test. If a push would exceed the limit, every later push would too (they are
strictly increasing in magnitude once the accumulator is non-zero), so bailing out at the first
violation loses no answers.

The limit depends on the sign because the 32-bit range is asymmetric: a positive answer may be
at most `2147483647`, a negative one may reach a magnitude of `2147483648`. We know the sign
of the answer before the loop starts — it is the sign of `x` — so we can pick the right limit
up front instead of testing after.

## Invariant

Write `|x|` in decimal as `d[k-1] d[k-2] ... d[1] d[0]`, with `d[0]` the units digit.

**At the top of each loop iteration, after `t` iterations have completed:**

1. `remaining` is the integer formed by the digits `d[k-1] ... d[t]` (the digits not yet
   consumed), and `remaining == 0` exactly when `t == k`.
2. `reversed_magnitude` is the integer formed by the digits `d[0] d[1] ... d[t-1]` written in
   that order — i.e. the reversal of the digits consumed so far, with leading zeros absent
   because they are simply not represented in an integer.
3. `0 <= reversed_magnitude <= limit`. This holds initially (`0 <= limit`) and is re-established
   by the guard before every push, so **no intermediate value the algorithm stores ever exceeds
   `limit`** — which is the property the problem's storage restriction demands.

Invariant 3 is the one that matters. It is what lets you say "this code would be correct with
32-bit `int`s", and it is what a follow-up question will probe.

---

# 8. Step-by-Step Optimal Algorithm

1. Define `INT_MAX = 2**31 - 1` and `INT_MIN = -2**31` as named constants. Do not sprinkle
   `2147483647` through the code.
2. Compute `sign = -1 if x < 0 else 1`. Note `x == 0` falls into the `+1` branch, which is
   harmless because the loop produces `0` and `+1 * 0 == 0`.
3. Compute the magnitude limit for the answer: `INT_MAX` if the answer will be positive,
   `-INT_MIN` (= `2147483648`) if it will be negative.
4. Set `remaining = abs(x)` and `reversed_magnitude = 0`.
5. While `remaining != 0`:
   1. `digit = remaining % 10` — the current units digit. Safe because `remaining >= 0`.
   2. `remaining //= 10` — drop that digit. Safe for the same reason.
   3. **Guard, before any multiplication:** if `reversed_magnitude > (limit - digit) // 10`,
      the push would exceed the limit, so `return 0`.
   4. `reversed_magnitude = reversed_magnitude * 10 + digit`.
6. Return `sign * reversed_magnitude`.

The ordering inside step 5 is the whole problem: **guard (5.3) strictly before push (5.4)**.
Swapping them gives you a solution that is correct in Python and wrong in every fixed-width
language, which is the failure mode this question exists to detect.

---

# 9. Optimal Python Solution

```python
class Solution:
    def reverse(self, x: int) -> int:
        INT_MAX = 2 ** 31 - 1          # 2147483647
        INT_MIN = -2 ** 31             # -2147483648

        sign = -1 if x < 0 else 1
        # Largest magnitude the reversed number is allowed to reach.
        # Positive results stop at 2147483647; negative ones may reach 2147483648.
        limit = INT_MAX if sign == 1 else -INT_MIN

        remaining = abs(x)             # non-negative, so // and % behave as expected
        reversed_magnitude = 0

        while remaining != 0:
            digit = remaining % 10
            remaining //= 10

            # Check BEFORE the multiply, never after: rearranged from
            # reversed_magnitude * 10 + digit > limit
            if reversed_magnitude > (limit - digit) // 10:
                return 0

            reversed_magnitude = reversed_magnitude * 10 + digit

        return sign * reversed_magnitude
```

---

# 10. Optimal Complexity

## Time Complexity

Let `d` be the number of decimal digits of `|x|`, so `d = floor(log10(|x|)) + 1` for `x != 0`
and `d = 0` for `x = 0` (the loop body never runs). Each iteration removes exactly one digit
from `remaining` — `remaining //= 10` strictly decreases it and reaches `0` after `d` steps —
and performs a fixed number of machine-word operations: one modulo, one division, one
subtraction, one division, one comparison, one multiply, one addition. So the total is
**O(d) = O(log |x|)**.

Because the constraint caps `|x|` at `2^31 ≈ 2.1 × 10^9`, we have `d <= 10` for every legal
input. The loop therefore runs at most ten times regardless of the input, so this is
**O(1) in practice** — a bounded constant, not merely an amortised one. Saying "O(log x), and
since x < 2^31 that's at most 10 iterations, so effectively constant" is the precise answer.

## Space Complexity

**O(1)** auxiliary, and this is the real gain over the string version. We hold four integers
(`sign`, `limit`, `remaining`, `reversed_magnitude`) plus the loop-local `digit`, and every one
of them is bounded by `2^31` by invariant 3 of section 7. Nothing is allocated, nothing scales
with `d`, and there is no recursion, so no stack growth.

---

# 11. Why Is This Optimal?

**Time: yes, up to constant factors, with a defensible lower bound.** Any correct algorithm
must read every decimal digit of `x`. Suppose an algorithm returned without inspecting digit
`d[i]`. An adversary changes `d[i]` to a different value; that changes `|x|`'s reversal in the
`10^(k-1-i)` place, so it changes the correct answer (or changes whether the answer overflows).
The algorithm cannot distinguish the two inputs, so it is wrong on one of them. Reading all `d`
digits is therefore necessary, giving **Ω(d)**, and this algorithm is O(d).

**Space: yes.** O(1) is the floor — you cannot use less than a constant number of words — and
we achieve it.

The one caveat worth stating rather than hiding: on real hardware, `%` and `//` by 10 are
integer divisions, which are among the slowest integer instructions. A compiler will strength-
reduce division by the constant 10 into a multiply-and-shift, so this is not a practical
concern, but if someone asks "can you avoid the divisions?" the answer is "the compiler
already did". There is no asymptotically better algorithm to reach for.

---

# 12. Correctness Reasoning

**The guard is exactly equivalent to the condition it replaces — no off-by-one.**
Let `L = limit - digit`. Since `digit <= 9` and `limit >= 2147483647`, `L >= 0`. Write
`L = 10q + r` with `q = L // 10` and `0 <= r <= 9`. Let `R = reversed_magnitude >= 0`.

- If `R > q`, then `R >= q + 1`, so `R * 10 >= 10q + 10 > 10q + r = L`. Hence
  `R * 10 + digit > limit`: the push genuinely overflows, and we correctly return `0`.
- If `R <= q`, then `R * 10 <= 10q <= L`. Hence `R * 10 + digit <= limit`: the push genuinely
  fits, and we correctly perform it.

So `R > (limit - digit) // 10` holds **if and only if** `R * 10 + digit > limit`. The guard is
not conservative and not permissive; it is exact.

**No stored value ever exceeds `limit`.** `reversed_magnitude` starts at `0 <= limit`, and the
only assignment to it is guarded by the test just proved, which permits the push only when the
result is `<= limit`. `remaining` starts at `abs(x) <= 2^31` and only decreases.
`limit - digit <= limit`. Therefore invariant 3 of section 7 holds throughout, and every value
the algorithm stores fits in the range the problem allows. This is what makes the solution a
faithful answer to the "no 64-bit integers" restriction rather than a Python-only trick.

**The reversal is correct.** By induction on the loop. Initially `t = 0`: `remaining = |x|`
(all digits, unconsumed) and `reversed_magnitude = 0` (the empty reversal). Assume the
invariant after `t` iterations. Iteration `t+1` reads `digit = d[t]` (the units digit of
`remaining`, which by the invariant is `d[k-1]...d[t]`), removes it from `remaining` leaving
`d[k-1]...d[t+1]`, and appends it to the low end of `reversed_magnitude`, giving
`d[0]d[1]...d[t]`. That is exactly the invariant at `t+1`. The loop exits when `remaining == 0`,
i.e. at `t = k`, where `reversed_magnitude = d[0]d[1]...d[k-1]` — the full reversal.

**Trailing zeros need no special case.** If `d[0] = 0` then the first iteration computes
`reversed_magnitude = 0 * 10 + 0 = 0`, which is the correct partial result: the reversal of
"0" is 0, and a leading zero in a numeral simply is not represented. `120 -> 0 -> 2 -> 21`.

**The sign is handled correctly.** For `x >= 0`, `sign = 1` and `abs(x) = x`, so the answer is
the reversal of `x`. For `x < 0`, `sign = -1`, we reverse `|x|`, and negate — which is the
definition of "reverse the digits, keep the sign". For `x = 0` the loop body never executes and
we return `1 * 0 = 0`.

**Termination.** `remaining` is a non-negative integer that strictly decreases every iteration
(`remaining //= 10` with `remaining >= 1` yields a strictly smaller non-negative integer), so
the loop runs at most `d` times. Note that this argument depends on `remaining >= 0` — it is
exactly the argument that *fails* for the naive signed port, where `-1 // 10 == -1` is a fixed
point and the loop never terminates.

**About the asymmetric limit.** The negative branch permits a magnitude of `2147483648`. Is
that branch ever taken with a value that a positive input would have rejected? No — and this is
worth being precise about rather than hand-waving. For the reversal's magnitude to be exactly
`2147483648`, the input's magnitude would have to be `8463847412 * 10^j` for some `j >= 0`
(reversal only loses trailing zeros, so the input is the digit-reverse of the result, possibly
padded with trailing zeros). The smallest such value, `8463847412`, already exceeds
`INT_MAX = 2147483647`, so it is not a legal input. **The asymmetry never fires on this
problem's input domain.** Using `INT_MAX` as the limit for both signs would also pass every
test. Write the correct version anyway: it costs one conditional expression, it is the right
answer to the "what about 64-bit inputs?" follow-up, and being able to explain *why* it never
fires is a better answer than either ignoring it or pretending it matters.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Zero | `x = 0` | A `do-while`-shaped loop that runs once and emits a stray digit; a `sign` computation that returns `-1` for `0` | `abs(0) == 0`, the `while` body never runs, and `sign = 1`, so we return `1 * 0 = 0` |
| Any negative input | `x = -123` → `-321` | Porting the C loop verbatim: `-123 % 10 == 7` and `-1 // 10 == -1` give wrong digits and an **infinite loop** | `abs(x)` first, so `%` and `//` only ever see non-negative operands |
| Trailing zeros | `x = 120` → `21`; `x = -100` → `-1` | Reversing as a string and keeping `"021"`, or special-casing zeros | `0 * 10 + 0 = 0`; leading zeros are unrepresentable in an integer |
| Single digit | `x = 5` → `5`; `x = -5` → `-5` | Off-by-one loop bound that returns `0`, or a guard that rejects on the first digit | One iteration: guard compares `0 > 214748364`, false, push gives `5` |
| Overflow on the very last digit | `x = 1534236469` → `0` (reversal `9646324351`) | Checking the bound after the multiply, which in C++ has already wrapped | The guard fires on iteration 10, before the multiply, and returns `0` |
| `INT_MIN` itself | `x = -2147483648` → `0` | In C++, `abs(INT_MIN)` is undefined behaviour; in Python `abs` is fine but the answer must still be `0` | `abs` gives `2147483648`, the loop reverses toward `8463847412`, and the guard fires long before |
| Boundary that just fits | `x = 1463847412` → `2147483641`; `x = -1463847412` → `-2147483641` | Writing `>=` instead of `>` in the guard: the accumulator hits exactly `214748364` before the last digit, so the check fires and wrongly returns `0` | Section 12 proves strict `>` is the exact test, so `2147483641 <= 2147483647` is accepted |
| Boundary that just overflows | `x = 1563847412` → `0` (reversal `2147483651`) | A guard loose by one accepts an illegal answer | Same exactness proof, in the other direction |
| Widest input that can never overflow | `x = 999999999` → `999999999` | Adding an unnecessary early-exit heuristic on digit count and getting it wrong | Nine digits reverse to at most nine digits, so the guard simply never fires |

---

# 14. Dry Run the Optimal Solution

`x = 1534236469` — ten digits, and the overflow is only detectable on the final push. This is
the case that separates a correct guard from a guard that checks too late.

`sign = 1`, `limit = 2147483647`, `remaining = 1534236469`, `reversed_magnitude = 0`.

| iter | `remaining` in | `digit` | `remaining` out | `(limit - digit) // 10` | guard `rev > that`? | `reversed_magnitude` out |
| ---: | -------------: | ------: | --------------: | ----------------------: | ------------------- | -----------------------: |
| 1 | 1534236469 | 9 | 153423646 | 214748363 | `0 > 214748363` → no | 9 |
| 2 | 153423646 | 6 | 15342364 | 214748364 | `9 > …` → no | 96 |
| 3 | 15342364 | 4 | 1534236 | 214748364 | `96 > …` → no | 964 |
| 4 | 1534236 | 6 | 153423 | 214748364 | `964 > …` → no | 9646 |
| 5 | 153423 | 3 | 15342 | 214748364 | `9646 > …` → no | 96463 |
| 6 | 15342 | 2 | 1534 | 214748364 | `96463 > …` → no | 964632 |
| 7 | 1534 | 4 | 153 | 214748364 | `964632 > …` → no | 9646324 |
| 8 | 153 | 3 | 15 | 214748364 | `9646324 > …` → no | 96463243 |
| 9 | 15 | 5 | 1 | 214748364 | `96463243 > …` → no | 964632435 |
| 10 | 1 | 1 | 0 | 214748364 | **`964632435 > 214748364` → yes** | — `return 0` |

Note iteration 9: `96463243` is comfortably under the threshold, so nothing looks wrong yet.
The very next push is the one that would produce `9646324351`. A solution that checked
`reversed_magnitude > INT_MAX` *after* pushing would, in C++, be inspecting a wrapped-around
value at that point and would happily return garbage.

A second, shorter trace for the trailing-zero case, `x = 120` (`sign = 1`, `limit = 2147483647`):

| iter | `remaining` in | `digit` | `remaining` out | guard fires? | `reversed_magnitude` out |
| ---: | -------------: | ------: | --------------: | ------------ | -----------------------: |
| 1 | 120 | 0 | 12 | no | `0 * 10 + 0 = 0` |
| 2 | 12 | 2 | 1 | no | `0 * 10 + 2 = 2` |
| 3 | 1 | 1 | 0 | no | `2 * 10 + 1 = 21` |

Return `1 * 21 = 21`. The leading zero disappeared without a single line of code addressing it.

---

# 15. How I Would Explain This While Coding

> "The mechanical part is a digit loop: peel the units digit off with `% 10`, drop it with
> `// 10`, and append it to an accumulator with `acc * 10 + digit`. That reverses the digits.
>
> Two things need care. First, negatives. I'm going to take `abs(x)` up front and remember the
> sign separately, because in Python `%` and `//` floor toward negative infinity — `-123 % 10`
> is `7`, not `-3`, and worse, `-1 // 10` is `-1`, so a loop over a negative value never
> reaches zero and just hangs. Working on the magnitude sidesteps all of that.
>
> Second, the overflow rule, which is the actual question. I can't compute `acc * 10 + digit`
> and then check it, because the problem says I don't have a wider type to compute it in — in
> C++ that multiply would wrap and I'd be testing a corrupted value. So I rearrange the
> inequality: `acc * 10 + digit > limit` is the same as `acc > (limit - digit) / 10`, and that
> version only mentions values I'm allowed to hold. I check that before the multiply and bail
> out with zero.
>
> One subtlety on the limit: the 32-bit range is asymmetric, `-2147483648` to `2147483647`, so
> the biggest allowed magnitude is `2147483648` if the answer is negative and `2147483647` if
> it's positive. I know the answer's sign before I start, so I pick the limit up front. On this
> problem's inputs that distinction can never actually be reached — you'd need an input of
> `8463847412`, which is out of range — but it's the right thing to write.
>
> It's O(number of digits), which is at most 10 here, and O(1) space."

---

# 16. How I Should Code It in an Interview

1. Write the two constants first, named. `INT_MAX = 2**31 - 1`, `INT_MIN = -2**31`. Typing
   `2147483647` from memory is how you get an off-by-one you cannot see.
2. `sign = -1 if x < 0 else 1` — one line, before anything else. Say "I'm separating the sign
   so the loop only sees non-negative values" as you type it.
3. `limit = INT_MAX if sign == 1 else -INT_MIN`. Explain the asymmetry in one sentence.
4. `remaining = abs(x)` and `reversed_magnitude = 0`.
5. The loop: extract, drop, **guard**, push. In that order.
6. `return sign * reversed_magnitude`.

Order-of-operations traps to call out explicitly, because these are the ones that actually get
hit:

> **The guard goes before the multiply, not after.** `if reversed_magnitude * 10 + digit > limit`
> is the natural thing to type and it is the one line the problem exists to catch. In Python it
> even passes the tests, which is worse — you will believe you solved it.

> **`abs(x)` before the loop, not `x`.** Otherwise Python's floor semantics produce wrong
> digits on negatives and then hang on `-1 // 10 == -1`. If the interviewer is a C++ person
> they may not believe you until you show them `-123 % 10`.

> **Strict `>`, never `>=`.** `if reversed_magnitude >= (limit - digit) // 10` is a real,
> reachable bug: on `x = 1463847412` the accumulator reaches exactly `214748364` before the
> final digit, so `>=` fires and returns `0` even though the true answer `2147483641` is
> perfectly legal. The equivalence proof in section 12 produces strict `>`; use what the proof
> gives you.

> **Keep the `- digit` term** — but know what it does and does not buy. It is what makes the
> guard *exactly* equivalent to `rev * 10 + digit > limit`. Interestingly, dropping it (writing
> `limit // 10`) does **not** break any input this problem can hand you: the two values that
> would distinguish the two forms are `8463847412` and `9463847412`, both outside the input
> range. Same story for the asymmetric limit — using `INT_MAX` for both signs also passes
> everything. So do not claim in the interview that these are bugs, because they are not
> reachable here. Claim the right thing instead: with the `- digit` term you have a two-line
> proof of correctness, and without it you are relying on a coincidence of the input bounds
> that stops holding the moment someone asks the 64-bit follow-up.

A last piece of interview craft: after you write the guard, immediately test it out loud on
`1534236469` and on `1463847412` — one that must fail and one that must pass. Guards are
where off-by-ones live, and demonstrating the two-sided check unprompted is more convincing
than any amount of explanation.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
x = -123
Expected: -321
The Python-semantics test. If you looped over the signed value instead of abs(x), this
produces wrong digits and then hangs forever — a TLE that looks like a performance problem
but is really -1 // 10 == -1.
```

```text
x = 120
Expected: 21
Trailing zeros. Catches a string-based solution that returns "021", and confirms the
arithmetic version needs no special case.
```

```text
x = 1534236469
Expected: 0
The overflow case. Catches a guard placed after the multiply — which in Python still returns
0 here, so pair it with the next test, which is the one that actually distinguishes a correct
guard from a too-eager one.
```

```text
x = 1463847412
Expected: 2147483641
The boundary that must be ACCEPTED. Its reversal is 6 below INT_MAX, and the accumulator
sits at exactly 214748364 before the final push. This is the one input that catches a guard
written with >= instead of >; verified as the distinguishing case.
```

```text
x = 1563847412
Expected: 0
The boundary that must be REJECTED. Its reversal is 2147483651, four above INT_MAX. Together
with the previous test this pins the guard exactly.
```

```text
x = -2147483648
Expected: 0
INT_MIN. Catches an abs() that overflows in a fixed-width port, and exercises the negative
branch of the limit selection.
```

```text
x = 0
Expected: 0
Catches a loop shape that runs at least once, and a sign computation that maps 0 to -1
(which would return -0 in a language where that is distinguishable, or just look wrong).
```

---

# 18. Common Interview Mistakes

- **Checking the bound after the multiplication.** `if reversed * 10 + digit > INT_MAX: return 0`
  reads fine and passes in Python, which is exactly why it is dangerous. It is the wrong answer
  to the question asked, and in C++ the multiply has already overflowed — undefined behaviour,
  so an optimising compiler may remove the check entirely as unreachable.
- **Porting the C++ digit loop into Python without touching `%` and `//`.** Produces garbage
  digits on negatives and then an infinite loop, because `-1 // 10 == -1`. The symptom (TLE)
  points at the wrong cause.
- **Using `INT_MIN // 10` as the negative threshold.** In C that is `-214748364`; in Python
  floor division gives `-214748365`. Off by one in the wrong direction, and it will accept an
  overflowing value. If you write the signed-loop variant (section 21), the constant you need
  is `-(-INT_MIN // 10)`.
- **Using `int(x / 10)` to get truncating division.** It happens to be exact here because
  `|x| < 2^31 < 2^53` and float64 has 53 bits of mantissa, but it is a habit that silently
  breaks the moment the values get larger, and it converts an exact integer problem into a
  floating-point one for no reason.
- **Reversing the string including the minus sign.** `str(-123)[::-1]` is `"321-"`, which
  `int()` refuses to parse. Always take `abs` before stringifying.
- **Returning the clamped value instead of `0`.** Read the rule; this problem says `0`.
- **Forgetting that the answer's sign is known in advance** and therefore doing the bound check
  twice (once for each sign) inside the loop. It works, but picking the limit before the loop
  is simpler and makes the asymmetry explicit.
- **Claiming this is "O(1) so complexity doesn't matter" and stopping there.** True, and it is
  also the reason the interviewer is not asking about complexity. The graded content is the
  guard and the sign handling; if you spend your time on Big-O you have misread the question.

---

# 19. Pattern Recognition

## Main Pattern

**Digit-by-digit number construction with a pre-operation overflow guard.** Peel with `% 10`
and `// 10`, push with `* 10 + digit`, and test the bound by rearranging the inequality so the
overflowing expression never has to be evaluated.

## What clues should make me think of it?

- The statement pins a **fixed-width integer range** and tells you what to do when you leave
  it. Ranges in the output spec mean the boundary is the exercise.
- A sentence explicitly forbidding a wider type ("cannot store 64-bit integers", "assume 32-bit
  registers"). Any time the natural intermediate value is banned, look for an algebraic
  rearrangement of the predicate.
- The transformation is on the **decimal representation** of a number rather than on a
  collection — reverse, palindrome-check, digit sum, "string to integer".
- Nothing in the problem scales: one input, bounded size. When complexity is trivially O(1),
  the difficulty has been moved into correctness and representation.

## When should I NOT use this pattern?

- When you genuinely have arbitrary precision and no restriction — then string reversal is
  clearer, and pretending otherwise is cargo-culting.
- When the task is about the **binary** representation (reverse bits, count set bits, swap
  nibbles). Those want masks and shifts, not `% 10` — the digit loop is decimal-specific.
- When you need the digits as a sequence for a more complex operation (sorting them, matching a
  pattern, DP over positions). Then materialise the digit list and work on it; digit DP is a
  different pattern entirely.
- When the rule is "return the low 32 bits" rather than "return 0 on overflow". That is
  masking, and the pre-check would be actively wrong.

## Related pattern

**Palindrome Number** (problem 35 in this list) is the same peel-and-push loop, used to build
the reverse of only *half* the number so that no overflow is possible at all — a neat
alternative escape from the same constraint. **String to Integer (atoi)** is the mirror image:
it consumes digits from the left, pushes them with the same `* 10 + digit`, and needs the same
pre-multiply guard, plus clamping instead of zeroing. **Add Two Numbers** (problem 27) and
**Add Binary** (problem 39) are the carry-propagation cousins: same digit-at-a-time discipline,
different arithmetic. If you are comfortable with the guard here, all four become the same
problem with different decorations.

---

# 20. Interview Follow-Ups

**"Now do it without `abs()` — keep the value signed."**
See section 21. You need a truncate-toward-zero division, because Python's `//` floors, and a
two-sided guard using `INT_MAX // 10` and `-(-INT_MIN // 10)`. Mention that in C++ this is the
*natural* version, because `abs(INT_MIN)` is undefined behaviour there — which is a good reason
to know it.

**"What if the rule were 'clamp to INT_MAX / INT_MIN' instead of 'return 0'?"**
Replace `return 0` with `return INT_MAX if sign == 1 else INT_MIN`. The guard's position does
not change. Worth noting that clamping is what `strtol` does and what most real parsers do.

**"What if the input were a 64-bit integer and you had to detect 64-bit overflow?"**
Structurally identical with `limit = 2**63 - 1` / `2**63`. This is where the asymmetric-limit
handling stops being decorative: `reverse(-8463847412)` fits in 64 bits, so the negative branch
becomes reachable. Same code, different constants.

**"Reverse the number in base b instead of base 10."**
Replace every `10` with `b`; the guard becomes `reversed > (limit - digit) // b`. The proof in
section 12 goes through unchanged for any `b >= 2`. For `b = 2` you would instead use bit
tricks, because reversing 32 bits has a well-known O(log 32) divide-and-conquer solution with
masks.

**"Can you avoid the division entirely?"**
Not meaningfully in Python. In C you could convert to a digit buffer with repeated subtraction
or use the compiler's magic-number reciprocal multiplication — which is what it already emits
for `/ 10` on a constant. Not worth pursuing.

**"How would you test this if you couldn't see the reference implementation?"**
Property-based testing: for every `x` whose reversal fits, `reverse(reverse(x)) == x` *unless*
`x` has trailing zeros — the trailing-zero caveat is itself the interesting part of the answer.
Plus exhaustive testing over all 5-digit inputs and targeted fuzzing of 10-digit magnitudes,
which is exactly what the verification script for these notes does.

---

# 21. Alternative Optimal Approach

**Keep the value signed and use C-style truncating division.**

This is the version every C++/Java editorial shows, and it is worth being able to write because
it never forms `abs(INT_MIN)` — a value that does not exist in a 32-bit type. The cost is that
Python does not give you truncating division, so you have to build it, and the guard becomes
two-sided.

```python
class SolutionSigned:
    def reverse(self, x: int) -> int:
        INT_MIN, INT_MAX = -2 ** 31, 2 ** 31 - 1
        POS_LIMIT = INT_MAX // 10          # 214748364
        NEG_LIMIT = -(-INT_MIN // 10)      # -214748364, NOT INT_MIN // 10

        reversed_value = 0
        remaining = x

        while remaining != 0:
            # Truncate toward zero, the way C does — Python's // floors instead.
            if remaining > 0:
                digit = remaining % 10
                remaining //= 10
            else:
                digit = -((-remaining) % 10)
                remaining = -((-remaining) // 10)

            if reversed_value > POS_LIMIT or (reversed_value == POS_LIMIT and digit > 7):
                return 0
            if reversed_value < NEG_LIMIT or (reversed_value == NEG_LIMIT and digit < -8):
                return 0

            reversed_value = reversed_value * 10 + digit

        return reversed_value
```

Points to understand rather than memorise:

- `digit` is **negative** when `remaining` is negative, which is what keeps `reversed_value * 10 + digit`
  moving in the right direction without a separate sign variable.
- `POS_LIMIT = INT_MAX // 10 = 214748364` and the magic `7` is the last digit of
  `INT_MAX = 2147483647`. Likewise `NEG_LIMIT = -214748364` and the `8` is the last digit of
  `INT_MIN = -2147483648`. This is the same inequality as the main solution, just with the
  division folded into a constant and the remainder compared separately.
- `NEG_LIMIT` is the trap. `INT_MIN // 10` in Python is `-214748365` (flooring), while C gives
  `-214748364`. Writing `INT_MIN // 10` here makes the guard one step too permissive. The safe
  spelling is `-(-INT_MIN // 10)`: negate first so the division sees a positive operand.
- The `> 7` / `< -8` comparisons only fire when `reversed_value` is *exactly* at the threshold,
  because if it were above, the first half of the `or` already returned.

**Which to prefer in an interview:** the `abs()`-based version in section 9. It has one guard
instead of two, no magic digits, no hand-rolled division, and the sign logic is a single
multiply at the end. Bring up the signed version as the answer to "what if you couldn't use
`abs`?", which in a C++ interview is a fair question, since `abs(INT_MIN)` is undefined
behaviour there.

**Not worth learning:** any variant that reverses the decimal string and then range-checks. It
is the brute force from section 5, it is correct in Python, and it answers a different question
than the one asked.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Digit peel/push loop (`% 10`, `// 10`, `* 10 + d`) with a pre-multiply overflow guard
**Brute Force:** `int(str(abs(x))[::-1])`, reattach sign, then range-check the finished value
**Brute Time:** O(d) with d ≤ 10 — not slow, but it builds the value the problem forbids
**Bottleneck:** The overflow test needs a number that does not fit in the type you are allowed to use
**Key Insight:** Rearrange `rev * 10 + digit > limit` into `rev > (limit − digit) // 10`, which
mentions only in-range quantities — and take `abs(x)` first so Python's flooring `//` and `%`
never see a negative
**Optimal Algorithm:** Split off the sign, pick `limit` = `2**31 − 1` (positive) or `2**31`
(negative), then loop: extract digit, drop it, **guard**, push
**Optimal Time:** O(d) = O(log |x|), at most 10 iterations, so effectively O(1)
**Optimal Space:** O(1) — four integers, all provably ≤ `limit`
**Invariant:** `reversed_magnitude` is the reverse of the digits consumed so far and is always
`≤ limit`; `remaining` holds the digits not yet consumed
**Main Edge Case:** `-123` — the naive signed loop yields digits `7,7,8,9,…` and then hangs on
`-1 // 10 == -1`
**Main Coding Trap:** Guard **before** the multiply, never after

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`,
`.java`, `.cpp` or notebook files. Searching by title (`Reverse Integer`), by LeetCode slug
(`reverse-integer`), and by normalised filename (`reverse_integer`, `053_*`) returned nothing,
so there is no prior attempt to compare against.

If an implementation appears here later, the four things to check are: (a) does the overflow
test happen **before** `reversed * 10 + digit`, or after it; (b) does the digit loop run over
`abs(x)` rather than over a signed value — if it is signed, verify it does not use bare `%` and
`//`, which would hang on negatives; (c) if it uses a threshold constant, is it
`-(-INT_MIN // 10)` (`-214748364`) rather than `INT_MIN // 10` (`-214748365`); and (d) does it
return `0` on overflow rather than clamping.
