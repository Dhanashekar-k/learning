# Longest Palindromic Substring

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/longest-palindromic-substring
**Topics:** Two Pointers, String, Dynamic Programming, Manacher
**Main Pattern:** Expand around centre (two pointers moving outward from each of the 2n−1 centres)
**CSV Position:** 28
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given a string `s`, return the longest contiguous slice of it that reads the same forwards and
backwards. Return the substring itself, not its length.

The details that actually change the code:

- **"Substring" means contiguous.** This is not *longest palindromic subsequence* (LeetCode
  516), where you may delete characters. Contiguity is what lets us describe every candidate by
  a `(start, end)` pair — or, crucially, by a **centre** — and it is what makes the
  expand-around-centre idea legal at all. A subsequence has no centre to expand from.
- **A single character is a palindrome,** and so is the empty string. Since `1 <= s.length`,
  the answer is always at least one character long and is never empty. So "no valid answer"
  is not a case here — a solution that can return `""` has a bug.
- **Palindromes come in two shapes.** Odd length (`"aba"`, one middle character) and even
  length (`"abba"`, the middle sits *between* two characters). Every algorithm here must handle
  both, and forgetting the even case is the classic way to fail on `"cbbd"`.
- **Multiple answers are acceptable.** For `"babad"`, both `"bab"` and `"aba"` are correct.
  The grader accepts any longest one, so do not write tests that assert a unique string — but
  it is worth knowing which one *your* implementation deterministically produces, so your own
  test harness can compare against a reference.
- **`1 <= s.length <= 1000`**, and `s` contains only digits and English letters. Note "English
  letters", plural cases: `'A'` and `'a'` are different characters, so `"Aa"` has answer
  `"A"`, not `"Aa"`.

What makes it hard is the size of the candidate set. There are `n(n+1)/2` substrings, and
checking one takes up to `O(n)`, so the naive route is cubic. The interesting question — the
one the problem is really asking — is how to avoid re-testing overlapping windows from scratch.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, stressing **contiguous** and stressing that both odd- and even-length
   palindromes exist.
2. Confirm the two things that decide the code shape: return the substring or its length, and
   is the comparison case-sensitive.
3. Read the constraint out loud and say what complexity it implies. `n ≤ 1000` is a very loud
   hint.
4. Name the cubic baseline and then say what you are going to attack about it.

Something you could actually say:

> "So I want the longest contiguous run in `s` that's a palindrome, and I return the actual
> substring. Two shapes to worry about — odd length like `aba` where there's a middle
> character, and even length like `abba` where the middle is between two characters. `cbbd`
> is the case that catches people, because the answer `bb` is even.
> Case-sensitive, I assume, since it says digits and English letters? Good, so `Aa` is just
> `A`.
> On constraints: `n` is at most 1000. `n²` is a million, which is completely fine in Python;
> `n³` is a billion, which is not. So the target is `O(n²)` and I should expect that's the
> intended answer. There's an `O(n)` algorithm — Manacher's — but I'd only reach for it if you
> want it, it's not something I'd derive at a whiteboard.
> The baseline is: try every substring, check each one — that's `O(n³)`. Let me write it and
> then look at what it's redoing, because I think the palindrome property is recursive and
> that's the lever."

---

# 3. Clarifying Questions

Only the ones the statement genuinely leaves open:

- Should I return the substring itself or just its length? (The statement says the substring;
  confirming it takes two seconds and the "just the length" variant is a common follow-up.)
- If there are several longest palindromes, may I return any of them? (Yes here — worth
  confirming, because it changes what your own tests can assert.)
- Is the comparison case-sensitive? (Yes — but the statement only says "digits and English
  letters", not which case, so ask.)
- Do you want the interview-standard `O(n²)` solution, or do you want linear time? (This is
  the useful one. It signals you know Manacher's exists without pretending it is what you would
  invent on the spot, and it lets the interviewer tell you how deep to go.)

Do **not** ask whether `s` can be empty — `1 <= s.length` answers it — or whether a single
character counts as a palindrome; that is a definition you should state, not ask.

**Which constraints actually decide the algorithm:** `n ≤ 1000` is the whole story. `n³ = 10⁹`
character operations in Python is minutes, so the brute force is genuinely out. `n² = 10⁶` is a
few hundred milliseconds in pure Python — comfortably inside the limit — so an `O(n²)`
algorithm is what is being asked for, and there is no pressure to go further. The alphabet
being digits-and-letters (62 symbols) matters only in that it is small enough that random
strings almost never contain long palindromes, which is why expand-around-centre behaves like
`O(n)` in practice and only degrades on contrived repetitive input.

---

# 4. What Should I Notice?

### The palindrome property is *recursively nested*

`s[i..j]` is a palindrome **if and only if** `s[i] == s[j]` **and** `s[i+1..j-1]` is a
palindrome. That single sentence is the entire problem. It says the answer for a window is one
character comparison away from the answer for the window one step smaller on both sides.

Whenever you can write "`P(big)` holds iff a cheap test passes **and** `P(smaller)` holds", you
are looking at a recurrence, and you have exactly two ways to exploit it: **memoise the smaller
results in a table** (dynamic programming), or **order the computation so the smaller result is
already in hand** (which is what expanding from a centre does). Section 6 develops both.

### Every palindrome has a centre, and there are only `2n − 1` centres

Peel a palindrome inward and it shrinks by two characters each time, so it collapses to either
a single character (odd length) or an empty gap between two characters (even length). That
collapse point is its centre, and it is unique.

Count them: `n` single-character centres and `n − 1` gaps between adjacent characters, so
`2n − 1` in total — **linear**, while the number of substrings is quadratic. That mismatch is
the optimisation. If each centre can be handled in `O(n)`, the whole problem is `O(n²)` instead
of `O(n³)`. Any time a quadratic candidate set can be re-indexed by a linear set of anchors,
that is where the factor of `n` comes from.

### Both parities must be handled explicitly

`"cbbd"` has answer `"bb"`; `"babad"` has answer `"bab"`. If you only expand from single
characters you will never find `"bb"`. This is not a nuance, it is a correctness requirement,
and it is worth writing the two calls one under the other so the symmetry is visible.
(Manacher's trick of inserting separators exists precisely to erase this distinction — see
section 21.)

### `n ≤ 1000` — the constraint is telling you the answer

`n²` is a million; `n³` is a billion. The gap between those two numbers is exactly the gap
between "accepted" and "time limit exceeded", so the constraint is a direct instruction: find
an `O(n²)` algorithm. It is also telling you that you do **not** need `O(n)` — which is useful
information, because it means you should not burn interview time trying to recall Manacher's.

### "Return the substring", and ties are free

You need the position, not just a length, so track `(start, length)` rather than accumulating
strings. And since any longest answer is accepted, there is no tie-break rule to implement —
which means a plain strict `>` comparison is sufficient and you never need `>=` logic.

---

# 5. Brute-Force Approach

## Intuition

The answer is one of the substrings. Enumerate all of them and check each. With `n(n+1)/2`
candidates and an `O(n)` palindrome check, this is the definition of the naive approach — and
it is worth writing because the *check* is where the repeated work becomes visible.

One cheap guard is worth keeping: test the length before testing palindromicity. `len` is
`O(1)` and skips the expensive check for every candidate that could not improve the answer.
That does not change the worst case but it makes the baseline honest — you should not present
a straw man.

## Algorithm

1. Initialise `best = ""`.
2. For each `start` from `0` to `n - 1`:
3. &nbsp;&nbsp;For each `end` from `start` to `n - 1`:
4. &nbsp;&nbsp;&nbsp;&nbsp;Let `candidate = s[start..end]`.
5. &nbsp;&nbsp;&nbsp;&nbsp;If `candidate` is longer than `best` **and** it is a palindrome,
   set `best = candidate`.
6. Return `best`.
7. The palindrome check itself: two pointers from the ends, walking inward, returning `False`
   on the first mismatch.

## Python Code

```python
class Solution:
    def longestPalindrome(self, s: str) -> str:
        n = len(s)
        best = ""

        for start in range(n):
            for end in range(start, n):
                candidate = s[start:end + 1]
                # Length first: it is O(1) and skips most palindrome checks.
                if len(candidate) > len(best) and self.is_palindrome(candidate):
                    best = candidate

        return best

    def is_palindrome(self, text: str) -> bool:
        left, right = 0, len(text) - 1
        while left < right:
            if text[left] != text[right]:
                return False
            left += 1
            right -= 1
        return True
```

## Time Complexity

The two loops enumerate every pair `start <= end`, which is `n(n+1)/2 = Θ(n²)` candidates.
Slicing `s[start:end+1]` copies the candidate, costing `Θ(end - start + 1)`, and
`is_palindrome` walks at most half of it, costing `O(end - start + 1)`.

Summing the window lengths over all pairs:

```
sum over start, end of (end - start + 1)  =  sum over L = 1..n of L·(n - L + 1)  =  Θ(n³)
```

So the total is **Θ(n³)** — around `1.7 × 10⁸` character operations at `n = 1000` even after
the length guard prunes most palindrome checks, because the slicing alone is already cubic. In
CPython that is on the order of a minute. Firmly TLE.

## Space Complexity

**O(n)** auxiliary. Each iteration materialises one candidate slice of up to `n` characters,
and `best` holds one more. Nothing quadratic is stored. (Comparing by index instead of slicing
would make it `O(1)`, but it would not change the cubic time.)

## Why This Approach Is Too Slow / Not Ideal

The wasted work is very specific: **each window is tested from scratch, ignoring what was
already proved about the window nested inside it.**

Take `s = "aaaaaaa"` and the window `s[0..6]`. `is_palindrome` compares
`(0,6)`, `(1,5)`, `(2,4)` — three comparisons. Then the loops reach `s[1..5]` and compare
`(1,5)`, `(2,4)` — both already done a moment ago, and both already *known* to have matched.
Then `s[2..4]` redoes `(2,4)` again. Every character pair `(i, j)` is re-compared once for
every nested window that contains it, which is `min(i, n-1-j) + 1` times.

The information is flowing in exactly the wrong direction. The palindrome check discovers
`s[1..5]` is a palindrome *on its way* to deciding `s[0..6]`, and then discards that fact.
Meanwhile, if `s[1..5]` is *not* a palindrome, then `s[0..6]` cannot be either — and the
baseline still walks it, only to fail somewhere inside.

Slicing compounds it. `s[start:end+1]` allocates a fresh string on every one of the `n²/2`
iterations, so even the *setup* for each check is linear before any comparison happens.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two things, and separating them is what leads to the two different `O(n²)` algorithms.

1. **Character-pair comparisons.** The pair `(i, j)` is compared once for every window
   `[i-k, j+k]` the outer loops reach — up to `min(i, n-1-j) + 1` times. On `"a"*n` the total
   count of comparisons performed is `Θ(n³)`, while there are only `Θ(n²)` distinct pairs. So
   at least a factor of `n` is pure repetition.
2. **Sub-window verdicts.** Every time `is_palindrome(s[i..j])` runs to completion
   successfully, it has *simultaneously proved* that `s[i+1..j-1]`, `s[i+2..j-2]`, and every
   further-nested window are palindromes too. The baseline throws away that entire chain of
   conclusions and re-derives each one when the loops eventually reach it.

Both are symptoms of the same thing: the recurrence
`P(i, j) = (s[i] == s[j]) and P(i+1, j-1)` is being evaluated **top-down with no memory**, so
the recursion tree is re-expanded from scratch at every node.

## What information do I wish I had?

> "When I test the window `[i, j]`, I wish I already knew whether `[i+1, j-1]` is a palindrome,
> so that the whole test collapses to **one** character comparison plus one lookup."

If that wish were granted, each window costs `O(1)` instead of `O(n)`, and the total drops
straight from `Θ(n³)` to `Θ(n²)` — the number of windows.

Now notice the *shape* of the wish. It refers to exactly one smaller window, and that window
is the current one shrunk by one on each side. Chase it down:

```
[i, j]  →  [i+1, j-1]  →  [i+2, j-2]  →  ...  →  a single character, or an empty gap
```

Every window in that chain has **the same centre**. That is the observation that turns the
wish into an algorithm, and it is worth stating explicitly at the whiteboard, because it is the
non-obvious step.

## What data structure or technique provides that?

There are two ways to grant the wish, and they correspond to the two standard `O(n²)`
solutions. It is worth being able to present both and say why you prefer one.

**Option A — memoise the verdicts in a table.** Keep a 2-D boolean array `is_pal[i][j]` and
fill it **in order of increasing window length**, so that when you compute `is_pal[i][j]` the
entry `is_pal[i+1][j-1]` (a window two shorter) is already filled. That is textbook interval
DP: `O(n²)` time, but `O(n²)` space for the table.

**Option B — order the computation so the answer is already in your hand.** The chain above
says every window is reachable from its centre by growing outward one step at a time. So fix a
centre and grow: start with the trivial palindrome at that centre, and repeatedly try to extend
by one character on each side. Each extension is exactly one comparison, and — this is the key
— you only *attempt* an extension after the inner window has already been confirmed. The
"lookup" the wish asked for is not a lookup at all: it is the loop's own control flow. If the
inner window failed, you stopped and never asked about the outer one.

This is the **expand around centre** technique: two pointers moving *outward* (unusually — most
two-pointer patterns move inward or in the same direction), anchored at each of the `2n − 1`
centres.

Option B dominates Option A on space: `O(1)` versus `O(n²)`. At `n = 1000` the DP table is a
million Python booleans — tens of megabytes as a list of lists — while expand-around-centre
uses five integers. It is also about ten lines shorter and needs no fill-order reasoning. That
is why it is the answer to present first, with the DP kept in your pocket for section 21.

## What complexity does that remove?

- It removes the `O(n)` cost *per window*. Under option B, the total number of character
  comparisons is `Σ over centres (radius reached + 1)`, and each radius is bounded by `n/2`,
  giving `O(n²)` — versus `Θ(n³)` for the baseline. At `n = 1000` that is roughly `5 × 10⁵`
  comparisons instead of `1.7 × 10⁸`.
- It removes the per-window **allocation**. The baseline builds a fresh string for every one of
  the `n²/2` windows; expand-around-centre compares characters in place and slices exactly
  once, at the very end.
- It removes the enumeration of windows entirely. We never iterate over `(start, end)` pairs —
  we iterate over `2n − 1` centres, and each centre discovers its own maximal window directly.
- Space drops from `O(n)` (candidate slices) to `O(1)`.

What it does **not** remove is the repetition *between adjacent centres*. On `"a"*n`, the
centre at index `c` and the centre at `c+1` expand over almost the same characters. Removing
that last layer of repetition is what Manacher's algorithm does, and it is the honest reason
this solution is not asymptotically optimal — see sections 11 and 21.

---

# 7. Optimal Approach

## Core Idea

Iterate over all `2n − 1` possible centres. For each, run two pointers outward from the centre
while the characters they land on match and both stay in bounds. The window they enclose when
the loop stops is the longest palindrome with that centre. Keep the best `(start, length)` seen
and slice the string once at the end.

The `2n − 1` centres are covered by a single loop over `centre in range(n)` making two calls:
`expand(centre, centre)` for the odd shapes and `expand(centre, centre + 1)` for the even ones.
The even call at `centre = n - 1` immediately falls out of bounds and returns length 0, which
is harmless and saves a special case.

## Why This Works

Two halves.

- **Everything reported is a real palindrome.** The inner loop only steps outward after
  confirming `s[left] == s[right]`, so the enclosed window is symmetric by construction. See
  the invariant below for the precise statement.
- **Nothing is missed.** Let `s[i..j]` be *any* palindromic substring. It has a centre: if
  `j - i + 1` is odd, that centre is the single index `(i + j) // 2` and the odd call reaches
  it; if even, it is the gap between `(i + j - 1) // 2` and `(i + j + 1) // 2`, and the even
  call reaches it. Both indices are in `range(n)`, so the outer loop visits that centre. And
  the expansion from a centre is *maximal* — it stops only at a mismatch or at a string
  boundary, both of which are hard walls — so the length it reports is at least `j - i + 1`.
  Therefore `best_length` is at least the length of every palindromic substring, and since it
  always describes an actual one, it equals the maximum.

## Invariant

Two invariants, at two levels.

**Inner loop (`expand`).** *At the top of each iteration of the `while`, `s[left+1 .. right-1]`
is a palindrome.*

- It holds on entry: for the odd call `left == right == centre`, so the window is
  `s[centre+1 .. centre-1]`, the empty string, trivially a palindrome. For the even call
  `left == centre`, `right == centre + 1`, so the window is again empty.
- It is preserved: the body runs only when `s[left] == s[right]`, and then `left` decreases and
  `right` increases by one, making the new window `s[left .. right]` in old coordinates — an
  old palindrome with a matching character glued to each end, which is a palindrome.
- On exit it gives the return value directly. The loop always overshoots by exactly one on each
  side, so the palindrome is `s[left+1 .. right-1]`: start `left + 1`, length
  `(right - 1) - (left + 1) + 1 = right - left - 1`. That expression is not a magic constant —
  it is the invariant read off literally, which is why it is worth stating before writing the
  `return`.
- It is maximal for that centre: the loop stopped because `left < 0`, or `right >= n`, or
  `s[left] != s[right]`. In the first two cases the window already touches an end of the
  string; in the third, extending would require two unequal characters to be equal.

**Outer loop.** *Before processing centre `c`, `(best_start, best_length)` describes the longest
palindromic substring among all those whose centre is at index `< c` (counting both the odd
centre `c'` and the even centre between `c'` and `c'+1` for every `c' < c`), and `best_length`
is at least 1.* The `≥ 1` part is established by the initialisation `(0, 1)`, which is legal
because `1 <= s.length` guarantees `s[0]` exists and is itself a palindrome — this is why the
function can never return `""`.

---

# 8. Step-by-Step Optimal Algorithm

1. Initialise `best_start = 0` and `best_length = 1`. (Valid because the string is non-empty
   and any single character is a palindrome.)
2. For `centre` from `0` to `n - 1`:
3. &nbsp;&nbsp;Call `expand(s, centre, centre)` — the odd-length case. It returns
   `(start, length)`.
4. &nbsp;&nbsp;If `length > best_length`, record `best_start, best_length = start, length`.
5. &nbsp;&nbsp;Call `expand(s, centre, centre + 1)` — the even-length case, whose middle is the
   gap after `centre`.
6. &nbsp;&nbsp;If `length > best_length`, record it the same way.
7. Return `s[best_start : best_start + best_length]`.
8. `expand(s, left, right)`: while `left >= 0` **and** `right < len(s)` **and**
   `s[left] == s[right]`, decrement `left` and increment `right`. Then return
   `(left + 1, right - left - 1)`.

Two orderings are load-bearing. In step 8 the two bounds checks must precede the character
comparison in the same short-circuiting `and`, or an out-of-range index is evaluated. And in
steps 4 and 6 the comparison must be strict `>`, so that among equal-length palindromes the
earliest centre wins and the result is deterministic.

---

# 9. Optimal Python Solution

```python
from typing import Tuple


class Solution:
    def longestPalindrome(self, s: str) -> str:
        best_start, best_length = 0, 1

        for centre in range(len(s)):
            # Odd length: a single middle character.
            start, length = self.expand(s, centre, centre)
            if length > best_length:
                best_start, best_length = start, length

            # Even length: the middle sits between centre and centre + 1.
            start, length = self.expand(s, centre, centre + 1)
            if length > best_length:
                best_start, best_length = start, length

        return s[best_start:best_start + best_length]

    def expand(self, s: str, left: int, right: int) -> Tuple[int, int]:
        while left >= 0 and right < len(s) and s[left] == s[right]:
            left -= 1
            right += 1
        # The loop overshoots by one on each side, so the palindrome is s[left+1 : right].
        return left + 1, right - left - 1
```

---

# 10. Optimal Complexity

## Time Complexity

The outer loop runs `n` times and makes two `expand` calls, so there are `2n` calls — one per
centre, plus the `n`th even call that immediately fails.

A single `expand` from centre `c` can step outward at most `min(c + 1, n - c)` times before
running off one end of the string, which is `O(n)`. So the crude bound is `n × 2 × O(n)` =
**O(n²)**.

Tighter, and worth deriving because it explains the algorithm's real-world behaviour: the total
number of character comparisons is `Σ over the 2n−1 centres of (radius reached + 1)`. Summing
the maximum possible radii, `Σ_c min(c, n-1-c) ≈ n²/4` for the odd centres and about the same
for the even ones, giving roughly `n²/2` comparisons in the worst case — about `5 × 10⁵` at
`n = 1000`.

That worst case is achieved: on `s = "a" * n` every expansion runs to its full extent. But the
bound is **output-sensitive**. On a string with no repeated adjacent characters every expansion
fails on its first comparison, so the total is `Θ(n)`. Random strings over a 62-symbol alphabet
contain only very short palindromes, so in practice this runs near-linearly and only degrades
on deliberately repetitive input.

The final slice costs `O(best_length) = O(n)`, dominated.

## Space Complexity

**O(1) auxiliary.** The live state is `best_start`, `best_length`, `centre`, `left`, `right`
and the returned two-integer tuple — a constant number of machine words, independent of `n`.
There is no table and no recursion.

This is the concrete advantage over the DP formulation, which needs an `n × n` boolean table:
`10⁶` entries at `n = 1000`, tens of megabytes as a Python list of lists. Say the space
difference out loud — it is the reason to prefer this solution, since the two have the same
time complexity.

The returned substring is `O(n)` output, not auxiliary space.

---

# 11. Why Is This Optimal?

**No — this is not asymptotically optimal, and you should say so rather than overclaim.**

`Ω(n)` is an obvious lower bound: any correct algorithm must read every character, since an
unread character could be changed to create or destroy a longer palindrome without the
algorithm noticing. And that bound is *achievable* — **Manacher's algorithm solves this problem
in `Θ(n)` time** (section 21). So a linear algorithm exists, and expand-around-centre is not
it: it is `Θ(n²)` in the worst case, witnessed concretely by `s = "a" * n`, where every one of
the `2n − 1` centres expands to its full radius and the comparison count is about `n²/2`.

What this solution *is*: **the standard interview-optimal solution.** The tradeoff is explicit
and favourable here:

- **Space.** `O(1)` auxiliary, against `O(n)` for Manacher's (the transformed string and the
  radius array) and `O(n²)` for the DP table. On this axis expand-around-centre is the best of
  the three, and space *is* optimal — you cannot use less than `O(1)`.
- **Derivability.** The chain in section 6 — recurrence → same-centre chain → grow outward —
  is something you can construct at a whiteboard without having seen the problem. Manacher's
  mirror argument is not; it is recalled, not derived, and an interviewer who wants it will ask
  for it by name.
- **Fit to the constraints.** `n ≤ 1000` puts the worst case at about half a million character
  comparisons, a few hundred milliseconds in CPython at the very worst. The extra factor of `n`
  buys nothing here.
- **Correctness surface.** Twelve lines, one loop, one helper, two off-by-ones to get right.
  Manacher's has a mirror index, a right-edge clamp, a separator-index conversion and an
  `(centre − radius) // 2` mapping back to the original string — four places to be wrong under
  pressure.

When the tradeoff flips: if `n` were `10⁵` or `10⁶`, `n²` would be `10^10`–`10^12` and the
quadratic solution would be unusable. Then Manacher's (or binary-search-plus-rolling-hash at
`O(n log n)`, or a palindromic tree) becomes mandatory. The right sentence in an interview is
"this is `O(n²)` with `O(1)` space, which the constraints comfortably allow; if you want linear
I can do Manacher's, but I'd want to talk through the mirror argument carefully" — not "this is
optimal".

---

# 12. Correctness Reasoning

**Termination.** The outer loop is a bounded `range(n)`. Each `expand` loop strictly decreases
`left` and strictly increases `right` every iteration, and the guards `left >= 0` and
`right < len(s)` bound both, so it can run at most `n` times before a guard fails. Every path
terminates.

**Soundness — what is returned is a palindromic substring of `s`.** By the inner invariant of
section 7, when `expand` exits, `s[left+1 .. right-1]` is a palindrome, and its start and length
are exactly what is returned. `best_start, best_length` is only ever assigned from such a
return value, or from the initial `(0, 1)` — and `s[0..0]` is a one-character palindrome, legal
because `1 <= s.length`. The final slice `s[best_start : best_start + best_length]` is
therefore a palindromic substring in every case.

**Completeness — nothing longer exists.** Let `s[i..j]` be any palindromic substring, of length
`L = j - i + 1`.

- If `L` is odd, set `c = (i + j) // 2`. Then `i = c - (L-1)/2` and `j = c + (L-1)/2`, so
  `s[i..j]` is centred at `c` and `0 <= c < n`. The call `expand(s, c, c)` starts with
  `left = right = c` and steps outward as long as characters match. Because `s[i..j]` is a
  palindrome, `s[c-k] == s[c+k]` for every `k <= (L-1)/2`, so the loop cannot stop before
  reaching `left = i - 1`, `right = j + 1`. Hence the returned length is at least `L`.
- If `L` is even, set `c = (i + j - 1) // 2`, so the palindrome straddles the gap between `c`
  and `c + 1`, with `0 <= c < n - 1 < n`. The same argument applies to `expand(s, c, c + 1)`.

Either way the outer loop visits a call returning length `≥ L`, and since `best_length` only
ever grows and is compared with `>`, the final `best_length >= L`. As this holds for every
palindromic substring, `best_length` is the maximum, and by soundness it is attained.

**No out-of-range access.** The only indexing is `s[left]` and `s[right]` inside the `while`
condition, guarded by `left >= 0` and `right < len(s)` as the two preceding operands of the
same `and`. Python evaluates `and` left to right and stops at the first falsey operand, so the
indexing is reached only when both indices are valid. The even call at `centre = n - 1` passes
`right = n`, which fails the second guard immediately — no iteration, return length 0.

**Determinism of the tie-break.** All comparisons are strict `>`, so among palindromes of equal
maximal length, the one found at the smallest centre index wins. Since all maximal-length
palindromes share the same length, they share the same parity, and within one parity a smaller
centre means a smaller start index. So the returned answer is the leftmost longest palindrome —
which is what makes it possible to assert exact string equality against a reference
implementation in the test harness rather than only comparing lengths.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, `n = 1` | `"a"` → `"a"` | Returning `""`, or an expansion loop that never records anything | `best_start, best_length = 0, 1` is seeded before the loop; the odd expansion at centre 0 also returns length 1 |
| Even-length answer | `"cbbd"` → `"bb"` | Expanding only from single characters, so `"bb"` is invisible and the answer is `"b"` | Every centre gets **both** an `expand(c, c)` and an `expand(c, c+1)` call |
| Two different characters | `"ab"` → `"a"` | Returning `"ab"` because a failed even expansion is misread as length 2 | A failed even expansion returns `right - left - 1 = 0`, which never beats `best_length` |
| No palindrome longer than 1 | `"abcde"` → `"a"` | Recording only palindromes that were *grown*, so nothing is recorded and `""` comes back | The seed `(0, 1)` plus the fact that every odd expansion returns at least length 1 |
| All characters equal | `"a" * 1000` → the whole string | The `Θ(n³)` baseline times out; also an `expand` that re-slices strings turns `O(n²)` into `O(n³)` | Every expansion runs to the boundary; work is about `n²/2` in-place character comparisons, `O(1)` space |
| Answer at the very edge | `"abcdd"` → `"dd"`, `"ddabc"` → `"dd"` | `IndexError` from indexing before checking bounds, or an outer loop over `range(1, n-1)` that skips the extreme centres | Bounds are the first two operands of the `and`; the loop covers every centre from 0 to `n−1` |
| Whole string is a palindrome | `"racecar"` → `"racecar"` | An expansion that stops one step early, returning `"aceca"` | The loop stops only on a mismatch or a boundary, and `right - left - 1` accounts for the one-step overshoot |
| Case sensitivity | `"Aa"` → `"A"` | Calling `.lower()` "to normalise", which wrongly returns `"Aa"` | Characters are compared as-is; the alphabet is digits and English letters of both cases |
| Several longest answers | `"babad"` → `"bab"` or `"aba"` | Writing a unit test that asserts one specific string when your implementation returns the other | Strict `>` makes the result deterministic (leftmost longest): `"bab"` |

---

# 14. Dry Run the Optimal Solution

`s = "cbbd"`, `n = 4`. Seeded with `best = (start 0, length 1)` = `"c"`.

| centre | call | pointers when the loop stops | returned `(start, length)` | substring | best after |
| -----: | ---- | ---------------------------- | -------------------------- | --------- | ---------- |
| 0 | odd `(0,0)` | `left = -1`, `right = 1` (left out of bounds) | `(0, 1)` | `"c"` | `(0, 1)` |
| 0 | even `(0,1)` | `left = 0`, `right = 1` (`c` ≠ `b`, no step taken) | `(1, 0)` | `""` | `(0, 1)` |
| 1 | odd `(1,1)` | `left = 0`, `right = 2` (`c` ≠ `b`) | `(1, 1)` | `"b"` | `(0, 1)` |
| 1 | even `(1,2)` | `left = 0`, `right = 3` (`c` ≠ `d`) after one step | `(1, 2)` | `"bb"` | **`(1, 2)`** |
| 2 | odd `(2,2)` | `left = 1`, `right = 3` (`b` ≠ `d`) | `(2, 1)` | `"b"` | `(1, 2)` |
| 2 | even `(2,3)` | `left = 2`, `right = 3` (`b` ≠ `d`) | `(3, 0)` | `""` | `(1, 2)` |
| 3 | odd `(3,3)` | `left = 2`, `right = 4` (right out of bounds) | `(3, 1)` | `"d"` | `(1, 2)` |
| 3 | even `(3,4)` | `left = 3`, `right = 4` (right out of bounds, no step) | `(4, 0)` | `""` | `(1, 2)` |

Final: `s[1 : 1 + 2]` = `"bb"`.

Row 4 is the one that matters — it is the only row that finds anything longer than a single
character, and it comes from the **even** call. Delete the even calls and this string returns
`"c"`.

Rows 1 and 7 show the boundary exits, and rows 2, 6 and 8 show a failed expansion returning
length 0 rather than a negative number or an exception.

---

# 15. How I Would Explain This While Coding

> "The property I care about is recursive — `s[i..j]` is a palindrome exactly when the ends
> match and the inside is a palindrome. So instead of enumerating all `n²` windows and checking
> each in `O(n)`, I'll turn that recurrence around: every palindrome collapses to a centre when
> you peel it inward, so let me enumerate centres and grow outward instead.
> There are `2n − 1` centres — `n` single characters for odd lengths, and `n − 1` gaps between
> adjacent characters for even lengths. I'll cover both with one loop and two calls per index.
> `expand` takes a left and a right pointer and walks them apart while they're in bounds and the
> characters match. The bounds checks have to come first in the `and` so the short-circuit
> protects the indexing.
> When the loop stops, it's overshot by one on each side, so the palindrome is `s[left+1]`
> through `s[right-1]` — start is `left + 1` and the length is `right - left - 1`. I'll return
> indices rather than a slice, because slicing inside the loop would allocate `O(n)` per
> expansion and quietly put the cubic factor back.
> I seed the best at `(0, 1)`, which is safe since the string is non-empty and one character is
> always a palindrome — that's also what guarantees I never return an empty string.
> Time is `O(n²)`: `2n` expansions, each at most `n/2` steps. Space is `O(1)`, which is the real
> reason I prefer this over the DP table — same time, but the table is `n²` booleans.
> I should say clearly that `O(n²)` isn't the theoretical best; Manacher's does it in `O(n)`.
> Given `n ≤ 1000` I don't think that's worth the complexity, but I'm happy to write it if
> you'd like."

---

# 16. How I Should Code It in an Interview

1. Write the `expand` helper **first**, before the main loop. It is where both off-by-ones
   live, and getting it settled means the main loop is trivially readable. Say what it returns
   — `(start, length)`, not a string — and why.
2. In the `while` condition, put the two bounds checks *before* the character comparison:
   `while left >= 0 and right < len(s) and s[left] == s[right]:`. State that you are relying on
   short-circuit evaluation.
3. Before writing the `return`, say the sentence out loud: *"the loop always takes one step too
   many on both sides, so the palindrome is `s[left+1 : right]`."* Then
   `return left + 1, right - left - 1` writes itself instead of being guessed.
4. In the main loop, write the odd call and the even call as two visually parallel blocks. The
   symmetry is what stops you from forgetting the even case, and it is what an interviewer
   scanning your code will check first.
5. Seed `best_start, best_length = 0, 1` and say why it is legal (`1 <= s.length`).
6. Slice exactly once, at the very end.

Order-of-operations traps that actually bite here:

> **Bounds before indexing.** `while s[left] == s[right] and left >= 0 and right < len(s)`
> throws `IndexError` the moment an expansion reaches either end of the string — which happens
> on `"a"` at the very first call. In Python the negative index `s[-1]` is *worse* than an
> exception: it silently wraps to the last character, so an expansion at the left edge can
> compare the wrong pair and report a palindrome that does not exist. This is the single
> nastiest bug in the problem, because it fails silently rather than crashing.

> **Track indices, not strings.** `best = s[left+1:right]` inside `expand`, or
> `if len(candidate) > len(best)` with a fresh slice per step, allocates `O(n)` on every
> expansion step and pushes the real cost back towards `O(n³)`. Carry two integers; slice once.

> **Two calls per centre, not one.** Forgetting the even call is *the* wrong answer on
> `"cbbd"`. Some people instead try to handle both by pre-inserting separators — that is
> Manacher's setup, and mixing half of it into this solution produces index arithmetic that is
> very hard to debug. Pick one approach and commit.

> **Strict `>` when updating the best.** With `>=` you keep overwriting the answer with the
> *last* equally-long palindrome instead of the first. Both are accepted by LeetCode, but it
> makes your result non-deterministic against a reference implementation, which makes your own
> tests much harder to write.

> **Don't `.lower()` the string.** It looks like harmless normalisation and it changes the
> answer on `"Aa"`.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "babad"
Expected: "bab" (or "aba")
The happy path with an odd-length answer that is not at the edge. Catches an expansion that
stops one step early, and catches a solution that only ever looks at prefixes.
```

```text
s = "cbbd"
Expected: "bb"
The even-length test. If you only expand from single characters this returns "b" or "c". This
is the single most important test in the set.
```

```text
s = "a"
Expected: "a"
Minimum input. Catches an IndexError from unguarded expansion at the string boundary, and
catches an implementation that returns "" because no expansion ever succeeded.
```

```text
s = "abcde"
Expected: "a"
No palindrome longer than one character. Catches code that returns "" when nothing grows, and
catches a best-length initialised in a way that never records a length-1 answer.
```

```text
s = "Aa"
Expected: "A"
Case sensitivity. Catches a stray .lower()/.upper() normalisation, which would return "Aa".
```

```text
s = "a" * 1000
Expected: the whole 1000-character string
Maximum constraints and the algorithm's worst case. Catches an O(n^3) solution timing out, and
catches any per-step string slicing inside expand (which turns O(n^2) into O(n^3) allocation).
```

---

# 18. Common Interview Mistakes

- **Handling only odd-length palindromes.** The `"cbbd"` failure. If you write one `expand`
  call per centre, this is guaranteed. Write the two calls together.
- **Indexing before checking bounds** in the `while` condition. In Python this does not
  reliably crash — `s[-1]` wraps to the end of the string — so it produces *wrong answers* on
  inputs like `"aba"` rather than a clean exception. The `left >= 0` guard is not defensive
  padding; it is load-bearing.
- **Getting `right - left - 1` wrong.** After the loop, `left` and `right` are both one step
  outside the palindrome. Writing `right - left` (too long by one) or `right - left - 2`
  (too short) are both common. Derive it from the invariant instead of recalling it.
- **Slicing inside the expansion.** Building candidate strings per step reintroduces the
  allocation cost the whole optimisation removed.
- **Confusing this with longest palindromic *subsequence*.** LeetCode 516 is a different
  problem with a different `O(n²)` DP (equivalently, the LCS of `s` and its reverse). Applying
  that DP here gives the wrong answer, because a subsequence need not be contiguous.
- **Reaching for the `O(n²)` DP table first.** It is a correct answer, but it costs `O(n²)`
  space for the same `O(n²)` time. If you present it, be ready for "can you do it in less
  space?" — and the answer is this section's solution, so you may as well start here.
- **Claiming expand-around-centre is optimal.** It is not; Manacher's is `Θ(n)`. Say "standard
  interview solution, `O(n²)` time and `O(1)` space, and there is a linear algorithm if you
  want it". Overclaiming is worse than not knowing.
- **Attempting Manacher's from memory and stalling.** If you cannot state the mirror invariant
  cleanly, do not start writing it. A confident correct `O(n²)` beats a half-recalled `O(n)`.
- **Asserting a unique expected string in your own tests.** `"babad"` legitimately has two
  answers. Compare against a reference that uses the same tie-break, or compare lengths plus
  verify the result is a palindrome and a substring.

---

# 19. Pattern Recognition

## Main Pattern

**Expand around centre** — re-index a quadratic set of candidate windows by a *linear* set of
anchors, then grow greedily from each anchor. Mechanically it is two pointers moving
**outward**, which is unusual: most two-pointer problems move inward from the ends or forward
in the same direction.

## What clues should make me think of it?

- The property being searched for is **hereditary inward**: if a window has it, so does the
  window one step smaller on both sides. Formally `P(i, j) ⟹ P(i+1, j-1)`. This is what lets
  you stop expanding at the first failure — no larger window at that anchor can succeed either.
- The structure is **symmetric about a point**, so a quadratic candidate set collapses onto a
  linear set of anchors. Whenever you can say "every candidate is determined by an anchor plus
  a radius", you have traded `O(n²)` enumeration for `O(n)` enumeration.
- The recurrence `P(i, j) = test(s[i], s[j]) and P(i+1, j-1)` refers to exactly **one** smaller
  subproblem, and that subproblem shares the anchor. (If it referred to several smaller
  subproblems, you would need a DP table instead — you cannot walk several chains at once.)
- Both parities exist, so there are `2n − 1` anchors rather than `n`. Seeing the "odd and even
  centres" split is itself a strong tell.

## When should I NOT use this pattern?

- When the property is **not hereditary inward**. "Longest substring with at most `k` distinct
  characters" shrinks nicely from the *ends*, not symmetrically — that is a sliding window, and
  expanding from a centre proves nothing.
- When the target is a **subsequence** rather than a substring. There is no centre to expand
  from once characters may be skipped; you need the two-index DP (LeetCode 516).
- When `n` is large. At `10⁵`+ the `Θ(n²)` worst case is fatal and you need Manacher's, a
  binary search over lengths with rolling hashes (`O(n log n)`, with a collision caveat), or a
  palindromic tree.
- When you need every palindromic substring **materialised**. The output alone can be `Θ(n²)`
  characters on `"a"*n`, so no algorithm beats that — though *counting* them is still fine with
  this exact loop (see section 20).

## Related pattern

**Interval / substring DP** is the other face of the same recurrence. `is_pal[i][j]` filled in
increasing window length is the memoised version of what expansion computes on the fly; the
whole difference is that DP stores the sub-verdicts while expansion arranges never to need
them. Recognising that a "grow from an anchor" algorithm and an "interval DP" are the same
recurrence under different evaluation orders is the transferable insight — it is the same
relationship as iterative-bottom-up versus memoised-top-down in any DP.

**Palindromic Substrings (LeetCode 647)** is literally this loop with a counter instead of a
maximum, and **Palindrome Partitioning (131)** uses this same `is_pal` precomputation as its
inner oracle. If you can write this one, both of those are ten minutes of work.

---

# 20. Interview Follow-Ups

**"Count all palindromic substrings instead of finding the longest."**
That is LeetCode 647, and it is the same loop. Every successful step of an expansion
corresponds to exactly one palindrome centred there, so if a centre's maximal palindrome has
length `L`, it contributes `(L + 1) // 2` palindromes — check it: an odd centre with radius `r`
has length `2r + 1` and contributes `r + 1` (lengths 1, 3, …, 2r+1); an even centre with
half-width `r` has length `2r` and contributes `r`. Accumulate `(length + 1) // 2` per call
instead of taking a maximum. Still `O(n²)` time, `O(1)` space.

**"What if `n` were 10⁶?"**
`n²` becomes `10¹²` and this is unusable. Manacher's `Θ(n)` is the direct answer (section 21).
An alternative that is easier to derive under pressure is binary search on the answer's length
with rolling hashes: `"there is a palindrome of length L"` is monotone **within a parity
class** — strip one character from each end of a length-`L` palindrome to get a length-`L−2`
one — so run two binary searches, one over odd lengths and one over even. Each check compares
hashes of every window against the hashes of the reversed string, `O(n)` per check, giving
`O(n log n)`. Caveat worth stating: hashing gives a probabilistic answer unless you use double
hashing or verify the final candidate directly.

**"Return only the length."**
Return `best_length` and drop the final slice. Nothing else changes — and it makes the
`(start, length)` representation look like the right choice from the start.

**"Longest palindromic *subsequence*?"**
Different problem (LeetCode 516) and expansion does not apply. It is `LCS(s, reverse(s))`, or
directly a `dp[i][j]` interval DP: `dp[i][j] = dp[i+1][j-1] + 2` when `s[i] == s[j]`, else
`max(dp[i+1][j], dp[i][j-1])`. `O(n²)` time, `O(n)` space with a rolling row.

**"Count the *distinct* palindromic substrings."**
The set of distinct palindromic substrings of a length-`n` string has at most `n` elements — a
surprising and useful fact. An Eertree (palindromic tree) builds all of them in `O(n)` and is
the right structure; a hash set plus this loop works too but can be `Θ(n²)` in both time and
space on `"a"*n`.

**"Shortest palindrome you can make by prepending characters."**
LeetCode 214. It reduces to finding the longest palindromic **prefix**, which is the KMP
failure function of `s + '#' + reverse(s)` — a nice demonstration that not every palindrome
question wants a centre-expansion.

**"Does it change if the alphabet is huge, or Unicode?"**
No. Nothing in the algorithm depends on the alphabet size; it only ever compares two characters
for equality. That is a real advantage over any approach that indexes by character.

---

# 21. Alternative Optimal Approach

Two genuinely useful alternatives, in increasing order of how unlikely you are to need them.

### Dynamic programming over intervals — `O(n²)` time, `O(n²)` space

The direct memoisation of the recurrence. `is_pal[i][j]` is `True` when `s[i..j]` is a
palindrome. Fill **in order of increasing window length**, so that `is_pal[i+1][j-1]` — a
window two shorter — is already known when it is needed. Length-1 windows seed the diagonal;
length-2 windows are the base case that has no inner window to consult, which is why the
`length == 2` disjunct is there.

```python
class Solution:
    def longestPalindrome(self, s: str) -> str:
        n = len(s)
        is_pal = [[False] * n for _ in range(n)]
        best_start, best_length = 0, 1

        for i in range(n):
            is_pal[i][i] = True

        # Grow by length so that is_pal[i + 1][j - 1] is already filled in.
        for length in range(2, n + 1):
            for i in range(n - length + 1):
                j = i + length - 1
                if s[i] != s[j]:
                    continue
                if length == 2 or is_pal[i + 1][j - 1]:
                    is_pal[i][j] = True
                    if length > best_length:
                        best_start, best_length = i, length

        return s[best_start:best_start + best_length]
```

- Time: **`Θ(n²)`** — every `(i, j)` pair with `i <= j` is visited once and costs `O(1)`.
  Note this is `Θ`, not `O`: unlike expansion, the DP always does the full quadratic work even
  on a string with no palindromes at all.
- Space: **`Θ(n²)`** — `10⁶` booleans at `n = 1000`, which as a Python list of lists is tens of
  megabytes. This is its only real weakness, and it is decisive.

Why it is still worth knowing: it makes the recurrence explicit, it is the version you extend
when you need `is_pal` as an *oracle* for another algorithm (Palindrome Partitioning, LeetCode
131, precomputes exactly this table), and articulating "expansion is this DP with the
evaluation order chosen so the table becomes unnecessary" is a strong thing to be able to say.

### Manacher's algorithm — `Θ(n)` time, `Θ(n)` space

**Be honest about this one: it is not expected in a normal interview.** Nobody derives it at a
whiteboard. Present it only if asked for linear time, or as a named thing you know exists.

Two ideas. First, interleave a separator between every pair of characters (and at both ends):
`"abba"` becomes `"#a#b#b#a#"`. Now every palindrome in the transformed string has odd length,
which erases the even/odd split entirely — a palindrome of radius `r` in `t` corresponds to a
substring of length exactly `r` in `s`. Second, maintain the palindrome discovered so far that
reaches furthest right, given by its centre and its right edge. For a new position `i` inside
that palindrome, the mirror position `2·centre − i` has already been solved, and by symmetry
its radius transfers to `i` — clamped by the known right edge, since beyond it symmetry
guarantees nothing. Only the part of the radius beyond the clamp ever needs real character
comparisons.

```python
class Solution:
    def longestPalindrome(self, s: str) -> str:
        # Interleave separators so every palindrome in t has odd length.
        t = "#" + "#".join(s) + "#"
        radius = [0] * len(t)
        centre = 0          # centre of the palindrome reaching furthest right
        right = 0           # index of the rightmost character that palindrome covers
        best_centre, best_radius = 0, 0

        for i in range(len(t)):
            if i < right:
                mirror = 2 * centre - i
                # Safe to copy the mirror's radius, but never past the known right edge.
                radius[i] = min(right - i, radius[mirror])

            # Only ever grow beyond what the mirror already guaranteed.
            while (i - radius[i] - 1 >= 0
                   and i + radius[i] + 1 < len(t)
                   and t[i - radius[i] - 1] == t[i + radius[i] + 1]):
                radius[i] += 1

            if i + radius[i] > right:
                centre, right = i, i + radius[i]

            if radius[i] > best_radius:
                best_centre, best_radius = i, radius[i]

        # A radius of r in t is exactly a substring of length r in s.
        start = (best_centre - best_radius) // 2
        return s[start:start + best_radius]
```

- Time: **`Θ(n)`**. The amortisation argument is the whole point: every iteration of the inner
  `while` strictly increases `right`, and `right` only ever moves forward and is bounded by
  `len(t) ≈ 2n`. So across the entire run the inner loop executes at most `2n` times in total,
  regardless of how it is distributed. The outer loop is `2n + 1` iterations of `O(1)` work.
- Space: **`Θ(n)`** for `t` and `radius` — worse than expansion's `O(1)`, better than the DP's
  `O(n²)`.

The two places it goes wrong when written from memory: the clamp must be `min(right - i,
radius[mirror])` (dropping the clamp breaks it on inputs where the mirror's palindrome extends
past the known right edge), and the mapping back to `s` is `start = (best_centre −
best_radius) // 2` with length `best_radius`, which is easy to get off by one.

**Verdict.** For `n ≤ 1000`, expand-around-centre is the right answer to give: same asymptotic
time as the DP with `O(1)` instead of `O(n²)` space, and a factor of `n` worse than Manacher's
in a worst case the constraints make irrelevant. Know the DP because it generalises to other
palindrome problems; know that Manacher's exists and roughly how it works, and say so honestly
rather than attempting it under pressure.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Expand around centre — two pointers moving outward from each of the `2n − 1`
centres
**Brute Force:** Enumerate all `n(n+1)/2` substrings and test each with a two-pointer
palindrome check
**Brute Time:** Θ(n³) — `Θ(n²)` windows, each costing `O(n)` to slice and verify
**Bottleneck:** Every window is tested from scratch; confirming `s[i..j]` already proves
`s[i+1..j-1]`, and that verdict is thrown away and re-derived
**Key Insight:** `P(i,j) = (s[i]==s[j]) and P(i+1,j-1)`, and the chain `[i,j] → [i+1,j-1] → …`
all shares one centre — so enumerate the `2n − 1` centres (linear) instead of the windows
(quadratic) and grow outward, which makes the sub-verdict a consequence of control flow rather
than a table lookup
**Optimal Algorithm:** For each `centre`, run `expand(centre, centre)` and
`expand(centre, centre+1)`; each walks `left--`/`right++` while in bounds and matching, then
returns `(left+1, right-left-1)`; keep the best `(start, length)` and slice once at the end
**Optimal Time:** O(n²) worst case (about `n²/2` comparisons on `"a"*n`); Θ(n) on strings with
no repeats — **not asymptotically optimal, Manacher's is Θ(n)**
**Optimal Space:** O(1) auxiliary — the reason to prefer it over the `O(n²)`-space DP table
**Invariant:** At the top of the `expand` loop, `s[left+1 .. right-1]` is a palindrome; the loop
overshoots by one on each side, so length is `right - left - 1`
**Main Edge Case:** `"cbbd"` → `"bb"` — the even-length centre; also `"a"` and `"Aa"`
**Main Coding Trap:** Two calls per centre (odd **and** even), and put `left >= 0 and right <
len(s)` **before** `s[left] == s[right]` — a negative index silently wraps in Python instead of
raising

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories and no Python,
notebook or other implementation files. A search by problem title
("Longest Palindromic Substring"), by LeetCode slug (`longest-palindromic-substring`), by
normalised filename (`028_longest_palindromic_substring`, `longest_palindromic_substring`) and
by folder name found nothing.

If an implementation turns up here later, the four things to check it against are: (a) does it
handle **even-length** centres, i.e. does it return `"bb"` on `"cbbd"`; (b) are the bounds
checks evaluated before the character comparison, so an expansion at the left edge cannot use
Python's wrapping negative index and silently report a false palindrome; (c) does it carry
`(start, length)` rather than slicing strings inside the expansion loop, which would restore a
cubic allocation cost; and (d) if it is the DP variant, does it seed the length-1 diagonal and
special-case length 2, without which `"abcde"` returns `""` and `"aa"` is missed.
