# Convert the Temperature

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/convert-the-temperature
**Topics:** Math
**Main Pattern:** Direct closed-form formula (no algorithm; floating-point care only)
**CSV Position:** 137
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed one non-negative float `celsius` and must return a two-element list
`[kelvin, fahrenheit]` using two formulas the problem hands us outright:

```
kelvin     = celsius + 273.15
fahrenheit = celsius * 1.80 + 32.00
```

**This problem has no algorithm.** There is nothing to search, nothing to iterate over, no
state to carry. Two arithmetic expressions and a return statement. It would be dishonest to
manufacture a "brute force vs optimal" story out of `c + 273.15`.

What the problem *is* actually testing, and the only thing worth writing down:

- **"Answers within 1e-5 of the actual answer will be accepted."** That sentence exists
  because binary floating point cannot represent `273.15`, `1.80`, or most 2-decimal inputs
  exactly. The judge compares with a tolerance instead of `==`.
- The input is described as *"rounded to two decimal places"* and the expected outputs are
  printed with five decimals (`309.65000`). Those are **display** facts, not instructions.
  The single most common wrong answer here is a candidate who sees five decimals, reaches for
  `round(...)`, picks the wrong number of places, and loses precision the judge then rejects.
- Constraint: `0 <= celsius <= 1000`. Small, bounded, non-negative. It rules out nothing and
  enables nothing — but it does bound the absolute floating-point error, which is the one
  place it matters (section 12).

---

# 2. What Should I Say First in an Interview?

Say it is a formula, say it out loud in one sentence, and then spend your words on the only
real risk — precision. Do not pad an Easy problem with fake analysis; interviewers read that
as not knowing which problems are hard.

> "This one's a direct formula — Kelvin is Celsius plus 273.15 and Fahrenheit is Celsius times
> 1.8 plus 32, and I return both in a list, Kelvin first. There's no data structure and
> nothing to optimise; it's O(1) time and O(1) space. The only thing I want to be careful
> about is floating point. The problem says answers within 1e-5 are accepted, which tells me
> the judge is comparing with a tolerance, not exact equality — so I should just do the
> arithmetic in `float` and return it. I specifically don't want to round to two decimals
> because the input has two decimals: 122.11 Celsius is 251.798 Fahrenheit, and rounding that
> to 251.8 is an error of 0.002, which is two hundred times the tolerance."

---

# 3. Clarifying Questions

Most of the usual questions are already answered by the statement, so asking them wastes the
interviewer's time. The genuinely open ones:

- Do you want the two values in the order `[Kelvin, Fahrenheit]`? (Yes — but confirming the
  order takes two seconds and a swap is the only way to fail this problem on logic.)
- Should I return numbers, or strings formatted to five decimal places? (Numbers. The
  five-decimal output in the examples is the judge's printer, not the required type.)
- Is `float` acceptable, or do you want exact decimal semantics? (Relevant only if this were
  a currency-style problem; here `float` is fine and I would say why.)

**Which constraints decide the approach:** none of them decide an *algorithm* — there is only
one. `0 <= celsius <= 1000` bounds the magnitude of the result to about 1832, which caps the
absolute rounding error of double-precision arithmetic at roughly `1832 * 2^-53 ≈ 2e-13`.
That is the number that makes plain `float` safe against a `1e-5` tolerance, and it is the
only constraint that carries any weight.

---

# 4. What Should I Notice?

### "Answers within 10^-5 of the actual answer will be accepted"

This phrase is the problem. It appears whenever the intended answer is not exactly
representable in binary floating point, and it tells you two things: (a) do not try to hit the
value exactly, and (b) do not *lose* more than 1e-5 of precision on the way out. Both halves
matter. Candidates usually respect (a) and violate (b) by rounding.

### The inputs are given "rounded to two decimal places"

This describes the test data, not a requirement on your output. `122.11` is a legal input;
`122.11 × 1.8 + 32 = 251.798` is the correct output and it has **three** decimals. Fahrenheit
multiplies the input by 1.8, so a 2-decimal input produces a 3-decimal output. Any instinct
to "match the input's precision" is wrong on the second example.

### The expected output is printed as `[309.65000, 97.70000]`

Five zero-padded decimals is just how LeetCode renders float arrays for this problem. It is
not a format you must produce, and it is not a rounding instruction. Return
`[309.65, 97.7]` and it is accepted.

### Both formulas are affine in the input

`k(c) = c + 273.15` and `f(c) = 1.8c + 32`. Each is one add or one multiply-add. There is no
shared subexpression to hoist, no loop, no accumulation, and therefore no error growth: each
output is the result of at most two floating-point operations applied to the input. That is
why the error stays near machine epsilon instead of drifting — and it is why the "compute
Fahrenheit *from* Kelvin" chain (section 21) is a bad idea even though it is algebraically
identical.

---

# 5. Brute-Force Approach

## Intuition

There is no slower correct *algorithm* — you cannot compute `c + 273.15` in more than one
step without inventing busywork. So the honest baseline is the naive **design**: the
heavyweight, defensive version a nervous candidate writes when the five-decimal output makes
them distrust floats. Do the arithmetic in `decimal.Decimal`, which is exact in base 10, then
quantize to five decimal places and convert back to `float`.

This is a real thing people submit, it is accepted by the judge, and comparing it against the
one-liner is the whole lesson of the problem.

## Algorithm

1. Convert `celsius` to a `Decimal` via its `str` (`str(36.5)` gives `'36.5'`, the shortest
   string that round-trips, so this recovers the intended decimal value).
2. Add `Decimal("273.15")` for Kelvin; multiply by `Decimal("1.80")` and add `Decimal("32.00")`
   for Fahrenheit. Both are exact in base-10 arithmetic.
3. Quantize each to five decimal places with an explicit rounding mode.
4. Convert both back to `float` and return them.

## Python Code

```python
from decimal import Decimal, ROUND_HALF_UP
from typing import List


class Solution:
    def convertTemperature(self, celsius: float) -> List[float]:
        exact_celsius = Decimal(str(celsius))
        kelvin = exact_celsius + Decimal("273.15")
        fahrenheit = exact_celsius * Decimal("1.80") + Decimal("32.00")
        five_places = Decimal("0.00001")
        return [
            float(kelvin.quantize(five_places, rounding=ROUND_HALF_UP)),
            float(fahrenheit.quantize(five_places, rounding=ROUND_HALF_UP)),
        ]
```

## Time Complexity

**O(1).** A fixed number of `Decimal` operations on values with at most a handful of
significant digits — no loop, no input-dependent repetition. But the constant is large:
`Decimal` stores digits in a Python object and implements arithmetic in software, so each
operation is one to two orders of magnitude slower than the corresponding hardware `float`
op, and `Decimal(str(celsius))` additionally builds and parses a string.

## Space Complexity

**O(1).** Four `Decimal` objects and a two-element list, none of which scale with anything.

## Why This Approach Is Too Slow / Not Ideal

It is not too *slow* in the complexity sense — this is O(1) either way, and it passes. It is
not ideal for three concrete reasons:

1. **It buys precision that was never needed.** The tolerance is `1e-5`. Double-precision
   arithmetic on these formulas is off by at most about `2.8e-13` across the entire legal
   input range (measured, section 12). Exact decimal arithmetic is roughly eight orders of
   magnitude more precision than the problem asks for.
2. **The quantize step is a new place to be wrong.** You now have to choose five decimal
   places and a rounding mode. Choose *two* places instead — the number the input's phrasing
   nudges you toward — and `122.11` returns `251.8` instead of `251.798`, an error of `0.002`,
   and the submission fails. The safe version introduces the exact failure it was meant to
   prevent.
3. **It signals the wrong instinct in an interview.** Reaching for `Decimal` on a problem
   whose statement already grants a 1e-5 tolerance says you did not read the tolerance or did
   not know what it implies.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Nothing is repeated — that is the point, and saying so is the correct answer rather than a
cop-out. There is no loop to collapse, no recomputed subexpression, no revisited state. The
gap between the baseline and the final answer is not asymptotic; it is **a decision about how
much precision the problem actually requires.**

## What information do I wish I had?

> "I wish I knew whether plain `float` arithmetic can miss the true value by more than
> `1e-5` for any legal input."

If the answer is no, every line of the `Decimal` version is dead weight. That is a question
you can settle with a short numeric argument rather than by defensive coding.

## What data structure or technique provides that?

Not a data structure — an error bound. A Python `float` is an IEEE-754 double with a 53-bit
significand, so any single arithmetic result is within one half-ulp of the exact value, i.e.
a **relative** error of at most `2^-53 ≈ 1.11e-16`. The largest value anywhere in this
computation is `f(1000) = 1832`, so a half-ulp there is about `1832 × 1.11e-16 ≈ 2.0e-13`.
Each output is produced by at most three roundings (representing the input, the multiply, the
add), so the total absolute error is bounded by roughly `6e-13` — about **seven orders of
magnitude inside the 1e-5 tolerance.**

## What complexity does that remove?

Not time complexity — both are O(1). What it removes is **code, an import, and a decision
point**. Ten lines with a rounding mode become two lines with no branches. In an interview
the payoff is the same: you replace defensive machinery with a stated bound, which is the
thing being tested.

---

# 7. Optimal Approach

## Core Idea

Apply both formulas directly in `float` and return the results untouched. Do not round, do
not format, do not chain one conversion through the other.

## Why This Works

The judge accepts anything within `1e-5`, and the error bound derived in section 6 puts
double-precision arithmetic around `1e-13`. Every legal input is a two-decimal value in
`[0, 1000]` — 100,001 possibilities — and the verification script checks **all of them**
against exact decimal arithmetic. The worst observed error is `2.8e-13` for Fahrenheit and
`1.8e-13` for Kelvin.

## Invariant

No special invariant is necessary beyond the algorithm state.

---

# 8. Step-by-Step Optimal Algorithm

1. Compute `kelvin = celsius + 273.15`.
2. Compute `fahrenheit = celsius * 1.80 + 32.00` **from the original `celsius`**, not from
   `kelvin`.
3. Return `[kelvin, fahrenheit]` — Kelvin first.
4. Do not round, truncate, or string-format either value.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def convertTemperature(self, celsius: float) -> List[float]:
        kelvin = celsius + 273.15
        fahrenheit = celsius * 1.80 + 32.00
        return [kelvin, fahrenheit]
```

---

# 10. Optimal Complexity

## Time Complexity

**O(1).** Exactly three floating-point operations (one add, one multiply, one add) plus one
list construction, regardless of the input value. There is no data structure to traverse and
no quantity in the problem that can grow.

## Space Complexity

**O(1).** Two local doubles and the two-element result list. The list is the required output,
not auxiliary space, so the auxiliary cost is genuinely constant.

---

# 11. Why Is This Optimal?

Yes, and the lower-bound argument is trivially available for once. Any correct solution must
read the input at least once and write two output values, so `Ω(1)` work is forced; this
solution does `O(1)` work. There is no room between the two.

The only defensible claim about being *better* than an alternative is the constant factor and
the line count, both of which favour the direct version over the `Decimal` baseline.

---

# 12. Correctness Reasoning

**The formulas are given, so the algebra is not in question.** What has to be argued is that
the floating-point evaluation lands inside the tolerance.

**The error bound.** Let `c` be the exact decimal input and `ĉ` its `float` representation.
Then `|ĉ − c| ≤ |c| · 2^-53 ≤ 1000 · 1.11e-16 ≈ 1.1e-13`. Kelvin is one further addition,
whose result is at most `1273.15`, contributing at most another `1273.15 · 2^-53 ≈ 1.4e-13`.
Fahrenheit costs one multiply and one add on values up to `1832`, contributing at most
`2 × 1832 × 2^-53 ≈ 4.1e-13`. Adding the input's own error, both outputs are within about
`6e-13` of the truth — comfortably inside `1e-5`.

**Verified, not just argued.** The verification script enumerates every legal input
(`c = i/100` for `i` in `0…100000`), computes the exact answer with `Decimal`, and measures
the true error of the `float` version. Result:

```
max float error over all 100001 legal inputs: K=1.819e-13 F=2.801e-13 (tolerance 1e-05)
```

**Why the printed value can still look "wrong".** The returned double is generally *not* the
exact decimal, and Python's `repr` will occasionally show it:

```
0.01   + 273.15 -> 273.15999999999997     (not 273.16)
999.99 + 273.15 -> 1273.1399999999999     (not 1273.14)
751.05 + 273.15 -> 1024.1999999999998     (not 1024.20)
```

Each of these is off by roughly `1e-13`. That is exactly the situation the `1e-5` tolerance
exists to cover, and it is why you must **not** "fix" the display by rounding.

**Why rounding breaks it.** `round(x, 2)` moves the value by up to `0.005`, which is 500×
the tolerance — on example 2 it turns `251.798` into `251.8` and fails. `round(x, 5)` moves it
by at most `5e-6`, which is *inside* the tolerance and therefore still passes — but it is pure
risk with zero benefit, and one keystroke away from the version that fails.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input | `celsius = 0` | Treating 0 as "empty"/falsy and short-circuiting | Returns `[273.15, 32.0]`; no branch on the value exists |
| Maximum input | `celsius = 1000` | Overflow worry (unfounded for doubles) | Returns `[1273.15, 1832.0]`; largest magnitude in play is 1832 |
| Output with more decimals than the input | `celsius = 122.11` | Rounding to 2 dp "to match the input" gives `251.8` | Nothing is rounded, so `251.798` is returned intact |
| Value that is not exactly representable | `celsius = 999.99` | "Fixing" `1273.1399999999999` with `round(x, 2)` | The `1e-13` discrepancy is far inside the `1e-5` tolerance; leave it alone |
| Smallest non-zero step | `celsius = 0.01` | Formatting to 2 dp collapses `32.018` to `32.02` | Returns `[273.15999999999997, 32.018]`, both accepted |
| Return order | any input | Returning `[fahrenheit, kelvin]` | Kelvin is built first and listed first; at `c = 0` the two differ hugely (273.15 vs 32.0), so a swap is caught by the first test |
| Return type | any input | Returning `f"{k:.5f}"` strings to match the printed output | Returns raw `float` values; the five-decimal display is the judge's, not ours |

---

# 14. Dry Run the Optimal Solution

`celsius = 122.11` (the example that punishes rounding):

| Step | Expression | Value returned by Python | Exact decimal value | Error |
| ---- | ---------- | ------------------------ | ------------------- | ----- |
| 1 | `celsius` | `122.11` | 122.11 | ~1e-14 |
| 2 | `celsius + 273.15` | `395.26` | 395.26 | ~1e-13 |
| 3 | `celsius * 1.80` | `219.798` | 219.798 | ~2e-13 |
| 4 | `... + 32.00` | `251.798` | 251.798 | ~2.8e-13 |
| 5 | return | `[395.26, 251.798]` | — | accepted (`< 1e-5`) |

And the same input through the tempting wrong version, `round(x, 2)`:

| Step | Expression | Value | Error vs truth | Verdict |
| ---- | ---------- | ----- | -------------- | ------- |
| 4' | `round(251.798, 2)` | `251.8` | `0.002` | **Wrong Answer** — 200× the tolerance |

---

# 15. How I Would Explain This While Coding

> "Two formulas, straight from the statement. Kelvin is Celsius plus 273.15, Fahrenheit is
> Celsius times 1.8 plus 32 — and I'm computing Fahrenheit from the original Celsius, not from
> the Kelvin I just made, because chaining them adds a subtraction and a rounding step for no
> reason. Return them in a list, Kelvin first. I'm deliberately not rounding: the judge accepts
> anything within 1e-5, and double-precision arithmetic on numbers this small is off by about
> 1e-13, so rounding can only lose precision. That's O(1) time and O(1) space, and there isn't
> a slower version to compare it against."

---

# 16. How I Should Code It in an Interview

1. Read the return type: `List[float]`. Not a tuple, not strings.
2. Write the Kelvin line first so the list order matches the order you wrote them in.
3. Write Fahrenheit **from `celsius`**, not from `kelvin`.
4. Return the list. Stop. Resist adding anything.

The order-of-operations traps that actually bite here:

> **Do not round before returning.** The five-decimal output in the examples is display
> formatting. `round(..., 2)` fails example 2 outright.

> **Do not derive Fahrenheit from Kelvin.** `(kelvin - 273.15) * 1.8 + 32` is algebraically
> identical and numerically worse: it adds a subtraction of two nearby numbers, which is where
> floating point loses the most relative precision. It also breaks silently if you later edit
> the Kelvin line.

> **Do not return strings.** `[f"{kelvin:.5f}", ...]` looks like the expected output and is a
> type error against the judge.

> **Do not add input validation.** `0 <= celsius <= 1000` is guaranteed. Clamping or raising
> on out-of-range input is unreachable code that invites questions you gain nothing by
> answering.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
celsius = 36.50
Expected: [309.65, 97.70]
The happy path from the statement. Catches a swapped return order (309.65 and 97.70 are
nowhere near each other) and any arithmetic typo such as 1.8 vs 8.1 or 273.15 vs 273.51.
```

```text
celsius = 122.11
Expected: [395.26, 251.798]
The rounding trap. Fahrenheit has three decimals here, so any round(x, 2) or "%.2f"
formatting returns 251.8 and fails by 0.002 — 200x the 1e-5 tolerance.
```

```text
celsius = 0
Expected: [273.15, 32.0]
The minimum input, and the clearest swap detector: 273.15 and 32.0 cannot be confused.
Also catches any `if not celsius:` short-circuit that treats 0 as a missing value.
```

```text
celsius = 1000
Expected: [1273.15, 1832.0]
Maximum input. Confirms nothing overflows and that the largest magnitude in the whole
problem (1832) is nowhere near a double's range.
```

```text
celsius = 0.01
Expected: [273.16, 32.018]
Python actually returns 273.15999999999997 for Kelvin. This is the case that tempts you to
"fix" the output with rounding; the 3e-14 discrepancy is 8 orders of magnitude inside the
tolerance and must be left alone.
```

---

# 18. Common Interview Mistakes

- **Rounding to two decimal places** because the input is described that way. This is the one
  mistake that actually fails the judge, and example 2 exposes it immediately.
- **Formatting the output to five decimals as a string.** The `309.65000` in the examples is
  the printer, not the contract.
- **Computing Fahrenheit from Kelvin** instead of from Celsius — algebraically fine, needlessly
  worse numerically, and fragile under later edits.
- **Returning `[fahrenheit, kelvin]`.** The only way to get the logic wrong. Say the order out
  loud as you write the list.
- **Over-engineering with `Decimal`**, which signals you did not register what the `1e-5`
  tolerance was telling you.
- **Spending five minutes on "analysis" of a two-line problem.** Name it as a formula, state
  O(1)/O(1), flag the precision point, and move on. Padding an Easy problem reads as an
  inability to judge difficulty — which is itself a signal interviewers weigh.
- **Comparing floats with `==` in your own test harness** and then "fixing" the solution when
  the comparison fails. The bug is in the test: compare with `abs(a - b) <= 1e-5`.

---

# 19. Pattern Recognition

## Main Pattern

**Direct closed-form formula.** The statement hands you the computation; the work is
transcription plus floating-point discipline.

## What clues should make me think of it?

- The problem statement contains the formula verbatim.
- The output is a fixed-size tuple/list of derived values rather than something selected out
  of the input.
- There is a stated numeric **tolerance** (`1e-5`, `1e-6`, "answers within…"). That phrase is
  the reliable marker for "this is float arithmetic, compare approximately, do not round".
- The constraints bound the input to a small range and there is no `n`.

## When should I NOT use this pattern?

- When the quantity is **money or an exact decimal**. Then `float` is wrong regardless of
  tolerance and `Decimal` / integer cents is the correct tool. The tolerance sentence is what
  tells you which world you are in.
- When the "formula" involves subtracting two nearly equal large numbers, or summing many
  terms. Then error analysis stops being a formality and you need compensated summation
  (Kahan) or a reformulation — e.g. the quadratic formula's catastrophic cancellation.
- When the result must be reported to a fixed number of places as a **string** — that is a
  different requirement and rounding then belongs in the output layer, still not in the
  arithmetic.

## Related pattern

Any problem whose statement ends with *"answers within 10^-5 of the actual answer will be
accepted"* — e.g. *Maximum Average Subarray I* (problem 43 in this list), where the same
discipline applies for a genuinely different reason: there you keep an **integer** running sum
and divide only once at the very end, so that repeated float addition never gets a chance to
accumulate error. Same lesson, harder setting: **push the floating-point step as late as
possible and do it as few times as possible.**

---

# 20. Interview Follow-Ups

**"Return the values rounded to exactly two decimal places as strings."**
Now rounding is the requirement, not a mistake. `[f"{kelvin:.2f}", f"{fahrenheit:.2f}"]`.
Note that `f"{x:.2f}"` uses round-half-to-even on the underlying double, so a value stored
just below `.005` rounds down; if a specific tie-breaking rule is required, do the rounding in
`Decimal` with an explicit `ROUND_HALF_UP`.

**"What if these were currency conversions applied thousands of times to an account balance?"**
Switch to `Decimal` or integer minor units. The argument that made `float` safe here — a fixed
number of operations on a bounded value — collapses once errors accumulate across many
operations, and money additionally requires exact, auditable, reproducible rounding.

**"Convert a million temperatures."**
The per-element cost is already minimal; the win is avoiding per-element Python overhead.
`numpy`: `kelvin = celsius_array + 273.15`, `fahrenheit = celsius_array * 1.8 + 32`, both
vectorised in C over contiguous doubles. Same arithmetic, same error bound, roughly two orders
of magnitude faster in wall-clock terms.

**"Add Rankine, and let the caller pick the units."**
Rankine is `(celsius + 273.15) * 1.8`. The natural refactor is a dict of unit name →
`(scale, offset)` applied as `value * scale + offset`, which keeps every conversion affine and
one operation deep — the property that kept the error small in the first place.

**"Go the other way: Fahrenheit to Celsius."**
`c = (f - 32) / 1.8`. Worth noting that this direction *does* involve subtracting two nearby
numbers when `f ≈ 32`, so relative error is worse near freezing — the concrete reason
section 16 says not to chain conversions.

---

# 21. Alternative Optimal Approach

No alternative worth learning here — there is exactly one formula, and every "variant"
(chaining Fahrenheit through Kelvin, or doing the arithmetic in `Decimal`) is the same
computation with strictly more operations and strictly more ways to go wrong.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Direct closed-form formula; no algorithm
**Brute Force:** None exists — the honest baseline is exact `Decimal` arithmetic plus a
quantize step
**Brute Time:** O(1), but with a `Decimal` constant factor and an extra rounding decision
**Bottleneck:** Not speed — it is deciding how much precision the problem actually needs
**Key Insight:** The `1e-5` tolerance means the judge compares approximately; plain `float`
is off by about `1e-13` here, so rounding can only lose ground
**Optimal Algorithm:** `return [celsius + 273.15, celsius * 1.80 + 32.00]`
**Optimal Time:** O(1) — three floating-point operations
**Optimal Space:** O(1)
**Invariant:** None
**Main Edge Case:** `celsius = 122.11` → Fahrenheit is `251.798`, three decimals, so any
2-dp rounding fails
**Main Coding Trap:** Rounding or string-formatting the result to match the `309.65000`
display in the examples

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories and no code of
any language. A search by problem title, LeetCode slug (`convert-the-temperature`), normalised
filename and containing folder returned nothing.

If an implementation shows up later, there is really only one thing to check: does it return
the raw `float` results, or does it round/format them? Anything containing `round(`, `%.2f`,
`f"{...:.2f}"` or a `str()` on the outputs should be treated as suspect and run against
`celsius = 122.11`, whose true Fahrenheit value is `251.798`. Second check: `[kelvin,
fahrenheit]` order, verified with `celsius = 0`.
