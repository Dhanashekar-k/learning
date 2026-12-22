# Longest Common Prefix

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/longest-common-prefix
**Topics:** Array, String, Trie
**Main Pattern:** Vertical (column-wise) scan across parallel strings
**CSV Position:** 26
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed a list of strings. We must return the longest string that is a prefix of
**every single one** of them. If they do not all start with the same character, the answer is
the empty string.

The details that actually change the code:

- **"Prefix" means anchored at index 0.** This is not "longest common substring" and not
  "longest common subsequence". There is no search over where the match starts — it always
  starts at position 0. The only unknown is *how far it extends*. That single word collapses
  a two-dimensional search (start, end) into a one-dimensional one (length).
- **"Amongst an array of strings"** — the answer must satisfy all of them simultaneously,
  not a best pair. Adding one more string can only shorten the answer, never lengthen it.
  That monotonicity is what makes an incremental algorithm possible.
- **The empty string is a legal answer** and must be returned, not `None` and not an error.
- **Individual strings may be empty**: the constraint is `0 <= strs[i].length <= 200`, not
  `1 <=`. A single `""` anywhere in the list forces the answer to `""`. This is the case
  most people forget, because both LeetCode examples have non-empty strings.
- **The list itself is never empty**: `1 <= strs.length <= 200`. So `strs[0]` is always safe
  to touch, and a one-element list is legal — `["a"]` returns `"a"`, because a string is a
  prefix of itself.
- Characters are lowercase English letters only, so there is no case-folding or Unicode
  question to worry about.

What makes it hard is not the algorithm — it is discipline. The interesting failure modes are
all boundary conditions: indexing past the end of a string that is shorter than `strs[0]`,
returning `strs[0]` when nothing was compared, and mishandling `""`. An Easy problem like this
is usually being used to check whether you can write bug-free boundary code while narrating.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, stressing that the match is **anchored at index 0** — that is the word doing
   all the work.
2. Confirm the two things the statement leaves slightly ambiguous in a spoken setting: can a
   string be empty, and what do we return when there is no shared character.
3. Do a tiny example out loud, ideally one where the strings have *different lengths*, since
   that is where the bugs live.
4. Name the baseline and its cost before optimising.

Something you could actually say:

> "So I need the longest string that every one of these starts with. Anchored at the front —
> if it were 'longest common substring' this would be a much harder problem, but because it's
> a prefix, position 0 is fixed and the only thing I'm solving for is a length.
> Quick check on inputs: can one of the strings be empty? If so the answer is immediately the
> empty string, since nothing is a non-trivial prefix of `""`. And with no shared first
> character I return `""` rather than null.
> With `["flower", "flow", "flight"]` — they all start `f`, all start `fl`, then `flower` and
> `flow` want `o` but `flight` has `i`, so the answer is `"fl"`.
> The dumb version is: take the shortest string, try its whole length as a candidate prefix,
> and if that fails chop a character off and try again. That's correct but it re-reads the
> same characters over and over. Let me write it and then look at what's being repeated."

---

# 3. Clarifying Questions

Only the ones the statement genuinely leaves open:

- Can any of the strings be empty? (Yes — `0 <= strs[i].length`. Worth surfacing, because it
  is the input that breaks naive code.)
- Should the comparison be case-sensitive? (Here the alphabet is lowercase only, so it does
  not arise — but ask, because in a real-world variant it is the first thing to pin down.)
- Am I allowed to mutate or sort the input list? (It changes which alternatives are on the
  table — the sort-and-compare-endpoints trick needs a copy if mutation is forbidden.)
- Is this a one-shot call, or will I be asked this repeatedly against the same dictionary?
  (This is the question that decides whether a trie is justified. Ask it — it shows you know
  a trie is a *reuse* structure, not a one-query speedup.)

Questions **not** to ask: "what if the list is empty" (constraint says at least 1) and
"what if there's no common prefix" (the statement literally answers that).

**Which constraints actually decide the algorithm:** `strs.length <= 200` and
`strs[i].length <= 200` bound the total input at `S = 200 × 200 = 40,000` characters. That is
tiny, and it means the brute force below will comfortably pass on LeetCode — so raw speed is
*not* what is being tested here. What the constraints really tell you is that any solution
touching each character a constant number of times is `O(S) = O(40,000)`, i.e. free, so there
is no excuse for a solution that re-reads columns. The lowercase-only alphabet (σ = 26) is
what makes a trie's per-node child map cheap, if you ever wanted one.

---

# 4. What Should I Notice?

### "Prefix", not "substring"

A common **substring** problem has to consider every start position and every end position —
`O(m²)` candidate windows per string, and matching them across strings pushes you towards
suffix automata or dynamic programming. A common **prefix** has exactly one start position, so
the candidate set is just the `m + 1` prefixes of any one string, totally ordered by length.
Whenever the answer space collapses to "a single number between 0 and m", you should
immediately think: I can scan for it linearly, or binary-search it if verification is cheap.

### The answer is bounded by the shortest string

The answer can never be longer than the shortest input, and it can never be longer than
`strs[0]`. That gives you a free upper bound and, more usefully, tells you exactly where the
index-out-of-range bug will come from: comparing column `i` of `strs[0]` against a string that
has fewer than `i + 1` characters.

### "If the prefix property holds at length L, it holds at every length below L"

If all strings share the first 5 characters, they trivially share the first 4. The predicate
"is a common prefix of length L" is **monotone decreasing in L** — true, true, true, …, false,
false. Monotone predicates are exactly the shape binary search consumes, which is why binary
search on the *length* is a real (if unnecessary) alternative here. Recognising monotonicity is
a transferable habit; here it is a curiosity, but in "Koko Eating Bananas" or
"Split Array Largest Sum" it is the whole solution.

### The strings are aligned at column 0, and only at column 0

Because everything is anchored, the natural way to look at the input is not as a list of
strings but as a **ragged matrix** whose rows are the strings. The question becomes: how many
leading *columns* are constant? Once you see it as columns, the algorithm writes itself —
walk column by column, stop at the first column that is not uniform or that some row does not
reach. This reframing (row-wise → column-wise) is the entire optimisation.

### "Trie" in the topic list

A trie stores a set of strings as a tree of shared prefixes, so the longest common prefix of
the whole set is literally the path from the root down to the first node that either branches
or terminates a word. It is a beautiful fit *conceptually*, but building the trie costs a full
pass over all `S` characters plus `O(S)` node allocations — strictly more than the vertical
scan, which usually stops after a handful of columns. Take the trie hint as a signal about the
*shape* of the problem, and reach for the actual structure only if the interviewer adds
repeated queries (see sections 20 and 21).

---

# 5. Brute-Force Approach

## Intuition

The answer is one of the prefixes of the shortest string — there are only `m + 1` of them,
where `m` is that string's length. So enumerate them from longest to shortest and return the
first one that every string starts with. No cleverness at all: propose a candidate, verify it
against the whole list, shrink on failure.

Starting from the shortest string rather than `strs[0]` is a small nicety: it means the first
candidate is already length-capped correctly, and `startswith` handles every length comparison
for us so there is no manual indexing to get wrong.

## Algorithm

1. Find `shortest`, the string of minimum length in `strs`.
2. For `length` from `len(shortest)` down to `1`:
3. &nbsp;&nbsp;Let `candidate = shortest[:length]`.
4. &nbsp;&nbsp;If every string in `strs` starts with `candidate`, return `candidate`.
5. If the loop finishes without returning, no candidate of length ≥ 1 worked, so return `""`.

## Python Code

```python
from typing import List


class Solution:
    def longestCommonPrefix(self, strs: List[str]) -> str:
        shortest = min(strs, key=len)

        # Try the longest candidate prefix first and shrink until every string matches.
        for length in range(len(shortest), 0, -1):
            candidate = shortest[:length]
            if all(s.startswith(candidate) for s in strs):
                return candidate

        return ""
```

## Time Complexity

Let `n = len(strs)`, let `m = len(shortest)`, and let `L` be the length of the true answer.

`min(strs, key=len)` costs `O(n)`. The main loop runs at most `m - L` times before it
succeeds — it tries lengths `m, m-1, …, L+1` (all failing) and then `L`. Each iteration slices
a candidate of length `length` (`O(length)`) and calls `startswith` on up to `n` strings, each
of which compares up to `length` characters. So one iteration costs `O(n · length)`.

Summing over the lengths actually tried:

```
sum over length = L..m of  n · length  ≤  n · m(m+1)/2  =  O(n · m²)
```

At the constraint ceiling that is `200 × 200 × 201 / 2 ≈ 4.0 × 10⁶` character comparisons —
and because `startswith` and `all` run in C, this genuinely passes on LeetCode in a few
milliseconds. Be honest about that in the interview: the brute force here is not a TLE, it is
just wasteful.

## Space Complexity

**O(m)** auxiliary. Each iteration materialises one candidate slice of up to `m` characters;
the generator inside `all` is lazy, so nothing proportional to `n` is allocated. If we compared
by index instead of slicing, it would be `O(1)`.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is very concrete: **the same leading characters are compared over and over,
once per failed candidate length.** For `strs = ["z"*200] * 199 + ["z"*199 + "a"]`, the answer
is 199 characters long. The first candidate (length 200) compares roughly 200 characters
against each of 200 strings and fails only at the very last position of the very last string.
Then we chop one character off and do essentially the same 40,000 comparisons again. Column 0
of every string is re-read once per candidate — about 200 times.

That is the smell to name out loud: *we already learned, on the first attempt, that columns
0..198 are uniform, and we then throw that knowledge away and re-derive it.* Every failed
candidate re-verifies a prefix of the previous candidate that we had already verified.

It also degrades badly if the constraints were relaxed. With 10⁵ short strings, or 10³ strings
of length 10³, `O(n · m²)` becomes billions of comparisons while the input is still only a few
megabytes.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct kinds of repetition, and it is worth separating them:

1. **Across candidates.** Candidate length `m` and candidate length `m - 1` share their first
   `m - 1` characters. Verifying the shorter one re-checks columns we already checked. Over
   the whole run, column `i` is examined once for every candidate length greater than `i`.
2. **Within a candidate.** `all(s.startswith(candidate) for s in strs)` walks the strings in
   list order and, for each, walks the candidate front to back. So we go
   *string 0 columns 0..k*, then *string 1 columns 0..k*, then *string 2 columns 0..k* — a
   row-major traversal. But a mismatch in column 2 of string 5 invalidates every column ≥ 2
   for all strings, and row-major order finds that out only after uselessly confirming
   columns 3..k of strings 0 through 4.

The second point is the deeper one. The information we need arrives **column-first**, but we
are collecting it **row-first**.

## What information do I wish I had?

> "I wish that, the moment I discover that column `i` is not uniform, I could stop — with the
> guarantee that I never looked at any column beyond `i` in any string, and never looked at
> column `i` more than once per string."

Phrased as a target: I want the total number of character reads to be about
`n × (L + 1)` — the `L` columns that make up the answer, plus one more column that proves the
answer stops there. Nothing else needs to be read at all. In
`["flower", "flow", "flight"]` that is columns 0, 1 and 2 of three strings: nine reads, versus
the brute force's several dozen.

## What data structure or technique provides that?

No data structure at all — a **change of traversal order**. Transpose the loop nest.

Instead of *for each string, walk its characters*, do *for each column, walk the strings*.
That is the "vertical scan":

```
for i in 0, 1, 2, ...:
    take the reference character strs[0][i]
    compare it against strs[k][i] for every other k
    the moment one disagrees (or one string has no column i), the answer is columns 0..i-1
```

Why this is exactly the wish: the outer loop is over columns, so we physically cannot look at
column `i + 1` before finishing column `i`, and we exit the instant a column fails. Each
column is visited once, and within a column each string contributes exactly one character
read. Total reads: `n` per column, over `L + 1` columns.

Two guards are needed and both come straight from the constraints:

- `i == len(other)` — the other string ran out of characters. That is not a mismatch, it is a
  hard stop: a string of length `i` cannot have a common prefix longer than `i`. Checking this
  **before** `other[i]` is what prevents an `IndexError`. (This also silently handles the
  `""` input: at `i = 0`, `0 == len("")` fires immediately.)
- The outer loop being bounded by `len(strs[0])` handles the opposite case, where `strs[0]` is
  itself the shortest — the loop simply ends and we return all of `strs[0]`.

A worthwhile aside for the interview: the classical alternative is **horizontal scanning** —
keep a running `prefix`, and for each new string shrink `prefix` until the string starts with
it. That also reaches `O(S)` and is a perfectly good answer. The vertical scan is preferable
because it stops reading input as early as physically possible, whereas horizontal scanning
may consume all of `strs[0]` before ever looking at `strs[1]`.

## What complexity does that remove?

It removes the entire *candidate-shrinking* loop. There is no longer a sequence of guesses to
verify; the answer's length is discovered directly, one column at a time.

- Brute force: `O(n · m²)` — up to `m` candidates, each verified in `O(n · m)`.
- Vertical scan: `O(n · (L + 1))`, which is at worst `O(n · m)` and is bounded by the total
  input size `O(S)`.

That is a factor of `m` (up to 200 here) removed, and it comes for free — the code gets
*shorter*, not longer, and the auxiliary space drops from `O(m)` (the candidate slices) to
`O(1)` (two loop indices). This is the rare optimisation with no trade-off to negotiate.

---

# 7. Optimal Approach

## Core Idea

Treat the input as a ragged character matrix and count how many leading columns are uniform.
Use `strs[0]` as the reference row. Walk `i = 0, 1, 2, …` over its characters; for each `i`,
check every other string at position `i`. Stop at the first `i` where some string either ends
or disagrees, and return `strs[0][:i]`. If `strs[0]` is exhausted first, all of it is common,
so return it whole.

## Why This Works

Two directions:

- **The returned string really is a common prefix.** We only advance past column `i` after
  confirming that every string has a character at `i` and that it equals `strs[0][i]`. So by
  the time we return `strs[0][:i]`, columns `0 .. i-1` have all been confirmed uniform across
  all `n` strings — which is precisely the definition of a common prefix of length `i`.
- **Nothing longer is a common prefix.** We stop at the first column `i` that fails. Failure
  means either some string `strs[k]` has length exactly `i` (so no common prefix can exceed
  `i`), or `strs[k][i] != strs[0][i]` (so any common prefix of length `> i` would force those
  two characters to be equal). Either way, length `i + 1` is impossible, and since the
  predicate is monotone, so is every greater length. Hence `i` is maximal.

The two exit paths of the function correspond exactly to these two ways the answer can be
capped: capped by a disagreement (`return first[:i]`) or capped by the reference string
running out (`return first`).

## Invariant

**At the top of the outer loop with counter `i`, every string in `strs` has length at least
`i` and agrees with `strs[0]` on all of positions `0 .. i-1`.** Equivalently: `strs[0][:i]` is
a confirmed common prefix of the whole list, and no longer common prefix has been ruled in
yet.

Consequences that fall out of the invariant:

- On the mismatch path, `first[:i]` is by definition the largest confirmed prefix — no extra
  bookkeeping variable (`best`, `answer`, `count`) is needed, which is why the code has no
  accumulator.
- When the loop ends normally, `i` has reached `len(first)`, so the invariant says every
  string agrees with `first` over all of `first` — return `first` itself.
- The invariant is established trivially at `i = 0` (`strs[0][:0] == ""` is a prefix of
  everything, including `""`), which is why the empty-answer case needs no special code.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `first = strs[0]`. It is the reference row; the answer is always a prefix of it.
   (`strs` is guaranteed non-empty, so this index is safe.)
2. For `i` from `0` to `len(first) - 1`:
3. &nbsp;&nbsp;Let `ch = first[i]` — the character every other string must have at column `i`.
4. &nbsp;&nbsp;For `k` from `1` to `len(strs) - 1`:
5. &nbsp;&nbsp;&nbsp;&nbsp;Let `other = strs[k]`.
6. &nbsp;&nbsp;&nbsp;&nbsp;If `i == len(other)` — this string has no column `i` — return
   `first[:i]`.
7. &nbsp;&nbsp;&nbsp;&nbsp;If `other[i] != ch`, return `first[:i]`.
8. &nbsp;&nbsp;(Both checks pass for all `k` ⇒ column `i` is uniform; continue to `i + 1`.)
9. If the outer loop completes, every string matched `first` for all of `first`'s length, so
   return `first`.

Note that steps 6 and 7 must be in that order, or evaluated together with short-circuiting
`or`. Testing `other[i]` first raises `IndexError` on `["ab", "a"]`.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def longestCommonPrefix(self, strs: List[str]) -> str:
        first = strs[0]

        for i in range(len(first)):
            ch = first[i]
            for k in range(1, len(strs)):
                other = strs[k]
                # Either this string ran out of characters, or it disagrees at column i.
                if i == len(other) or other[i] != ch:
                    return first[:i]

        return first
```

---

# 10. Optimal Complexity

## Time Complexity

Let `n = len(strs)`, `L` = the length of the answer, `m = len(strs[0])`, and
`S = ` the total number of characters across all strings.

The outer loop body runs once per column that is fully confirmed, plus at most one more for
the column that fails. That is `L + 1` iterations at most (and exactly `L` if the loop instead
ends because `strs[0]` was exhausted). Each iteration performs at most `n - 1` length
comparisons and `n - 1` character comparisons, each `O(1)`.

So the running time is **Θ(n · (L + 1))**, which we can also bound as **O(n · m)** and as
**O(S)** — every character read is at a distinct (string, column) coordinate that is visited
at most once. The final slice `first[:i]` costs `O(L)`, which is dominated.

Concretely, at the constraint ceiling with a 199-character shared prefix across 200 strings,
that is `200 × 200 = 40,000` comparisons — about 100× less work than the brute force does on
the same input.

## Space Complexity

**O(1)** auxiliary. Two loop counters, one character, one string reference. The returned
slice is output, not auxiliary space; if you insist on counting it, it is `O(L)`. There is no
recursion, so no stack cost.

---

# 11. Why Is This Optimal?

Yes, up to constant factors, and the argument is a clean adversary argument.

Suppose an algorithm returns a prefix of length `L` without ever reading position `j` of some
string `strs[k]`, where `j < L`. Because it never read that position, an adversary can change
`strs[k][j]` to a different letter *after* the algorithm has run and the entire execution
trace would be unchanged — same reads, same comparisons, same output `L`. But on the modified
input the true answer is at most `j < L`, so the algorithm is now wrong. Therefore any correct
algorithm must read the first `L` characters of all `n` strings: **Ω(n · L)** character reads
are necessary.

The vertical scan performs `n · (L + 1)` reads at most — the mandatory `n · L`, plus one extra
column to certify that the answer stops where it does. So it is within an additive `n` of the
information-theoretic lower bound. There is no asymptotically better algorithm.

Two honest caveats worth voicing:

- The lower bound is about a *single* query. If you will answer many prefix queries against
  the same dictionary, preprocessing (a trie, a sorted array) changes the accounting entirely
  — the per-query cost can drop below `Ω(n · L)` because the `Ω` argument no longer applies to
  a query that reuses precomputed structure.
- Space cannot be improved below `O(1)`, which we already achieve, so there is no
  time/space trade-off left to negotiate. That is unusual and worth saying: on most problems
  the optimal answer costs memory, and here it costs nothing.

---

# 12. Correctness Reasoning

**Termination.** The outer loop is a bounded `range(len(first))` with no back-jumps; the inner
loop is a bounded `range(1, len(strs))`. Both are finite, and every path either returns from
inside the loops or falls through to `return first`. The function is total.

**Soundness (whatever it returns is a common prefix).** Let `r` be the returned value.

- If `r = first[:i]` from inside the loop: by the section-7 invariant, when control reached
  iteration `i` every string had length ≥ `i` and matched `first` on positions `0 .. i-1`.
  So `first[:i]` is a prefix of every string.
- If `r = first`: the outer loop completed all `len(first)` iterations, so the invariant holds
  with `i = len(first)`, meaning every string has length ≥ `len(first)` and matches `first`
  everywhere. So `first` is a prefix of every string.

**Maximality (nothing longer is a common prefix).**

- If we returned from inside the loop at column `i` because of string `strs[k]`: either
  `len(strs[k]) == i`, in which case no common prefix can have length `> i` since it would not
  fit inside `strs[k]`; or `strs[k][i] != first[i]`, in which case a common prefix of length
  `i + 1` would have to equal both `first[i]` and `strs[k][i]` at position `i` — impossible.
  Since "is a common prefix of length `t`" is monotone (true for `t` implies true for all
  smaller `t`), ruling out `i + 1` rules out everything above it.
- If we returned `first`, the answer is capped by `len(first)` because the answer must be a
  prefix of `strs[0]` itself; we returned the whole of it, so it is maximal by definition.

**No out-of-range access.** The only indexing operations are `first[i]` with
`i < len(first)` guaranteed by `range`, and `other[i]` which is guarded by the preceding
`i == len(other)` test in the same short-circuiting `or`. Python's `or` evaluates left to
right and stops at the first truthy operand, so `other[i]` is reached only when
`i != len(other)`; combined with the invariant `i <= len(other)` (we only got here because
column `i-1` succeeded for `other`), that means `i < len(other)`.

**Single-element list.** With `n = 1` the inner `range(1, 1)` is empty, so no column ever
fails, and the function returns all of `first` — which is correct, since a string is a prefix
of itself.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single string in the list | `["a"]` | Code that assumes at least two strings and returns `""`, or a loop starting at `k = 0` that compares `strs[0]` with itself pointlessly | Inner `range(1, 1)` is empty, outer loop completes, returns `first` = `"a"` |
| An empty string in the list | `["", "abc"]`, `["abc", ""]` | `IndexError` on `other[0]`, or returning `"abc"` because `""` was skipped | At `i = 0` the guard `i == len(other)` fires (or `len(first) == 0` makes the outer loop empty), returning `""` |
| `strs[0]` is the shortest | `["ab", "abc", "abcd"]` | Off-by-one that reads `first[len(first)]` | `range(len(first))` stops exactly at the end; falls through to `return first` = `"ab"` |
| `strs[0]` is the longest | `["abcd", "abc", "ab"]` | `IndexError` on `other[i]` when `other` is exhausted | The `i == len(other)` guard is evaluated *before* the indexing, returning `"ab"` |
| No shared first character | `["dog", "racecar", "car"]` | Returning `strs[0]`, or `None`, instead of `""` | Column 0 fails at `k = 1`, returns `first[:0]` = `""` |
| All strings identical | `["throne", "throne"]` | A loop bound of `len(first) - 1` that drops the final character | Every column passes, loop ends, returns the whole of `first` |
| One string is a prefix of another | `["aa", "a"]` and `["a", "aa"]` | Handling only one of the two orderings | Order-symmetric: the first case stops via the length guard at `i = 1`, the second exhausts `first` — both return `"a"` |
| Maximum constraints | 200 strings of `"z" * 200` | An `O(n · m²)` solution being noticeably slow, or quadratic string concatenation building the answer | 40,000 `O(1)` comparisons plus one final slice |

---

# 14. Dry Run the Optimal Solution

`strs = ["flower", "flow", "flight"]`, so `first = "flower"`, `n = 3`.

| i | ch = first[i] | k = 1 → `"flow"` | k = 2 → `"flight"` | column uniform? | action |
| - | ------------- | ---------------- | ------------------ | --------------- | ------ |
| 0 | `f` | len 4 > 0, `'f'` ✓ | len 6 > 0, `'f'` ✓ | yes | continue |
| 1 | `l` | `'l'` ✓ | `'l'` ✓ | yes | continue |
| 2 | `o` | `'o'` ✓ | `'i'` ✗ | no | `return first[:2]` = `"fl"` |

Nine character reads in total, and columns 3, 4, 5 of `"flower"` are never touched.

A second trace that exercises the *length* guard rather than the mismatch guard —
`strs = ["abcd", "ab"]`, `first = "abcd"`:

| i | ch = first[i] | k = 1 → `"ab"` | check that fires | action |
| - | ------------- | -------------- | ---------------- | ------ |
| 0 | `a` | `len == 2`, `i = 0` ≠ 2; `'a'` ✓ | neither | continue |
| 1 | `b` | `i = 1` ≠ 2; `'b'` ✓ | neither | continue |
| 2 | `c` | `i = 2 == len("ab")` | length guard | `return first[:2]` = `"ab"` |

Note that at `i = 2` we never evaluate `"ab"[2]`. That is the whole point of putting the
length test first in the `or`.

---

# 15. How I Would Explain This While Coding

> "Because it's a *prefix*, everything is anchored at index 0, so I'm really just asking how
> many leading columns of this ragged matrix of characters are constant. I'll use `strs[0]` as
> my reference row — the answer has to be a prefix of it anyway, so its length is a natural
> upper bound and it's safe to index because the list is guaranteed non-empty.
> Outer loop over columns of that first string, inner loop over the remaining strings. For each
> other string, two ways column `i` can fail: the string is too short to have a column `i`, or
> it has one and it disagrees. I'll test the length first and use `or` so the short-circuit
> protects the indexing — that's what keeps `["abcd", "ab"]` from throwing.
> The moment either check fires, everything before column `i` was already confirmed, so I can
> return `first[:i]` directly. No accumulator variable, no `best` tracking — the loop counter
> *is* the answer length.
> If I get all the way through the outer loop, every string matched all of `strs[0]`, so I
> return `strs[0]` whole. And the empty-string input falls out for free: if `strs[0]` is empty
> the outer loop never runs, and if some other string is empty the length guard fires at
> column 0. Time is `n` times the answer length plus one column — linear in what I actually
> have to read — and `O(1)` extra space."

---

# 16. How I Should Code It in an Interview

1. Assign `first = strs[0]` to a named variable and say why: it is the reference row *and* the
   length bound. Do not write `strs[0][i]` inline everywhere — it makes the two-loop structure
   harder to read aloud.
2. Outer loop over `range(len(first))`, not over some separately maintained counter. Letting
   `range` own the bound removes an entire class of off-by-one.
3. Inner loop from `1`, not `0`. Starting at 0 compares `strs[0]` with itself — harmless but
   it invites the reader (and you) to wonder whether a self-comparison is doing something
   meaningful.
4. Write the guard as one expression: `if i == len(other) or other[i] != ch:`. State out loud
   that the order matters.
5. `return first[:i]` immediately. Resist the urge to `break` out of the inner loop, set a
   flag, and check it after the outer loop — that version is three times as long and is where
   people put the off-by-one.
6. `return first` after both loops.

Order-of-operations traps that actually bite here:

> **Length check before the index.** `if other[i] != ch or i == len(other)` throws
> `IndexError` on `["abcd", "ab"]`. Python's `or` short-circuits left to right, so the
> length test must be the left operand. In a language without guaranteed short-circuiting you
> would need nested `if`s.

> **Return `first[:i]`, not `first[:i-1]` and not `first[:i+1]`.** At the moment the guard
> fires, columns `0 .. i-1` are confirmed and column `i` is not. Python slices are
> end-exclusive, so `first[:i]` is exactly those `i` confirmed characters. Say the sentence
> "`i` is the number of characters already confirmed" out loud once and the slice writes
> itself.

> **Do not build the answer by string concatenation** inside the loop (`answer += ch`). In
> CPython repeated `+=` on strings is quadratic in the worst case, and it forces you to track
> an accumulator that can drift out of sync with `i`. Slice once at the end.

> **Do not sort the input as a reflex.** The sort-and-compare-endpoints trick (section 21) is
> cute, but if you reach for it first you have silently made the solution `O(S log n)` and
> mutated the caller's list.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
strs = ["flower", "flow", "flight"]
Expected: "fl"
The happy path with a genuine mismatch mid-column. Catches an off-by-one in the returned
slice (a wrong bound gives "f" or "flo") and catches a reversed comparison.
```

```text
strs = ["dog", "racecar", "car"]
Expected: ""
Failure at column 0. Catches code that returns strs[0] or None when nothing matches, and
catches an outer loop that never checks column 0.
```

```text
strs = ["abcd", "ab"]
Expected: "ab"
strs[0] is longer than a later string. This is the IndexError test — it fails loudly if the
length guard is missing or is placed after the character comparison.
```

```text
strs = ["ab", "abcd"]
Expected: "ab"
The mirror image: strs[0] is the shortest, so the loop must terminate by exhausting the
reference string rather than by a guard. Catches a missing `return first` at the end.
```

```text
strs = ["", "abc"]
Expected: ""
Empty string in the list. Catches `min`/`max` reasoning that skips empty entries and any
version that assumes strs[i] has at least one character.
```

```text
strs = ["a"]
Expected: "a"
Single-element list. Catches an inner loop written as range(len(strs)) with a self-comparison
bug, and catches code that returns "" because it never found a "second" string to compare to.
```

---

# 18. Common Interview Mistakes

- **Indexing `other[i]` before checking `i < len(other)`.** The single most common crash in
  this problem, triggered by `["abcd", "ab"]`. Interviewers keep that input in their pocket.
- **Forgetting that a string can be empty.** `0 <= strs[i].length` is in the constraints, and
  `["", "abc"]` must return `""`. Solutions built around `min(strs, key=len)` usually survive
  this by accident; hand-rolled index loops often do not.
- **Returning `None` or `strs[0]` when there is no common prefix.** The contract says empty
  string.
- **Building the answer with `answer += ch` inside the loop**, which is both quadratic in the
  worst case and an extra piece of state to keep in sync with `i`.
- **Claiming `O(n)` time.** The complexity is not linear in the number of strings — it is
  `Θ(n · L)` character comparisons. Saying "`O(n)`" without saying what `n` counts is exactly
  the imprecision an interviewer probes. Define your symbols first.
- **Reaching for a trie immediately** because the topic tag says so. Building the trie costs a
  full `O(S)` pass plus node allocations, strictly more than the vertical scan, which usually
  quits after a couple of columns. A trie is the right answer to "now I'll query this
  dictionary a million times", not to "answer this once".
- **Sorting the list and returning `LCP(strs[0], strs[-1])` without justifying it.** It works
  (lexicographic order puts the two most-different strings at the ends), but if you cannot
  explain *why* in one sentence, it reads as a memorised trick — and it is asymptotically
  worse at `O(S log n)`.
- **Using `os.path.commonprefix`.** It is genuinely the right library call in production and
  the wrong answer in an interview; mention that it exists, then write the loop.

---

# 19. Pattern Recognition

## Main Pattern

**Vertical / column-wise scan across parallel sequences** — transpose the natural loop nest so
that the dimension along which you can terminate early becomes the outer loop.

## What clues should make me think of it?

- The problem anchors all inputs at a common index (a *prefix*, a *common starting point*,
  "aligned at position 0"), so there is no start position to search over.
- The answer is a single **length or count**, not a set or an arrangement.
- The property being tested is **monotone in that length**: true for every value below the
  answer, false for every value above.
- The naive loop nest visits *all* of one input before looking at the next, even though a
  failure in an early column of a later input would have invalidated the work. That mismatch
  between the order information arrives and the order you collect it in is the tell.

## When should I NOT use this pattern?

- When the match is **not anchored** — longest common *substring* or *subsequence* needs
  dynamic programming (or suffix structures), because every start position is live.
- When you will run **many queries** against the same collection. Then paying `O(S)` once to
  build a trie or a sorted array, and answering each query in `O(query length)` or
  `O(log n)`, beats re-scanning every time.
- When the strings are **not all in memory** (streamed, or on disk across machines). Vertical
  scanning requires random access to column `i` of every string simultaneously; horizontal
  scanning (fold the running prefix over the stream) is the streaming-friendly variant.
- When "common" means "shared by most", not "shared by all" — the moment the predicate is no
  longer *all rows agree*, early termination on the first disagreement is invalid and you need
  counting per column instead.

## Related pattern

**Binary search on a monotone predicate.** The observation in section 4 — that "is a common
prefix of length `L`" is true then false, with a single switch point — is the same
observation that powers "Koko Eating Bananas" (problem 12) and "Split Array Largest Sum". Here
binary search is not worth it (verification costs `O(n · L)`, so the total becomes
`O(n · m log m)` — worse than the linear scan), but recognising the monotone shape is the
transferable skill. The rule of thumb: binary-search the answer when verification is *cheap
relative to the search space*; scan it when verification cost and answer size are the same
order, as they are here.

**Trie / prefix tree** is the other neighbour: it is the data structure that makes "shared
prefix" a first-class, reusable notion instead of a one-off computation.

---

# 20. Interview Follow-Ups

**"What if you get millions of queries against a fixed dictionary?"**
Build a trie once in `O(S)` time, then any prefix question is answered by walking the tree.
For *this* query specifically — the LCP of the entire dictionary — the answer is the path from
the root down to the first node that has more than one child or that terminates a word, which
is `O(L)` per query after the build. The trie also gives you `startsWith`, autocomplete, and
LCP of arbitrary subsets, none of which the vertical scan supports.

**"What if the strings arrive as a stream and you cannot hold them all?"**
Switch to horizontal scanning: keep a running `prefix`, initialised to the first string, and
for each new arrival shrink `prefix` to its common prefix with that string. Memory is
`O(length of current prefix)`, which only ever shrinks. You can stop reading the stream
entirely the moment `prefix` becomes `""`.

**"What if the strings are spread across 100 machines?"**
The problem is a monoid fold — `lcp(a, b)` is associative with identity "any string" — so each
machine computes the LCP of its shard, and the coordinator folds the 100 short results. Only
`O(machines × prefix length)` bytes cross the network. This is the practical payoff of noticing
that adding a string can only shorten the answer.

**"Can you do it without comparing character by character?"**
Sort the array and return the LCP of the first and last elements only. In lexicographic order,
any string in the middle must share at least as much prefix with its neighbours as the two
extremes share with each other, so `LCP(sorted[0], sorted[-1])` is the LCP of the whole set.
Cost is `O(S log n)` for the sort plus `O(m)` for one comparison — asymptotically worse than
the scan, but it is a two-line solution and a nice thing to be able to justify.

**"What about the longest common suffix?"**
Reverse every string and run the same algorithm, or index from the back with
`strs[k][len(strs[k]) - 1 - i]` and guard with `i < len(strs[k])`. The reversal version costs
`O(S)` extra time and space; the back-indexing version is `O(1)` space but has an off-by-one
in the index expression that is easy to get wrong under pressure.

**"What if you also need the count of strings sharing each prefix length?"**
That is a trie with a counter per node, incremented on insert. One `O(S)` build answers all of
them; the vertical scan cannot, because it discards everything past the first failure.

---

# 21. Alternative Optimal Approach

Two are worth knowing, for different reasons.

### Binary search on the prefix length

Because "length `L` works" is monotone, binary-search `L` in `[0, min length]` and verify each
candidate against all strings.

```python
from typing import List


class Solution:
    def longestCommonPrefix(self, strs: List[str]) -> str:
        low, high = 0, min(len(s) for s in strs)

        while low < high:
            # Bias the midpoint upward so `low = mid` always makes progress.
            mid = (low + high + 1) // 2
            if self.shared(strs, mid):
                low = mid
            else:
                high = mid - 1

        return strs[0][:low]

    def shared(self, strs: List[str], length: int) -> bool:
        candidate = strs[0][:length]
        return all(s.startswith(candidate) for s in strs)
```

- Time: `O(n · m · log m)` — `log m` verifications, each `O(n · m)`. That is *worse* than the
  vertical scan's `O(n · L)`, because verification is not cheap relative to the search space.
- Space: `O(m)` for the candidate slice.

Why include it at all: it is the standard illustration of when binary-search-on-answer is the
wrong tool despite the predicate being monotone. Being able to say "the shape fits but the
arithmetic doesn't" is a better answer than either using it blindly or not seeing it. Note also
the `+ 1` in the midpoint — with `low = mid` in the true branch, an unbiased midpoint loops
forever when `high == low + 1`. That is the classic bug in this variant.

### Trie (prefix tree)

Insert every string into a trie, then walk down from the root while the path is forced.

```python
from typing import List


class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_word_end = False


class Solution:
    def longestCommonPrefix(self, strs: List[str]) -> str:
        root = TrieNode()
        for word in strs:
            node = root
            for ch in word:
                if ch not in node.children:
                    node.children[ch] = TrieNode()
                node = node.children[ch]
            node.is_word_end = True

        prefix = []
        node = root
        # Walk down while the path is forced: exactly one child and no word stops here.
        while len(node.children) == 1 and not node.is_word_end:
            ch, node = next(iter(node.children.items()))
            prefix.append(ch)

        return "".join(prefix)
```

- Time: `O(S)` to build plus `O(L)` to walk — asymptotically the same class as the vertical
  scan, but with a much larger constant (a node object and a dict per character) and it always
  reads *all* `S` characters, whereas the scan reads only `n · (L + 1)`.
- Space: `O(S)` nodes, versus `O(1)`.

The `is_word_end` check is the subtle part and the reason this is worth writing out: without
it, `["ab", "abc"]` walks past `b` (the node for `"ab"` has exactly one child, `c`) and wrongly
returns `"abc"`. A string ending at a node caps the prefix even when the path continues.

**Verdict:** for a single query the vertical scan wins on every axis — fewer reads, `O(1)`
space, ten lines. The trie is the right answer only when the same dictionary is queried
repeatedly, which is exactly the follow-up in section 20. The binary search is worth knowing
as a negative example.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Vertical (column-wise) scan over the strings, using `strs[0]` as the reference row
**Brute Force:** Try every prefix of the shortest string from longest to shortest, verify each
against all strings with `startswith`
**Brute Time:** O(n · m²) — up to `m` candidates, each verified in O(n · m)
**Bottleneck:** Each failed candidate re-verifies the prefix that the previous candidate had
already confirmed; the loop nest collects information row-first when it arrives column-first
**Key Insight:** "Prefix" anchors every string at index 0, so the input is a ragged matrix and
the answer is just the number of uniform leading **columns** — transpose the loops and stop at
the first bad column
**Optimal Algorithm:** For `i` in `range(len(strs[0]))`, check `strs[k][i]` for all `k ≥ 1`;
return `strs[0][:i]` on the first string that ends or disagrees; return `strs[0]` if the loop
completes
**Optimal Time:** Θ(n · (L + 1)), bounded by O(S) — matches the Ω(n · L) lower bound
**Optimal Space:** O(1) auxiliary
**Invariant:** At the top of column `i`, every string has length ≥ `i` and agrees with
`strs[0]` on positions `0 … i-1`, so `strs[0][:i]` is a confirmed common prefix
**Main Edge Case:** `["abcd", "ab"]` — a later string ends before `strs[0]` does; also
`["", "abc"]`, where an empty string forces `""`
**Main Coding Trap:** Write the guard as `i == len(other) or other[i] != ch` — the length test
must come first so short-circuiting prevents the `IndexError`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — there are no source directories and
no Python, notebook or other implementation files. A search by problem title
("Longest Common Prefix"), by LeetCode slug (`longest-common-prefix`), by normalised filename
(`026_longest_common_prefix`, `longest_common_prefix`, `lcp`) and by folder name found nothing.

If an implementation shows up here later, the four things to check it against are: (a) does it
guard `i == len(other)` **before** indexing `other[i]`, or otherwise avoid the `IndexError` on
`["abcd", "ab"]`; (b) does it return `""` — not `None`, not `strs[0]` — when column 0 already
disagrees; (c) does it survive an empty string inside the list; and (d) does it avoid
`answer += ch` accumulation, which is quadratic in CPython and duplicates state that the loop
counter already carries.
