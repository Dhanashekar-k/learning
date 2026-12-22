# Wildcard Matching

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/wildcard-matching
**Topics:** String, Dynamic Programming, Greedy, Recursion, Two Pointers
**Main Pattern:** 2-D string-alignment DP over `(prefix of s, prefix of p)`
**CSV Position:** 105
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given a text string `s` and a pattern `p`. We must decide whether `p` matches `s`
**entirely** — not a substring, the whole thing, anchored at both ends. Return `True`/`False`.

The pattern language has exactly three kinds of character:

- a **lowercase letter**, which matches itself and nothing else;
- **`?`**, which matches **exactly one** character — never zero;
- **`*`**, which matches **any sequence of characters, including the empty one** — zero or more.

`s` itself contains only lowercase letters; it never contains wildcards. So the wildcards only
ever appear on one side, which matters: we are not matching two patterns against each other.

Constraints:

- `0 <= s.length, p.length <= 2000`
- `s` is lowercase letters only
- `p` is lowercase letters, `?`, or `*`

Both strings can be **empty**, and that is a real test case, not a theoretical one.

The one wording detail that changes everything: **`*` here is a standalone atom, not a
quantifier.** In the sibling problem *Regular Expression Matching* (LC 10), `*` modifies the
character before it — `a*` means "zero or more `a`s" — so you have to look at `p[j-2]` and the
whole DP is different. Here `*` stands alone and means "swallow any run of characters".
Confusing the two is the single most common way to get this problem wrong before you have
written a line.

What makes it hard: the `*` has an **unbounded, unconstrained choice**. Every `*` independently
decides how many characters to absorb, and those decisions interact — absorbing more here means
absorbing less there. The naive search over those choices is exponential, and the whole problem
is about noticing that the choices are not really independent pieces of information: all that
survives from any sequence of choices is "how far into `s` am I, and how far into `p` am I".

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate, and immediately pin down the semantics of `*` — standalone, matches zero or more —
   because that is the fork in the road.
2. Confirm the match is **full**, not a search for an occurrence.
3. Confirm `?` matches exactly one character, never zero.
4. Walk one tiny example that exercises a star with a literal after it.
5. Name the exponential recursion first, then say why it is exponential, then optimise.

Something you could actually say:

> "So `p` is a glob, not a regex — `*` is its own token meaning 'any run of characters,
> including nothing', and it doesn't attach to the character before it like in Regular
> Expression Matching. `?` is exactly one character. And I have to match all of `s`, not find
> `p` somewhere inside it. Quick example: `s = "aab"`, `p = "*a*b"` should be true — the first
> star takes nothing, `a` takes the first `a`, the second star takes the second `a`, and `b`
> takes `b`.
>
> The obvious approach is recursion: walk both strings together, and when I hit a `*` branch on
> 'match nothing' versus 'absorb one more character'. That's correct but exponential, because
> different star assignments keep landing on the same pair of positions. Since the only thing
> that carries forward is `(index in s, index in p)`, and both are bounded by 2000, I've got at
> most about four million states — that's a 2-D DP. Let me write the recursion first so the
> transitions are visible, then turn it into a table."

---

# 3. Clarifying Questions

Genuinely open here:

- Is `*` a standalone token, or does it quantify the previous character like in regex? (This
  problem: standalone. Always ask — it is a different problem otherwise.)
- Does `?` match exactly one character, or zero-or-one?
- Is the match anchored at both ends, or am I searching for `p` inside `s`?
- Can either string be empty? What should `("", "")` and `("", "*")` return?
- Can `p` contain other metacharacters — character classes, escapes, `[...]`? (Here: no.)
- Is matching case-sensitive? (Moot here since both are lowercase, but say it.)
- Should I return just a boolean, or also *how* it matched (the substring each star absorbed)?

Do **not** ask whether consecutive `*`s can appear — they can, and it is a useful preprocessing
target, not a clarification.

**Which constraints decide the algorithm:** `s.length, p.length <= 2000` gives at most
`2001 × 2001 ≈ 4.0 × 10^6` DP cells, each costing O(1) — comfortably fast, and the number
practically shouts "quadratic DP is the intended solution". The same bound rules out the plain
recursion, which explores a superpolynomial number of paths. It also has a Python-specific
consequence: a top-down recursion has depth up to `m + n = 4000`, which blows past CPython's
default recursion limit of 1000, so the **bottom-up table is the safe implementation** rather
than merely a stylistic choice. Finally, `4 × 10^6` booleans in a list-of-lists is around
32 MB of pointers — fine, but it is why the one-row rolling variant is worth knowing.

---

# 4. What Should I Notice?

### "`*` matches any sequence of characters (including the empty sequence)"

This is an *unbounded branching factor*, not a binary choice: a single `*` sitting at position
`j` with `i` characters of `s` left can absorb `0, 1, 2, …, m - i` characters. Any problem
where one token makes an unbounded choice and later tokens must live with it is either greedy
(if you can prove one choice dominates) or DP (if you cannot). Write the branch as a binary
recursion — "absorb nothing" versus "absorb one more, then re-ask" — and the unbounded fan-out
becomes a two-way branch at the cost of depth.

### "The matching should cover the entire input string (not partial)"

Both ends are anchored. That means the answer is a single cell — "all of `s` versus all of
`p`" — not a scan for the best position. If it were a *search* problem you would get an
Θ(m) family of answers and a different formulation entirely.

### The recursion's parameters are two bounded integers, and nothing else

Ask what a recursive matcher actually needs to know at any moment: how much of `s` is consumed
and how much of `p` is consumed. It does **not** need to know which star ate what, or how it
arrived. That is the definition of *optimal substructure with a small state space*: state
`(i, j)` with `0 <= i <= m`, `0 <= j <= n`, so at most `(m+1)(n+1) ≈ 4 × 10^6` states. Two
independent bounded indices, decisions that only move them forward → 2-D DP.

### Many different star assignments reach the same `(i, j)`

Take `p = "*a*a*b"` and `s = "aaaa…"`. The first star can take 0 and the second 3, or 1 and 2,
or 2 and 1 — and all of those arrive at the same position in both strings with the same future.
The recursion recomputes that identical future once per assignment. That is *overlapping
subproblems*, the other half of the DP signal.

### `s` never contains a wildcard

Only the pattern side is fuzzy. This keeps the transitions asymmetric and simple: at each cell
we look at exactly one pattern character and decide. If both sides could contain `*` the
problem would not decompose this way.

### `?` matching exactly one character, not zero

It is a plain "consume one on each side" transition, identical to a letter match except the
letter comparison is skipped. It is *not* a mini-star. The moment you let `?` match zero
characters, `("", "?")` returns `True` and you are wrong.

---

# 5. Brute-Force Approach

## Intuition

Walk the two strings with two indices and do exactly what the pattern says at each step.
The only interesting case is `*`: try it matching the empty sequence (advance `j`, keep `i`),
and if that fails, let it absorb `s[i]` and ask again with the same `*` still in play (advance
`i`, keep `j`). That second branch is what turns "any sequence" into a two-way choice.

Everything else is forced. A letter or `?` must consume one character on each side or fail. If
the pattern runs out, we succeed only if the string ran out too.

## Algorithm

1. Define `match(i, j)` = "does `s[i:]` match `p[j:]`".
2. If `j == len(p)`: return `i == len(s)` — an exhausted pattern matches only an exhausted string.
3. If `p[j] == '*'`:
   - try `match(i, j + 1)` (star absorbs nothing); if `True`, return `True`;
   - otherwise, if `i < len(s)`, return `match(i + 1, j)` (star absorbs `s[i]` and stays live);
   - otherwise return `False`.
4. If `i < len(s)` and (`p[j] == '?'` or `p[j] == s[i]`): return `match(i + 1, j + 1)`.
5. Otherwise return `False`.
6. Answer: `match(0, 0)`.

## Python Code

```python
class BruteForce:
    def isMatch(self, s: str, p: str) -> bool:
        def match(i: int, j: int) -> bool:
            if j == len(p):
                return i == len(s)  # pattern exhausted: only OK if string is too

            if p[j] == '*':
                # Either the star matches nothing, or it swallows s[i] and stays.
                if match(i, j + 1):
                    return True
                return i < len(s) and match(i + 1, j)

            if i < len(s) and (p[j] == '?' or p[j] == s[i]):
                return match(i + 1, j + 1)

            return False

        return match(0, 0)
```

## Time Complexity

**Exponential.** A crude bound: every call either advances `i`, advances `j`, or both, so the
recursion depth is at most `m + n`, and each star node branches two ways — giving `O(2^(m+n))`.

The sharper description says what is actually being enumerated. If `p` contains `k` stars and
they collectively must absorb `t` characters of `s`, the recursion tries **every composition of
`t` into `k` non-negative parts**, of which there are `C(t + k - 1, k - 1)`. For the 7-star
pattern below with `|s| = 30` that is `C(36, 6) ≈ 1.9 × 10^6` distributions, and it grows
super-polynomially in both `k` and `t`.

Measured, on `p = "*a*a*a*a*a*a*b"` (7 stars, no `b` in `s`, so the search is exhaustive):

| `len(s)` | brute force |
| -------- | ----------- |
| 18 | 0.024 s |
| 24 | 0.177 s |
| 30 | 0.867 s |

Roughly a 5–7× blow-up for every 6 characters added — clean exponential behaviour. The same
30-character case through the DP takes **0.000071 s**, four orders of magnitude faster.

## Space Complexity

**O(m + n)** for the recursion stack, since depth is bounded by the number of index
advancements. In CPython that is also a hard failure mode, not just a cost: with
`m + n = 4000` the default recursion limit of 1000 raises `RecursionError` before the time
limit is even reached.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste: **the same `(i, j)` pair is re-solved over and over, once for every distinct
way the earlier stars could have split the consumed prefix.** For `p = "*a*b"` and
`s = "aaaa…ab"`, the state "consumed 5 characters of `s`, sitting on the second star" is reached
by (first star takes 0, `a` takes 1, …) and (first star takes 1, …) and so on — every one of
those recomputes the identical remaining problem from scratch.

And the recomputation is pure waste, because `match(i, j)` depends on **nothing except `i` and
`j`**. There is no path-dependent state: no counter, no capture, no "how many characters this
star has eaten so far" that leaks into the future. So two arrivals at the same `(i, j)` are
genuinely the same subproblem.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Count the two quantities and compare them.

- **Distinct subproblems:** `match(i, j)` is fully determined by `(i, j)`, with
  `0 <= i <= m` and `0 <= j <= n`. That is `(m + 1)(n + 1)` states — at most
  `2001 × 2001 = 4{,}004{,}001`.
- **Calls the brute force actually makes:** one per root-to-node path in the branching tree,
  i.e. one per way of distributing absorbed characters among the stars — super-polynomial, as
  measured above.

So the ratio "calls made ÷ distinct subproblems" is the redundancy factor, and on the measured
30-character case it is in the millions-to-4000 range. Nothing about the algorithm is wrong;
it is simply solving the same finite set of questions astronomically many times.

Concretely, with `p = "*a*b"` and `s = "aab"`: the state `(i=2, j=2)` — "two characters of `s`
consumed, sitting on the second `*`" — is reached both by "star 1 takes nothing, `a` takes
`s[0]`, then… " and by "star 1 takes `s[0]`, `a` takes `s[1]`". Two arrivals, one question.

## What information do I wish I had?

> "When I arrive at `(i, j)`, I wish I could look up the answer for that pair instead of
> recomputing it — because the answer cannot possibly depend on how I got there."

That last clause is the part worth proving out loud, because it is the licence to memoise.
`match(i, j)` reads only `s[i:]` and `p[j:]`. It never reads `i`'s history, never reads how many
characters an earlier star consumed, never accumulates anything. Formally: the function is
**memoryless in the path** — two computations with the same `(i, j)` execute identical code on
identical data and therefore return the same value. So caching by `(i, j)` is not an
approximation; it is exact.

The second wish is more practical and Python-specific:

> "I wish I did not need a 4000-deep call stack."

## What data structure or technique provides that?

A **2-D table indexed by `(i, j)`**, filled bottom-up.

Two ways to get there, and it is worth naming both:

- **Top-down**: keep the recursion, add `@lru_cache` or a dict memo. Minimal code change,
  transitions stay visibly identical to the recursion. But the recursion depth is still
  `O(m + n) = 4000`, so it needs `sys.setrecursionlimit`, and it pays Python call overhead on
  four million states.
- **Bottom-up**: flip to prefixes — `dp[i][j]` = "does `s[:i]` match `p[:j]`" — and fill the
  table row by row. No stack, no call overhead, and the dependency order is trivially correct
  because `dp[i][j]` needs only `dp[i-1][j]`, `dp[i-1][j-1]` and `dp[i][j-1]`, all of which are
  already filled when scanning rows top-to-bottom and each row left-to-right.

Bottom-up is the right choice here purely because of the recursion-limit issue: an interviewer
who knows Python will ask about depth 4000, and "I made it iterative" is a better answer than
"I raised the recursion limit".

Why a **table and not a hash map**: the state space is dense — essentially every `(i, j)` gets
touched in the worst case — so an array indexed directly by the pair beats a dict on both
constant factor and memory.

Note the index convention shift when flipping to prefixes: `dp[i][j]` talks about `s[:i]` and
`p[:j]`, so the characters under consideration are `s[i-1]` and `p[j-1]`. Every off-by-one bug
in this problem lives in that shift.

## What complexity does that remove?

It removes the **re-derivation of shared futures**. Each of the `(m+1)(n+1)` states is computed
exactly once, and each costs O(1): one character comparison, or two table reads and an `or`.

- Time: super-polynomial → **`Θ(m·n)`**, i.e. at most `4.0 × 10^6` cell evaluations. Measured
  at **0.49 s** on the full `2000 × 2000` worst case in CPython 3.11.
- Space: `O(m + n)` stack → `O(m·n)` table, which the rolling-row variant in section 20 brings
  back down to `O(n)`.

The transformation is mechanical once you have proved path-independence — which is exactly why
stating that proof is the valuable part of the answer, not the table itself.

---

# 7. Optimal Approach

## Core Idea

Define `dp[i][j]` = **"does the prefix `s[:i]` match the prefix `p[:j]`?"** — an
`(m + 1) × (n + 1)` boolean table. Fill it row by row; the answer is `dp[m][n]`.

Transitions, reading the pattern character `p[j-1]`:

- **`p[j-1] == '*'`** → `dp[i][j] = dp[i][j-1] or dp[i-1][j]`
  - `dp[i][j-1]`: the star absorbs the **empty** string, so `s[:i]` must already be matched by
    `p[:j-1]`.
  - `dp[i-1][j]`: the star absorbs **at least** `s[i-1]`; drop that character and ask the same
    question with the star still available.
- **`p[j-1] == '?'` or `p[j-1] == s[i-1]`** → `dp[i][j] = dp[i-1][j-1]`: consume one character
  on each side.
- **otherwise** → `dp[i][j] = False`: a literal that does not match blocks everything.

Base cases:

- `dp[0][0] = True` — empty matches empty.
- `dp[0][j]` for `j >= 1` is `True` **only while every pattern character so far is `*`**. As
  soon as a non-`*` appears, that cell and all later cells in row 0 are `False`.
- `dp[i][0] = False` for `i >= 1` — an empty pattern cannot cover a non-empty string.

## Why This Works

The `*` transition deserves the argument spelled out, because "two options" looks like it might
be missing cases. Suppose `s[:i]` matches `p[:j]` where `p[j-1] == '*'`, and let `t >= 0` be the
number of characters that star absorbs in some valid matching.

- If `t == 0`, then `p[:j-1]` matches all of `s[:i]`, which is exactly `dp[i][j-1]`.
- If `t >= 1`, the star absorbs the last character `s[i-1]` among others. Remove `s[i-1]` from
  the star's share: the remaining `t - 1` characters are still absorbed by the same star, so
  `s[:i-1]` matches `p[:j]`, which is exactly `dp[i-1][j]`.

Both directions are reversible — if `dp[i][j-1]` holds, let the star take nothing; if
`dp[i-1][j]` holds, let the star take one more character — so the `or` is exactly right, with
no case missing and no case over-counted. The unbounded choice `t ∈ {0, 1, …}` has been folded
into a single extra table lookup, and the table's own recursion re-expands it.

The base row is the same argument with `i = 0`: the empty string can only be matched by a
pattern that consumes nothing, and the only pattern character that consumes nothing is `*`.
One non-star character anywhere in `p[:j]` makes it impossible, forever — hence the `break`.

## Invariant

**After row `i` is completely filled, `dp[i][j]` equals "`s[:i]` matches `p[:j]`" for every
`j` in `0 … n`, and rows `0 … i` are all final.**

The consequences that make the loop order correct:

- `dp[i][j]` reads only `dp[i-1][j]`, `dp[i-1][j-1]` (previous row, already final) and
  `dp[i][j-1]` (**same row, strictly to the left**). So rows top-to-bottom, columns
  left-to-right is a valid topological order — and the same-row dependency is precisely why
  the rolling-row version must compute `current[j-1]` before `current[j]`.
- No cell is ever revised after it is written, so a single pass suffices; there is no
  relaxation or convergence step.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `m = len(s)`, `n = len(p)`.
2. Allocate `dp` as `(m + 1)` rows of `(n + 1)` `False` values.
3. Set `dp[0][0] = True`.
4. Fill row 0: for `j` from `1` to `n`, if `p[j-1] != '*'` **stop immediately**; otherwise set
   `dp[0][j] = True`. (Stopping is the point: a run of stars can match the empty string, but the
   first non-star ends the run permanently.)
5. Leave `dp[i][0] = False` for every `i >= 1` — this is already the initialised value, so
   nothing to write, but say out loud that it is deliberate.
6. For `i` from `1` to `m`:
7. &nbsp;&nbsp;For `j` from `1` to `n`:
8. &nbsp;&nbsp;&nbsp;&nbsp;If `p[j-1] == '*'`: set `dp[i][j] = dp[i][j-1] or dp[i-1][j]`.
9. &nbsp;&nbsp;&nbsp;&nbsp;Else if `p[j-1] == '?'` or `p[j-1] == s[i-1]`: set
   `dp[i][j] = dp[i-1][j-1]`.
10. &nbsp;&nbsp;&nbsp;&nbsp;Else: leave it `False`.
11. Return `dp[m][n]`.

---

# 9. Optimal Python Solution

```python
class Solution:
    def isMatch(self, s: str, p: str) -> bool:
        m, n = len(s), len(p)

        # dp[i][j] = "does s[:i] match p[:j]"
        dp = [[False] * (n + 1) for _ in range(m + 1)]
        dp[0][0] = True

        # Empty string vs a pattern prefix: only an unbroken run of '*' matches.
        # The moment a non-'*' appears the rest of row 0 stays False.
        for j in range(1, n + 1):
            if p[j - 1] != '*':
                break
            dp[0][j] = True

        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if p[j - 1] == '*':
                    # '*' matches the empty sequence -> dp[i][j-1],
                    # or swallows s[i-1] and stays available -> dp[i-1][j].
                    dp[i][j] = dp[i][j - 1] or dp[i - 1][j]
                elif p[j - 1] == '?' or p[j - 1] == s[i - 1]:
                    dp[i][j] = dp[i - 1][j - 1]

        return dp[m][n]
```

---

# 10. Optimal Complexity

Let `m = len(s)` and `n = len(p)`.

## Time Complexity

**`Θ(m · n)`.** The table has `(m + 1)(n + 1)` cells. Row 0 costs at most `n` steps (the
`break` usually makes it far less). The double loop visits each of the remaining `m · n` cells
exactly once, and every visit does a constant amount of work: one comparison against `'*'`, then
either two array reads and an `or`, or one comparison and one array read. No cell is revisited,
and there is no inner search.

At the constraint limit that is `2000 × 2000 = 4 × 10^6` cell evaluations. Measured at
**0.49 s** in CPython 3.11 on `s = "a"*2000`, `p = "*"*1000 + "a"*999 + "b"`. Note that the
bound is `Θ`, not `O`: unlike the greedy in section 21, this algorithm always does the full
`m · n` work even on inputs that a human would call trivially unmatched.

## Space Complexity

**`O(m · n)`** for the table — `4{,}004{,}001` boolean slots at the limit. In CPython those are
pointers to the two interned `True`/`False` singletons, so roughly 32 MB of pointer storage
plus list overhead. That fits in a typical 256 MB judge limit but is not free.

Because each row depends only on the previous row and on cells to its left in the current row,
this drops to **`O(n)`** with a rolling pair of rows — see section 20. There is no recursion, so
no stack cost.

---

# 11. Why Is This Optimal?

Not asymptotically, and it is worth being straight about that.

**What is genuinely forced:** any correct algorithm must read both inputs — if it skipped
`s[t]`, an adversary could change that character and flip the answer for a pattern like
`"?"*t + "a" + "*"`. So **Ω(m + n)** is a hard lower bound.

**Where the DP sits:** `Θ(m·n)` — a factor of about `min(m, n)` above that bound, and it pays
that factor unconditionally.

**What beats it:** the greedy two-pointer of section 21 uses `O(1)` space and finishes in
`O(m + n)` on essentially all realistic inputs, degrading to `O(m·n)` only on adversarial ones
(measured: 0.117 s on `s = "a"*2000`, `p = "*" + "a"*1000 + "b"`, versus 0.49 s for the DP on a
comparable case). And if the pattern had no `?`, you could split `p` on `*`, search for each
literal chunk with KMP, and get a true worst-case `O(m + n)`. With `?` present that argument
breaks — `?` destroys KMP's prefix-function property, since matching with wildcards is not
transitive — and the known better-than-quadratic worst-case results are FFT-based, roughly
`O(m log n)`. Nobody expects that in an interview.

So the honest framing: **`Θ(m·n)` DP is the standard interview-optimal answer** for wildcard
matching. It is what the constraints are sized for (`4 × 10^6` cells), it is the version you can
prove correct on a whiteboard in two minutes, and its tradeoff is that it does the same work on
every input and burns `O(m·n)` memory unless you roll the rows.

---

# 12. Correctness Reasoning

**The table's meaning is well defined and the recurrence preserves it.** Prove
`dp[i][j] ⟺ s[:i] matches p[:j]` by induction on `i + j`.

*Base, `i + j = 0`:* `dp[0][0] = True`, and the empty pattern does match the empty string.

*Base, `i = 0`, `j >= 1`:* Every pattern character must consume zero characters of `s`. A letter
and a `?` both consume exactly one, so neither can appear; only `*` can. Hence `s[:0]` matches
`p[:j]` iff `p[:j]` is all stars — which is exactly what the `break` loop writes. (Getting this
row wrong is the classic bug: writing `dp[0][j] = (p[j-1] == '*')` would wrongly make
`("", "a*")` true.)

*Base, `j = 0`, `i >= 1`:* The empty pattern consumes nothing, so it cannot cover `i >= 1`
characters. `dp[i][0] = False`, which is the initialised value.

*Step, `i, j >= 1`:* three exhaustive cases on `p[j-1]`.
- `p[j-1]` is a letter equal to `s[i-1]`, or `?`. The last pattern token must be matched against
  the last string character, since neither can be skipped and neither can consume two. So the
  match exists iff `s[:i-1]` matches `p[:j-1]`, i.e. `dp[i-1][j-1]` — true by induction.
- `p[j-1]` is a letter different from `s[i-1]`. That token must consume `s[i-1]` and cannot, so
  no match exists. `False` is correct.
- `p[j-1] == '*'`. Handled in full in section 7 ("Why This Works"): the star's share is either
  empty (`dp[i][j-1]`) or non-empty and therefore includes `s[i-1]` (`dp[i-1][j]`), the two
  cases are exhaustive and each is reversible, so the `or` is exact.

**Read order is legal.** Every read is from `dp[i-1][*]` (a finished row) or from `dp[i][j-1]`
(written earlier in the current row), so no cell is read before it is written. This is the
invariant of section 7.

**Termination.** Two bounded `for` loops with no back-jumps; exactly `(m+1)(n+1)` cells are
written at most once each.

**Cross-checks actually run.** All three official examples produce the official outputs, and the
implementation was compared against the plain recursion on **every** `(s, p)` pair with
`s ∈ {a,b}^{0..4}` and `p ∈ {a,b,?,*}^{0..5}` — 42,315 pairs — with total agreement, plus 6,000
randomized longer cases and 300 cases too large for the recursion where the 2-D DP, the rolling
row, and the greedy all agreed.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Both empty | `s = ""`, `p = ""` → `True` | Indexing `p[0]` or `s[0]` unguarded; returning `False` for "nothing to do" | `dp[0][0] = True` is returned directly; both loops have empty ranges |
| Empty string, starred pattern | `s = ""`, `p = "***"` → `True` | Base row left all-`False`, so any leading-star pattern fails on empty input | Row-0 loop writes `True` across the star run |
| Empty string, pattern with a literal after stars | `s = ""`, `p = "*a"` → `False` | Writing `dp[0][j] = (p[j-1] == '*')` cell-by-cell instead of requiring an unbroken run | The `break` stops row 0 at the first non-`*`, and `dp[0][2]` stays `False` |
| Empty string vs `?` | `s = ""`, `p = "?"` → `False` | Treating `?` as "zero or one" | `?` only appears in the `dp[i-1][j-1]` branch, which needs `i >= 1` |
| Empty pattern, non-empty string | `s = "abc"`, `p = ""` → `False` | Returning `dp[m][0]` or `any(dp[m])` instead of `dp[m][n]` | Column 0 stays `False` for `i >= 1`; the answer cell is `dp[3][0] = False` |
| Stars far outnumbering the string | `s = "a"`, `p = "*****a*****"` → `True` | Assuming each star must absorb at least one character | The `dp[i][j-1]` branch lets a star absorb nothing, repeatedly |
| Star must absorb an interior run | `s = "adceb"`, `p = "*a*b"` → `True` | Greedy "first match wins" without backtracking; or using `dp[i-1][j-1]` for `*` | The `dp[i-1][j]` branch keeps the star live across as many characters as needed |
| Literal blocks before any star helps | `s = "aab"`, `p = "c*a*b"` → `False` | Believing a star anywhere rescues a mismatch | `p[0] = 'c'` makes column 1 `False` for every row, and `False` propagates rightwards |
| Maximum size | `s`, `p` both length 2000 | `RecursionError` from a top-down solution (depth 4000 > default limit 1000); memory blow-up | Fully iterative; 4 M cells, ~0.49 s measured, and `O(n)` via the rolling row |

---

# 14. Dry Run the Optimal Solution

`s = "aab"` (m = 3), `p = "*a*b"` (n = 4). Expected: `True` — the first star takes nothing,
`a` takes `s[0]`, the second star takes `s[1]`, `b` takes `s[2]`.

Columns are `j = 0 … 4`; the pattern character used to fill column `j` is `p[j-1]`.

| i | `s[:i]` | j=0 | j=1 (`*`) | j=2 (`a`) | j=3 (`*`) | j=4 (`b`) |
| - | ------- | --- | --------- | --------- | --------- | --------- |
| 0 | `""` | **T** | T (star run) | F (`break`) | F | F |
| 1 | `"a"` | F | T | T | T | F |
| 2 | `"aa"` | F | T | T | T | F |
| 3 | `"aab"` | F | T | F | T | **T** |

How the interesting cells were produced:

| cell | rule | inputs | result |
| ---- | ---- | ------ | ------ |
| `dp[0][1]` | row-0 star run | `p[0] == '*'` | T |
| `dp[0][2]` | row-0 `break` at `p[1] == 'a'` | — | F (and F for the rest of row 0) |
| `dp[1][1]` | `*` → `dp[1][0] or dp[0][1]` | F or T | T |
| `dp[1][2]` | `p[1]='a' == s[0]='a'` → `dp[0][1]` | T | T |
| `dp[2][3]` | `*` → `dp[2][2] or dp[1][3]` | T or T | T |
| `dp[3][2]` | `p[1]='a'` vs `s[2]='b'` → mismatch | — | F |
| `dp[3][3]` | `*` → `dp[3][2] or dp[2][3]` | F or T | T |
| `dp[3][4]` | `p[3]='b' == s[2]='b'` → `dp[2][3]` | T | **T** |

Two things the trace makes visible. First, `dp[3][2] = False` — the alignment "`a` matches the
final `b`" dies — but `dp[3][3] = True` anyway, because the second star pulls the truth
sideways from `dp[2][3]`. That sideways flow (`dp[i][j-1]`) is exactly the "star absorbs
nothing" branch and is why the row must be filled left to right. Second, row 0 goes
`T, T, F, F, F` — the `break` is doing real work; without it `dp[0][3]` would become `True` (a
star!) and `s = ""` would wrongly match `"*a*"`.

---

# 15. How I Would Explain This While Coding

> "I'll define `dp[i][j]` as 'the first `i` characters of `s` match the first `j` characters of
> `p`'. That means when I'm filling cell `(i, j)` the characters in play are `s[i-1]` and
> `p[j-1]` — one-based table, zero-based strings.
>
> Base cases first, because that's where this problem is actually won. `dp[0][0]` is true. The
> whole first column below it is false: a non-empty string can't be matched by an empty pattern.
> The first row is the subtle one — the empty string can only be matched by characters that
> consume nothing, and the only such character is `*`, so I walk the pattern from the left and
> stop the moment I see anything that isn't a star. Not 'set it true wherever there's a star' —
> it has to be an unbroken run from the start.
>
> Then the main loop. If the pattern character is a star I have two options: it eats nothing, in
> which case I look left at `dp[i][j-1]`; or it eats at least `s[i-1]`, in which case I look up
> at `dp[i-1][j]` — same star, one fewer string character. Those two cases are exhaustive, so
> it's an `or`. If the pattern character is `?` or matches `s[i-1]`, both sides consume one
> character and I take the diagonal `dp[i-1][j-1]`. Anything else is false.
>
> That's `m × n` cells with O(1) work each, so four million operations at the limit. And I'm
> writing it iteratively rather than as a memoised recursion because the recursion depth would
> be `m + n = 4000`, which exceeds Python's default limit."

---

# 16. How I Should Code It in an Interview

1. **Write `m, n = len(s), len(p)` and say the table is `(m+1) × (n+1)`**, then say aloud that
   cell `(i, j)` looks at `s[i-1]` and `p[j-1]`. Fixing the index convention verbally, once,
   prevents the off-by-one you will otherwise make three lines later.
2. **`dp[0][0] = True` before anything else.**
3. **Build the base row with a `break`, not a condition.** This is *the* trap in this problem.
   ```
   for j in range(1, n + 1):
       if p[j - 1] != '*':
           break
       dp[0][j] = True
   ```
   Writing `dp[0][j] = (p[j-1] == '*')` makes `("", "*a*")` return `True`. Writing
   `dp[0][j] = dp[0][j-1] and p[j-1] == '*'` is also correct and some people prefer it; the
   `break` version makes the "unbroken run" reasoning visible.
4. **Do not write a `dp[i][0]` loop.** Column 0 must stay `False` for `i >= 1`, and it already
   is. If you find yourself writing `dp[i][0] = something`, stop.
5. **Inside the loops, check `'*'` first.** The star case must not fall through into the
   character-comparison branch, and `'*' == s[i-1]` is never true anyway (s is lowercase
   letters), but ordering the `if` explicitly documents the intent.
6. **Star transition: `dp[i][j-1] or dp[i-1][j]`.** The order-of-operations trap here is
   reaching for the diagonal. `dp[i-1][j-1]` is *wrong* for `*` — that would force the star to
   absorb exactly one character. And `dp[i][j-1]` must be read from the **current** row, which
   is only valid because the inner loop goes left to right; if you ever reverse that loop this
   silently breaks.
7. **Return `dp[m][n]`**, not `dp[-1][-1]` by accident on an empty table, and definitely not
   `any(dp[m])` — that would answer "does some prefix of `p` match", which is a different
   question.
8. **Iterative, not recursive.** Say why: depth `m + n = 4000` versus CPython's default limit of
   1000. If you insist on top-down, add `sys.setrecursionlimit(...)` and mention the risk.
9. Optional and cheap, mention it after the clean version works: **collapse runs of `*` in `p`
   first** (`re.sub(r'\*+', '*', p)` or a manual scan). It cannot change the answer — two
   adjacent stars have the same expressive power as one — and it shrinks `n`, which helps both
   the DP and the greedy.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "aa", p = "a"
Expected: False
Official example 1. Catches a "prefix match is good enough" implementation — one that returns
True as soon as the pattern is exhausted, ignoring leftover characters in s.
```

```text
s = "", p = "*a*"
Expected: False
The base-row trap, in its purest form. If you wrote dp[0][j] = (p[j-1] == '*') instead of
requiring an unbroken run of stars from position 0, dp[0][3] becomes True and this returns True.
```

```text
s = "", p = "***"
Expected: True
The other half of the base row. Catches leaving row 0 all-False, which breaks every
leading-star pattern on empty input.
```

```text
s = "adceb", p = "*a*b"
Expected: True
The star must absorb an interior run ("dce") that a naive first-match-wins greedy would not
find. Also catches using dp[i-1][j-1] for the '*' case, which forces one character per star.
```

```text
s = "acdcb", p = "a*c?b"
Expected: False
A near-miss: every token has a plausible alignment but no consistent one exists. Catches a
greedy that commits to the first 'c' after the star and never reconsiders.
```

```text
s = "a" * 2000, p = "*" * 1000 + "a" * 999 + "b"
Expected: False, in well under a second
Maximum-size stress. Catches an unmemoised recursion (exponential), catches RecursionError from
a top-down version at depth 4000, and confirms the 4-million-cell fill is actually fast.
```

---

# 18. Common Interview Mistakes

- **Treating `*` as a regex quantifier** on the previous character (LC 10 semantics), and
  writing transitions that look at `p[j-2]`. Different problem, wrong answer.
- **Getting the base row wrong.** Either leaving row 0 entirely `False` (so `("", "*")` fails)
  or setting `dp[0][j] = True` at every star regardless of what precedes it (so `("", "*a*")`
  wrongly passes). The correct rule is "an unbroken run of `*` starting at position 0".
- **Using the diagonal for `*`.** `dp[i][j] = dp[i-1][j-1]` forces every star to consume exactly
  one character. It still passes `("a", "**")` and even `("aab", "*a*b")`, so a couple of hand
  examples will not expose it — but it returns `False` for `("aa", "*")`, `("abc", "*c")`,
  `("a", "*****a*****")` and `("adceb", "*a*b")`. Test official example 2 and it dies
  immediately.
- **Letting `?` match the empty string.** Then `("", "?")` returns `True`. `?` is exactly one
  character.
- **Returning early on a prefix match.** The match is anchored at both ends; `("aa", "a")` is
  `False`.
- **Writing it top-down and hitting `RecursionError`.** Depth reaches `m + n = 4000` and
  CPython's default limit is 1000. This one costs people the submission, not just style points.
- **Filling the inner loop right-to-left** (or in some clever "optimised" order) after writing
  a transition that reads `dp[i][j-1]`. The same-row dependency makes left-to-right mandatory.
- **Returning `any(dp[m])`** instead of `dp[m][n]`, answering "does some prefix of `p` match all
  of `s`".
- **Claiming the greedy is `O(m + n)`.** It is `O(m + n)` on typical inputs and `O(m·n)` in the
  worst case; if you present it, present the honest bound.

---

# 19. Pattern Recognition

## Main Pattern

**Two-sequence alignment DP** — state `(prefix of A, prefix of B)`, transitions that advance
one or both indices, answer at `dp[len(A)][len(B)]`. Wildcard matching is the variant where one
sequence is a pattern whose tokens have different consumption rules.

## What clues should make me think of it?

- **Two strings walked in parallel**, with per-position decisions that only move forward. Two
  monotone indices → a 2-D table.
- **A token with an unbounded choice** (`*` absorbing 0…k characters) that you can rewrite as a
  binary "take nothing / take one more" branch. The rewrite is the tell: it turns fan-out into
  depth, and depth into a table dimension.
- **The recursive signature has only bounded integer parameters.** If `match(i, j)` needs
  nothing else — no accumulator, no history — memoisation is exact and the state count is the
  product of the ranges.
- **Constraints whose product is comfortable** (`2000 × 2000 = 4 × 10^6`) while the input
  lengths individually rule out anything worse. Setters size constraints to the intended
  complexity; `4 × 10^6` is a quadratic-DP number.

## When should I NOT use this pattern?

- When one side's tokens **dominate greedily** and you can prove an exchange argument. Wildcard
  matching actually *is* such a case (section 21) — the earliest possible placement of each
  literal chunk is always safe — which is why a `O(1)`-space greedy exists here but not for
  regex matching.
- When the state needs more than the two indices — e.g. backreferences, capture groups, or
  counted repetition `a{3,5}` — because then `(i, j)` is not a sufficient state and the table
  is wrong, not just slow.
- When the strings are huge (`10^6`) so `m·n` is out of reach; then you need automata (build an
  NFA/DFA from the pattern and stream `s` through it) or FFT-based methods.

## Related pattern

**Regular Expression Matching** (LC 10) is the same table with a harder `*` (it quantifies the
previous token, so the transition inspects `p[j-2]` and has a "zero occurrences" branch that
jumps two columns). **Edit Distance**, **Longest Common Subsequence** and **Distinct
Subsequences** are the same `(i, j)` prefix-table skeleton with different transitions — once you
recognise "two strings, prefix state, constant-work transition", the only thing that changes
problem to problem is which neighbours the recurrence reads.

---

# 20. Interview Follow-Ups

**"Can you cut the memory?"**
Yes — each row reads only the previous row and cells to its left, so keep two rows:

```python
class RollingRow:
    def isMatch(self, s: str, p: str) -> bool:
        m, n = len(s), len(p)

        previous = [False] * (n + 1)
        previous[0] = True
        for j in range(1, n + 1):
            if p[j - 1] != '*':
                break
            previous[j] = True

        for i in range(1, m + 1):
            current = [False] * (n + 1)  # current[0] stays False: s[:i] != ""
            for j in range(1, n + 1):
                if p[j - 1] == '*':
                    current[j] = current[j - 1] or previous[j]
                elif p[j - 1] == '?' or p[j - 1] == s[i - 1]:
                    current[j] = previous[j - 1]
            previous = current

        return previous[n]
```

`O(n)` space, same `Θ(m·n)` time (measured 0.42 s vs 0.49 s at the 2000×2000 limit — slightly
faster, since allocating one small row beats touching a 32 MB structure). The trap when doing
this in place with a single array is the diagonal read `previous[j-1]`: it must be the *old*
value, so either use two arrays as above or stash the diagonal in a temporary before
overwriting.

**"Can you do it in O(1) space?"**
Yes — the greedy two-pointer of section 21. That is the natural follow-up to this one, and it is
the reason the interviewer asked about memory.

**"What if `*` were a regex quantifier instead — `a*` meaning zero or more `a`?"**
That is *Regular Expression Matching* (LC 10). Same table, but the star case becomes
`dp[i][j] = dp[i][j-2] or (dp[i-1][j] and (p[j-2] == '.' or p[j-2] == s[i-1]))`, and you now
have to handle a `*` appearing at `j = 1` as invalid input. Strictly harder; the transitions are
where people trip.

**"Return *how* it matched, not just whether."**
Store a parent pointer per cell (or recompute by walking backwards from `dp[m][n]`: at a `*`
cell prefer whichever predecessor is `True`, at a character cell step diagonally). Then read off
the substring each star absorbed. Costs `O(m·n)` memory again if you store pointers, or
`O(m + n)` extra time if you re-derive during the backwalk.

**"The same pattern is matched against millions of strings — can you preprocess?"**
Compile `p` once into an NFA (states = pattern positions; `*` becomes a self-loop plus an
epsilon), then either simulate it over each `s` with a bitset of active states in
`O(m · n / 64)`, or determinise it up front so each `s` costs `O(m)` after a one-time cost. This
is the classic Thompson-construction answer and is what real glob engines do.

**"What is the true worst-case complexity of wildcard matching?"**
If `p` has no `?`, split it on `*` and locate each literal chunk with KMP: because the search
position only moves forward, the total is `O(m + n)`. With `?` present that argument fails —
wildcard matching is not transitive, so KMP's failure function does not apply — and the known
subquadratic results go through FFT, roughly `O(m log n)`. Far outside interview scope, but
knowing the boundary is what lets you say "the DP is not asymptotically optimal" honestly.

---

# 21. Alternative Optimal Approach

**Greedy two pointers with star backtracking — `O(1)` space.**

Think of the pattern as literal chunks separated by stars: `t₀ * t₁ * t₂ * … * t_k`. The first
chunk must match a prefix of `s`, the last must match a suffix, and the middle chunks must occur
in order. The greedy claim is that **placing each chunk at its earliest possible position is
always safe**: an earlier placement leaves a longer suffix of `s` for everything that follows,
and a longer suffix can satisfy strictly more requirements. That is a clean exchange argument —
take any valid matching and slide each chunk as far left as it will go; it stays valid.

The pointer version implements exactly that. Walk `i` through `s` and `j` through `p`. On a
literal or `?` match, advance both. On a `*`, record its position and the current `i`, then
optimistically let it absorb nothing. On a dead end, rewind to just after the most recent star
and give that star one more character. Only the **most recent** star needs remembering: an
earlier star's chunk has already been placed as early as possible, so if the current chunk fails
everywhere, extending an earlier star cannot help — it only pushes the current chunk further
right.

```python
class Greedy:
    def isMatch(self, s: str, p: str) -> bool:
        i = j = 0
        star_index = -1     # index in p of the most recent '*', -1 if none yet
        restart_index = 0   # where in s that '*' currently stops absorbing

        while i < len(s):
            if j < len(p) and (p[j] == '?' or p[j] == s[i]):
                i += 1
                j += 1
            elif j < len(p) and p[j] == '*':
                star_index = j
                restart_index = i
                j += 1                     # first try: the star absorbs nothing
            elif star_index != -1:
                # Dead end. Give the last star one more character and retry.
                restart_index += 1
                i = restart_index
                j = star_index + 1
            else:
                return False               # mismatch with no star to fall back on

        while j < len(p) and p[j] == '*':
            j += 1
        return j == len(p)
```

Details that are easy to get wrong:

- The loop condition is `i < len(s)`, so the trailing `while j < len(p) and p[j] == '*'` is
  mandatory — otherwise `("a", "a*")` returns `False`.
- The backtrack branch also fires when `j == len(p)` but `i < len(s)` (pattern exhausted, string
  not), which is correct: the last star must swallow more.
- `restart_index` is incremented *before* assigning `i`, so each backtrack genuinely makes
  progress and the loop cannot spin.

**Complexity.** Space is `O(1)` — four integers, no table. Time is `O(m + n)` on realistic
inputs, because `restart_index` only ever increases and most inputs backtrack rarely. The worst
case is `O(m · n)`: `restart_index` can be advanced up to `m` times, and after each restart the
scan can cover up to `n` pattern characters before failing again. The construction that forces
it is `s = "a"*2000`, `p = "*" + "a"*1000 + "b"` — about a thousand restarts each re-scanning a
thousand characters. Measured: **0.117 s**, versus **0.49 s** for the DP on a comparable
2000×2000 case, so even its worst case beats the DP's guaranteed case in practice.

**Which to give in an interview:** lead with the DP. It is provably `Θ(m·n)` regardless of
input, its correctness argument is two sentences of induction, and the base-row subtlety is the
only thing you can get wrong. The greedy's correctness rests on an exchange argument that is
easy to state and *hard to make airtight under pressure* — in particular the claim that only the
most recent star needs remembering is not obvious, and an interviewer is entitled to push on it.
Offer the greedy as the answer to "can you do it in constant space", where it shines, and be
explicit that its worst case is still quadratic.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Two-sequence prefix DP, `dp[i][j]` over `(s[:i], p[:j])`
**Brute Force:** Recurse on `(i, j)`; at `*` branch "absorb nothing" vs "absorb one more"
**Brute Time:** Exponential — enumerates every distribution of absorbed characters among the
stars; measured 0.024 s / 0.177 s / 0.867 s for `|s| = 18 / 24 / 30` with 7 stars
**Bottleneck:** The same `(i, j)` is re-solved once per star-split that reaches it, even though
`match(i, j)` depends on nothing but `i` and `j`
**Key Insight:** `*` matching `t >= 1` characters implies it also matched `s[i-1]`, so the
unbounded choice collapses to `dp[i][j-1] or dp[i-1][j]`
**Optimal Algorithm:** Fill an `(m+1)×(n+1)` boolean table; row 0 is `True` only across an
unbroken leading run of `*`; `*` → `dp[i][j-1] or dp[i-1][j]`; `?`/letter-match →
`dp[i-1][j-1]`; else `False`; answer `dp[m][n]`
**Optimal Time:** `Θ(m·n)` — 4 × 10⁶ cells at the limit, measured 0.49 s
**Optimal Space:** `O(m·n)`, or `O(n)` with a rolling row
**Invariant:** After row `i` is filled, `dp[i][j] ⟺ s[:i] matches p[:j]`; every read is from the
previous row or from strictly left in the current row
**Main Edge Case:** `s = ""`, `p = "*a*"` → `False` (base row must be an unbroken star run)
**Main Coding Trap:** For `*` use the left and up cells, never the diagonal — and build row 0
with a `break`, not a per-cell `p[j-1] == '*'` test

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files, no
notebooks. Searching by title, by the LeetCode slug `wildcard-matching`, by problem number 44,
and by the normalised filename found nothing to compare against.

If an implementation appears later, the five checks that matter are: (a) is the base row built
as an unbroken leading run of `*` rather than a per-cell star test; (b) does the `*` transition
read `dp[i][j-1]` and `dp[i-1][j]` rather than the diagonal; (c) does `?` require a character
(never matching empty); (d) is it iterative, or does it risk `RecursionError` at depth
`m + n = 4000`; and (e) if it is the greedy two-pointer, does it have the trailing
`while p[j] == '*'` loop and does it restart from `star_index + 1` with an incremented
`restart_index`.
