# Pow(x, n)

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/powx-n
**Topics:** Math, Recursion, Divide and Conquer, Bit Manipulation
**Main Pattern:** Binary exponentiation (exponentiation by squaring) over the bits of the exponent
**CSV Position:** 133
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Write `pow` yourself: given a floating-point base `x` and an integer exponent `n`, return
`x` raised to the `n`-th power. The whole point is that you may not call the language's
built-in power operator.

The constraints are where all the substance is:

- `-100.0 < x < 100.0` — the base is a `double`, can be negative, can be zero, can be
  fractional.
- `-2^31 <= n <= 2^31 - 1` — a **32-bit signed** integer. Both the size and the asymmetry of
  that range matter, for different reasons.
- `n` is an integer, so there is no fractional-power / root business to worry about.
- **"Either `x` is not zero or `n > 0"`** — this single clause rules out `0^0` and
  `0^(negative)`, which is the same as saying "you will never be asked to divide by zero".
- `-10^4 <= x^n <= 10^4` — the *answer* is small. Note carefully that nothing bounds the
  *intermediate* values you compute along the way.

Two things make this harder than it looks:

1. `|n|` can be about `2.1 × 10^9`. A loop that multiplies once per unit of exponent is
   completely out of reach, so this is genuinely an algorithm question, not a coding exercise.
2. `n` can be exactly `-2^31`, whose magnitude `2^31` **does not fit in a signed 32-bit
   integer**. Python does not care — its integers are unbounded — but a C++ or Java
   interviewer will absolutely push on `n = -n` here, and having an answer ready is most of
   what separates a good response from a mediocre one.

The output is a `double`, and it is compared with a tolerance (LeetCode accepts within
`1e-5`), not for bit equality. That matters: `2.1^3` is `9.261000000000001` in binary floating
point, not `9.261`, and no algorithm can change that.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and immediately read the exponent range out loud — that is the constraint doing
   all the work.
2. Name the naive loop and its cost, then say why `2 × 10^9` iterations rules it out.
3. State the identity you are going to exploit *before* writing code: `x^(2m) = (x^m)^2`.
4. Enumerate the boundary cases you already know are coming: `n = 0`, `n < 0`, `x = 0`,
   `x < 0`, and `n = -2^31`.
5. Say something about floating point, because the interviewer is watching for whether you
   think a `double` result is exact.

Something you could actually say:

> "So I'm implementing `pow` for a double base and a 32-bit integer exponent. The obvious thing
> is a loop that multiplies `n` times, and that's `O(n)` — but `n` can be about two billion, so
> that's a couple of minutes of multiplications. I need something logarithmic.
>
> The identity I want is `x^(2m) = (x^m)²`: one multiplication halves the exponent. Halving
> from `2^31` takes 31 steps, so I'm looking at roughly 30–60 multiplications total instead of
> two billion. The clean way to organise it is to read `n` in binary — `x^n` is the product of
> `x^(2^i)` over the set bits of `n`.
>
> Boundary cases: `n = 0` is 1. Negative `n` means take the reciprocal — I'll invert `x` up
> front and make the exponent positive, so the main loop only ever sees a non-negative number.
> And the sharp one is `n = -2^31`: in C++ or Java negating that overflows, because the signed
> range is asymmetric, so you'd widen to a 64-bit counter first. In Python integers are
> arbitrary precision so the negation is safe, but I want to flag that I know it's a trap
> rather than get lucky.
>
> Last thing — this returns a double, so I'd compare against expected values with a tolerance.
> `2.1^3` isn't exactly `9.261` in any of this."

---

# 3. Clarifying Questions

- Is `n` guaranteed to fit in 32 bits signed, and does the harness ever pass `INT_MIN`?
  (Yes to both — and that is the case worth writing a test for.)
- What tolerance is the answer compared with? (LeetCode uses `1e-5`. This decides whether I
  need to think hard about error accumulation; at `1e-5` I do not.)
- Am I allowed to call the built-in `pow` / `**` / `math.pow`? (No — but ask, because if the
  answer is "yes for one part", the interesting follow-up is usually about precision.)
- Can `x` be `0`? Can it be negative? (Zero yes, but only with `n > 0`; negative yes, and the
  sign of the answer then depends on the parity of `n`.)
- Should I be concerned about intermediate overflow or underflow, given the answer is bounded
  by `10^4`? (Good question to ask out loud — the answer is that intermediates *can* underflow
  to `0.0` and that is fine, and the constraint keeps overflow out of the legal input space.)

**Which constraints decide the algorithm:** `|n|` up to `2^31` is the only one that dictates
the algorithm — it kills `O(n)` and forces `O(log n)`, and `log2(2^31) = 31` tells you the loop
runs about 31 times. `n >= -2^31` is what dictates the *implementation detail* about negation
in fixed-width languages. `-100 < x < 100` is essentially decoration: nothing about the
algorithm depends on the base's magnitude. And `-10^4 <= x^n <= 10^4` is the problem-setter
promising you that no legal input makes the *answer* overflow — a promise about the output
only, not about the running `base` variable, which will happily reach `inf` or `0.0`.

---

# 4. What Should I Notice?

### `n` can be 2 billion, and the only structure available is arithmetic on the exponent

There is no array to scan and no data to preprocess. The one thing you can manipulate is the
exponent itself, and the one law available is `x^(a+b) = x^a · x^b`. Its useful special case is
`x^(2m) = (x^m)^2` — **one multiplication doubles the exponent you have reached**. Anything
that doubles per step needs only `log2` steps to cover the range, so `2^31` becomes 31.

This is worth naming explicitly because it is different from most optimisations: the thing that
grants the wish is an *algebraic identity*, not a data structure. There is no hash map, no
stack, no window. Recognising "I can regroup this operation because it is associative" is the
transferable skill.

### Every integer has a unique binary representation

`n = Σ b_i · 2^i` with each `b_i` in `{0, 1}`, so

`x^n = x^(Σ b_i·2^i) = Π_{i : b_i = 1} x^(2^i)`.

That formula *is* the iterative algorithm. Maintain a running `base` that holds `x^(2^i)` as `i`
increases (each step is one squaring), and multiply it into an accumulator exactly when bit `i`
of `n` is set. Reading `n` from the least significant bit is just `n & 1` and `n >>= 1`.

### `n` is signed, and negative exponents mean reciprocals

`x^(-m) = 1 / x^m = (1/x)^m`. Both forms are correct, but **inverting the base up front is
strictly more robust than inverting the result at the end**, and this is not a stylistic point.
If you compute `x^|n|` first and then take `1 / result`, an input whose intermediate result
underflows to `0.0` makes that final division a `ZeroDivisionError` — I checked, `1 / 0.0`
raises in Python rather than returning `inf`. Inverting first moves the only division to a
place where the constraint `x != 0 when n < 0` guarantees it is safe.

### `-2^31 <= n`, but `n <= 2^31 - 1`

Two's complement is asymmetric: there is one more negative value than positive. So `-INT_MIN`
is not representable in 32 bits. Python's unbounded integers make `-n` correct for every `n`,
but the moment you say "in C++ I'd widen the counter to `long long` before negating" you have
answered the question the interviewer was actually going to ask.

### The *answer* is bounded, but the running `base` is not

`base` takes the values `x, x², x⁴, …, x^(2^30)`. For `x = 0.5` and `n = 2^31 - 1`, `base`
underflows to exactly `0.0` after about eleven squarings, and the answer correctly comes out
`0.0`. For `|x| > 1` with a huge exponent, `base` would run to `inf` — but such an input would
have `|x^n| ≫ 10^4` and is therefore excluded by the constraints. Worth checking and worth
saying; it is the difference between "my code happens to work" and "I know why my code works".

### The result is a `double`

Repeated squaring and repeated multiplication round differently, so they produce slightly
different bits. Concretely, for `x = 1.0000001, n = 100000` the squaring method gives
`1.0100501665844765` and the naive loop gives `1.0100501665850405` — a relative difference of
about `5.6 × 10^-13`. Both are far inside a `1e-5` tolerance, but it means any test you write
must compare with `math.isclose`, never with `==`.

---

# 5. Brute-Force Approach

## Intuition

Take the definition literally. `x^n` is `x` multiplied by itself `n` times, so multiply `x` by
itself `n` times. Handle a negative exponent by flipping to the reciprocal base first, so the
loop only ever counts upwards.

## Algorithm

1. Copy `n` into a working variable `exponent`.
2. If `exponent < 0`, replace `x` with `1 / x` and negate `exponent`.
3. Start `result = 1.0`.
4. Repeat `exponent` times: `result *= x`.
5. Return `result`.

## Python Code

```python
class SolutionBrute:
    def myPow(self, x: float, n: int) -> float:
        exponent = n
        if exponent < 0:
            x = 1 / x
            exponent = -exponent

        result = 1.0
        for _ in range(exponent):
            result *= x
        return result
```

## Time Complexity

Exactly `|n|` floating-point multiplications, one per loop iteration, plus one division if `n`
is negative. So **O(|n|)**, and the constant is essentially 1 — this is not a bound that hides
anything.

The problem is the magnitude of `|n|`. At the constraint ceiling `n = 2^31 - 1 = 2 147 483 647`
that is roughly `2.1 × 10^9` iterations. A Python `for` loop with a float multiply runs at
maybe `2 × 10^7` iterations per second, so this is on the order of **100 seconds** — and even
in C, at perhaps `10^9` multiplications per second, it is a couple of seconds for a value that
should take nanoseconds.

## Space Complexity

**O(1)** — two float variables and a loop counter. Nothing scales with `n`. This one is not the
problem.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is unusually easy to point at. Suppose `n = 1024`. After 512 iterations the
loop is holding `x^512` in `result`. It then spends **512 more multiplications** climbing to
`x^1024` — but `x^1024` is `(x^512)²`, which is **one** multiplication away from the value it
is already holding. The loop throws away the structure of what it has computed and grinds
forward one exponent at a time.

Put differently: the loop advances the exponent **additively** (`+1` per multiplication) when
the operation itself supports advancing it **multiplicatively** (`×2` per multiplication). An
algorithm that can double but chooses to increment is paying `n` for something worth `log n`.

There is a secondary cost too: `n` roundings accumulate `n` units of floating-point error,
whereas about `2 log2 n` multiplications accumulate far fewer roundings. That is a minor point
compared to the runtime, and interestingly the theoretical *worst-case* relative error is the
same order for both methods (squaring doubles the error already present), so it is not an
argument I would lead with.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Not "repeated" in the usual overlapping-subproblems sense — nothing is recomputed twice here.
The waste is subtler and worth naming precisely: **the loop discards a value it could have
reused.**

Concretely, running the naive loop for `n = 1024` passes through
`x^1, x^2, x^4, …, x^512` on its way to `x^1024`. Every one of those is a perfect stepping
stone, and every one of them is overwritten and forgotten one multiplication later. The loop
computes `x^512` and then does not use it to compute `x^1024`; it uses `x^1023` instead, which
cost it 511 more multiplications to obtain.

So the repeated work is: **re-deriving, by increments, a power that is one squaring away from a
power the algorithm already had.**

## What information do I wish I had?

> "When I hold `x^m`, I wish getting to `x^(2m)` cost me one multiplication instead of `m`."

It already does. `x^m · x^m = x^(2m)`. The wish is granted by the law of exponents, not by any
data structure — which is exactly why this problem is filed under Math rather than under a
container. All I have to do is *choose to use it*.

The follow-up wish is the interesting one:

> "Squaring only ever gets me exponents that are powers of two — `1, 2, 4, 8, …`. How do I hit
> an arbitrary `n` like 1000?"

And the answer is the second law: `x^(a+b) = x^a · x^b`. Powers of two, combined by addition,
reach every integer — that is precisely what binary representation means.
`1000 = 1111101000₂ = 512 + 256 + 128 + 64 + 32 + 8`, so
`x^1000 = x^512 · x^256 · x^128 · x^64 · x^32 · x^8`. Squaring generates the pieces; the bits
of `n` say which pieces to keep.

## What data structure or technique provides that?

**Binary exponentiation**, also called exponentiation by squaring. Three scalars, no containers:

- `base` — a running value that starts at `x` and is squared every iteration, so after `i`
  squarings it holds `x^(2^i)`. This is the sequence of building blocks.
- `result` — an accumulator that starts at `1.0` and absorbs `base` exactly when the current
  bit of the exponent is set. This is the product being assembled.
- `exponent` — a non-negative copy of `|n|`, shifted right one bit per iteration so that
  `exponent & 1` always exposes the bit that matches the current `base`.

The bit test is `exponent & 1` and the consume-a-bit step is `exponent >>= 1`. `exponent // 2`
is identical here *because we forced the exponent non-negative first* — on a negative Python
integer `>>` is an arithmetic shift that floors toward negative infinity, so `-1 >> 1` is `-1`
and a `while exponent != 0` loop would spin forever. That is one more reason the sign is
normalised before the loop rather than inside it.

## What complexity does that remove?

Every iteration consumes exactly one bit of the exponent, so the loop count is
`floor(log2 |n|) + 1` — at most 32 for a 32-bit exponent. Each iteration performs one squaring
plus, on set bits only, one accumulation: at most 2 multiplications per bit.

**O(n) → O(log n)**, with a measured constant. I counted the multiplications:

| `n` | naive multiplications | binary-exponentiation multiplications |
| --- | --------------------- | ------------------------------------- |
| 10 | 10 | 6 |
| 15 | 15 | 8 |
| 16 | 16 | 6 |
| 100 | 100 | 10 |
| `2^31 − 1` | 2 147 483 647 | **62** |

Space stays `O(1)` — this is the rare optimisation that costs nothing at all. Notice also that
`n = 16` is cheaper than `n = 15` despite being larger: the cost depends on the *bit pattern*
(number of set bits), not on the magnitude alone.

---

# 7. Optimal Approach

## Core Idea

Normalise the sign, then walk the exponent's binary representation from the least significant
bit upward, squaring a running `base` at every step and folding it into `result` whenever the
current bit is set.

1. If `n < 0`, replace `x` with `1/x` and work with `|n|`. From here on the exponent is a
   non-negative integer.
2. `result = 1.0`, `base = x`.
3. While the exponent is positive: if its lowest bit is 1, do `result *= base`; then square
   `base` and shift the exponent right by one.
4. Return `result`.

## Why This Works

Because of the two exponent laws, and nothing else. After `i` squarings, `base` is exactly
`x^(2^i)`. Multiplying `base` into `result` exactly on the set bits assembles
`Π_{i : bit i set} x^(2^i) = x^(Σ set bits) = x^n`. Shifting the exponent right is what keeps
"the current bit" aligned with "the current `base`".

The negative case is not a special case of the algorithm at all — it is a preprocessing step
that maps the problem to an equivalent one with a non-negative exponent, using the identity
`x^(-m) = (1/x)^m`, which holds exactly for every `x != 0`. The constraint "either `x` is not
zero or `n > 0`" guarantees we only take that reciprocal when it is defined.

## Invariant

Let `b₀` be the base after the sign normalisation (so `b₀ = x` if `n >= 0`, else `1/x`) and let
`e₀ = |n|`. Then:

> **At the top of every loop iteration, `result * base**exponent == b₀**e₀`.**

That single equation is the whole correctness proof, and it is worth being able to check it on
the spot:

- **Initially:** `result = 1`, `base = b₀`, `exponent = e₀`, so the product is `b₀**e₀`. ✓
- **Even step** (`exponent = 2t`): afterwards `result` is unchanged, `base` is `base²`, and
  `exponent` is `t`. The product becomes `result · (base²)^t = result · base^(2t)` — the same
  value. ✓
- **Odd step** (`exponent = 2t + 1`): afterwards `result` is `result · base`, `base` is
  `base²`, `exponent` is `t` (the shift discards the 1). The product becomes
  `result · base · (base²)^t = result · base^(2t+1)` — again the same value. ✓
- **On exit** `exponent == 0`, so the invariant reads `result * base**0 == b₀**e₀`, i.e.
  `result == b₀**e₀`. That is exactly what we return. ✓

The invariant also tells you why the *order* inside the loop matters: `result *= base` must
happen **before** `base *= base`, because the invariant pairs the current bit with the
*current* `base`, not the squared one.

---

# 8. Step-by-Step Optimal Algorithm

1. Copy the exponent into a mutable local, `exponent = n`. (Copying rather than mutating the
   parameter keeps the narration honest and matches what you would do in a language where the
   parameter has a fixed width.)
2. If `exponent < 0`: set `x = 1 / x` and `exponent = -exponent`. After this line the exponent
   is non-negative, which every later step depends on.
3. Initialise `result = 1.0` — a float literal, not the integer `1`, so the return type is a
   float even when `n == 0`.
4. Initialise `base = x`. Conceptually `base` holds `x^(2^i)` for the bit position `i` currently
   under consideration, starting at `i = 0`.
5. While `exponent > 0`:
   1. If `exponent & 1` is nonzero, do `result *= base` — bit `i` is set, so `x^(2^i)` belongs
      in the product.
   2. `base *= base` — advance the building block from `x^(2^i)` to `x^(2^(i+1))`.
   3. `exponent >>= 1` — discard the bit just handled.
6. Return `result`.

If `n == 0` the loop never runs and `result` is still `1.0`, which is the right answer.

---

# 9. Optimal Python Solution

```python
class Solution:
    def myPow(self, x: float, n: int) -> float:
        exponent = n
        if exponent < 0:
            # x^(-m) == (1/x)^m. Python's ints are unbounded, so negating
            # -2^31 here is safe; in C++/Java this line needs a 64-bit counter.
            x = 1 / x
            exponent = -exponent

        result = 1.0
        base = x
        while exponent > 0:
            if exponent & 1:          # this bit of the exponent is set
                result *= base
            base *= base              # base now holds x^(2^(bit index + 1))
            exponent >>= 1

        return result
```

---

# 10. Optimal Complexity

## Time Complexity

The loop consumes exactly one bit of `exponent` per iteration (`exponent >>= 1`), and it stops
when `exponent` reaches 0, so it runs `floor(log2 |n|) + 1` times — **at most 32 iterations**
for a 32-bit signed exponent. Each iteration does one bitwise `and`, one shift, one
multiplication (the squaring), and one further multiplication only when the bit is set. So the
multiplication count is between `log2|n|` and `2·log2|n|`, i.e. **at most 62** at the
constraint ceiling, versus `2 147 483 647` for the naive loop.

**O(log n)**, where `n` means `|n|`. Treating each `double` multiplication as O(1) is correct
here because the operands are fixed-width. That assumption is worth flagging, because the same
algorithm applied to **big integers** (modular exponentiation, matrix powers) has operands that
grow, and there the cost is `O(log n)` multiplications times the cost of one multiplication —
which is the dominant term, not the loop.

One avoidable inefficiency worth admitting: the final iteration always squares `base` and then
immediately throws it away, because `exponent` drops to 0 right after. That is one wasted
multiplication out of ~62. Restructuring to skip it is possible but makes the loop harder to
narrate, and I would not do it in an interview unless asked.

## Space Complexity

**O(1)** — three scalars (`result`, `base`, `exponent`) regardless of `n`. No recursion, so no
call stack. This is a strict improvement over the recursive formulation in section 21, which
needs `O(log n)` stack frames.

---

# 11. Why Is This Optimal?

Optimal to within a factor of two on multiplication count, with a real argument.

**Lower bound.** Suppose an algorithm computes `x^n` using only multiplications of previously
computed values (starting from `x = x^1`). Track the largest exponent produced so far. Each
multiplication combines two available powers `x^a · x^b` and yields `x^(a+b)`, so the largest
exponent can **at most double** in one step. Starting from 1, after `k` multiplications the
largest reachable exponent is `2^k`. To reach `n` you therefore need `k >= ceil(log2 n)`
multiplications. That is an **Ω(log n)** lower bound, and binary exponentiation uses at most
`2·ceil(log2 n)`.

**But it is not exactly minimal.** Finding the *fewest* multiplications for a given `n` is the
**shortest addition chain** problem, and binary exponentiation is merely a good heuristic for
it. The standard small counterexample is `n = 15`: my implementation uses 8 multiplications
(I counted), while the chain

`x² = x·x`, `x³ = x²·x`, `x⁶ = x³·x³`, `x¹² = x⁶·x⁶`, `x¹⁵ = x¹²·x³`

does it in **5**. No polynomial-time algorithm is known for computing shortest addition chains
in general, and the variant that asks for a shortest chain covering a *set* of exponents is
NP-complete. So the honest claim is: **binary exponentiation is the standard interview-optimal
solution, asymptotically optimal up to a constant factor of 2, and the constant can be improved
in practice** — sliding-window / `k`-ary exponentiation is what real crypto libraries use to
shave those extra multiplications.

Space is genuinely optimal: `O(1)`, and you cannot do better than a constant.

---

# 12. Correctness Reasoning

**The main loop is correct** by the invariant in section 7: `result * base**exponent` equals
`b₀**e₀` before every iteration, both the even and odd branches preserve it, and on exit
`exponent == 0` reduces it to `result == b₀**e₀`. Since `b₀**e₀` was constructed to equal
`x**n`, the returned value is the answer.

**The sign normalisation is exact.** For any `x != 0` and any positive integer `m`,
`x^(-m) = (1/x)^m` is an identity over the reals, and the problem guarantees `x != 0` whenever
`n < 0`, so the reciprocal is always defined. In floating point `1/x` introduces one rounding,
which is a relative error of at most half an ulp — negligible against the `1e-5` tolerance.

**`n = 0` is handled without a special case.** The loop condition `exponent > 0` is false
immediately, so `result` is returned as the initialised `1.0`. This is right for every `x != 0`,
and for `x == 0` the input is excluded by the constraints (my code would return `1.0`, which
matches Python's own `0.0 ** 0`).

**`n = -2^31` is handled without a special case, in Python.** `exponent = -exponent` produces
`2147483648`, which Python represents exactly as an arbitrary-precision integer. In a
fixed-width language this line is where the bug lives; the fix is to widen the counter (`long
long` in C++, `long` in Java) before negating, or equivalently to compute `x^(n+1) / x`.

**It terminates.** `exponent` is a non-negative integer when the loop begins, and
`exponent >>= 1` strictly decreases it while it is positive, reaching 0 in
`floor(log2 exponent) + 1` steps. The earlier normalisation is what guarantees non-negativity —
on a negative integer, `>>` is an arithmetic shift that converges to `-1`, not to `0`, and the
loop would never start (or, with a `!= 0` condition, never stop).

**Floating point.** The returned value is not bit-identical to a left-to-right product; the two
methods round differently, and for `x = 1.0000001, n = 100000` they differ by a relative
`5.6 × 10^-13`. That is five orders of magnitude inside the accepted `1e-5`. My verification
script therefore compares with `math.isclose` and a `1e-9` relative tolerance against both the
brute force and Python's own `**`, over an exhaustive sweep of `n` in `[-60, 60]` and several
thousand random `(x, n)` pairs.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `n == 0` | `x = 2.0, n = 0` | Returning `x`, or looping at least once | Loop condition fails immediately; returns the initial `1.0` |
| `n == -2^31` | `x = 2.0, n = -2147483648` | `-n` overflows in a 32-bit language and stays negative; `abs(n)` returns `INT_MIN` | Python's unbounded ints negate exactly; the loop sees `2^31` and returns `0.0` (underflow) |
| Negative `n` generally | `x = 2.0, n = -2` | Returning `x^|n|` (i.e. `4.0`) instead of `0.25` | `x` is replaced by `1/x` before the loop, so the loop computes `0.5^2` |
| Negative base, parity of `n` | `x = -1.0, n = 2147483647` vs `n = -2147483648` | Applying `abs(x)` and losing the sign; getting the parity backwards | The sign emerges from the multiplications themselves: odd exponent → `-1.0`, even → `1.0` |
| `x == 0` with positive `n` | `x = 0.0, n = 5` | An unguarded `1/x` before checking the sign of `n` | The reciprocal branch only runs when `n < 0`, which the constraints exclude for `x == 0` |
| Intermediate underflow | `x = 0.5, n = 2147483647` | Expecting a nonzero answer; or a `1/result` at the end hitting `ZeroDivisionError` | `base` reaches `0.0` after ~11 squarings and the answer is correctly `0.0`; the reciprocal is taken up front, never at the end |
| Fractional base, exactness | `x = 2.1, n = 3` | Asserting `== 9.261` in your own test | Returns `9.261000000000001`; the harness compares with a `1e-5` tolerance, and so should you |
| `n == 1` / `n == -1` | `x = 2.5, n = -1` | An off-by-one that squares once too many or returns `1.0` | One iteration: bit 0 is set, `result = 1/2.5 = 0.4`, exponent shifts to 0 |

---

# 14. Dry Run the Optimal Solution

**`x = 2.0`, `n = 10`.** `n` is positive, so no reciprocal. `10 = 1010₂`.

| iter | `exponent` | binary | bit 0 | `result` in | `base` in | action | `result` out | `base` out | `exponent` out |
| ---- | ---------: | ------ | ----- | ----------: | --------: | ------ | -----------: | ---------: | -------------: |
| 1 | 10 | `1010` | 0 | 1.0 | 2.0 | skip, square | 1.0 | 4.0 | 5 |
| 2 | 5 | `101` | 1 | 1.0 | 4.0 | `result *= 4` | 4.0 | 16.0 | 2 |
| 3 | 2 | `10` | 0 | 4.0 | 16.0 | skip, square | 4.0 | 256.0 | 1 |
| 4 | 1 | `1` | 1 | 4.0 | 256.0 | `result *= 256` | **1024.0** | 65536.0 | 0 |

Returns `1024.0`. ✓ Six multiplications (four squarings, two accumulations) instead of ten —
and note that the last squaring to `65536.0` is computed and then discarded, the one wasted
multiplication mentioned in section 10. The two `base` values that actually contributed were
`4 = 2²` and `256 = 2⁸`, and `2 + 8 = 10` — the set bits of `1010₂`.

**`x = 2.0`, `n = -2`** — the reciprocal path. Preprocessing sets `x = 0.5`, `exponent = 2`.

| iter | `exponent` | bit 0 | `result` in | `base` in | action | `result` out | `base` out | `exponent` out |
| ---- | ---------: | ----- | ----------: | --------: | ------ | -----------: | ---------: | -------------: |
| 1 | 2 | 0 | 1.0 | 0.5 | skip, square | 1.0 | 0.25 | 1 |
| 2 | 1 | 1 | 1.0 | 0.25 | `result *= 0.25` | **0.25** | 0.0625 | 0 |

Returns `0.25`. ✓ Matches the official Example 3.

---

# 15. How I Would Explain This While Coding

> "The naive loop multiplies `n` times, and `n` can be two billion, so I need to make the
> exponent shrink fast rather than count down. The identity is `x^(2m) = (x^m)²` — squaring
> doubles the exponent for one multiplication — and to hit exponents that aren't powers of two
> I use `x^(a+b) = x^a · x^b`. Put together, that says: write `n` in binary and multiply
> together `x^(2^i)` for each set bit.
>
> First I normalise the sign. If `n` is negative I invert the base and make the exponent
> positive. I do the reciprocal here rather than at the end deliberately — if I computed the
> positive power first and then took `1/result`, an input that underflows to zero would give me
> a division-by-zero. Doing it up front also means the whole loop below only ever deals with a
> non-negative exponent, which matters because a right shift on a negative Python int floors
> toward minus infinity and never terminates.
>
> Now the loop. `base` starts at `x` and gets squared every round, so it walks
> `x, x², x⁴, x⁸, …`. `result` starts at 1 and picks up `base` whenever the low bit of the
> exponent is set. Then I shift the exponent right to expose the next bit.
>
> The order inside the loop is the thing to get right: multiply into `result` *first*, then
> square. If you square first you fold in `x^(2^(i+1))` where the bit called for `x^(2^i)`, and
> the answer comes out wrong by a whole squaring.
>
> Thirty-two iterations maximum, two multiplications each, so about 60 operations worst case
> versus two billion — and it's `O(1)` space, three scalars.
>
> One thing I'd flag: `n` can be `-2^31`, and `-n` doesn't fit in a signed 32-bit int. Python
> is fine because its integers are unbounded, but in C++ or Java I'd copy `n` into a `long
> long` before negating."

---

# 16. How I Should Code It in an Interview

1. Copy `n` into a local `exponent` on the first line, and handle the sign immediately. Getting
   the exponent non-negative before anything else is what lets every later line be simple.
2. **Multiply into `result` before squaring `base`.** This is *the* order-of-operations trap
   here. Written the other way round:

   ```
   base *= base
   if exponent & 1:
       result *= base
   ```

   every set bit contributes `x^(2^(i+1))` instead of `x^(2^i)`, and `myPow(2, 10)` returns
   `1048576.0` instead of `1024.0` — I ran it to be sure. The bug is caught by the very first
   official example, which is a good reason to run that example before anything else.
3. Write `result = 1.0`, not `result = 1`. The declared return type is `float`, and `myPow(2, 0)`
   should hand back `1.0`.
4. Loop on `while exponent > 0`, not `while exponent != 0`. The two are equivalent *given* the
   normalisation, but `> 0` is self-documenting and fails safe if the normalisation is ever
   removed: with a negative exponent, `>>=` converges to `-1`, so `!= 0` spins forever while
   `> 0` simply exits.
5. `exponent & 1` and `exponent >>= 1` — or `exponent % 2` and `exponent //= 2`, which are
   identical for non-negative Python ints. Pick one and be able to say why they agree here.
6. **Do the reciprocal at the start, not `1 / result` at the end.** Say why out loud: an
   intermediate that underflows to `0.0` makes the trailing division raise
   `ZeroDivisionError`, whereas the up-front version is guaranteed safe by the "`x` is not zero
   or `n > 0`" constraint.
7. Bring up `n = -2^31` **before** the interviewer does, and say what changes outside Python.
   In C++: `long long m = n; if (m < 0) { x = 1 / x; m = -m; }`. In Java the same with `long`.
   Volunteering this is worth more than getting it right by accident.
8. Do not reach for `math.pow`, `x ** n`, or `functools.reduce`. Besides defeating the
   question, `x ** n` is not even a drop-in replacement in Python: on float overflow it raises
   `OverflowError` rather than returning `inf` — I checked — whereas plain multiplication
   quietly gives `inf`.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
x = 2.00000, n = 10
Expected: 1024.00000
The basic happy path, and specifically the test that catches squaring `base` before folding it
into `result` (that bug returns 1048576.0 here).
```

```text
x = 2.00000, n = -2
Expected: 0.25000
The reciprocal path. Catches ignoring the sign of n entirely (returns 4.0) and catches
inverting the result instead of the base when combined with the underflow test below.
```

```text
x = 2.00000, n = -2147483648
Expected: 0.00000
INT_MIN. In C++/Java `n = -n` leaves n negative and the loop never runs, returning 1.0.
In Python it must produce 0.0 by underflow of `base`. This is the case the whole problem is
built around.
```

```text
x = -1.00000, n = 2147483647   and   x = -1.00000, n = -2147483648
Expected: -1.00000  and  1.00000
Parity of a huge exponent with a negative base. Catches abs(x) anywhere in the code, and
catches getting odd/even backwards. Also proves the loop is not iterating |n| times, since these
return instantly.
```

```text
x = 0.00000, n = 5
Expected: 0.00000
Zero base with a positive exponent. Catches an unconditional `1 / x` written before the sign
check, which would raise ZeroDivisionError.
```

```text
x = 2.10000, n = 3
Expected: 9.26100 (actual double: 9.261000000000001)
A fractional base. Catches asserting exact float equality in your own test harness — this one
must be compared with a tolerance.
```

---

# 18. Common Interview Mistakes

- **Writing the `O(n)` loop and stopping.** It is the right baseline and a wrong answer; at
  `n = 2^31 − 1` it needs about `2 × 10^9` multiplications.
- **Squaring `base` before accumulating it into `result`.** Off by exactly one squaring on every
  set bit. `myPow(2, 10)` returns `1048576` instead of `1024`.
- **Forgetting the negative-exponent branch.** With `while exponent > 0` the loop silently never
  runs and you return `1.0` for every negative `n` — a wrong answer with no crash to warn you.
- **`n = -n` in a fixed-width language.** For `n = INT_MIN` the negation overflows and `n` stays
  `INT_MIN`, so you get `1.0`. Same for `abs(n)` / `Math.abs(n)`, which return `INT_MIN`
  unchanged. Python is immune, but if you cannot explain the trap you look like you got lucky.
- **`while exponent != 0` combined with a negative exponent** — `>>` on a negative Python
  integer floors toward `−∞` and sticks at `−1`, so the loop never terminates.
- **Taking `1 / result` at the end instead of `1 / x` at the start.** Correct on most inputs,
  but `ZeroDivisionError` the moment the positive-exponent computation underflows to `0.0`.
- **`abs(x)` "to simplify the sign"**, then patching the sign back on with a parity check. It
  works if you get the parity right, and it is strictly more code than just letting the
  multiplications carry the sign for you.
- **Recursing twice**: `return self.myPow(x, n // 2) * self.myPow(x, n // 2)`. Looks like divide
  and conquer, is actually `O(n)` — the recursion tree has `n` leaves because nothing is shared.
  Compute `half` once into a variable.
- **Calling `x ** n` or `math.pow`.** It answers a different question than the one asked, and in
  Python it is not even behaviourally identical (it raises `OverflowError` where repeated
  multiplication returns `inf`).
- **Asserting exact float equality** in your own tests, then "fixing" a correct algorithm to
  chase the last bit of `9.261000000000001`.

---

# 19. Pattern Recognition

## Main Pattern

**Binary exponentiation / exponentiation by squaring** — apply an associative binary operation
`n` times in `O(log n)` steps by decomposing `n` into powers of two.

## What clues should make me think of it?

- An **associative** operation applied a huge number of times, where the count `n` is an input
  and can be up to `10^9` or more. Associativity is what licenses regrouping `n` applications
  into `log n` doublings; without it the trick is invalid.
- The operands and the results live in the **same set** (a monoid) — multiplying two powers of
  `x` gives another power of `x`, multiplying two matrices gives a matrix, composing two
  permutations gives a permutation. If combining changes the type, squaring is meaningless.
- There is an **identity element** to seed the accumulator with (`1.0` here, the identity matrix
  for matrix power, the empty string for concatenation). Needing `result` to start somewhere
  neutral is a tell.
- The constraint on `n` is huge while everything else is tiny. When the *only* large number in
  the problem is a repetition count, the answer is almost always logarithmic in it.

## When should I NOT use this pattern?

- When the operation is **not associative** — subtraction, division of the accumulating kind,
  or any step whose result depends on the order of application. Regrouping would change the
  answer.
- When you need **all** intermediate powers `x^1 … x^n`, not just the last one. Then you need
  `n` results and cannot beat `O(n)` output.
- When `n` is small enough that the loop is clearer and the constant factors dominate. At
  `n < 20` the naive loop is fewer multiplications than the squaring version's bookkeeping is
  worth.
- When the operands **grow** with each squaring in a way that makes late multiplications
  dominate everything — for exact big-integer powers, the cost is driven by the size of the
  final number, and the `log n` step count is no longer the story (though squaring is still the
  right method).

## Related pattern

**Matrix exponentiation** is the same algorithm with matrix multiply substituted for float
multiply: it computes the `n`-th Fibonacci number in `O(log n)` and solves any linear
recurrence the same way. **Modular exponentiation** (`pow(a, b, m)`) is this loop with a `% m`
after each multiplication and is the computational core of RSA and Diffie–Hellman. *Super Pow*
(LeetCode 372) is this problem with the exponent handed to you as an array of decimal digits,
which forces you to use `a^(10d + r) = (a^d)^10 · a^r` instead of binary bits. Further afield,
*Sqrt(x)* is the other classic "implement a math built-in" question but is solved by binary
search on the answer rather than by an algebraic identity — a useful contrast when you are
deciding which tool a math problem wants.

---

# 20. Interview Follow-Ups

**"Now do it modulo a large prime."**
Insert `% MOD` after each multiplication: `result = result * base % MOD` and
`base = base * base % MOD`. Same loop, same `O(log n)`. Negative exponents become modular
inverses via Fermat's little theorem (`a^(p-2) mod p`), which is itself another call to this
same function — a satisfying answer to give.

**"Compute the `n`-th Fibonacci number in `O(log n)`."**
Same algorithm over `2×2` matrices: `[[1,1],[1,0]]^n` has `F(n)` in a corner. Replace the scalar
multiply with a matrix multiply and `1.0` with the identity matrix. This is the standard proof
that the pattern is about monoids, not about numbers.

**"What if the exponent arrives as an array of decimal digits, e.g. `[1,2,3]` meaning 123?"**
Binary decomposition is no longer directly available, so decompose in base 10 instead:
`a^(10d + r) = (a^d)^10 · a^r`, applied digit by digit. That is LeetCode 372, *Super Pow*.

**"Can you use fewer multiplications?"**
Sometimes. Binary exponentiation is a heuristic for the shortest addition chain; `x^15` takes 8
multiplications my way and 5 optimally. Windowed (`k`-ary) exponentiation precomputes
`x^1 … x^(2^k − 1)` and consumes `k` bits at a time, which is what production crypto libraries
do. Finding a provably shortest chain is not known to be polynomial.

**"Your loop branches on the exponent's bits — is that a problem for cryptography?"**
Yes. The `if exponent & 1` branch makes the running time depend on the secret exponent, which
is a timing side channel. The fix is a **Montgomery ladder**, which performs the same two
operations every iteration regardless of the bit value, at the cost of doing strictly more
work.

**"How would you get a more accurate answer?"**
For `x > 0` you could compute `exp(n · log x)`, which has a completely different error profile
— one rounding in the log, one in the multiply, one in the exp — but it fails for negative `x`
and loses precision when `n · log x` is large. For guaranteed accuracy you would use extended
precision (double-double, or `decimal`/`mpmath` in Python). Worth knowing that repeated
squaring's worst-case relative error is roughly `n · 2^-53`, because squaring doubles whatever
error is already present — the same order as the naive loop, which surprises people.

**"What if `x` and `n` are both big integers and you need the exact value?"**
The algorithm is unchanged, but the analysis is: the last squaring alone operates on a number
with `Θ(n log x)` bits, so the total cost is dominated by that final multiplication. Python's
`**` already does exactly this.

---

# 21. Alternative Optimal Approach

**Recursive divide and conquer** — the same identity, expressed top-down instead of bottom-up.

```python
class SolutionRecursive:
    def myPow(self, x: float, n: int) -> float:
        if n < 0:
            return self.myPow(1 / x, -n)
        if n == 0:
            return 1.0

        half = self.myPow(x, n // 2)
        if n % 2 == 0:
            return half * half
        return half * half * x
```

The reasoning reads more directly than the iterative version: to compute `x^n`, compute
`x^(n//2)`, square it, and multiply by one extra `x` if `n` was odd. Many people find this
easier to derive under pressure, and it is a perfectly good interview answer.

- **Time:** `O(log n)`. Each call halves `n`, so the depth is `floor(log2 n) + 1` ≤ 32, and each
  frame does `O(1)` work. Note this is the same multiplication count as the iterative form.
- **Space:** `O(log n)` for the call stack — at most ~32 frames here, so harmless in practice,
  but strictly worse than the iterative version's `O(1)`.

**The trap this version invites:** writing
`return self.myPow(x, n // 2) * self.myPow(x, n // 2)` instead of computing `half` once. That
makes the recursion tree branch twice at every level, so it has `Θ(n)` leaves and the whole
`O(log n)` gain evaporates — it is `O(n)` wearing a divide-and-conquer costume. Binding the
result to a variable is the entire difference.

**Which to write.** I lead with the iterative version: it is `O(1)` space, it has no stack to
worry about if the exponent range ever widens, and the "read the bits of `n`" framing generalises
directly to modular and matrix exponentiation. I offer the recursive one as the version that is
easier to *justify* on a whiteboard, and I can convert between them on request — which is a
better demonstration than knowing only one.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Binary exponentiation (repeated squaring) over the bits of the exponent
**Brute Force:** Multiply `x` into an accumulator `|n|` times
**Brute Time:** `O(|n|)` — up to `2.1 × 10^9` multiplications at `n = 2^31 − 1`
**Bottleneck:** The loop advances the exponent by `+1` per multiplication when the operation
supports `×2` per multiplication; it holds `x^(n/2)` and then spends `n/2` more steps reaching
`x^n`, which is one squaring away
**Key Insight:** `x^(2m) = (x^m)²` builds powers of two for one multiplication each, and
`x^(a+b) = x^a·x^b` combines them — so `x^n` is the product of `x^(2^i)` over the set bits of `n`
**Optimal Algorithm:** Normalise sign (`x = 1/x`, `exponent = -n` when `n < 0`); then while
`exponent > 0`: fold `base` into `result` if the low bit is set, square `base`, shift right
**Optimal Time:** `O(log n)` — ≤ 32 iterations, ≤ 62 multiplications
**Optimal Space:** `O(1)` (the recursive form costs `O(log n)` stack)
**Invariant:** `result * base**exponent == b₀**|n|` holds at the top of every iteration, where
`b₀` is the sign-normalised base; on exit `exponent == 0`, so `result` is the answer
**Main Edge Case:** `n = -2^31` — `-n` is not representable in signed 32 bits; safe in Python,
needs a 64-bit counter in C++/Java
**Main Coding Trap:** `result *= base` **before** `base *= base` — squaring first folds in
`x^(2^(i+1))` where the bit called for `x^(2^i)`, and `myPow(2, 10)` returns `1048576`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories and no
implementation files in any language. Searching by problem title, by the LeetCode slug
`powx-n`, by the numeric id `50`, and by the snake-cased filename returned nothing to audit.

If an implementation turns up later, five checks matter: (a) is the accumulation done *before*
the squaring inside the loop; (b) is the negative exponent handled by inverting the **base**
rather than the result, so an underflowed intermediate cannot cause a division by zero; (c) does
`n = -2^31` actually return the right value rather than `1.0`; (d) if it is recursive, is the
half-power bound to a variable rather than recursed twice; and (e) do the accompanying tests
compare floats with a tolerance instead of `==`.
