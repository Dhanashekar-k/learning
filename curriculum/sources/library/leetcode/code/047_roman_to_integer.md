# Roman to Integer

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/roman-to-integer
**Topics:** Hash Table, Math, String
**Main Pattern:** Single left-to-right scan with one-symbol lookahead (local sign rule)
**CSV Position:** 47
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed a string of Roman symbols and must return the integer it denotes.

The seven symbols and their fixed values:

| Symbol | I | V | X | L | C | D | M |
| ------ | -: | -: | -: | -: | -: | -: | -: |
| Value | 1 | 5 | 10 | 50 | 100 | 500 | 1000 |

Normally a numeral is written largest symbol first and you simply add everything up:
`XXVII = 10 + 10 + 5 + 1 + 1 = 27`. The complication is that six specific two-symbol
combinations mean "subtract the first from the second":

`IV = 4`, `IX = 9`, `XL = 40`, `XC = 90`, `CD = 400`, `CM = 900`.

Details that actually shape the code:

- **The value of a symbol depends on its context.** `I` is worth `+1` in `VI` and `−1` in `IV`.
  That single fact is the whole problem: you cannot map each character to a number and sum.
- **The context is exactly one symbol wide.** The six exceptions are all *pairs*. Nothing in
  Roman notation reaches three symbols to the right. So a one-symbol lookahead is provably enough.
- **The input is guaranteed valid** and denotes a number in `[1, 3999]`. We never see `IIII`,
  `IC`, `VX`, lowercase letters, or an empty string. We do not have to validate anything —
  and, more importantly, we are *allowed to rely on* the structure that validity implies.
- **Length is 1 to 15 characters.** Fifteen is not an accident: `MMMDCCCLXXXVIII` (3888) is the
  longest numeral in range, and it is exactly 15 characters.

What makes it (mildly) hard is not speed — it is deciding how much context you must track. The
naive reflex is either "map each character and sum" (wrong) or "write out all thirteen tokens
and pattern-match" (right, but more machinery than necessary). The real answer is a single
comparison between neighbours.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate what a Roman numeral is, and immediately name the thing that makes it non-trivial:
   the same character can add or subtract depending on what follows it.
2. Confirm the guarantee — valid numeral, no validation required, capped at 3999.
3. Work one example by hand that contains a subtractive pair, because the additive examples
   hide the whole difficulty.
4. Name a correct baseline before optimising.

Something you could actually say:

> "So the string is a Roman numeral and I return its integer value. The interesting part is
> that a symbol's contribution isn't fixed — in `VI` the `I` adds 1, but in `IV` the same `I`
> subtracts 1. Let me take `MCMXCIV`: that's `M` = 1000, then `CM` = 900, `XC` = 90, `IV` = 4,
> so 1994. Since valid values only go up to 3999, one correct thing I could do immediately is
> generate every Roman numeral from 1 to 3999 and look mine up — that's obviously right, and
> it costs nothing at this size. But it doesn't actually parse anything, so let me instead look
> at what those six subtractive pairs have in common, because I think that gives me a rule I
> can apply one character at a time."

That last sentence is the one that matters. It signals you are going to *derive* the rule rather
than recite it.

---

# 3. Clarifying Questions

Only things the statement leaves genuinely open:

- Is the input guaranteed to be **canonical**? `IIII` is a real historical way to write 4, and
  it would break a strict pair-based parser, though it survives the comparison rule.
  (Statement says valid, so canonical — but say out loud that you are relying on it.)
- Should I **validate** and reject malformed input like `IC` or `VX`, or may I assume valid?
- Is the range genuinely capped at 3999, or should I support the overline/vinculum notation
  (`V̄` = 5000) that ancient and modern extended systems use?
- Can the input be lowercase or mixed case?
- Do you also want the inverse — integer to Roman? (Worth asking because it is the standard
  follow-up and the two directions have very different difficulty.)

Do **not** ask what the seven symbols are worth, or what the subtractive pairs are — both are
printed in the statement, and asking makes it look like you did not read it.

**Which constraints actually decide the algorithm:** honestly, none of them decide it on speed.
`len(s) <= 15` means every conceivable approach — including generating all 3999 numerals per
call — finishes instantly. What the constraints actually buy you is different:

- the `[1, 3999]` cap is what makes brute-force enumeration *possible at all*, which is why
  the baseline exists;
- the **validity guarantee** is what licenses the one-comparison rule. Without it, `IC` would
  be read as 99 by the comparison rule, and you would need real validation instead.

So this problem is not a complexity exercise; it is an exercise in noticing that a guarantee
in the statement can replace a table in your code.

---

# 4. What Should I Notice?

### "There are six instances where subtraction is used" — and the list is finite

The statement hands you the complete exception list: `IV IX XL XC CD CM`. Six items, not a
family, not a rule with parameters. Whenever a problem enumerates its exceptions exhaustively,
look at the exceptions themselves for a shared property. Enumerable exceptions almost always
collapse into one predicate.

### In all six pairs, the smaller symbol comes first

Write them out with values and the pattern is impossible to miss:

| Pair | First | Second | first < second? |
| ---- | ----: | -----: | --------------- |
| IV | 1 | 5 | yes |
| IX | 1 | 10 | yes |
| XL | 10 | 50 | yes |
| XC | 10 | 100 | yes |
| CD | 100 | 500 | yes |
| CM | 100 | 1000 | yes |

And the additive case is the complement: the statement says numerals are "written largest to
smallest from left to right", so outside the six pairs a symbol is never followed by a strictly
larger one. So the test `value(s[i]) < value(s[i+1])` separates the two cases perfectly. This is
the derivation the problem is really testing — the six pairs are *data*, and the comparison is
the *pattern* hiding inside that data.

### "It is guaranteed that `s` is a valid roman numeral"

This is not filler. The comparison rule is only equivalent to the pair table because invalid
combinations like `IC` (which would be scored as 99) can never appear. A guarantee that removes
a validation step is worth calling out explicitly in the interview — it is the difference
between a 6-line solution and a parser.

### The answer space is smaller than the input space

There are only 3999 possible outputs. Any time the output space is that small and enumerable,
"generate everything and look it up" is an instantly available correct baseline. Noticing this
gives you something correct on the whiteboard within a minute.

### The requested direction is the easy one

Roman → integer needs only local decisions. Integer → Roman needs the full greedy table of
thirteen `(value, symbol)` pairs. If the interviewer flips the direction later, that table is
the answer — which is also why the brute force below is (amusingly) *more* code than the
optimal solution.

---

# 5. Brute-Force Approach

## Intuition

Forget parsing. The problem guarantees the answer is an integer between 1 and 3999, and Roman
notation is a bijection on that range: each number has exactly one canonical numeral. So build
the numeral for every candidate answer and return the candidate whose numeral matches the input.
This is brute force in the search sense — enumerate the answer space and test each candidate.

Writing the *encoder* is the standard greedy construction: repeatedly take the largest token
that still fits. That table is where the six subtractive pairs live, spelled out as tokens.

## Algorithm

1. Build the 13-entry table `[(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"),
   (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]`,
   largest value first.
2. To encode a number: walk the table; while the number is at least the current value, append
   the symbol and subtract the value. Join the pieces.
3. For each candidate from 1 to 3999, encode it and compare with `s`.
4. Return the first candidate that matches.

## Python Code

```python
class Solution:
    def romanToInt(self, s: str) -> int:
        # The 13 (value, symbol) tokens, largest first. This table is the only
        # place the six subtractive pairs are written down.
        table = [
            (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
            (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
            (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
        ]

        def encode(number: int) -> str:
            out = []
            for value, symbol in table:
                while number >= value:
                    out.append(symbol)
                    number -= value
            return "".join(out)

        for candidate in range(1, 4000):
            if encode(candidate) == s:
                return candidate

        return 0  # unreachable: the statement guarantees a valid numeral <= 3999
```

## Time Complexity

Let `K = 3999` be the size of the value range and `L = len(s) <= 15`. For each candidate we run
the encoder once: the outer loop touches all 13 table entries, and the inner `while` appends one
symbol per iteration, so it runs at most `L` times in total across the whole encode. That is
`13 + L` steps, i.e. `O(S + L)` with `S = 13` fixed. Then a string comparison, `O(L)` worst case
(usually `O(1)` because lengths differ).

Total: **Θ(K · (S + L))** ≈ 3999 × 28 ≈ **110,000 elementary steps** per call. At these
constraints that is roughly a millisecond — it passes. It is still the wrong answer to give.

## Space Complexity

**Θ(L)** — the `out` list for one candidate numeral, reused per iteration; the 13-entry table is
a fixed constant. If you cache all 3999 numerals in a dict to make repeated calls fast, it
becomes **Θ(K · L)** ≈ 60,000 characters.

## Why This Approach Is Too Slow / Not Ideal

Three separate objections, and only the first is about speed:

1. **It rebuilds the entire universe to answer one question.** We construct up to 3999 strings
   and throw away 3998 of them. The work is proportional to the size of the *value range*, not
   to the 15-character input in front of us. That dependency is backwards.
2. **It only works because of the `3999` cap.** Extend the problem to the vinculum notation
   (`V̄` = 5000, `M̄` = 1,000,000) and the enumeration explodes while the parse does not change
   at all. A solution whose correctness rests on a numeric bound in the constraints is fragile.
3. **It does not read the input.** We never look at `s` except to compare it. Whatever insight
   the problem contains about how numerals are built, this approach carefully avoids using —
   and, ironically, it needs *more* domain knowledge (the full 13-token greedy table) than the
   optimal solution needs (a 7-entry value map).

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The encoder is called 3999 times, and every call re-derives the same structural knowledge from
scratch: "1000 is M, 900 is CM, ...". Meanwhile the string we actually care about sits untouched.
Concretely, to answer a question about 15 characters we generate roughly 60,000 characters.

There is a subtler repetition too. The six subtractive pairs appear in the table as *tokens* —
`"CM"`, `"XC"`, `"IV"`. Every time the encoder emits one, it is asserting a fact ("a smaller
symbol in front of a larger one means subtract") that it never states in general form. The
knowledge is in the code six times over, as six literals, instead of once as a rule.

## What information do I wish I had?

> "For each character of `s`, I wish I knew whether it counts **positive or negative**."

If I knew that, the answer would be a single signed sum:
`total = Σ sign(i) · value(s[i])` — one pass, no tables, no candidates.

So the question narrows to exactly one thing: *how far do I have to look to determine the sign
of `s[i]`?* If the answer were "arbitrarily far", we would need real parsing. Let us check.

## What data structure or technique provides that?

Not a data structure — an **observation about the six pairs**, plus a trivial 7-entry map from
symbol to value.

Claim: **in a valid numeral, `value(s[i]) < value(s[i+1])` if and only if `s[i]` is the front
half of a subtractive pair** (and therefore counts negative).

- **(⇐)** If `s[i]s[i+1]` is one of `IV IX XL XC CD CM`, then by the table in section 4 the
  first value is smaller than the second. Six cases, checked by inspection.
- **(⇒)** Suppose `value(s[i]) < value(s[i+1])`. A valid numeral is a concatenation of tokens
  from the 13-token set, written in non-increasing order of token value. If `s[i]` and `s[i+1]`
  belong to *different* tokens, then `s[i]` is the last symbol of its token and `s[i+1]` is the
  first symbol of the next — and across every legal token boundary the value never increases
  (`M` before `CM`, `D` before `C`, `C` before `XC`, `L` before `XL`, `X` before `IX`, and so
  on: the last symbol of a token is always the big half, the first symbol of the next token is
  always smaller). So a strict increase cannot straddle a boundary; `s[i]` and `s[i+1]` must be
  *inside the same token*, and the only two-symbol tokens are the six subtractive pairs.

I checked this exhaustively in the verification harness: for all 3999 canonical numerals, every
adjacent strictly-increasing pair is one of the six. The claim is not a heuristic.

So the sign of `s[i]` depends on exactly one neighbour, and the required "data structure" is a
dict with seven fixed entries.

## What complexity does that remove?

- **Time: Θ(K · (S + L)) → Θ(L).** The `K = 3999` factor disappears entirely — not reduced,
  *removed*, because the algorithm no longer references the value range at all. In raw numbers,
  ~110,000 steps become ~15 comparisons and ~30 dict lookups.
- **Space: Θ(L) (or Θ(K·L) cached) → Θ(1).** The seven-entry map does not grow with input.
- **Code: 13 table entries and a nested loop → one loop and one comparison.** Under interview
  pressure this is the difference that actually matters.
- **Robustness:** the parse keeps working if the interviewer raises the cap, because it never
  knew about the cap.

---

# 7. Optimal Approach

## Core Idea

Walk the string left to right. At position `i`, compare the current symbol's value with the next
symbol's value. If the current one is strictly smaller, it is the subtracted half of a pair, so
add `−value(s[i])`; otherwise add `+value(s[i])`. The last character has no right neighbour and
is never subtracted, so add it unconditionally at the end.

## Why This Works

Every valid numeral splits uniquely into tokens: single symbols worth `+v`, and subtractive
pairs worth `second − first`. The scan reproduces exactly that total:

- Inside a subtractive pair, the first symbol sees a larger neighbour, so it is subtracted; the
  second symbol is then handled on the next iteration and, as shown in section 6, cannot itself
  see a larger neighbour, so it is added. Together they contribute `second − first` — the token's
  value.
- A single-symbol token contributes `+v` because its neighbour (the first symbol of the next
  token, or nothing) is never larger.

So the signed sum equals the sum of token values, which is the number. Section 12 spells this out
as a proof.

## Invariant

**After the loop body for index `i` has run, `total` equals the signed sum of the first `i + 1`
symbols, where symbol `k` carries the sign `−1` if `value(s[k]) < value(s[k+1])` and `+1`
otherwise.**

Two consequences worth stating out loud:

- Because the sign of symbol `k` is decided only by `k` and `k + 1`, the loop never needs to
  revisit a decision. There is no backtracking and no state carried between iterations other
  than the running total itself.
- The final symbol has no `k + 1`, so its sign is not covered by the loop. The invariant is
  therefore completed by the last line, `total + value(s[-1])`, and that line is not an
  afterthought — it is the base of the decomposition. Every valid numeral ends with the large
  half of a pair or a lone symbol; either way the final symbol is additive.

---

# 8. Step-by-Step Optimal Algorithm

1. Build the fixed map `value = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500,
   "M": 1000}`.
2. Set `total = 0`.
3. For `i` from `0` to `len(s) - 2` (i.e. every position that *has* a right neighbour):
   1. Look up `current = value[s[i]]` and `next_value = value[s[i + 1]]`.
   2. If `current < next_value`, do `total -= current`.
   3. Otherwise do `total += current`.
4. After the loop, add the final symbol: `total += value[s[-1]]`.
5. Return `total`.

The two details that carry all the risk: the loop stops at `len(s) - 2` (so `s[i + 1]` is always
in range), and the comparison is strictly `<` (so runs of equal symbols like `III` are added).

---

# 9. Optimal Python Solution

```python
class Solution:
    def romanToInt(self, s: str) -> int:
        value = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}

        total = 0
        for i in range(len(s) - 1):
            # In a valid numeral a strictly smaller symbol in front of a larger
            # one only happens inside IV IX XL XC CD CM, where the first symbol
            # is the subtracted half of the pair.
            if value[s[i]] < value[s[i + 1]]:
                total -= value[s[i]]
            else:
                total += value[s[i]]

        return total + value[s[-1]]  # the final symbol is never subtracted
```

---

# 10. Optimal Complexity

## Time Complexity

**Θ(L)** where `L = len(s)`. The loop runs `L − 1` times; each iteration does two dict lookups
on a 7-key table (hashing a one-character string — constant time, and the table is small enough
to sit in cache), one integer comparison, and one addition. The final line adds one more lookup.
So each character is examined at most twice: once as `s[i]`, once as `s[i + 1]`. Total work is
bounded by `2L` lookups plus `L` comparisons, i.e. Θ(L).

With `L <= 15` this is a hard constant — at most about 45 elementary operations, regardless of
input. Worth saying explicitly: the asymptotic label is honest, but at these constraints the
practical claim is "constant time, ~45 operations".

## Space Complexity

**Θ(1)**. The `value` map has exactly seven entries no matter how long `s` is, and `total` and
`i` are scalars. No copy of the input is made — we index into it. Nothing here grows with `L`.

---

# 11. Why Is This Optimal?

In time, yes, up to constant factors — and the lower bound is easy to defend.

Any correct algorithm must read every character of `s`. Suppose it skipped position `k`. Two
valid numerals that differ only at `k` and have different values then become indistinguishable
to it — for example `XI` (11) and `XV` (15) differ only at the last position; `VI` (6) and `XI`
(11) differ only at the first. So Ω(L) reads are necessary, and this algorithm performs Θ(L)
work: **optimal to within a small constant.** Space is Θ(1), which cannot be beaten.

Two caveats, because overclaiming here would be silly:

- At `L <= 15` the asymptotics are decorative. Everything from this scan to the 3999-candidate
  enumeration finishes in under a millisecond. The reason to prefer this solution in an
  interview is that it is shorter, needs less memorised data, and demonstrates that you found
  the structure rather than recalled the table.
- The constant is not literally minimal: the right-to-left variant in section 21 does one dict
  lookup per character instead of roughly two. That is a factor of two, not a different class.

---

# 12. Correctness Reasoning

Let the valid numeral `s` decompose into its canonical tokens `t₁ t₂ … t_m` (each `t_j` is
either a single symbol or one of the six subtractive pairs). By definition of the notation,
`value(s) = Σ_j value(t_j)`, where a pair `xy` has value `value(y) − value(x)`.

**Claim: the algorithm computes exactly that sum.**

*Case A — `t_j` is a subtractive pair `xy` at positions `(i, i+1)`.*
At index `i` we compare `value(x)` with `value(y)`; by section 4's table `value(x) < value(y)`,
so the algorithm contributes `−value(x)`. At index `i + 1` the symbol `y` is compared with the
first symbol of `t_{j+1}` (or is the last character). Since `y` is the large half of the pair —
`V, X, L, C, D, M` at the top of its magnitude class — and canonical numerals write tokens in
non-increasing order, the following symbol is never larger than `y`. So `y` contributes
`+value(y)`. Together: `value(y) − value(x) = value(t_j)`. ✓

*Case B — `t_j` is a single symbol `x` at position `i`.*
The next symbol is the first symbol of `t_{j+1}` (or nothing). Enumerate what can legally follow
a single-symbol token: after `M` can come `CM, D, CD, C, XC, L, XL, X, IX, V, IV, I` — all of
whose first symbols (`C, D, C, C, X, L, X, X, I, V, I, I`) are worth at most 1000; after `D`
only hundreds-or-smaller tokens; after `C` only tens-or-smaller; and so on down. In every legal
case `value(x) >= value(next symbol)`, so the strict `<` test fails and `x` contributes
`+value(x) = value(t_j)`. ✓

*The last symbol.* It is either the second half of a final pair (Case A) or a lone symbol
(Case B); both give `+value`. The code adds it outside the loop precisely because there is no
`s[i + 1]` to compare against, and no comparison is needed. ✓

Summing over all tokens, the algorithm's total equals `Σ_j value(t_j) = value(s)`. ∎

**Where the guarantee is load-bearing:** Case B relies on "canonical numerals write tokens in
non-increasing order". Feed the algorithm the invalid string `IC` and it happily returns 99.
That is not a bug in the algorithm — it is the algorithm correctly refusing to do validation it
was told it would not need. If the interviewer removes the guarantee, you must add a validator
(or switch to the longest-match token parser of section 21, which at least rejects unknown
two-character sequences implicitly by falling through to single symbols).

**Termination** is trivial: a bounded `for` loop over `L − 1` indices with no back-jumps.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single character (minimum length) | `"I"` → 1, `"M"` → 1000 | Looping to `len(s)` and reading `s[i+1]` → `IndexError`; or a loop-only solution that returns 0 | `range(len(s) - 1)` is empty, and the answer comes from the final `value[s[-1]]` line |
| Run of equal symbols | `"III"` → 3, `"MMM"` → 3000 | Writing `<=` instead of `<`; `"III"` then returns **−1** and `"MMM"` returns **−1000** | Strict `<` means equal neighbours are added, never subtracted |
| Subtractive pair at the very end | `"MCMXCIV"` → 1994, `"XIV"` → 14 | Loop that stops early or forgets the trailing symbol; `"MCMXCIV"` then returns **1989** | The last symbol is added unconditionally after the loop |
| Subtractive pair at the very start | `"IV"` → 4, `"CM"` → 900 | Initialising `total` with `value[s[0]]` and then starting the loop at 1 — double counting the first symbol | The loop starts at index 0 and the first symbol is signed like any other |
| Two subtractive pairs adjacent | `"CDXC"` → 490 | A parser that consumes only one pair per "phase", or lookahead of 2+ characters | Each index makes an independent one-step decision, so pairs may abut freely |
| Maximum value | `"MMMCMXCIX"` → 3999 | Assuming at most one subtraction per numeral | Three subtractive positions here (`CM`, `XC`, `IX`); the rule fires per index |
| Longest legal input (15 chars) | `"MMMDCCCLXXXVIII"` → 3888 | Hard-coded buffer sizes or an assumption that longer means larger (this 15-char numeral is *smaller* than the 9-char 3999) | Length is irrelevant to the scan |
| Invalid input (out of contract) | `"IC"` → returns 99 | Believing the code validates | It does not, by design — state the assumption instead of pretending otherwise |

---

# 14. Dry Run the Optimal Solution

`s = "MCMXCIV"` (expected 1994). Columns: the current symbol, its value, the neighbour it is
compared against, the decision, and the running total.

| i | s[i] | value | s[i+1] | next value | `value < next`? | contribution | total after |
| - | ---- | ----: | ------ | ---------: | --------------- | -----------: | ----------: |
| 0 | M | 1000 | C | 100 | no | +1000 | 1000 |
| 1 | C | 100 | M | 1000 | **yes** | −100 | 900 |
| 2 | M | 1000 | X | 10 | no | +1000 | 1900 |
| 3 | X | 10 | C | 100 | **yes** | −10 | 1890 |
| 4 | C | 100 | I | 1 | no | +100 | 1990 |
| 5 | I | 1 | V | 5 | **yes** | −1 | 1989 |
| — | V | 5 | — | — | (no neighbour) | +5 | **1994** |

Read the total column against the tokens: after index 1 it is `900` = `CM`; after index 3 it is
`1890` = `M + CM − 10`, i.e. mid-token; after index 4 the `XC` = 90 is complete at `1990`. The
running total is only guaranteed to be a "real" partial value at token boundaries — mid-pair it
is temporarily 10 or 100 short, which is exactly what the subtraction is for.

Second trace, `s = "III"`, because it is the one that catches the `<=` bug:

| i | s[i] | value | s[i+1] | next value | `value < next`? | contribution | total after |
| - | ---- | ----: | ------ | ---------: | --------------- | -----------: | ----------: |
| 0 | I | 1 | I | 1 | no (equal) | +1 | 1 |
| 1 | I | 1 | I | 1 | no (equal) | +1 | 2 |
| — | I | 1 | — | — | (no neighbour) | +1 | **3** |

---

# 15. How I Would Explain This While Coding

> "The one thing that stops me summing character values directly is that six specific pairs
> mean subtraction. So I looked at those six — `IV`, `IX`, `XL`, `XC`, `CD`, `CM` — and in
> every single one, the smaller symbol is written first. And since valid numerals otherwise go
> largest to smallest, a symbol is *only* followed by something bigger when it is the front of
> one of those pairs. That gives me a purely local rule: compare each symbol with the one to its
> right; if it's smaller, subtract it, otherwise add it.
>
> So I need a seven-entry map from symbol to value, and one loop. I'll loop to `len(s) - 1` so
> that `s[i+1]` is always valid, and then add the last character separately — it can never be
> subtracted, because nothing follows it. The comparison has to be strict, otherwise `III` would
> subtract its first two ones and come out negative.
>
> That's linear in the length of the string and constant extra space. And it's leaning on the
> guarantee that the input is a valid numeral — if I had to accept garbage like `IC`, this
> would silently return 99 and I'd need a validation pass instead."

---

# 16. How I Should Code It in an Interview

1. Write the seven-entry `value` dict first, on one line. Say "seven entries, fixed" so it is
   clear you are not about to write out thirteen tokens.
2. `total = 0`.
3. Write the loop header as `for i in range(len(s) - 1):` and **immediately say why the `- 1`
   is there** — `s[i + 1]` must exist. Announcing the reason stops you from second-guessing it
   later and shows you thought about the bound rather than copied it.
4. Inside: one `if value[s[i]] < value[s[i + 1]]` with `-=` in the true branch and `+=` in the
   false branch.
5. Return `total + value[s[-1]]`.

Order-of-operations traps that actually bite here:

> **Compare against the neighbour, not against the previous symbol you already committed.** A
> popular variant scans keeping `prev` and does `total += current; if prev < current: total -=
> 2 * prev`. It is correct, but the factor of 2 (you must undo the addition *and* apply the
> subtraction) is a live bug source under pressure. Comparing forwards needs no correction term.

> **Use `<`, never `<=`.** Equal neighbours (`II`, `XX`, `CC`) are additive. With `<=`, `"III"`
> evaluates to −1 — I ran it. This is the single most common wrong character in this problem.

> **Handle the last symbol exactly once.** Either loop to `len(s) - 1` and add `s[-1]` after
> (what I do above), or loop over all `i` and guard with `i + 1 < len(s)`. Pick one. Doing both
> double-counts the tail; doing neither drops it — `"MCMXCIV"` becomes 1989.

> **Do not start `total` at `value[s[0]]`.** It is tempting when you write the loop from index
> 1, but then index 0 is signed twice, and `"IV"` returns 6 instead of 4.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "III"
Expected: 3
The additive baseline with equal neighbours. Catches `<=` instead of `<` (returns -1) and
catches a solution that forgets the final character (returns 2).
```

```text
s = "MCMXCIV"
Expected: 1994
Three subtractive pairs, one of them at the very end. Catches lookahead that runs off the end,
catches "at most one subtraction per numeral" assumptions, and catches dropping the tail
(returns 1989).
```

```text
s = "IV"
Expected: 4
Minimum-length subtractive pair. Catches initialising `total = value[s[0]]` (returns 6) and any
off-by-one that skips index 0.
```

```text
s = "M"
Expected: 1000
Length 1. Catches `range(len(s))` with an unguarded `s[i + 1]` (IndexError) and any solution
whose answer lives only inside the loop (returns 0).
```

```text
s = "MMMDCCCLXXXVIII"
Expected: 3888
The longest legal input, 15 characters, no subtraction anywhere. Catches accidental subtraction
inside long descending runs and confirms the loop bound on the maximum length.
```

```text
s = "CDXC"
Expected: 490
Two subtractive pairs back to back with nothing between them. Catches a parser that only allows
one pair per magnitude "phase" or that consumes three characters at a time.
```

---

# 18. Common Interview Mistakes

- **Writing out all thirteen tokens from memory** and pattern-matching two characters at a time.
  It works (section 21), but you have spent your memory budget on data instead of showing that
  you spotted the rule — and if you misremember one entry (`XD`? `IL`?) you are silently wrong.
- **`<=` instead of `<`.** `"III"` → −1. Every run of repeated symbols breaks.
- **Forgetting the final character**, because the loop stops one early and the tail add is easy
  to leave out. `"MCMXCIV"` → 1989. Test any input that ends in a subtractive pair.
- **Double-signing the first character** by seeding `total = value[s[0]]` and still starting the
  loop at 0.
- **Reading `s[i + 1]` without bounding the loop**, giving `IndexError` on the last index. In
  Python this is a crash, not a silent wrong answer — but it is still a failed submission.
- **The `2 * prev` correction written as `prev` .** The backwards-looking variant must subtract
  *twice* the previous value (once to undo the addition, once to apply the subtraction).
  Forgetting the factor of 2 gives `"IV"` → 5.
- **Assuming a longer numeral means a bigger number.** `"MMMDCCCLXXXVIII"` (15 chars) is 3888;
  `"MMMCMXCIX"` (9 chars) is 3999. Any early-exit heuristic based on length is wrong.
- **Validating when you were told not to** — writing a regex or a token checker for input the
  statement guarantees is valid. Say the assumption out loud instead; that earns the same credit
  for free.
- **Skipping the brute force entirely.** On an Easy problem the algorithm is not what is being
  tested; the derivation is. "Here's a correct baseline, here's its flaw, here's the rule I found
  in the six pairs" is a much stronger answer than six lines of memorised code.

---

# 19. Pattern Recognition

## Main Pattern

**Single-pass scan with fixed-width lookahead**, where a local comparison between adjacent
elements decides each element's contribution. Also filed under "hash table" because of the
symbol→value map, but the map is incidental — the pattern is the local sign rule.

## What clues should make me think of it?

- **The statement enumerates a small, closed set of exceptions.** Six pairs, thirteen tokens,
  four special cases — a finite exception list is an invitation to find the predicate they share.
- **An element's meaning depends on its neighbour**, and the dependency has a *bounded* width.
  If the dependency were unbounded (nesting, matching brackets, arbitrary look-behind) you would
  need a stack or a real parser instead.
- **A guarantee of well-formed input.** That is often the licence to replace a table lookup with
  a comparison, because the illegal combinations that would break the comparison cannot occur.
- **The answer is an accumulation** — a sum, a count, a max — that can be built in one sweep
  with `O(1)` carried state.

## When should I NOT use this pattern?

- When the input is **not** guaranteed valid and you must reject malformed strings. A local rule
  scores `IC` as 99 rather than raising; you need explicit validation, or a longest-match
  tokenizer plus a legality check.
- When context reaches **further than a fixed number of symbols** — nested structures, matching
  delimiters, or grammars needing recursion. `Valid Parentheses` (problem 32) is the contrast
  case: there, arbitrarily distant characters interact, so a stack is unavoidable.
- When the notation is **positional** rather than additive. Parsing `"1994"` as base-10 is
  `total = total * 10 + digit` — a different one-pass rule entirely, with no lookahead.

## Related pattern

The mirror image of this problem is **Integer to Roman** (LeetCode 12), which is greedy: repeatedly
emit the largest token that fits, using the exact 13-entry table this file's brute force builds.
Together they make a good pair to know — parsing needs a rule, generating needs the table.
Structurally, "compare each element with its neighbour and accumulate" is also the skeleton of
`Best Time to Buy and Sell Stock` (problem 10) and of counting inversions in an already-sorted
scan: one sweep, `O(1)` state, decisions made from a bounded window.

---

# 20. Interview Follow-Ups

**"Now convert an integer to a Roman numeral."**
The greedy encoder from section 5: walk the 13 `(value, symbol)` tokens largest-first, and while
the remaining number is at least the current value, append the symbol and subtract. Greedy is
optimal here because the token set is *canonical* — for every number in `[1, 3999]` there is
exactly one valid representation, and the largest-first choice is forced at each step. Θ(1) time
at these bounds (at most 15 symbols emitted).

**"What if the input might be invalid?"**
Two layers. Structural: tokenize longest-match-first and reject any character that is not one of
the seven. Canonical form: check that at most three of `I`, `X`, `C`, `M` repeat consecutively,
that `V`, `L`, `D` never repeat, and that a subtractive prefix is only one of the six legal pairs.
A cheaper trick that catches everything: parse the numeral, re-encode the result with the greedy
encoder, and compare with the original string — canonical form is unique, so a mismatch means
the input was non-canonical.

**"What about `IIII` on clock faces?"**
The comparison rule already handles it — `1 + 1 + 1 + 1 = 4` — because equal neighbours are
added. The pair-table parser handles it too. Only a canonicity *validator* would object. Nice
demonstration that the local rule is strictly more permissive than the token parser.

**"Extend it past 3999 (vinculum notation, where an overline multiplies by 1000)."**
The scan is unaffected in structure: build the value map with the overlined symbols
(`V̄` = 5000, `X̄` = 10000, …) and the same "smaller before larger means subtract" rule applies,
since the notation repeats the same additive/subtractive scheme one magnitude up. The brute-force
enumeration, by contrast, becomes hopeless — a good moment to point back at objection 2 in
section 5.

**"The numerals arrive as a stream, one character at a time, and you cannot look ahead."**
Flip to a look-behind formulation: keep `prev`; on each new symbol `cur`, do `total += cur`, and
if `prev < cur` then `total -= 2 * prev`. This needs `O(1)` state and no lookahead. The factor of
2 is the price of not being able to see the future — you already added `prev` optimistically and
must undo it before subtracting.

**"Can you do it without any map at all?"**
Yes, with a fixed 7-entry lookup via `"IVXLCDM".index(ch)` and a parallel value list, or with a
26-slot array indexed by `ord(ch) - ord('A')`. It is marginally faster and noticeably less
readable; the dict is the right interview answer.

---

# 21. Alternative Optimal Approach

**Longest-match token parsing.** Keep both tables — six pairs and seven singles — and consume two
characters when they form a pair, one otherwise:

```python
class Solution:
    def romanToInt(self, s: str) -> int:
        pairs = {"IV": 4, "IX": 9, "XL": 40, "XC": 90, "CD": 400, "CM": 900}
        singles = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}

        total = 0
        i = 0
        while i < len(s):
            # Longest match first: a two-character token wins wherever one exists.
            if s[i:i + 2] in pairs:
                total += pairs[s[i:i + 2]]
                i += 2
            else:
                total += singles[s[i]]
                i += 1

        return total
```

Also Θ(L) time and Θ(1) space, and it needs no `i + 1 < len(s)` guard because Python slicing
past the end simply yields a shorter string, which is never a key in `pairs`. Its advantages:
it mirrors the statement one-to-one (so it is easy to justify), and it degrades more gracefully
on malformed input. Its cost: thirteen memorised entries instead of seven, string slicing per
step, and — the real objection — it hides the insight. Given a choice, present the comparison
rule and mention this as the version you would write if the input were untrusted.

**Right-to-left with a running maximum.** Scan backwards, tracking the largest value seen so far;
subtract the current symbol if it is smaller than that maximum, otherwise add it and update:

```python
class Solution:
    def romanToInt(self, s: str) -> int:
        value = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}

        total = 0
        largest_seen = 0
        for symbol in reversed(s):
            current = value[symbol]
            if current < largest_seen:
                total -= current
            else:
                total += current
                largest_seen = current

        return total
```

This does **one** dict lookup per character instead of roughly two, and needs no special case for
the final symbol — the loop is genuinely uniform. It is correct on canonical numerals because
token values are non-increasing left to right, so "smaller than the maximum to my right" and
"smaller than my immediate right neighbour" coincide. I verified all three implementations
against all 3999 valid numerals. The left-to-right version is still the one I would write first:
its justification is one sentence, while this one needs the monotonicity argument.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** One left-to-right scan, one-symbol lookahead, local sign decision
**Brute Force:** Encode every integer 1…3999 with the greedy 13-token table and match the string
**Brute Time:** Θ(K·(S+L)) with K = 3999 — ~110k steps to read 15 characters
**Bottleneck:** Work scales with the *value range*, not the input, and it never reads the numeral
**Key Insight:** In all six subtractive pairs the smaller symbol comes first, and valid numerals
are otherwise non-increasing — so `value(s[i]) < value(s[i+1])` **is** the subtraction test
**Optimal Algorithm:** `total ± value[s[i]]` per index by comparing with `s[i+1]`; add `s[-1]` last
**Optimal Time:** Θ(L), ≤ 15 characters → effectively constant, ~45 operations
**Optimal Space:** Θ(1) — a fixed 7-entry map
**Invariant:** After index `i`, `total` is the signed sum of `s[0..i]`, sign `−1` iff the next
symbol is strictly larger
**Main Edge Case:** `"III"` (equal neighbours must be added — use `<`, not `<=`) and `"M"`
(length 1, the loop body never runs)
**Main Coding Trap:** Loop to `len(s) - 1` and add the final symbol exactly once — never zero
times, never twice

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — there are no source directories,
`.py` files, or notebooks anywhere in it. I checked by problem title ("Roman to Integer"),
LeetCode slug (`roman-to-integer`) and normalised filename (`roman_to_integer`, `047_*`);
nothing matched.

If an implementation shows up later, three checks decide whether it is the version worth
keeping: (a) does it use a strict `<` in the neighbour comparison, or does `"III"` come back
negative; (b) is the final character added exactly once — test something ending in `IV`; and
(c) does it lean on a hard-coded 13-token table when a 7-entry map plus one comparison would
do, which is the difference between memorising the exceptions and understanding them.
