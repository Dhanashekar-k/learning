# Largest Number

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/largest-number
**Topics:** Array, String, Greedy, Sorting
**Main Pattern:** Custom-comparator sort justified by an exchange argument
**CSV Position:** 59
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed a list of non-negative integers. We must glue them together end to end, in
whatever order we like, so that the resulting number is as large as possible, and return it as
a **string**.

The details that actually change the code:

- We choose a **permutation** of the numbers. We use each number exactly once, and we never
  break a number apart. `34` stays `34`; we cannot emit `3`, then something else, then `4`.
- The answer is returned as a string because it can be enormous: 100 numbers of up to 10
  digits each is a 1000-digit number. No fixed-width integer type holds that.
- Values are **non-negative**, so there are no minus signs to reason about — but zero is
  allowed, and that is where the one real trap lives. `nums = [0, 0]` must return `"0"`, not
  `"00"`.
- Constraints: `1 <= len(nums) <= 100`, `0 <= nums[i] <= 10^9`.

What makes it hard is not performance — `n <= 100` is tiny. What makes it hard is that the
**ordering rule is not any of the sorts you already know**. Sorting the numbers descending is
wrong. Sorting their string forms descending is also wrong. Both fail on the same two-element
input:

```text
nums = [3, 30]
descending by value      -> 30, 3  -> "303"
descending lexicographic -> "30" > "3" (a prefix is smaller) -> "303"
correct answer                                              -> "330"
```

So the real question the problem is asking is: *what is the correct pairwise rule, and can you
prove it is a legitimate ordering at all?* That is the interview.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it: pick an order, concatenate, maximise. Emphasise that we return a string.
2. Immediately produce the counterexample that kills the obvious sorts — `[3, 30]`. Doing this
   in the first thirty seconds signals that you know where the difficulty is.
3. Ask about the zero case, because it is the only genuinely ambiguous part of the statement.
4. Name the search space: `n!` permutations. Say why that is hopeless and why you nevertheless
   want to state it.
5. Propose that the objective might be decided pairwise, and say you will need to justify that.

Something you could actually say:

> "So I'm arranging the numbers into one long string and I want that string to be as big as
> possible as a number. First thing I want to check is whether plain sorting works, and it
> doesn't — with `[3, 30]`, sorting by value gives `303` but the answer is `330`, and sorting
> the strings lexicographically gives `303` too, because `'3'` is a prefix of `'30'` and
> prefixes sort first. So neither of the default orders is the right one.
>
> The brute force is all `n!` orderings, which is fine to state and impossible to run for
> `n = 100`. But notice that every ordering produces a string of exactly the same length —
> the total digit count doesn't depend on the order — so comparing two candidate answers is
> just a plain lexicographic string comparison. That makes me think the objective is decided
> locally, pair by pair, which would mean a sort with a custom comparator. The comparator that
> falls out of the objective is: `a` goes before `b` if `a + b` beats `b + a` as strings. I'd
> want to prove that's actually a valid ordering before I trust `sort` with it."

---

# 3. Clarifying Questions

- **What should `[0, 0]` return — `"0"` or `"00"`?** This is the only ambiguity in the
  statement, and the expected answer is `"0"`. Ask it.
- Are the inputs guaranteed non-negative? A single negative number would make "concatenation"
  meaningless, so this is worth confirming rather than assuming.
- Can the list contain duplicate values? (It can; it changes nothing, but say so.)
- Should the result keep interior zeros? (Yes — `[10, 0]` is `"100"`, not `"1"`. Only *leading*
  zeros are a problem.)
- Is there an upper bound on the number of digits per element, or could they arrive as
  arbitrary-length strings? This decides whether "10 digits max" reasoning is safe.

**Which constraints actually decide the algorithm.** `n <= 100` is the striking one: it means
almost any polynomial algorithm passes, so the problem is *not* testing your ability to hit a
time limit. `O(n^2)` comparisons would be perfectly acceptable. What the constraint does rule
out is the brute force — `100!` is around `10^158`, so enumeration is not merely slow, it is
physically impossible, and that gap is the whole reason a greedy rule is needed.
`nums[i] <= 10^9` bounds each number at 10 digits, so the output is at most 1000 characters and
every string comparison costs at most ~20 character comparisons. That bound also quietly
enables a comparator-free variant (section 21) that would be wrong for unbounded lengths.

---

# 4. What Should I Notice?

### "Arrange them" — we are choosing a permutation

The answer is an ordering, not a subset and not a subsequence. That immediately puts the
problem in the family of *ordering / scheduling* problems, where the two standard tools are
"sort by the right key" and "DP over subsets". Subset DP is `O(2^n · n)`, which at `n = 100` is
dead. So if there is a polynomial answer at all, it is almost certainly a sorting rule, and the
job is to find it and justify it.

### Every permutation produces a string of exactly the same length

The total number of digits is `sum(len(str(x)))`, which does not depend on the order. Two
consequences, both useful:

- Comparing two candidate answers reduces to **plain lexicographic string comparison** — no
  big-integer arithmetic needed anywhere. (Lexicographic and numeric order agree only for
  equal-length strings; here they always are equal length.)
- Swapping two elements changes the string only in the region those two occupy. The prefix
  before them and the suffix after them are byte-for-byte unchanged. That is the structural
  fact that makes a *local* rule able to decide a *global* optimum.

### Swapping two adjacent items changes the answer only through those two items

This is the exchange-argument smell. If arrangement `X a b Y` and arrangement `X b a Y` differ
only in whether `ab` or `ba` sits in the middle, and both have the same length, then which one
is bigger is decided entirely by comparing `a + b` against `b + a`. Nothing else about the
input matters. Whenever a global objective is decided by adjacent swaps like this, "sort by the
pairwise rule" is the technique to reach for.

### `3` before `30`, but `30` before `3` would be lexicographic

The specific failure of both default sorts is instructive. It happens exactly when one string
is a **prefix** of the other. Lexicographic order has to decide `"3"` vs `"30"` by declaring
the shorter one smaller; our objective wants to decide it by asking what comes *after* the
prefix — and what comes after, if we keep concatenating `3` forever, is another `3`, which
beats the `0`. That observation ("keep repeating the block") turns out to be the exact
mathematical characterisation of the comparator, and it is what makes the transitivity proof
easy. Section 7 makes it precise.

### The value range rules out arithmetic shortcuts

`10^9` fits in a machine word, but the *concatenation* of 100 of them does not fit in anything.
Any approach that says "convert to an integer and compare" is Python-only sleight of hand. Work
with strings.

---

# 5. Brute-Force Approach

## Intuition

We are choosing an order. So try every order. Generate all `n!` permutations, concatenate each
one, keep the largest. Because all candidates have the same length, "largest" can be decided by
ordinary string comparison — we never need to build an integer.

This baseline is worth writing because it makes **no assumption whatsoever** about the
comparator. It is the ground truth we can differential-test the greedy against, and that is
exactly how the verification script for this problem is built.

## Algorithm

1. Convert every number to its string form once.
2. For each permutation of that list of strings:
   - Join it into a single candidate string.
   - If it is lexicographically greater than the best candidate so far, keep it.
3. After the loop, if the best candidate starts with `'0'`, return `"0"`.
4. Otherwise return the best candidate.

## Python Code

```python
from itertools import permutations
from typing import List


class BruteForceSolution:
    def largestNumber(self, nums: List[int]) -> str:
        digits = [str(x) for x in nums]
        best = None
        for order in permutations(digits):
            candidate = "".join(order)
            # Every permutation has the same length, so plain string
            # comparison is the same as numeric comparison.
            if best is None or candidate > best:
                best = candidate
        if best[0] == "0":
            return "0"
        return best
```

## Time Complexity

There are `n!` permutations. For each one we build a string of total length `L_total =
sum(len(str(x)))` and compare it against the current best, both `O(L_total)` work. Writing `L`
for the maximum digit length of a single number, `L_total <= n · L`, so the total is
**`O(n! · n · L)`**.

To make that concrete: at `n = 11` there are about `4 × 10^7` permutations, each costing tens of
character operations — already minutes in Python. At `n = 13` it is hours. At `n = 100`,
`100! ≈ 9.3 × 10^157`, which exceeds the number of atoms in the observable universe by more than
seventy orders of magnitude. This is not "too slow"; it is not a computation.

## Space Complexity

**`O(n · L)`** — the list of digit strings, one candidate string, and the current best. Python's
`permutations` is a generator, so it holds only one tuple of `n` references at a time; it does
not materialise all `n!` orderings.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste: permutations that share a long prefix are re-scored from scratch. If the
first eight of ten elements are already fixed, the `2! = 2` orderings of the tail are evaluated
by rebuilding and re-comparing the entire 30-character string, twice, even though the first
~24 characters are identical and were already known to be identical.

But prefix-sharing is only a symptom. The deeper waste is that enumeration treats the decision
"does `a` come before `b`?" as though it depended on all the other elements. It does not. The
same pair `(3, 30)` is re-decided inside every one of the `(n-2)!` permutations that contain
them adjacently, and it comes out the same way every time. Enumeration is paying `n!` to
rediscover `O(n^2)` pairwise facts.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Every permutation is scored independently, but the *reason* one permutation beats another is
always local. Take any two orderings that differ by swapping two adjacent elements `a` and `b`:

```text
arrangement 1:  X a b Y
arrangement 2:  X b a Y
```

`X` and `Y` are identical strings in both, and `a + b` and `b + a` have identical length. So
comparing the two full arrangements is *exactly* comparing `a + b` against `b + a` — every other
character cancels out. The brute force performs this same tiny comparison, buried inside full
string comparisons, an astronomical number of times, and always gets the same answer for a given
pair.

## What information do I wish I had?

> "I wish I had a rule that, given just two numbers and nothing else, tells me which of them
> must come first in an optimal arrangement — and I wish that rule were consistent enough that
> I could hand it to a sorting algorithm."

Two separate wishes hide in that sentence, and an interviewer will push on both:

1. **A pairwise rule that is locally right.** From the swap analysis above, the rule writes
   itself: put `a` before `b` when `a + b > b + a` as strings.
2. **A guarantee that locally right implies globally right, and that the rule is a real
   ordering.** This is the part candidates skip. A comparator that is not transitive is not
   just "slightly off" — handing it to `sort` produces a silently garbage arrangement with no
   error message, because comparison sorts assume transitivity to skip comparisons.

## What data structure or technique provides that?

A **sort with a custom comparator**, via `functools.cmp_to_key`.

The intermediate step, if you want to see the greedy before the sort: repeatedly scan the
remaining numbers, pick the one `x` that satisfies `x + y >= y + x` for every other remaining
`y`, append it, remove it, repeat. That is selection sort with our rule, `O(n^2 · L)`, and at
`n = 100` it would pass comfortably. Writing it that way makes the greedy obvious, but it also
makes the hidden assumption obvious: *why must such a maximal `x` exist at all?* It exists
precisely because the rule is a total preorder — the same fact that lets us use a real sort.
So we may as well use the sort.

In Python, `list.sort(key=...)` takes a *key function*, not a comparator. `functools.cmp_to_key`
bridges the gap: it wraps each element in a small object whose `__lt__` calls your two-argument
comparator. The convention is the C `qsort` one — return a negative number when the first
argument should come first, positive when it should come second, zero when they tie. Since we
want the *biggest* number first, "`a + b > b + a`" means `a` comes first, so it returns `-1`.

## What complexity does that remove?

It removes the factorial entirely. Instead of scoring `n!` complete arrangements, we make
`O(n log n)` pairwise decisions and then emit one arrangement. `O(n! · n · L)` becomes
`O(n log n · L)`.

With `n = 100` and `L = 10` that is roughly 700 comparisons of ~20-character strings — a few
microseconds against a computation that would never finish. And the space stays `O(n · L)`,
dominated by the digit strings and the output that we have to produce anyway.

The price is that we now owe a proof. The brute force needed no justification; the sort needs
two: that the comparator is a legitimate ordering, and that sorting by it is optimal. Section 7
pays both.

---

# 7. Optimal Approach

## Core Idea

Convert each number to a string. Sort the strings with the comparator

```text
a comes before b   <=>   a + b  >  b + a     (string concatenation, then string comparison)
```

in descending order, join, and then fix up the single degenerate case where the result is all
zeros.

## Why This Works

There are two obligations. They are genuinely different claims and both must be discharged.

### Obligation 1 — the comparator is a strict weak ordering

This is the part the interviewer is actually probing. Asserting "it's transitive, trust me" is
not an answer. Here is the proof, and it is short.

Let `a` be a digit string of length `p` with numeric value `A`, and `b` a digit string of
length `q` with value `B`. Concatenating `a` then `b` shifts `a` left by `q` digits:

```text
value(a + b) = A · 10^q + B
value(b + a) = B · 10^p + A
```

Both strings have length `p + q`, so string comparison and numeric comparison agree. Therefore:

```text
a + b  >=  b + a
  <=>  A · 10^q + B  >=  B · 10^p + A
  <=>  A · 10^q - A  >=  B · 10^p - B
  <=>  A · (10^q - 1)  >=  B · (10^p - 1)
  <=>  A / (10^p - 1)  >=  B / (10^q - 1)
```

The last step divides both sides by `(10^p - 1)(10^q - 1)`, which is strictly positive because
every number has at least one digit, so `p, q >= 1` and `10^p - 1 >= 9 > 0`. Dividing an
inequality by a positive quantity preserves its direction, so the equivalence is exact in both
directions.

Now define a **key function** on strings:

```text
f(s) = int(s) / (10^len(s) - 1)
```

What we just proved is that `a + b >= b + a` **if and only if** `f(a) >= f(b)`. In other words,
our concatenation comparator is nothing more than numeric `>=` on the rational numbers `f(a)`
and `f(b)`, in disguise.

That settles everything at once, because `>=` on rationals is a total preorder:

- **Totality:** for any `a, b`, either `f(a) >= f(b)` or `f(b) >= f(a)` (or both). No pair is
  incomparable.
- **Transitivity of the strict part:** `f(a) > f(b)` and `f(b) > f(c)` give `f(a) > f(c)`.
- **Transitivity of the ties:** `f(a) = f(b)` and `f(b) = f(c)` give `f(a) = f(c)`.
- **Substitution:** if `f(a) = f(b)` then `a` and `b` compare identically against every third
  element `c`. This is the axiom that lets a sort treat tied elements as interchangeable.

So the comparator is a legitimate ordering and `sort` will behave. The verification script
checks the equivalence `cmp_concat(a,b) == sign(f(a) - f(b))` on all `625` ordered pairs from a
pool of nasty strings, and checks all four properties above by brute force over all `15625`
triples.

**The intuition worth remembering.** `A / (10^p - 1)` is exactly the value of the repeating
decimal `0.aaaaaa…` — the digit block `a` repeated forever. (`5/9 = 0.555…`, `34/99 = 0.3434…`,
`3/9 = 0.333…`.) So the comparator is really saying:

> Compare the infinite repetitions `aaaa…` and `bbbb…` lexicographically.

That reframing makes the prefix case obvious rather than surprising. `"3"` versus `"30"` becomes
`333333…` versus `303030…`, and `333…` wins at the second character. It also explains ties
exactly: `a + b == b + a` precisely when `a` and `b` are repetitions of the same primitive block,
like `"5"`, `"55"` and `"555"` — their infinite expansions are identical, so no arrangement of
them can beat any other.

### Obligation 2 — sorting by that rule is globally optimal

An exchange argument. Take any arrangement of the numbers and suppose some **adjacent** pair
`a, b` (in that order) has `b + a > a + b`, i.e. it is strictly out of order under our rule.
Swapping them turns `X a b Y` into `X b a Y`. Both strings have the same total length and share
the prefix `X` and the suffix `Y`, so comparing them reduces to comparing `a + b` with `b + a`
— and the swap strictly increases the value.

So no arrangement containing a strictly-out-of-order adjacent pair can be optimal. The only
arrangements with no such pair are the sorted ones. And a sorted arrangement is reachable from
any arrangement by a sequence of adjacent swaps, none of which decreases the value (this is
literally bubble sort). Therefore the sorted arrangement attains the maximum.

Because the order is a total preorder, any two sorted arrangements differ only by permuting
elements within tie-classes; tied elements satisfy `a + b == b + a`, so swapping them leaves the
string unchanged. All sorted arrangements produce the *same* string, which is why we do not need
a tie-break rule.

### The zero fix-up

If the sorted result starts with `'0'`, the answer is `"0"`. That is not a hack, it follows from
the key function: `f("0") = 0 / 9 = 0`, and `f(s) > 0` for any string containing a nonzero digit.
So `"0"` is the strict minimum of the order. If the *first* element after a descending sort is
`"0"`, every element is `"0"`, the join is `"000…0"`, and the number it denotes is zero.

Note this justifies checking `digits[0] == "0"` rather than stripping zeros from the joined
string. `"".lstrip("0")` returns the empty string on all-zero input — a real bug — and
`str(int(joined))` works in Python only because Python has arbitrary-precision integers.

## Invariant

**After the sort, for every adjacent pair `digits[i], digits[i+1]`, we have
`digits[i] + digits[i+1] >= digits[i+1] + digits[i]`; equivalently `f(digits[i]) >=
f(digits[i+1])`, so the list is in non-increasing order of the repeating-decimal key.** By the
exchange argument, no adjacent swap can improve the concatenation, and since the order is a
total preorder that local optimality is also global optimality.

---

# 8. Step-by-Step Optimal Algorithm

1. Convert every element of `nums` to its decimal string, once, up front:
   `digits = [str(x) for x in nums]`. Doing the conversion here rather than inside the
   comparator avoids re-converting the same number `O(log n)` times.
2. Define a two-argument comparator `compare(a, b)` over strings:
   - if `a + b > b + a`, return `-1` (meaning: `a` belongs earlier);
   - if `a + b < b + a`, return `1` (meaning: `a` belongs later);
   - otherwise return `0` (a genuine tie — either order gives the same string).
3. Sort `digits` with `key=cmp_to_key(compare)`. No `reverse=True` — the descending direction is
   already baked into the sign convention in step 2.
4. Look at `digits[0]`. If it is `"0"`, every element is `"0"`, so return `"0"`.
5. Otherwise return `"".join(digits)`.

Nothing here needs `n >= 1` special-casing beyond what the constraints already guarantee: with
at least one element, `digits[0]` always exists.

---

# 9. Optimal Python Solution

```python
from functools import cmp_to_key
from typing import List


class Solution:
    def largestNumber(self, nums: List[int]) -> str:
        digits = [str(x) for x in nums]

        def compare(a: str, b: str) -> int:
            # a should come first when gluing a in front makes the bigger number.
            if a + b > b + a:
                return -1
            if a + b < b + a:
                return 1
            return 0

        digits.sort(key=cmp_to_key(compare))

        # All zeros concatenate to "000..."; the number is just "0".
        if digits[0] == "0":
            return "0"
        return "".join(digits)
```

---

# 10. Optimal Complexity

Write `n` for the number of elements and `L` for the maximum number of digits in one element
(`L <= 10` here, since `nums[i] <= 10^9`).

## Time Complexity

**`O(n · L · log n)`.**

Derived: converting the integers to strings is `n` conversions of `O(L)` each, so `O(n · L)`.
The sort performs `O(n log n)` comparisons — that is the standard bound for Timsort's worst
case, and Timsort does better on partially ordered input. Each comparison is *not* `O(1)`: it
builds two strings of length `p + q <= 2L` and compares them character by character, so it costs
`O(L)`. Multiplying, the sort is `O(n · L · log n)`, which dominates the `O(n · L)` conversion
and the `O(n · L)` join.

Two honest footnotes worth saying out loud:

- `cmp_to_key` is not free in practice. It allocates one wrapper object per element and routes
  every comparison through a Python-level `__lt__` and then a Python-level `compare`. That is a
  large constant factor compared with a plain `key=` sort, which does its comparisons in C.
  Asymptotically identical, noticeably slower in wall-clock. At `n = 100` it is irrelevant.
- Each comparison allocates two fresh strings. At `L = 10` that is 20-character allocations —
  trivial here, but in a variant where numbers arrive as very long strings, the `O(L)` factor
  per comparison is the thing that would dominate.

Plugging in the constraints: `100 · 10 · log2(100) ≈ 100 · 10 · 7 = 7000` character
comparisons. This runs in microseconds.

## Space Complexity

**`O(n · L)`** auxiliary.

The `digits` list holds `n` strings totalling `O(n · L)` characters. `cmp_to_key` adds `n`
wrapper objects, `O(n)`. Timsort's merge buffer is `O(n)` references. Each comparison creates
two temporary strings of `O(L)` that are immediately garbage; they do not accumulate. The
returned string is `O(n · L)` but that is output, not auxiliary — although in this problem the
output is genuinely as big as the input, so there is no sub-linear-space version to aim for.

---

# 11. Why Is This Optimal?

**In the comparison model, yes, and there is a real lower-bound argument.**

Consider inputs where every number has exactly the same number of digits `p`. Then for any two
of them, `p = q`, and the derivation in section 7 collapses to
`A · (10^p - 1) >= B · (10^p - 1)`, i.e. `A >= B`. So for equal-length inputs, the correct
arrangement is exactly the numerically descending order, and you can read that sorted order
straight out of the answer by chopping the output string into blocks of `p` digits.

That is a reduction: **sorting `n` equal-length numbers reduces to this problem** with `O(n · p)`
overhead for the chopping. Comparison-based sorting of `n` items requires `Ω(n log n)`
comparisons, so any comparison-based algorithm for Largest Number needs `Ω(n log n)`
comparisons too. Our algorithm makes `O(n log n)`. Optimal, up to constant factors, in that
model.

**Where the bound does not apply.** The comparison model is not the only model. Because each
number has at most `L = 10` digits, the repeating-decimal key can be materialised as a fixed
length string and radix-sorted. Concretely, two blocks of lengths `p` and `q` have identical
infinite repetitions if and only if they agree on their first `lcm(p, q)` characters, and
`lcm(p, q) <= lcm(1, 2, …, 10) = 2520`. So padding every string to 2520 characters by repeating
it and radix-sorting gives `O(n · 2520)` = `O(n)` time for this fixed digit bound — asymptotically
better in `n`, hopelessly worse in practice, and not what an interviewer is looking for. Section
21 gives the practical version of the same idea, which uses a much smaller padding.

So: this is the standard interview-optimal solution, provably optimal among comparison-based
algorithms, with a specialised linear-time alternative that only exists because the digit count
is bounded.

---

# 12. Correctness Reasoning

**The comparator is well defined.** For every pair of digit strings, exactly one of
`a + b > b + a`, `a + b < b + a`, `a + b == b + a` holds, so `compare` always returns exactly one
of `-1, 1, 0`. It never raises and never depends on anything outside its two arguments.

**The comparator is a strict weak ordering.** Proved in section 7 by exhibiting the key function
`f(s) = int(s) / (10^len(s) - 1)` and showing `a + b >= b + a  <=>  f(a) >= f(b)`. Since the
comparator is order-equivalent to `>=` on the rationals, it inherits totality, transitivity of
its strict part, transitivity of its tie relation, and the substitution property. This is what
makes `digits.sort(...)` meaningful: a comparison sort assumes transitivity in order to *skip*
comparisons, so a non-transitive comparator does not raise — it silently returns a wrong
arrangement. The proof is the only thing standing between us and a silent wrong answer.

**The sort output is a maximiser.** Proved in section 7 by the adjacent-exchange argument: any
arrangement with a strictly out-of-order adjacent pair is strictly improved by swapping that
pair, so an optimum has no such pair; the arrangements with no such pair are exactly the sorted
ones; and any arrangement can be bubble-sorted into a sorted one through adjacent swaps that
never decrease the value.

**Ties do not need a tie-break.** If `a + b == b + a`, then swapping `a` and `b` leaves the
concatenated string byte-identical, so every sorted arrangement yields the same output string.
Sort stability is therefore irrelevant to correctness here.

**The zero fix-up is exactly right, and only fires when it should.** `f("0") = 0` and
`f(s) > 0` whenever `s` contains a nonzero digit, so `"0"` is the unique minimum of the order.
After a descending sort, `digits[0] == "0"` implies every element is `"0"`. In that case the
join is a run of zeros whose numeric value is `0`, and we return `"0"`. Conversely, if some
element contains a nonzero digit, that element sorts strictly before every `"0"`, so
`digits[0] != "0"` and the join has no leading zero — meaning the check never fires on an input
where zeros legitimately appear in the interior, like `[10, 0] -> "100"`.

**It terminates.** The comparator is a pure function with no loops, and `sort` is a finite
algorithm on a finite list.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| All zeros | `[0, 0]` → `"0"` | Returning `"00"`; or `lstrip("0")` returning `""` | After sorting, `digits[0] == "0"` implies every element is `"0"`, so we return `"0"` |
| Zero among non-zeros | `[10, 0]` → `"100"` | Stripping *all* zeros, or dropping the `0` element | `"0"` is the strict minimum so it sorts last; the check inspects only `digits[0]`, which is `"10"` |
| One element is a prefix of another | `[3, 30]` → `"330"` | Sorting by value or lexicographically, both giving `"303"` | `"330" > "303"` so the comparator puts `"3"` first — equivalently `f(3)=0.333… > f(30)=0.3030…` |
| Longer-vs-shorter with the same lead digits | `[121, 12]` → `"12121"` | A "longer string first" heuristic, giving `"12112"` | Comparator compares `"12112"` vs `"12121"` directly; length plays no role |
| Genuine ties | `[5, 55, 555]` → `"555555555"` | A comparator that returns `1` (not `0`) for equal pairs, corrupting the sort | `compare` returns `0`; the proof shows all orders of a tie-class give the same string |
| Single element | `[7]` → `"7"`, `[0]` → `"0"` | Index error, or a comparator that is never called masking a bug | `digits[0]` always exists for `n >= 1`; the zero check turns `[0]` into `"0"` |
| Maximum magnitudes and count | `[10**9] * 100` → 1000-digit string | Converting the join to a fixed-width integer; overflow in Java/C++ | We never build an integer from the join — everything stays a string |
| Already sorted either way | `[1,2,3,4,5]` and `[5,4,3,2,1]` → `"54321"` | Assuming the input arrives usefully ordered, or forgetting `reverse` semantics | The descending direction is encoded in the comparator's sign, not in a `reverse` flag |

---

# 14. Dry Run the Optimal Solution

`nums = [3, 30, 34, 5, 9]`

First, the pairwise decisions the sort actually makes. Each row is one call to `compare`:

| a | b | `a + b` | `b + a` | bigger | result | meaning |
| - | - | ------- | ------- | ------ | ------ | ------- |
| `"3"` | `"30"` | `"330"` | `"303"` | `a + b` | `-1` | `3` before `30` |
| `"34"` | `"3"` | `"343"` | `"334"` | `a + b` | `-1` | `34` before `3` |
| `"34"` | `"30"` | `"3430"` | `"3034"` | `a + b` | `-1` | `34` before `30` |
| `"5"` | `"34"` | `"534"` | `"345"` | `a + b` | `-1` | `5` before `34` |
| `"9"` | `"5"` | `"95"` | `"59"` | `a + b` | `-1` | `9` before `5` |

Now the same five elements scored with the key function from section 7, which must — and does —
reproduce exactly the same order:

| s | `int(s)` | `10^len(s) - 1` | `f(s) = int(s)/(10^len - 1)` | repeating decimal | rank |
| - | -------: | --------------: | ---------------------------: | ----------------- | ---: |
| `"9"` | 9 | 9 | 1.0000 | `0.9999…` | 1 |
| `"5"` | 5 | 9 | 0.5556 | `0.5555…` | 2 |
| `"34"` | 34 | 99 | 0.3434 | `0.343434…` | 3 |
| `"3"` | 3 | 9 | 0.3333 | `0.3333…` | 4 |
| `"30"` | 30 | 99 | 0.3030 | `0.303030…` | 5 |

Sorted descending: `["9", "5", "34", "3", "30"]`. `digits[0]` is `"9"`, not `"0"`, so we skip the
fix-up and join:

```text
"9" + "5" + "34" + "3" + "30" = "9534330"
```

Note how tightly `34`, `3` and `30` are packed — `0.3434 > 0.3333 > 0.3030`. That cluster is the
entire difficulty of the problem, and the repeating-decimal column shows why it comes out that
way rather than by digit count or by value.

The degenerate trace, `nums = [0, 0]`: `compare("0", "0")` builds `"00"` both ways, returns `0`,
the sort leaves `["0", "0"]`, `digits[0] == "0"` fires, and we return `"0"` instead of `"00"`.

---

# 15. How I Would Explain This While Coding

> "I'll turn everything into strings first, because the comparison I care about is a string
> comparison and I don't want to redo `str()` inside the comparator.
>
> Then the comparator. For two numbers `a` and `b`, the only two arrangements are `ab` and `ba`,
> and both have the same length, so I can compare them as plain strings — no big integers. If
> `a + b` is bigger, `a` goes first, and `cmp_to_key` wants a negative number for that, so I
> return `-1`.
>
> Before I trust this to `sort`, I should say why it's a real ordering, because a comparator
> that isn't transitive makes `sort` return garbage without complaining. The clean way to see
> it: `a + b >= b + a` means `A·10^q + B >= B·10^p + A`, which rearranges to
> `A/(10^p − 1) >= B/(10^q − 1)`. That right-hand quantity is just the digit block repeated
> forever as a decimal — `5/9` is `0.555…`, `34/99` is `0.3434…`. So I'm really sorting by a
> single real number per element, which is obviously a total order. That also makes `3` before
> `30` intuitive: `333…` beats `303…`.
>
> For global optimality: swapping two adjacent items only changes those two positions and
> nothing else, so if any adjacent pair is out of order I can swap it and strictly improve.
> That means the sorted arrangement is the best one.
>
> Last thing: if the biggest element is `"0"`, then everything is `"0"` and the answer is
> `"0"`, not `"000"`. I check `digits[0]` rather than stripping zeros from the joined string,
> because stripping would turn `"00"` into the empty string."

---

# 16. How I Should Code It in an Interview

1. `digits = [str(x) for x in nums]` — first line, before anything else. Say why: one conversion
   per element instead of `O(log n)` conversions per element inside the comparator.
2. Write `compare(a, b)` as a **named nested function**, not a lambda. It has three branches and
   you want to be able to point at each one while you talk.
3. Get the sign convention right and state it out loud: **negative means "first argument comes
   earlier"**. We want the largest number, so `a + b > b + a` returns `-1`.
4. `digits.sort(key=cmp_to_key(compare))` — and deliberately **no** `reverse=True`. The descending
   direction is already inside the comparator; adding `reverse=True` would flip it back and give
   you the *smallest* number.
5. Zero check **after** the sort, **on `digits[0]`**, **before** the join.
6. `return "".join(digits)`.

Order-of-operations traps that actually bite here:

> **Do not return a bare boolean from the comparator.** `return a + b < b + a` evaluates to
> `True`/`False`, which `cmp_to_key` sees as `1`/`0` — never negative. Timsort asks
> "`is cmp(x, y) < 0`?", which is then never true, so it performs no reordering at all and
> returns the input untouched. `[3, 30, 34, 5, 9]` comes back as `"33034 59"` order, i.e.
> `"3303459"`, with no error message. Return `-1`/`1`/`0` explicitly.
>
> **Do the zero check before joining, not after.** `"".join(digits).lstrip("0")` returns the
> empty string for `[0, 0]`. `str(int("".join(digits)))` happens to work in Python but is a
> fixed-width-overflow bug in any other language, and it hides from the interviewer that you
> spotted the case.
>
> **Do not sort, then reverse, then fix up.** Sorting ascending and calling `reversed()` works
> but then the "is it all zeros" element is at index `-1` before the reverse and index `0`
> after; every extra step is one more place to check the wrong end. Encode the direction once,
> in the comparator.
>
> **Do not convert inside the comparator.** `str(a) + str(b) > str(b) + str(a)` on the raw ints
> is correct but re-converts the same integer on every one of the `O(n log n)` comparisons.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [10, 2]
Expected: "210"
The official minimal case. Catches a comparator sign flip — an inverted comparator returns
"102" here, which is obviously wrong at a glance.
```

```text
nums = [3, 30, 34, 5, 9]
Expected: "9534330"
The core case. Catches sorting by numeric value descending (gives "3430953") and sorting the
strings lexicographically descending (gives "9534303" — right up to the last two elements,
which is exactly what makes it dangerous). If this passes, your ordering rule is right.
```

```text
nums = [0, 0]
Expected: "0"
The all-zeros trap. Catches a missing fix-up ("00"), and catches `lstrip("0")` which returns
the empty string.
```

```text
nums = [10, 0]
Expected: "100"
The opposite failure of the same fix-up: an over-eager zero strip returns "1". Confirms the
check inspects only digits[0], not the whole joined string.
```

```text
nums = [121, 12]
Expected: "12121"
Prefix case where the longer string must go second. Catches any "longer first" or "more digits
first" heuristic, which would give "12112".
```

```text
nums = [5, 55, 555]
Expected: "555555555"
A full tie class. Catches a comparator that returns a nonzero value for equal pairs; with an
inconsistent comparator this input is where the sort's assumptions break first.
```

---

# 18. Common Interview Mistakes

- **Sorting numerically descending.** The single most common first attempt. `[3, 30]` gives
  `"303"`. Say the counterexample before the interviewer does.
- **Sorting the string forms lexicographically descending.** Feels smarter and fails on the same
  input, because lexicographic order declares a prefix smaller than its extension — exactly the
  case where our objective wants the opposite.
- **Asserting transitivity instead of proving it.** "It's obviously a valid comparator" is the
  answer that loses the point. The `A/(10^p − 1)` rearrangement, or the repeating-decimal
  framing, takes thirty seconds and is what the question is for.
- **Returning a boolean from the comparator** — see section 16. This produces a silent
  no-op sort, not a crash, which makes it a nasty debugging session under time pressure.
- **Forgetting the all-zeros case entirely.** It is the only special case in the problem, so it
  is almost certainly in the test set.
- **Fixing zeros with `int()`.** `str(int(joined))` passes on LeetCode Python and would be a
  correctness bug in C++/Java, where the 1000-digit intermediate does not exist. If you use it,
  at least say "in a fixed-width language I'd check `digits[0]` instead".
- **Adding `reverse=True` on top of a descending comparator**, silently producing the smallest
  number. Pick one place to encode direction.
- **Claiming `O(n log n)` without the `L` factor.** Each comparison builds and compares strings
  of length up to `2L`; the honest bound is `O(n · L · log n)`. Interviewers notice when a
  complexity claim quietly treats a non-constant operation as constant.
- **Trying to be clever with digit-by-digit greedy** ("always take the largest leading digit
  next"). It works on many inputs and fails on ties: with `[3, 34]` the leading digits are equal
  and you still have to decide, which lands you back at the concatenation comparison anyway.

---

# 19. Pattern Recognition

## Main Pattern

**Greedy ordering proved by an exchange argument, implemented as a custom-comparator sort.**

The recipe is always the same three moves: (1) show the objective changes only locally when two
adjacent items are swapped; (2) read the pairwise rule directly off that local change; (3) prove
the rule is a total preorder — usually by finding a single numeric key each item can be scored
with — so that sorting by it is meaningful and globally optimal.

## What clues should make me think of it?

- The output is an **ordering** of the input, and the objective is some accumulation over that
  ordering (a concatenation, a total completion time, a weighted sum of positions).
- Swapping two **adjacent** items changes the objective through those two items only. Everything
  before and after is untouched.
- The natural sort key is visibly wrong on a small case, so the ordering must be defined by the
  objective itself rather than by the values.
- `n` is small enough that the difficulty clearly is not the time limit — which usually means
  the difficulty is the *proof*.

## When should I NOT use this pattern?

- **When the pairwise rule is not transitive.** Some ordering objectives genuinely produce
  cyclic preferences (`a` beats `b`, `b` beats `c`, `c` beats `a`). Then no sort can help and
  you need DP over subsets, or a flow/matching formulation. The way to find out is to try to
  build the key function, as we did here; if no single scalar key exists, be suspicious.
- **When items interact beyond adjacency** — for example when the objective depends on prefix
  sums with a capacity constraint, so swapping two adjacent items changes what is feasible
  later. Job-scheduling with deadlines is the classic case where you need a greedy *plus* a
  heap, not a comparator alone.
- **When you are selecting a subset rather than ordering everything.** Sorting is then only the
  first step; the selection still needs a heap, DP, or a matroid argument.

## Related pattern

The closest relatives are the scheduling greedies: ordering jobs by `weight / duration` to
minimise weighted completion time (Smith's rule) is the same proof shape — swap two adjacent
jobs, see what changes, read the ratio off the inequality, sort by the ratio. *Task Scheduler*
(problem 34 in this list) is a different beast despite looking similar: there the answer is a
formula about the most frequent element rather than an ordering rule, because idle slots make
the objective non-local. *3Sum* (problem 16) and *Merge Intervals* (problem 7) also sort first,
but they sort by an obvious key and the sort is a preprocessing step, not the algorithm — here
the comparator *is* the algorithm.

---

# 20. Interview Follow-Ups

**"Prove your comparator is transitive."**
This is the expected follow-up and section 7 is the answer: rearrange `a + b >= b + a` into
`A/(10^p − 1) >= B/(10^q − 1)`, note the divisors are positive so the equivalence is exact, and
conclude that the comparator is `>=` on a scalar key — hence a total preorder. Add the
repeating-decimal interpretation as the intuition.

**"What if the numbers arrive as strings of arbitrary length instead of `int`s?"**
The comparator is unchanged and the proof still holds — nothing in the derivation used
`p, q <= 10`. What changes is the complexity: with `S` the total input length, each comparison
costs `O(S)` in the worst case, so the sort becomes `O(S log n)`. The section 21 padding trick
would break, because `lcm(p, q)` is no longer bounded.

**"What if you had to produce the *smallest* number instead?"**
Flip the comparator (`return 1` when `a + b > b + a`) and the exchange argument flips with it.
But the zero handling gets genuinely harder rather than easier: ascending order puts `"0"`
first, so `[0, 1]` concatenates to `"01"`. You must agree with the interviewer whether the
answer is `"01"`, `"1"`, or `"10"` — the problem is only well posed once leading zeros are
defined away.

**"What if negative numbers were allowed?"**
The problem stops making sense as stated: concatenating `-3` and `5` is not a number in any
useful reading. The honest answer is to ask what the intended semantics are; if it means
"choose signs' positions too", it becomes a different problem entirely and the exchange argument
no longer applies because a minus sign changes the *length* semantics of everything after it.

**"Can you avoid `cmp_to_key`?"**
Yes, and it is worth knowing — see section 21. Under this problem's 10-digit bound, sorting with
`key=lambda s: s * 10` in reverse is provably equivalent.

**"Can you beat `O(n log n)`?"**
Not in the comparison model — section 11 gives the reduction from sorting. You can beat it with
radix sort on the cyclically-extended keys, which is `O(n)` for a fixed digit bound, but the
constant (up to 2520 characters per key in the fully general case) makes it slower than the sort
for any realistic `n`.

**"Your comparison sort assumes transitivity — what actually happens if a comparator lies?"**
Worth being able to answer: Timsort skips comparisons it believes are implied by earlier ones,
so an inconsistent comparator produces an arbitrary permutation. It does not raise, does not
loop forever, and gives no diagnostic. That is precisely why the proof is part of the answer and
not an afterthought.

---

# 21. Alternative Optimal Approach

**Sort by a plain key: repeat each string to a fixed length.**

The repeating-decimal insight says the order is decided by the infinite repetition of each digit
block. We cannot build an infinite string, but we do not need to: two blocks of lengths `p` and
`q` have the same infinite repetition **iff** they agree on their first `lcm(p, q)` characters,
since both sequences are periodic with period `lcm(p, q)` and agreeing on one full period forces
them to be identical everywhere.

Here every value is at most `10^9`, so `p, q <= 10`. Writing `m = min(p, q)`, we have
`lcm(p, q) <= p · q <= m · 10`, so repeating **each** string until it is at least 10 times its own
length always exposes enough characters to decide the comparison correctly:

```python
from typing import List


class KeySolution:
    def largestNumber(self, nums: List[int]) -> str:
        digits = sorted((str(x) for x in nums), key=lambda s: s * 10, reverse=True)
        if digits[0] == "0":
            return "0"
        return "".join(digits)
```

- Time: **`O(n · L · log n)`** — same asymptotics, but the comparisons happen in C on plain
  strings instead of through two layers of Python call, so in practice it is several times
  faster.
- Space: **`O(n · L)`** for the padded keys (Python computes each key once and caches it).

Why this is worth knowing but is *not* the answer to lead with: its correctness depends
entirely on the `10^9` bound. Change the constraint to arbitrary-length inputs and `s * 10` is
no longer guaranteed to expose `lcm(p, q)` characters, and the code silently starts producing
wrong answers on some tie-adjacent pairs. Lead with the comparator, which is correct for every
input, and offer this as the constant-factor optimisation you would use if profiling demanded
it. A subtlety worth mentioning if you present it: for genuinely tied blocks like `"5"` and
`"55"` the padded keys have different lengths and therefore do *not* compare equal — but tied
elements can be ordered either way without changing the output, so this is harmless.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Exchange-argument greedy implemented as a custom-comparator sort
**Brute Force:** Try all `n!` orderings, keep the lexicographically largest concatenation
**Brute Time:** `O(n! · n · L)` — `100!` is about `10^158`, not a computation
**Bottleneck:** Enumeration re-decides the same pairwise question inside every permutation, even
though the decision depends only on the two elements involved
**Key Insight:** `a + b >= b + a` rearranges to `A/(10^p − 1) >= B/(10^q − 1)`, i.e. compare the
digit blocks repeated forever (`5 → 0.555…`, `34 → 0.3434…`) — a scalar key, hence a genuine
total order, hence sortable
**Optimal Algorithm:** Stringify once, sort descending with `cmp_to_key(a+b vs b+a)`, join, and
return `"0"` if the first element is `"0"`
**Optimal Time:** `O(n · L · log n)` — `O(n log n)` comparisons at `O(L)` each
**Optimal Space:** `O(n · L)`
**Invariant:** After sorting, every adjacent pair satisfies `digits[i] + digits[i+1] >=
digits[i+1] + digits[i]`, so no adjacent swap can improve the result — and local optimality is
global because the order is a total preorder
**Main Edge Case:** `[0, 0]` must return `"0"`, not `"00"` — check `digits[0] == "0"` after
sorting, never `lstrip("0")` after joining
**Main Coding Trap:** Returning a boolean from the comparator — `cmp_to_key` reads it as `1`/`0`,
never negative, so the sort silently does nothing

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`
implementations, no notebooks. Searching by title (*Largest Number*), by LeetCode slug
(`largest-number`), by problem number (179) and by normalised filename turned up nothing.

If an implementation appears here later, the four things to check it against are: (a) is the
ordering rule `a + b` versus `b + a` rather than numeric or lexicographic — verify with
`[3, 30, 34, 5, 9]` returning `"9534330"` and not `"9534303"`; (b) does the comparator return
`-1`/`1`/`0` rather than a boolean, since a boolean makes the sort a silent no-op; (c) is the
all-zeros case handled by inspecting the first sorted element rather than by `lstrip("0")` or
`int()` — verify `[0, 0]` returns `"0"` and `[10, 0]` still returns `"100"`; (d) does the stated
complexity include the `O(L)` cost of each string comparison rather than claiming a flat
`O(n log n)`.
