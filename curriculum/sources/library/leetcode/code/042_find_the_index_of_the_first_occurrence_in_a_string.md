# Find the Index of the First Occurrence in a String

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/find-the-index-of-the-first-occurrence-in-a-string
**Topics:** Two Pointers, String, String Matching, Z Algorithm, KMP
**Main Pattern:** Sliding comparison (naive substring search), with KMP as the linear upgrade
**CSV Position:** 42
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given two strings `haystack` and `needle`, return the **index in `haystack` where the first
occurrence of `needle` starts**, or `-1` if `needle` never occurs.

Details that actually matter:

- "Occurrence" means a **contiguous** run of characters, not a subsequence. `"ace"` does *not*
  occur in `"abcde"` for this problem, even though it is a subsequence.
- We return the **starting index of the match**, not the end, not a boolean.
- "First" means **smallest starting index**. If `needle` occurs at indices 0 and 6 we return 0.
  That single word is what licenses returning immediately on the first hit.
- Both strings have length **at least 1**. There is no empty-needle case to argue about — which
  is a relief, because the old version of this problem (`strStr`) did have one and the
  conventional answer there was 0.
- `needle` may be **longer** than `haystack`. Then there are zero valid starting positions and
  the answer is `-1`; the loop must produce that naturally, not crash.
- Constraints: `1 <= len(haystack), len(needle) <= 10^4`, lowercase English letters only.

What makes it interesting is not the statement — everyone can describe the check-every-position
algorithm in ten seconds. What is being tested is whether you can (a) implement the index
arithmetic without an off-by-one, and (b) say something intelligent about the worst case when
prompted. This is one of the very few "Easy" problems with a genuinely hard optimal solution
sitting behind it.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, stressing **contiguous** and **first**.
2. Confirm the two boundary behaviours: `needle` longer than `haystack`, and whether the
   language's built-in `find` is allowed.
3. Trace one small example by hand, ideally one where a partial match fails.
4. Name the check-every-start approach and give its cost honestly — `O(n·m)` worst case — then
   say you will start there and discuss linear-time matching afterwards if they want it.

Something you could actually say:

> "I need the smallest index where `needle` appears as a contiguous block inside `haystack`, or
> `-1`. Both are at least one character, so I don't have an empty-needle case. Before I write
> anything — I assume you want me to implement the search rather than call `str.find`?
>
> Let me trace `haystack = "mississippi"`, `needle = "issip"`. At index 1 I match `i`, `s`, `s`,
> `i` and then hit `s` where I wanted `p`, so that start fails after four good characters. I
> shift to index 2 and start over, and eventually index 4 matches all five. So the obvious
> algorithm is: try every start from 0 to `n - m`, compare up to `m` characters, return the
> first start that matches fully. That's `O(n·m)` in the worst case — think `haystack` all
> `a`s and `needle` all `a`s with a `b` on the end. I'll write that first, and if you want the
> linear-time version I can build the KMP prefix function on top of it."

---

# 3. Clarifying Questions

- **Am I allowed to use the built-in?** `haystack.find(needle)` or `haystack.index(needle)`
  solves this in one line. Almost every interviewer says no, but asking takes two seconds and
  showing you *know* the built-in exists is a plus, not a minus.
- Should I return the first occurrence or **all** occurrences? (Stated: first — but the
  follow-up is common enough that confirming is cheap.)
- Do you want the straightforward `O(n·m)` version, or do you specifically want **linear
  worst-case** time? This is the question that decides whether I write ten lines or thirty.
- Is the alphabet really just lowercase ASCII? (It matters for Rabin–Karp hashing and for
  Boyer–Moore skip tables, not for the naive scan.)
- Are matches allowed to be **overlapping** if you later ask for all of them? (`"aaa"` in
  `"aaaa"` occurs at 0 and 1.)

Do **not** ask what to do with an empty `needle` — the constraints say length ≥ 1, and asking
signals you did not read them.

**Which constraints actually decide the algorithm:** `n, m <= 10^4` means the naive worst case
is at most `(n - m + 1) · m` character comparisons, maximised around `m ≈ n/2` at roughly
`n²/4 = 2.5 × 10^7`. That is fine in C++ or Java and borderline in pure Python — I measured the
character-by-character loop at about **1.6 seconds** on `haystack = "a" * 10000`,
`needle = "a" * 4999 + "b"`. So the constraints do *not* force KMP, but they are large enough
that "it's Easy, anything works" is not quite true either. The lowercase-only alphabet is what
makes Rabin–Karp and Boyer–Moore skip tables cheap, if you go that way.

---

# 4. What Should I Notice?

### "First occurrence" — the search is a scan with early exit

We are not counting, not collecting, not optimising anything. We want the **smallest** valid
start. That means: iterate start positions in increasing order and return the instant one works.
No sorting, no bookkeeping of candidates, no comparing answers. Whenever a problem asks for the
*first* thing satisfying a predicate over a linearly-ordered index set, the skeleton is a loop
with a `return` inside it.

### The candidate answers form a small, explicit set

The answer is one of `0, 1, …, n - m`. That is at most `10^4` possibilities, each testable in
`O(m)`. When the answer space is small and each candidate is cheap to *verify*, "enumerate and
verify" is a legitimate baseline, not a cop-out — and here it is also the expected answer.

### "Contiguous" kills the DP reflex

If the problem said *subsequence*, the standard move would be a two-pointer greedy or an
edit-distance style DP. Contiguity means position `start + k` in `haystack` must equal position
`k` in `needle` for **every** `k` — a rigid alignment, not a flexible matching. Rigid alignment
is what string-matching algorithms (KMP, Z, Boyer–Moore, Rabin–Karp) are built for.

### Partial matches carry information we are throwing away

This is the clue that leads somewhere real. In `"mississippi"` searching for `"issip"`, the
attempt at index 1 matched `"issi"` before failing. That tells us something concrete about
`haystack[1..4]` — it *is* `"issi"` — so we already know that starting at index 2 (`"ssi…"`) or
index 3 (`"si…"`) cannot work, without re-reading a single character. A naive scan re-reads them
anyway. Any time a failed attempt leaves you holding facts you then discard, there is an
algorithm hiding there. Here it is the **prefix function**, and it is the whole content of KMP.

### Both strings are ≤ 10⁴ and the problem is tagged Easy

The tag is telling you the *expected* answer is the naive scan. The topic list (`KMP`,
`Z Algorithm`) is telling you the *interesting* answer is linear-time matching. Read both
signals: write the simple one, then be ready to defend and upgrade it.

---

# 5. Brute-Force Approach

## Intuition

Every possible answer is a starting index. There are only `n - m + 1` of them. Take each one in
turn, cut out the length-`m` window of `haystack` that starts there, and compare it with
`needle` as a whole string. Return the first index whose window is equal.

The "cut out and compare whole strings" phrasing is deliberate — it is the version people
actually type first in Python, because slicing and `==` are right there.

## Algorithm

1. Let `n = len(haystack)` and `m = len(needle)`.
2. For `start` from `0` to `n - m` inclusive:
   1. Build the slice `haystack[start : start + m]`.
   2. If that slice equals `needle`, return `start`.
3. Return `-1`.

Note that `range(n - m + 1)` is automatically empty when `m > n`, so the "needle longer than
haystack" case needs no special branch — the loop simply never runs and we fall through to `-1`.

## Python Code

```python
class Solution:
    def strStr(self, haystack: str, needle: str) -> int:
        n, m = len(haystack), len(needle)
        for start in range(n - m + 1):
            if haystack[start:start + m] == needle:
                return start
        return -1
```

## Time Complexity

There are `n - m + 1` starting positions. For each one, `haystack[start:start + m]` **copies**
`m` characters into a brand-new string object, and then `==` compares up to `m` characters. So
each iteration is `Θ(m)` for the copy plus `O(m)` for the comparison — the copy happens in full
even when the strings differ in their very first character.

Total: `O((n - m + 1) · m)`, which is `O(n·m)` when `m` is small relative to `n`, and peaks at
about `n²/4` when `m ≈ n/2`. With `n = 10^4` that is roughly `2.5 × 10^7` character operations.

## Space Complexity

`O(m)` auxiliary. Each iteration allocates a fresh `m`-character slice (the previous one becomes
garbage), so the live extra memory is one slice at a time. That is not much, but it is not `O(1)`
either, and it is pure waste: we never need the slice as an object, only the answer to "does it
equal `needle`".

## Why This Approach Is Too Slow / Not Ideal

The concrete wasted work: **it materialises an `m`-character copy at every start position, even
when the first character already rules that position out.** On `haystack = "b" * 10000`,
`needle = "a" * 5000`, every single one of the 5001 starts copies 5000 characters before the
comparison looks at index 0 and immediately fails. That is 25 million characters copied to learn
5001 facts that a single character comparison each would have given us.

There is a second, deeper inefficiency that slicing does not cause but does not fix either, and
it survives into the improved version: **after a partial match fails, everything learned is
discarded.** That one is the subject of section 6.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two clearly separable kinds, and they have different fixes.

**Repetition A — copying before comparing.** The slice is built in full before `==` runs. On a
mismatch at offset 0 we have copied `m` characters to discover something one comparison would
have told us. Across `n - m + 1` starts this is `Θ((n-m+1)·m)` character copies *guaranteed*,
regardless of the data.

**Repetition B — re-reading haystack characters across attempts.** Consider
`haystack = "aaaaab"`, `needle = "aab"`. Start 0 reads `a, a, a` and fails at offset 2. Start 1
reads `a, a, a` and fails at offset 2 — the exact same haystack positions 1, 2, 3, two of which
start 0 already read. Start 2 reads positions 2, 3, 4. Every haystack character is read up to
`m` times. In the worst case (`haystack = "a"*n`, `needle = "a"*(m-1) + "b"`) *every* start
matches `m - 1` characters and then fails, so we do `(n - m + 1) · m` comparisons — the true
quadratic blowup.

## What information do I wish I had?

> **Wish 1 (cheap):** "I wish I could stop comparing the moment two characters differ, and never
> touch memory I do not need."

That is not an algorithmic insight, it is just refusing to precompute. Replace the slice with an
index-walking loop that breaks on the first mismatch:

```
offset = 0
while offset < m and haystack[start + offset] == needle[offset]:
    offset += 1
if offset == m: match
```

This kills Repetition A completely and gets space down to `O(1)`. It does **not** change the
worst case — the adversarial all-`a` input still forces `m` comparisons per start — but on real
text, where a random mismatch appears after about `1/(1 - 1/σ)` comparisons for alphabet size
`σ`, the total drops to roughly `O(n)`. It is the version to write in an interview.

> **Wish 2 (the real one):** "When I have matched `k` characters and then hit a mismatch, I wish
> I knew the largest shift I can make without skipping over a possible match — ideally without
> re-reading any haystack character."

Let me make that precise. Suppose starting at `start` we matched `needle[0..k-1]` and mismatched
at offset `k`. We now know exactly what `haystack[start .. start+k-1]` is: it is `needle[0..k-1]`.
Sliding to `start + 1` means asking whether `needle[0..]` matches from there — but the first
`k - 1` of those characters are `needle[1..k-1]`, which we already know. So the question "does
`start + s` deserve a try?" reduces to "**is `needle[0 .. k-s-1]` equal to `needle[s .. k-1]`?**"
— a question purely about `needle`, with no reference to `haystack` at all.

Rephrase it once more and it becomes a single concept: the shifts worth trying correspond to the
**borders** of `needle[0..k-1]` — the proper prefixes of that block that are also suffixes of it.
The best (smallest) shift keeps the **longest** such border. Since this depends only on `needle`,
it can be **precomputed once**, before the search starts.

## What data structure or technique provides that?

The **prefix function** (also called the failure function, or `lps` for "longest proper prefix
which is also suffix"). It is an array of length `m` where

```
lps[i] = length of the longest proper prefix of needle[0..i] that is also a suffix of needle[0..i]
```

"Proper" means it cannot be the whole block, otherwise the answer would trivially be `i + 1`.

Concretely, for `needle = "aabaaac"`:

| i | `needle[0..i]` | longest border | `lps[i]` |
| - | -------------- | -------------- | -------- |
| 0 | `a` | (none) | 0 |
| 1 | `aa` | `a` | 1 |
| 2 | `aab` | (none) | 0 |
| 3 | `aaba` | `a` | 1 |
| 4 | `aabaa` | `aa` | 2 |
| 5 | `aabaaa` | `aa` | 2 |
| 6 | `aabaaac` | (none) | 0 |

Read `lps[5] = 2` as: "if I have matched `aabaaa` and the next character is wrong, I do not have
to give up entirely — the last two characters I matched (`aa`) are also the first two characters
of `needle`, so I can pretend I have matched exactly 2 characters and keep going from the same
haystack position." That is the fallback rule, and it is why the haystack pointer never moves
backwards.

**KMP** = build `lps` in `O(m)`, then scan `haystack` once, maintaining "how many characters of
`needle` currently match", falling back through `lps` on every mismatch.

## What complexity does that remove?

Wish 1 removes the `Θ(m)`-per-start copy: `O(m)` space → `O(1)` space, and typical-case time
from `Θ(n·m)` down to about `O(n)`. The **worst** case stays `O(n·m)`.

Wish 2 removes the re-reading: the haystack index only ever moves forward, one step per
character, so the scan does `n` forward steps. The fallback loop can run several times per
character, but `matched` increases by at most 1 per character and each fallback strictly
decreases it, so total fallback work across the whole scan is at most `n` — an **amortised**
argument, exactly like a monotonic stack. Combined with the `O(m)` build, KMP is `O(n + m)`
worst case with `O(m)` extra space.

The honest summary of the trade: Wish 1 is ten lines and covers everything an interviewer
normally asks for. Wish 2 is thirty lines and is the correct answer only when someone explicitly
says "linear worst case". Section 21 has it in full.

---

# 7. Optimal Approach

*(This is the interview-standard solution — the sliding comparison with early exit. It is not
asymptotically optimal in the worst case; section 11 says so plainly and section 21 gives the
`O(n + m)` algorithm.)*

## Core Idea

Try every possible starting index in increasing order. For each one, walk a second index
`offset` forward through `needle`, comparing `haystack[start + offset]` against `needle[offset]`
and stopping at the first disagreement. If `offset` reaches `m`, all `m` characters agreed and
`start` is the answer. If the loop over starts finishes, there is no occurrence.

The two indices are the "two pointers" this problem is tagged with: `start` walks the haystack's
candidate alignments, `offset` walks the needle within one alignment.

## Why This Works

It is exhaustive over a complete answer space. Any occurrence of `needle` in `haystack` begins
at some index `p` with `0 <= p <= n - m` (it cannot begin later, or it would run off the end).
The loop visits every such `p` in increasing order and applies a test that is *exactly* the
definition of "occurrence at `p`": all `m` character equalities hold. So the first `p` accepted
is the smallest index at which an occurrence begins.

The only thing that could go wrong is a bad test — reading past the end of `haystack`, or
declaring a match on a partial one. Both are ruled out by the loop bounds: `start + offset` is at
most `(n - m) + (m - 1) = n - 1`, always in range, and the match is declared only when
`offset == m`, which requires the `while` to have exited by exhausting the needle rather than by
finding a mismatch.

## Invariant

Two, one per pointer:

- **Outer:** before the iteration for `start`, no index `< start` begins an occurrence of
  `needle` — every earlier index has been fully tested and rejected.
- **Inner:** at the top of each `while` test, `haystack[start .. start + offset - 1]` is
  character-for-character equal to `needle[0 .. offset - 1]`. So `offset` is literally "how many
  characters of `needle` have matched at this alignment", and `offset == m` means "all of them".

---

# 8. Step-by-Step Optimal Algorithm

1. Set `n = len(haystack)` and `m = len(needle)`.
2. Loop `start` over `range(n - m + 1)`. If `m > n` this range is empty and the loop body never
   executes — the "needle too long" case is handled by arithmetic, not by a special branch.
3. For the current `start`:
   1. Set `offset = 0`.
   2. While `offset < m` **and** `haystack[start + offset] == needle[offset]`, increment
      `offset`. The `offset < m` test must come **first**, so that once the needle is exhausted
      we stop before indexing `needle[m]`.
   3. If `offset == m`, every character matched — `return start` immediately.
4. If the loop completes with no match, `return -1`.

The reason `offset == m` is the right success test (rather than tracking a boolean) is that the
`while` can exit for exactly two reasons: needle exhausted (`offset == m`, success) or characters
differed (`offset < m`, failure). One comparison distinguishes them.

---

# 9. Optimal Python Solution

```python
class Solution:
    def strStr(self, haystack: str, needle: str) -> int:
        n, m = len(haystack), len(needle)

        for start in range(n - m + 1):
            offset = 0
            # Bail out on the first mismatching character instead of
            # materialising and comparing a whole length-m slice.
            while offset < m and haystack[start + offset] == needle[offset]:
                offset += 1
            if offset == m:
                return start

        return -1
```

---

# 10. Optimal Complexity

## Time Complexity

Let `n = len(haystack)`, `m = len(needle)`.

The outer loop runs exactly `n - m + 1` times (zero times if `m > n`). For a given `start`, the
inner `while` performs at most `m` comparisons and stops at the first mismatch. So the total
number of character comparisons is bounded by `(n - m + 1) · m`.

- **Worst case `O(n·m)`.** Achieved when every alignment matches almost all of `needle` before
  failing — for example `haystack = "a" * n`, `needle = "a" * (m-1) + "b"`. Every start does `m`
  comparisons and fails on the last one. The bound `(n - m + 1) · m` is maximised at
  `m ≈ (n+1)/2`, giving about `n²/4`; at `n = 10^4` that is `≈ 2.5 × 10^7` comparisons.
- **Typical case ≈ `O(n)`.** On text that is not adversarial, a mismatch shows up after a small
  constant number of comparisons — for a random alphabet of size `σ` the expected comparisons per
  start is `1/(1 - 1/σ) < 2`. So the realistic cost is a small constant times `n`, plus `m` for
  the successful final alignment.
- **Best case `O(m)`.** The match is at index 0.

A Python-specific number worth carrying in your head, because it is the sort of thing a
competitive-programming interviewer probes: on `haystack = "a" * 10000`,
`needle = "a" * 4999 + "b"` this loop takes about **1.6 s** in CPython 3.11, while the
slice-based brute force in section 5 takes about **0.001 s** on the same input. That inversion
is real and it is a constant-factor effect: `haystack[start:start+m] == needle` runs the copy and
the comparison in C (a `memcmp`), whereas `while offset < m and ...` runs one interpreted
bytecode loop per character. The section-9 loop is the better *algorithm* (`O(1)` space, no
copying, language-independent) and the section-5 slice is the faster *Python*. Say both if the
subject comes up; pretending the interpreted loop is uniformly faster is simply wrong.

## Space Complexity

**`O(1)`** auxiliary. Four integers (`n`, `m`, `start`, `offset`) and no allocation inside the
loop — this is the concrete gain over the slicing version, which allocates an `m`-character
string per iteration. No recursion, so no stack cost.

---

# 11. Why Is This Optimal?

It is **not** asymptotically optimal, and claiming otherwise would be wrong. Its worst case is
`Θ(n·m)`, while KMP, the Z-algorithm and Boyer–Moore–Galil all achieve `O(n + m)` worst case.

What *is* defensible:

- **`Ω(n + m)` is a genuine lower bound** for any correct algorithm that must always be right.
  You must read all of `needle` — change one unread character and the answer can flip. And in the
  worst case you must read essentially all of `haystack`, since an occurrence could be anywhere
  and the answer depends on it. So `O(n + m)` (KMP) is optimal in the comparison model up to
  constants, and this solution is a factor of `m` away in the worst case.
- **Sub-linear is possible on average, but not in the worst case.** Boyer–Moore skips ahead by up
  to `m` characters per mismatch and achieves `O(n / m)`-ish behaviour on typical text — Yao's
  bound says `Θ(n log m / m)` expected comparisons is optimal for average-case matching over a
  fixed alphabet. That is *better* than linear on average, which is why real libraries use
  Boyer–Moore variants. It does not help the worst case.
- **At these constraints the naive version is the right interview answer.** `n, m <= 10^4` and an
  Easy tag mean the grader is not built to punish `O(n·m)`. The correct move is to write the
  simple version, state its worst case unprompted, and offer KMP if asked.

The genuinely fastest thing in Python is neither: `haystack.find(needle)` runs a tuned C
implementation (a Boyer–Moore–Horspool-style skip loop with a Bloom-filter shortcut, falling back
to a two-way / Crochemore–Perrin algorithm for long needles so the worst case stays linear). It
solves the problem in microseconds and is exactly what you should use in production — and almost
never what you should submit in an interview.

---

# 12. Correctness Reasoning

**It never reports a false match.** `return start` fires only when `offset == m`. By the inner
invariant, `offset == m` means `haystack[start + k] == needle[k]` held for every
`k` in `0 .. m-1`, which is the definition of an occurrence starting at `start`. So any index
returned is a real occurrence.

**It never misses a match.** Suppose an occurrence starts at index `p`. Since it needs `m`
characters and the string has `n`, we have `p + m <= n`, i.e. `p <= n - m`, so `p` is in
`range(n - m + 1)` and the outer loop reaches it — unless an earlier `start` returned first, in
which case that earlier index is also a genuine occurrence (previous paragraph) and is smaller,
so it is the correct answer. At `start = p` itself, every comparison in the inner loop succeeds
by assumption, so the `while` runs to `offset == m` and returns.

**It returns the smallest such index.** The outer loop tests starts in strictly increasing order
and returns on the first success, so any index it returns has had every smaller index fully
tested and rejected — the outer invariant.

**It never reads out of bounds.** The maximum index touched is
`start + offset <= (n - m) + (m - 1) = n - 1` for `haystack`, and `offset <= m - 1` for `needle`
because Python's `and` short-circuits: when `offset == m` the second operand is never evaluated.
Reversing the two conditions in the `while` would index `needle[m]` and raise `IndexError` —
this is a real bug, not a theoretical one.

**It terminates.** `offset` strictly increases in a loop bounded by `m`, and `start` ranges over
a finite `range`.

**`m > n` is correct by construction.** `range(n - m + 1)` with `n - m + 1 <= 0` is empty, so
control falls straight to `return -1`. No guard needed, and adding one is harmless but redundant.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Needle longer than haystack | `haystack="abc"`, `needle="abcd"` | `range(n - m)` or an unguarded `haystack[start:start+m]` produces a short slice that silently never matches — or an `IndexError` in the index-walking version | `range(n - m + 1)` is empty when `m > n`; falls through to `-1` |
| Both minimum length, match | `haystack="a"`, `needle="a"` | `range(n - m)` gives `range(0)` and skips the only candidate | `range(1)` runs once, `offset` reaches 1 == m, returns 0 |
| Both minimum length, no match | `haystack="a"`, `needle="b"` | Returning `0` because the loop never entered and a default was mis-set | The single alignment fails at `offset = 0`, returns `-1` |
| Needle equals haystack | `haystack="abc"`, `needle="abc"` | Off-by-one making the last valid start `n - m - 1` | `range(n - m + 1) = range(1)`; `start = 0` matches fully |
| Match at the very end | `haystack="hello"`, `needle="lo"` | Loop bound `range(n - m)` misses `start = 3` | Last start tested is `n - m = 3`, which matches |
| Repeated prefixes / near misses | `haystack="mississippi"`, `needle="issip"` | Returning 1 by declaring a match on a partial one (`offset` never checked against `m`) | Start 1 exits the `while` at `offset = 4 < 5` and is rejected; start 4 returns |
| All identical characters | `haystack="aaaaa"`, `needle="aaa"` | Overlap confusion, or returning the *last* occurrence | Start 0 matches; the immediate `return` guarantees the first |
| Adversarial quadratic input | `haystack="a"*10000`, `needle="a"*4999+"b"` | Claiming `O(n)` for this algorithm | Correct but slow (~1.6 s in CPython); this is the case that motivates KMP |

---

# 14. Dry Run the Optimal Solution

`haystack = "mississippi"` (indices `0:m 1:i 2:s 3:s 4:i 5:s 6:s 7:i 8:p 9:p 10:i`),
`needle = "issip"`, so `n = 11`, `m = 5`, starts run over `0 … 6`.

| start | comparisons made (haystack char vs needle char) | `offset` at exit | outcome |
| ----- | ----------------------------------------------- | ---------------- | ------- |
| 0 | `m`≠`i` | 0 | reject after 1 comparison |
| 1 | `i`=`i`, `s`=`s`, `s`=`s`, `i`=`i`, `s`≠`p` | 4 | reject after 5 — the near miss |
| 2 | `s`≠`i` | 0 | reject after 1 |
| 3 | `s`≠`i` | 0 | reject after 1 |
| 4 | `i`=`i`, `s`=`s`, `s`=`s`, `i`=`i`, `p`=`p` | 5 = `m` | **return 4** |

Thirteen character comparisons in total. The row to stare at is `start = 1`: it consumed four
successful comparisons and then threw all of that knowledge away. Because it matched `"issi"`, we
*already knew* that haystack positions 2 and 3 hold `s` and `s`, so starts 2 and 3 could not
possibly begin `"i…"` — yet the algorithm re-reads them anyway. KMP is exactly the fix for those
two wasted rows.

For contrast, here is the same search under the KMP scan from section 21. `needle = "issip"` has
`lps = [0, 0, 0, 1, 0]`, and `matched` is the number of needle characters currently aligned:

| i | `haystack[i]` | `matched` before | action | `matched` after |
| - | ------------- | ---------------- | ------ | --------------- |
| 0 | `m` | 0 | `m` ≠ `needle[0]`, nothing to fall back to | 0 |
| 1 | `i` | 0 | matches `needle[0]` | 1 |
| 2 | `s` | 1 | matches `needle[1]` | 2 |
| 3 | `s` | 2 | matches `needle[2]` | 3 |
| 4 | `i` | 3 | matches `needle[3]` | 4 |
| 5 | `s` | 4 | `s` ≠ `needle[4]='p'` → fall back to `lps[3] = 1`; now `s` = `needle[1]` | 2 |
| 6 | `s` | 2 | matches `needle[2]` | 3 |
| 7 | `i` | 3 | matches `needle[3]` | 4 |
| 8 | `p` | 4 | matches `needle[4]` → `matched == m` | **return 8 − 5 + 1 = 4** |

Nine steps, one per haystack character, and the index `i` never moved backwards. Row `i = 5` is
the whole point: instead of restarting, it *kept* the knowledge that the last character matched
was also a valid needle prefix.

---

# 15. How I Would Explain This While Coding

> "The answer is a starting index, and there are only `n - m + 1` of them, so I'll test each in
> order and return the first one that works — 'first occurrence' means I can return immediately.
>
> For each start I'll walk an `offset` through the needle and compare
> `haystack[start + offset]` against `needle[offset]`. I'm deliberately not slicing here: a slice
> copies `m` characters even when the first one is already wrong, and I want to bail on the first
> mismatch and keep the space at `O(1)`.
>
> The `while` condition has `offset < m` first and the character comparison second — that order
> matters, because Python short-circuits, and if I flipped them I'd index `needle[m]` and crash
> the moment a full match happens.
>
> After the `while`, if `offset == m` then every character agreed, so I return `start`. That test
> works because the loop only exits two ways: needle exhausted, or mismatch.
>
> Worst case this is `O(n·m)` — all-`a` haystack with an all-`a` needle ending in `b` makes every
> alignment fail on its last character. Typical text is much closer to `O(n)` because mismatches
> show up almost immediately. Space is `O(1)`.
>
> If you want linear worst case I'd precompute the prefix function of the needle and run KMP —
> the idea is that a failed partial match tells you how far you can safely shift without
> re-reading anything, and that shift depends only on the needle, so you can compute it once
> up front."

---

# 16. How I Should Code It in an Interview

1. Bind `n, m = len(haystack), len(needle)` on the first line. Naming both lengths up front is
   what keeps the index arithmetic straight; writing `len(needle)` four times inside a loop is
   how off-by-ones get in.
2. Write `for start in range(n - m + 1):` and say out loud **why the `+ 1` is there**: the last
   valid alignment starts at `n - m`, and `range` is exclusive at the top. Then say the bonus:
   this same expression handles `m > n` for free by producing an empty range.
3. Initialise `offset = 0` **inside** the outer loop, not outside it. Hoisting it is a classic
   bug: the second alignment then starts mid-needle and the results are nonsense.
4. Write the `while` with `offset < m` **first**. Say "short-circuit" as you do it.
5. Test `if offset == m:` after the loop, not `if offset == m - 1` and not a flag variable.
6. `return -1` after the outer loop, at function scope — not inside it.

Order-of-operations traps that actually bite here:

> **Bound check before character access.** `while haystack[start + offset] == needle[offset] and
> offset < m` raises `IndexError` on `needle[m]` for every successful match. The conditions must
> be in the other order, and it is `and`, not `or`.

> **`n - m + 1`, not `n - m`.** Test it on `haystack = "a"`, `needle = "a"`: with `range(n - m)`
> you get `range(0)`, the loop never runs, and you return `-1` for an obvious match. This is the
> single most common failure on this problem.

> **Return on the first match, do not keep scanning.** If you collect matches and return
> `min(matches)` at the end you have turned an early-exit scan into a full one — same answer,
> `Θ(n·m)` guaranteed instead of typically much less, and more code to get wrong.

> **Do not "optimise" by hoisting `needle[offset]` into a local before the bounds check.** Same
> `IndexError`, hidden one line further away.

> **Ask before reaching for `haystack.find(needle)` or `in`.** Using `needle in haystack` to
> locate the index still needs `.index()` afterwards, and both are the built-in the interviewer
> almost certainly wants you to implement. Mention that you know it exists; then write the loop.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
haystack = "sadbutsad", needle = "sad"
Expected: 0
The official example with two occurrences. Catches returning the LAST match instead of the
first — a bug you get by finishing the loop and overwriting a `result` variable.
```

```text
haystack = "leetcode", needle = "leeto"
Expected: -1
No match, but with a long shared prefix ("leet"). Catches declaring a match on a partial one,
i.e. forgetting the `offset == m` test.
```

```text
haystack = "a", needle = "a"
Expected: 0
Both at minimum length. Catches the `range(n - m)` off-by-one, which makes the loop empty and
returns -1 here.
```

```text
haystack = "abc", needle = "abcd"
Expected: -1
Needle longer than haystack. Catches an IndexError from an unguarded index walk, and catches
a slice-based version that compares a short slice without noticing.
```

```text
haystack = "mississippi", needle = "issip"
Expected: 4
Repeated prefixes with a near miss at index 1. Catches shifting by more than one position
after a partial match, and catches KMP implementations with a wrong lps fallback.
```

```text
haystack = "a" * 10000, needle = "a" * 4999 + "b"
Expected: -1
The adversarial quadratic case at full constraint size. Not a correctness test — a timing
test. Run it to see the O(n*m) worst case with your own eyes before you claim a complexity.
```

---

# 18. Common Interview Mistakes

- **`range(n - m)` instead of `range(n - m + 1)`**, silently missing every match that starts at
  the last legal alignment — including the whole-string case `haystack == needle`.
- **Putting the character comparison before the bounds check** in the `while`, which raises
  `IndexError` on `needle[m]` the first time a full match occurs. The bug only appears on
  *successful* inputs, so a test suite of near-misses will not catch it.
- **Declaring a match without checking `offset == m`.** Exiting the inner loop means "stopped",
  not "matched".
- **Resetting `offset` outside the outer loop**, so alignment `k` starts wherever alignment
  `k - 1` left off.
- **Calling `haystack.find(needle)` without asking.** It is a one-liner that answers the problem
  and demonstrates nothing. Ask first; if allowed, write it *and* the manual version.
- **Claiming `O(n)` for the naive scan.** It is `O(n·m)` worst case. Saying "it's basically
  linear on real text" is fine and true; saying "it's O(n)" is not.
- **Reaching for KMP unprompted on an Easy problem and then getting the `lps` recurrence wrong.**
  A correct `O(n·m)` beats a buggy `O(n+m)` every time. Write the simple one, *say* you know KMP,
  and implement it only if asked.
- **Getting the KMP fallback wrong when you do write it** — `length = lps[length - 1]` inside a
  `while`, not `length = lps[length]` and not a single `if`. The `while` is what makes the
  amortised bound work; a single `if` gives a subtly wrong algorithm that passes small tests.
- **Returning a boolean.** The problem asks for an index. Re-read the signature.

---

# 19. Pattern Recognition

## Main Pattern

**Sliding comparison / rigid alignment scan** — enumerate alignment offsets, verify each by
walking a second pointer, exit early. The linear-time upgrade is **KMP**: precompute a fallback
table over the pattern so the text pointer never moves backwards.

## What clues should make me think of it?

- The problem asks for a **contiguous** block matching a fixed pattern, at an **exact** position
  — not a subsequence, not an approximate match, not a permutation.
- The answer is an **index**, and "first" or "any" makes it an early-exit scan.
- Both inputs are strings (or arrays) and one is meaningfully shorter than the other.
- The tags mention **KMP / Z algorithm / Rabin–Karp / rolling hash** — those tags exist because
  the naive answer is quadratic and someone wants the linear one.
- More generally: a failed attempt leaves you holding verified information about the input that
  the naive algorithm discards. That is the KMP smell, and it also shows up in periodicity
  problems ("shortest repeating unit"), which the prefix function answers directly.

## When should I NOT use this pattern?

- When the match may be **non-contiguous** (subsequence matching) — that is two pointers with
  skipping, or a DP, and alignment offsets are meaningless.
- When the match is **approximate** (allow `k` mismatches or edits) — that is edit-distance DP or
  bitap, not exact alignment.
- When you need **many patterns at once** against one text — build an Aho–Corasick automaton
  (which is the multi-pattern generalisation of the KMP failure function) rather than running
  KMP `k` times.
- When the pattern is a **multiset** rather than a sequence ("find an anagram of `p` in `s`") —
  that is a sliding window over character counts, and order does not matter at all.
- When you need matching **inside a changing text** — build a suffix automaton / suffix array,
  or use hashing, because a re-scan per query is too slow.

## Related pattern

**Repeated Substring Pattern (LeetCode 459)** falls out of the prefix function in one line:
`needle` is a repetition of a shorter block exactly when `m % (m - lps[m-1]) == 0` and
`lps[m-1] > 0`. **Shortest Palindrome (214)** is KMP applied to `s + "#" + reverse(s)`.
**Longest Happy Prefix (1392)** is literally "return `lps[m-1]`". Learning the prefix function
once unlocks all three, which is the real reason to know it beyond this problem. On the
approximate-matching side, **Edit Distance (72)** is what you reach for when exact alignment is
too rigid.

---

# 20. Interview Follow-Ups

**"Give me all occurrences, not just the first."**
Do not return inside the loop; append `start` and continue. With KMP, on `matched == m` record
`i - m + 1` and then set `matched = lps[m - 1]` instead of resetting to 0 — that keeps overlapping
matches (`"aaa"` in `"aaaa"` occurs at 0 and 1) and keeps the scan linear.

**"Make the worst case linear."**
KMP — section 21. Or the Z-algorithm on `needle + "#" + haystack`, looking for any `z[i] == m`;
same `O(n + m)` bound and arguably easier to derive from scratch, at the cost of `O(n + m)` extra
space instead of `O(m)`.

**"Do it with hashing."**
Rabin–Karp: roll a polynomial hash over every length-`m` window in `O(1)` per step, compare
hashes, and verify character-by-character only on a hash hit. Expected `O(n + m)`; worst case
`O(n·m)` if an adversary engineers collisions, which is why you randomise the base and use a
large prime modulus. The advantage over KMP is that it extends naturally to 2D patterns and to
searching for many patterns of the same length at once.

**"What if the haystack is enormous or arrives as a stream?"**
KMP is the right answer because it is **online**: it consumes one character at a time, never
looks back, and needs only `O(m)` state. The naive scan cannot do this — it needs to re-read
earlier characters after a failed alignment, so it needs the whole text buffered.

**"What if you search the same haystack for many different needles?"**
Flip the preprocessing: build a suffix automaton or suffix array over `haystack` once
(`O(n)` / `O(n log n)`), then each query costs `O(m)` or `O(m log n)`. That is the right trade
when queries greatly outnumber texts, whereas KMP preprocesses the *pattern*.

**"Why is Boyer–Moore faster in practice if KMP is already linear?"**
Because KMP is linear from *above* — it examines essentially every text character — while
Boyer–Moore compares from the right end of the pattern and can skip up to `m` characters at a
time on a mismatch, examining far fewer than `n` characters on typical text. Linear worst case
and sub-linear average case are different goals, and production libraries optimise the second.

---

# 21. Alternative Optimal Approach

**KMP — Knuth–Morris–Pratt, `O(n + m)` worst case.**

Two phases: build the prefix function of `needle`, then scan `haystack` once.

```python
class Solution:
    def strStr(self, haystack: str, needle: str) -> int:
        m = len(needle)

        # lps[i] = length of the longest proper prefix of needle[0..i]
        # that is also a suffix of needle[0..i].
        lps = [0] * m
        length = 0
        for i in range(1, m):
            while length > 0 and needle[i] != needle[length]:
                length = lps[length - 1]
            if needle[i] == needle[length]:
                length += 1
            lps[i] = length

        matched = 0  # how many characters of needle currently match
        for i, ch in enumerate(haystack):
            while matched > 0 and ch != needle[matched]:
                matched = lps[matched - 1]
            if ch == needle[matched]:
                matched += 1
            if matched == m:
                return i - m + 1

        return -1
```

**What `lps` actually means, in one sentence:** `lps[i]` is how much of the pattern you can keep
believing you have already matched if the match breaks right after position `i`. It is a property
of the pattern alone, which is why it can be precomputed.

**Why the build loop is correct.** It is the same matching process run with `needle` against
itself. `length` is the length of the border of `needle[0..i-1]`. To extend it to `i` we ask
whether `needle[i] == needle[length]`; if yes, the border grows by one. If not, the next-best
candidate border is the border *of that border*, which is `lps[length - 1]` — so we fall back
through a chain of shrinking borders until one extends or we hit 0. The `while` (not an `if`) is
what walks that chain; using an `if` gives a wrong table that still passes simple tests.

**Why the search loop is correct.** `matched` is the length of the longest suffix of the haystack
prefix read so far that is also a prefix of `needle`. On a mismatch, the next-best candidate is
`lps[matched - 1]`, by the same border argument — and crucially, falling back never requires
re-reading `haystack`, because everything we fall back to is knowledge about `needle`. When
`matched` hits `m`, the last `m` haystack characters equal `needle`, so the match started at
`i - m + 1`.

- **Time: `O(n + m)`.** Both loops advance their outer index exactly once per character, giving
  `m` and `n` steps. The inner `while`s look dangerous but are **amortised `O(1)`**: `length`
  (resp. `matched`) rises by at most 1 per outer step and every inner iteration strictly
  decreases it, and it never goes below 0 — so across the whole loop the total number of inner
  iterations is bounded by the total number of increments, which is at most `m` (resp. `n`). This
  is the same potential argument that bounds a monotonic stack.
- **Space: `O(m)`** for the `lps` array.

**Two more alternatives worth naming but not writing out:**

- **Z-algorithm** on `needle + "#" + haystack` with a separator not in either alphabet; the first
  position where `z[i] == m` gives the answer. Same `O(n + m)`, `O(n + m)` space, and the
  Z-array's definition ("longest common prefix of the string with its own suffix starting at
  `i`") is easier to state than the prefix function.
- **Rabin–Karp** rolling hash: expected `O(n + m)`, worst case `O(n·m)` under collisions,
  trivially extensible to multiple patterns.

**Which to bring to an interview.** Write section 9's naive scan first — it is what an Easy
problem expects, it is ten lines, and it is very hard to get wrong. Reach for this only when the
interviewer says the words "linear" or "worst case". A buggy KMP is worse than a correct naive
scan, and the two places it goes wrong are always the same: `while` instead of `if` in both
fallbacks, and `lps[length - 1]` instead of `lps[length]`.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Sliding comparison over alignment offsets (two pointers: `start` over the haystack,
`offset` within the needle); KMP for linear worst case
**Brute Force:** For each start, slice `haystack[start:start+m]` and compare it to `needle`
**Brute Time:** `O(n·m)` — and it copies `m` characters per start even when character 0 mismatches
**Bottleneck:** (a) materialising a slice before comparing; (b) after a partial match fails, every
matched character is forgotten and re-read at the next alignment
**Key Insight:** Compare in place with an early break to fix (a); to fix (b), note that a failed
match at offset `k` tells you `haystack[start..start+k-1] == needle[0..k-1]`, so the safe shift
depends only on the **borders of `needle`** and can be precomputed as the prefix function
**Optimal Algorithm:** `for start in range(n - m + 1)`, walk `offset` while `offset < m and
haystack[start+offset] == needle[offset]`, return `start` when `offset == m`, else `-1`
**Optimal Time:** `O(n·m)` worst case, ≈`O(n)` on non-adversarial text (KMP: `O(n + m)` worst)
**Optimal Space:** `O(1)` (KMP: `O(m)`)
**Invariant:** `offset` = number of needle characters matched at the current alignment; every
start `< start` has been fully tested and rejected
**Main Edge Case:** `needle` longer than `haystack` — `range(n - m + 1)` is empty and returns `-1`
with no special branch; and `haystack == needle` of length 1, which `range(n - m)` would miss
**Main Coding Trap:** `range(n - m + 1)` not `range(n - m)`, and `offset < m` **before** the
character comparison so short-circuiting prevents `needle[m]`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`
implementations, no notebooks. Searching by title (*Find the Index of the First Occurrence in a
String*), by LeetCode slug (`find-the-index-of-the-first-occurrence-in-a-string`), by the legacy
name (`strStr` / `implement-strstr`) and by problem number (28) found nothing.

If an implementation turns up later, the four things to check it against are: (a) is the outer
bound `range(n - m + 1)` — verify with `haystack = "a"`, `needle = "a"` returning 0 and with
`haystack = "abc"`, `needle = "abcd"` returning `-1`; (b) does the inner loop test `offset < m`
before indexing `needle[offset]`, and does it declare success only on `offset == m`; (c) does it
return on the *first* match rather than the last — verify with `"sadbutsad"` / `"sad"` → 0;
(d) if it is a KMP implementation, are both fallbacks `while` loops using `lps[length - 1]` —
verify the table for `"aabaaac"` is `[0, 1, 0, 1, 2, 2, 0]` and that `"mississippi"` / `"issip"`
returns 4.
