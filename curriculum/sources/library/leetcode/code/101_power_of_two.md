# Power of Two

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/power-of-two
**Topics:** Math, Bit Manipulation, Recursion
**Main Pattern:** Bit Manipulation — clear the lowest set bit (`n & (n - 1)`)
**CSV Position:** 101
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We get one integer `n` and must answer a yes/no question: is there an integer `x` with
`n == 2**x`?

The details that actually change the code:

- **`n` is not promised to be positive.** The range is `-2**31 <= n <= 2**31 - 1`, so zero and
  the entire negative half are legal inputs. Every power of two is strictly positive
  (`2**x > 0` for every integer `x`), so all of those inputs must return `False`. This one
  sentence is where most wrong submissions die.
- **`x` is effectively forced to be non-negative.** If `x < 0` then `2**x` is a fraction
  strictly between 0 and 1, and `n` is an integer, so it can never match. So the true candidate
  set is `{1, 2, 4, 8, ..., 2**30}` — thirty-one values, because `2**31 = 2147483648` is
  already larger than the maximum allowed `n` of `2147483647`.
- **`1` counts.** `2**0 == 1`, and Example 1 confirms it. A solution that special-cases `n == 1`
  as false is wrong.
- The answer is a boolean, not the exponent. We never need to produce `x`.

What makes it interesting is not the algorithm — 31 candidates is nothing — it is the
**follow-up**: *solve it without loops or recursive calls.* That turns a trivial divide-by-two
loop into a question about what a power of two looks like in binary, which is the real content
of the problem.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and immediately flag the sign issue, because that is the part the interviewer is
   watching for on an "easy" problem.
2. Say out loud that `1` is included, since `2**0 == 1`.
3. Give one positive and one trap example by hand.
4. Name the divide-by-two loop and its cost, then say you expect there is an O(1) bit test and
   that you want to derive it rather than recall it.

Something you could actually say:

> "So I get one integer and I return true exactly when it's `2**x` for some integer `x`. The
> first thing I notice is that the constraints let `n` be zero or negative, and no power of two
> is ever zero or negative, so those are all immediate falses — I want that guard to be the very
> first thing in the function. Also `1` is a power of two, `2**0`, so I mustn't exclude it.
> Quick check: 16 is `2**4` so true, 3 is true of nothing so false, 0 is false, -16 is false.
> The obvious approach is to keep dividing by 2 while the number is even and see whether I land
> on 1 — that's at most 31 iterations. But the follow-up asks for no loops, so let me look at
> what these numbers look like in binary, because 'power of two' is really a statement about
> bits."

---

# 3. Clarifying Questions

Genuinely open here:

- Should `n <= 0` return `False`, or is the input guaranteed positive? (The constraints say it
  is not guaranteed, so I will handle it — but I want the interviewer to hear me ask.)
- Is `1` a power of two for your purposes? (Yes — `2**0`.)
- Am I working with a fixed-width 32-bit signed integer, or an arbitrary-precision integer?
  This is not pedantry: `n & (n - 1) == 0` behaves *differently* on `-2**31` in C++/Java than
  it does in Python, and I want to say which language's semantics I am relying on.
- Do you want the follow-up version (no loops, no recursion) from the start, or the readable
  loop first?

Do **not** ask "can `n` be a float" or "is `x` allowed to be negative" — the statement fixes
both.

**Which constraints decide the algorithm:** the range `-2**31 .. 2**31 - 1` is so small that
*every* approach is fast — a 31-iteration loop, a 31-entry lookup set, even a string of `if`s.
So performance is not the discriminator here; the **follow-up** ("no loops or recursion") is,
and it pushes you to a constant-time bit identity. The other half of the range, the negative
half plus zero, is what makes the sign guard mandatory rather than decorative. And the fact
that `2**31` does not fit means the largest reachable power of two is `2**30 = 1073741824` —
useful for the divisor trick in section 21.

---

# 4. What Should I Notice?

### "`n == 2**x`" is a statement about the binary representation, not about arithmetic

Base-2 exponentiation and base-2 *notation* are the same thing. `2**x` written in binary is a
`1` followed by exactly `x` zeros. So the question "is `n` a power of two?" is literally the
question **"does `n` have exactly one set bit?"** Once you say that sentence, you are no longer
looking for an arithmetic trick; you are looking for a cheap way to count-or-test set bits.

### The input range includes 0 and negative numbers

`0` in binary is all zeros — *zero* set bits, not one — so it must be excluded. Negative
numbers are stored in two's complement, where the sign bit is set, so a negative number always
has at least one high bit that has nothing to do with being a power of two. Both cases have to
be filtered *before* any bit identity is applied. This is the whole reason the guard exists.

### The follow-up bans loops and recursion

That rules out: dividing by 2 repeatedly, `bin(n).count("1")` (a loop underneath), multiplying
up from 1, and building a set of powers. What survives is a **fixed algebraic identity on
bits** — a small constant number of machine operations. If a problem says "no loops" about a
number, it is almost always asking for a bit trick or a closed-form arithmetic identity.

### The candidate set has only 31 members

Worth *saying* even though it is not the intended answer: with only 31 legal answers you could
hard-code `n in {1, 2, 4, ..., 1073741824}` and be O(1) with no loop at run time. Mentioning
this shows you read the constraints. It is a legitimate answer to the follow-up, just an
inelegant one — and it silently breaks the moment the interviewer widens the range to 64 bits.

### "Powers of two" and "divisibility" are connected

Every divisor of `2**30` is itself a power of two. That gives a second loop-free solution,
`(1 << 30) % n == 0`, which is worth knowing because the *same* idea is the standard answer to
the "power of three" follow-up, where no bit trick exists.

---

# 5. Brute-Force Approach

## Intuition

If `n` is `2**x`, then dividing it by 2 exactly `x` times lands on 1, and every one of those
divisions is exact. So: while `n` is even, halve it. If what remains is `1`, the number was a
power of two; if what remains is any other odd number, it had an odd factor and was not.

Guard `n <= 0` first, otherwise the loop misbehaves: `n = 0` is even forever (`0 % 2 == 0` and
`0 // 2 == 0`), so the loop never terminates.

## Algorithm

1. If `n <= 0`, return `False` — no power of two is zero or negative.
2. While `n % 2 == 0`, replace `n` with `n // 2`.
3. Return whether the leftover value equals `1`.

## Python Code

```python
class Solution:
    def isPowerOfTwo(self, n: int) -> bool:
        if n <= 0:
            return False

        while n % 2 == 0:
            n //= 2

        return n == 1
```

## Time Complexity

Each iteration halves `n`, and the loop stops as soon as `n` is odd. Starting from `n`, the
value after `k` iterations is `n / 2**k`, so the loop can run at most `log2(n)` times before
the value drops to 1. That is **O(log n)** — and with `n` capped at `2**31 - 1`, at most 31
iterations. Each iteration is one modulo and one floor-division, both O(1) on machine-word
integers.

## Space Complexity

**O(1)**. We reassign the parameter in place and allocate nothing that grows with the input.
There is no recursion, so no stack frames either.

## Why This Approach Is Too Slow / Not Ideal

It is **not too slow** — 31 iterations is free, and I should say that plainly rather than
pretend otherwise. Overclaiming here ("O(log n) is too slow!") would be dishonest and an
interviewer will notice.

The concrete objections are different:

- **It violates the stated follow-up.** The problem explicitly asks for a solution with no
  loops and no recursive calls. A `while` loop is exactly what is being ruled out.
- **The repeated work is real even if it is cheap.** We are peeling off one bit per iteration
  and asking the same question 31 times — "is the current lowest bit a zero?" — when the thing
  we actually want to know is a single global property of the bit pattern: *how many ones are
  there?* We are inspecting bits one at a time when the CPU can inspect all 32 in one
  instruction.
- **It has a real failure mode.** Drop the `n <= 0` guard and `n = 0` loops forever, because
  `0` stays `0` and stays even. That is an infinite loop shipped to production, not a slow
  answer.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The loop asks the same question once per bit: *is the current least-significant bit zero?* If
yes, shift right (that is what `n //= 2` is) and ask again. Over 31 iterations we perform 31
independent single-bit tests and 31 shifts, and at the end we throw all of that detail away and
keep one boolean.

Stated in bit terms, the loop is computing "the number of trailing zeros" and then checking
that what remains above them is exactly `1`. That is a lot of machinery to answer a
one-bit question.

## What information do I wish I had?

> "I wish I could test the **entire bit pattern at once** and learn, in a single operation,
> whether it contains exactly one set bit."

That is the right wish because it is the exact reformulation from section 4: `n` is a power of
two **iff** `popcount(n) == 1` and `n > 0`. If I can decide "exactly one set bit" in constant
time, I am done, and I have obeyed the no-loop follow-up.

A weaker wish — "I wish I could count the set bits" — leads to `bin(n).count("1") == 1`, which
is correct but loops internally, so it answers the problem and fails the follow-up. The *strong*
wish is what forces the bit identity.

## What data structure or technique provides that?

No data structure — an **arithmetic identity on the bit pattern**, which is the bit-manipulation
equivalent of a closed form. The one we need is:

> For any `n > 0`, `n & (n - 1)` equals `n` with its **lowest set bit cleared**.

Here is why, and this derivation is the thing to be able to reproduce at a whiteboard. Write
`n` in binary. Because `n > 0` it has at least one set bit; look at the *lowest* one. The
pattern must look like

```
n     =  B 1 0 0 ... 0        (some prefix B, then the lowest set bit, then k zeros)
```

Now subtract 1. Borrowing propagates through the trailing zeros and stops at the first `1`:

```
n - 1 =  B 0 1 1 ... 1        (same prefix B, lowest set bit flipped off, k zeros flipped on)
```

The prefix `B` is untouched, because the borrow was absorbed by the lowest set bit. AND the two
together, column by column:

```
n     =  B 1 0 0 ... 0
n - 1 =  B 0 1 1 ... 1
------------------------- AND
          B 0 0 0 ... 0
```

- Every position inside `B`: `b & b == b`, so the prefix survives intact.
- The lowest-set-bit position: `1 & 0 == 0`, so it is cleared.
- All `k` trailing positions: `0 & 1 == 0`, so they stay zero.

So `n & (n - 1) == B` shifted into place — precisely `n` minus its lowest set bit, one set bit
fewer than `n` had.

Now apply it. `n & (n - 1) == 0` means "after removing the lowest set bit, nothing is left",
i.e. the prefix `B` was empty, i.e. **`n` had exactly one set bit**. Combined with `n > 0`,
that is exactly the definition of a power of two.

Two sanity checks against the derivation:

- `16 = 10000`, `15 = 01111`, AND `= 00000` → power of two. ✔
- `12 = 01100`, `11 = 01011`, AND `= 01000 = 8` → the prefix `1` survived, so not a power of
  two. ✔

## What complexity does that remove?

It removes the loop entirely. Thirty-one iterations of test-and-shift collapse into three
machine operations: one subtraction, one bitwise AND, one comparison (plus the sign test).
**O(log n) → O(1)**, with space unchanged at O(1), and — the part the problem actually cares
about — the solution now contains no loop and no recursion, which is what the follow-up asked
for.

Worth noting what is *not* being traded away: unlike the classic hash-map speedups, this costs
no extra memory at all. It is a strict improvement, not a trade.

---

# 7. Optimal Approach

## Core Idea

Filter out `n <= 0` first, then test whether clearing the lowest set bit leaves nothing:

```
n > 0 and n & (n - 1) == 0
```

The first conjunct encodes "powers of two are positive"; the second encodes "powers of two have
exactly one set bit".

## Why This Works

The identity derived in section 6 — `n & (n - 1)` clears exactly the lowest set bit of any
positive `n` — makes the second test equivalent to `popcount(n) == 1`. And for integers,

> `n` is a power of two ⟺ `n > 0` **and** `n` has exactly one bit set.

Forward: if `n == 2**x` with `x >= 0`, its binary form is a single `1` at position `x`, so it is
positive with popcount 1. Backward: if `n > 0` has exactly one set bit, at position `x`, then by
the definition of positional binary notation `n == 2**x`.

The `n > 0` guard is doing real work, not defensive padding:

- **`n == 0`.** `0 - 1 == -1`, which in two's complement is all ones, and `0 & -1 == 0`. So the
  bit test alone would happily report that **zero is a power of two**. It is not. Only the
  guard stops this. (I verified this: `0 & (0 - 1)` really is `0`.)
- **`n < 0`, in a fixed-width language.** In 32-bit two's complement, `-2**31` is
  `1000...0` — a single set bit! So `n & (n - 1) == 0` evaluates to true for `n = -2147483648`
  in C++ or Java, and the function wrongly returns true. This is *the* classic bug in this
  problem.
- **`n < 0`, in Python.** Python integers are arbitrary precision and behave as if negative
  values have an infinite run of leading `1` bits. So `-2**31` is `...111` followed by 31 zeros,
  and `-2**31 - 1` is `...111 0 111...1`; the AND keeps all those infinitely many high ones, so
  the result is `-2**32`, which is not `0`. Concretely,
  `-2147483648 & -2147483649 == -4294967296`. Python therefore never produces a false positive
  on a negative input — but relying on that is relying on a language accident. Write the guard
  anyway: it is correct in every language, it documents intent, and it is one token.

## Invariant

No special invariant is necessary beyond the algorithm state.

---

# 8. Step-by-Step Optimal Algorithm

1. If `n <= 0`, return `False`. Zero has no set bits; negatives are never powers of two. This
   must come first — the bit identity is only valid for positive `n`.
2. Compute `n - 1`. On a positive `n` this flips the lowest set bit off and turns every zero
   below it into a one, leaving the bits above it unchanged.
3. Compute `n & (n - 1)`. By step 2, this is `n` with its lowest set bit removed.
4. Return `True` if that result is `0` (nothing was left above the lowest set bit, so there was
   exactly one set bit) and `False` otherwise.

In Python, steps 1–4 fold into a single short-circuiting boolean expression, which is why the
final function is one line. Write it as a `return` of a compound condition, not as four
statements — but be able to *narrate* the four steps.

---

# 9. Optimal Python Solution

```python
class Solution:
    def isPowerOfTwo(self, n: int) -> bool:
        # Powers of two are exactly the positive integers with a single set bit.
        # Subtracting 1 flips that lowest set bit to 0 and turns every zero below
        # it into a 1, so the AND clears the lowest set bit and keeps everything
        # above it. Nothing left means there was nothing above it.
        return n > 0 and n & (n - 1) == 0
```

---

# 10. Optimal Complexity

## Time Complexity

**O(1).** The function performs a fixed sequence of operations regardless of the input: one
comparison against zero, one subtraction, one bitwise AND, one comparison against zero. Four
operations, no branching that depends on the magnitude of `n`, no loop, no recursion. The count
does not grow with `n`, so the bound is constant.

The precise caveat worth stating: Python integers are arbitrary precision, so `n - 1` and
`n & (n - 1)` on a `k`-bit integer cost O(k / w) word operations for machine word size `w` —
that is O(log n) in the truly general case. Under this problem's constraint `|n| <= 2**31`,
`k <= 32`, so it is one or two machine words and genuinely constant. In C++ or Java, with a
fixed 32-bit `int`, it is unambiguously three instructions.

## Space Complexity

**O(1).** No allocation at all — the expression is evaluated in registers. Compare with the
brute force, which is also O(1) space, so the win here is purely in time and in satisfying the
no-loop follow-up.

---

# 11. Why Is This Optimal?

Yes, with a defensible argument, though the argument is almost trivially short.

Any correct algorithm must at minimum **look at `n`**: if it ignored `n` entirely it could not
distinguish `16` from `3`. Reading a fixed-width integer is Ω(1), and this algorithm is O(1),
so it is optimal up to constant factors. There is no room below constant time.

The more useful comparison is on the *constant*. Three arithmetic operations beats:

- the divide-by-two loop's up-to-31 iterations,
- `bin(n).count("1") == 1`, which allocates a string of up to 32 characters and scans it,
- any logarithm-based test, which is slower *and* fragile. `math.log(n, 2).is_integer()` is
  already wrong inside this problem's own range: `math.log(2**29, 2)` evaluates to
  `29.000000000000004`, so `2**29 = 536870912` is reported as **not** a power of two.
  `math.log2` is implemented more carefully and does hold across the full 32-bit range, but it
  breaks as soon as the range widens — `math.log2(2**49 - 1)` and `math.log2(2**49 + 1)` both
  return exactly `49.0`, so two non-powers are reported as powers. Floating point has 53 bits of
  mantissa; an exact integer predicate should not be routed through it.

The `n & (n - 1)` form and the `n & -n == n` form (section 21) are equivalent in cost; there is
nothing meaningfully faster.

---

# 12. Correctness Reasoning

**Claim.** `isPowerOfTwo(n)` returns `True` if and only if there exists an integer `x` with
`n == 2**x`.

**The candidate set.** If `x < 0` then `0 < 2**x < 1`, which no integer equals, so any witness
`x` must satisfy `x >= 0`. Therefore `n == 2**x` implies `n >= 1`, in particular `n > 0`.

**(⇐) Every power of two returns `True`.** Let `n == 2**x` with `x >= 0`. Then `n > 0`, so the
guard passes. In binary `n` is a `1` at position `x` and zeros everywhere else. Then
`n - 1 == 2**x - 1`, which is `x` consecutive ones at positions `0 .. x-1` and zero at position
`x` and above. The two patterns have no position where both are `1`, so the AND is `0` and the
function returns `True`.

**(⇒) Nothing else returns `True`.** Suppose the function returns `True`. Then `n > 0`, so `n`
has at least one set bit; let position `p` be the lowest. By the borrow argument in section 6,
`n & (n - 1)` equals `n` with bit `p` cleared and all other bits unchanged. The function
returned `True`, so that value is `0`, meaning `n` had **no** set bits other than `p`.
A positive integer whose only set bit is at position `p` is exactly `2**p`, so `n == 2**p` with
`p >= 0`. ∎

**Termination.** The function contains no loop and no recursive call; it evaluates a single
expression and returns. Termination is immediate — which is precisely the property the brute
force lacks when its `n <= 0` guard is removed.

**The two rejected inputs, checked explicitly.** `n == 0` is rejected by the guard, which is
necessary because the bit test alone accepts it (`0 & -1 == 0`). Every `n < 0` is rejected by
the guard, which is necessary in fixed-width languages because `-2**31` passes the bit test
there.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Zero | `n = 0` | `0 & -1 == 0`, so the bit test alone returns `True`; a divide-loop without a guard spins forever since `0` is always even | The `n > 0` conjunct short-circuits and returns `False` before the AND is evaluated |
| Negative, non-power magnitude | `n = -3` | Assuming the input is positive and skipping the sign check | `n > 0` fails immediately |
| `-2**31` (the sign-bit trap) | `n = -2147483648` | In 32-bit two's complement this is `1000...0`, a single set bit, so `n & (n-1) == 0` is **true** in C++/Java and the answer is wrong | The guard rejects it. In Python the AND also happens to give `-4294967296 != 0`, but the guard is what makes it portable |
| `n = 1` (`2**0`) | `n = 1` | Special-casing "must be even" or starting the exponent at 1, excluding `1` | `1 > 0` and `1 & 0 == 0` → `True` |
| Largest in-range power | `n = 1073741824` (`2**30`) | A hard-coded table that stops at `2**30` exclusive, or an accumulate-up loop that overflows past `INT_MAX` in C++ | Single set bit at position 30 → `True`, with no accumulation anywhere |
| `INT_MAX` | `n = 2147483647` | Believing "large and odd-looking" means power of two; it is `2**31 - 1`, all 31 bits set | `n & (n-1) == 2147483646 != 0` → `False` |
| One away from a power | `n = 1023`, `n = 1025` | Off-by-one reasoning about exponents; a `<=`/`<` slip in a multiply-up loop | `1023 & 1022 = 1022`, `1025 & 1024 = 1024`, both non-zero → `False` |
| Even but not a power | `n = 12` | Testing only `n % 2 == 0` and concluding "power of two" | `12 & 11 = 8 != 0` → `False`; the surviving prefix bit is the odd factor 3 |

---

# 14. Dry Run the Optimal Solution

Bit patterns shown in 5 columns for readability; the guard column shows whether `n > 0`
short-circuits before the AND runs.

| `n` | `n` in binary | `n > 0`? | `n - 1` in binary | `n & (n - 1)` | returns |
| --: | ------------- | -------- | ----------------- | ------------- | ------- |
| 16 | `10000` | yes | `01111` | `00000` = 0 | **True** |
| 8 | `01000` | yes | `00111` | `00000` = 0 | **True** |
| 1 | `00001` | yes | `00000` | `00000` = 0 | **True** |
| 3 | `00011` | yes | `00010` | `00010` = 2 | False |
| 12 | `01100` | yes | `01011` | `01000` = 8 | False |
| 1023 | `1111111111` | yes | `1111111110` | `1111111110` = 1022 | False |
| 0 | `00000` | **no** | (not evaluated) | (would be 0 — wrong!) | False |
| −16 | `…110000` | **no** | (not evaluated) | (Python: −32) | False |
| −2147483648 | `…1` + 31 zeros | **no** | (not evaluated) | (Python: −4294967296; C++ 32-bit: 0 — the trap) | False |

The last three rows are the point of the table: rows 7–9 are decided entirely by the guard, and
row 9 is the one where the bit test on its own would give the wrong answer in a fixed-width
language.

Walking `n = 12` in words: `12` is `1100`; subtracting one borrows through the two trailing
zeros, giving `1011`; AND-ing keeps the leading `1` because it appears in both, so the result is
`1000 = 8`. That surviving bit is exactly the "there was more than one bit" evidence — `12` is
`4 * 3`, and the `3` is what stops it being a power of two.

---

# 15. How I Would Explain This While Coding

> "First line is the guard: `if n <= 0` — or in my case, the first conjunct of the return —
> because every power of two is strictly positive, and zero in particular would sneak past the
> bit test I'm about to write. Now the actual test. A power of two in binary is a single one
> followed by zeros, so the question is really 'does `n` have exactly one set bit?'. The trick I
> want is `n & (n - 1)`. Subtracting one from a positive number flips its lowest set bit off and
> turns all the zeros below it into ones, and leaves everything above it alone — the borrow
> stops at that first one. So AND-ing the two together keeps only the bits above the lowest set
> bit. If the answer is zero, there weren't any, which means exactly one bit was set, which means
> power of two. `16` is `10000`, `15` is `01111`, the AND is zero. `12` is `1100`, `11` is
> `1011`, the AND is `1000` — non-zero, so 12 loses. That's the whole function: `n > 0 and
> n & (n - 1) == 0`. Constant time, constant space, no loop, which is what the follow-up asked
> for."

---

# 16. How I Should Code It in an Interview

1. Write the sign guard **before** anything touching bits. Whether you write it as an early
   `return False` or as the left conjunct of a single `return`, it has to be evaluated first.
2. Write `n - 1` inside parentheses: `n & (n - 1)`.
3. Compare the whole AND against zero, then combine with `and`.
4. Say the identity out loud as you write it — "subtracting one clears the lowest set bit and
   sets everything below it" — so the interviewer hears the reason, not a memorised token.

Order-of-operations traps that actually bite here:

> **Put `n > 0` first and rely on short-circuiting.** `and` in Python evaluates left to right and
> stops at the first falsy operand, so for `n = 0` the AND is never computed. If you write the
> conditions in the other order — `n & (n - 1) == 0 and n > 0` — the result is still *correct*,
> but you have lost the "the guard protects the identity" story, and in a language where you
> port this to a bit-mask expression without short-circuiting, the ordering starts to matter.

> **Parenthesise `(n - 1)`.** In Python this is not strictly required: `&` binds tighter than
> `==` and looser than `-`, so `n & n - 1 == 0` really does parse as `(n & (n - 1)) == 0`. But
> in **C, C++ and Java the precedence is the opposite** — `==` binds tighter than `&` — so
> `n & n - 1 == 0` there means `n & ((n - 1) == 0)`, which is a completely different and wrong
> expression. Always write the parentheses; it costs nothing and it is the version that is
> right in every language.

> **Do not write the guard as `n != 0`.** That admits every negative input into the bit test,
> which is exactly where the `-2**31` trap lives.

> **Do not mutate `n` before the test.** A common half-remembered version does
> `n = abs(n)` "to handle negatives" — that turns `-16` into a reported power of two.

If you get stuck on the identity, do not freeze: write the divide-by-two loop first, say
"that's my baseline, it's O(log n) and it uses a loop which the follow-up bans", and then derive
the bit form on the board. A correct baseline plus a visible derivation beats a memorised
one-liner you cannot explain.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
n = 1
Expected: true
2**0 counts. Catches a solution that requires n to be even, or a loop that starts
dividing before checking whether the value is already 1.
```

```text
n = 0
Expected: false
The single most important test. Without the n > 0 guard, 0 & (0 - 1) == 0 & -1 == 0,
so the bit test alone returns true; and a divide-by-two loop without the guard never
terminates because 0 stays even forever.
```

```text
n = -2147483648
Expected: false
The sign-bit trap. In 32-bit two's complement this value is a single set bit, so a
solution that applies n & (n - 1) without first rejecting negatives returns true in
C++/Java. Catches "n != 0" used as the guard instead of "n > 0".
```

```text
n = 1073741824   (2**30)
Expected: true
The largest power of two inside the signed 32-bit range. Catches a hard-coded table
that stops too early, and catches a multiply-up loop that overflows past INT_MAX
before it can compare.
```

```text
n = 2147483647   (2**31 - 1)
Expected: false
All 31 low bits set — the opposite extreme of a single set bit. Catches any
"large means special" reasoning and confirms the AND is compared to 0, not to n.
```

```text
n = 12
Expected: false
Even, but 4 * 3. Catches the "if it's even it's a power of two" mistake and confirms
that the surviving prefix bit (8) is treated as a failure, not ignored.
```

---

# 18. Common Interview Mistakes

- **Omitting the `n > 0` guard.** Then `0` is reported as a power of two (because `0 & -1 == 0`),
  and in C++/Java `-2**31` is too. This is the mistake the problem is built around.
- **Guarding with `n != 0` instead of `n > 0`.** Fixes zero, leaves the whole negative range —
  including the sign-bit trap — wide open.
- **Calling `abs(n)` first** to "handle negatives". `abs(-16) == 16`, so this returns `True` for
  an input that must be `False`.
- **Reaching for a logarithm.** `math.log(n, 2).is_integer()` is flatly wrong inside the
  problem's own constraints — `math.log(2**29, 2)` comes out as `29.000000000000004`, so
  `536870912` is reported as not a power of two. Switching to `math.log2` patches the 32-bit
  range but not the idea: `math.log2(2**49 ± 1)` both return `49.0`. If the interviewer widens
  the input to a 64-bit long, the log solution starts producing wrong answers and the bit
  solution does not change at all.
- **Answering the follow-up with `bin(n).count("1") == 1`.** It is correct, and it is a loop
  wearing a disguise — the count scans the string. Fine as a *stated alternative*, wrong as the
  answer to "no loops".
- **Forgetting that `1` qualifies.** `2**0 == 1`; a solution that starts its candidate at 2, or
  that requires the input to be even, fails Example 1.
- **Writing `n & n - 1 == 0` and porting it to C++.** Correct in Python by precedence accident,
  broken in C/C++/Java where `==` binds tighter than `&`.
- **Presenting the one-liner with no derivation.** On an Easy problem the code is not what is
  being assessed. If you cannot explain *why* subtracting one clears the lowest set bit, the
  answer reads as memorised, and the interviewer will simply ask for power-of-three next, where
  no bit trick exists.

---

# 19. Pattern Recognition

## Main Pattern

**Bit manipulation — the "clear the lowest set bit" identity, `n & (n - 1)`.**

This single identity is the engine behind a small family of problems: it removes exactly one set
bit per application, so iterating it is Brian Kernighan's popcount algorithm (which runs in
`popcount(n)` steps rather than `bit_width(n)` steps), and testing it once against zero is the
power-of-two check.

## What clues should make me think of it?

- The predicate is about a **power of a base that matches the number system** — powers of two in
  binary, powers of 10 in decimal. Then "is it a power of B?" becomes a pattern-matching question
  about the digits, not an arithmetic one.
- The problem asks for a result **without loops or recursion**, or with O(1) time on a single
  integer. There is no data structure to reach for; a bit identity or a closed form is the only
  thing left.
- The statement mentions counting set bits, "exactly one", "differ by one bit", isolating the
  lowest/highest bit, or turning the rightmost 1 into a 0.
- Small fixed-width integer inputs (32-bit / 64-bit) with an unusually tight expected complexity.

## When should I NOT use this pattern?

- **When the base is not 2.** "Power of three" has no analogous bit trick, because 3 is not a
  power of the radix — the binary representation of `3**k` has no exploitable shape. Use the
  divisibility trick (`1162261467 % n == 0`, where `1162261467 == 3**19` is the largest power of
  three in the 32-bit range) or a logarithm with an explicit tolerance.
- **When the input is a float or arbitrary-precision and you cannot rely on bit width.** Bit
  identities assume integers.
- **When you need the exponent `x`, not just a yes/no.** Then you want `n.bit_length() - 1`, or
  a loop, or a lookup — the AND identity discards exactly the information you need.
- **When negatives are meaningful data rather than invalid input.** Two's complement makes
  every negative number "look" like it has high set bits; any popcount-style reasoning has to
  decide up front what width it is operating in.

## Related pattern

**`n & -n` — isolate the lowest set bit** (rather than clear it). It is the mirror image of the
same borrow argument: `-n` is `~n + 1`, so it agrees with `n` in exactly one position, the lowest
set bit. Together `n & (n - 1)` and `n & -n` cover most single-bit manipulation, and `n & -n` is
the core of the Fenwick tree / binary indexed tree update loop. The broader family — *Number of
1 Bits*, *Counting Bits*, *Single Number* (XOR), *Power of Four* — all live on the same shelf.

---

# 20. Interview Follow-Ups

**"Can you do it without loops or recursion?"**
That *is* the shipped solution: `n > 0 and n & (n - 1) == 0`. Three operations, no control flow.

**"Now do power of four."**
A power of four is a power of two whose single set bit sits at an **even** position (`4**k ==
2**(2k)`). So keep the power-of-two test and add a position filter:
`n > 0 and n & (n - 1) == 0 and n & 0x55555555 != 0`, where `0x55555555` is `0101…01` and
selects the even bit positions. Equivalent arithmetic version: `n % 3 == 1`, which works because
`4 ≡ 1 (mod 3)` so `4**k ≡ 1 (mod 3)`, while `2**(2k+1) ≡ 2 (mod 3)`.

**"Now do power of three."**
No bit trick exists — 3 is not a power of the radix. Two good answers: (a) `n > 0 and
1162261467 % n == 0`, since `3**19 == 1162261467` is the largest power of three that fits in a
signed 32-bit int and its only positive divisors are powers of three; (b) an explicit
divide-by-three loop, O(log n), which is what I would write if the range were not bounded.

**"Count the number of set bits in `n`."**
Apply the same identity in a loop: `while n: n &= n - 1; count += 1`. Each iteration removes
exactly one set bit, so it runs `popcount(n)` times instead of 32 — Brian Kernighan's algorithm.
This is the direct pay-off from having derived the identity rather than memorised it.

**"Round `n` down / up to the nearest power of two."**
Down: `1 << (n.bit_length() - 1)` for `n > 0`. Up: `1 << (n - 1).bit_length()` for `n > 1`. Both
are O(1) given a `bit_length` primitive; the classic loop-free bit-smearing version
(`n |= n >> 1; n |= n >> 2; …`) is the answer if no such primitive is allowed.

**"What if `n` is a 64-bit long, or arbitrary precision?"**
The expression is unchanged — the identity is width-independent. Only the hard-coded
alternatives break: the `(1 << 30) % n` divisor trick must become `(1 << 62) % n`, and any
31-entry lookup table must be regenerated.

**"How would you test this?"**
Exhaustively over a small window (`-2000 .. 2000`) against a divide-by-two reference, then all
31 in-range powers of two plus each of their neighbours `±1`, then randomised comparison across
the full range. That is exactly what the verification script for these notes does.

---

# 21. Alternative Optimal Approach

Two are worth carrying, both O(1) and loop-free.

**A. Isolate instead of clear: `n > 0 and n & -n == n`.**

```python
class Solution:
    def isPowerOfTwo(self, n: int) -> bool:
        return n > 0 and n & -n == n
```

`-n` is `~n + 1` in two's complement, which agrees with `n` in exactly one bit position — the
lowest set bit — so `n & -n` *extracts* that bit. If the extracted bit equals the whole number,
the number was only that bit. Same cost, same guard requirement, and it is the identity you need
anyway for Fenwick trees, so it is worth having both in your head. Slight readability edge to
`n & (n - 1)` because the "clear one bit" story is easier to narrate.

**B. Divisibility by the largest in-range power: `n > 0 and (1 << 30) % n == 0`.**

`2**30 == 1073741824` is the largest power of two representable in a signed 32-bit int, and the
positive divisors of `2**30` are exactly `2**0 … 2**30`. So `n` divides it iff `n` is a power of
two. This one is **range-dependent** — it silently breaks if the constraints widen to 64 bits
unless you update the constant — so it is a worse answer for *this* problem. It earns its place
because it is the *only* clean answer to the power-of-three follow-up, where no bit identity
exists.

Not worth using: `bin(n).count("1") == 1` (correct but loops internally, so it fails the stated
follow-up) and anything log-based (`math.log(n, 2)` already misreports `2**29` inside this
problem's range; `math.log2` survives 32 bits but not 64).

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Bit manipulation — clear the lowest set bit with `n & (n - 1)`
**Brute Force:** Guard `n <= 0`, then halve while even and check the leftover is 1
**Brute Time:** O(log n) — at most 31 iterations for a 32-bit input
**Bottleneck:** Not speed — it inspects one bit per iteration and uses a loop, which the
follow-up explicitly bans
**Key Insight:** `n == 2**x` means "exactly one set bit"; subtracting 1 flips the lowest set bit
off and all zeros below it on, so `n & (n - 1)` clears exactly that bit
**Optimal Algorithm:** `return n > 0 and n & (n - 1) == 0`
**Optimal Time:** O(1) — four operations, no loop, no recursion
**Optimal Space:** O(1)
**Invariant:** none — single expression, no iterative state
**Main Edge Case:** `n = 0` (the bit test alone accepts it) and `n = -2**31` (a single set bit in
32-bit two's complement, so the bit test alone accepts it in C++/Java)
**Main Coding Trap:** Guard with `n > 0`, never `n != 0`, and always parenthesise `(n - 1)` —
in C/C++/Java `==` binds tighter than `&`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`/`.java`/
`.cpp` files, no notebooks. Searching by title ("Power of Two"), by LeetCode slug
(`power-of-two`), by problem number (231) and by normalised filename returned nothing, so there
is no prior implementation to compare against.

If an implementation shows up here later, three things decide whether it is right: (a) does it
reject `n <= 0` — not just `n == 0` — **before** touching any bit expression; (b) does it accept
`n = 1`; and (c) if it uses `n & (n - 1)`, are the parentheses present, and does it avoid any
floating-point `log2` step that would make large inputs unreliable.
