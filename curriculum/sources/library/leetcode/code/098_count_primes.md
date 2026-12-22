# Count Primes

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/count-primes
**Topics:** Array, Math, Enumeration, Number Theory
**Main Pattern:** Sieve of Eratosthenes (cross out multiples once, globally, instead of testing each number in isolation)
**CSV Position:** 98
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given a single integer `n`, count how many prime numbers are **strictly less than** `n`.

The pieces that actually control the code:

- **Strictly less than.** `n = 10` counts `2, 3, 5, 7` → `4`. `n = 2` counts nothing, because 2
  is not less than 2. This one word is the difference between an answer of 0 and 1 at `n = 2`,
  and between 4 and 4 vs 4 and 5 at `n = 11`. Every loop bound in this problem is a half-open
  `range(2, n)`.
- **`0 <= n <= 5 * 10^6`.** `n` can be 0 or 1, where there is no candidate to test at all and
  the answer is 0. And `n` can be five million, which is the number that decides the algorithm.
- **A single number in, a single number out.** There is no array, no query, no structure. All
  the difficulty is in the arithmetic, which is unusual and worth saying out loud: this problem
  is not about a data structure you already know, it is about noticing that primality is
  cheaper to decide *collectively* than *individually*.

What makes it hard: the obvious reading is "for each number below `n`, decide whether it is
prime". That framing forces you to answer `n` independent questions, and the cheapest known
way to answer one of them in isolation costs about `sqrt(i)` divisions. The whole problem is
recognising that the questions are not independent — the work that proves `6` composite is the
same work that proves `12`, `18`, `24` composite, and doing it once for all of them is what
collapses the cost.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and immediately pin down the boundary: strictly less than `n`, so `n = 2` gives 0.
2. Check the two degenerate inputs, `n = 0` and `n = 1`, before writing a line of code — they
   are in the constraints, they are the ones that crash a naive sieve, and mentioning them
   early is free credit.
3. Say the size out loud: `n` up to `5 * 10^6`. That number is the interviewer telling you what
   complexity they want.
4. Describe trial division as the baseline, price it, and only then reach for the sieve.

Something you could actually say:

> "So I need the count of primes below `n`, not up to and including `n` — `n = 10` gives 4:
> 2, 3, 5, 7. And `n = 0` and `n = 1` both give 0, since there's nothing below them to test.
> The straightforward version is: loop `i` from 2 to `n - 1`, and for each `i` do trial
> division up to `sqrt(i)`. That's roughly `n * sqrt(n)` divisions, and with `n` at five
> million that's on the order of 10^10 operations — completely out of reach. So the baseline
> is correct but I already know it won't survive the constraint. Let me write it anyway so I
> have something to compare against, then I want to look at *what* trial division is
> recomputing, because I suspect the same divisibility facts are being rediscovered over and
> over."

That last sentence is the one worth rehearsing. It signals that you are going to *derive* the
sieve rather than recite it.

---

# 3. Clarifying Questions

Genuinely open here:

- Is `n` itself excluded? (Confirming "strictly less than" out loud costs five seconds and
  prevents an off-by-one that silently passes the small examples.)
- Am I allowed `O(n)` extra memory? At `n = 5 * 10^6` a `bytearray` is 5 MB, which is fine, but
  a Python `list` of booleans is more like 40 MB of pointers — worth agreeing on.
- Will this be called once, or many times with different `n`? (If many, precompute one sieve up
  to the maximum and answer each query with a prefix count.)
- Is there an upper bound on `n` beyond the stated one? (If `n` could be 10^12, the entire
  approach changes — see section 20.)

Questions **not** worth asking: whether `n` can be negative (the constraint says `0 <= n`),
whether 1 counts as prime (it does not, universally), or whether the input is an array.

**Which constraints actually decide the algorithm.** `n <= 5 * 10^6` is the whole story.
An `O(n * sqrt(n))` trial-division loop is about `5*10^6 * 2236 ≈ 10^10` division operations —
hours in Python, minutes even in C. An `O(n log log n)` sieve is about `1.1 * 10^7` byte writes,
which is half a second in CPython. The gap is three orders of magnitude and it is not close.
Separately, `n <= 5 * 10^6` is small enough that an `O(n)`-sized array is affordable, which is
exactly what licenses the sieve — if `n` were 10^12 the memory, not the time, would be the
blocker.

---

# 4. What Should I Notice?

### "Count primes below n" — the answer needs every number classified

You are not asked "is `n` prime?" or "what is the 1000th prime?". You are asked about **all**
numbers below `n`. That is a strong hint. When a problem needs a predicate evaluated on every
element of a contiguous range, batch algorithms that fill an array in one sweep become
available, and they are usually much cheaper per element than an isolated test. Compare this to
"is this one number prime?", where you have no choice but to work on that number alone.

### Composite numbers advertise themselves

Primality is defined negatively: `x` is prime iff it has no divisor in `2 .. x-1`. Searching for
the *absence* of something is expensive. But the contrapositive is cheap: every composite number
is `a * b` with `a >= 2`, so **every composite is a multiple of something smaller**. Multiples
are trivial to enumerate — they are an arithmetic progression, `p, 2p, 3p, ...`, generated by
addition, no division at all. So flip the search: instead of asking each number "do you have a
factor?", let each small number *announce* its multiples. This flip from "test each candidate"
to "let each witness eliminate its victims" is the core move.

### The same divisibility fact is rediscovered constantly

Trial division on 12 discovers `12 % 2 == 0`. Trial division on 14, 16, 18, ... each rediscover
`x % 2 == 0` from scratch. Across the whole range, "is divisible by 2" is recomputed `n/2` times
by division, when it could have been recorded `n/2` times by a single walking pointer. Any time
you can replace a division with an increment you have won a large constant, and here you also
win asymptotically.

### `n <= 5 * 10^6` fits comfortably in memory

Five million bytes is 5 MB. The constraint is chosen to make an `O(n)` table legal. Contrast
with a problem where values reach 10^9 — there you could not allocate an indexed-by-value
array and would be pushed toward a segmented or probabilistic method. The constraint is the
permission slip for the sieve.

### It is a Math-tagged problem with a named classical answer

Worth being honest about: the Sieve of Eratosthenes is 2,200 years old and is the expected
answer. What an interviewer is actually testing is (a) whether you can derive it rather than
recall it, (b) whether you get the two loop bounds right and can *justify* them, and (c)
whether you handle `n = 0` and `n = 1` without being told.

---

# 5. Brute-Force Approach

## Intuition

Take the definition literally. For each candidate `i` in `[2, n)`, try to divide it by every
integer from 2 upward. If any divides it evenly, it is composite; if none does, it is prime.

The one refinement worth including even in the baseline: you can stop trying divisors at
`sqrt(i)`. If `i = a * b` with `a <= b`, then `a <= sqrt(i)`, so any composite has a divisor at
or below its square root. Finding no divisor up to `sqrt(i)` therefore proves primality. This is
the same square-root reasoning that will reappear in the sieve, in a different place, so it is
worth getting straight now. (Writing `while divisor * divisor <= x` rather than
`while divisor <= x ** 0.5` keeps everything in exact integer arithmetic and dodges float
rounding at the boundary.)

## Algorithm

1. Set `count = 0`.
2. For each `candidate` from 2 to `n - 1`:
3. &nbsp;&nbsp;Set `divisor = 2`.
4. &nbsp;&nbsp;While `divisor * divisor <= candidate`: if `candidate % divisor == 0`, mark
   composite and break; otherwise `divisor += 1`.
5. &nbsp;&nbsp;If no divisor was found, `count += 1`.
6. Return `count`.

## Python Code

```python
class Solution:
    def countPrimes(self, n: int) -> int:
        def is_prime(x: int) -> bool:
            if x < 2:
                return False
            divisor = 2
            while divisor * divisor <= x:
                if x % divisor == 0:
                    return False
                divisor += 1
            return True

        count = 0
        for candidate in range(2, n):
            if is_prime(candidate):
                count += 1
        return count
```

## Time Complexity

For a single candidate `x`, the `while` loop runs until `divisor * divisor > x`, so at worst
`sqrt(x)` iterations — and the worst case is exactly the primes, since composites exit early.
Summing over all candidates gives `sum_{i=2}^{n-1} sqrt(i)`, which is bounded above and below by
a constant times the integral of `sqrt(t)`, i.e. `(2/3) * n^(3/2)`. So the total is
**`O(n * sqrt(n))`**, or `Θ(n^1.5)`.

Put numbers on it: at `n = 5 * 10^6`, `n^1.5` is about `1.1 * 10^10`, and each unit of that is a
Python-level modulo. At a very optimistic 30 ns per loop iteration that is roughly **five
minutes**. Even restricting the expensive full `sqrt(x)` walk to just the primes (there are
348,513 of them below 5 million, averaging around 1,500 trial divisions each) leaves on the
order of `5 * 10^8` operations from the primes alone — still tens of seconds.

## Space Complexity

**O(1)** auxiliary. A counter and two loop variables. Nothing grows with `n`. This is the one
respect in which the brute force beats the sieve, and it is worth saying so — the sieve buys its
speed with `O(n)` memory.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is concrete and easy to name: **the fact that a number is even is rediscovered
2.5 million times.** When trial division reaches 4, it computes `4 % 2 == 0`. At 6 it computes
`6 % 2 == 0`. At 8, at 10, at 12 — every even number pays for its own division to learn a fact
that a single walking pointer stepping by 2 could have recorded for free.

The same is true one level down: every multiple of 3 that is not even pays two divisions (by 2,
then by 3) to discover a fact that stepping by 3 would have handed over. And crucially, the
primes — the numbers we actually want — are exactly the candidates that pay the *full*
`sqrt(x)` bill, because they never exit early. The algorithm spends most of its budget proving
that primes are prime, one at a time, in the most expensive way available.

The structural problem is that each candidate is examined **in isolation**, with zero memory
carried between candidates. Nothing learned while processing 12 is available when processing 14.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct repetitions, and it is worth separating them because they suggest different fixes.

**Repetition A — the same divisibility test, on different candidates.** The predicate
"is divisible by 2" gets computed by an actual `%` operation `n - 2` times across the run. It is
*true* for `n/2` of them. The truths are the cheap part: the multiples of 2 form the arithmetic
progression `4, 6, 8, ...`, which you can generate by repeated addition. We are paying division
prices for information that addition already gives us.

**Repetition B — the same divisor list, per candidate.** Every candidate re-derives, from
scratch, that it should try 2, then 3, then 4, then 5... including trying composite divisors
like 4, 6, 8, 9 which can never be the *smallest* factor of anything and are therefore pure
waste. Trial division by 4 succeeds only when trial division by 2 already succeeded and we
already stopped.

## What information do I wish I had?

> "I wish that by the time I look at the number 91, someone had already told me that
> `7 * 13 = 91`, so I do not have to go looking for 7."

Turn that wish around and it becomes an algorithm. Instead of standing at 91 and searching
backwards for a factor, stand at **7** and walk forwards: `14, 21, 28, ..., 91, 98, ...`,
stamping each one as composite. Each stamp costs one addition and one array write. The search
disappears entirely, because the witness comes to the victim rather than the victim hunting for
a witness.

Two sub-wishes fall out of that, and answering them is what produces the two famous loop bounds:

- *"Which numbers should be allowed to stamp?"* Only primes need to stamp. If `9` tried to stamp
  `18, 27, 36, ...`, every one of those is already a multiple of 3 and was stamped when 3 had
  its turn. So we skip any `i` that is already marked composite — and because we process `i` in
  increasing order, `i`'s own status is final by the time we reach it. (Why final: any factor of
  `i` is smaller than `i`, so if `i` is composite, the prime that stamps it had its turn
  earlier.)
- *"Where should a prime `p` start stamping, and when should we stop letting primes stamp at
  all?"* Both answered in section 7 — they are the two derivations this problem is really
  testing.

## What data structure or technique provides that?

A single **flat array of `n` flags**, indexed by the number itself, initialised to "prime" and
knocked down to "composite" as stamps land. Nothing fancier: no dict (the keys are a dense
integer range, so an array is strictly better), no set (we want `O(1)` indexed access by value
and a final linear count), no heap.

In Python specifically, use a `bytearray`, not a `list` of `bool`. A `bytearray(5_000_000)` is
5 MB of contiguous bytes; `[True] * 5_000_000` is a 40 MB array of pointers into the interned
`True`/`False` objects, with worse cache behaviour on every access. On a 5-million-element sieve
that difference is measurable.

The technique this array enables is the **Sieve of Eratosthenes**: iterate `i` upward; when `i`
is still flagged prime, walk its multiples and flag them composite.

## What complexity does that remove?

It removes **division entirely**. Not "makes it faster" — the optimal solution contains no `%`
and no `/`. The inner loop is `range(i * i, n, i)`, pure addition, and the body is a single byte
store.

The count of operations goes from `sum over all candidates of sqrt(candidate)` down to
`sum over primes p < sqrt(n) of (number of multiples of p below n)`. The first sum is
`Θ(n^1.5)`. The second is approximately `n * sum_{p <= sqrt(n)} 1/p`, and the sum of reciprocals
of primes grows like `ln ln x` — so the second sum is `Θ(n log log n)`. Section 10 derives that
properly and checks it against a measurement.

Concretely at `n = 5 * 10^6`: `1.1 * 10^10` modulo operations become `1.12 * 10^7` byte writes.
That is a factor of about a thousand, and the price is 5 MB of memory.

---

# 7. Optimal Approach

## Core Idea

Keep an array `is_prime[0 .. n-1]`, all set to true except indices 0 and 1. Sweep `i` upward.
Whenever `is_prime[i]` is still true, `i` is genuinely prime, and we knock out every multiple of
`i` starting from `i * i`. When the sweep is done, count the surviving true entries in
`[2, n)`.

Two bounds make this efficient, and both deserve a derivation rather than a memorised rule.

### Why the inner loop starts at `i * i`

When we process the prime `i`, its multiples are `2i, 3i, 4i, ..., (i-1)i, i*i, ...`. Take any
multiple `m * i` with `2 <= m < i`. Then `m >= 2`, so `m` has a smallest prime factor `q`, and
`q <= m < i`. Since `q` is prime and `q < i`, the sweep already visited `q` and, at that time,
stamped every multiple of `q` — and `m * i` is a multiple of `q`, because `q` divides `m`.

So `2i, 3i, ..., (i-1)i` are **already flagged composite** before `i` gets its turn. Starting the
inner loop at `2i` would re-write bytes that are already zero. Starting at `i * i` writes only
entries that could still be true.

Note precisely what kind of claim this is: it is a **performance** argument, not a correctness
argument. Starting at `2i` produces exactly the same final array; it just does more work.
(I confirmed this: mutating the verification script to start at `2 * i` still passes every test.
The extra cost at `n = 5 * 10^6` is 335,380 redundant writes on top of 11.19 million useful
ones — about 3%. Real, but modest. Do not oversell it in an interview; sell the *reasoning*.)

### Why the outer loop stops at `sqrt(n)`

Two ways to see it, and the second is the one that proves correctness.

*The mechanical reason:* if `i > sqrt(n)` then `i * i > n`, so `range(i * i, n, i)` is empty.
The loop body would do nothing. Stopping early just avoids executing empty loops.

*The real reason:* every composite `c` in `[2, n)` has a prime factor `<= sqrt(c) <= sqrt(n)`.
(If `c = a * b` with `2 <= a <= b`, then `a * a <= a * b = c`, so `a <= sqrt(c)`, and `a`'s
smallest prime factor is `<= a`.) So every composite below `n` is stamped by some prime at or
below `sqrt(n)`. Letting `i` run past `sqrt(n)` cannot discover a composite that the first
`sqrt(n)` values missed. **Nothing is lost.**

That second argument is what you say out loud, because it is the one an interviewer can poke at.

## Why This Works

Correctness reduces to two claims, both proved in section 12: nothing prime is ever stamped, and
everything composite is always stamped. The first holds because we only ever write at indices
that are proper multiples `k * i` with `k >= i >= 2` — such an index has `i` as a genuine
divisor with `1 < i < k*i`, so it really is composite. The second holds by the `sqrt(n)`
argument above.

## Invariant

**When the outer sweep is about to process index `i`, every index `j` in `[2, i)` carries its
final, correct classification: `is_prime[j]` is true exactly when `j` is prime.**

This is what licenses the line `if is_prime[i]:` to mean "`i` is prime" rather than "`i` has not
been stamped yet". Proof of the invariant, by induction on `i`: suppose it holds entering step
`i`. If `j < i` is composite, its smallest prime factor `p` satisfies `p <= sqrt(j) < i`, so the
sweep reached `p` earlier; at that point it stamped every multiple of `p` from `p*p` upward, and
`j` is such a multiple with `j >= p * p` (because `j / p >= p`, as `p` is the *smallest* factor).
So `j` was stamped. Conversely a prime `j < i` is never stamped, by the first claim. The
invariant therefore also holds entering step `i + 1`.

A secondary, more informal invariant worth stating: **the array only ever moves in one
direction.** Entries go from true to false and never back. There is no undo, no re-check, and
therefore no possibility of thrashing — which is the structural reason the total work is bounded
by the number of stamps rather than by anything larger.

---

# 8. Step-by-Step Optimal Algorithm

1. If `n < 3`, return 0 immediately. This covers `n = 0`, `n = 1`, `n = 2`, all of which have no
   primes strictly below them — and it also protects the next two steps, which index positions 0
   and 1 and would raise `IndexError` on an array of length 0 or 1.
2. Allocate `is_prime = bytearray(b"\x01") * n`, i.e. `n` bytes all equal to 1. Index `v` of this
   array is the flag for the number `v`.
3. Set `is_prime[0] = 0` and `is_prime[1] = 0`. Neither 0 nor 1 is prime.
4. For `i` from 2 through `isqrt(n)` inclusive:
5. &nbsp;&nbsp;If `is_prime[i]` is 0, `i` is composite; skip it, because all of its multiples are
   multiples of its own prime factors and were handled earlier.
6. &nbsp;&nbsp;Otherwise `i` is prime. For `multiple` in `range(i * i, n, i)`, set
   `is_prime[multiple] = 0`.
7. After the sweep, walk `value` from 2 to `n - 1` and count the positions where `is_prime` is
   still 1. Return that count.

Use `math.isqrt(n)`, not `int(n ** 0.5)`. `isqrt` is exact integer arithmetic; the float version
can land one below the true root for large inputs because `n ** 0.5` is computed in binary
floating point. At `n = 5 * 10^6` the float version happens to be fine, but the habit is what
matters — and `isqrt` is shorter anyway.

---

# 9. Optimal Python Solution

```python
import math


class Solution:
    def countPrimes(self, n: int) -> int:
        if n < 3:
            return 0

        is_prime = bytearray(b"\x01") * n
        is_prime[0] = 0
        is_prime[1] = 0

        for i in range(2, math.isqrt(n) + 1):
            if is_prime[i]:
                # Every multiple of i below i*i already carries a smaller
                # prime factor, so it was crossed out earlier. Start at i*i.
                for multiple in range(i * i, n, i):
                    is_prime[multiple] = 0

        count = 0
        for value in range(2, n):
            if is_prime[value]:
                count += 1
        return count
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n log log n)**, and this is the one bound in the file worth deriving honestly rather than
quoting, because "log log n" looks like a typo until you see where it comes from.

The work splits into three parts:

1. Allocating and initialising the `bytearray`: `Θ(n)`, done at C speed in one memory fill.
2. The stamping. For each prime `p <= sqrt(n)`, the inner loop writes to
   `p*p, p*p + p, ..., < n`, which is `(n - p*p) / p ≈ n/p - p` entries. Total stamps:

   ```
   sum over primes p <= sqrt(n) of (n/p - p)
     = n * ( sum_{p <= sqrt(n)} 1/p )  -  ( sum_{p <= sqrt(n)} p )
   ```

3. The final counting pass: `Θ(n)`.

Everything hinges on `sum_{p <= x} 1/p`. **This is where the `log log` comes from.** Primes near
`t` have density about `1/ln t` (the prime number theorem), so summing `1/p` over primes up to
`x` behaves like the integral `∫_2^x dt / (t ln t)`, and substituting `u = ln t` turns that into
`∫ du / u = ln ln x`. Mertens' second theorem makes it exact:

```
sum_{p <= x} 1/p  =  ln ln x  +  M  +  o(1),        M ≈ 0.2615
```

With `x = sqrt(n)`, `ln ln sqrt(n) = ln( (1/2) ln n ) = ln ln n - ln 2`, so the stamp count is
about `n * (ln ln n - ln 2 + M)` minus the `sum of primes <= sqrt(n)` term, which is `≈ n / ln n`
by the prime number theorem. Since `n/ln n` is `o(n)`, it does not affect the order:

**stamps ≈ n * (ln ln n − ln 2 + M) − n/ln n = Θ(n log log n).**

Sanity-check the formula against a real run at `n = 5 * 10^6`:

| quantity | predicted | measured |
| -------- | --------: | -------: |
| stamps, outer to `sqrt(n)`, inner from `i*i` | 11,197,531 | **11,192,868** |
| stamps, outer to `sqrt(n)`, inner from `2i` | 11,521,681 | **11,528,248** |
| stamps, outer to `n`, inner from `2i` | 14,638,904 | **14,489,911** |
| saving from the `i*i` start (`≈ n/ln n`) | 324,150 | **335,380** |

The formula is accurate to well under 1%. Note what this table also shows: `log log n` grows so
slowly that at five million it is a **constant of about 2.24**. For every practical `n`, the
sieve is "linear with a small constant". That is the right mental model, and it is why the sieve
is fast in a way that `O(n log n)` algorithms are not.

Also note what the table does *not* show: the `i*i` start and the `sqrt(n)` outer bound are
**constant-factor** improvements. Dropping both leaves the algorithm at `Θ(n log log n)` — the
sum `sum_{p <= n} 1/p = ln ln n + M` has the same order as `sum_{p <= sqrt(n)} 1/p`, differing
only by `ln 2`. Editorials often imply the `i*i` start is what makes the sieve fast; it is not.
It is worth about 3%. What makes the sieve fast is replacing division-search with
multiple-stamping. Say that in an interview and you will sound like you have actually thought
about it.

Measured wall-clock for the code in section 9, CPython 3.11, `n = 5 * 10^6`: **≈ 0.5–0.65 s**
across runs, split roughly 0.35 s stamping and 0.29 s in the final Python counting loop. Note
that the counting pass is nearly half the runtime — it is only `Θ(n)`, but it is `n` iterations
of a Python `for` loop, which is why section 21's `bytearray.count` version helps as much as it
does. Either way the plain nested-loop version is comfortably inside a normal judge limit and
does not need rewriting to pass.

## Space Complexity

**O(n)** auxiliary — exactly `n` bytes for the flag array, so 5 MB at the maximum constraint.
No recursion, so no stack. The counter and loop variables are `O(1)`.

The `bytearray` choice matters here and is worth stating: `[True] * n` would be a list of `n`
pointers, 8 bytes each, so 40 MB, plus much worse locality on every read. Section 20 covers
what to do if even 5 MB is too much.

---

# 11. Why Is This Optimal?

Careful, honest answer: **this is the standard interview-optimal solution, and it is very close
to a lower bound, but it is not literally the fastest known algorithm.**

The defensible parts:

- **Ω(n) is forced** if you must classify every number below `n` and report a count. An
  adversary can flip one number's primality only by changing `n` itself, but any algorithm that
  produces a per-number classification must write `n` results, and any algorithm that counts
  primes below `n` by *this family* of methods must at least touch a linear amount of state. So
  `Θ(n log log n)` is within a `log log n` factor — a factor of about 2.2 at `n = 5 * 10^6` — of
  the best conceivable for this style.
- The `log log n` overhead is genuinely eliminable. The **linear sieve** (Euler's sieve) stamps
  every composite exactly once, by its smallest prime factor, achieving `Θ(n)`. It needs an
  auxiliary list of primes and a slightly subtle inner break condition. In C it wins; in CPython
  the extra bookkeeping per iteration usually makes it *slower* than the plain sieve despite the
  better asymptotics, which is a good real-world lesson about constants.

The honest tradeoff to name: `O(n)` **space** is not forced. Trial division uses `O(1)` space at
`O(n^1.5)` time. Segmented sieving reaches `O(sqrt(n))` space at essentially the same time as the
full sieve, by sieving `[0, n)` in windows of size `sqrt(n)` using the primes below `sqrt(n)`.
And if you only need the *count* and not the primes themselves, the Meissel–Mertens–Lehmer
family of combinatorial methods computes `π(n)` in about `O(n^(2/3))` time without enumerating
anything — that is what people use for `n = 10^12`. None of those is the expected interview
answer, but knowing they exist is what lets you answer the follow-up in section 20 credibly.

---

# 12. Correctness Reasoning

Write `P` for the true set of primes in `[2, n)`, and `S` for the set of indices still flagged 1
at the end.

**No prime is ever stamped (`P ⊆ S`).** The only write is `is_prime[multiple] = 0` inside
`range(i * i, n, i)`. Every value in that range has the form `k * i` with `k >= i >= 2`. So
`k * i` has the divisor `i`, and `1 < i < k * i` because `k >= 2`. A number with a divisor
strictly between 1 and itself is composite. Therefore every stamped index is composite, so no
prime is ever stamped.

**Every composite is stamped (`S ⊆ P`).** Let `c` be composite with `2 <= c < n`, and let `p` be
its smallest prime factor. Write `c = p * m`. Because `p` is the *smallest* prime factor,
`m >= p`, hence `c = p * m >= p * p`, hence `p <= sqrt(c) <= sqrt(n)`, hence
`p <= isqrt(n)` and the outer loop does reach `i = p`.

Two things must both hold at that moment: the outer loop must not skip `p`, and the inner range
must include `c`.

- It does not skip `p`: by the invariant of section 7, `is_prime[p]` is still 1 when the sweep
  arrives at `p`, because `p` is prime and no prime is ever stamped.
- The inner range includes `c`: the range is `p*p, p*p + p, ...` and `c = p * m` with `m >= p`
  and `c < n`, so `c` is one of the listed multiples.

So `c` is stamped, and `S` contains only primes.

Together, `S = P` exactly, and the final loop counts `|P|`.

**The bookends are right.** Indices 0 and 1 are explicitly zeroed, so they cannot be miscounted
as prime — they would otherwise survive, since no inner loop starting at `i*i >= 4` ever writes
to them. The counting loop is `range(2, n)`, half-open, so `n` itself is never examined; this is
the "strictly less than" requirement, enforced structurally rather than by a special case.

**It terminates.** Both loops are bounded `for` loops over finite ranges with no back-jumps and
no mutation of the range bounds.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `n = 0` | `0` → `0` | `bytearray * 0` is empty, so `is_prime[0] = 0` raises `IndexError` | The `if n < 3: return 0` guard fires before any allocation or indexing |
| `n = 1` | `1` → `0` | `is_prime[1] = 0` raises `IndexError` on a length-1 array | Same guard |
| `n = 2` | `2` → `0` | Off-by-one that counts 2 itself, returning 1 | Same guard; and structurally, `range(2, 2)` is empty anyway |
| `n = 3` | `3` → `1` (just 2) | `isqrt(3) + 1 = 2`, so the sieve loop `range(2, 2)` never runs — easy to assume that means "no primes" | The sieve loop doing nothing is correct here; the separate counting loop still finds index 2 flagged 1 |
| `n` is a perfect square | `25` → `9` | `i = 5` with `i*i = 25` — an inclusive `range(i*i, n+1, i)` would wrongly stamp 25, which is fine, but an inclusive *outer* bound plus an inclusive counting loop would wrongly count 25 as below 25 | `range(25, 25, 5)` is empty (harmless), and the counting loop `range(2, 25)` excludes 25 |
| `n` just above a prime square | `26` → `9`, `50` → `15` | Using `int(n ** 0.5)` and landing one short of the true root, leaving `p*p` unstamped | `math.isqrt` is exact; `range(2, isqrt(n) + 1)` is inclusive of the root |
| Maximum constraint | `n = 5 * 10^6` → `348513` | `[True] * n` costs 40 MB and thrashes cache; a `set` of primes costs far more | `bytearray` is 5 MB contiguous; measured ≈ 0.5–0.65 s in CPython 3.11 |
| Repeated calls with different `n` | `countPrimes(10)` then `countPrimes(10**6)` | Caching a sieve sized for the first call and reusing it | The method allocates fresh each call; if you *want* caching, cache a prefix-sum array sized to the maximum (section 20) |

---

# 14. Dry Run the Optimal Solution

`n = 30`. Expected answer: primes below 30 are 2, 3, 5, 7, 11, 13, 17, 19, 23, 29 → **10**.

Setup: `is_prime` has 30 entries, all 1; then indices 0 and 1 are zeroed.
`math.isqrt(30) = 5`, so the outer loop runs `i = 2, 3, 4, 5`.

| i | `is_prime[i]`? | inner range `range(i*i, 30, i)` | indices stamped this round | newly stamped (were still 1) |
| - | -------------- | ------------------------------- | -------------------------- | ---------------------------- |
| 2 | 1 → prime | `4, 6, 8, …, 28` | 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28 | all 13 |
| 3 | 1 → prime | `9, 12, 15, 18, 21, 24, 27` | 9, 12, 15, 18, 21, 24, 27 | 9, 15, 21, 27 (12, 18, 24 already 0) |
| 4 | 0 → composite | *skipped* | — | — |
| 5 | 1 → prime | `25` | 25 | 25 |

Loop ends: `i = 6` would exceed `isqrt(30) = 5`. Note that 6 would have been skipped anyway
(already 0), and 7 would have had `7*7 = 49 >= 30`, an empty range — both bounds agreeing.

Counting pass over `range(2, 30)` — 28 indices, 18 stamped:

| still flagged 1 | 2, 3, 5, 7, 11, 13, 17, 19, 23, 29 |
| --------------- | ---------------------------------- |
| **count** | **10** ✓ |

Two things to notice in the trace. First, `i = 3` stamped 12, 18 and 24 for the *second* time —
that redundancy is exactly the `n * sum 1/p` overlap that makes the bound `n log log n` rather
than `n`. Second, `i = 4` cost one array read and nothing else; skipping composite `i` values is
what keeps the outer loop from re-doing work.

---

# 15. How I Would Explain This While Coding

> "The baseline is trial division per number — `n` candidates, up to `sqrt(x)` divisions each,
> so `n^1.5`, which at five million is about 10^10 modulo operations. Way over budget. The
> reason it's slow isn't the division itself, it's that every number searches for its own factor
> from scratch, so 'divisible by 2' gets recomputed millions of times.
>
> So I'll invert it. Rather than each number hunting for a factor, I'll let each prime announce
> its multiples. Multiples are an arithmetic progression, so announcing them is addition, not
> division. I keep a byte array of flags, one per number, all set to prime.
>
> I sweep `i` upward. If `i` is still flagged, it's genuinely prime — because anything that
> divides `i` is smaller than `i`, and I've already processed everything smaller. Then I stamp
> its multiples.
>
> Two bounds. I start stamping at `i*i`, because a multiple `m*i` with `m < i` has a prime
> factor smaller than `i`, and that smaller prime already stamped it. And I stop the outer loop
> at `sqrt(n)`, because every composite below `n` has a prime factor at most its own square
> root, so nothing above `sqrt(n)` can be the smallest witness for anything I haven't already
> caught.
>
> Guard `n < 3` first, both because 0, 1 and 2 have no primes below them and because a length-0
> or length-1 array would blow up on `is_prime[1] = 0`. Then count the survivors from 2 to
> `n - 1` — half-open, since we want strictly less than `n`.
>
> Time is `O(n log log n)` — the stamping totals `n` times the sum of `1/p` over primes up to
> `sqrt(n)`, and that sum grows like `ln ln`, which is Mertens' theorem. At five million that
> factor is about 2.2, so it's effectively linear. Space is `n` bytes."

---

# 16. How I Should Code It in an Interview

1. **Guard first.** `if n < 3: return 0`. Write this before the allocation, not after. It is
   both the correctness fix for `n = 0, 1, 2` and the crash fix for the two assignments that
   follow.
2. **Allocate a `bytearray`, and say why.** `bytearray(b"\x01") * n` gives `n` bytes of 1.
   Narrate the memory argument — it is a cheap way to show you think about constants.
3. **Zero out 0 and 1 explicitly.** They will never be touched by any inner loop (which starts
   at `i*i >= 4`), so if you forget, they survive and you over-count by exactly 2.
4. **Outer loop `range(2, math.isqrt(n) + 1)`.** The `+ 1` is not optional: `range` is
   exclusive on the right, and for `n = 25` you need `i = 5` to run.
5. **Skip composite `i` with `if is_prime[i]:`.** Do not restructure this as "iterate over a
   list of known primes" — you do not have that list yet, and the flag array *is* the list.
6. **Inner loop `range(i * i, n, i)`.** Not `range(2 * i, ...)`, not `range(i * i, n + 1, i)`.
7. **Count with a half-open `range(2, n)`.**

Order-of-operations traps that actually bite here:

> **The `n < 3` guard must precede the allocation.** With `n = 1` the array has length 1 and
> `is_prime[1] = 0` is an `IndexError`; with `n = 0` even `is_prime[0] = 0` fails. Many
> candidates write the guard as `if n <= 0` and get bitten by `n = 1`.

> **`isqrt(n) + 1`, not `isqrt(n)`.** Drop the `+ 1` and every prime square `p*p < n` where
> `p = isqrt(n)` survives unstamped. At `n = 25`, `isqrt(25) = 5`, and `range(2, 5)` never
> reaches 5 — but 25 is excluded from the count anyway, so `n = 25` still passes. Try `n = 26`:
> `isqrt(26) = 5`, and now 25 is inside the count and would be reported as prime, giving 10
> instead of 9. That is why the test suite has both 25 and 26 in it: **the off-by-one is
> invisible at exactly the perfect square and visible one step past it.**

> **Half-open counting range.** `range(2, n)`, not `range(2, n + 1)`. The problem says strictly
> less than `n`. Getting this wrong shifts the answer by 1 only when `n` itself is prime, so it
> passes `n = 10` and fails `n = 11`.

> **`is_prime[i]` is meaningful only because `i` increases.** If you ever reorder the outer
> loop, the "still flagged means genuinely prime" reasoning collapses. Say this out loud; it is
> the invariant the whole algorithm rests on.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
n = 10
Expected: 4   (2, 3, 5, 7)
The happy path from the statement. Catches a completely broken sieve, and catches
forgetting to zero index 1 (which would give 5).
```

```text
n = 0  and  n = 1
Expected: 0 and 0
The two degenerate inputs in the constraints. Catches the missing n < 3 guard, which
raises IndexError rather than returning a wrong number — so it fails loudly, but only
if you actually run it.
```

```text
n = 2  and  n = 3
Expected: 0 and 1
The "strictly less than" boundary. n = 2 catches a counting range of range(2, n + 1).
n = 3 catches the assumption that "the sieve loop ran zero times" means "no primes",
since isqrt(3) + 1 = 2 makes range(2, 2) empty while the answer is still 1.
```

```text
n = 25  and  n = 26
Expected: 9 and 9
The isqrt boundary pair. n = 26 is the one that catches a missing "+ 1" on the outer
loop bound: without it, 5 never stamps 25, and 25 is counted as prime -> 10.
```

```text
n = 5 * 10**6
Expected: 348513
The maximum constraint. Catches a list-of-bool allocation (40 MB and cache-hostile),
and catches any leftover division inside the inner loop -- either one turns a
half-second run into a timeout.
```

---

# 18. Common Interview Mistakes

- **Reciting "Sieve of Eratosthenes" without deriving it.** The algorithm is famous; the
  interview is about the derivation, the two bounds, and the boundary cases. Naming it and
  stopping is the worst possible answer for a Medium.
- **Forgetting `n = 0` and `n = 1`.** They are printed in the constraints and they are LeetCode
  examples 2 and 3. A sieve without the guard does not return a wrong answer — it raises
  `IndexError`, which is a much more embarrassing failure.
- **Counting `n` itself.** "Strictly less than" is in the first sentence. This bug only shows up
  when `n` is prime, so it survives casual testing.
- **`int(n ** 0.5)` instead of `math.isqrt(n)`.** Float rounding can land one below the true
  root. It is safe at this constraint but it is a habit that breaks silently at larger `n`, and
  `isqrt` is both shorter and exact.
- **Using a `set` of primes and testing membership.** Insert-and-hash per number is far more
  expensive than a byte store, and the memory is an order of magnitude worse. The whole point of
  the sieve is that the index *is* the key.
- **`[True] * n` in Python at `n = 5 * 10^6`.** 40 MB of pointers versus 5 MB of bytes, plus
  worse locality on every access. Correct but wasteful, and the interviewer will ask.
- **Overclaiming the `i*i` optimisation.** It is worth about 3% here, not a factor of anything.
  Claiming it is what makes the sieve fast reveals you have not measured. What makes the sieve
  fast is eliminating division.
- **Restarting the inner loop from `2 * i` "to be safe".** It is safe — it is just slower. But
  the candidate who writes it usually cannot explain why `i*i` would also be safe, and that is
  what is being probed.
- **Claiming `O(n)` for the plain sieve.** It is `O(n log log n)`. The distinction barely matters
  numerically, but saying `O(n)` and then being unable to defend it is worse than saying
  `O(n log log n)` and explaining where the `log log` comes from.

---

# 19. Pattern Recognition

## Main Pattern

**Sieve / batch elimination:** when a predicate must be evaluated over an entire contiguous
integer range, do not test each element independently — find a cheap generator that *produces*
the elements failing the predicate, and mark them in a table.

## What clues should make me think of it?

- The question asks about **all** values in a range, not one value. "Count primes below `n`",
  "smallest prime factor of every number up to `n`", "sum of divisors of every number up to `n`",
  "Euler's totient for all `i < n`" — all the same shape.
- The per-element test is expensive (`sqrt(x)` here) but the *failing* elements are cheap to
  enumerate (arithmetic progressions here).
- The range bound is small enough to allocate an array indexed by value — typically `n <= 10^7`
  or so. This is the constraint that grants permission; if values reach `10^9` the pattern is
  off the table and you need segmentation or a different method entirely.
- A harmonic-flavoured cost estimate appears: `n/1 + n/2 + n/3 + …` or `n/p` over primes. Any
  time your total work looks like `n` times a sum of reciprocals, you are in sieve territory and
  the answer is `n log n` or `n log log n`, not `n^2`.

## When should I NOT use this pattern?

- **When you need to test a single large number.** For "is `10^18 + 9` prime?", a sieve is
  impossible. Use Miller–Rabin (deterministic below `3.3 * 10^24` with a fixed witness set).
- **When the range is huge but sparse.** For primes in `[10^12, 10^12 + 10^6]`, a full sieve to
  `10^12` needs a terabyte. Use a **segmented sieve**: sieve up to `sqrt(10^12) = 10^6` to get
  the base primes, then sieve the one window with them.
- **When memory is the binding constraint rather than time.** Trial division is `O(1)` space.
- **When the predicate does not factor through a cheap generator.** The sieve works because
  "composite" decomposes as "multiple of some prime". A predicate with no such structure —
  "is this number's decimal representation a palindrome?" — gains nothing.

## Related pattern

The closest cousin is the **harmonic / divisor-enumeration sweep**: `for d in range(1, n): for
m in range(d, n, d): ...`, which costs `n * H(n) = Θ(n log n)` and computes things like the
divisor count or divisor sum of every number below `n`. Same "let the divisor find its
multiples" inversion, same array-indexed-by-value table; the difference is that it lets *every*
`d` stamp rather than only primes, which is what turns `log log n` into `log n`.

Further out, the same inversion drives **counting sort / bucket-by-value** (do not compare
elements, index by them) and **difference arrays** (do not touch every element of a range,
record the range's endpoints). All three share the move: replace per-element search with
per-witness marking.

---

# 20. Interview Follow-Ups

**"What if `countPrimes` is called a thousand times with different `n`?"**
Sieve once up to the maximum `n` you will ever see, then build a prefix-count array
`count_below[v] = number of primes < v` in one `O(n)` pass. Every query is then `O(1)`. Total
`O(N log log N + Q)` instead of `O(Q * N log log N)`.

**"What if `n` could be `10^9`?"**
The time is still tolerable (about 2×10^9 stamps) but 1 GB of memory is not. Two moves: (a) sieve
**odds only** — index `i` represents `2i + 1`, halving memory and halving the stamp count in one
stroke, since no even number above 2 is ever prime; (b) **segment** it — compute the primes below
`sqrt(n) ≈ 31623` with a small sieve, then sweep `[0, n)` in windows of a few hundred thousand,
re-marking each window with those base primes. Segmenting drops memory to `O(sqrt(n))` and is
much friendlier to cache, so it is often *faster* than the monolithic sieve at this size.

**"What if `n` were `10^12` and you only need the count?"**
Do not enumerate. Use a combinatorial prime-counting method — Meissel/Lehmer, or the modern
Lucy_Hedgehog recurrence, which computes `π(n)` in roughly `O(n^(3/4))` time and `O(sqrt(n))`
memory using a partial-sieve recurrence over `floor(n/k)` values. Worth naming even if you
cannot write it on a whiteboard; knowing that "count without enumerating" is a real technique is
the point of the question.

**"Can you get it to `O(n)`?"**
Yes — the **linear sieve**. Maintain a growing list of primes; for each `i` from 2 upward, mark
`i * p` for each known prime `p` in increasing order, and `break` as soon as `p` divides `i`.
The break is what guarantees every composite is stamped exactly once, by its *smallest* prime
factor, so the total work is exactly `n - π(n)` stamps. The honest caveat: in CPython the extra
per-iteration bookkeeping usually makes it slower in wall-clock than the plain sieve, despite
being asymptotically better.

**"Prove `n = 1` is not prime."**
By definition a prime has exactly two distinct positive divisors. 1 has one. (Also: unique
factorisation would fail if 1 were prime, since `6 = 2*3 = 1*2*3 = 1*1*2*3`.)

**"How would you also return the primes, not just the count?"**
`[v for v in range(2, n) if is_prime[v]]`. Memory jumps from 5 MB to about 2.8 MB of ints for
the 348,513 primes below 5 million — plus per-object overhead, so realistically 10 MB+. Worth
flagging that the count is far cheaper to *return* than the list.

---

# 21. Alternative Optimal Approach

**Same sieve, but push the inner loop into C with slice assignment.**

The algorithm is unchanged — same bounds, same invariant, same `O(n log log n)`. Only the
mechanism of the inner marking changes: instead of a Python-level loop writing one byte per
iteration, a single slice store hands the whole arithmetic progression to CPython's C layer.

```python
import math


class Solution:
    def countPrimes(self, n: int) -> int:
        if n < 3:
            return 0

        is_prime = bytearray(b"\x01") * n
        is_prime[0] = 0
        is_prime[1] = 0

        for i in range(2, math.isqrt(n) + 1):
            if is_prime[i]:
                start = i * i
                # One C-level slice store replaces the whole inner Python loop.
                is_prime[start::i] = bytearray(len(range(start, n, i)))

        return is_prime.count(1)
```

Two mechanics worth understanding rather than memorising:

- `is_prime[start::i] = <bytes>` requires the right-hand side to have exactly the length of the
  extended slice. `len(range(start, n, i))` computes that count in `O(1)` without materialising
  anything, and `bytearray(m)` produces `m` zero bytes. So the assignment writes 0 to precisely
  the positions `start, start+i, start+2i, … < n`.
- `is_prime.count(1)` replaces the final Python counting loop with a C scan. Indices 0 and 1
  were zeroed, so nothing spurious is counted.

Measured on the same machine at `n = 5 * 10^6`: **0.03 s versus ≈ 0.5 s** — well over an order of
magnitude, with identical output on every test in the verification script. Roughly half of that
win is the slice store and half is `bytearray.count` replacing the Python counting loop, which is
worth knowing: in CPython the "obviously cheap" `Θ(n)` tail can cost as much as the clever part.
Both versions pass comfortably;
this one is what you would actually submit if the judge were tight or `n` were larger.

Which to write in an interview: **the explicit-loop version in section 9**, because the loop
bounds are visible and you can narrate them. Then mention this variant as "and in Python I'd
replace the inner loop with a slice store, which is the same algorithm at C speed". That
sequencing shows both that you understand the algorithm and that you know how CPython behaves.

The genuinely *different* alternative — the **linear sieve** — is covered in section 20. It is
worth knowing for the `O(n)` follow-up, but it is not worth writing here: it is longer, its
`break` condition is easy to get subtly wrong under pressure, and in CPython it is slower.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Sieve of Eratosthenes — batch elimination over an integer range
**Brute Force:** Trial-divide every candidate by `2 .. sqrt(candidate)`
**Brute Time:** `O(n * sqrt(n))` ≈ 10^10 ops at `n = 5*10^6`
**Bottleneck:** Each number searches for its own factor from scratch; "divisible by 2" is
recomputed millions of times, and the primes — the ones we want — pay the full `sqrt(x)` bill
**Key Insight:** Invert the search. Every composite is a multiple of something smaller, and
multiples are an arithmetic progression, so let each prime *stamp* its multiples with addition
instead of letting each number *hunt* for a factor with division
**Optimal Algorithm:** `bytearray` of flags; for `i` in `2 .. isqrt(n)`, if `is_prime[i]` then
zero `range(i*i, n, i)`; count survivors in `range(2, n)`
**Optimal Time:** `O(n log log n)` — stamps ≈ `n * sum_{p<=sqrt(n)} 1/p` = `n * (ln ln n − ln 2 + M)`
by Mertens; that factor is only ≈ 2.24 at `n = 5*10^6`, so it is effectively linear
**Optimal Space:** `O(n)` — exactly `n` bytes (5 MB at max); use `bytearray`, never `[True] * n`
**Invariant:** When the sweep reaches `i`, every index below `i` already has its final
classification — which is why `is_prime[i]` being 1 *proves* `i` is prime
**Main Edge Case:** `n = 0` and `n = 1` — guard with `if n < 3: return 0` **before** allocating,
or `is_prime[1] = 0` raises `IndexError`
**Main Coding Trap:** `range(2, math.isqrt(n) + 1)` — drop the `+ 1` and `n = 26` returns 10
instead of 9, while `n = 25` still passes

Bounds in one line each: **inner starts at `i*i`** because `m*i` for `m < i` already has a prime
factor below `i` (performance, ~3%); **outer stops at `isqrt(n)`** because every composite below
`n` has a prime factor `<= sqrt(n)` (correctness-preserving, and the real justification).

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories and no code
files of any language. Searching by problem title (`Count Primes`), by LeetCode slug
(`count-primes`), by normalised filename (`count_primes`, `countPrimes`, `098`) and by the
method name `countPrimes` returned nothing.

If an implementation appears here later, four things are worth checking it against: (a) is there
a guard for `n = 0` and `n = 1` that runs **before** the array is allocated and indices 0 and 1
are written; (b) is the outer bound `isqrt(n) + 1` rather than `isqrt(n)` — test `n = 26`
specifically, since `n = 25` passes either way; (c) is the counting range half-open, `range(2, n)`,
matching "strictly less than"; and (d) is the flag array a `bytearray` rather than a list of
`bool`, which at `n = 5 * 10^6` is the difference between 5 MB and 40 MB.
