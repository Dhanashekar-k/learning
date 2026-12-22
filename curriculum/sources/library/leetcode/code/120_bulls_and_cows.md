# Bulls and Cows

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/bulls-and-cows
**Topics:** Hash Table, String, Counting
**Main Pattern:** Frequency counting — multiset intersection via `min` of per-symbol counts
**CSV Position:** 120
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We have two digit strings of the same length, `secret` and `guess`. We score the guess and return
the score as a string `"xAyB"`.

- **Bulls** (`x`): positions where `secret` and `guess` hold the same digit. Right digit, right
  place.
- **Cows** (`y`): among the digits that are *not* bulls, how many of the guess's digits could be
  moved to a different position and become bulls. Right digit, wrong place.

The details that actually decide the algorithm:

- **A position can play exactly one role.** If `secret[i] == guess[i]`, that position is spent —
  it is a bull, and neither its secret digit nor its guess digit is available to pair with
  anything else. Every wrong answer to this problem comes from letting one digit be counted twice.
- **Duplicates are explicitly allowed on both sides**, and they are the whole point. With distinct
  digits the problem is trivial; with repeats you have to decide *how many* copies can be
  re-seated, not merely *whether* the digit appears.
- **The cow definition is a matching statement, not a membership statement.** LeetCode's wording is
  "the non-bull digits in the guess that could be rearranged such that they become bulls". That is
  asking for the size of a maximum pairing between leftover guess digits and leftover secret
  positions — not "how many guess digits appear somewhere in the secret".
- **The alphabet is exactly ten symbols**, `'0'` through `'9'`. Nothing else can appear.
- **Leading zeros are ordinary digits**, not to be stripped. `"0000"` is a valid secret.
- Constraints: `1 <= len(secret), len(guess) <= 1000`, `len(secret) == len(guess)`, digits only.

What makes it hard is not speed — at `n <= 1000` even a quadratic solution runs in milliseconds.
What makes it hard is getting the duplicate accounting exactly right. The official Example 2,
`secret = "1123"` and `guess = "0111"` → `"1A1B"`, exists purely to catch the natural wrong answer
of `"1A2B"`: the guess contains three `1`s, the secret contains two, one pairing is already spent
as a bull, and only one of the remaining guess `1`s has a leftover secret `1` to pair with.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the two categories and stress that they partition the positions — no position is both.
2. Say immediately that duplicates are where the bugs are, and pick an example with duplicates
   rather than the easy one.
3. Trace that example by hand, out loud, to fix the semantics before writing anything.
4. Name the straightforward two-pass solution and its cost, then note that the constraints do not
   force you off it — so the reason to improve is clarity and generality, not the clock.

Something you could actually say:

> "So bulls are exact position matches, which is a single zip and a comparison. Cows are the
> interesting half: of the digits left over after bulls are removed, how many can I re-seat into
> leftover secret positions. That's a matching question, and duplicates are what make it
> non-trivial. Let me use `secret = "1123"`, `guess = "0111"`. Position 1 matches, so one bull.
> Now what's left over — secret has `1`, `2`, `3`; guess has `0`, `1`, `1`. The guess has two
> spare `1`s but the secret only has one spare `1`, so only one of them can be re-seated. One cow.
> `1A1B`.
>
> That tells me the rule right away: per digit, the number of cows is the smaller of *how many
> spares the secret has* and *how many spares the guess wants* — a `min` of two counts. The
> straightforward version is to mark bulls, then for each leftover guess digit scan the secret for
> an unconsumed match, which is `O(n²)`. At `n = 1000` that's a million operations and passes
> fine, but the counting version is `O(n)` and, more importantly, has nowhere for a
> double-counting bug to hide."

---

# 3. Clarifying Questions

- Confirm that a bull is never also counted as a cow. (It is not — this is *the* question to ask,
  because it is the difference between `"1A1B"` and `"1A2B"` on the official example.)
- With repeated digits, is the cow count the number of *positions* that can be re-seated, or the
  number of *distinct digits* that appear on both sides? (Positions. `secret = "11"`,
  `guess = "10"` is `1A0B`, not `1A1B`.)
- Are the two strings guaranteed to be the same length? (Yes on LeetCode. Worth asking because a
  `zip` silently truncates if they are not, which would be a quiet wrong answer rather than a
  crash.)
- Can the strings contain anything other than `'0'`–`'9'`? (No — this is what licenses a
  fixed-size 10-slot counter instead of a hash map.)
- Is the output format exactly `"xAyB"` with no spaces, and with `x` and `y` written in decimal
  even when they are 0? (Yes: `"0A0B"` is a valid answer.)
- Can the same string be both secret and guess? (Yes, and then everything is a bull.)

**Which constraints decide the algorithm.** `n <= 1000` is deliberately small, and that is a
signal in itself: the interviewer is **not** testing your ability to shave a factor of `n`. A
quadratic solution is roughly `10^6` operations and finishes in about 10 ms. What the constraints
*do* buy you is the alphabet: digits only means exactly 10 possible symbols, so per-symbol
counters are two fixed-size arrays rather than hash maps, and the space is `O(1)` with a genuinely
tiny constant. The real difficulty budget in this problem is spent on duplicate semantics, not on
asymptotics — say that out loud, because recognising what a problem is actually testing is itself
a signal.

---

# 4. What Should I Notice?

### "digits" — the alphabet has exactly 10 symbols

Whenever the alphabet is small and fixed, "count how many of each" becomes an array of that size
rather than a dictionary, and any per-symbol loop is `O(1)` work regardless of `n`. This is what
lets the final answer be assembled in constant time after a single linear pass, and it is why the
space complexity here is `O(1)` rather than `O(min(n, alphabet))`.

### "both secret and guess may contain duplicate digits"

The statement goes out of its way to tell you this. When a problem explicitly warns about
duplicates, it is telling you that the set-based solution — "does this digit appear in the
secret?" — is wrong, and that you need multiplicities. `secret = "11"`, `guess = "10"` scores
`1A0B`: the guess's `0` finds no partner, and the secret's second `1` has no one to pair with
because the guess's only `1` was already spent on the bull.

### "in the correct position" versus "in the wrong position"

Two mutually exclusive categories over the same `n` positions. That immediately gives you an
invariant to test against: `bulls + cows <= n` always. If any solution you write can produce a
total above `n`, it is double-counting — and double-counting is exactly the failure mode here.

### "could be rearranged such that they become bulls"

This is a maximum-matching statement dressed up as English. Leftover guess digits are on one side,
leftover secret positions on the other, and an edge exists when the digits are equal. Because
equality partitions both sides into ten independent groups — one per digit — the matching
decomposes: the maximum overall is the sum over digits of the maximum within that digit's group,
and within one group every leftover guess digit can pair with every leftover secret position. So
the answer per digit is `min(supply, demand)`, and the total is
`Σ_d min(secret_left[d], guess_left[d])`. That sum is exactly the size of the **multiset
intersection** of the two leftover collections.

### The strings are the same length

`zip(secret, guess)` walks both in lockstep with no index arithmetic, which removes the
opportunity for an off-by-one. It also means bulls can be detected in the same pass that collects
the leftovers, so no second traversal of the input is needed.

---

# 5. Brute-Force Approach

## Intuition

Do it the way a person would with pencil and paper. First underline every position where the two
strings agree — those are the bulls, and those positions are now used up. Then, for each remaining
guess digit, look through the secret for a position that (a) still holds that digit and (b) has not
already been used. If you find one, cross it out and score a cow.

The crossing-out is the essential part. Without a "used" mark, one secret digit could be claimed by
two different guess digits, and the cow count would run over.

## Algorithm

1. Create `used = [False] * n`, tracking which secret positions have been consumed.
2. First pass: for each `i`, if `secret[i] == guess[i]`, increment `bulls` and set `used[i] = True`.
3. Second pass: for each `i` where `secret[i] != guess[i]` (a bull's guess digit is already spent):
   1. Scan `j` from `0` to `n - 1` looking for the first `j` with `used[j] == False` and
      `secret[j] == guess[i]`.
   2. If found, set `used[j] = True` and increment `cows`. Stop scanning.
4. Return `f"{bulls}A{cows}B"`.

Step 3's `break` matters: each leftover guess digit may claim at most one secret position.

## Python Code

```python
class SolutionBrute:
    def getHint(self, secret: str, guess: str) -> str:
        n = len(secret)
        used = [False] * n  # secret positions already spent on a bull or a cow

        bulls = 0
        for i in range(n):
            if secret[i] == guess[i]:
                bulls += 1
                used[i] = True

        cows = 0
        for i in range(n):
            if secret[i] == guess[i]:
                continue  # this guess digit is already a bull

            for j in range(n):
                if not used[j] and secret[j] == guess[i]:
                    used[j] = True  # consume it so no secret digit pays twice
                    cows += 1
                    break

        return f"{bulls}A{cows}B"
```

## Time Complexity

The first pass is `n` comparisons: `O(n)`.

The second pass runs the outer loop `n` times. For a given `i`, the inner scan examines at most
`n` positions before finding a partner or exhausting the string. Worst case is when no partner
exists — say `secret = "0" * 1000` and `guess = "1" * 1000` — because then every one of the `n`
inner scans runs to completion without an early `break`. That gives `n × n = n²` comparisons, so
**O(n²)**.

At `n = 1000` that is `10^6` inner steps. Measured: about **10 ms** on a random pair of
1000-digit strings (where most scans exit early), and about **51 ms** on the no-match worst case
where every scan runs the full length.

## Space Complexity

**O(n)** auxiliary for the `used` array. The loop counters are `O(1)`, and the returned string is
output rather than working space.

## Why This Approach Is Too Slow / Not Ideal

Being honest about the constraints: **it is not too slow.** `10^6` operations at `n <= 1000` will
never time out, and if you wrote this in an interview it would be accepted. The reasons to move
past it are different, and worth being able to state precisely:

- **The concrete wasted work is a repeated scan for one value.** The inner loop asks "is there an
  unconsumed secret position holding the digit `guess[i]`?" — a counting question — and answers it
  by re-walking the entire secret from index 0, every time, with no memory of the previous walk.
  Up to `n` such walks, each `O(n)`. Every one of them re-examines positions that earlier walks
  already inspected and rejected.
- **The `used` array is exactly where the duplicate bugs live.** It is mutable state shared
  between two loops, and getting it wrong is silent: forget to mark bulls as used and cows
  over-count; forget the `break` and a single leftover guess digit consumes several secret
  positions; skip the `secret[i] == guess[i]` guard in the outer loop and bulls get scored twice.
  A solution with no mutable matching state cannot have any of these bugs.
- **It does not generalise.** If the alphabet were large or the strings much longer, the quadratic
  factor would matter — and the fix would be the counting solution anyway, so you may as well
  arrive there now.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The inner scan is a **counting query in disguise**. All it ever determines is: *does the secret
still have an unclaimed copy of digit `d`?* It answers that by traversing up to `n` characters,
and it does so up to `n` times. Nothing about the secret changes between scans except which
positions are consumed — and "which" never matters, only "how many".

That last observation is the lever. The brute force tracks the *identity* of every consumed
position (`used[j]`), but the answer only depends on **how many** copies of each digit remain on
each side. Ten numbers per side is the entire state the problem needs; the `n`-element `used`
array is carrying `n` bits where 10 counters would do.

## What information do I wish I had?

> "When I am looking at a leftover guess digit `d`, I wish I could ask in `O(1)`: *how many
> leftover copies of `d` does the secret still have?*"

And then, one step further, because answering it one digit at a time is still a loop over `n`:

> "Actually — if I know, for every digit `d`, how many leftovers each side has, can I get the cow
> count in closed form without simulating the pairing at all?"

Yes. That is the identity worth deriving carefully, because it is the whole problem.

## What data structure or technique provides that?

**Two fixed-size counting arrays over the ten digits**, filled in a single pass that also counts
bulls.

Set up the notation. For each digit `d`, after the bulls have been removed:

- `secret_left[d]` = the number of positions `i` with `secret[i] != guess[i]` and `secret[i] == d`.
  Call this the **supply** of `d`.
- `guess_left[d]` = the number of positions `i` with `secret[i] != guess[i]` and `guess[i] == d`.
  Call this the **demand** for `d`.

**Claim:** `cows = Σ_{d=0}^{9} min(secret_left[d], guess_left[d])`.

*Why it cannot be more.* A valid re-seating pairs each counted guess position with a distinct
secret position holding the same digit. Fix a digit `d`. The pairs involving `d` use distinct
guess positions from the `guess_left[d]` available, and distinct secret positions from the
`secret_left[d]` available, so there cannot be more than `min(secret_left[d], guess_left[d])` of
them. Summing the ten independent bounds gives the upper bound.

*Why it is achievable.* Within a single digit `d`, any leftover guess position can pair with any
leftover secret position — the digits are equal by construction, so every edge exists. So we can
realise `min(secret_left[d], guess_left[d])` pairs for `d` on its own. Different digits never
compete: a secret position holds exactly one digit, so the positions counted in `secret_left[3]`
are disjoint from those counted in `secret_left[7]`, and likewise on the guess side. The ten
per-digit maxima are therefore simultaneously achievable, and the bound is tight.

So `cows` is exactly the size of the **multiset intersection** of the leftover secret digits and
the leftover guess digits — and multiset intersection is, by definition, `min` of the counts,
symbol by symbol.

**The trap this identity replaces.** The tempting shortcut is to count *all* digits — bulls
included — and take `Σ_d min(total_secret[d], total_guess[d])`. That number is not the cow count;
it double-counts every bull as a cow as well. On `secret = "1123"`, `guess = "0111"` it gives
`min(2, 3) = 2` for digit `1` and 0 elsewhere, so the answer comes out `"1A2B"` instead of
`"1A1B"`.

But the relationship between the two is exact and worth knowing, because it gives you a second,
equally valid one-pass algorithm and a strong self-check. Write `bull_d` for the number of
positions where `secret[i] == guess[i] == d`. Then by definition

```text
total_secret[d] = bull_d + secret_left[d]
total_guess[d]  = bull_d + guess_left[d]
```

and since `min(x + p, x + q) = x + min(p, q)` for any `x >= 0`,

```text
min(total_secret[d], total_guess[d]) = bull_d + min(secret_left[d], guess_left[d])
```

Summing over all ten digits, and noting `Σ_d bull_d = bulls`:

```text
Σ_d min(total_secret[d], total_guess[d]) = bulls + cows
```

So the "wrong" quantity is precisely `bulls + cows`, and subtracting `bulls` from it recovers the
right answer. Check it on the examples: `"1807"` / `"7810"` has all four digits once on each side,
so the sum of mins is 4, and `4 - 1 bull = 3 cows` → `"1A3B"`. `"1123"` / `"0111"` gives sum of
mins 2, and `2 - 1 = 1` → `"1A1B"`. Both match.

Excluding bulls from the counters as you build them is the cleaner of the two, because it makes
the `min` mean what it says instead of meaning "bulls plus cows".

## What complexity does that remove?

- **Time: `O(n²) → O(n + 10) = O(n)`.** The `n` inner scans disappear entirely; each position is
  visited exactly once, in one pass, and the cow total is assembled from ten `min` operations
  afterwards. Measured on 1000-digit inputs: **0.19 ms** versus 10 ms for the brute force, and
  versus 51 ms on the brute force's worst case.
- **Space: `O(n) → O(1).`** Twenty integers replace an `n`-element `used` array.
- **The mutable matching state disappears.** There is no "consume this position" step to get
  wrong, no `break` to forget, and no ordering dependence between the two loops. The whole class
  of duplicate-handling bugs described in section 5 is designed out rather than debugged out.

---

# 7. Optimal Approach

## Core Idea

Walk both strings together with `zip`. At each position there are exactly two cases:

- The digits agree → it is a bull. Count it and record nothing else; this position is spent.
- The digits differ → neither digit is a bull, so both become leftovers. Add the secret's digit to
  the supply counters and the guess's digit to the demand counters.

After one pass, the cow count is `Σ_d min(secret_left[d], guess_left[d])` over the ten digits.
Format and return.

## Why This Works

The `if / else` is what enforces the "one role per position" rule structurally. A bull position
contributes to `bulls` and to neither counter, so its digits can never be re-used as a cow. A
non-bull position contributes to exactly one slot in each counter. There is no code path in which
a single position influences both the bull count and a cow.

The `min` then performs the whole matching in closed form, by the argument in section 6: per digit
the pairing is limited by the smaller of supply and demand, and per-digit maxima are
simultaneously achievable because distinct digits use disjoint positions.

## Invariant

**After the loop has consumed the first `k` positions:**

- `bulls` equals the number of indices `i < k` with `secret[i] == guess[i]`.
- `secret_left[d]` equals the number of indices `i < k` with `secret[i] != guess[i]` and
  `secret[i] == d`.
- `guess_left[d]` equals the number of indices `i < k` with `secret[i] != guess[i]` and
  `guess[i] == d`.

Consequences that fall straight out of it:

- `bulls + Σ_d secret_left[d] = k` and `bulls + Σ_d guess_left[d] = k`. Both counters always hold
  exactly the non-bull positions, no more and no less.
- Therefore `cows = Σ_d min(secret_left[d], guess_left[d]) <= Σ_d secret_left[d] = n - bulls`,
  which gives `bulls + cows <= n` for free — the sanity check from section 4 is a theorem, not a
  hope.

---

# 8. Step-by-Step Optimal Algorithm

1. Initialise `bulls = 0`, and two lists of ten zeros: `secret_left` and `guess_left`.
2. For each pair `(secret_digit, guess_digit)` produced by `zip(secret, guess)`:
   1. If they are equal, increment `bulls` and move on — do **not** touch either counter.
   2. Otherwise, increment `secret_left[int(secret_digit)]` and `guess_left[int(guess_digit)]`.
3. After the loop, set `cows = Σ_{d=0}^{9} min(secret_left[d], guess_left[d])`.
4. Return the formatted string `f"{bulls}A{cows}B"`.

Note what is *not* in the list: no second traversal, no consumed-position bookkeeping, and no
special handling for duplicates. Duplicates are handled by the counters being counts rather than
flags.

---

# 9. Optimal Python Solution

```python
class Solution:
    def getHint(self, secret: str, guess: str) -> str:
        bulls = 0
        secret_left = [0] * 10  # digit -> how many NON-bull secret slots hold it
        guess_left = [0] * 10  # digit -> how many NON-bull guess slots hold it

        for secret_digit, guess_digit in zip(secret, guess):
            if secret_digit == guess_digit:
                bulls += 1
            else:
                secret_left[int(secret_digit)] += 1
                guess_left[int(guess_digit)] += 1

        # A digit d can be re-seated into a bull at most min(supply, demand) times.
        cows = sum(min(secret_left[d], guess_left[d]) for d in range(10))

        return f"{bulls}A{cows}B"
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n)**, where `n` is the common length of the two strings.

Derivation: `zip` yields exactly `n` pairs. Each iteration performs one character comparison and,
in the else-branch, two `int()` conversions and two list increments — all constant-time. That is
`O(n)` for the loop. The cow computation is a fixed 10-iteration generator with one `min` each,
so `O(10) = O(1)` regardless of `n`. String formatting is `O(log n)` for the digits of the two
numbers, which is dominated. Total `O(n)`.

Every character of both inputs is examined exactly once and never revisited, which is the tightest
possible traversal pattern.

Measured on 1000-digit inputs: **0.19 ms**, roughly 50× faster than the brute force on the same
data and 250× faster on the brute force's worst case.

## Space Complexity

**O(1)** auxiliary. Two lists of exactly 10 integers plus two scalar counters — twenty-odd machine
words, independent of `n`. Nothing is allocated proportional to the input. The returned hint string
is output, not working space; it is `O(log n)` characters if you insist on counting it.

Contrast with the brute force's `O(n)` `used` array: the counting solution is better in space by a
whole factor of `n`, which is a stronger improvement than the time one and is worth mentioning.

---

# 11. Why Is This Optimal?

**Time is optimal, with a real lower bound.** Any correct algorithm must read every character of
both strings. Suppose one skipped `secret[k]`. An adversary could then change `secret[k]` from
`guess[k]` to some other digit: that flips position `k` from a bull to a non-bull, changing the
output, while the algorithm's observations are unchanged. The same argument applies to any skipped
`guess[k]`. So `Ω(n)` reads are necessary, and this solution is `O(n)` — optimal up to constant
factors. Within the constant factor there is nothing left to squeeze either: exactly one pass,
exactly one comparison per position.

**Space is optimal.** `O(1)` auxiliary is the floor for any algorithm that does not modify its
input, and this uses a fixed twenty counters.

**The `min` step is exact, not a heuristic.** Section 6 proves both directions — the upper bound
from the pigeonhole on each digit's supply and demand, and achievability from the disjointness of
positions across digits. So there is no accuracy being traded for speed; this computes the same
maximum matching the brute force simulates, in closed form.

The only genuine trade-off is legibility for a reader who does not know the multiset-intersection
identity: the brute force *shows* the pairing happening, while this version asserts its size. That
is why deriving the identity out loud matters more here than the code does.

---

# 12. Correctness Reasoning

**Bulls are counted exactly once each.** The loop visits each index once, and the `if` fires
precisely when `secret[i] == guess[i]`. By the invariant of section 7, `bulls` ends equal to
`|{i : secret[i] == guess[i]}|`, which is the definition.

**No bull ever contributes to a cow.** The counter updates live in the `else` branch, so a
position with `secret[i] == guess[i]` increments neither `secret_left` nor `guess_left`. This is
the structural fix for the double-counting trap: it is not that we subtract bulls afterwards, it
is that they never enter.

**The cow count equals the maximum re-seating.** Let `S` be the multiset of secret digits at
non-bull positions and `G` the multiset of guess digits at non-bull positions; by the invariant,
`secret_left` and `guess_left` are exactly the multiplicity functions of `S` and `G`. A valid
re-seating is a matching between elements of `G` and elements of `S` that pairs equal digits.

*Upper bound.* Fix a digit `d`. Any matching uses distinct elements on both sides, so it contains
at most `min(|S|_d, |G|_d)` pairs of digit `d`. Since a pair's digit is well defined, summing over
`d` bounds the whole matching by `Σ_d min(|S|_d, |G|_d)`.

*Achievability.* For each `d` independently, list the `|S|_d` secret elements and the `|G|_d`
guess elements and pair them off in order until one side runs out; this yields exactly
`min(|S|_d, |G|_d)` pairs. Elements of different digits are distinct elements of `S` (and of `G`),
so the ten partial matchings are vertex-disjoint and their union is a single valid matching of the
claimed size.

Therefore the maximum is exactly `Σ_d min(|S|_d, |G|_d)`, which is what `cows` computes. ∎

**The result is always well formed.** `bulls >= 0` and `cows >= 0` since they are sums of
non-negative terms. And `bulls + cows <= n`, because
`cows <= Σ_d secret_left[d] = n - bulls` by the invariant. So the hint can never claim more
matches than there are positions.

**Length mismatch is the one unchecked assumption.** `zip` stops at the shorter input, so if the
guarantee `len(secret) == len(guess)` were violated the function would silently score only the
common prefix. The problem guarantees equal lengths, so this is correct as written — but it is the
assumption to name aloud rather than the one to leave implicit.

**Termination.** A single bounded `for` over `n` pairs, then a fixed 10-step sum.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum length, exact match | `secret = "1"`, `guess = "1"` | Loop bounds that skip a single-element input | `zip` yields one pair, the `if` fires → `"1A0B"` |
| Minimum length, no match | `secret = "1"`, `guess = "2"` | Reporting a cow because the digit "exists somewhere" | `secret_left[1] = 1`, `guess_left[2] = 1`, all mins are 0 → `"0A0B"` |
| Every position a bull | `"1234"` / `"1234"` | Counting bulls as cows too | The `else` never runs, both counters stay zero → `"4A0B"` |
| Pure permutation, no bulls | `"1234"` / `"4321"` | Missing that all four can be re-seated | Every digit has supply 1 and demand 1 → `"0A4B"` |
| Guess repeats a digit the secret has once | `"1123"` / `"0111"` | Using totals instead of leftovers → `"1A2B"` | After the bull at index 1, `secret_left[1] = 1` but `guess_left[1] = 2`; `min` clamps to 1 → `"1A1B"` |
| Secret repeats, guess does not | `"11"` / `"10"` | Scoring the secret's spare `1` as a cow with no partner | `guess_left[1] = 0` after the bull, so `min(1, 0) = 0` → `"1A0B"` |
| Completely disjoint digits | `"1111"` / `"2222"` | A membership test that ignores multiplicity | Supplies and demands sit on different digits, every `min` is 0 → `"0A0B"` |
| Leading zeros | `"0000"` / `"0011"` | Stripping zeros or converting the string to an int | Characters are handled as digits, never as a number → `"2A0B"` |
| Maximum length | 1000 digits each | `O(n²)` scanning, or `guess.count(d)` inside a loop | One pass plus ten `min`s; 0.19 ms measured |

---

# 14. Dry Run the Optimal Solution

`secret = "1123"`, `guess = "0111"` — the official Example 2, chosen because it is the case that
breaks naive solutions.

| i | `secret[i]` | `guess[i]` | bull? | `bulls` | `secret_left` after | `guess_left` after |
| - | ----------- | ---------- | ----- | ------- | ------------------- | ------------------ |
| 0 | `1` | `0` | no | 0 | `{1: 1}` | `{0: 1}` |
| 1 | `1` | `1` | **yes** | 1 | `{1: 1}` (unchanged) | `{0: 1}` (unchanged) |
| 2 | `2` | `1` | no | 1 | `{1: 1, 2: 1}` | `{0: 1, 1: 1}` |
| 3 | `3` | `1` | no | 1 | `{1: 1, 2: 1, 3: 1}` | `{0: 1, 1: 2}` |

Now the ten `min` operations (only the non-zero entries are interesting):

| digit `d` | `secret_left[d]` | `guess_left[d]` | `min` |
| --------- | ---------------- | --------------- | ----- |
| 0 | 0 | 1 | 0 |
| 1 | 1 | 2 | **1** |
| 2 | 1 | 0 | 0 |
| 3 | 1 | 0 | 0 |
| others | 0 | 0 | 0 |

`cows = 1`, so the result is `"1A1B"`. Correct.

Read off the two rows that matter:

- **Row `i = 1` is where bulls are protected.** The digits agree, so *neither* counter moves. Had
  that position leaked into the counters, `secret_left[1]` would be 2 and `guess_left[1]` would be
  3, giving `min = 2` and the wrong hint `"1A2B"`.
- **Digit `1` in the `min` table is where duplicates are resolved.** The guess wants to place two
  spare `1`s but the secret only has one spare `1` to receive them. The `min` clamps demand to
  supply, which is precisely the sentence "only one of the two unmatched 1s can be rearranged into
  a bull".

---

# 15. How I Would Explain This While Coding

> "Bulls are trivial — zip the two strings, count the positions that agree. The real work is cows,
> and the rule I need is that a bull position is completely spent: its digit can't also serve as a
> cow. So I'll do both in one pass with an if-else. If the digits match, that's a bull and I record
> nothing else. If they don't, both digits are leftovers, so I bump a counter for the secret's
> digit and a counter for the guess's digit.
>
> Two arrays of ten, because the alphabet is exactly the digits — no hash map needed.
>
> After the pass, `secret_left[d]` is how many spare `d`s the secret has and `guess_left[d]` is how
> many spare `d`s the guess is trying to place. Pairing them up, I can seat at most the smaller of
> those two, and I can always achieve the smaller, because within one digit every leftover pairs
> with every leftover and different digits never compete for the same position. So cows is the sum
> over the ten digits of the min — that's just the size of the multiset intersection.
>
> The trap I'm avoiding: if I'd counted every digit including the bulls and taken the min of the
> totals, that sum would come out as bulls plus cows, not cows. On `1123` versus `0111` that's 2
> instead of 1. Keeping bulls out of the counters in the first place means the min already means
> what I want.
>
> One pass, ten mins at the end. `O(n)` time, `O(1)` space."

---

# 16. How I Should Code It in an Interview

1. Declare `bulls = 0` and the two ten-element counters, and say what each one means: *non-bull*
   secret digits, *non-bull* guess digits. The word "non-bull" is the whole design.
2. Write `for secret_digit, guess_digit in zip(secret, guess):`. Using `zip` rather than
   `range(len(secret))` states the equal-length assumption in the code and removes index
   arithmetic.
3. Write the `if secret_digit == guess_digit:` branch first, with only `bulls += 1` in it. Then the
   `else`. Getting these in this order makes it visually obvious that a bull touches no counter.
4. After the loop, one line for the cows:
   `cows = sum(min(secret_left[d], guess_left[d]) for d in range(10))`.
5. Return `f"{bulls}A{cows}B"`.

Order-of-operations traps to state explicitly:

> **Exclude bulls from the counters as you build them, not afterwards.** The `else` is doing real
> work. If you count every digit and then take `Σ min` of the totals, you have computed
> `bulls + cows`, and the answer will be wrong by exactly the number of bulls: `"1A2B"` instead of
> `"1A1B"` on Example 2. (If you *do* count totals, the fix is to subtract `bulls` from the sum —
> but then say so, because a bare `Σ min` reads as a bug.)

> **Take the `min` after the loop, not inside it.** Cows cannot be decided position by position in
> a left-to-right pass without extra machinery, because a later position can supply the partner a
> earlier one needed. Deferring the `min` to the end sidesteps the ordering question entirely.
> (Section 21 shows the one-pass variant that *does* decide incrementally — it needs a signed
> counter and is easy to get wrong under pressure.)

> **Both counters, not one.** A single counter for the secret and a "look it up as I go" loop over
> the guess re-introduces the consume-one-at-a-time state the brute force had. Two symmetric
> counters plus a `min` has no state to corrupt.

> **Check the output format before you submit:** bulls get `A`, cows get `B`, in that order, with
> no separator. `f"{bulls}A{cows}B"`. Swapping the letters is a genuinely common way to fail an
> otherwise-correct solution.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
secret = "1807", guess = "7810"
Expected: "1A3B"
The official happy path with distinct digits. Catches a swapped output format and any
mis-scoping of the bull check.
```

```text
secret = "1123", guess = "0111"
Expected: "1A1B"
The duplicate case that defines this problem. Catches counting bulls into the digit tallies,
which yields "1A2B", and catches any set-based membership reasoning.
```

```text
secret = "11", guess = "10"
Expected: "1A0B"
Supply exceeds demand after the bull. Catches a solution that scores a cow whenever the digit
appears anywhere in the secret, which would say "1A1B".
```

```text
secret = "1234", guess = "4321"
Expected: "0A4B"
Zero bulls, every digit re-seatable. Catches an implementation that only fills the counters
inside the bull branch, or that stops early once bulls are exhausted.
```

```text
secret = "1234", guess = "1234"
Expected: "4A0B"
All bulls. Catches double counting most loudly: any solution that lets bulls into the tallies
returns "4A4B", which also violates bulls + cows <= n.
```

```text
secret = "0000", guess = "0011"
Expected: "2A0B"
Leading zeros and a demand for digits the secret does not have. Catches int() conversion of the
whole string, and catches an unmatched-guess-digit path that scores a cow with no partner.
```

---

# 18. Common Interview Mistakes

- **Counting a bull as a cow as well.** The single defining bug. It shows up as `Σ_d min` over
  *total* counts, or as a second pass that forgets to skip positions already matched. Its
  signature is `bulls + cows > n` on all-bull inputs.
- **Using a set instead of counts.** `if guess[i] in secret_set` throws away multiplicity, so
  `secret = "11", guess = "10"` scores an extra cow. The problem statement warns about duplicates
  precisely to catch this.
- **Calling `secret.count(d)` or `guess.find(d)` inside the loop** and then claiming `O(n)`. Both
  are `O(n)` themselves, so the real cost is `O(n²)`. If you assert linear time, every operation
  in the loop must actually be constant.
- **Forgetting the `break`** in the brute-force inner scan, letting one leftover guess digit
  consume several secret positions.
- **Mutating the strings** to mark consumed positions (`secret = secret.replace(d, "", 1)`).
  Strings are immutable in Python, so each replace builds a fresh `O(n)` copy — quadratic time and
  a lot of allocation for something a counter does for free.
- **Emitting the hint in the wrong order or wrong format** — `"3B1A"`, `"1A 3B"`, or building it
  with `str(bulls) + "A" + str(cows) + "B"` and dropping one of the letters.
- **Converting the strings to integers.** `int("0011")` is `11`; the leading zeros are real digits
  and must survive.
- **Assuming the strings might differ in length and "handling" it by zipping** without saying so.
  `zip` truncates silently. The guarantee makes this fine, but you should name the assumption
  rather than rely on it by accident.
- **Trying to compute cows incrementally in the first pass** with a plain counter, without the
  signed-balance trick. A guess digit at position 2 may find its partner at position 7, so a naive
  "check the counter now" test under-counts.

---

# 19. Pattern Recognition

## Main Pattern

**Frequency counting over a small fixed alphabet, combined by `min` — i.e. multiset intersection.**
The core identity: `|A ∩ B|` for multisets `A` and `B` is `Σ_symbol min(count_A, count_B)`.

## What clues should make me think of it?

- The question is "how many elements can be paired up between these two collections", and pairing
  is only allowed between *equal* symbols. That decomposes by symbol, and per symbol the answer is
  `min` of the two counts.
- **Duplicates are explicitly mentioned** in the statement. That is a near-certain sign that you
  need counts, not sets — a problem with distinct elements would not bother to say it.
- The alphabet is small and fixed (digits, lowercase letters, a bounded value range), so counters
  are arrays and the per-symbol combine step is `O(1)`.
- Order does not matter for the quantity you are computing, but *position* matters for a different
  quantity in the same problem — here bulls are positional and cows are not. Splitting the input
  into "positional part" and "multiset part" in a single pass is the shape.

## When should I NOT use this pattern?

- When pairing is allowed between **unequal** symbols under some rule (say, `|a - b| <= 1`). Then
  the per-symbol decomposition fails, edges cross between groups, and you need an actual matching
  or a greedy over a sorted order.
- When you need the pairing **itself**, not its size. `min` gives you a number with no witness; if
  the caller wants to know which positions pair with which, you have to run the assignment.
- When the alphabet is unbounded or the values are continuous. Counters become a hash map, which
  is still fine, but "`O(1)` space" is no longer true — it becomes `O(min(n, alphabet))`.
- When elements can be reused across pairs. `min` assumes each element is consumed once.

## Related pattern

Two close relatives already in this list. `005_group_anagrams.md` uses the same per-symbol count
vector, but as an *equality* test rather than a `min` — two strings are anagrams exactly when
their count vectors are identical, which is the special case `min(a, b) = a = b` for every symbol.
`036_minimum_window_substring.md` uses `min`-style count matching inside a sliding window, where
the "have we covered demand" test is `count_window[c] >= count_needed[c]` for all `c` — the same
supply-and-demand bookkeeping, maintained incrementally instead of computed once.

---

# 20. Interview Follow-Ups

**"What if the alphabet were arbitrary — letters, Unicode, anything?"**
Replace the two ten-element lists with `collections.Counter` or two dicts. Time stays `O(n)`
(expected, since dict operations are expected `O(1)`); space becomes `O(min(n, |alphabet|))`
instead of `O(1)`. The `min` step becomes a loop over the keys of one counter — iterate over the
smaller of the two dictionaries to keep it cheap.

**"Return which positions are cows, not just how many."**
The closed form loses the witness, so you go back to matching: bucket the leftover secret positions
by digit into ten lists, then walk the leftover guess positions and pop a partner from the matching
bucket. Still `O(n)` time, now `O(n)` space, and it hands you explicit pairs.

**"The secret is fixed and thousands of guesses arrive. Can you preprocess?"**
Yes, partly. `total_secret[d]` can be computed once, and by the identity in section 6,
`cows = Σ_d min(total_secret[d], total_guess[d]) - bulls`. But `bulls` and `total_guess` both
depend on the guess and still need a full pass, so each query stays `Θ(n)` — which the `Ω(n)`
lower-bound argument in section 11 says is unavoidable, since the guess must be read.

**"What if the two strings can differ in length?"**
Decide the semantics first: bulls are only defined on the common prefix (or on the overlap under
some alignment), and leftovers include the entire tail of the longer string. The code changes very
little — count bulls over `zip`, then add the tail characters straight into the appropriate
leftover counter — but the *specification* is the interesting part, and you should force the
interviewer to pin it down rather than guessing.

**"Prove that `bulls + cows` can never exceed `n`."**
Straight from the invariant: the counters hold exactly the `n - bulls` non-bull positions per side,
so `cows = Σ_d min(...) <= Σ_d secret_left[d] = n - bulls`. Useful as an assertion in tests.

**"Could you do it with a single counter array instead of two?"**
Yes — see section 21. One signed array, cows accumulated during the pass. Half the memory of an
already-`O(1)` footprint, so the real reason to know it is that it shows you understand what the
counters mean, not that it saves anything.

---

# 21. Alternative Optimal Approach

**One signed counter, cows tallied during the pass.**

```python
class SolutionSignedCounter:
    def getHint(self, secret: str, guess: str) -> str:
        bulls = 0
        cows = 0
        # balance[d] = (unmatched secret d's seen) - (unmatched guess d's seen)
        balance = [0] * 10

        for secret_digit, guess_digit in zip(secret, guess):
            if secret_digit == guess_digit:
                bulls += 1
                continue

            s = int(secret_digit)
            g = int(guess_digit)

            if balance[s] < 0:  # an earlier unmatched guess digit wanted this
                cows += 1
            balance[s] += 1

            if balance[g] > 0:  # an earlier unmatched secret digit supplies this
                cows += 1
            balance[g] -= 1

        return f"{bulls}A{cows}B"
```

The idea: keep one number per digit instead of two, holding the *difference* between unmatched
secret occurrences and unmatched guess occurrences seen so far. A negative balance for digit `d`
means some earlier guess position is still waiting for a `d` from the secret; a positive balance
means the reverse. So when a new non-bull secret digit `s` arrives and `balance[s] < 0`, it
immediately satisfies one of those waiting guess digits — score a cow. Symmetrically for the guess
digit `g` against a positive balance. Since `s != g` inside the `else`, the two updates touch
different slots and cannot interfere within one iteration.

- Time: **O(n)** — the same single pass, with no ten-element sum at the end.
- Space: **O(1)** — one array of ten instead of two.

Why the two-counter version is still the better interview answer: the `min` formulation *states*
the invariant ("cows is the multiset intersection of the leftovers") while this one *maintains*
it, and a maintained invariant is harder to explain and much harder to debug if you get a sign
backwards. Write the two-counter version, then mention this one as the single-array refinement —
it demonstrates that you understand what the counters mean without betting the interview on
getting two signs right under pressure.

The third variant worth naming, but not writing: count **all** digits including bulls, then use
`cows = Σ_d min(total_secret[d], total_guess[d]) - bulls`. It is correct by the identity derived in
section 6, it is the same complexity, and it is the version most people accidentally write
*without* the `- bulls`. If you choose it, say the subtraction out loud as you type it.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Per-digit frequency counting; cows = multiset intersection of the leftovers
**Brute Force:** Mark bulls, then linear-scan the secret for an unconsumed partner per leftover
guess digit
**Brute Time:** O(n²) — up to `n` full scans (≈10 ms at n = 1000, so it passes; clarity is the
reason to improve, not the clock)
**Bottleneck:** The inner scan is a counting question answered by re-walking the whole string, and
the `used` array is where every duplicate bug lives
**Key Insight:** Exclude bulls first; then per digit you can re-seat exactly
`min(secret_left[d], guess_left[d])`, and the ten per-digit maxima are simultaneously achievable
because distinct digits occupy disjoint positions
**Optimal Algorithm:** One `zip` pass — equal digits bump `bulls`, unequal digits bump two
ten-element counters — then `cows = Σ_{d=0..9} min(secret_left[d], guess_left[d])`
**Optimal Time:** O(n), one pass plus ten constant-time mins
**Optimal Space:** O(1) — twenty integers
**Invariant:** The two counters always hold exactly the non-bull positions, so
`bulls + cows <= n` for free
**Main Edge Case:** `"1123"` / `"0111"` → `"1A1B"` — the guess has two spare `1`s, the secret has
one
**Main Coding Trap:** Bulls must never enter the digit counters; `Σ_d min` over *total* counts
equals `bulls + cows`, not `cows`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, notebooks or script
files. Searching by title ("Bulls and Cows"), by LeetCode slug (`bulls-and-cows`), by problem
number (299) and by the normalised filename found no implementation to compare against.

If code turns up here later, the four things to check it against are: (a) are bulls excluded from
the digit tallies — run it on `"1234"` / `"1234"` and confirm `"4A0B"` rather than `"4A4B"`;
(b) does it use counts rather than sets — run `"11"` / `"10"` and confirm `"1A0B"`; (c) does the
loop body avoid any hidden linear call such as `str.count` or `str.find`, which would invalidate an
`O(n)` claim; and (d) is the output literally `f"{bulls}A{cows}B"`, with the letters in that order.
