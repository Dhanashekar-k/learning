# Palindrome Number

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/palindrome-number
**Topics:** Math
**Main Pattern:** Digit manipulation — reverse only half the number
**CSV Position:** 35
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed a single signed integer `x` and must answer a yes/no question: does its
decimal representation read the same forwards and backwards?

The parts that actually shape the code:

- **The input is a number, not a string.** LeetCode's own follow-up — *"could you solve it
  without converting the integer to a string?"* — is the real question being asked here. If
  you are allowed `str(x)`, this is a two-line problem and there is nothing to discuss. The
  interesting version bans that, so every digit has to be extracted arithmetically with `% 10`
  and `// 10`.
- **`x` can be negative.** `-2^31 <= x <= 2^31 - 1`. A negative number is written with a
  leading `-` and there is no trailing `-`, so *no negative number is ever a palindrome*.
  That is a one-line early return, and forgetting it is the single most common wrong answer.
- **Trailing zeros are poison.** `10` is not a palindrome, because reversing it would give
  `01`, and `01` is not how we write `1`. Any number that ends in `0` and is not `0` itself
  is automatically not a palindrome. This is the second trap, and unlike the negative case it
  is *not* obvious — it also happens to be exactly the case that breaks the clever solution
  if you leave it out.
- **The range is 32-bit signed.** `-2147483648 .. 2147483647`, so at most 10 decimal digits
  plus a sign. That bound is what makes "reverse the whole number and compare" dangerous in a
  fixed-width language, and it is why the intended solution reverses only half.

Let `d` denote the number of decimal digits of `x`, so `d = floor(log10(|x|)) + 1` for
`x != 0`. Here `d <= 10`. All complexities below are in terms of `d`.

What makes it hard is not the algorithm — it is noticing that the follow-up turns a trivial
string question into a small exercise in digit arithmetic, and that the arithmetic version has
two silent failure modes (sign and trailing zeros) that the string version handles for free.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and immediately ask whether the string conversion is allowed. That one question
   decides which problem you are solving.
2. Say out loud that negatives are never palindromes, and give the reason (`-121` reads
   `121-` backwards).
3. Give the string one-liner as the baseline, with its cost, and say why it is not the answer
   they want.
4. Point at the observation that buys the real solution: **you only ever need to compare half
   the digits.**

Something you could actually say:

> "I need to decide whether the decimal digits of `x` read the same in both directions. The
> quick version is `str(x) == str(x)[::-1]` — that's `O(d)` time in the number of digits, but
> it allocates an `O(d)` string, and I assume the follow-up about not converting to a string
> is the real question. Before I do anything arithmetic: negatives are out immediately,
> because of the sign, so `-121` is false. And I'll flag `10` — reversing gives `01`, which
> isn't a palindrome, so anything ending in zero except zero itself is out too. My first
> arithmetic idea would be to reverse the whole number and compare, but the reversal of
> `2147483647` is `7463847412`, which doesn't fit in a 32-bit int — so I'd rather reverse only
> the bottom half and compare it against the top half. That never builds a number bigger than
> the input."

---

# 3. Clarifying Questions

- **Am I allowed to convert to a string?** This is the only question that genuinely matters.
  If yes, the problem is over; if no, we are doing digit arithmetic.
- **What integer width should I assume?** In Python it does not matter, but in a C++/Java
  interview the answer determines whether "reverse the whole number" is even legal. Saying
  "in Python ints are arbitrary precision, so full reversal is safe here, but I'll write the
  half-reversal version because it's what the follow-up is asking for and it ports to a 32-bit
  language" is a strong answer.
- **Is `0` a palindrome?** Yes — one digit, reads the same both ways. Worth confirming since
  it is the sole exception to the trailing-zero rule.
- **Should I handle `None` / non-integer input?** Normally no; the signature is `int -> bool`.

Do *not* ask "can `x` be negative" — the constraint line already says `-2^31 <= x`, and the
second official example is `-121`. Asking a question the statement answers wastes the
interviewer's time; instead, *state* the consequence: negatives are always false.

**Which constraints decide the algorithm:** the input is a *single* number, not a collection,
so there is no `n` to be asymptotic in — the size parameter is the digit count `d <= 10`. That
means every reasonable solution is effectively constant-time and the interviewer is not
grading speed. What they *are* grading is (a) whether you avoid the string, (b) whether you
handle sign and trailing zeros, and (c) whether you notice that the 32-bit bound makes full
reversal overflow-prone. The `2^31` boundary is a hint, not decoration.

---

# 4. What Should I Notice?

### "Reads the same forwards and backwards" — but the input is an int

A palindrome is a property of a *digit sequence*. An integer is a digit sequence you cannot
index. So the whole problem is: how do I get at digit `i` without materialising the sequence?
The two tools are `x % 10` (last digit) and `x // 10` (drop the last digit). Those two
operations only ever give you digits **from the right**, one at a time. That asymmetry — cheap
from the right, expensive from the left — is the shape of the problem, and it is why the
solution builds a reversed number rather than comparing digit `i` to digit `d-1-i` directly.

### "Without converting to a string"

This is an explicit ban on the `O(d)`-space approach. When a follow-up bans a data structure,
it is almost always asking for the same work done **in place / in registers**. Here the
in-registers version of "reverse the digits" is Horner's rule run backwards:
`reverted = reverted * 10 + x % 10`, which is exactly how you build a number left-to-right
from digits arriving right-to-left.

### The bound is `2^31 - 1`, not `10^18`

A stated 32-bit range in a problem whose natural solution *constructs a new number of the same
digit length* is a deliberate overflow hint. `2147483647` reversed is `7463847412`, which is
larger than `2^31 - 1` — so the naive "reverse it all and compare" would overflow in Java/C++
for perfectly legal inputs. The fix is not "use a 64-bit accumulator"; it is to notice you
never needed the full reversal.

### A palindrome is symmetric, so half the digits are redundant

If the first half matches the reversed second half, the number is a palindrome — checking the
second half against the reversed first half is the same comparison written twice. So we can
stop halfway. This kills the overflow *and* halves the work, and it is the actual insight of
the problem.

### Trailing zeros are the asymmetric case

Leading zeros are not written; trailing zeros are. So a digit string can end in `0` but never
begin with one (except the single digit `0`). Palindromicity requires first digit == last
digit, so last digit `0` forces first digit `0`, which forces `x == 0`. That single line of
reasoning is both the edge case *and*, as section 7 shows, a correctness requirement for the
half-reversal loop.

---

# 5. Brute-Force Approach

## Intuition

Turn the number into the thing the question is actually about — its digit string — and compare
it with its own reverse. This is what everybody writes first, and it is completely correct.
It also handles the sign for free: `str(-121)` is `"-121"`, whose reverse is `"121-"`, and
those differ, so negatives come out false without a special case.

## Algorithm

1. Convert `x` to its decimal string `text`.
2. Reverse `text`.
3. Return whether the two strings are equal.

## Python Code

```python
class SolutionBrute:
    def isPalindrome(self, x: int) -> bool:
        text = str(x)
        return text == text[::-1]
```

## Time Complexity

**O(d)** where `d` is the number of decimal digits. `str(x)` performs repeated division by a
power of ten to emit `d` characters; the slice `text[::-1]` copies those `d` characters; the
`==` comparison walks at most `d` characters. Three linear passes over `d` items, so `O(d)`.
Since `d <= 10` here, this is a fixed handful of operations.

## Space Complexity

**O(d)** auxiliary — two strings of length `d` are allocated (the conversion and the reversed
copy). Nothing else scales.

## Why This Approach Is Too Slow / Not Ideal

It is not asymptotically slower in *time* — and it would be dishonest to claim otherwise. The
brute force here is worse in two other ways, and both are the point of the problem:

- **It allocates `O(d)` memory** for a question that needs no memory at all. The answer is a
  single bit; building an entire string to produce it is the wasted work.
- **The follow-up explicitly forbids it.** If you stop here, you have answered the easy half
  of the question and skipped the half the interviewer cares about.

Worth knowing what the *genuinely slower* arithmetic attempt looks like, so you can rule it
out out loud: compare digit `i` from the left with digit `i` from the right, where the `i`-th
digit from the left is `(x // 10**(d-1-i)) % 10`. Each of those extractions costs a division
by a large power of ten, so you pay `O(d)` per digit and `O(d^2)` overall — strictly worse
than the string version, with more code and more off-by-one risk in the exponent. Mention it
and discard it; do not implement it.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct kinds of waste, and it helps to separate them.

**First, materialisation.** The string version builds a full `d`-character array so it can
index it from both ends. But the only fact we need out of that array is a sequence of `d/2`
equality tests. We are constructing an entire data structure to answer a boolean.

**Second — and this is the one that survives even after you go arithmetic — symmetry is being
checked twice.** Suppose you take the obvious next step and reverse the whole number:

```python
class SolutionFullReverse:
    def isPalindrome(self, x: int) -> bool:
        if x < 0:
            return False

        original = x
        reverted = 0
        while x > 0:
            reverted = reverted * 10 + x % 10
            x //= 10

        return reverted == original
```

This is correct in Python and uses `O(1)` space. But look at what it computes. To decide
whether `12321` is a palindrome, it builds all five digits of the reversal and compares all
five. The comparison of digit 1 against digit 5 and the comparison of digit 5 against digit 1
are the *same* comparison. Half of the loop iterations produce information we already had.

That redundancy has a concrete cost: **`reverted` grows to the full magnitude of `x`.** For
`x = 2147483647` the loop builds `7463847412`, which exceeds `2^31 - 1`. In Python that is
fine; in Java or C++ with a 32-bit accumulator it is undefined behaviour or a wraparound, and
the function returns garbage on a perfectly legal input. So the redundant work is not merely
slow — it is the direct cause of the overflow bug.

## What information do I wish I had?

> "I wish I could compare the bottom half of the number, reversed, against the top half —
> without ever building a value larger than `x` itself, and without knowing `d` in advance."

The "without knowing `d` in advance" clause is the interesting one. Counting digits first
(one pass) and then peeling exactly `d/2` of them (a second pass) works, but it needs a
separate digit-count loop and an odd/even branch computed from `d`. It would be nicer if the
loop could *discover* the midpoint by itself.

## What data structure or technique provides that?

No data structure — a **loop condition**. Watch the two quantities as digits move across:

- `x` loses one digit per iteration, so it shrinks by roughly a factor of 10.
- `reverted` gains one digit per iteration, so it grows by roughly a factor of 10.

They are moving towards each other at the same rate. Therefore **the moment `reverted` catches
up with `x` is the midpoint**, and the loop condition `while x > reverted` is a self-detecting
halfway test. No digit count, no `d`, no `10**k`.

Precisely: after `k` iterations, `x` holds the top `d - k` digits and `reverted` holds the
reverse of the bottom `k` digits. While `d - k > k`, `x` strictly has more digits than
`reverted`, so `x > reverted` and the loop continues. The loop therefore runs exactly
`ceil(d / 2)` times.

That leaves one wrinkle: when `d` is odd, the loop overshoots by half a digit — the middle
digit ends up on the `reverted` side. But the middle digit of an odd-length palindrome is
unconstrained (it is its own mirror), so we simply drop it with `reverted // 10` and compare.
Hence the final test `x == reverted or x == reverted // 10`, which covers even and odd `d`
respectively without ever branching on `d`.

## What complexity does that remove?

Time drops from `d` iterations to `ceil(d / 2)` — a constant factor, not an asymptotic win,
and it would be overclaiming to sell it as one. The real wins are:

- **Space: `O(d)` → `O(1)`.** No string, no array; two integers.
- **Overflow: eliminated.** `reverted` is built from at most `ceil(d/2)` digits, so it never
  exceeds the magnitude of the original `x`. The 32-bit hazard is gone by construction, which
  is why this is the version to write even in a language where the full reversal would compile.
- **The follow-up is satisfied**, which is the actual grading criterion.

---

# 7. Optimal Approach

## Core Idea

Peel digits off the right end of `x` and glue them onto the right end of a new number
`reverted`, stopping as soon as `reverted` is no longer smaller than what remains of `x`. At
that point `x` is the top half and `reverted` is the reversed bottom half, so the number is a
palindrome exactly when those two halves agree — allowing for a leftover middle digit when the
digit count is odd.

Two guards run before the loop:

- `x < 0` → `False`. The minus sign has no mirror.
- `x % 10 == 0 and x != 0` → `False`. A trailing zero would need a matching leading zero.

## Why This Works

Write the digits of `x` as `a_1 a_2 ... a_d`. After `k` iterations of the loop:

- `x` equals the integer `a_1 ... a_{d-k}` (the top `d - k` digits),
- `reverted` equals the integer `a_d a_{d-1} ... a_{d-k+1}` (the bottom `k` digits, reversed).

`x` is a palindrome iff `a_i == a_{d+1-i}` for all `i`. Checking that for
`i = 1 .. floor(d/2)` is sufficient (the rest are the same equalities restated), and the
comparison of `x` against `reverted` at the stopping point performs exactly those checks
simultaneously as an integer comparison:

- **`d` even.** The loop stops at `k = d/2`. Then `x = a_1 ... a_{d/2}` and
  `reverted = a_d ... a_{d/2+1}`, both `d/2` digits. Equality of these two integers is
  equality of their digit sequences, i.e. `a_i == a_{d+1-i}` for `i = 1 .. d/2`. Exactly the
  palindrome condition.
- **`d` odd.** At `k = (d-1)/2` we still have `d - k = (d+1)/2 > k`, so `x > reverted` and the
  loop takes one more step, ending at `k = (d+1)/2`. Now `reverted` carries the middle digit
  `a_{(d+1)/2}` as its final digit, and `reverted // 10` strips it, leaving
  `a_d ... a_{(d+3)/2}` — the reversed bottom `(d-1)/2` digits — against `x = a_1 ... a_{(d-1)/2}`.
  Same condition, middle digit correctly ignored.

**Why the trailing-zero guard is a correctness requirement, not just an edge case.** The digit
counting argument above assumes `reverted` really has `k` digits. It does not if the low
digits are zeros, because `reverted` silently drops leading zeros. Take `x = 10` with the
guard removed: iteration 1 gives `reverted = 0`, `x = 1`; since `1 > 0` the loop takes an
extra step, giving `reverted = 1`, `x = 0`; the final test finds `x == reverted // 10`
(`0 == 0`) and returns **True**, which is wrong. The same misfire happens for `100`, `1000`
and `50`. The guard is what keeps the halves aligned.

## Invariant

**At the top of every loop iteration, for some `k >= 0`: `x` is the integer formed by the
leading `d - k` digits of the original input, `reverted` is the integer formed by the trailing
`k` digits in reverse order, and `d - k >= k` — that is, the split point has not yet passed
the midpoint.**

The loop condition `x > reverted` maintains the last clause: it can only be true while `x` has
at least as many digits as `reverted`, and the pre-loop guards guarantee that "number of
digits" and "magnitude" agree in both directions (no leading zeros on either side).

---

# 8. Step-by-Step Optimal Algorithm

1. If `x < 0`, return `False`. Do this **first**, before any `%` or `//`, because Python's
   floor-division and modulo on negatives (`-121 % 10 == 9`, `-121 // 10 == -13`) will not
   behave like the digit peeling you are imagining.
2. If `x % 10 == 0` and `x != 0`, return `False` — trailing zero with no matching leading zero.
   The `x != 0` exception exists because `0` itself *is* a palindrome.
3. Initialise `reverted = 0`.
4. While `x > reverted`:
   1. Append the last digit of `x` to `reverted`: `reverted = reverted * 10 + x % 10`.
   2. Remove that digit from `x`: `x //= 10`.
5. When the loop exits, return `True` if either:
   - `x == reverted` (the digit count was even and both halves match), or
   - `x == reverted // 10` (the digit count was odd; drop the middle digit from `reverted`).
6. Otherwise return `False`.

Note that `x` is being destroyed as we go. That is fine — we never need the original value
again, which is precisely what makes the `O(1)` space possible.

---

# 9. Optimal Python Solution

```python
class Solution:
    def isPalindrome(self, x: int) -> bool:
        # Negatives can never be palindromes because of the leading '-'.
        # Any number ending in 0 (except 0 itself) would need a leading 0.
        if x < 0 or (x % 10 == 0 and x != 0):
            return False

        reverted = 0
        while x > reverted:
            reverted = reverted * 10 + x % 10
            x //= 10

        # Even digit count: the two halves must match exactly.
        # Odd digit count: reverted carries the middle digit, so drop it.
        return x == reverted or x == reverted // 10
```

---

# 10. Optimal Complexity

## Time Complexity

**O(d) = O(log10 x)**, and concretely `ceil(d / 2)` iterations. Each iteration does one
multiply, one add, one modulo and one integer division — all `O(1)` on machine-word integers.
As derived in section 7, the loop runs while `d - k > k`, so it stops at `k = ceil(d/2)`;
for the 10-digit maximum `2147483647` that is 5 iterations. Because `d` is bounded by 10 under
the stated constraints, this is `O(1)` in practice, and saying so is more honest than
advertising a logarithm that never exceeds ten.

For contrast: the string version does `~3d` character operations plus two heap allocations;
this version does `~2d` arithmetic operations and zero allocations.

## Space Complexity

**O(1)** auxiliary — exactly two integer variables, `x` (mutated in place) and `reverted`. No
string, no list, no recursion, so no stack growth either. This is the whole reason the
solution exists.

---

# 11. Why Is This Optimal?

**Time: optimal up to a constant factor, with a real lower-bound argument.** Any correct
algorithm must inspect every digit. If it never looked at digit `i`, an adversary could change
that digit — turning `12321` into `12421`, say — and flip the answer without the algorithm
noticing. So `Omega(d)` digit inspections are necessary, and this algorithm performs
`ceil(d/2)` iterations touching two digit positions' worth of information each, i.e. `Theta(d)`.
No algorithm can be asymptotically faster.

**Space: optimal outright.** `O(1)` is the floor; you cannot use less than a constant amount
of scratch space, and this uses two integers.

The honest caveat: "optimal" here is a statement about constants and memory, not about
asymptotics that anyone will ever measure. With `d <= 10` both solutions run in nanoseconds.
This problem is graded on whether you *derive* the half-reversal and handle its two guards,
not on the runtime you achieve.

---

# 12. Correctness Reasoning

**Negatives.** `x < 0` returns `False` immediately, before any digit arithmetic. This is
correct because the decimal representation of a negative integer begins with `-` and no
decimal representation ends with `-`, so the first and last characters can never match.

**Zero and trailing zeros.** `x == 0` passes both guards (`0 % 10 == 0` but `x != 0` fails, so
the second guard does not fire), enters the loop with `0 > 0` false, and returns
`0 == 0` → `True`. Correct. For `x != 0` with `x % 10 == 0`, the last digit is `0` while the
first digit is nonzero (numbers are written without leading zeros), so first != last and
`False` is correct.

**The loop terminates.** Each iteration replaces `x` with `x // 10`, strictly decreasing for
`x >= 1`, while `reverted` is non-decreasing and becomes strictly positive after the first
iteration (the first digit appended is nonzero, because the trailing-zero guard already
excluded a zero last digit). Two monotone sequences moving in opposite directions must cross,
so `x > reverted` fails within `d` steps.

**The final comparison decides correctly.** Proved digit-by-digit in section 7: at the stopping
point, `x` holds the leading `d - k` digits and `reverted` the reversed trailing `k` digits with
`k = ceil(d/2)`. For even `d` the two are exact mirror halves; for odd `d`, `reverted // 10`
removes the unconstrained middle digit and the remainder are exact mirror halves. Integer
equality of two equal-length, leading-zero-free digit strings is digit-wise equality, which is
the definition of a palindrome.

**No false positives from the `or`.** One might worry that the `x == reverted // 10` branch
could accept a non-palindrome with even `d`. It cannot: for even `d` the loop stops at
`k = d/2` with both sides having `d/2` digits, so `reverted // 10` has `d/2 - 1` digits and
cannot equal the `d/2`-digit `x` — unless both are zero, which the trailing-zero guard already
excluded except for `x == 0`, where the first branch already returned `True`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Negative number | `x = -121` | Peeling digits with `%` / `//`: Python gives `-121 % 10 == 9` and `-121 // 10 == -13`, so the "reversal" is nonsense | `x < 0` returns `False` before any arithmetic runs |
| Most negative int | `x = -2147483648` | Taking `abs(x)` first, which overflows in a 32-bit language at exactly this value | Never calls `abs`; the sign check short-circuits |
| Zero | `x = 0` | A blanket "ends in 0 → not a palindrome" rule wrongly rejects it | Guard is `x % 10 == 0 **and** x != 0`, so `0` falls through and returns `True` |
| Trailing zero | `x = 10`, `x = 100`, `x = 50` | Without the guard, `reverted` loses the leading zero, the loop overshoots, and `10`, `100`, `1000`, `50` all return **True** | The trailing-zero guard rejects them up front |
| Single digit | `x = 7` | Loop bounds that assume at least two digits | `7 > 0` runs once → `reverted = 7`, `x = 0`; `0 == 7 // 10 == 0` → `True` |
| Odd digit count | `x = 12321` | Comparing `x == reverted` only, which fails because `reverted` holds the middle digit | The `or x == reverted // 10` branch strips the middle digit |
| Zeros in the middle | `x = 1000000001` | Assuming interior zeros behave like trailing zeros and bailing out early | Only the *last* digit is guarded; interior zeros ride through the loop normally |
| Upper bound of the range | `x = 2147483647` | Full reversal builds `7463847412 > 2^31 - 1` and overflows in Java/C++ | `reverted` never exceeds the magnitude of the input, because only half the digits are consumed |

---

# 14. Dry Run the Optimal Solution

`x = 12321` (odd digit count, `d = 5`).
Guards: `x >= 0`, and `12321 % 10 == 1 != 0`, so we enter the loop.

| iteration | `x` before | `reverted` before | `x > reverted`? | `x % 10` | `reverted` after | `x` after |
| --------- | ---------: | ----------------: | --------------- | -------: | ---------------: | --------: |
| 1 | 12321 | 0 | yes | 1 | 1 | 1232 |
| 2 | 1232 | 1 | yes | 2 | 12 | 123 |
| 3 | 123 | 12 | yes | 3 | 123 | 12 |
| — | 12 | 123 | **no** → exit | — | 123 | 12 |

Final test: `x == reverted` is `12 == 123` → false. `x == reverted // 10` is `12 == 12` →
**true**. Return `True`. Note the loop ran 3 times = `ceil(5/2)`.

Now the even case, `x = 1221` (`d = 4`):

| iteration | `x` before | `reverted` before | `x > reverted`? | `reverted` after | `x` after |
| --------- | ---------: | ----------------: | --------------- | ---------------: | --------: |
| 1 | 1221 | 0 | yes | 1 | 122 |
| 2 | 122 | 1 | yes | 12 | 12 |
| — | 12 | 12 | **no** → exit | 12 | 12 |

`x == reverted` → `12 == 12` → `True`. Loop ran 2 times = `4/2`.

And a rejection, `x = 123`:

| iteration | `x` before | `reverted` before | `x > reverted`? | `reverted` after | `x` after |
| --------- | ---------: | ----------------: | --------------- | ---------------: | --------: |
| 1 | 123 | 0 | yes | 3 | 12 |
| 2 | 12 | 3 | yes | 32 | 1 |
| — | 1 | 32 | **no** → exit | 32 | 1 |

`1 == 32`? No. `1 == 32 // 10 == 3`? No. Return `False`. Correct.

---

# 15. How I Would Explain This While Coding

> "Two things are true before I write any loop. Negatives are never palindromes because of the
> sign, so that's an early `False`. And anything ending in zero — except zero itself — is out,
> because the reverse would have a leading zero. I'll write both as one guard.
>
> Then the core idea: I don't want to build a string, and I don't want to reverse the whole
> number either, because the reversal of a 10-digit input can exceed the 32-bit range. I only
> need half. So I'll peel digits off the bottom of `x` and push them onto `reverted`, and the
> stopping rule writes itself — `x` is losing a digit each step and `reverted` is gaining one,
> so the first time `reverted` catches up to `x`, I'm at the midpoint. That's `while x > reverted`.
>
> When I fall out, if the digit count was even the two halves are sitting right there and I
> just compare them. If it was odd, the loop went half a step too far and the middle digit is
> stuck on the end of `reverted` — but the middle digit of a palindrome is unconstrained, so I
> throw it away with `reverted // 10` and compare that instead. Returning
> `x == reverted or x == reverted // 10` covers both without me having to count digits.
>
> Cost: about `d/2` iterations of four arithmetic ops, two integer variables, no allocation."

---

# 16. How I Should Code It in an Interview

1. **Write the sign guard first, on its own conceptual line.** Everything after it assumes
   `x >= 0`.
2. **Write the trailing-zero guard second, with the `x != 0` exception attached.** Say out
   loud why the exception exists, otherwise it looks like superstition.
3. `reverted = 0` before the loop. Name it something meaningful — `reverted`, `reversed_half`
   — not `r` or `rev`, so your narration stays comprehensible.
4. Loop `while x > reverted:` with the two-line body. Write the append **before** the divide;
   see the trap below.
5. Return the two-branch comparison.

Order-of-operations traps that actually bite here:

> **`reverted = reverted * 10 + x % 10` must come before `x //= 10`.** If you divide first,
> you have already thrown away the digit you were about to read, and the loop silently drops
> a digit — `121` becomes `12` reversed to `21`, and the answer is wrong.

> **The `x < 0` check must come before any `%` or `//`.** In Python, `%` and `//` floor towards
> negative infinity rather than truncating towards zero, so `-121 // 10` is `-13`, not `-12`,
> and `-121 % 10` is `9`, not `-1`. Any mental model you carry over from C or Java is wrong
> here. Guard, don't reason about it.

> **Do not "simplify" the trailing-zero guard to `x % 10 == 0`.** That returns `False` for
> `x = 0`, which is a palindrome. Every LeetCode submission that fails this problem on a
> single hidden test fails on `0` or on `10`.

> **Do not compute `d` with `len(str(x))` to decide odd/even.** That reintroduces the string
> conversion the follow-up banned, in the one place nobody notices they did it.

One more, about *ordering the whole answer*: state the string one-liner, get agreement that it
is correct, then say "but the follow-up bans it" and derive the arithmetic version. Writing
only the half-reversal, with no baseline, makes it look memorised — and this is a problem where
looking memorised is the main way to lose points, because the algorithm is three lines.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
x = 121
Expected: True
The happy path. Catches the "append before divide" ordering bug — with the divide first this
returns False.
```

```text
x = -121
Expected: False
The sign case. Catches a missing negative guard; without it Python's floor-division semantics
produce a meaningless reversal rather than an obvious crash, so this fails silently.
```

```text
x = 10
Expected: False
The trailing-zero trap. Without the `x % 10 == 0 and x != 0` guard this returns True, because
`reverted` drops the leading zero and the loop overshoots the midpoint. Same failure for
100, 1000 and 50.
```

```text
x = 0
Expected: True
The exception to the trailing-zero rule. Catches a guard written as a bare `x % 10 == 0`.
```

```text
x = 12321
Expected: True
Odd digit count. Catches returning `x == reverted` alone, which is `12 == 123` here and
would wrongly say False.
```

```text
x = 2147483647
Expected: False
Upper constraint boundary. In a 32-bit language this is the input that overflows the
full-reversal approach (7463847412 > 2^31 - 1); it also confirms the half-reversal never
builds a value larger than the input.
```

---

# 18. Common Interview Mistakes

- **Answering with `str(x) == str(x)[::-1]` and stopping.** Correct, but it skips the question
  being asked. Give it as the baseline, then move on unprompted.
- **Forgetting the negative check**, or worse, "fixing" it with `x = abs(x)`. Taking the
  absolute value makes `-121` return `True`, and in a 32-bit language `abs(-2147483648)`
  overflows because `+2147483648` is not representable.
- **Forgetting the trailing-zero check**, then being unable to explain why `10` returns `True`.
  If you can only remember one guard, remember this one — the negative case is obvious enough
  that you will catch it by testing, but this one looks like it should not matter.
- **Writing the trailing-zero guard without the `x != 0` exception**, breaking `x = 0`.
- **Reversing the whole number and comparing** without mentioning overflow. In Python it
  passes, so you will not be caught by the judge — but an interviewer asking this problem is
  usually asking *because* of the overflow discussion, and saying "in Python this is fine, but
  in Java I'd need a `long` or I'd reverse only half" is the answer they are listening for.
- **Comparing `x == reverted` only, or `x == reverted // 10` only.** The first fails every
  odd-length palindrome, the second fails every even-length one. You need both.
- **Dividing before appending** inside the loop, which drops the digit you were reading.
- **Counting digits with `len(str(x))` to branch on odd/even.** It works, but it smuggles the
  banned string conversion back in and it is more code than the `or` branch.
- **Claiming this is `O(1)` without saying why.** It *is* effectively constant, but the reason
  is "the input is bounded to 10 digits", not "reversing a number is free". Say the reason.

---

# 19. Pattern Recognition

## Main Pattern

**Digit manipulation with `% 10` / `// 10`, reversing only half the number and letting the
loop condition find the midpoint.**

## What clues should make me think of it?

- The input is a **single integer** and the question is about its **decimal digits**. Whenever
  the digits themselves — not the value — are the subject, `% 10` and `// 10` are the tools.
- A follow-up that says **"without converting to a string"**. That phrase is a standing
  instruction to replace an array/string traversal with an arithmetic accumulator.
- A stated **32-bit range** in a problem whose obvious solution constructs a number of the
  same digit length. That combination is an overflow hint every time (see *Reverse Integer*,
  LeetCode 7, where handling the overflow *is* the entire problem).
- **A symmetry property.** Whenever the predicate is symmetric — palindrome, mirror tree,
  two-pointer meet-in-the-middle — the second half of the checks duplicates the first, and
  stopping halfway is available.

## When should I NOT use this pattern?

- **When the base is not 10 and not fixed**, or when leading-zero conventions differ; the
  trailing-zero guard is specific to how we write decimal numbers.
- **When you need the digits more than once**, or need random access to digit `i` — then just
  build the list of digits and index it. Being clever costs more than the array.
- **When the number is arbitrarily large** (a `BigInteger`, a string of 10^5 digits). Then the
  input is genuinely a string and two pointers from both ends is the right algorithm; the
  arithmetic version would do `O(d)`-cost divisions and become quadratic.
- **When the string form is allowed and readability matters** — in production code,
  `str(x) == str(x)[::-1]` is the better line of code. This whole exercise is an interview
  constraint, not an engineering recommendation.

## Related pattern

**Two pointers from both ends** is the same idea applied to a sequence you *can* index:
*Valid Palindrome* (LC 125) walks `left` and `right` towards each other and stops when they
meet — the string analogue of `while x > reverted`. The other close relative is **Reverse
Integer** (LC 7), which uses the identical `reverted = reverted * 10 + x % 10` accumulator but
must reverse the whole number, and therefore has to detect the 32-bit overflow explicitly
before each multiply. Recognising that these three problems share one accumulator is worth more
than memorising any of them.

---

# 20. Interview Follow-Ups

**"Now do it without converting to a string."**
This is the built-in follow-up and it is the solution in section 9. Expect it, and volunteer it.

**"What if the integer were 64-bit, or arbitrary precision?"**
The half-reversal is unchanged and still correct — nothing in it depends on the width. That is
the selling point: the full-reversal version has to be re-audited for every new width, while
the half-reversal never builds anything larger than the input. In Python, where ints are
unbounded, the full reversal also works, but for a 200-digit number the divisions stop being
`O(1)` and a two-pointer scan over the digit string becomes the better choice.

**"Check palindromicity in base `b` instead of base 10."**
Replace every `10` with `b`. The structure survives intact: `reverted = reverted * b + x % b`,
`x //= b`, and the trailing-"zero" guard becomes `x % b == 0 and x != 0`. Worth noting that a
number can be a palindrome in one base and not another — `9` is `1001` in base 2 (palindrome)
and `9` in base 10 (also palindrome), but `10` is `1010` in base 2 (not) — so the answer is
genuinely base-dependent.

**"Is `x` a palindrome in both base 10 and base 2?"**
Run the routine twice with different bases and `and` the results. This is LeetCode 1330-style
"strobogrammatic / dual-base" material; the point is that the digit-peeling loop is a reusable
building block.

**"Find the next palindrome greater than `x`."**
Different problem, and much harder — you mirror the top half onto the bottom, and if the result
is `<= x` you increment the middle (propagating a carry through the top half) and mirror again,
with a special case when the number is all nines and the digit count grows (`999` → `1001`).
Worth being able to sketch; not worth coding under time pressure.

**"How would you test this?"**
Name the six tests in section 17 and add one property-based test: for a random `d`, build a
digit string, form both `half + reverse(half)` and `half + reverse(half[:-1])`, and assert the
function returns `True` on both. That covers even and odd lengths across the whole range
without hand-picking values.

---

# 21. Alternative Optimal Approach

**Full arithmetic reversal, then compare against the original.**

```python
class SolutionFullReverse:
    def isPalindrome(self, x: int) -> bool:
        if x < 0:
            return False

        original = x
        reverted = 0
        while x > 0:
            reverted = reverted * 10 + x % 10
            x //= 10

        return reverted == original
```

- Time: **O(d)** — `d` iterations rather than `d/2`, so twice the work of the optimal.
- Space: **O(1)** — same as optimal, two integers.
- It needs no trailing-zero guard, because it compares full magnitudes: `10` reverses to `1`,
  and `1 != 10`, so it is correctly rejected. That makes it slightly easier to get right.

Why it is still the worse answer: `reverted` reaches the full magnitude of `x`, so in any
fixed-width language it overflows for inputs near the top of the range — `2147483647` reverses
to `7463847412`, which does not fit in a signed 32-bit int. Python hides that, which is exactly
why an interviewer will ask about it. Know this version, present it as the intermediate step
(as section 6 does), and then explain that halving the loop removes the overflow rather than
merely papering over it.

The string version from section 5 is the third option and remains the right answer in
production code — it is obviously correct and impossible to get subtly wrong.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Digit peeling with `% 10` / `// 10`; reverse only half the number
**Brute Force:** `str(x) == str(x)[::-1]`
**Brute Time:** O(d) time but O(d) space, and banned by the follow-up
**Bottleneck:** Materialising the digit string; and reversing *all* `d` digits duplicates
every comparison and pushes `reverted` past the 32-bit range
**Key Insight:** A palindrome is symmetric, so half the digits suffice — and `x` shrinks by a
factor of 10 while `reverted` grows by one, so `while x > reverted` finds the midpoint by itself
**Optimal Algorithm:** Reject `x < 0` and `x % 10 == 0 and x != 0`; loop
`reverted = reverted * 10 + x % 10; x //= 10` while `x > reverted`; return
`x == reverted or x == reverted // 10`
**Optimal Time:** O(d) = O(log10 x), exactly `ceil(d/2)` iterations, `d <= 10` here
**Optimal Space:** O(1) — two integers, no allocation
**Invariant:** `x` = leading `d-k` digits, `reverted` = trailing `k` digits reversed, with
`d - k >= k`
**Main Edge Case:** `x = 10` (and `0`) — trailing zeros; without the guard `10`, `100`, `1000`
and `50` all wrongly return `True`
**Main Coding Trap:** Append the digit to `reverted` **before** `x //= 10`, and put the
`x < 0` check **before** any `%` or `//` (Python floors negatives: `-121 // 10 == -13`)

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`/`.java`
/`.cpp` files, no notebooks. Searching by title, by LeetCode slug (`palindrome-number`), by
normalised filename and by folder name turned up nothing.

If an implementation shows up here later, three checks settle whether it is correct: (a) does
it reject negatives *before* doing any `%` or `//`, (b) does it reject trailing zeros with the
`x != 0` exception intact, and (c) if it reverses the whole number rather than half, does the
accompanying note acknowledge that the approach overflows for `2147483647` in any 32-bit
language — because in Python that bug is invisible and will be carried into the next interview.
