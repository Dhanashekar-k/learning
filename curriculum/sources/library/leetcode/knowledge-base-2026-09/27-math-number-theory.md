# 27 — Math & Number Theory

> Math problems are the ones where **the brute force is obvious and the constraint says it
> won't run.** `n <= 10**9` with a single number as input is not a hint that you need a clever
> data structure — it is a hint that the answer has a *formula*, or that the search space
> collapses under a divisibility / modular / logarithmic argument.
>
> This file is organised around that move: **replace an O(n) walk over the values with an
> O(√n), O(log n) or O(1) argument about the values.**
>
> Everything below was executed. Measured numbers are labelled *measured*.

---

## Recognition card

**Structure in one line:** integers with structure — divisibility, primality, residues,
counts — where the answer follows from an arithmetic identity instead of an enumeration.

**The invariant (the one that recurs):** *a quantity you can compute cheaply is preserved by
the operation you are asked about.* Euclid preserves the common-divisor set. Modular
arithmetic preserves residues under `+ - *`. Binary exponentiation preserves `result · base^e`.
Every pattern here is "find the preserved quantity, then jump".

**Signals in the problem statement**

| Literal phrase | Go to |
|---|---|
| "divisible by", "multiple of", "common divisor", "reduce the fraction" | GCD (Pattern 1) |
| "prime", "prime factors", "count primes up to n", "distinct factors" | Sieve (Pattern 2) |
| "return the answer modulo 10^9 + 7" | Modular arithmetic (Pattern 3) |
| "how many ways", "number of paths", "choose k of n", "distinct arrangements" | Counting (Pattern 4) |
| `n <= 10**9` or `10**18` with a *recurrence* | Fast exponentiation (Pattern 5) |
| "reverse the digits", "palindrome number", "base k", "digit sum" | Digits (Pattern 6) |
| "points", "rectangle", "area", "collinear" | Geometry (Pattern 7) |
| "32-bit signed integer", "without converting to string", "integer square root" | Exactness (Pattern 8) |
| "pick at random", "uniformly", "unknown length stream" | Sampling (Pattern 9) |

**Anti-signals**

| Looks like math | Actually is |
|---|---|
| "minimum number of coins" with arbitrary coin values | **Unbounded knapsack DP** → file 25. Greedy on coins is wrong for `[1,3,4]`, target 6. |
| "count subarrays whose sum is divisible by k" | **Prefix sums + hash map on residues** → files 04, 07. The modular part is one line. |
| "single number that appears once" | **XOR** → file 26, not number theory. |
| "nth ugly number" (LC 264, factors 2/3/5 only) | **Heap / 3-pointer DP**. LC 1201 with the same name *is* inclusion–exclusion; they are different problems. |
| "power of two" | **Bit trick** `n > 0 and n & (n-1) == 0` → file 26. |
| "largest rectangle in histogram" | **Monotonic stack** → file 11. "Rectangle" is not geometry here. |

**Cost table**

| Operation | Cost | Reason |
|---|---|---|
| `math.gcd(a, b)` | O(log min(a,b)) | each step at least halves the smaller argument every *two* steps |
| Primality by trial division | O(√n) | a composite has a factor ≤ √n, so stopping there is complete |
| Sieve of Eratosthenes to n | O(n log log n) | total marks = n·Σ_{p ≤ √n} 1/p, and Σ 1/p ~ ln ln n |
| Linear sieve to n | O(n) | every composite is marked exactly once, by its smallest prime factor |
| Factorise with an SPF table | O(log n) | each division removes ≥ one factor of 2, so ≤ log₂ n divisions |
| `pow(a, b, m)` | O(log b) multiplications | b halves each step (binary expansion) |
| `(a ** b) % m` | catastrophic | builds the full integer first — *measured*: 144 ms and 809,152 digits vs 0.002 ms |
| Modular inverse `pow(a, -1, m)` | O(log m) | extended Euclid, same recursion depth as gcd |
| nCr from factorial tables | O(1) after O(n) precompute | one multiply + two table lookups |
| Matrix power (k×k) to the nth | O(k³ log n) | log n squarings, each a k³ multiply |
| `math.isqrt(n)` | O(M(log n)) exact | integer Newton; never touches a float |

**Template skeleton** — the shape shared by nearly everything in this file:

```python
import math
MOD = 10**9 + 7

def solve(n):
    # 1. Is the answer a formula?          -> closed form, O(1)
    # 2. Does it depend only on n mod k?   -> residue argument
    # 3. Does the search space have a
    #    multiplicative / divisor structure? -> O(sqrt(n)) or a sieve
    # 4. Is there a linear recurrence?     -> matrix power, O(log n)
    ans = 1
    for base, exp in factor_pairs(n):     # or a sieve, or a gcd loop
        ans = ans * pow(base, exp, MOD) % MOD   # reduce at EVERY step
    return ans % MOD
```

---

## Trick index

Scan this when stuck. Each line is a **move**, phrased so that the cue fires the move.

1. **Replace `(a, b)` with `(b, a % b)` until the second is 0, then return the first** — reach
   for it when the answer must divide several given numbers at once.
2. **Fold `math.gcd` over an array and `break` the moment the running gcd hits 1** — reach for
   it for "can these all be split into equal groups of size ≥ 2" (LC 914); 1 is absorbing, so
   every later step is wasted work.
3. **Take the gcd of the two *lengths*** — reach for it when one repeating unit has to tile two
   different things: strings, periods, two cycles that meet again, a laser bouncing in a box.
4. **Test `str1 + str2 == str2 + str1` before computing anything** — reach for it when asked
   whether a common repeating base *exists* at all; it is a one-line certificate (LC 1071).
5. **Write lcm as `a // gcd(a, b) * b`, dividing first** — reach for it every single time you
   write an lcm, so no intermediate ever exceeds the answer; the habit is what survives a port
   to C++/Java.
6. **Answer "can I measure exactly `t`?" with `t % gcd(x, y) == 0 and t <= x + y`** — reach for
   it (Bézout) the moment you are about to BFS over jug or step states (LC 365).
7. **Key a hash map on the reduced direction `(dy // g, dx // g)` with a normalised sign** —
   reach for it for "how many points lie on one line" (LC 149); float slopes lose vertical
   lines and collide.
8. **Stop trial division at `f*f <= n`** — reach for it for *one* primality or factorisation
   question; a composite must have a factor ≤ √n, so finding none is a proof, not a heuristic.
9. **Step the trial divisor by 2 after handling `d = 2`, and take the `if n > 1` leftover** —
   reach for it in every hand-rolled `factorize`; without the leftover, `factorize(14)`
   silently loses the 7.
10. **Sieve into a `bytearray`, outer loop to `math.isqrt(n)`, strike from `i*i` by slice
    assignment `is_comp[i*i::i] = b"\x01" * count`** — reach for it when you need primality for
    *many* values in a contiguous range up to ~10⁶–10⁷; the slice runs the inner loop in C.
11. **Build a smallest-prime-factor table** — reach for it when you must factorise many numbers
    ≤ n; each factorisation drops from O(√n) trial division to O(log n) divisions.
12. **Sieve to `√R`, then strike a window offset by `L`** — reach for it (segmented sieve) when
    the range is `[L, R]` with `R` around 10¹² but `R − L ≤ 10⁶`.
13. **Generate the candidates and test each, instead of sieving** — reach for it when the
    candidates are *sparse* in a huge range (prime palindromes below 10⁸, LC 866); a sieve
    there is a MemoryError, not a slow answer.
14. **Deterministic Miller–Rabin with witnesses `{2,3,5,7,11,13,17,19,23,29,31,37}`** — reach
    for it for the primality of a single huge number; it is exact below 3.3·10²⁴.
15. **Read the divisor count off the factorisation as `∏(e_i + 1)`** (sum of divisors
    `∏(p^(e+1) − 1)/(p − 1)`) — reach for it for "number of divisors" instead of a loop to n.
16. **Compute `φ(n) = n·∏(1 − 1/p)` from the factorisation** — reach for it when you need an
    inverse under a *composite* modulus: `a⁻¹ ≡ a^(φ(m) − 1)` whenever `gcd(a, m) = 1`.
17. **Strip factors of 4, then test `n % 8 == 7`** — reach for it on "fewest perfect squares"
    (LC 279) *after* you have offered the DP; Legendre turns O(n√n) into O(√n).
18. **Write `pow(a, b, m)` — three arguments, never `a ** b` then `% m`** — reach for it the
    instant an exponent depends on the input; *measured* at `b = 10⁵`, 0.002 ms against 144 ms
    and an 809,152-digit intermediate.
19. **Reduce with `% MOD` immediately after every multiply, inside the loop** — reach for it in
    every modular accumulation; deferring turns machine multiplies into big-int multiplies, and
    is outright wrong outside Python.
20. **Turn division into `* pow(b, MOD - 2, MOD)`** — reach for it (Fermat) the moment a
    modular formula divides: averages, probabilities, `n!/(k!(n−k)!)`.
21. **Use `pow(b, -1, m)` instead when the modulus may not be prime** — reach for it whenever
    you are not certain `m` is prime; Fermat on `m = 9` returns 2 as the inverse of 2, silently.
22. **Reduce exponents mod `m − 1`, never mod `m`** — reach for it when the exponent is itself
    huge; exponents live mod `φ(m)`, and folding by `m` turns `2^7 ≡ 2` into `2^0 = 1`.
23. **Build the O(n) inverse table `inv[i] = −⌊m/i⌋ · inv[m % i] mod m`** — reach for it when
    you need *every* inverse `1⁻¹ … n⁻¹`, instead of n separate calls to `pow`.
24. **Combine two congruences with CRT** — reach for it when the answer is pinned mod `m₁` and
    mod `m₂`; the combined modulus is `lcm(m₁, m₂)`, and inconsistency shows up as
    `(r₂ − r₁) % gcd(m₁, m₂) != 0`.
25. **Return "the answer as a fraction `p/q` mod 10⁹+7" as `p * pow(q, MOD-2, MOD) % MOD`** —
    reach for it in probability and expected-value problems; naming the convention aloud is
    half the credit.
26. **Find a bijection to something you already know how to count** — reach for it on every
    "how many ways"; the count is only as hard as the object you map onto.
27. **Precompute factorials and inverse factorials with ONE modpow, then walk down with
    `inv_f[i-1] = inv_f[i] * i`** — reach for it when many `C(n, r)` are needed under a prime
    modulus; each query is then two lookups and two multiplies.
28. **Walk a single Pascal row multiplicatively: `row[i] = row[i-1] * (n - i + 1) // i`** —
    reach for it when one row is wanted in O(k) space with no factorials; the `//` is exact at
    every step.
29. **Count with stars and bars: `C(total + bins − 1, bins − 1)`, or `C(total − 1, bins − 1)`
    when every part must be ≥ 1** — reach for it for "split `total` into `bins` ordered parts".
30. **Alternate signs over subsets (inclusion–exclusion)** — reach for it on "divisible by
    **any** of", "**at least one** of", "**none** of", when the number of conditions is small
    enough that `2^k` subsets is affordable.
31. **Build the inclusion–exclusion intersections with `lcm`, never with products** — reach for
    it every time; on `(a,b,c) = (2,4,6)` and `x = 12`, products give 9 where the answer is 6.
32. **Binary-search the answer on top of an inclusion–exclusion count** — reach for it for "the
    n-th number divisible by a, b or c" (LC 1201); the count is monotone in x, which is the
    entire precondition.
33. **Count the complement — total minus bad** — reach for it when the forbidden
    configurations are far easier to describe than the allowed ones; this is where negative
    modular intermediates appear.
34. **Divide the binomial by `n + 1` (Catalan)** — reach for it for BSTs, balanced parentheses
    and non-crossing structures; a plain `C(2n, n)` is wrong by exactly that factor.
35. **Use `math.comb`, never `factorial(n) / (factorial(r) * factorial(n-r))`** — reach for it
    always; at `n = 70, r = 35` the float route is wrong from the 13th digit on.
36. **Walk the bits of the exponent: square the base every step, multiply into the result on a
    1 bit** — reach for it whenever "apply the same step `n` times" appears and the step is
    associative; associativity is the *only* requirement.
37. **Raise the transition matrix to the nth power** — reach for it when a linear recurrence
    with constant coefficients and few terms is evaluated at an enormous index (`n ≤ 10¹⁸`).
38. **Raise the adjacency matrix to the kth power** — reach for it for "number of walks or
    paths of length exactly k" in a graph.
39. **Look up the Pisano period; do not fold the index by the modulus** — reach for it whenever
    you are tempted to write `F(n % m)`; for `m = 10` the period is 60, not 10.
40. **Pop digits with `divmod(n, b)` and push with `r = r * b + d`** — reach for it when the
    input is a single integer and the question is about its *representation*.
41. **Remember a digit loop is O(log n), not O(n)** — reach for it when an `n ≤ 10⁹` constraint
    tempts you to reject a digit loop; `digit_sum(10¹⁸)` takes 19 iterations.
42. **Reverse only half the digits and stop at `n > half`** — reach for it for "palindrome
    number without converting to a string"; it never builds the full reversal, so it cannot
    overflow.
43. **Test the overflow *before* the push: `r > (INT_MAX - d) // 10`** — reach for it whenever
    a statement specifies 32-bit behaviour; every value in that test is already in range.
44. **Return the digital root as `1 + (n - 1) % 9`** — reach for it for repeated digit sums and
    for divisibility by 3 or 9, since `n ≡ digit_sum(n) (mod 9)`.
45. **Detect the cycle instead of bounding the iteration count** — reach for it when a map on
    digits is iterated (LC 202); the value range is bounded by pigeonhole, so Floyd's
    tortoise-and-hare gives genuine O(1) space.
46. **Use the integer cross product as the orientation test** — reach for it for left/right
    turn, collinearity and triangle area; on integer input it is exact, so no epsilon is ever
    needed.
47. **Keep the shoelace sum doubled and integral, dividing by 2 only at the very end** — reach
    for it for any polygon area, and take `% n` on the wrap-around edge (the missing-wrap bug
    is invisible on any polygon touching the origin).
48. **Test axis-aligned rectangles per axis with strict `<`** — reach for it for "do these
    overlap"; `<=` counts a shared edge as overlap, which is usually not what is meant.
49. **Add the collinear / on-segment cases to a straddle test** — reach for it for segment
    intersection; the straddle test alone returns False for T-junctions and collinear overlap.
50. **Call `math.isqrt(n)`, never `int(n ** 0.5)`** — reach for it for every integer square
    root; at `n = 4503599761588224` the float route returns a value whose square *exceeds* n,
    and at `10**400` it raises `OverflowError`.
51. **Write `a // b`, never `int(a / b)`** — reach for it for every integer division;
    `int(10**18 / 3)` is wrong by 21, and the two disagree on sign for negatives.
52. **Compare floats with `math.isclose`, adding `abs_tol` when either side can be zero** —
    reach for it before any `==` on a float; the default tolerance is *relative*, so it always
    fails against 0.
53. **Compare `a/b` with `c/d` as `a*d` versus `c*b`** — reach for it when ratios must be
    ordered exactly; Python's big ints make the cross-multiplication free.
54. **Bias the midpoint upward, `mid = (lo + hi + 1) // 2`, when the true branch keeps `mid`**
    — reach for it in every "find the last true" binary search; without the `+1` the loop hangs
    at `hi == lo + 1`.
55. **Write the 32-bit clamp yourself** — reach for it whenever the statement says "32-bit
    signed integer"; Python will not overflow for you, so the bug becomes a *missing check*
    rather than a wrong number.
56. **Build prefix sums once and query with `bisect_right` on `randrange(total)`** — reach for
    it for "pick an index with probability proportional to its weight"; and pin the pairing out
    loud, because `bisect_left` with a 0-based target gives `P(0) = 0.5` where the truth is
    0.25.
57. **Keep one candidate and replace it with probability `1/i` (reservoir sampling)** — reach
    for it on "stream", "unknown length", "traverse the list only once", "O(1) extra space";
    for k samples, fill k first, then overwrite a random incumbent with probability `k/(i+1)`.
58. **Build a bigger uniform range and reject the tail** — reach for it for `rand10()` from
    `rand7()`, and for "pick at random but not blacklisted"; no arithmetic on a single
    `rand7()` can be uniform on 10 values.
59. **Swap with `randrange(i + 1)`, not `randrange(n)`, in Fisher–Yates** — reach for it in
    every shuffle; `nⁿ` equally likely execution paths cannot map uniformly onto `n!`
    permutations.
60. **Verify a sampler over 10⁵+ trials against the target frequencies** — reach for it before
    claiming any randomised routine is uniform; a single call proves nothing.

---

# Pattern 1 — Divisibility and the GCD engine

## 1. Intuition, no code

Take the set of all numbers that divide **both** `a` and `b`. Call it `D(a, b)`. The gcd is
just `max D(a, b)`.

Now subtract: if `d` divides `a` and `d` divides `b`, then `d` divides `a - b`. And if `d`
divides `b` and `a - b`, it divides `a` too. So **`D(a, b)` and `D(b, a-b)` are the same
set** — not merely the same maximum, the identical set. You may replace the pair `(a, b)`
with `(b, a-b)` and lose nothing.

Subtracting `b` from `a` over and over until `a < b` is exactly `a mod b`. So the whole
algorithm is: *keep replacing the larger number by its remainder against the smaller, until
one of them is 0. The other one is the answer* — because `D(a, 0)` is "everything that
divides `a`", whose max is `a`.

That is the entire idea. The picture: two rulers of length `a` and `b`; you repeatedly lay the
short one against the long one and keep only the leftover. The finest tick mark that measures
both never changes.

**Extended Euclid** does the same walk while carrying a receipt. At every stage it keeps `x`
and `y` such that `a·x + b·y` equals the current remainder. When the remainder reaches the
gcd, the receipt says how to write the gcd as an integer combination of the originals —
**Bézout's identity**: `gcd(a,b) = a·x + b·y` always has an integer solution.

That receipt is what makes modular inverses possible: `a·x + m·y = 1` reduced mod `m` says
`a·x ≡ 1 (mod m)`, so `x` is `a⁻¹`.

## 2. Recognition — how to spot it in an unseen problem

The pattern is legal when the quantity you are asked about is **invariant under subtracting
one input from another**. Concretely, look for:

- The answer must **divide** several given numbers, or be divided by them.
- The problem asks for the **largest common** something — a common group size, a common tile,
  a common period, a repeating unit.
- Something is **periodic with two different periods** at once (then it is periodic with
  their gcd).
- Fractions that must be in **lowest terms**.
- Two moving objects that meet again — first meeting is at `lcm`, cycle structure is `gcd`.

**Where it looks applicable and is not:** *LC 858 Mirror Reflection* looks like an lcm/gcd
problem (a laser bouncing in a square, meeting corners) — and gcd *is* used to reduce `p/q` —
but the answer depends on the **parities** of `p/g` and `q/g`, not on the gcd itself. Getting
the gcd is step zero; the reasoning is a parity case analysis. Reaching for gcd and stopping
gets you nothing.

Second non-example: *LC 365 Water and Jug Problem* is genuinely Bézout (`target` is reachable
iff `target % gcd(x, y) == 0` and `target <= x + y`) — but people reach for BFS over states,
which passes and teaches nothing. Recognising Bézout turns a search into one line.

## 3. Minimal template, derived from the invariant

**Invariant:** `D(a, b)` — the set of common divisors — is unchanged by `(a, b) → (b, a mod b)`.

Derivation, line by line:

- We need a **loop that shrinks something**. `a mod b < b`, so the second component strictly
  decreases and is a non-negative integer. It must reach 0 in finitely many steps. That gives
  `while b:` — the loop condition is "the second component is not yet the terminal 0", not an
  index bound.
- Inside, the invariant says the new pair is `(b, a % b)`. In Python that is one simultaneous
  assignment; writing it in two statements requires a temporary, and forgetting the temporary
  is the classic bug.
- On exit `b == 0`, and `D(a, 0)` = divisors of `a`, whose max is `a`. So **return `a`**, not
  `b`. Returning `b` returns 0 — a real and common slip.
- No `abs`, no swap, no `if a < b`: if `a < b` then `a % b == a`, so the first iteration
  swaps them for free.

```python
def gcd(a, b):
    while b:
        a, b = b, a % b        # invariant: D(a,b) unchanged; second arg strictly decreases
    return a                   # b == 0, and D(a,0) = divisors of a

def lcm(a, b):
    return a // gcd(a, b) * b  # divide FIRST — see mistake 3
```

**Extended Euclid.** Same recursion, carrying the receipt. Suppose the recursive call gives
`b·x₁ + (a mod b)·y₁ = g`. Substitute `a mod b = a − ⌊a/b⌋·b`:

```
b·x₁ + (a − ⌊a/b⌋·b)·y₁ = a·y₁ + b·(x₁ − ⌊a/b⌋·y₁) = g
```

so the coefficients for `(a, b)` are `x = y₁`, `y = x₁ − ⌊a/b⌋·y₁`. The code is that algebra
transcribed — nothing to memorise:

```python
def ext_gcd(a, b):
    """Return (g, x, y) with a*x + b*y == g == gcd(a, b)."""
    if b == 0:
        return (a, 1, 0)                       # a*1 + 0*0 = a
    g, x1, y1 = ext_gcd(b, a % b)
    return (g, y1, x1 - (a // b) * y1)         # the substitution above

def mod_inverse_ext(a, m):
    g, x, _ = ext_gcd(a % m, m)
    return None if g != 1 else x % m           # inverse exists iff gcd(a, m) == 1
```

Verified against `math.gcd` and Bézout's identity on 3,000 random pairs, and
`mod_inverse_ext` against brute-force search mod 13 and against `pow(a, m-2, m)`.

**In an interview, use the standard library.** `math.gcd(a, b)` (variadic since 3.9:
`math.gcd(12, 18, 30) == 6`), `math.lcm(4, 6, 10) == 60`, and `pow(a, -1, m)` for the
inverse (3.8+). Write Euclid only if asked to, or to prove you know it.

## 4. Worked example — LC 1071 Greatest Common Divisor of Strings

**a. Statement.** For strings `s` and `t`, say `t` **divides** `s` if `s == t + t + ... + t`
for some count ≥ 1. Given `str1` and `str2`, return the **largest** string that divides both,
or `""`. Constraints: `1 <= len <= 1000`, uppercase English letters only.

**Thought process — what actually goes through your head, in order:**

1. *The word "divides" is doing arithmetic on strings.* The statement literally defines
   divisibility by repeated concatenation, and asks for the **largest** common one. "Largest
   common X" is the gcd signal. What it rules out: this is not a substring or subsequence
   question — `t` must tile `s` end to end with nothing left over, so the *lengths* are already
   constrained before I look at a single character. And `len ≤ 1000` tells me brute force will
   pass, so the constraint is not forcing my hand; if I want the structure I have to go
   looking for it.
2. *First idea: try every prefix of the shorter string as the base, longest first.* Tempting
   because the answer is obviously a prefix of `str1`, and 1000 candidates × 2000 characters is
   only ~2·10⁶ operations. **I reject it not on speed but on ignorance:** it gives me no answer
   to "why does the answer have the length it has", so I cannot shorten the candidate list, and
   I would be unable to say anything if the interviewer raised the limit to 10⁶.
3. *Second idea: constrain the length first.* If `t` tiles `str1` then `len(t)` divides `m`;
   if it tiles `str2` then it divides `n`. So the answer's length divides **both**, hence
   divides `gcd(m, n)` — and if any common base exists, the one of length exactly `gcd(m, n)`
   is the largest. That collapses 1000 candidates to one. What I still owe is a check that a
   common base exists at all: `"ABAB"` and `"ABBA"` have compatible lengths and no common base.
4. *The pattern becomes visible at "the answer's length divides both lengths"* — the literal
   Pattern 1 cue, "the answer must divide several given numbers". The existence check falls out
   of the same engine: stripping the shorter string off the front of the longer is Euclid's
   subtraction step performed on the strings themselves, and the condition that makes the strip
   legal at every stage is `str1 + str2 == str2 + str1`. One comparison, one `math.gcd`, done.

**b. Brute force.** Try every prefix of the shorter string as the candidate base; check it
tiles both. O(min(m,n)) candidates × O(m+n) to build and compare each → **O((m+n)·min(m,n))**,
about 2·10⁶ character operations at the limit. It passes, but it doesn't explain anything.

**c. The key observation.** *Divisibility of strings behaves exactly like divisibility of
their lengths.* If a base `t` tiles both, then `len(t)` divides both lengths, so the answer's
length divides `gcd(m, n)`. And there is a one-line certificate that a common base exists at
all:

> A common base exists **iff** `str1 + str2 == str2 + str1`.

**d. Derivation.** The "only if" direction is trivial: if `str1 = tᵖ` and `str2 = tᵍ` then both
concatenations equal `t^(p+q)`.

The "if" direction *is Euclid*. Assume the concatenations commute and WLOG `len(str1) ≥
len(str2)`. Since `str1 + str2` and `str2 + str1` are equal and both start with `str2` (the
second obviously; the first because its length-`len(str2)` prefix is the same character
sequence), `str2` is a prefix of `str1`. Write `str1 = str2 + rest`. Cancel `str2` from the
front of both sides of `str1 + str2 == str2 + str1` and you get `rest + str2 == str2 + rest`
— the same hypothesis, on a strictly shorter pair. Recurse. The base case is one string empty,
where the other is the common base. **The lengths in this recursion are exactly Euclid's
sequence**, so the base has length `gcd(m, n)`.

That gives both the check and the answer's length, so the answer is the first `gcd(m,n)`
characters of `str1`.

**e. Dry run** — `str1 = "ABABAB"`, `str2 = "ABAB"`, running the recursion explicitly:

| call | s1 | s2 | (len₁, len₂) | action |
|---|---|---|---|---|
| 1 | `ABABAB` | `ABAB` | (6, 4) | s1 starts with s2 → strip prefix |
| 2 | `AB` | `ABAB` | (2, 4) | shorter first → swap |
| 3 | `ABAB` | `AB` | (4, 2) | strip prefix |
| 4 | `AB` | `AB` | (2, 2) | strip prefix |
| 5 | `""` | `AB` | (0, 2) | swap |
| 6 | `AB` | `""` | (2, 0) | s2 empty → **return `"AB"`** |

Length column: 6,4 → 4,2 → 2,0. That is `gcd(6,4) = 2`, step for step. And
`"ABABAB"[:2] == "AB"`. Both routes agree — checked on 20,000 random pairs over the alphabet
`{A,B}`.

**f. Code** (executed; agrees with an exhaustive prefix search on 4,000 random pairs):

```python
import math

def gcdOfStrings(str1: str, str2: str) -> str:
    if str1 + str2 != str2 + str1:          # no common base exists
        return ""
    return str1[: math.gcd(len(str1), len(str2))]
```

**g. Complexity.** Time **O(m + n)** — one concatenation and comparison of two strings of
length `m+n` (C-level memcmp), plus `math.gcd` on integers ≤ 1000, which is O(log 1000) ≈ 10
steps and negligible. Space **O(m + n)** for the two temporary concatenations; O(1) extra if
you compare with the recursion of part (d) instead.

## 5. Correctness / invariant proof

**Claim: `gcd(a, b) = gcd(b, a mod b)` for `b > 0`.**

Let `q = ⌊a/b⌋` and `r = a − qb`, so `a = qb + r`.

- If `d | a` and `d | b`, then `d | (a − qb) = r`. So `d` is a common divisor of `b` and `r`.
- If `d | b` and `d | r`, then `d | (qb + r) = a`. So `d` is a common divisor of `a` and `b`.

The two sets of common divisors are therefore **equal**, so their maxima are equal. ∎

**Termination.** `0 ≤ r < b`, so the second argument strictly decreases within the
non-negative integers; a strictly decreasing sequence of non-negative integers is finite.

**Speed.** Two consecutive steps at least halve the first argument: if `b ≤ a/2` then
`a mod b < b ≤ a/2`; if `b > a/2` then `a mod b = a − b < a/2`. So the number of steps is
O(log min(a,b)). Lamé's theorem sharpens this: the step count never exceeds 5× the number of
decimal digits of the smaller input, and the **worst case is consecutive Fibonacci numbers**.

*Measured*: `gcd(F(k+1), F(k))` takes exactly `k−1` steps, and an exhaustive search over
**all** pairs ≤ F(k) confirms `k−1` is the maximum over that whole range — Fibonacci really is
extremal, not just bad. `gcd(832040, 514229)` (both 6-digit) takes **28** steps; over 200,000
random pairs below 10⁶ the largest ratio of steps to decimal digits was **4.25**, under
Lamé's bound of 5.

**Why the extended version's receipt is correct** — induction on the recursion depth. Base:
`ext_gcd(a, 0) = (a, 1, 0)` and `a·1 + 0·0 = a = gcd(a, 0)`. Step: assume the recursive call
returns a valid receipt for `(b, a mod b)`; the substitution in part 3 is an identity, so the
returned triple is a valid receipt for `(a, b)`. ∎

## 6. Common mistakes, with concrete counterexamples

**M1 — returning `b` instead of `a`.**
```python
while b: a, b = b, a % b
return b        # WRONG
```
`gcd(12, 18)` → returns **0**, correct answer **6**. Every call returns 0.

**M2 — recursing without the base case at `b == 0`.**
```python
def gcd(a, b): return gcd(b, a % b)     # WRONG
```
`gcd(12, 18)` → `ZeroDivisionError: integer division or modulo by zero`, because the pair
reaches `(6, 0)` and the next call computes `6 % 0`.

**M3 — `a * b // gcd(a, b)` instead of `a // gcd(a, b) * b`.** Mathematically identical, and
in Python it is also *numerically* identical because ints are unbounded — but in C++/Java it
overflows. `a = b = 10**18`: `a * b` is a 37-digit number. In Python that's merely slow (big
multiply); in `long long` it silently wraps and `lcm` returns garbage. Dividing first keeps
every intermediate ≤ `max(a, b) · b / gcd`, which is the answer itself. **Write it the safe
way regardless** — the habit is what an interviewer is watching for.

**M4 — `gcd(0, 0)`.** `math.gcd(0, 0) == 0`. That is the right convention (every integer
divides 0, so there is no maximum; 0 is the *identity* for gcd). But `lcm(0, x)` divides by
zero. Guard the all-zeros case explicitly when the input can be empty or all-zero.

**M5 — reducing a list with `math.gcd` and forgetting the early exit.** `reduce(math.gcd,
counts)` on 10⁵ numbers is fine, but once the running gcd hits 1 it can never leave 1; in a
tight loop, `break` there. Not a correctness bug, a wasted-work bug that interviewers notice.

**M6 — assuming `gcd(a, b) * lcm(a, b) == a * b` for more than two numbers.** True for two.
**False for three:** `a, b, c = 2, 3, 4` → `gcd = 1`, `lcm = 12`, product of the identity's two
sides is `12`, but `a·b·c = 24`. There is no three-argument analogue.

## 7. Interview variations

- **gcd of an array** — `functools.reduce(math.gcd, arr)`, or `math.gcd(*arr)`. O(n log M).
- **lcm of an array** — same fold with `math.lcm`; watch that it can grow enormous (`lcm` of
  1..40 has 17 digits). If the answer is asked mod p, you *cannot* fold with mod — take the
  max exponent of each prime instead.
- **"Can I measure exactly `t` litres with jugs `x` and `y`?"** (LC 365) — Bézout:
  `t % gcd(x,y) == 0 and t <= x + y`.
- **"Simplify the fraction"** — divide both by `math.gcd(num, den)`, then fix the sign so the
  denominator is positive.
- **Count coprime pairs** — Möbius / inclusion–exclusion over divisors, not pairwise gcd.
- **LC 914 X of a Kind in a Deck of Cards** — the same fold, with the recognition step being
  the whole problem: you may split into groups of size `X ≥ 2` iff `X` divides *every* count,
  i.e. iff `gcd` of all counts is ≥ 2.

```python
from collections import Counter
from functools import reduce
import math

def hasGroupsSizeX(deck) -> bool:
    return reduce(math.gcd, Counter(deck).values()) >= 2
```
`[1,2,3,4,4,3,2,1]` → counts `{1:2,2:2,3:2,4:2}`, gcd 2 → `True`.
`[1,1,1,2,2,2,3,3]` → counts `3,3,2`, gcd 1 → `False`.
Time **O(n + u log M)** where `u` is the number of distinct cards — one pass to count, then
one gcd per distinct value. Space O(u).

## 8. Practice — no solutions

**Entry ticket**
- 1979. Find Greatest Common Divisor of Array
- 2413. Smallest Even Multiple
- 914. X of a Kind in a Deck of Cards

**Core**
- 1071. Greatest Common Divisor of Strings
- 365. Water and Jug Problem
- 2001. Number of Pairs of Interchangeable Rectangles
- 1250. Check If It Is a Good Array
- 858. Mirror Reflection

**Stretch**
- 2447. Number of Subarrays With GCD Equal to K
- 1447. Simplified Fractions
- 2183. Count Array Pairs Divisible by K

---

# Pattern 2 — Primes: trial division, sieves, and factorisation

## 1. Intuition, no code

Two completely different questions hide under the word "prime", and they want different tools.

**"Is this one number prime?"** — write `n = a · b` with `a ≤ b`. Then `a² ≤ a·b = n`, so
`a ≤ √n`. Any composite therefore has a divisor at or below `√n`. Checking `2 … ⌊√n⌋` and
finding nothing is a **complete** proof of primality, not a heuristic. That is the whole
justification for the `while f*f <= n` loop.

**"Which of the first n numbers are prime?"** — asking the question above n times costs
n·√n. Instead invert it: rather than asking each number "who divides you?", have each prime
walk forward and *cross out its own multiples*. Every composite gets crossed out by every
prime that divides it; every prime is never crossed out, because nothing smaller divides it.
This is the **sieve**, and it is cheap because most numbers get crossed out early and the
work per prime `p` is only `n/p`.

The refinement that makes the sieve fast: when you start crossing out multiples of `p`, you
can begin at **p²**, not at `2p`. Every multiple `p·k` with `k < p` has a prime factor smaller
than `p` and was therefore already crossed out on an earlier pass. (*Verified exhaustively for
n = 50.*)

The refinement that makes it *linear*: in plain Eratosthenes, 12 is crossed out twice (by 2
and by 3). If you arrange for every composite to be struck exactly once — by its **smallest**
prime factor — the total work is exactly the number of composites, i.e. O(n). That's the
linear sieve, and its by-product (the SPF table) is worth more than the speed: it factorises
any number ≤ n in O(log n) instead of O(√n).

## 2. Recognition — how to spot it in an unseen problem

Sieve when **all three** hold:

1. You need primality or factorisation for **many** values, not one.
2. Those values are bounded by something you can afford to allocate — up to ~10⁷ in Python
   with a `bytearray`, comfortably 10⁶.
3. The values are (or can be mapped to) a **contiguous range** starting near 0.

Trial division instead when there is **one** value, or the values are huge and sparse
(`n ≤ 10¹²` with 100 queries → 100·10⁶ is too slow in Python; use Miller–Rabin).

Look for: "count primes", "prime factors of", "square-free", "coprime", "smallest prime
factor", "number of divisors", "sum of divisors", "GCD of a range".

**Where it looks applicable and is not:** *LC 204 Count Primes* with `n <= 5·10⁶` is a sieve.
But *LC 866 Prime Palindrome* with `n <= 10⁸` is **not** — you cannot sieve to 2·10⁸ in
Python, and you don't need to: palindromes are sparse, so you *generate palindromes* in
increasing order and test each with trial division. The prime test is the cheap part; the
enumeration order is the problem. Reaching for a sieve here gets you a MemoryError.

Second non-example: *LC 2523 Closest Prime Numbers in Range* with `right <= 10⁶` **is** a
sieve — but only over `[left, right]`. If the range were `[10¹², 10¹² + 10⁶]` you would need a
*segmented* sieve: sieve to √right, then use those primes to strike a window. Same idea,
different memory shape.

## 3. Minimal template, derived from the invariant

**Invariant of the sieve:** *after processing all `i < k`, every composite with a prime factor
`< k` is marked.* Therefore, when the loop reaches `k` and finds `k` unmarked, `k` has no
prime factor below itself — `k` is prime.

Consequences, each forcing one line of code:

- **The outer loop can stop at `⌊√n⌋`.** If `m ≤ n` is composite it has a prime factor
  `p ≤ √m ≤ √n`, so it is marked by the time the outer index passes `√n`. Continuing past
  that does nothing. → `for i in range(2, math.isqrt(n) + 1)`.
- **The inner loop starts at `i*i`.** For `k < i`, `i·k` has the prime factor of `k`, which is
  `< i`, so it is already marked by the invariant. → `range(i*i, n+1, i)`.
- **Only enter the inner loop when `i` is unmarked.** A marked `i` is composite; its multiples
  are multiples of its own prime factors and were struck already.
- **`bytearray`, not a list of bools.** One byte per entry, and slice assignment
  `is_comp[i*i::i] = b"\x01" * count` pushes the inner loop into C. The count is
  `(n - i*i) // i + 1` — the number of terms in `i², i²+i, …, ≤ n`.

```python
import math

def sieve(n: int):
    """All primes <= n."""
    if n < 2:
        return []
    is_comp = bytearray(n + 1)
    for i in range(2, math.isqrt(n) + 1):
        if not is_comp[i]:                                  # i is prime
            is_comp[i*i::i] = b"\x01" * ((n - i*i) // i + 1)
    return [i for i in range(2, n + 1) if not is_comp[i]]
```
Verified equal to trial division for every `n ≤ 2000`; `len(sieve(10**6)) == 78498`.

**Smallest-prime-factor sieve.** Same skeleton, but store *which* prime struck each entry, and
only the first striker wins:

```python
def spf_sieve(n: int):
    spf = list(range(n + 1))                # spf[x] = x initially
    for i in range(2, math.isqrt(n) + 1):
        if spf[i] == i:                     # i untouched -> i is prime
            for j in range(i * i, n + 1, i):
                if spf[j] == j:             # only the FIRST (smallest) prime writes
                    spf[j] = i
    return spf

def fast_factorize(x, spf):
    f = {}
    while x > 1:
        p = spf[x]
        while x % p == 0:
            f[p] = f.get(p, 0) + 1
            x //= p
    return f
```
Verified against √n trial division for every `n ≤ 10⁴`.

**Linear sieve** — every composite struck exactly once. The `break` is the whole algorithm:

```python
def linear_sieve(n: int):
    spf = [0] * (n + 1)
    primes = []
    for i in range(2, n + 1):
        if spf[i] == 0:
            spf[i] = i
            primes.append(i)
        for p in primes:
            if p > spf[i] or i * p > n:
                break                       # stop once p exceeds i's own smallest factor
            spf[i * p] = p
    return primes, spf
```
Why the `break` gives uniqueness: we only ever write `spf[i*p] = p` when `p ≤ spf[i]`, which
makes `p` genuinely the smallest prime factor of `i·p`. Every composite `c` has exactly one
representation `c = i·p` with `p = spf(c)` and `i = c/p`, so it is written exactly once.
Verified: `linear_sieve(2000)` returns the same prime list as the Eratosthenes sieve, and its
`spf` matches `min(factorize(i))` for every `i`.

In Python the linear sieve is usually **slower** than the `bytearray`-slice Eratosthenes,
despite the better asymptotics, because the latter runs in C. Know it for the SPF table and
for the O(n) argument, not for speed.

## 4. Worked example — LC 204 Count Primes

**a. Statement.** Given `n`, return the number of primes **strictly less than** `n`.
Constraints: `0 <= n <= 5 * 10**6`. Note the strictness — `countPrimes(3) == 1`, not 2.

**Thought process — what actually goes through your head, in order:**

1. *Two things register before the algorithm.* First, the question is about **every** number
   below `n`, not one — that immediately separates "is this prime" (trial division) from "which
   of these are prime" (sieve), which are different tools. Second, `n ≤ 5·10⁶`: a flag array of
   that size is 5 MB as bytes and 40 MB as a list of Python `bool` objects, so the container
   choice is decided by the constraint, not by taste. And I underline **"strictly less than"**
   on sight, because that is where the submission dies.
2. *First idea: loop `k` from 2 to `n−1` and trial-divide each to `√k`.* It is correct and it
   is the obvious thing. **Rejected on arithmetic:** `Σ_{k<n} √k ≈ (2/3)·n^1.5`, which at
   `n = 5·10⁶` is about 7·10⁹ operations — minutes in CPython. Measured at only `n = 300,000`
   it is 323 ms against 2.4 ms for the sieve, a 133× gap that grows as √n. So the brute force
   is not "a bit slow", it is the wrong shape.
3. *Second idea comes from asking why it is slow.* Trial division makes each number ask "who
   divides me?", so the divisor 2 is rediscovered 2.5 million separate times. **Invert the
   question:** let each prime announce its own multiples. The total work becomes `Σ_p n/p`
   instead of `Σ_k √k`, and `Σ 1/p` over primes ≤ √n grows like `ln ln n` — which is why the
   bound has a `log log` in it.
4. *The pattern becomes visible when all three sieve preconditions are true at once:* many
   values, a contiguous range starting at 0, and a bound I can afford to allocate. From there
   every line is forced rather than remembered — the outer loop stops at `isqrt` because any
   composite ≤ n has a prime factor ≤ √n; the inner strike starts at `i*i` because `i·k` for
   `k < i` was already struck by a smaller prime; and the strike is a `bytearray` slice
   assignment because a Python `for` over 10⁷ marks is the only remaining bottleneck.

**b. Brute force.** Test each `k` in `[2, n)` by trial division to `√k`. Cost
`Σ_{k<n} √k ≈ (2/3)·n^1.5`. At `n = 5·10⁶` that is about 7·10⁹ operations — minutes in Python.
*Measured at only n = 300,000: 323 ms, versus 2.4 ms for the sieve — a 133× gap that grows
as √n.*

**c. The key observation.** Trial division asks each number *"who divides you?"* and rediscovers
the divisor 2 for 2.5 million different numbers. Turn the question round: let each prime
announce its own multiples. Work becomes `Σ_p n/p` instead of `Σ_k √k`.

**d. Derivation.** From the invariant in part 3: an array of flags, outer loop to `⌊√(n−1)⌋`
(we care about values `< n`, so the largest candidate is `n−1`), inner strike from `i²` in
steps of `i`. Count the survivors in `[2, n)`.

Indexing detail, derived not guessed: allocate `bytearray(n)` so valid indices are `0 … n−1` —
exactly the values we must classify. The number of strikes for prime `i` is
`(n − 1 − i²) // i + 1`. The final count is `(n − 2) − (number of marked entries in [2, n))`,
since `[2, n)` holds `n − 2` integers.

**e. Dry run** — `n = 20`, so we classify `2 … 19`. `isqrt(19) = 4`, outer `i ∈ {2, 3, 4}`.

| i | `is_comp[i]`? | strike from | marks written | array state (composites so far) |
|---|---|---|---|---|
| 2 | no → prime | 4 | 4, 6, 8, 10, 12, 14, 16, 18 | {4,6,8,10,12,14,16,18} |
| 3 | no → prime | 9 | 9, 12, 15, 18 | {4,6,8,9,10,12,14,15,16,18} |
| 4 | **yes** → skip | — | — | unchanged |

Survivors in `[2,20)`: 2, 3, 5, 7, 11, 13, 17, 19 → **8**. Note 12 and 18 were struck twice —
that redundancy is what the linear sieve removes.

**f. Code** (executed; matches brute force for every `n < 500`;
`countPrimes(2_000_000) == 148933`, `countPrimes(10) == 4`):

```python
import math

def countPrimes(n: int) -> int:
    if n < 3:
        return 0
    is_comp = bytearray(n)                        # indices 0 .. n-1
    for i in range(2, math.isqrt(n - 1) + 1):
        if not is_comp[i]:
            is_comp[i*i::i] = b"\x01" * ((n - 1 - i*i) // i + 1)
    return n - 2 - sum(is_comp[2:])
```

**g. Complexity.** Time **O(n log log n)**: prime `p` writes `n/p` marks, and
`Σ_{p ≤ √n} 1/p ≈ ln ln n + M` (Mertens). *Measured marks per n:* 1.698 at n = 10⁴, 1.931 at
10⁵, 2.122 at 10⁶ — growing by ≈0.21 per decade, while `ln ln n` grows by 0.220 and 0.183 over
the same decades. That is the `log log` in the bound, visible. Space **O(n)** bytes — 5 MB at
`n = 5·10⁶`, which is why it is a `bytearray` and not a list of Python `bool` objects (those
would be ~40 MB of pointers).

## 5. Correctness / invariant proof

**Trial division to √n is complete.** Suppose `n > 1` is composite: `n = a·b` with
`1 < a ≤ b < n`. Then `a² ≤ ab = n`, so `a ≤ √n`. Testing every integer in `[2, ⌊√n⌋]` must
find `a` (or a prime factor of `a`, which is smaller still). So "no divisor found ≤ √n" ⟹
prime. *Verified exhaustively: for every composite `n < 20000`, the smallest non-trivial
divisor is ≤ `isqrt(n)`.* ∎

**The sieve marks exactly the composites.**
*No prime is marked:* a mark at index `m` is written only inside the loop for some `i` with
`m = i·k`, `k ≥ i ≥ 2`, so `m` has a divisor `i` with `1 < i < m`. Primes have none.
*Every composite is marked:* let `m ≤ n` be composite with smallest prime factor `p`. Then
`p ≤ √m ≤ √n`, so the outer loop reaches `p`. `p` is unmarked when reached (it is prime, by
the previous point), so the inner loop runs. And `m = p·(m/p)` with `m/p ≥ p` (else `m/p`
would have a smaller prime factor, contradicting minimality of `p`), so `m ≥ p²` and `m` lies
in the arithmetic progression `p², p²+p, …`. ∎

**The `i*i` start loses nothing.** For `k < i`, `i·k` has a prime factor `q ≤ k < i`. By the
invariant, all composites with a prime factor `< i` are already marked when the loop reaches
`i`. So `i·k` is already marked. *Verified exhaustively for n = 50.* ∎

## 6. Common mistakes, with concrete counterexamples

**M1 — `range(2, int(n**0.5))` instead of `+ 1`.** Off by one at perfect squares. With
`n = 49`: `int(49**0.5) = 7`, `range(2, 7)` stops at 6, never tries 7, so **49 is reported
prime**. Correct answer: composite. Use `math.isqrt(n) + 1`, or `while f*f <= n`.

**M2 — using `int(n**0.5)` at all.** See Pattern 8: at `n = 4503599761588224` it returns
67108865 while the true floor sqrt is 67108864. In a primality loop that means testing one
divisor too many (harmless); in a `mySqrt` it means a wrong answer.

**M3 — `for i in range(2, n)` as the sieve's outer bound.** Correct, but does
`Σ_{p<n} n/p ≈ n ln ln n` *plus* a full scan of the non-primes, and roughly doubles the
runtime for zero benefit. The bound is `isqrt(n)`.

**M4 — off-by-one on "strictly less than n" in LC 204.** `countPrimes(2)` must be **0** (no
primes below 2) and `countPrimes(3)` must be **1**. A `bytearray(n + 1)` version that counts
survivors in `[2, n]` returns 1 and 2 respectively — both wrong.

**M5 — `d += 1` forever in trial-division factorisation.** Works, but does twice the needed
work. After handling `d = 2`, step by 2. The version below does this and is verified for every
`n ≤ 3000` plus spot checks:

```python
def factorize(n: int):
    """Prime factorisation as {prime: exponent}. O(sqrt(n))."""
    factors = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            factors[d] = factors.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        factors[n] = factors.get(n, 0) + 1     # the leftover is prime
    return factors
```
`factorize(360) == {2: 3, 3: 2, 5: 1}`, `factorize(1) == {}`, `factorize(97) == {97: 1}`.

**M6 — forgetting the final `if n > 1`.** Without it, `factorize(14)` returns `{2: 1}` and
loses the factor 7, because the loop exits when `d*d > n` and the remaining `n` is itself
prime. Wrong output `{2:1}`, right output `{2:1, 7:1}`.

## 7. Interview variations

- **LC 279 Perfect Squares** — fewest perfect squares summing to `n`, `n <= 10**4`. This is
  **DP** (unbounded knapsack over the ~100 squares ≤ n), and it belongs here only because the
  number-theoretic shortcut exists and is a strong closing remark. *Measured: the DP does
  `n = 10⁴` in 102 ms.*

```python
def numSquares_dp(n: int) -> int:
    dp = [0] + [float("inf")] * n
    for i in range(1, n + 1):
        j = 1
        while j * j <= i:
            dp[i] = min(dp[i], dp[i - j*j] + 1)
            j += 1
    return dp[n]
```
  Time **O(n√n)** — for each of n states, ~√n transitions. Space O(n).
  The number theory: **Lagrange's four-square theorem** says the answer is always 1–4, and
  **Legendre's three-square theorem** says it is 4 exactly when `n = 4^a(8b + 7)`. That turns
  the DP into O(√n):

```python
import math
def numSquares_math(n: int) -> int:
    while n % 4 == 0:
        n //= 4
    if n % 8 == 7:
        return 4
    if math.isqrt(n) ** 2 == n:
        return 1
    j = 1
    while j * j <= n:
        r = n - j * j
        if math.isqrt(r) ** 2 == r:
            return 2
        j += 1
    return 3
```
  Both verified to agree for every `n` in 1…1199. Say the DP first; offer this second.

- **LC 2521 Distinct Prime Factors of Product of Array** — `nums[i] <= 1000`, so √n trial
  division per element is 32 steps; a set union is all that's needed. Verified against
  factorising the true product for 500 random arrays.

```python
def distinctPrimeFactors(nums) -> int:
    s = set()
    for x in nums:
        d = 2
        while d * d <= x:
            if x % d == 0:
                s.add(d)
                while x % d == 0:
                    x //= d
            d += 1
        if x > 1:
            s.add(x)
    return len(s)
```
  Time **O(Σ √nums[i])** ≈ 10⁴·32 at the limits — one √ scan per element. Space O(distinct
  primes ≤ 1000) = O(168).

- **Number of divisors** — from `factorize`: `∏ (e_i + 1)`, because a divisor picks an
  exponent 0…e_i independently for each prime. **Sum of divisors**: `∏ (p^(e+1) − 1)/(p − 1)`.
- **Euler's totient** `φ(n) = n·∏(1 − 1/p)` — count of integers in `[1,n]` coprime to `n`.
  Verified against brute force for all `n < 1200`. Needed for **Euler's theorem**, the
  generalisation of Fermat to composite moduli: `a^φ(m) ≡ 1 (mod m)` whenever `gcd(a,m)=1`,
  so `a⁻¹ ≡ a^(φ(m)−1)`.
- **Primality of a single huge number** — deterministic Miller–Rabin with the witness set
  `{2,3,5,7,11,13,17,19,23,29,31,37}` is correct for all `n < 3.3·10²⁴`. Verified against trial
  division for every `n < 20000`, plus `2⁶¹−1` prime, `2⁶⁴−1` composite, `10¹⁸+9` prime, and
  the base-{2,3,5,7} strong pseudoprime 3215031751 correctly rejected.
- **Segmented sieve** — for `[L, R]` with `R ≤ 10¹²` and `R − L ≤ 10⁶`: sieve to `√R`, then
  strike a window offset by `L`.

## 8. Practice — no solutions

**Entry ticket**
- 204. Count Primes
- 1979. Find Greatest Common Divisor of Array
- 728. Self Dividing Numbers

**Core**
- 2521. Distinct Prime Factors of Product of Array
- 279. Perfect Squares
- 2523. Closest Prime Numbers in Range
- 1512. Number of Good Pairs
- 762. Prime Number of Set Bits in Binary Representation

**Stretch**
- 866. Prime Palindrome
- 952. Largest Component Size by Common Factor
- 1998. GCD Sort of an Array
- 2183. Count Array Pairs Divisible by K

---

# Pattern 3 — Modular arithmetic under a fixed prime

## 1. Intuition, no code

`10**9 + 7` in a problem statement is not a hint about the algorithm. It is an announcement:
*the true answer is astronomically large, so we will grade you on its remainder.* Your job is
to compute in the world of remainders from the start, never touching the astronomical number.

That world works because **`+`, `−` and `×` respect remainders**. If you only care about
`x mod m`, you may reduce any operand at any time and the answer is unchanged. Formally, the
map `x ↦ x mod m` is a ring homomorphism. Practically: reduce after every single operation and
your intermediates never exceed `m²`.

**Division is different, and this is the whole difficulty.** `(a/b) mod m` is not
`(a mod m)/(b mod m)` and it is not `(a//b) mod m`. Concretely, with `m = 7`, `a = 10`,
`b = 4`: `(10 // 4) % 7 = 2`, but the true "10 divided by 4" in mod-7 arithmetic is **6**,
because `6 · 4 = 24 ≡ 10 (mod 7)`. Division must be re-expressed as multiplication by an
**inverse**: `b⁻¹` is the number with `b · b⁻¹ ≡ 1`. Then `a/b` means `a · b⁻¹`.

The inverse exists **iff `gcd(b, m) = 1`**. When `m` is prime, that holds for every
`b` not divisible by `m` — which is why competition problems always pick a prime modulus.
Fermat's little theorem then hands you the inverse for free: `b^(m−1) ≡ 1`, so
`b^(m−2) ≡ b⁻¹`.

## 2. Recognition — how to spot it in an unseen problem

The trigger is literal: **"return the answer modulo 10^9 + 7"** (or `998244353`, or
`10**9 + 9`). All three are prime — that is not decoration, it is what makes inverses work.

Once you see it, ask three questions:
1. **Does my formula divide anywhere?** (Averages, `n!/(k!(n−k)!)`, probabilities.) If yes,
   you need inverses, and you need the modulus to be prime.
2. **Does the exponent depend on the input size?** If yes, `pow(a, b, m)`, never `a ** b`.
3. **Can any intermediate go negative?** Subtraction under a modulus (inclusion–exclusion,
   complementary counting) produces negatives. In Python `%` already fixes them; in
   C++/Java it does not.

**Where it looks applicable and is not:** *LC 1590 Make Sum Divisible by P* mentions
divisibility and a modulus, but there is no `10**9+7`, no huge answer, and no inverses. It is
**prefix sums with a hash map keyed on residues** (file 07). Similarly *LC 523 Continuous
Subarray Sum*. "Mod" appearing in the problem does not mean "modular arithmetic pattern";
"return the answer modulo" does.

## 3. Minimal template, derived from the invariant

**Invariant:** every value the program holds is congruent mod `m` to the corresponding value
in the true (unreduced) computation, and lies in `[0, m)`.

- **Maintaining `[0, m)`** after `+` costs one `% m`. After `×`, operands are `< m`, so the
  product is `< m²` ≈ 10¹⁸ — fits in a machine word in C++, and is cheap in Python. So reduce
  **immediately after every multiply**, not at the end.
- **Subtraction** can leave `[0, m)`. Python's `%` returns a result with the sign of the
  *divisor*, so `(-7) % 3 == 2` — already normalised. In C/C++/Java, `%` takes the sign of the
  *dividend*, so `-7 % 3 == -1` there, and you must write `((a - b) % m + m) % m`.
- **Exponentiation** must never build the integer. `pow(a, b, m)` reduces at every squaring.
- **Division** becomes `* pow(b, m - 2, m)` (Fermat) or `* pow(b, -1, m)` (Python 3.8+, works
  for any coprime modulus, not just primes).

```python
MOD = 10**9 + 7

def add(a, b): return (a + b) % MOD
def sub(a, b): return (a - b) % MOD          # Python already normalises the sign
def mul(a, b): return a * b % MOD
def div(a, b): return a * pow(b, MOD - 2, MOD) % MOD     # b != 0 (mod MOD)
```
All four verified on 20,000 random pairs in `[-10¹², 10¹²]`; `div` verified against brute-force
inverse search for every residue mod 101 and against `pow(b, -1, m)` for several moduli.

**Python's `%` vs C's, side by side** — every line executed:

| expression | Python | C / C++ / Java |
|---|---|---|
| `-7 % 3` | **2** | **-1** |
| `7 % -3` | **-2** | **1** |
| `-7 // 3` | **-3** (floor) | `-7/3` = **-2** (truncate) |
| `math.fmod(-7, 3)` | **-1.0** | matches C |

So in Python you almost never need the `(x % m + m) % m` dance — but you must still write it
if you are porting, and you must be able to say *why* it's unnecessary here. The one place it
still matters in Python: after `divmod` on mixed signs, and when you have deliberately kept a
value negative for speed.

## 4. Worked example — LC 1922 Count Good Numbers

**a. Statement.** A digit string of length `n` is *good* if every **even index** holds an even
digit (`0,2,4,6,8`) and every **odd index** holds a prime digit (`2,3,5,7`). Count good strings
of length `n`, modulo `10**9 + 7`. Leading zeros are allowed. Constraint: `1 <= n <= 10**15`.

**Thought process — what actually goes through your head, in order:**

1. *I read the constraint block first and it contains two separate announcements.*
   `n ≤ 10**15` says **nothing linear in `n` can run** — not the enumeration, not a DP, not a
   single pass over the positions. `modulo 10**9 + 7` says the true answer is astronomically
   large and I must compute in residues from the first line. Together they rule in exactly one
   shape: a closed form evaluated in O(log n). I know that before I have understood the digit
   rule.
2. *First idea: DP over positions.* `dp[i]` = number of good prefixes of length `i`, times 5 or
   times 4 depending on `i`'s parity. This is the reflex, and it is even correct.
   **Rejected by the bound:** it is `O(n) = 10¹⁵` steps. CPython manages perhaps 10⁷ loop
   iterations per second, so that is roughly three million seconds — a month of compute for a
   one-line answer. The naive enumeration of all `10ⁿ` strings is not worth costing out.
3. *Second idea: look at what the DP actually multiplies.* Every step multiplies by 5 or by 4
   and nothing else — the transition never consults the previous digit. That is the observation:
   **position `i`'s legality depends only on `i`'s parity, never on its neighbours**, so the
   positions are *independent*, and independent choices multiply. The count is
   `5^(#even positions) · 4^(#odd positions)` with no state at all.
4. *The pattern becomes visible at the word "independent"*, and the remaining work is two cues
   firing. Counting the classes is off-by-one bait: indices run `0 … n−1`, so evens are
   `(n+1)//2` and odds are `n//2` — I check that against `n = 5` by hand rather than trusting
   it. Then "the exponent depends on the input size" fires three-argument `pow`: at `n = 10¹⁵`
   the exponent is 5·10¹⁴, so `5 ** exp` is an integer with ~3.5·10¹⁴ decimal digits and would
   exhaust RAM, while `pow(5, exp, MOD)` is about 50 squarings.

**b. Brute force.** Enumerate all `10ⁿ` strings and filter — `O(10ⁿ · n)`. At `n = 15` that
is 10¹⁵ strings; at the real constraint `n = 10¹⁵` it is not a number worth writing. Even
the "smart" brute force — a DP over positions, O(n) — is 10¹⁵ steps. **The constraint rules
out anything linear in `n`.** That is the signal.

**c. The key observation.** The positions are **independent**. Position `i`'s legality depends
only on `i`'s parity, never on its neighbours. So the count is a product, not a sum over
paths: `5^(#even positions) · 4^(#odd positions)`.

**d. Derivation.** Indices are `0 … n−1`. Even indices are `0, 2, 4, …` — there are
`⌈n/2⌉ = (n + 1) // 2` of them. Odd indices are the rest: `n // 2`. Each even index has 5
choices, each odd index 4. Total `5^((n+1)//2) · 4^(n//2)`.

`n` is up to 10¹⁵, so the exponent is up to 5·10¹⁴ — `5 ** exp` is a number with ~3.5·10¹⁴
digits and would exhaust memory. `pow(5, exp, MOD)` does ~50 squarings. Then one multiply and
one reduction.

**e. Dry run** — `n = 5`:

| step | quantity | value | why |
|---|---|---|---|
| 1 | indices | 0,1,2,3,4 | length 5 |
| 2 | even indices | 0, 2, 4 → **3** | `(5+1)//2 = 3` |
| 3 | odd indices | 1, 3 → **2** | `5//2 = 2` |
| 4 | `pow(5, 3, MOD)` | 125 | 5·5·5 |
| 5 | `pow(4, 2, MOD)` | 16 | 4·4 |
| 6 | product mod MOD | **2000** | 125·16 |

Cross-checked against exhaustive enumeration of all 10ⁿ strings for `n = 1…6`.

**f. Code** (executed; `countGoodNumbers(1) == 5`, `(4) == 400`, `(50) == 564908303`):

```python
MOD = 10**9 + 7

def countGoodNumbers(n: int) -> int:
    even_pos = (n + 1) // 2      # indices 0,2,4,... -> 5 choices each
    odd_pos = n // 2             # indices 1,3,5,... -> 4 choices each
    return pow(5, even_pos, MOD) * pow(4, odd_pos, MOD) % MOD
```

**g. Complexity.** Time **O(log n)** — two calls to `pow`, each doing `⌊log₂ exp⌋ ≈ 50`
squarings of numbers below `MOD²`. Space **O(1)** — three integers, all `< MOD²`. Note the
brute force is O(n) *in the value of n*, i.e. exponential in the input's bit length; this is
O(log n), i.e. linear in the bit length.

## 5. Correctness / invariant proof

**Why `+ − ×` commute with reduction.** Write `a = q₁m + r₁`, `b = q₂m + r₂`.
- `a + b = (q₁+q₂)m + (r₁+r₂)` → `(a+b) mod m = (r₁+r₂) mod m`.
- `a·b = (q₁m + r₁)(q₂m + r₂) = m(q₁q₂m + q₁r₂ + q₂r₁) + r₁r₂` → `(ab) mod m = (r₁r₂) mod m`.
Subtraction is addition of `−b`. So reducing early is always safe. *Verified on 20,000 random
pairs spanning ±10¹².* ∎

**Why division is not.** `//` is not the inverse of `×` in the integers, so it does not survive
the homomorphism. The correct partner of `×` is multiplication by a modular inverse.

**Fermat's little theorem.** For prime `p` and `a` with `p ∤ a`: `a^(p−1) ≡ 1 (mod p)`. Sketch:
the map `x ↦ ax` permutes the non-zero residues `{1, …, p−1}` (it is injective because `p` is
prime, and a injective map on a finite set is a bijection). Multiplying all of them,
`∏(ax) = a^(p−1)∏x`, and `∏x` is invertible, so `a^(p−1) ≡ 1`. Multiply both sides by `a⁻¹`:
`a^(p−2) ≡ a⁻¹`. ∎ *Verified against brute-force inverse search for every residue mod 101, and
against `pow(a,-1,m)` for m ∈ {7, 13, 101, 10⁹+7, 998244353}.*

**The primality hypothesis is load-bearing.** With `m = 9` (composite), the true inverse of 2
is 5 (`2·5 = 10 ≡ 1`). But `pow(2, 9 - 2, 9) == 2`, and `2·2 = 4 ≢ 1`. Fermat's formula
returns a wrong number **silently** — no exception, no warning. Use `pow(a, -1, m)` if you are
not certain the modulus is prime; it raises `ValueError` when no inverse exists.

## 6. Common mistakes, with concrete counterexamples

**M1 — `(a ** b) % m`.** Builds the full integer. *Measured*, `a = 123456789`, `b = 10⁵`:
`pow(a, b, MOD)` takes **0.002 ms**; `(a ** b) % MOD` takes **144 ms** and materialises an
integer with **809,152 decimal digits**. Same answer, ~70,000× the cost — and at `b = 10¹⁵`
the second form does not finish or fit in RAM. Bonus trap: Python 3.11 refuses to even *print*
that integer (`ValueError: Exceeds the limit (4300 digits) for integer string conversion`).

**M2 — reducing only at the end.** `total = sum_of_huge_products; return total % MOD` is
correct in Python (unbounded ints) but turns O(1) machine multiplies into O(k) big-int
multiplies, and is *incorrect* in C++/Java. Reduce inside the loop.

**M3 — dividing.** Computing an average as `total // count % MOD`. With `total = 10`,
`count = 4`, `MOD = 7`: gives **2**; the correct modular value is **6**. Use
`total * pow(count, MOD-2, MOD) % MOD`.

**M4 — Fermat on a composite modulus.** Shown above: `m = 9`, `a = 2` → returns 2 instead of 5.

**M5 — taking the inverse of something congruent to 0.** `pow(0, MOD-2, MOD) == 0`, and
`0 · 0 ≠ 1`. If a denominator can be a multiple of the modulus, the modular answer genuinely
does not exist; the problem setter has guaranteed it can't be, so if it happens your formula
is wrong.

**M6 — reducing the exponent mod `MOD`.** `pow(a, b % MOD, MOD)` is **wrong**. Exponents live
mod `φ(MOD) = MOD − 1` (Fermat), not mod `MOD`. Concretely with `MOD = 7`: `2^7 = 128 ≡ 2`,
but reducing the exponent mod 7 gives `2^0 = 1`. Reducing mod 6 gives `2^1 = 2` ✓.

**M7 — assuming `F(n) mod m` is periodic in `n mod m`.** It is periodic — with the **Pisano
period**, which for `m = 10` is **60**, not 10. *Verified.* Never fold an index by the modulus.

## 7. Interview variations

- **Modulus is `998244353`** — same prime-field logic; that modulus is chosen for NTT, but for
  interview purposes nothing changes.
- **Non-prime modulus, e.g. `10**9`** — Fermat is invalid. Use `pow(a, -1, m)` (extended
  Euclid), which works iff `gcd(a, m) = 1`.
- **Many inverses `1⁻¹ … n⁻¹` under one prime** — O(n) recurrence, no `pow` per element:
  `inv[i] = −⌊m/i⌋ · inv[m mod i] mod m`. Verified against `pow(i, -1, MOD)` for all `i ≤ 2000`.
```python
def inv_table(n, mod):
    inv = [0] * (n + 1); inv[1] = 1
    for i in range(2, n + 1):
        inv[i] = (mod - (mod // i) * inv[mod % i] % mod) % mod
    return inv
```
- **Two congruences at once** — Chinese Remainder Theorem. Verified exhaustively for all
  `m₁, m₂ < 13` and all residue pairs:
```python
import math
def crt2(r1, m1, r2, m2):
    """x = r1 (mod m1), x = r2 (mod m2). Returns (residue, modulus) or None."""
    g = math.gcd(m1, m2)
    if (r2 - r1) % g:
        return None                                       # inconsistent
    l = m1 // g * m2
    t = ((r2 - r1) // g) * pow(m1 // g, -1, m2 // g) % (m2 // g)
    return ((r1 + m1 * t) % l, l)
```
- **"Answer as a fraction p/q mod 1e9+7"** (probability problems) — return
  `p * pow(q, MOD-2, MOD) % MOD`. This is the standard convention and is worth naming aloud.
- **Overflow-safe modular multiply in C++** — `__int128` or `mulmod`. In Python, a non-issue;
  say so, and say you know why it is an issue elsewhere.

## 8. Practice — no solutions

**Entry ticket**
- 1922. Count Good Numbers
- 50. Pow(x, n)
- 372. Super Pow

**Core**
- 1735. Count Ways to Make Array With Product
- 2550. Count Collisions of Monkeys on a Polygon
- 1830. Minimum Number of Operations to Make String Sorted
- 2338. Count the Number of Ideal Arrays

**Stretch**
- 1808. Maximize Number of Nice Divisors
- 1220. Count Vowels Permutation
- 2954. Count the Number of Infection Sequences

---

# Pattern 4 — Counting: binomials, Pascal, stars and bars, inclusion–exclusion

## 1. Intuition, no code

Counting problems are won by finding a **bijection** between the thing you're counting and a
thing you already know how to count.

**Binomial `C(n, r)`** — the number of ways to choose `r` items from `n` without order. The
recurrence `C(n,r) = C(n−1, r−1) + C(n−1, r)` is not an identity to memorise; it is a *case
split on one specific element*: either the last item is in your chosen set (then choose `r−1`
from the remaining `n−1`), or it isn't (choose `r` from `n−1`). The two cases are disjoint and
exhaustive. Pascal's triangle is that recurrence tabulated.

**Stars and bars** — how many ways to write `total` as an ordered sum of `bins` non-negative
integers? Lay out `total` stars in a row and insert `bins − 1` dividers among them. Every
arrangement of stars and bars is one solution and vice versa — a bijection. There are
`total + bins − 1` symbols of which `bins − 1` are bars, so the count is
`C(total + bins − 1, bins − 1)`. If each part must be **≥ 1**, hand one star to each bin first
and count the rest: `C(total − 1, bins − 1)`.

**Inclusion–exclusion** — `|A ∪ B| = |A| + |B| − |A∩B|`, because elements in both got counted
twice. With three sets you subtract the three pairwise intersections, but now elements in all
three have been added 3× and subtracted 3× (count 0), so add the triple back. In general,
alternate signs by subset size. The mechanical rule: **an element in exactly `k` of the sets is
counted `Σ_{j=1..k} (−1)^(j+1) C(k, j) = 1` times.** That sum equalling 1 *is* the theorem.

## 2. Recognition — how to spot it in an unseen problem

Reach for a closed-form count when:
- The question is "**how many** ways / paths / arrangements", **not** "find one" or "find the
  best". (Finding one → backtracking, file 17. Finding the best → DP/greedy, files 23–25.)
- The choices are **independent** or **order-free**, with no adjacency or ordering constraint
  linking them.
- The constraints are **tiny for a DP but huge for enumeration** — e.g. `m, n <= 100` in a
  grid-path problem means the DP is 10⁴ cells (fine), but the answer is `C(198, 99)`, a
  **59-digit** number, so the *answer* is what's big, not the state space.

Inclusion–exclusion specifically: "divisible by **at least one** of…", "**at least one**
property holds", "**none** of…". The word "or" over a small number of conditions (≤ ~20, so
`2^k` subsets is affordable) is the giveaway.

**Where it looks applicable and is not:** *LC 63 Unique Paths II* — the same grid, but with
obstacles. The closed form dies instantly, because paths are no longer interchangeable: the
count depends on *where* the blocked cells are. It is DP, period. This is the cleanest
illustration of the rule: **a closed form needs symmetry; any irregularity in the input kills
it.**

Second non-example: *LC 96 Unique Binary Search Trees* looks like a binomial and is a
**Catalan** number `C(2n,n)/(n+1)`. Reaching for `C(2n, n)` alone gives 6 instead of 5 for
`n = 3`.

## 3. Minimal template, derived from the invariant

**Invariant (Pascal):** `row[j]` after processing `i` rows equals `C(i, j)`.

- Row `i` has `i+1` entries; the ends are always 1 (`C(i,0) = C(i,i) = 1`).
- Interior entries come from the case split: `C(i,j) = C(i−1,j−1) + C(i−1,j)`.
- **If you update a single array in place, you must go right-to-left.** Writing `row[j] +=
  row[j-1]` needs `row[j-1]` to still hold the *previous* row's value. Going left-to-right
  overwrites `row[j-1]` before it is read.

  *Concretely:* the left-to-right version returns `[1, 4, 9, 14, 14]` for row 4; the correct
  row is `[1, 4, 6, 4, 1]`. (It is computing cumulative sums of Pascal's triangle — a real
  sequence, just not the one you asked for.)

```python
def getRow(rowIndex: int):
    """Row `rowIndex` of Pascal's triangle, O(k) space, no factorials."""
    row = [1] * (rowIndex + 1)
    for i in range(1, rowIndex + 1):
        row[i] = row[i-1] * (rowIndex - i + 1) // i     # C(n,i) = C(n,i-1)*(n-i+1)/i
    return row
```
The multiplicative step is exact at every stage — `C(n,i-1)·(n−i+1)` is always divisible by
`i`, because it counts `i`-subsets with a marked element. Verified against `math.comb` for
every `k ≤ 33`, and against the in-place backwards variant.

**Under a prime modulus** — you cannot divide, so precompute factorials and their inverses.
The trick is that you need only **one** modular exponentiation, not `n` of them:
`inv((i−1)!) = inv(i!) · i`.

```python
MOD = 10**9 + 7

class Binom:
    def __init__(self, n, mod=MOD):
        self.mod = mod
        self.f = [1] * (n + 1)
        for i in range(1, n + 1):
            self.f[i] = self.f[i-1] * i % mod
        self.inv_f = [1] * (n + 1)
        self.inv_f[n] = pow(self.f[n], mod - 2, mod)    # ONE modpow
        for i in range(n, 0, -1):
            self.inv_f[i-1] = self.inv_f[i] * i % mod   # inv((i-1)!) = inv(i!) * i
    def C(self, n, r):
        if r < 0 or r > n:
            return 0
        return self.f[n] * self.inv_f[r] % self.mod * self.inv_f[n-r] % self.mod
```
Verified: `B = Binom(3000)`; `B.C(n, r) == math.comb(n, r) % MOD` on 3,000 random `(n, r)`
including out-of-range `r`, and `f[i] * inv_f[i] % MOD == 1` for all `i ≤ 3000`.

**Stars and bars**, verified against exhaustive enumeration for all `total < 9`, `bins < 5`:
```python
import math
def stars_and_bars_nonneg(total, bins):   # x_i >= 0
    return math.comb(total + bins - 1, bins - 1)
def stars_and_bars_pos(total, bins):      # x_i >= 1
    return 0 if total < bins else math.comb(total - 1, bins - 1)
```

**Inclusion–exclusion**, three sets, verified against brute force for every `x < 400` over four
different `(a,b,c)` triples including ones with shared factors:
```python
import math
def count_div_by_any(x, a, b, c):
    """How many of 1..x are divisible by a, b or c."""
    ab, ac, bc = math.lcm(a, b), math.lcm(a, c), math.lcm(b, c)
    abc = math.lcm(ab, c)
    return (x//a + x//b + x//c) - (x//ab + x//ac + x//bc) + x//abc
```
The intersections use **lcm, not products** — "divisible by 2 and by 4" means divisible by 4,
not by 8. Using `a*b` gives the wrong answer whenever `gcd(a,b) > 1`; with `(a,b,c) = (2,4,6)`
and `x = 12`, the lcm version gives the correct 6 and the product version does not.

## 4. Worked example — LC 62 Unique Paths

**a. Statement.** A robot starts at the top-left of an `m × n` grid and may move only **right**
or **down**. How many distinct paths to the bottom-right? Constraints: `1 <= m, n <= 100`, and
the answer is guaranteed to fit in a 32-bit signed integer.

**Thought process — what actually goes through your head, in order:**

1. *The first thing I notice is what the grid does **not** contain: obstacles.* Every cell is
   interchangeable with every other, which is a symmetry statement, and symmetry is the
   precondition for a closed form. The question word is "**how many**", not "find one" and not
   "find the best" — that rules out backtracking and rules out optimisation DP. `m, n ≤ 100`
   also tells me the state space is tiny (10⁴ cells) while `C(198, 99)` has 59 digits, so what
   is large here is the *answer*, not the search.
2. *First idea: recurse, `paths(i,j) = paths(i+1,j) + paths(i,j+1)`.* Written plainly it has
   one leaf per path — `Θ(C(m+n−2, m−1))` calls, already 40 million at `m = n = 15`.
   **Rejected as written**, and the fix is obvious (memoise, or tabulate 10⁴ cells), which is
   where most people stop. I keep going for a specific reason: the DP would give the same
   answer for a grid *with* obstacles, so it is not using the uniformity at all. Unused
   structure is usually a formula I have not found yet.
3. *Second idea: describe a path instead of walking it.* Every path is exactly `m − 1` downs
   and `n − 1` rights in some order — and, because there is nothing to block it, **every** such
   order is a legal path. That "every" is the load-bearing word: it makes the map from paths to
   D/R strings a bijection, and counting the strings is just choosing which of the `m+n−2`
   positions hold the D's.
4. *The pattern becomes visible the moment I say "every such order is legal"* — that is the
   symmetry a closed form needs, and the cue fires `C(m+n−2, m−1)`. I sanity-check it by
   negation: LC 63 adds obstacles, some orders become illegal, the bijection breaks, and no
   formula survives — which is exactly the boundary between Pattern 4 and file 25. One detail
   worth noticing while writing the DP version: its single row is updated **left to right**
   here, because I *want* the already-updated left neighbour — the opposite direction from the
   in-place Pascal row, where I need the old value.

**b. Brute force.** Recurse on `(i, j)` with `paths(i,j) = paths(i+1,j) + paths(i,j+1)`. Without
memoisation the recursion tree has one leaf per path, so it is `Θ(C(m+n−2, m−1))` calls —
for `m = n = 15` that's already 40 million. Exponential.

**c. The key observation.** Every path is exactly `m − 1` downs and `n − 1` rights, in **some
order**, and *every* such order is a legal path (no obstacles). So a path **is** a binary
string with `m−1` D's and `n−1` R's. Counting paths = counting those strings.

**d. Derivation.** A string of length `(m−1) + (n−1) = m+n−2` is determined by choosing which
positions hold the D's — `C(m+n−2, m−1)` ways. Bijection established, so the count is exact.

The DP is the same recurrence tabulated. Since row `i` depends only on row `i−1`, and within a
row `dp[i][j] = dp[i-1][j] + dp[i][j-1]`, a single array updated **left to right** works: when
you reach `j`, `row[j]` still holds `dp[i-1][j]` (the value from above) and `row[j-1]` already
holds `dp[i][j-1]` (the value from the left). That is exactly the two terms needed. Note this
is the *opposite* direction from the Pascal in-place update — because here you *want* the
already-updated left neighbour.

**e. Dry run** — `m = 3`, `n = 3`. `row` starts all-ones (the top row: one path along the edge).

| pass | j=0 | j=1 | j=2 | meaning |
|---|---|---|---|---|
| init | 1 | 1 | 1 | row 0 |
| after pass 1 | 1 | 1+1=**2** | 2+1=**3** | row 1 |
| after pass 2 | 1 | 1+2=**3** | 3+3=**6** | row 2 |

Answer **6**. Closed form: `C(3+3−2, 3−1) = C(4,2) = 6`. ✓ Both agree for every `m, n ≤ 39`.

**f. Code** (both executed):

```python
import math

def uniquePaths_dp(m: int, n: int) -> int:
    row = [1] * n
    for _ in range(m - 1):
        for j in range(1, n):
            row[j] += row[j-1]        # left-to-right: row[j] is "above", row[j-1] is "left"
    return row[-1]

def uniquePaths_comb(m: int, n: int) -> int:
    return math.comb(m + n - 2, m - 1)
```

**g. Complexity.** DP: time **O(m·n)** — each of `m−1` passes touches `n−1` cells; space
**O(n)** — one row. Closed form: time **O(min(m,n))** — `math.comb` does that many
multiply/divide steps; space **O(1)** apart from the big integer itself. `C(198, 99)` has 59
decimal digits, so in a language with 64-bit ints the closed form would overflow while the
DP (guaranteed by the constraints to fit) would not — a genuine reason to prefer the DP
outside Python, and worth saying aloud.

## 5. Correctness / invariant proof

**Pascal's recurrence is exhaustive and non-overlapping.** Fix the element `n`. Every
`r`-subset of `{1..n}` either contains `n` or does not — exhaustive, and the two cases are
disjoint. Those containing `n` are in bijection with `(r−1)`-subsets of `{1..n−1}`; those not
containing it are exactly the `r`-subsets of `{1..n−1}`. Hence
`C(n,r) = C(n−1,r−1) + C(n−1,r)`. ∎

**Stars and bars is a bijection.** Map a solution `(x₁,…,x_k)` to the string
`★^x₁ | ★^x₂ | … | ★^x_k`. This has `total` stars and `k−1` bars, and is injective (the string
determines each `x_i` by reading between bars) and surjective (any such string decodes to a
solution). Bijections preserve cardinality, so the count is the number of such strings,
`C(total + k − 1, k − 1)`. ∎ *Verified against exhaustive enumeration.*

**Inclusion–exclusion.** Take an element lying in exactly `k` of the sets, `k ≥ 1`. It is
counted `C(k,1)` times in the single terms, `C(k,2)` times in the pairs (subtracted), and so
on, for a net `Σ_{j=1}^{k} (−1)^{j+1} C(k,j)`. Since `Σ_{j=0}^{k} (−1)^j C(k,j) = (1−1)^k = 0`
for `k ≥ 1`, we get `Σ_{j=1}^{k} (−1)^{j+1} C(k,j) = C(k,0) = 1`. Every element of the union is
counted exactly once; elements in no set are counted zero times. ∎

**The uniquePaths bijection.** Paths ↔ orderings of `m−1` D's and `n−1` R's: a path yields the
sequence of its moves (injective — the sequence reconstructs the path), and every sequence with
those counts stays inside the grid (you never exceed `m−1` downs or `n−1` rights), so it is a
valid path (surjective). ∎ **This is the step that fails the moment an obstacle appears** —
some sequences are then illegal, and the bijection breaks.

## 6. Common mistakes, with concrete counterexamples

**M1 — the in-place Pascal update run forwards.** `getRow(4)` returns `[1, 4, 9, 14, 14]`
instead of `[1, 4, 6, 4, 1]`. Diagnosed: `row[j-1]` was overwritten before being read.

**M2 — floating-point factorials.** `math.factorial(n) / (math.factorial(r) *
math.factorial(n-r))` uses `/`, producing a float. For `n=70, r=35` the exact value is
**112186277816662845432**; the float route returns **112186277816662851584** — wrong from the
13th digit on, because the result exceeds 2⁵³. Use `math.comb`, or integer `//`.

**M3 — intersections via products in inclusion–exclusion.** For "divisible by 2, 4 or 6" up to
`x = 12` the answer is **6** (namely 2,4,6,8,10,12). With lcms: `11 − (3+2+1) + 1 = 6` ✓.
Substituting products for the intersections (`2·4=8`, `2·6=12`, `4·6=24`, `2·4·6=48`) gives
`11 − (1+1+0) + 0 = `**`9`**. Always lcm — "divisible by 2 and by 4" means divisible by 4, not 8.

**M4 — dividing under a modulus.** `math.comb(n, r) % MOD` is fine in Python (exact big int),
but `f[n] // (f[r] * f[n-r]) % MOD` after the factorials were **already reduced** is nonsense —
once you have taken `%`, the divisibility that made `//` exact is gone. With `n=5, r=2,
MOD=7`: `f = [1,1,2,6,3,1]` reduced; `1 // (2*2) = 0`, but `C(5,2) % 7 = 10 % 7 = 3`. Once
reduced, only inverses.

**M5 — `C(n, r)` with `r > n` or `r < 0`.** `math.comb` raises `ValueError` for negative `r`
and returns 0 for `r > n`. Hand-rolled versions often return a garbage 1. Guard explicitly —
inclusion–exclusion formulas hit out-of-range `r` routinely.

**M6 — forgetting Catalan.** Counting balanced parentheses / BSTs / non-crossing structures
with a plain binomial. `n = 3`: `C(6,3) = 20`, `C(6,3)/4 = 5` ✓ (Catalan). The plain binomial
is wrong by a factor of `n+1`.

## 7. Interview variations

- **LC 118 Pascal's Triangle** — return the first `numRows` rows. Time **O(numRows²)** —
  the triangle has that many entries; space O(numRows²) for the output.
```python
def generate(numRows: int):
    tri = []
    for i in range(numRows):
        row = [1] * (i + 1)
        for j in range(1, i):
            row[j] = tri[i-1][j-1] + tri[i-1][j]
        tri.append(row)
    return tri
```
- **LC 119 Pascal's Triangle II** — return row `k` in **O(k) space**. Use `getRow` above; the
  follow-up an interviewer wants is exactly the O(k) space version.
- **Permutations with repeats** — `n! / (c₁! c₂! …)`. Under a modulus: multiply by inverse
  factorials.
- **LC 1201 Ugly Number III** — the `n`-th positive integer divisible by `a`, `b`, or `c`,
  with `n ≤ 10⁹` and the answer up to 2·10⁹. Inclusion–exclusion gives a **monotone counting
  function**, which makes binary search on the answer legal (file 08). Verified against all four
  LeetCode samples including `nthUglyNumber(10**9, 2, 217983653, 336916467) == 1999999984`:
```python
def nthUglyNumber(n, a, b, c):
    lo, hi = 1, 2 * 10**9
    while lo < hi:
        mid = (lo + hi) // 2
        if count_div_by_any(mid, a, b, c) >= n:
            hi = mid                      # mid is feasible; keep it
        else:
            lo = mid + 1
    return lo
```
  Time **O(log(2·10⁹))** ≈ 31 iterations, each O(1) (six `lcm`s hoisted out or recomputed
  cheaply). Space O(1).
- **Derangements** (`!n = (n−1)(!(n−1) + !(n−2))`) — inclusion–exclusion over fixed points.
- **Counting with a forbidden set** — complementary counting: total minus bad. This is where
  subtraction under a modulus and hence negative intermediates appear.

## 8. Practice — no solutions

**Entry ticket**
- 118. Pascal's Triangle
- 119. Pascal's Triangle II
- 62. Unique Paths

**Core**
- 63. Unique Paths II *(to feel where the closed form dies)*
- 1621. Number of Sets of K Non-Overlapping Line Segments
- 96. Unique Binary Search Trees
- 1201. Ugly Number III
- 2400. Number of Ways to Reach a Position After Exactly k Steps

**Stretch**
- 1830. Minimum Number of Operations to Make String Sorted
- 2954. Count the Number of Infection Sequences
- 1866. Number of Ways to Rearrange Sticks With K Sticks Visible
- 3116. Kth Smallest Amount With Single Denomination Combination

---

# Pattern 5 — Fast exponentiation, scalar and matrix

## 1. Intuition, no code

To compute `a^13` you do not need 13 multiplications. Write the exponent in binary:
`13 = 1101₂ = 8 + 4 + 1`, so `a^13 = a^8 · a^4 · a^1`. The powers `a^1, a^2, a^4, a^8` are
each one squaring away from the last. So: **walk the bits of the exponent; keep squaring the
base; multiply the answer by the current base whenever the current bit is 1.** That is
`⌊log₂ b⌋ + 1` squarings and at most that many multiplies.

The generalisation is the useful part. Nothing in that argument used the fact that `a` is a
number. It used only that the operation is **associative** — that `(x·y)·z = x·(y·z)`, so
grouping is free. Matrices are associative under multiplication. Therefore **anything you can
express as "apply the same linear step `n` times" can be done in O(log n)**.

A linear recurrence *is* such a step. For Fibonacci, `(F(n+1), F(n)) = M · (F(n), F(n−1))`
with `M = [[1,1],[1,0]]`. Applying the step `n` times is `Mⁿ`, and `Mⁿ` costs O(log n) matrix
multiplies. So `F(10¹⁸) mod p` is computable in microseconds. *Measured: 0.24 ms.*

## 2. Recognition — how to spot it in an unseen problem

Scalar fast exponentiation: any `a^b` where `b` can be large, especially under a modulus. In
Python that is literally always `pow(a, b, m)` — the recognition skill is realising you must
not write `a ** b`.

Matrix exponentiation: **a recurrence with a fixed, small number of previous terms and
constant coefficients, evaluated at an enormous index.** The tells:
- `n <= 10**18` (or `10**15`) — no O(n) DP can run.
- The recurrence is *linear*: `f(n) = c₁f(n−1) + … + c_k f(n−k)` with `k` small.
- Or: a **graph path count** — the number of walks of length `n` in a graph is the `n`-th power
  of its adjacency matrix.

**Where it looks applicable and is not:** *LC 70 Climbing Stairs* with `n ≤ 45` is Fibonacci,
but the constraint is tiny — the O(n) loop is the right answer, and reaching for matrices is
showing off with worse constants. The matrix method earns its place only when `n` is huge.

Second non-example: any recurrence with a **non-constant coefficient** — `f(n) = n·f(n−1)` —
is not a linear recurrence with constant coefficients, and matrix power does not apply. Nor
does it apply to `f(n) = f(n−1) + f(n−1)²`, which is not linear at all.

## 3. Minimal template, derived from the invariant

**Invariant:** `result · base^exp` equals the original `a^b`, at every point in the loop.

Check it against the code:
- Start: `result = 1`, `base = a`, `exp = b` → `1 · a^b` ✓.
- If `exp` is even: `base^exp = (base²)^(exp/2)`. Replace `base ← base²`, `exp ← exp/2`. The
  product is unchanged ✓.
- If `exp` is odd: peel one factor into `result`: `result ← result · base`, `exp ← exp − 1`,
  which is now even.
- Terminate when `exp = 0`: the invariant reads `result · base^0 = result = a^b` ✓.

`exp` at least halves every iteration, so the loop runs `⌊log₂ b⌋ + 1` times. That is the whole
derivation — no line is arbitrary.

```python
def bin_pow(a, b, m=None):
    result = 1
    while b > 0:
        if b & 1:                 # odd exponent: peel one factor into result
            result = result * a
            if m: result %= m
        a = a * a                 # square the base
        if m: a %= m
        b >>= 1                   # halve the exponent
    return result
```
Verified against `a ** b` and `pow(a, b, MOD)` on 2,000 random pairs.

**In Python, use the builtin.** `pow(a, b, m)` is the same algorithm in C. Write `bin_pow`
only when asked, or when the "multiplication" is not a number.

**Matrix version — identical skeleton, `1` becomes the identity matrix:**

```python
def mat_mul(A, B, mod=None):
    n, k, m = len(A), len(B), len(B[0])
    C = [[0] * m for _ in range(n)]
    for i in range(n):
        Ai = A[i]
        for t in range(k):
            if Ai[t]:
                a = Ai[t]; Bt = B[t]
                for j in range(m):
                    C[i][j] += a * Bt[j]
                    if mod: C[i][j] %= mod
    return C

def mat_pow(A, e, mod=None):
    n = len(A)
    R = [[1 if i == j else 0 for j in range(n)] for i in range(n)]   # identity
    while e:
        if e & 1:
            R = mat_mul(R, A, mod)
        A = mat_mul(A, A, mod)
        e >>= 1
    return R
```

## 4. Worked example — Fibonacci in O(log n) (LC 509 / LC 1137 shape)

**a. Statement.** `F(0) = 0`, `F(1) = 1`, `F(n) = F(n−1) + F(n−2)`. Return `F(n) mod 10⁹+7`.
LeetCode's LC 509 caps `n` at 30; the version that matters is the CP one with `n ≤ 10¹⁸`.

**Thought process — what actually goes through your head, in order:**

1. *I check the shape of the recurrence before the index.* It looks back a **fixed, small**
   number of terms (two), with **constant** coefficients, and nothing depends on `n` itself.
   That combination is what makes a linear-algebra attack legal at all — `f(n) = n·f(n−1)` or
   `f(n) = f(n−1) + f(n−1)²` would kill it instantly. Then I read the index: `n ≤ 10¹⁸` under a
   modulus. "Huge index + linear recurrence" is the literal Pattern 5 signal.
2. *First idea: the O(n) two-variable loop.* At LC 509's `n ≤ 30` this **is** the right answer
   and I would write nothing else — reaching for matrices there is showing off with worse
   constants. **Rejected at 10¹⁸ by simple arithmetic:** 10¹⁸ additions is about 32 years at a
   billion per second, and CPython does maybe 10⁷ iterations per second, so call it three
   thousand years. (The naive recursion is worse still, `Θ(φⁿ)`, dead by `F(50)`.)
3. *Second idea: a closed form — Binet's `φⁿ/√5`.* Very tempting, because it is O(1) on paper.
   **Rejected on exactness**, which is Pattern 8 talking: `φⁿ` at `n = 10¹⁸` cannot be held in
   a double at all, and even at `n = 80` the 53-bit mantissa has already lost the units digit.
   Worse, an irrational closed form gives me no route to reducing mod `10⁹+7`. What replaces
   it: one Fibonacci step is a **linear map on the state pair** `(F(n), F(n−1))`, so `n` steps
   is the matrix `M = [[1,1],[1,0]]` raised to the `n`.
4. *The pattern becomes visible at the words "linear map".* Matrix multiplication is
   associative, and associativity is the **only** property binary exponentiation uses — so
   `Mⁿ` costs `⌊log₂ n⌋ ≈ 60` matrix multiplies. Two guards fire with it: reduce inside every
   multiply so entries stay below `p²`, and do **not** fold `n` by the modulus — the period of
   `F(n) mod m` is the Pisano period (60 for `m = 10`), not `m`.

**b. Brute force.** The naive recursion is `Θ(φⁿ)` — `F(50)` already takes minutes. The
obvious fix is the O(n) loop with two variables, which is correct and fast for `n ≤ 10⁷` but
hopeless at `10¹⁸`: 10¹⁸ additions is about **32 years** at a billion per second, and CPython
manages perhaps 10⁷ loop iterations per second, so call it three thousand years.

**c. The key observation.** One Fibonacci step is a **linear map on the state pair**:

```
[F(n+1)]   [1  1] [F(n)  ]
[F(n)  ] = [1  0] [F(n-1)]
```

So `n` steps is `Mⁿ`, and matrix multiplication is associative → binary exponentiation applies.

**d. Derivation.** By induction, `Mⁿ = [[F(n+1), F(n)], [F(n), F(n−1)]]`. Base `n = 1`:
`M = [[1,1],[1,0]] = [[F(2),F(1)],[F(1),F(0)]]` ✓. Step: `M^(n+1) = Mⁿ·M`; the top-left entry
of the product is `F(n+1)·1 + F(n)·1 = F(n+2)` ✓, and similarly for the rest.

Therefore `F(n)` is the top-left entry of `M^(n−1)` (for `n ≥ 1`), or equivalently the
top-right of `Mⁿ`. Reduce mod `p` inside every multiply so entries stay below `p²`.

**e. Dry run** — `M^10` via `mat_pow`, tracking the invariant `R · A^e = M^10`:

| iter | `e` | `e & 1` | action | `R` is now | `A` is now |
|---|---|---|---|---|---|
| start | 10 | — | — | `I` | `M` |
| 1 | 10 | 0 | square A | `I` | `M²` |
| 2 | 5 | 1 | `R ← R·A`, square A | `M²` | `M⁴` |
| 3 | 2 | 0 | square A | `M²` | `M⁸` |
| 4 | 1 | 1 | `R ← R·A`, square A | `M²·M⁸ = M¹⁰` | `M¹⁶` |
| end | 0 | — | stop | **`M¹⁰`** | — |

4 iterations for exponent 10 = `1010₂`; two of the four bits were 1, so two extra multiplies.
`M¹⁰[0][0] = F(11) = 89`, and `fib(10)` (which uses `M^9`) gives **55** ✓.

**f. Code** (executed; agrees with an O(n) table for every `n < 300`, and with an independent
**fast-doubling** implementation at `n = 10¹⁸`):

```python
def fib(n, mod=None):
    """F(0)=0, F(1)=1."""
    if n == 0:
        return 0
    M = mat_pow([[1, 1], [1, 0]], n - 1, mod)
    return M[0][0] % mod if mod else M[0][0]
```
*Measured:* `fib(10**18, 10**9+7) == 209783453`, computed in **0.24 ms**.

**g. Complexity.** Time **O(k³ log n)** where `k = 2` is the matrix size: `⌊log₂ n⌋ ≈ 60`
squarings, each doing `k³ = 8` multiply-adds of numbers below `p²`. Space **O(k²)** — a
constant number of 2×2 matrices. Without the modulus, entries have `Θ(n)` bits and the bound
becomes `O(log n · M(n))` where `M` is big-int multiplication cost.

## 5. Correctness / invariant proof

**Binary exponentiation.** The loop invariant is `result · base^exp = a^b`.
*Initialisation:* `1 · a^b = a^b` ✓.
*Maintenance:* if `exp` is even, `base^exp = (base²)^(exp//2)`, so replacing `(base, exp)` with
`(base², exp//2)` preserves the product. If `exp` is odd, `result · base^exp =
(result·base) · base^(exp−1)`, and `exp−1` is even, handled as above (the code does both in one
iteration: multiply into `result`, then square-and-shift, and `exp >> 1 == (exp−1)//2` for odd
`exp`).
*Termination:* `exp` strictly decreases (halving) and is a non-negative integer, so it reaches
0; then `result = a^b`. ∎

**Why associativity is the only requirement.** The regrouping
`a^exp = (a²)^(exp/2)` is an application of associativity alone. Matrices, permutations,
min-plus "tropical" matrices, and function composition are all associative, so all admit the
same O(log n) trick. This is why the same code computes shortest paths with exactly `n` edges
(replace `+`/`×` in `mat_mul` with `min`/`+`).

**Why the matrix identity holds** — induction, given in part (d). Cross-verified two ways:
against a linear table for `n < 200`, and against fast-doubling
(`F(2k) = F(k)(2F(k+1) − F(k))`, `F(2k+1) = F(k)² + F(k+1)²`) at `n = 10¹⁸`, which agrees
exactly.

## 6. Common mistakes, with concrete counterexamples

**M1 — `result = result * a` without reducing inside the loop.** Correct in Python, quadratic
in bit-length. With `a = 3, b = 10⁶`, the unreduced version builds a 477,000-digit number;
the reduced one stays under 10¹⁸.

**M2 — squaring the base before using it.** Swapping the two statements so `a = a * a` comes
before the `if b & 1` check computes `a^(2b)`-ish garbage: `bin_pow(2, 3)` returns **64**
instead of **8**.

**M3 — negative exponent in LC 50.** `myPow(2.0, -2)` must be 0.25. Handle it by
`x, n = 1/x, -n` **before** the loop. And note `n = -2147483648`: negating it overflows a
32-bit int in C++/Java (you must widen to `long` first); in Python it is fine, but say that you
know.

**M4 — `0^0`.** `pow(0, 0) == 1` in Python, and every competitive judge agrees. But
`pow(0, -1, m)` raises `ValueError` and `pow(0, MOD-2, MOD) == 0`, which silently breaks a
formula that divides by something that happened to be 0.

**M5 — matrix multiplication in the wrong order.** Matrices do not commute. Building `R` as
`mat_mul(A, R, ...)` instead of `mat_mul(R, A, ...)` happens to work for the symmetric
Fibonacci matrix but produces wrong answers for a general transition matrix — a bug that
passes your Fibonacci test and fails the real problem.

**M6 — reducing `n` mod the modulus for a recurrence.** `F(n) mod m` is periodic in `n`, but
with the **Pisano period**, which for `m = 10` is **60** — *verified*. So
`F(70) mod 10 == F(10) mod 10 == 5` (one full period apart), while folding the index by the
modulus is nonsense: `F(12) mod 10 = 144 mod 10 = ` **4**, but `F(12 mod 10) mod 10 =
F(2) mod 10 = ` **1**.

## 7. Interview variations

- **LC 50 Pow(x, n)** — float base, `n` in the 32-bit range. Verified against `x ** n` on 2,000
  random `(x, n)`, plus `myPow(1.0, -2147483648) == 1.0`.
```python
def myPow(x: float, n: int) -> float:
    if n < 0:
        x, n = 1 / x, -n
    result = 1.0
    while n:
        if n & 1:
            result *= x
        x *= x
        n >>= 1
    return result
```
  Time **O(log|n|)** — `n` halves each iteration. Space O(1).
- **LC 372 Super Pow** — exponent given as a digit array. `a^(10d + r) = (a^d)^10 · a^r`;
  fold left to right. Uses Fermat only if the modulus is prime (here it is 1337, which is
  *not* prime — 1337 = 7·191 — so use Euler/λ or just direct fast pow).
- **Tribonacci at huge n** — 3×3 matrix `[[1,1,1],[1,0,0],[0,1,0]]`. Verified against a linear
  table for `n < 40`.
- **Count walks of length exactly `k` in a graph** — `(adjacency matrix)^k`, entry `[u][v]`.
- **LC 1220 Count Vowels Permutation** with `n ≤ 2·10⁴` is O(n) DP, but the same problem with
  `n ≤ 10¹⁸` is a 5×5 matrix power — a very common interview escalation.
- **Min-plus matrix power** — shortest path using exactly `k` edges: same `mat_pow`, with `+`
  replaced by `min` and `×` by `+`, identity matrix = 0 on the diagonal and `inf` elsewhere.

## 8. Practice — no solutions

**Entry ticket**
- 509. Fibonacci Number
- 70. Climbing Stairs
- 50. Pow(x, n)

**Core**
- 372. Super Pow
- 1137. N-th Tribonacci Number
- 1922. Count Good Numbers
- 790. Domino and Tromino Tiling

**Stretch**
- 1220. Count Vowels Permutation *(then redo it with n ≤ 10¹⁸)*
- 552. Student Attendance Record II
- 1411. Number of Ways to Paint N × 3 Grid

---

# Pattern 6 — Digits and bases

## 1. Intuition, no code

A decimal number is a **stack of digits**, and `divmod(n, 10)` is its pop: `n % 10` is the top
(least significant digit), `n // 10` is the rest. Reversing a number is popping from one stack
and pushing onto another, where "push" is `r = r * 10 + d`.

Everything else follows by replacing 10 with `b`. Base conversion is the same pop loop with
`divmod(n, b)`; the digits come out least-significant first, so you reverse at the end.

Two facts worth internalising because they turn loops into one-liners:
- A number `n` has `⌊log_b n⌋ + 1` digits in base `b`. So digit loops are **O(log n)**, never
  O(n). Ten-digit numbers take ten iterations, not a billion.
- `n ≡ digit_sum(n) (mod 9)`, because `10 ≡ 1 (mod 9)` so every power of ten contributes its
  digit unchanged. That is why the *digital root* (repeated digit sum) is
  `1 + (n−1) mod 9` — no loop needed. Same argument mod 3, and mod 11 with alternating signs.

## 2. Recognition — how to spot it in an unseen problem

- The input is a **single integer** and the question is about its **representation** — digits,
  reversal, palindromicity, digit sum, a different base.
- The problem says **"without converting to a string"** or **"without using extra space"** —
  it wants the `divmod` loop.
- The problem says **"32-bit signed integer"** — it wants an explicit overflow guard, which in
  Python you must add manually because the language will not overflow for you.
- A process that repeatedly maps a number to a function of its digits and asks whether it
  terminates → **cycle detection**, because the value range is bounded (see LC 202 below).

**Where it looks applicable and is not:** *LC 402 Remove K Digits* is about digits, but the
structure is a **monotonic stack** (file 11) — you are choosing a subsequence to minimise a
number, not doing arithmetic on it. Similarly *LC 179 Largest Number* is a **custom sort
comparator** (`a+b` vs `b+a`), not digit arithmetic. The tell: those problems treat digits as
*characters in a sequence*, not as place values.

## 3. Minimal template, derived from the invariant

**Invariant for reversal:** at every point, `r` holds the digits already popped, in reversed
order, and `n` holds the digits not yet popped. `reverse(original) = r · 10^(len(n)) + reverse(n)`.

- The pop is `d = n % 10; n //= 10` — exactly `divmod`.
- The push is `r = r * 10 + d`: shift `r` left one decimal place and drop `d` in.
- Terminate at `n == 0`, since there is nothing left to pop. Note `n = 0` therefore produces
  `r = 0` without entering the loop, which is the right answer.

```python
def reverse_num(n):
    r = 0
    while n:
        r = r * 10 + n % 10
        n //= 10
    return r
```
Verified equal to `int(str(n)[::-1])` for every `n < 20000`.

**Palindrome without building the reversal** — reverse only *half* the digits, so you never
risk overflow at all:

```python
def is_palindrome_int(n):
    if n < 0 or (n % 10 == 0 and n != 0):
        return False                      # negatives never; trailing zero only for 0 itself
    half = 0
    while n > half:                       # stop when the halves meet
        half = half * 10 + n % 10
        n //= 10
    return n == half or n == half // 10   # even length | odd length (drop the middle digit)
```
Derivation of each guard:
- `n < 0` → `-121` reversed reads `121-`, never a palindrome.
- `n % 10 == 0 and n != 0` → a trailing zero would need a leading zero in the mirror; only 0
  itself survives.
- Loop condition `n > half`: each iteration moves one digit from `n` to `half`, so `n` shrinks
  and `half` grows; they cross exactly at the middle. Using `>=` would over-consume for
  even-length numbers.
- Two return cases: even length → the halves are equal; odd length → `half` has one extra
  (middle) digit, so drop it with `// 10`.

Verified against the string check for every `n` in `[-500, 30000)`.

**Base conversion**, verified as an exact round-trip for every `n < 5000` and bases 2, 3, 8,
16, 36:

```python
def to_base(n, b):
    """n >= 0, 2 <= b <= 36 -> string, most significant first."""
    if n == 0:
        return "0"
    D = "0123456789abcdefghijklmnopqrstuvwxyz"
    out = []
    while n:
        out.append(D[n % b])
        n //= b
    return "".join(reversed(out))
```
For the standard bases the builtins are shorter and exact: `bin(255)[2:] == '11111111'`,
`hex(255)[2:] == 'ff'`, `int('ff', 16) == 255`.

## 4. Worked example — LC 7 Reverse Integer

**a. Statement.** Given a signed 32-bit integer `x`, return `x` with its digits reversed. **If
reversing causes the value to fall outside `[−2³¹, 2³¹ − 1]`, return 0.** You may not use
64-bit integers. Constraint: `−2³¹ <= x <= 2³¹ − 1`.

**Thought process — what actually goes through your head, in order:**

1. *This constraint is not a size bound, it is a behaviour spec.* "Return 0 if the reversed
   value falls outside `[−2³¹, 2³¹−1]`" plus "you may not use 64-bit integers" means the
   problem **is** the overflow check; the reversal itself is ten iterations and cost is
   irrelevant. And it rules in a specific hazard: Python will happily compute the oversized
   value for me, so the bug moves from "wrong number" to "**missing check**" — the language's
   generosity is what makes this easy to fail.
2. *First idea: `int(str(abs(x))[::-1])`, reapply the sign, then test the range.* In Python it
   is correct, and I keep it as the reference oracle to test against. **Rejected as the
   answer:** it violates the stated no-64-bit spirit, and in C++/Java the intermediate has
   already wrapped by the time I compare it to `INT_MAX`, so the test inspects garbage. A
   solution whose correctness depends on the language being forgiving is not a solution.
3. *Second idea: build the reversal digit by digit with `r = r*10 + d`, testing after each
   push.* Same defect one loop deeper — the push is where the overflow happens, so testing
   afterwards is testing a wrapped value. **The observation that fixes it: move the test in
   front of the push and phrase it with division instead of multiplication.** `r*10 + d ≤
   INT_MAX` is equivalent to `r ≤ (INT_MAX − d) // 10`, and every quantity in *that* test is
   already in range. The `//` is exact because `r` is an integer.
4. *The pattern becomes visible when the guard turns into a division* — that is the general
   move for "detect an overflow without committing it". The rest is Pattern 6's `divmod` pop
   loop unchanged. Two details I take deliberately rather than by accident: work on `abs(x)`
   so there is a single bound to test instead of two, and note that `abs(−2³¹)` itself exceeds
   `INT_MAX` — free in Python, a widen-to-`long` in C++, and worth saying aloud.

**b. Brute force.** `int(str(abs(x))[::-1])` with the sign reapplied, then a range test. In
Python this is *correct* — big ints never overflow — and is the reference implementation I
checked against. But it explicitly violates the "no 64-bit" spirit of the problem, and in
C++/Java the intermediate itself overflows before you can test it. Time O(d) where `d ≤ 10`.

**c. The key observation.** You must detect the overflow **before** it happens, using only
values that are already in range. Before executing `r = r*10 + d`, the result is safe iff
`r*10 + d <= INT_MAX`, i.e. `r <= (INT_MAX − d) / 10`. Both sides of that test are in range.

**d. Derivation.** Work with `abs(x)` and reapply the sign at the end — this halves the case
analysis (only one bound to test). With integer arithmetic, `r ≤ (INT_MAX − d) // 10` is
exactly the condition, since `r` is an integer: if `r > (INT_MAX − d)//10` then
`r ≥ (INT_MAX−d)//10 + 1`, so `10r + d > INT_MAX`.

The magnitude subtlety: `abs(-2³¹) = 2³¹` exceeds `INT_MAX`. In Python `abs` is fine; in C++
you would negate into a `long`. The final `INT_MIN <= r <= INT_MAX` check catches the negative
side, where the allowed magnitude is one larger.

**e. Dry run** — `x = 1534236469`, `INT_MAX = 2147483647`, threshold `(INT_MAX − d)//10`:

| step | `x` remaining | `d` | `r` before | threshold `(MAX−d)//10` | `r > threshold`? | `r` after |
|---|---|---|---|---|---|---|
| 1 | 1534236469 | 9 | 0 | 214748363 | no | 9 |
| 2 | 153423646 | 6 | 9 | 214748364 | no | 96 |
| 3 | 15342364 | 4 | 96 | 214748364 | no | 964 |
| 4 | 1534236 | 6 | 964 | 214748364 | no | 9646 |
| 5 | 153423 | 3 | 9646 | 214748364 | no | 96463 |
| 6 | 15342 | 2 | 96463 | 214748364 | no | 964632 |
| 7 | 1534 | 4 | 964632 | 214748364 | no | 9646324 |
| 8 | 153 | 3 | 9646324 | 214748364 | no | 96463243 |
| 9 | 15 | 5 | 96463243 | 214748364 | no | 964632435 |
| 10 | 1 | 1 | 964632435 | 214748364 | **yes** | **return 0** |

The true reversal would be 9646324351 > 2³¹−1. Caught one digit early, with no value ever
exceeding `INT_MAX`.

**f. Code** (executed; verified against the string reference on **200,000 random 32-bit
inputs** plus every `x` in `[−2000, 2000)` and the boundary cases):

```python
INT_MIN, INT_MAX = -2**31, 2**31 - 1

def reverse(x: int) -> int:
    sign = -1 if x < 0 else 1
    x = abs(x)
    r = 0
    while x:
        d = x % 10
        x //= 10
        if r > (INT_MAX - d) // 10:      # would overflow on the next push
            return 0
        r = r * 10 + d
    r *= sign
    return r if INT_MIN <= r <= INT_MAX else 0
```
`reverse(123) == 321`, `reverse(-123) == -321`, `reverse(120) == 21`,
`reverse(1534236469) == 0`, `reverse(-2147483648) == 0`, `reverse(1463847412) == 2147483641`.

**g. Complexity.** Time **O(log₁₀ x)** = at most 10 iterations — one per decimal digit, and a
32-bit value has at most 10. Space **O(1)** — three integers, all bounded by `INT_MAX`.

## 5. Correctness / invariant proof

**The reversal loop.** Invariant: let the original be `d_{k-1} … d_1 d_0`. After `t`
iterations, `r = d_0 d_1 … d_{t-1}` read as a number, and `x = d_{k-1} … d_t`. Initialisation
`t = 0`: `r = 0` (empty), `x` untouched ✓. Maintenance: the pop takes `d_t` off `x`'s bottom;
`r*10 + d_t` appends it to `r`'s bottom ✓. Termination: `x` strictly decreases (integer
division by 10 with `x ≥ 1`), so it reaches 0 after exactly `k` steps, at which point `r` is
the full reversal. ∎

**The overflow guard is exact — no false positives or negatives.** We return 0 exactly when
some prefix push would exceed `INT_MAX`. Since `r` only grows, once a push would overflow,
every completion would too; and the guard tests the precise arithmetic condition. Confirmed
empirically: the guarded version and the exact big-integer reference agree on all 200,000
random inputs tested and on both extremes.

**Half-reversal palindrome termination.** Each iteration moves exactly one digit from `n` to
`half`, so `digits(n)` decreases by 1 and `digits(half)` increases by 1. They are equal after
`⌊k/2⌋` steps for even `k`, and after `⌈k/2⌉` for odd `k` (where `half` holds the middle digit,
removed by `// 10`). The loop condition `n > half` breaks exactly there because `half`
strictly overtakes `n` at the crossover. ∎

## 6. Common mistakes, with concrete counterexamples

**M1 — checking overflow after the fact in a fixed-width language.** `r = r*10 + d; if r >
INT_MAX: return 0`. In C++ `r` has already wrapped, so the test compares garbage. In Python it
works but does not answer the question asked.

**M2 — `reverse(120)` returning 021 or 21 with a sign bug.** The right answer is 21; leading
zeros vanish for free with integer arithmetic. The bug shows up in string solutions that
`rstrip('0')` on the wrong side.

**M3 — palindrome by comparing to the full reversal, in a fixed-width language.**
`x == reverse(x)` breaks for `x = 1000000003`: the reversal 3000000001 overflows a 32-bit int
and wraps to a negative number, so the comparison is false — which happens to be the right
answer here for the wrong reason, and *wrong* for genuinely palindromic large inputs. The
half-reversal has no such failure mode.

**M4 — `is_palindrome_int` without the trailing-zero guard.** For `n = 10`: `half` becomes 0
after one step (`0*10 + 0`), `n` becomes 1, loop exits since `1 > 0` is... actually it runs
once more. Concretely, the unguarded version returns **True** for `n = 10`; the correct answer
is **False**.

**M5 — cycle detection by iteration count.** For LC 202, "loop 1000 times and see if you hit
1" happens to pass but is not an argument. The real argument is a **pigeonhole** bound (below).

**M6 — assuming `digit_sum` needs a loop over the value.** `digit_sum(10**18)` is 1 and takes
19 iterations, not 10¹⁸. Digit loops are logarithmic; people wrongly reject them on
"n up to 10⁹" constraints.

## 7. Interview variations

- **LC 9 Palindrome Number** — `is_palindrome_int` above, O(log₁₀ n) time, O(1) space.
- **LC 202 Happy Number** — repeatedly replace `n` by the sum of the squares of its digits;
  does it reach 1? The values are bounded (for `n < 10¹⁰`, the next value is at most
  `10 · 9² = 810`), so the sequence must eventually **repeat** — pigeonhole. That makes it a
  cycle-detection problem, solvable with a `set` in O(1) *space per the bound* or with
  **Floyd's tortoise and hare** in genuinely O(1) space (file 10):
```python
def sq_digit_sum(n):
    s = 0
    while n:
        d = n % 10
        s += d * d
        n //= 10
    return s

def isHappy(n: int) -> bool:
    slow = n
    fast = sq_digit_sum(n)
    while fast != 1 and slow != fast:
        slow = sq_digit_sum(slow)
        fast = sq_digit_sum(sq_digit_sum(fast))
    return fast == 1
```
  Verified identical to the `set`-based version for every `n < 20000`. Every unhappy number
  falls into the single cycle **4 → 16 → 37 → 58 → 89 → 145 → 42 → 20 → 4** (*verified*).
  Time O(log n) per step and O(1) steps in expectation — the sequence drops below 1000 after
  one application and cycles within ~10 more. Space **O(1)** with Floyd, O(cycle) with a set.

- **LC 12 Integer to Roman / LC 13 Roman to Integer** — `1 <= num <= 3999`. Greedy with the
  subtractive pairs pre-listed makes 12 trivial; 13 is "add, unless the next symbol is bigger,
  in which case subtract". Round-trip verified for every `n` in 1…3999.
```python
VALS = [(1000,"M"),(900,"CM"),(500,"D"),(400,"CD"),(100,"C"),(90,"XC"),
        (50,"L"),(40,"XL"),(10,"X"),(9,"IX"),(5,"V"),(4,"IV"),(1,"I")]

def intToRoman(num: int) -> str:
    out = []
    for v, sym in VALS:
        if num == 0:
            break
        q, num = divmod(num, v)
        out.append(sym * q)
    return "".join(out)

R = {"I":1,"V":5,"X":10,"L":50,"C":100,"D":500,"M":1000}
def romanToInt(s: str) -> int:
    total = 0
    for i, ch in enumerate(s):
        if i + 1 < len(s) and R[ch] < R[s[i+1]]:
            total -= R[ch]
        else:
            total += R[ch]
    return total
```
  Both **O(1)** time — the value is bounded by 3999, so the output has at most 15 symbols.
  Including the subtractive pairs in the greedy table is what makes the greedy correct; with
  only the six base symbols it produces `IIII` for 4.

- **Digit sum / digital root** — `digital_root(n) = 0 if n == 0 else 1 + (n-1) % 9`. Verified
  against repeated digit-summing for every `n < 5000`.
- **Base-`k` palindromes, "sum of digits in base b"** — same loop with `b`.
- **LC 405 / 504 / 168 / 171** — base 16, base −2, base 26 (Excel columns; note it is
  **1-indexed**, which breaks the naive `divmod` loop and needs `n -= 1` each round).

## 8. Practice — no solutions

**Entry ticket**
- 9. Palindrome Number
- 7. Reverse Integer
- 13. Roman to Integer

**Core**
- 12. Integer to Roman
- 202. Happy Number
- 504. Base 7
- 171. Excel Sheet Column Number
- 168. Excel Sheet Column Title

**Stretch**
- 1015. Smallest Integer Divisible by K
- 233. Number of Digit One
- 902. Numbers At Most N Given Digit Set
- 60. Permutation Sequence

---

# Pattern 7 — Geometry primitives (low frequency — read once, move on)

> **Say it plainly: this is the lowest-yield section in the file.** Computational geometry
> appears in well under 2% of interview questions and, when it does, it is almost always one
> of the four primitives below rather than a real geometric algorithm. Learn these four, skip
> convex hull unless you are targeting competitive programming, and spend the time on DP.

## 1. Intuition, no code

Everything useful comes from one quantity: the **2-D cross product**

```
cross(O, A, B) = (A.x − O.x)(B.y − O.y) − (A.y − O.y)(B.x − O.x)
```

This is the signed area of the parallelogram spanned by `OA` and `OB`. **Its sign is an
orientation test**: positive means `O → A → B` turns counter-clockwise, negative means
clockwise, zero means the three points are collinear. It uses only `+ − ×` on the coordinates,
so with integer inputs **it is exact** — no floats, no epsilon, no precision argument needed.
That is the single most important practical fact in this section.

The **shoelace formula** is the cross product summed around a polygon: twice the signed area is
`Σ (x_i·y_{i+1} − x_{i+1}·y_i)`. Keep it doubled and integral for as long as possible; divide
by 2 only at the end.

## 2. Recognition — how to spot it in an unseen problem

- The input is a list of **coordinate pairs** and the question is about **area, orientation,
  collinearity, containment or crossing**.
- The word "rectangle" together with **axis-aligned** coordinates → interval overlap in each
  dimension independently, not geometry.

**Where it looks applicable and is not:** *LC 84 Largest Rectangle in Histogram* and *LC 85
Maximal Rectangle* contain the word "rectangle" and no geometry at all — they are **monotonic
stack** problems (file 11). Likewise *LC 223 Rectangle Area* is arithmetic on intervals.

## 3. Minimal templates

All four verified with the assertions shown.

```python
def cross(o, a, b):
    """z of (a-o) x (b-o).  >0 left turn (CCW), <0 right turn (CW), ==0 collinear."""
    return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
# cross((0,0),(1,0),(0,1)) > 0 ; cross((0,0),(0,1),(1,0)) < 0 ; cross((0,0),(1,1),(2,2)) == 0

def shoelace_area2(pts):
    """TWICE the signed area — integer, no float."""
    n = len(pts); s = 0
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i+1) % n]
        s += x1*y2 - x2*y1
    return s
# |shoelace_area2([(0,0),(4,0),(4,3),(0,3)])| / 2 == 12.0 ; sign is + for CCW, - for CW

def point_in_rect(p, r):
    """r = (x1,y1,x2,y2) with x1<x2, y1<y2. Closed rectangle (boundary counts)."""
    return r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3]

def rects_overlap(a, b):
    """Positive-area overlap of two axis-aligned rectangles."""
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
# rects_overlap((0,0,2,2),(2,0,4,2)) is False — touching edges have zero area
```

**Segment intersection**, with the collinear cases handled — this is the one people get wrong:

```python
def on_segment(p, q, r):
    """q is collinear with pr — is q inside the bounding box of pr?"""
    return (min(p[0], r[0]) <= q[0] <= max(p[0], r[0]) and
            min(p[1], r[1]) <= q[1] <= max(p[1], r[1]))

def segments_intersect(p1, p2, p3, p4):
    d1 = cross(p3, p4, p1); d2 = cross(p3, p4, p2)
    d3 = cross(p1, p2, p3); d4 = cross(p1, p2, p4)
    if ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)) and d1 and d2 and d3 and d4:
        return True                      # proper crossing: each segment straddles the other
    if d1 == 0 and on_segment(p3, p1, p4): return True
    if d2 == 0 and on_segment(p3, p2, p4): return True
    if d3 == 0 and on_segment(p1, p3, p2): return True
    if d4 == 0 and on_segment(p1, p4, p2): return True
    return False
```
Verified on: X-crossing → True; collinear disjoint → False; collinear overlapping → True;
parallel → False; T-junction (endpoint on the interior of the other) → True.

## 4. Worked example — LC 812 Largest Triangle Area

**a. Statement.** Given up to 50 points with coordinates in `[−50, 50]`, return the largest
triangle area formed by any three of them.

**Thought process — what actually goes through your head, in order:**

1. *The constraint is conspicuously tiny and the coordinates are integers.* At most 50 points
   means `C(50,3) = 19,600` triples — a triple loop is not merely allowed, it is clearly what
   the setter intends. So the constraint tells me the algorithmic question is already settled
   and the real content must be elsewhere: **how do I compute one triangle's area**, exactly
   and without trigonometry. Integer coordinates in `[−50, 50]` is a loud hint that the answer
   is a half-integer and no float need ever appear.
2. *First idea: side lengths and Heron's formula.* It is the formula everybody remembers, and
   it works. **Rejected on precision:** it needs three `sqrt` calls per triple, and Heron is
   notoriously ill-conditioned on thin "needle" triangles, where `s − a` cancels catastrophically
   — I would be injecting float error into a question that has an exact rational answer. It is
   also slower for no benefit. Second variant I discard with it: computing an angle and using
   `½·a·b·sin θ`, same problem with an extra transcendental.
3. *Second idea: get the area straight from the coordinates.* Twice the signed area of a
   triangle is the cross product `(B−A)×(C−A)`, which is `+ − ×` on integers **only**. So the
   doubled area is an exact integer, and the single floating-point operation in the whole
   solution is the final `/2` — which is itself exact, because dividing an integer by a power
   of two is representable. No epsilon, no tolerance, no precision argument required.
4. *The pattern becomes visible at "coordinates + area + exact"*, which is the one primitive
   the whole of Pattern 7 is built on. I also notice `shoelace_area2` on a 3-point list expands
   to exactly `cross`, so I reuse it rather than write a second formula that can disagree with
   the first. The last temptation to resist: the maximum-area triple always has its vertices on
   the convex hull, so `O(n log n)` exists — a true fact and the wrong call at `n = 50`, where
   it buys nothing and adds a hull implementation to get wrong.

**b. Brute force.** All `C(50,3) = 19,600` triples, area of each. That *is* the intended
solution — the constraint is deliberately tiny.

**c. The key observation.** The area of a triangle from coordinates needs no trigonometry:
half the absolute cross product. With integer inputs the doubled area is an exact integer, so
the only floating-point operation in the entire solution is the final `/2`, which is exact for
integers (dividing by a power of two).

**d. Derivation.** `shoelace_area2` on a 3-point list is exactly `cross` expanded, so reuse it.

**e. Dry run** — points `[(0,0),(0,1),(1,0),(0,2),(2,0)]`, best triple `(0,0),(2,0),(0,2)`:

| term | `x_i·y_{i+1} − x_{i+1}·y_i` | running sum |
|---|---|---|
| `(0,0) → (2,0)` | `0·0 − 2·0 = 0` | 0 |
| `(2,0) → (0,2)` | `2·2 − 0·0 = 4` | 4 |
| `(0,2) → (0,0)` | `0·0 − 0·2 = 0` | 4 |

Doubled area 4 → area **2.0**, which is the answer.

**f. Code** (executed):

```python
from itertools import combinations

def largestTriangleArea(points):
    return max(abs(shoelace_area2(tri)) / 2 for tri in combinations(points, 3))
```

**g. Complexity.** Time **O(n³)** — one constant-work evaluation per triple, and there are
`C(n,3) = Θ(n³)` triples; at `n = 50` that is 19,600. Space **O(1)** beyond the input, since
`combinations` is a generator. (The `O(n log n)` convex-hull approach exists — the optimum is
always achieved on hull vertices — but at `n ≤ 50` it is not worth the code.)

## 5. Correctness / invariant proof

**The cross product's sign is the orientation.** `cross(O,A,B) = |OA||OB| sin θ` where `θ` is
the signed angle from `OA` to `OB`. `sin θ > 0` exactly when `0 < θ < π`, i.e. a left turn. ∎

**Shoelace.** Decompose the polygon into triangles `(origin, P_i, P_{i+1})`. Each contributes
signed doubled area `x_i y_{i+1} − x_{i+1} y_i`. For a simple polygon the signed contributions
of the parts outside the polygon cancel exactly, leaving the enclosed signed area. Sign is
positive for counter-clockwise vertex order. *Verified on a 4×3 rectangle in both orientations:
+24 and −24, |·|/2 = 12.* ∎

**Integer exactness.** Every operation is `+ − ×` on integers, so the doubled area is exact —
**no epsilon comparison is ever needed for orientation on integer inputs.** This is the reason
to keep the doubled form. If you divide by 2 early you introduce a float and lose the guarantee.

## 6. Common mistakes, with concrete counterexamples

**M1 — comparing a cross product to 0 with a tolerance on integer input.** Unnecessary and
harmful: `abs(cross) < 1e-9` is exactly `cross == 0` for integers, but if the coordinates come
from a float computation the tolerance masks genuine near-degeneracies. Keep integers integral.

**M2 — dividing by 2 inside the loop.** `s += (x1*y2 - x2*y1) / 2` makes every partial sum a
float. On large coordinates that loses exactness for no benefit.

**M3 — forgetting `% n` on the last vertex.** Omitting the wrap-around edge `P_{n-1} → P_0`
computes the area of an open polyline. For the 3×2 rectangle `[(1,1),(4,1),(4,3),(1,3)]` the
correct doubled area is **12** (area 6); dropping the closing term gives **14** (area 7).
Nastily, the bug is *invisible* on any polygon with a vertex at the origin — for
`[(0,0),(4,0),(4,3),(0,3)]` the omitted term is `0·0 − 0·3 = 0`, so both versions return 24.
Test it on a shape that avoids the origin.

**M4 — `<=` vs `<` in rectangle overlap.** `rects_overlap((0,0,2,2), (2,0,4,2))` must be
`False` (they touch along `x = 2`, zero-area overlap). Using `<=` returns `True`. Which one is
right depends on the problem statement — read it, and say which convention you chose.

**M5 — segment intersection without the collinear cases.** The "each straddles the other" test
alone returns `False` for the collinear overlapping pair `(0,0)-(2,2)` and `(1,1)-(3,3)`, and
for the T-junction `(0,0)-(2,0)` with `(1,0)-(1,5)`. Both should be `True`.

## 7. Interview variations

- **Point strictly inside a convex polygon** — all cross products around the boundary have the
  same sign.
- **Convex hull (Andrew's monotone chain)** — sort by `(x, y)`, build lower then upper hull,
  popping while `cross(hull[-2], hull[-1], p) <= 0`. O(n log n) from the sort. Learn it only
  for competitive programming.
- **Closest pair of points** — divide and conquer, O(n log n); file 16.
- **LC 149 Max Points on a Line** — group by *reduced* slope `(dy//g, dx//g)` with `g =
  gcd(dy, dx)` and a normalised sign. This is Pattern 1 wearing a geometry hat, and it is the
  single most likely place gcd and geometry meet in an interview.
- **LC 836 Rectangle Overlap / LC 223 Rectangle Area** — interval logic per axis.

## 8. Practice — no solutions

**Entry ticket**
- 812. Largest Triangle Area
- 836. Rectangle Overlap
- 1266. Minimum Time Visiting All Points

**Core**
- 223. Rectangle Area
- 149. Max Points on a Line
- 963. Minimum Area Rectangle II

**Stretch**
- 587. Erect the Fence *(convex hull)*
- 1401. Circle and Rectangle Overlapping
- 1610. Maximum Number of Visible Points

---

# Pattern 8 — Exactness: overflow, floats, and integer roots

## 1. Intuition, no code

**Python integers are unbounded.** `2**200`, `(10**18) * (10**18)` — all exact, no wrapping,
no `long long`. What that saves you from: silent wraparound, and the need for `__int128`.

**What it does not save you from — and this is the part people get wrong:**

1. **A problem may *specify* 32-bit behaviour.** LC 7 says "return 0 on overflow". Python will
   happily compute the oversized value, so *you* must write the range check. The language's
   generosity moves the bug from "wrong number" to "missing check".
2. **Big integers are not free.** Multiplying two `k`-bit numbers costs more than O(1). A loop
   that forgets `% MOD` is asymptotically slower, not just untidy — *measured*: a 144 ms
   `(a**b) % m` versus 0.002 ms for `pow(a, b, m)`.
3. **Floats are still 64-bit IEEE doubles.** The moment you touch `**0.5`, `/`, `math.sqrt`, or
   `sum` on floats, you are back in a world with 53 bits of mantissa. Integers above `2⁵³` are
   not exactly representable, so converting a large int to a float **loses information
   silently**.

The rule that follows: **never let an exact integer question be answered by a float.** Use
`math.isqrt` for integer square roots, `//` for integer division, `math.comb` for binomials,
and `Fraction` or cross-multiplication for exact ratios.

## 2. Recognition — how to spot it in an unseen problem

- The problem says **"32-bit signed integer"** → write an explicit bound check.
- The answer is a **square root, average, ratio or percentage** that must be exact → avoid
  floats entirely, or compare by cross-multiplication.
- Values reach `10¹⁵` or beyond and you were about to write `x ** 0.5` → stop.
- You are about to write `if a == b` where `a` or `b` came from float arithmetic → stop.

**Where it looks applicable and is not:** *LC 29 Divide Two Integers* forbids `/` and `*` and
asks you to clamp to 32 bits — but the real content is **bit-shift doubling** (file 26), not
precision. The clamp is one line at the end.

## 3. Minimal template, derived from the invariant

**Invariant: an exact question gets an exact answer, so every intermediate stays an integer.**

```python
import math

def is_square(n: int) -> bool:
    if n < 0:
        return False
    r = math.isqrt(n)          # exact floor sqrt, integer Newton, never a float
    return r * r == n

def floor_div_exact(a, b):
    return a // b              # NOT int(a / b) — that goes through a float

def safe_mid(lo, hi):
    return lo + (hi - lo) // 2 # habit for other languages; (lo+hi)//2 is fine in Python
```
`is_square` verified for every `k ≤ 3000` (both `k²` and `k²+1`) and on the large cases below.

**Float comparison** — never `==`:

```python
import math
assert 0.1 + 0.2 != 0.3                 # 0.1 + 0.2 == 0.30000000000000004
assert math.isclose(0.1 + 0.2, 0.3)     # relative tolerance, default 1e-9
assert not math.isclose(0.0, 1e-12)     # relative tolerance FAILS near zero
assert math.isclose(0.0, 1e-12, abs_tol=1e-9)   # near zero you need abs_tol
```
The default `rel_tol=1e-09` is relative, so comparing anything **to zero** always fails without
an `abs_tol`. That is the trap inside the trap.

Accumulation error is separate: `sum([0.1]*10) == 0.9999999999999999`, not 1.0, while
`math.fsum([0.1]*10) == 1.0` exactly (Shewchuk's compensated summation). *Both verified.*

## 4. Worked example — LC 69 Sqrt(x) (and LC 367 Valid Perfect Square)

**a. Statement.** Return `⌊√x⌋` for a non-negative integer `x`, **without** using any built-in
exponent or square-root function. Constraint: `0 <= x <= 2**31 - 1`.

**Thought process — what actually goes through your head, in order:**

1. *The answer is a **floor**, and the builtins are banned.* Those two facts set the whole
   agenda: the question is exact-integer, so exactness at the boundary — not speed — is what I
   will be graded on, and I cannot delegate. `x ≤ 2³¹ − 1` is small enough that even O(√x) runs,
   which means the constraint is **not** telling me the algorithm; the statement is.
2. *First idea: `int(x ** 0.5)`.* It is forbidden here, but I want to be clear that I would not
   want it even if it were allowed, because this is the trap the problem exists to teach. A
   double has a 53-bit mantissa, so `float(n)` is already a *different number* before `sqrt` is
   called. Three executed failures: at `n = 4503599761588224` it returns 67108865, whose square
   **exceeds** `n`; at `n = (10¹⁶+1)²` the perfect-square test returns `False` for a perfect
   square; at `10⁴⁰⁰` the conversion itself raises `OverflowError`. **Rejected — it answers the
   wrong question with silent wrongness.**
3. *Second idea: increment `k` while `k*k <= x`.* Exact — every operation is integer — and
   correct. **Rejected on cost and on shape:** 46,341 iterations at the limit, and more
   importantly it is the answer to "enumerate" rather than "search". But writing it hands me
   the observation: the predicate `k*k <= x` is **monotone** — true for every `k` up to `⌊√x⌋`
   and false forever after.
4. *The pattern becomes visible at "monotone predicate over an ordered range"*, which is
   precisely the precondition for binary search on the answer (file 08). I want the **last
   true**, and that choice forces the rest rather than leaving it to memory: the true branch
   must keep `mid` (`lo = mid`), which forces `mid = (lo + hi + 1) // 2` — without the `+1`,
   at `hi == lo + 1` the midpoint equals `lo`, the true branch assigns `lo = lo`, and the loop
   spins forever. The `+1` is *derived* from the assignment, not chosen.

**b. Brute force.** Increment `k` while `k*k <= x`. O(√x) — 46,341 iterations at the limit.
Passes, but it is the answer to a different question.

**c. The key observation.** `k ↦ [k*k <= x]` is **monotone**: true for all `k` up to `⌊√x⌋`
and false after. A monotone predicate over an ordered range is exactly the precondition for
binary search on the answer (file 08). And `k*k` is an exact integer comparison — no float
enters at any point.

**d. Derivation.** We want the **largest** `k` with `k*k <= x`. The "find the last true"
skeleton:
- `lo` is the largest known-true, `hi` the largest possible answer. Initialise `lo = 0`
  (`0² ≤ x` always), `hi = x` (an over-estimate that is valid because `x ≥ ⌊√x⌋` for all
  `x ≥ 0`).
- Loop while `lo < hi`.
- **`mid = (lo + hi + 1) // 2`** — the `+1` biases upward. Without it, when `hi == lo + 1` the
  midpoint equals `lo`, the true branch sets `lo = lo`, and the loop never terminates. The
  `+1` is forced by the assignment `lo = mid`, not chosen.
- True branch keeps `mid` (`lo = mid`); false branch discards it (`hi = mid - 1`).

**e. Dry run** — `x = 8`:

| iter | lo | hi | `mid = (lo+hi+1)//2` | `mid*mid` | `≤ 8`? | action |
|---|---|---|---|---|---|---|
| 1 | 0 | 8 | 4 | 16 | no | `hi = 3` |
| 2 | 0 | 3 | 2 | 4 | yes | `lo = 2` |
| 3 | 2 | 3 | 3 | 9 | no | `hi = 2` |
| — | 2 | 2 | — | — | — | `lo == hi` → return **2** |

**f. Code** (executed; equals `math.isqrt(x)` for every `x < 5000` and at `x = 2⁶²`):

```python
def mySqrt(x: int) -> int:
    lo, hi = 0, x
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid * mid <= x:
            lo = mid                 # mid is feasible, keep it
        else:
            hi = mid - 1             # mid is infeasible, discard it
    return lo
```

**g. Complexity.** Time **O(log x)** — the interval `[lo, hi]` halves each iteration, so ~31
iterations at `x = 2³¹−1`; each does one multiply. Space **O(1)**. (Outside the artificial
"no builtins" constraint, `math.isqrt(x)` is both faster and exact — use it.)

## 5. Correctness / invariant proof — and the concrete float failures

**Binary search invariant:** `lo ≤ ⌊√x⌋ ≤ hi` holds at every iteration.
*Initialisation:* `0 ≤ ⌊√x⌋ ≤ x` for `x ≥ 0` ✓.
*Maintenance:* if `mid² ≤ x` then `mid ≤ ⌊√x⌋`, so raising `lo` to `mid` preserves the lower
bound. If `mid² > x` then `mid > ⌊√x⌋`, so `⌊√x⌋ ≤ mid − 1` and lowering `hi` is safe ✓.
*Termination:* the `+1` bias guarantees `mid > lo` whenever `lo < hi`, so each iteration
strictly shrinks `hi − lo`. At `lo == hi` the invariant pins the answer. ∎

**Why `int(x ** 0.5)` is not a substitute — three real failing inputs, all executed.**

**Failure 1 — the floor sqrt comes out too large.**
```
n = 4503599761588224        # = (2**26 + 1)**2 - 1
int(n ** 0.5)  -> 67108865  # WRONG
math.isqrt(n)  -> 67108864  # RIGHT
67108865**2 = 4503599761588225 > n
```
`n` is just below a perfect square. `float(n)` rounds *up* to that square, `sqrt` returns the
integer exactly, and `int()` truncates nothing. **`mySqrt` returns an answer whose square
exceeds the input.**

**Failure 2 — a perfect square reported as not a perfect square.**
```
n = (10**16 + 1) ** 2 = 100000000000000020000000000000001
int(n ** 0.5)      -> 10000000000000002     # WRONG, off by +1
math.isqrt(n)      -> 10000000000000001     # RIGHT
int(n**0.5)**2 == n  ->  False              # "not a square" — but it IS
math.isqrt(n)**2 == n ->  True
```
This is the LC 367 killer: the naive perfect-square test gives the wrong **boolean**.

**Failure 3 — the conversion itself is impossible.**
```
(10**400) ** 0.5   ->  OverflowError: int too large to convert to float
math.isqrt(10**400) == 10**200   ->  True
```
Above `~1.8·10³⁰⁸` there is no double at all. `math.isqrt` never converts, so it never fails.

**Root cause, once:** a double has a 53-bit mantissa. Integers above `2⁵³ ≈ 9.007·10¹⁵` cannot
all be represented, so `float(n)` is already a different number before `sqrt` is even called.
`math.isqrt` runs an integer Newton iteration and is exact for every input.

## 6. Common mistakes, with concrete counterexamples

**M1 — `int(x ** 0.5)` or `int(math.sqrt(x))` as a floor square root.** Three failing inputs
above. Use `math.isqrt`.

**M2 — `int(a / b)` for integer division.** Two bugs at once. Precision: `int(10**18 / 3)`
gives `333333333333333312`, while `10**18 // 3 == 333333333333333333`. Sign: `int(-7 / 3)` is
`-2` (truncation) but `-7 // 3` is `-3` (floor). Pick deliberately; know which you wrote.

**M3 — `==` on floats.** `0.1 + 0.2 == 0.3` is `False`. `sum([0.1]*10) == 1.0` is `False`.
Use `math.isclose` — with `abs_tol` if either side can be zero.

**M4 — `round` doing what you expect.** `round(2.675, 2)` returns **2.67**, not 2.68, because
2.675 is stored as 2.67499999… Also `round(0.5) == 0` and `round(1.5) == 2` — banker's
rounding, on purpose. For money, use `decimal.Decimal`.

**M5 — `int(2.675 * 100)`.** Returns **267**, not 268. Multiplying by a power of ten to "get
an integer" out of a float does not do that.

**M6 — believing unbounded ints mean no overflow bugs.** LC 7 has a mandatory 32-bit clamp;
Python computes the too-large value happily and you fail the test. The absence of a crash is
not the absence of a bug.

**M7 — `float('inf')` in an integer DP.** Correct and idiomatic in Python, but it makes the
array heterogeneous and any comparison with a big int is exact only because `inf` compares
greater than every int. Prefer a large sentinel int (`10**18`) if you may later do arithmetic
on the value — `inf - 1 == inf`, which silently breaks `dp[i] = dp[j] + 1`.

## 7. Interview variations

- **LC 367 Valid Perfect Square** — `r = math.isqrt(n); return r*r == n`. Without builtins,
  the same binary search, or Newton's method on integers.
- **LC 50 Pow(x, n)** with a float base — precision accumulates through `log n` squarings;
  judges accept `1e-5`. Compare with `math.isclose`, never `==`.
- **LC 29 Divide Two Integers** — no `/`, no `*`, clamp to `[−2³¹, 2³¹−1]`; the answer for
  `INT_MIN // −1` is `INT_MAX` by the problem's clamp rule, which is the only interesting case.
- **Exact rational comparison** — to compare `a/b` with `c/d` without floats, compare `a*d`
  with `c*b` (flipping the inequality if `b*d < 0`). Python handles the big products exactly.
  `fractions.Fraction` if you need arithmetic, not just comparison.
- **Money** — `decimal.Decimal('0.1') * 3 == Decimal('0.3')` is `True`. Floats never are.
- **In C++/Java** — `mid = lo + (hi - lo) // 2` avoids `lo + hi` overflowing. Unnecessary in
  Python; write it anyway if the interview is language-agnostic, and say why.

## 8. Practice — no solutions

**Entry ticket**
- 69. Sqrt(x)
- 367. Valid Perfect Square
- 7. Reverse Integer

**Core**
- 29. Divide Two Integers
- 50. Pow(x, n)
- 1015. Smallest Integer Divisible by K
- 166. Fraction to Recurring Decimal

**Stretch**
- 65. Valid Number
- 640. Solve the Equation
- 972. Equal Rational Numbers

---

# Pattern 9 — Randomised sampling

## 1. Intuition, no code

Two different problems, one shared idea: **make each candidate's probability come out right by
construction, then prove it by induction.**

**Weighted pick.** Lay the weights end to end on a number line: item `i` occupies an interval
of length `w[i]`. Throw a uniform dart at `[0, total)`. The chance it lands in item `i`'s
interval is `w[i]/total` — exactly what we want. "Which interval did the dart hit?" is
"which prefix sum first exceeds the dart", which is a binary search. Preprocess once
(O(n) prefix sums), query in O(log n).

**Reservoir sampling.** You are handed a stream of unknown length and must return a uniformly
random element, using O(1) memory. Keep one candidate. When the `i`-th element arrives, replace
the candidate with probability `1/i`. Why that works: the new element is kept with probability
`1/i` (right), and any earlier element survives if it was the candidate (`1/(i−1)` by induction)
**and** was not evicted (`1 − 1/i = (i−1)/i`), giving `1/(i−1) · (i−1)/i = 1/i` (right too).
The induction is one line and it is the entire proof.

Reservoir is what you use when you **cannot** build prefix sums — because you do not know `n`,
or cannot store the data.

## 2. Recognition — how to spot it in an unseen problem

- "Pick an index **at random**, with probability **proportional to** its weight" → prefix sums
  + binary search.
- "**Unknown length**", "**stream**", "you may traverse the list only once", "O(1) extra
  space" → reservoir.
- "Pick a random element that is **not blacklisted**" → remap to a dense range (LC 710).
- "Insert / delete / getRandom in O(1)" → array + index map (LC 380), not this pattern —
  that's design (file 32).

**Where it looks applicable and is not:** *LC 384 Shuffle an Array* is **Fisher–Yates**, not
sampling; you want a uniformly random *permutation*, and the correctness argument is different
(each of `n!` orderings equally likely). Using repeated weighted picks would produce duplicates.

## 3. Minimal template, derived from the invariant

**Invariant (weighted pick):** `pre[i] = w[0] + … + w[i]`, so item `i` owns the integer targets
`[pre[i-1], pre[i])` — a block of exactly `w[i]` values.

- Draw `target` uniformly from `{0, 1, …, total−1}` — `random.randrange(total)`.
- We need the smallest `i` with `pre[i] > target`. That is **`bisect_right`**, by definition
  (`bisect_right` returns the first index whose value is strictly greater).
- `bisect_left` returns the first index with `pre[i] >= target`, which is **off by one at every
  block boundary**.

```python
import bisect, random

class Solution:
    def __init__(self, w):
        self.pre = []
        t = 0
        for x in w:
            t += x
            self.pre.append(t)
        self.total = t

    def pickIndex(self) -> int:
        target = random.randrange(self.total)          # uniform on 0 .. total-1
        return bisect.bisect_right(self.pre, target)   # first prefix strictly greater
```

**Reservoir**, derived directly from the induction in part 1:

```python
def reservoir_one(stream, rng):
    chosen = None
    for i, x in enumerate(stream, start=1):
        if rng.randrange(i) == 0:      # keep the new element with probability 1/i
            chosen = x
    return chosen

def reservoir_k(stream, k, rng):
    res = []
    for i, x in enumerate(stream):
        if i < k:
            res.append(x)              # fill the reservoir
        else:
            j = rng.randrange(i + 1)   # uniform on 0..i
            if j < k:
                res[j] = x             # evict a uniformly random incumbent
    return res
```
Note `enumerate(..., start=1)`: the counter must be 1 on the first element, so that
`randrange(1)` is forced to 0 and the first element is always taken. Empirically verified:
`reservoir_one` over 5 items, 200,000 trials →
`{0: 0.1974, 1: 0.1991, 2: 0.2002, 3: 0.2019, 4: 0.2015}`, all within 0.01 of 0.2.
`reservoir_k(range(6), 2)` over 120,000 trials → every element included with probability
0.3317–0.3348, against the expected `2/6 = 0.3333`.

## 4. Worked example — LC 528 Random Pick with Weight

**a. Statement.** Given a positive-integer array `w`, implement `pickIndex()` returning index
`i` with probability `w[i] / sum(w)`. Constraints: `1 <= len(w) <= 10**4`,
`1 <= w[i] <= 10**5`, up to `10**4` calls.

**Thought process — what actually goes through your head, in order:**

1. *The constraints deliberately separate two quantities.* `len(w) ≤ 10⁴` but `w[i] ≤ 10⁵`, so
   `Σw` reaches 10⁹ while `n` stays at 10⁴. A setter who bounds those independently is telling
   me the intended solution scales with **n, not with Σw**. The other reading is "up to 10⁴
   calls": there is a build phase and a query phase, so I am allowed to pay once and must be
   cheap per call. "Probability proportional to its weight" is the sampling cue.
2. *First idea: expand the weights.* Build an array holding index `i` repeated `w[i]` times and
   call `random.choice` on it. It is obviously correct and it is the right mental picture.
   **Rejected on memory, not time:** `Σw = 10⁹` entries is a multi-gigabyte list, dead on
   arrival at the constraint limits. What I want is to keep the picture and throw away the
   array.
3. *Second idea: store only the boundaries.* The expanded array is `n` constant blocks; all I
   ever need to know is which block a dart lands in, and the blocks are delimited by the
   **prefix sums** — `n` numbers instead of `Σw`. Draw `target = randrange(total)` uniformly on
   `[0, total)`; index `i` owns exactly the `w[i]` targets in `[pre[i-1], pre[i])`, so its
   probability is `w[i]/total` by construction.
4. *The pattern becomes visible when I rephrase "which block contains target" as "the smallest
   index with `pre[i] > target`"* — that sentence **is** the definition of `bisect_right`, and
   phrasing it that way is what protects me from the classic bug rather than luck. I pin the
   pairing out loud before writing a line: 0-based `randrange(total)` with `bisect_right`, or
   1-based `randrange(1, total+1)` with `bisect_left`. Mixing them gives `P(index 0) = 0.5` on
   `w = [1, 3]` where the truth is 0.25 — a bug that returns a valid index every single time
   and only fails the *distribution*, which no smoke test catches.

**b. Brute force.** Build an array containing index `i` repeated `w[i]` times, then pick
uniformly. Correct, and **O(Σw) = 10⁹** memory at the constraint limits. Dead on arrival.

**c. The key observation.** You do not need the expanded array, only the **boundaries** between
its blocks — and those are the prefix sums. `n` numbers instead of `Σw`.

**d. Derivation.** Prefix sums give the block ends. A uniform integer target in `[0, total)`
lands in block `i` iff `pre[i-1] <= target < pre[i]`. Rearranged: `i` is the **smallest index
with `pre[i] > target`** → `bisect_right`. Construction is O(n) once; each query is one
`randrange` and one binary search.

**e. Dry run** — `w = [1, 3, 2, 4]`, `pre = [1, 4, 6, 10]`, `total = 10`:

| target | `bisect_right(pre, target)` | index returned |
|---|---|---|
| 0 | first `pre[i] > 0` → `pre[0]=1` | 0 |
| 1, 2, 3 | first `pre[i] > 1..3` → `pre[1]=4` | 1 |
| 4, 5 | first `pre[i] > 4,5` → `pre[2]=6` | 2 |
| 6, 7, 8, 9 | first `pre[i] > 6..9` → `pre[3]=10` | 3 |

Counts per index: 1, 3, 2, 4 — exactly `w`. *Empirically over 400,000 calls:*
`{0: 0.0998, 1: 0.3003, 2: 0.2002, 3: 0.3997}` against the exact `{0.1, 0.3, 0.2, 0.4}`.

**f. Code** — as in part 3 (executed, with the frequency test above and `pre == [1,4,6,10]`
asserted).

**g. Complexity.** Construction **O(n)** time and **O(n)** space — one pass, one array of
prefix sums. Each `pickIndex` is **O(log n)** — binary search over `n` boundaries. Total for
`q` queries: O(n + q log n) = 10⁴ + 10⁴·14. The brute force would have been O(Σw) = 10⁹ space.

## 5. Correctness / invariant proof

**Weighted pick.** `randrange(total)` is uniform on `{0,…,total−1}`, each with probability
`1/total`. Index `i` is returned exactly for `target ∈ [pre[i−1], pre[i])` (with `pre[−1] = 0`),
a set of exactly `pre[i] − pre[i−1] = w[i]` integers. So `P(i) = w[i]/total`. ∎
The blocks are disjoint and cover `[0, total)`, so the probabilities sum to 1 and **zero-weight
entries are never returned** — verified: with `w = [1,0,2]`, `pre = [1,1,3]` and index 1 is
returned for no target at all.

**Reservoir, k = 1.** Claim: after processing `i` elements, each has been chosen with
probability `1/i`.
*Base `i = 1`:* the first element is taken with probability `randrange(1) == 0`, i.e. 1 = 1/1 ✓.
*Step:* element `i` is chosen with probability `1/i` directly. An earlier element `j < i` is
still held iff it was held after `i−1` steps (probability `1/(i−1)` by hypothesis) and was not
replaced at step `i` (probability `1 − 1/i`). So
`P = (1/(i−1)) · ((i−1)/i) = 1/i` ✓. ∎
Note the proof needs no knowledge of the total length — which is precisely why it works on a
stream.

**Reservoir, general k.** Same induction: after `i ≥ k` elements each has probability `k/i`.
Element `i` enters with probability `k/(i+1)` (`j < k` out of `i+1` choices); an incumbent
survives with probability `(k/i)·(1 − (k/(i+1))·(1/k)) = (k/i)·(i/(i+1)) = k/(i+1)` ✓. ∎

## 6. Common mistakes, with concrete counterexamples

**M1 — `bisect_left` with a 0-based target.** Exhaustively, with `w = [1, 3]` and
`pre = [1, 4]`, over the whole sample space `target ∈ {0,1,2,3}`:

| target | `bisect_left` | `bisect_right` |
|---|---|---|
| 0 | 0 | 0 |
| 1 | **0** | 1 |
| 2 | 1 | 1 |
| 3 | 1 | 1 |

`bisect_left` gives `P(index 0) = 2/4 = 0.5`; the correct value is `1/4 = 0.25`. *Both columns
executed.* The other correct pairing is a **1-based** target: `randrange(1, total+1)` with
`bisect_left` — verified to give `{0: 1, 1: 3}` as well. Pick one pairing and be able to say
why it matches.

**M2 — `random.randint(0, total)` instead of `randrange(total)`.** `randint` is **inclusive on
both ends**, so it can return `total`, which is past the last boundary; `bisect_right` then
returns `len(pre)` — an **IndexError** when you use it, or a silently wrong index. Use
`randrange(total)`.

**M3 — rebuilding the prefix sums inside `pickIndex`.** Turns an O(log n) query into O(n).
With 10⁴ calls over 10⁴ weights that is 10⁸ operations instead of 1.4·10⁵.

**M4 — reservoir with `randrange(i)` where `i` starts at 0.** `randrange(0)` raises
`ValueError: empty range`. The counter must start at 1 (or use `randrange(i+1)` with `i` from
0). Off-by-one here makes element 0 be chosen with probability 1 and never replaced.

**M5 — a "shuffle then take the first" reservoir.** Requires storing everything — O(n) space,
defeating the entire purpose, and impossible on an unbounded stream.

**M6 — testing randomness with one run.** A single call proving nothing is not a test. Run
10⁵+ trials and compare empirical frequencies against the target within a stated tolerance,
which is what every claim in this section did.

## 7. Interview variations

- **LC 382 Linked List Random Node** — reservoir over a list you may traverse once, O(1) space.
  *Verified over 300,000 calls on a 4-node list: 0.2510 / 0.2495 / 0.2495 / 0.2500.*
```python
import random

class Solution:
    def __init__(self, head):
        self.head = head

    def getRandom(self) -> int:
        result, node, i = 0, self.head, 1
        while node:
            if random.randrange(i) == 0:     # keep this node with probability 1/i
                result = node.val
            node = node.next
            i += 1
        return result
```
  Time **O(n)** per call — one full traversal, unavoidable without knowing the length. Space
  **O(1)**. The follow-up ("what if the list is huge and the length unknown?") is the whole
  point of the problem; if you precompute the length into an array you have answered a
  different question. If many queries are expected and the list *is* finite, converting to an
  array once is the better engineering answer — say both.

- **LC 398 Random Pick Index** — return a random index of a target value. Reservoir over the
  matching positions gives O(1) space with a single pass; a `defaultdict(list)` built once
  gives O(1) queries with O(n) space. Name the trade-off.
- **LC 710 Random Pick with Blacklist** — remap the blacklisted indices below `n − |B|` onto
  the whitelisted ones above it, then a single `randrange(n - len(B))`.
- **LC 470 Implement Rand10() Using Rand7()** — rejection sampling. The key point is that
  you cannot get a uniform 1..10 by any arithmetic on a single `rand7()`; you build `rand49`
  and reject the tail.
- **Weighted pick with *updates*** — prefix sums are static. If weights change, use a **Fenwick
  tree** over the weights and binary-search on it (file 28). O(log n) per update and per query.
- **Sampling `k` from a stream** — `reservoir_k` above.
- **LC 384 Shuffle an Array** — Fisher–Yates: `for i from n-1 down to 1: swap(a[i],
  a[randrange(i+1)])`. Swapping with `randrange(n)` instead of `randrange(i+1)` is the classic
  bug — it produces `nⁿ` equally likely execution paths mapped onto `n!` permutations, and `n!`
  does not divide `nⁿ`, so the distribution **cannot** be uniform.

## 8. Practice — no solutions

**Entry ticket**
- 382. Linked List Random Node
- 384. Shuffle an Array

**Core**
- 528. Random Pick with Weight
- 398. Random Pick Index
- 380. Insert Delete GetRandom O(1)
- 470. Implement Rand10() Using Rand7()

**Stretch**
- 710. Random Pick with Blacklist
- 519. Random Flip Matrix
- 497. Random Point in Non-overlapping Rectangles

---

# Pattern-to-signal summary

| # | Pattern | Signal in the statement | The move | Cost |
|---|---|---|---|---|
| 1 | GCD / Euclid | "common divisor", "divides", "reduce", "largest repeating unit" | replace `(a,b)` with `(b, a mod b)` | O(log min) |
| 2 | Sieve / factorise | "primes up to n", "prime factors", "coprime" | strike multiples from `i*i`; SPF table | O(n log log n) |
| 3 | Modular arithmetic | "modulo 10^9 + 7" | reduce after every op; division → `pow(b, m-2, m)` | O(log m) per inverse |
| 4 | Counting | "how many ways/paths/arrangements" | find the bijection; `C(n,r)`; incl–excl | O(1) after O(n) precompute |
| 5 | Fast exponentiation | `n ≤ 10**18` + a linear recurrence | binary expansion of the exponent | O(k³ log n) |
| 6 | Digits & bases | "reverse", "palindrome number", "base k", "digit sum" | `divmod(n, b)` pop loop | O(log_b n) |
| 7 | Geometry | coordinate pairs + area / orientation | integer cross product; shoelace | O(1) per primitive |
| 8 | Exactness | "32-bit", "integer square root", ratios | `math.isqrt`, `//`, never `== ` on floats | O(1) |
| 9 | Sampling | "at random proportional to", "stream of unknown length" | prefix sums + `bisect_right`; reservoir | O(log n) / O(1) space |

---

# The five mistakes most likely to cost points

**1. `(a ** b) % m` instead of `pow(a, b, m)`.** *Measured*: 144 ms vs 0.002 ms, with an
809,152-digit intermediate — and at realistic exponents it simply does not finish. This is the
single most common way a correct modular solution times out.

**2. Dividing under a modulus.** `(a // b) % m` is not `a·b⁻¹ mod m`. With `a=10, b=4, m=7`:
2 versus the correct 6. Any average, probability, or `n!/(k!(n−k)!)` computed after reduction
needs `pow(b, m-2, m)`. And Fermat's formula is silently wrong on a composite modulus —
`m = 9`, `a = 2` gives 2 instead of 5.

**3. `int(x ** 0.5)` as an integer square root.** At `n = 4503599761588224` it returns 67108865
whose square *exceeds* `n`; at `n = (10**16+1)**2` the perfect-square test returns `False` for
a perfect square; at `10**400` it raises `OverflowError`. Use `math.isqrt`, always.

**4. The wrong `bisect` (or the wrong `range`) in weighted sampling.** `bisect_left` with a
0-based target gives `P(index 0) = 0.5` on `w = [1, 3]` where the truth is 0.25 — a bug that
passes every "does it return a valid index" test and fails the distribution. Pair a 0-based
`randrange(total)` with `bisect_right`, or a 1-based target with `bisect_left`.

**5. Sieve boundary errors.** `range(2, int(n**0.5))` without `+1` reports **49 as prime**.
And in LC 204, "strictly less than n" means `countPrimes(3) == 1`; an inclusive array returns
2. Both are one character, both fail the submission.

---

## Related files

The framework that tells you to compute a target complexity *before* choosing between O(√n),
O(log n) and O(1) → **00**. Why `n ≤ 10**18` forces a logarithmic algorithm → **01**
(constraints → complexity table).

Prefix sums, the substrate of Pattern 9 and of residue counting → **04**, **07**.
Binary search on a monotone predicate, used by LC 69 and LC 1201 → **08**.
Floyd's cycle detection, borrowed by LC 202 → **10**.
Recursion and induction, the proof technique used throughout → **16**.
DP, where LC 279 and the small-`n` versions of every matrix-power problem actually live →
**24**, **25**.
XOR and bit tricks, adjacent to but distinct from number theory → **26**.
Fenwick trees, for weighted sampling with *updates* → **28**.
Competitive-programming extras — segmented sieve, Möbius, NTT, Pollard's rho → **31**.
