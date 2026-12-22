# Find All Anagrams in a String

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/find-all-anagrams-in-a-string
**Topics:** Hash Table, String, Sliding Window
**Main Pattern:** Fixed-size sliding window over a 26-slot letter-count vector
**CSV Position:** 156
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given two lowercase strings, `s` and `p`. We must return **every** starting index in `s` at
which a substring is an anagram of `p`.

Unpacking the words that carry weight:

- **Anagram** means the same letters with the same multiplicities, in any order. `"aab"` and
  `"aba"` are anagrams; `"aab"` and `"abb"` are not, even though they use the same letter *set*.
  Multiplicity is the whole point.
- An anagram of `p` has **exactly** `len(p)` characters. So the only substrings we ever have to
  consider have length `len(p)` — the length of the thing we are searching for is fixed before we
  start, which is a much stronger constraint than most substring problems give you.
- **Substring** means contiguous. We are not choosing letters from anywhere in `s`.
- We return **all** starting indices, not a count, not the first one, and not a yes/no.
  Example 2 makes the consequence explicit: `s = "abab"`, `p = "ab"` gives `[0, 1, 2]` — the
  matches at 0 and 1 **overlap**, and both count. So consecutive candidate windows are one
  character apart, never `len(p)` apart.
- The answer may be returned in any order, though scanning left to right produces it sorted for
  free.
- Constraints: `1 <= len(s), len(p) <= 3 * 10^4`, both lowercase English letters only.

One asymmetry is easy to miss: nothing says `len(p) <= len(s)`. Both are independently between 1
and 30000, so `p` can be longer than `s`, in which case no window exists at all and the answer is
the empty list.

What makes it interesting: the naive reading is "for each position, test whether this substring is
an anagram", and testing an anagram at one position looks unavoidably like `len(p)` work. The
problem is really asking whether you can *maintain* the test result as the window moves rather than
recompute it.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate what an anagram is, stressing counts rather than sets.
2. Point out immediately that the candidate substrings all have length `len(p)` — the window is
   fixed.
3. Note that matches can overlap, so every start index is a candidate and the answer can be large.
4. Name the brute force (`Counter` per window) and its cost, then say what you would like to fix.
5. Flag the `len(p) > len(s)` case before writing any loop bounds.

Something you could actually say:

> "An anagram of `p` has exactly `len(p)` characters, so I only need to look at substrings of that
> one length — that already makes this a fixed-width window rather than the usual grow-and-shrink
> kind. And since anagram means 'same letters with the same counts, any order', the only thing I
> need to know about a window is its 26 letter counts.
>
> The straightforward version is: slide a window of width `m = len(p)` across `s`, count the
> letters inside it, and compare with `p`'s counts. That's `O(n·m)` because I recount from scratch
> at every position. The obvious waste is that neighbouring windows share `m - 1` characters, so
> I should be updating two counts instead of rebuilding `m`.
>
> One thing before I start: if `p` is longer than `s` there's no window at all, so I return an
> empty list up front. And I need to collect *all* matches, so no early return — the answer list
> can be almost as long as `s`."

---

# 3. Clarifying Questions

- **Can `p` be longer than `s`?** The constraints allow it, and it decides whether my loop needs a
  guard. Worth stating rather than asking, but say it out loud either way.
- **Do overlapping matches both count?** Example 2 answers yes, but confirming it fixes the step
  size at 1 and rules out the "jump forward by `m` after a hit" optimisation people reach for.
- **Should the solution generalise beyond 26 lowercase letters** — arbitrary Unicode, or a stream
  of arbitrary tokens? That is the difference between a fixed 26-slot array and a hash map, and it
  changes the space bound from `O(1)` to `O(alphabet)`.
- **Will many different patterns be matched against the same `s`?** If so, preprocessing `s` once
  (prefix count arrays) beats rerunning the scan per pattern.
- **Is `s` fully available, or arriving as a stream?** The sliding window works online, but only if
  I am allowed to buffer the last `m` characters.
- **Is the output size a concern?** For `s = "aaaa…a"` and `p = "aa"` almost every index matches,
  so the result list is `Θ(n)`. If the caller only needs a count, I can return an integer and use
  `O(1)` total space.

**Which constraints actually decide the algorithm:** `n` and `m` up to `3 × 10^4` each. The
brute force's cost peaks when `m ≈ n/2`, giving about `1.5 × 10^4` windows × `1.5 × 10^4`
characters ≈ `2.25 × 10^8` character operations — far too slow in Python, which is the whole reason
the problem is rated Medium rather than Easy. The other decisive constraint is "lowercase English
letters": a 26-element list indexed by `ord(ch) - ord('a')` is enough to summarise any string, which
is what makes the auxiliary space `O(1)` instead of `O(m)` and makes each comparison a constant.

---

# 4. What Should I Notice?

### "Return **an array** of all the start indices"

This is the phrase that separates this problem from its yes/no sibling (*Permutation in String*,
problem 76). Three consequences, all of which affect the code:

- **No early exit.** Finding a match does not end the scan; it appends and continues. Any solution
  shaped around `return True` needs restructuring, not just a different return type.
- **The answer can be huge.** `s = "aaa…a"` with `p = "a"` matches at every index, so the output is
  `Θ(n)`. That means the total space is `Θ(n)` even though the *auxiliary* space is `O(1)`, and it
  is worth separating those two numbers when you state the complexity.
- **After a hit, the window still advances by one.** Matches overlap, so you cannot skip ahead.

### An anagram has the same length as `p`, so the window width is decided before we start

Most sliding-window problems ask you to *find* the right width: extend the right edge until a
condition breaks, then pull the left edge in. Here there is nothing to search for — every candidate
substring is exactly `m = len(p)` characters. Both edges move together, one step per iteration, and
the loop is a plain `for` over `s` with no inner `while`. If you catch yourself writing a shrink
loop, you have imported the wrong template.

### "Anagram" means multiset equality — so the window's summary is a count vector

Order inside the window is irrelevant, so all we need to know about a window is how many of each
letter it holds. Two tempting alternatives are both wrong or wasteful:

- A **set** of the window's letters loses multiplicity, so it cannot tell `"aab"` from `"abb"`.
- **Sorting** the window and comparing to `sorted(p)` is correct but costs `O(m log m)` per window,
  strictly worse than counting.

### The alphabet is 26 letters — a constant

Every string over `a`–`z` is summarised by 26 integers, addressable as `ord(ch) - ord('a')`. That
is what makes the auxiliary space constant, the comparison constant, and array indexing viable
where a general problem would need a hash map. Whenever a string problem pins the alphabet down,
expect a fixed-width count vector to be the intended structure.

### Neighbouring windows share `m - 1` characters

The window starting at `k` and the one starting at `k + 1` differ by exactly one character leaving
on the left and one arriving on the right. That is a statement about the *input*, not about any
algorithm, and it is the reason a maintained summary can replace a recomputed one.

### `len(p)` may exceed `len(s)`

Both are bounded below by 1 and nothing orders them. A loop written as `for start in range(n - m + 1)`
survives this by accident (Python's `range` of a negative number is empty), but an index-driven
version that does `s[right - m]` will happily read a wrong character or throw. State the guard
before you write the loop rather than patching it afterwards.

---

# 5. Brute-Force Approach

## Intuition

There is a finite list of candidate substrings — every window of width `m` — and a direct test for
each one. Test them all. `collections.Counter` gives the letter multiset of a string in one call
and compares two multisets with `==`, so the whole check is two lines.

## Algorithm

1. Let `n = len(s)` and `m = len(p)`. Build `target = Counter(p)` once, outside the loop.
2. For each `start` from `0` to `n - m` inclusive:
   1. Slice out `s[start : start + m]`.
   2. Build a `Counter` of that slice.
   3. If it equals `target`, append `start` to the result.
3. Return the result.

If `m > n`, `range(n - m + 1)` is a range over a negative number, which is empty, so the loop body
never runs and the empty list falls out correctly.

## Python Code

```python
from collections import Counter
from typing import List


class Solution:
    def findAnagrams(self, s: str, p: str) -> List[int]:
        n, m = len(s), len(p)
        target = Counter(p)

        result = []
        for start in range(n - m + 1):
            if Counter(s[start:start + m]) == target:
                result.append(start)
        return result
```

## Time Complexity

Building `target` is `Θ(m)`, done once.

The loop runs `n - m + 1` times. Each iteration does three things: slicing `s[start:start+m]`
copies `m` characters, `Counter(...)` walks those `m` characters, and the `==` compares two
dictionaries with at most 26 keys each, which is `O(1)` given the alphabet. So each iteration is
`Θ(m)` and the total is

```text
Θ(m) + (n - m + 1) · Θ(m) = Θ(m · (n - m))
```

That product is maximised at `m = n/2`, giving `Θ(n²/4)`. With `n = 3 × 10^4` that is roughly
`2.25 × 10^8` character operations — comfortably too slow in Python, which typically manages a few
times `10^7` simple operations per second.

Note the shape of the bound: it is *not* `Θ(n·m)` for all inputs. A very short `p` gives few
characters per window, and a very long `p` gives few windows. It is the middle that hurts.

## Space Complexity

`Θ(m)` auxiliary: the slice copies `m` characters and the temporary `Counter` holds up to 26 keys.
Both are rebuilt and discarded every iteration, which also means `Θ(n)` allocations in total —
real time cost in Python beyond the raw operation count. The output list is `O(k)` for `k` matches,
which is required output rather than auxiliary space.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste: **every window is counted from scratch even though `m - 1` of its `m`
characters were already counted by the previous window.** Going from window `[k, k+m)` to
`[k+1, k+m+1)` changes exactly two counts — one letter loses a copy, one letter gains a copy — yet
we throw the entire count vector away and rebuild it by walking `m` characters. We are spending
`Θ(m)` to learn `O(1)` worth of new information, `n` times over.

---

# 6. The Key Interview Step: Brute Force → Optimal

This problem improves in two stages. The first is the one every candidate finds; the second is the
one worth actually learning, and it only becomes visible *after* the first is done.

## What work is being repeated?

**Stage 1 — the counts are rebuilt.** Windows at `k` and `k+1` overlap in `m - 1` characters. Those
`m - 1` characters get counted twice, once for each window; characters in the middle of a long `p`
get counted `m` times in total. The change between consecutive windows is two increments' worth of
information, and we are paying `Θ(m)` for it.

**Stage 2 — the verdict is recomputed.** Suppose stage 1 is fixed and the count vector is now
maintained incrementally. Each step costs one increment, one decrement, and then a comparison
`window == need`, which walks 26 slots. So the per-step cost is 2 useful operations plus 26
verification operations. But a step changed at most **two** slots — the other 24 slots hold
precisely the numbers they held a moment ago, and their individual verdicts ("does my count match
the required count?") are therefore unchanged too. We are re-establishing 24 facts that could not
possibly have changed.

## What information do I wish I had?

Two wishes, one per stage:

> "When the window slides, I want the letter counts to update in `O(1)` rather than be rebuilt."

> "And I want 'do these two vectors agree in all 26 positions?' to be a number I already have,
> rather than a scan I perform."

The second wish is the interesting one, and the way in is to ask what a single `±1` update can
possibly do to the agreement. Consider one letter `c` whose count just changed by one. The
predicate "`window[c] == need[c]`" is a boolean, and it can only *flip* in one of two ways:

- it just became **true**, which means the new value equals `need[c]`;
- it just became **false**, which means the *old* value equalled `need[c]` — and since the old
  value is the new value minus the change, that is `window[c] - 1 == need[c]` after an increment,
  or `window[c] + 1 == need[c]` after a decrement.

Anything else leaves the predicate as it was. So instead of tracking 26 booleans, track the single
integer **"how many letters currently disagree"** — call it `wrong` — and adjust it by at most one
per update, using exactly those two tests. The window is an anagram of `p` precisely when
`wrong == 0`, which is one integer comparison.

Both tests are evaluated **after** the count has been changed, which is why the increment case
compares against `need[c] + 1` and the decrement case against `need[c] - 1`. That asymmetry is the
same condition ("the value we just left was the correct one") written relative to the new value,
with the sign flipped by the direction of travel.

Initialisation needs one sentence of care. Before any character enters, `window` is all zeros, so
the letters that already agree are exactly those with `need[c] == 0`. Therefore `wrong` starts at
the number of **distinct** letters in `p` — not at 0, and not at 26. Starting it at 0 makes
`wrong == 0` fire on the empty window and reports spurious matches at the start of `s`.

## What data structure or technique provides that?

**A fixed-size count vector plus a scalar summary of its agreement with the target.**

- `need = [0] * 26` — the letter counts of `p`, built once.
- `window = [0] * 26` — the counts of the current `m`-wide window, maintained incrementally.
- `wrong` — the number of letters `c` with `window[c] != need[c]`, maintained by the two flip tests.

No hash map is needed at all; the alphabet is small enough to index directly, which removes hashing
from the inner loop.

## What complexity does that remove?

| | per window step | total |
| --- | --- | --- |
| brute force | `Θ(m)` — re-slice and re-count | `Θ(m(n-m))`, up to `≈2.25 × 10^8` |
| incremental counts, compare vectors | 2 updates + 26 comparisons | `Θ(26n)` |
| incremental counts + `wrong` counter | 2 updates + 2 tests + 1 comparison | `Θ(n)` |

The first row to the second is the real asymptotic win: **`Θ(m(n-m)) → Θ(n + m)`**, with auxiliary
space dropping from `Θ(m)` to `O(1)`.

The second row to the third deserves an honest label rather than a victory lap. 26 is a constant,
so the vector-comparison version is *also* `O(n)` asymptotically; the `wrong` counter buys a
constant factor of roughly 10× on the inner loop, not a complexity class. It is still worth
knowing, for one reason: the moment the alphabet stops being a constant — Unicode, arbitrary words,
arbitrary integers — comparing the two maps every step costs `Θ(|Σ|)` and the total becomes
`Θ(n·|Σ|)`, while the counter keeps it at `Θ(n + |Σ|)`. The lowercase-only version is the small
case of a technique that scales.

---

# 7. Optimal Approach

## Core Idea

Walk one pointer, `right`, from `0` to `n - 1`. On each step:

1. The character at `right` enters the window; bump its count and repair `wrong`.
2. If the window is now `m + 1` wide (`right >= m`), the character at `right - m` leaves; drop its
   count and repair `wrong`.
3. If the window is complete (`right >= m - 1`) and `wrong == 0`, record the start index
   `right - m + 1`.

There is no second pointer variable — the left edge is `right - m + 1`, derived rather than stored,
which is the natural way to write a fixed-width window and removes a whole class of desynchronisation
bugs.

## Why This Works

Every window of width `m` in `s` starts at some index `k` in `[0, n - m]` and ends at
`right = k + m - 1`. The loop visits every `right` in `[0, n-1]`, so it visits every window exactly
once, in order, and the guard `right >= m - 1` skips only the prefixes that are too short to be a
window. Nothing is examined twice and nothing is skipped.

At the moment of the check, `window` holds the true counts of `s[k..right]` and `wrong` truly
counts the disagreements with `need` (section 7's invariant). An anagram of `p` is exactly a string
of length `m` whose letter counts equal `p`'s — the length is guaranteed by construction, and the
counts are what `wrong == 0` tests. So a start index is recorded if and only if it should be.

## Invariant

**At the end of iteration `right` (for `right >= m - 1`), `window[c]` equals the number of
occurrences of letter `c` in `s[right-m+1 .. right]` for every `c`, and `wrong` equals the number
of letters `c` for which `window[c] != need[c]`.**

For `right < m - 1` the same statement holds with the window being the whole prefix `s[0..right]`,
which is shorter than `m` — that is why the append is gated on `right >= m - 1` rather than on
`wrong` alone. It is worth checking that a short prefix cannot accidentally satisfy `wrong == 0`:
it can, in fact, only if it contains all of `p`'s letters, which is impossible for a string
shorter than `p`… but relying on that would be fragile reasoning, and the length guard makes the
question moot.

The two clauses of the invariant are maintained together, in the same statement, every time a count
changes: increment or decrement `window[c]`, then immediately test the two flip conditions and
adjust `wrong`. Never touch one without the other.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(s)`, `m = len(p)`. If `m > n`, return `[]` — no window of width `m` exists.
2. Build `need`, a list of 26 zeros, and add one for each character of `p`.
3. Build `window`, a list of 26 zeros.
4. Set `wrong` to the number of indices `c` with `need[c] != 0` — the count of distinct letters in
   `p`, which is exactly how many letters disagree with an empty window.
5. Create an empty list `result`.
6. For `right` from `0` to `n - 1`:
   1. Let `entering = ord(s[right]) - ord('a')`. Increment `window[entering]`.
   2. If `window[entering] == need[entering]`, decrement `wrong` — this letter just became correct.
      Else if `window[entering] == need[entering] + 1`, increment `wrong` — it was correct and just
      overshot.
   3. If `right >= m`, the window is one too wide. Let `leaving = ord(s[right - m]) - ord('a')` and
      decrement `window[leaving]`.
   4. If `window[leaving] == need[leaving]`, decrement `wrong`. Else if
      `window[leaving] == need[leaving] - 1`, increment `wrong` — it was correct and just
      undershot.
   5. If `right >= m - 1` and `wrong == 0`, append `right - m + 1` to `result`.
7. Return `result`.

Three details are order-sensitive: `wrong` is repaired **after** the count changes; the eviction
happens **after** the insertion (so the width goes `m` → `m+1` → `m` within one iteration); and the
match check happens **last**, once the window is back to exactly `m` characters.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def findAnagrams(self, s: str, p: str) -> List[int]:
        n, m = len(s), len(p)
        if m > n:
            return []

        need = [0] * 26
        window = [0] * 26
        for ch in p:
            need[ord(ch) - ord('a')] += 1

        # Letters whose window count differs from the required count. The window
        # starts empty, so the wrong letters are exactly the distinct letters of p.
        wrong = sum(1 for letter in range(26) if need[letter] != 0)

        result = []
        for right in range(n):
            entering = ord(s[right]) - ord('a')
            window[entering] += 1
            if window[entering] == need[entering]:
                wrong -= 1                       # just landed on the right count
            elif window[entering] == need[entering] + 1:
                wrong += 1                       # was right, just overshot

            if right >= m:                       # window is one too wide: evict
                leaving = ord(s[right - m]) - ord('a')
                window[leaving] -= 1
                if window[leaving] == need[leaving]:
                    wrong -= 1
                elif window[leaving] == need[leaving] - 1:
                    wrong += 1                   # was right, just undershot

            if right >= m - 1 and wrong == 0:
                result.append(right - m + 1)

        return result
```

---

# 10. Optimal Complexity

## Time Complexity

Let `n = len(s)` and `m = len(p)`.

- Building `need` walks `p` once: `Θ(m)`.
- Initialising `wrong` walks 26 slots: `Θ(26) = O(1)`.
- The main loop runs exactly `n` times. Each iteration performs a bounded amount of work: one
  `ord`, one list increment, at most two integer comparisons, then conditionally one more `ord`,
  one decrement, two more comparisons, and one comparison of `wrong` against zero. No loop, no
  slice, no allocation inside the body except the occasional `append`. So each iteration is `O(1)`
  and the loop is `Θ(n)`.
- Appending `k` results costs `O(k)` amortised in total, and `k <= n - m + 1`.

**Total: `Θ(n + m)`.** Every character of `s` is touched exactly twice — once when it enters the
window at `right`, once when it leaves at `right + m` — which is the sharp way to state why the
loop is linear rather than quadratic.

## Space Complexity

**`O(1)` auxiliary.** Two lists of 26 integers, a handful of scalars. Neither depends on `n` or `m`;
they depend on the alphabet, which the constraints fix at 26. If the alphabet were a parameter this
would be `Θ(|Σ|)`.

**Output: `O(k)`** where `k` is the number of matches, up to `n - m + 1`. Worth separating from the
auxiliary figure — for `s = "aaaa…"`, `p = "a"` the returned list alone is `Θ(n)`, and that is
unavoidable because it is the answer.

---

# 11. Why Is This Optimal?

In time, yes, up to constant factors, with a defensible lower bound. Any correct algorithm must
read every character of `s`: if position `i` were never examined, an adversary could change `s[i]`
to a different letter, which alters the letter counts of every window covering `i` and can create
or destroy a match there — and the algorithm, having not looked, would return the same answer for
both inputs. Reading `s` is `Ω(n)`; reading `p` is `Ω(m)` by the same argument. So `Ω(n + m)` is a
lower bound and this algorithm meets it.

Space is also optimal in the sense that matters: `O(1)` auxiliary is the floor for anything beyond
the required output, and the output size is dictated by the answer, not the method.

The honest qualifier is about constants rather than classes. The `wrong` counter is a constant-factor
improvement over comparing the two 26-slot vectors each step, and in CPython the vector-comparison
version can even come out faster in practice because `window == need` runs in C while the branchy
version runs in the interpreter. Both are `Θ(n + m)`; the counter is the version that keeps its
guarantee when the alphabet grows.

---

# 12. Correctness Reasoning

**No window is skipped and none is examined twice.** Windows correspond one-to-one with their right
endpoints in `[m-1, n-1]`. The loop visits every index of `s` in order and performs the check at
exactly the indices `right >= m - 1`, so each window is checked exactly once.

**The counts are right at check time.** By induction on `right`. Base: before the loop, `window` is
all zeros, matching the empty window. Step: at iteration `right`, we add `s[right]`; if
`right >= m` we also remove `s[right - m]`. So the multiset represented by `window` goes from
`s[right-m .. right-1]` to `s[right-m+1 .. right]` — exactly the window ending at `right`. For
`right < m` no removal happens and `window` holds the prefix `s[0..right]`, which is why the append
is gated on the window being full.

**`wrong` is right at check time.** Also by induction. It starts as the number of letters with
`need[c] != 0`, which for an all-zero `window` is exactly the number of disagreeing letters. Each
update changes one slot by one; the predicate `window[c] == need[c]` can only flip if the new value
equals `need[c]` (flip to true, `wrong -= 1`) or if the previous value equalled `need[c]` (flip to
false, `wrong += 1`). The code tests exactly those two conditions, written relative to the
post-update value, so `wrong` tracks the true number of disagreements.

**`wrong == 0` on a full window means anagram, and conversely.** `wrong == 0` says
`window[c] == need[c]` for all 26 letters, i.e. the window and `p` have identical letter
multisets. Combined with the window having exactly `m` characters, that is the definition of an
anagram. If the window is not an anagram, some letter's count differs, so `wrong >= 1` and nothing
is appended.

**Indices are reported correctly.** A window ending at `right` with width `m` starts at
`right - m + 1`, which is what gets appended.

**It terminates and returns everything.** The loop is a bounded `for` with no early exit, so all
`n` positions are processed and every match is recorded — which is what "return all start indices"
requires.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `p` longer than `s` | `s = "a"`, `p = "ab"` | `s[right - m]` reads a wrong index, or a negative-length window is treated as valid | Explicit `if m > n: return []` before any state is built |
| `p` and `s` are the same length | `s = "abc"`, `p = "cba"` → `[0]` | Loop bound `range(n - m)` misses the single window | The check fires at `right = m - 1 = n - 1`, the last iteration |
| Overlapping matches | `s = "abab"`, `p = "ab"` → `[0,1,2]` | Skipping ahead by `m` after a hit, reporting only `[0, 2]` | The window always advances by one; a hit only appends |
| Match at the very last window | `s = "abcbac"`, `p = "bac"` → `[0,2,3]` | An off-by-one that stops the scan at `n - 1` exclusive | The loop runs to `right = n - 1` and checks after updating |
| Repeated letters in `p` | `s = "aab"`, `p = "ab"` → `[1]` | Using a set, or "all of `p`'s letters appear", which would wrongly accept `"aa"` | `wrong` only reaches 0 when every count matches exactly, overshoots included |
| Every window matches | `s = "aaaaa"`, `p = "aa"` → `[0,1,2,3]` | Early return after the first hit; forgetting the output can be `Θ(n)` | No early exit; the loop appends each time `wrong` returns to 0 |
| `p` has letters absent from `s` | `s = "zzz"`, `p = "a"` → `[]` | Assuming `wrong` will reach 0 eventually and mishandling the empty result | `wrong` stays at 1 throughout; an empty list is returned |
| Single-character `p` | `s = "aaa"`, `p = "a"` → `[0,1,2]` | With `m = 1`, the eviction condition `right >= m` fires from `right = 1`, and `right >= m - 1` is true from `right = 0` | Both guards are written in terms of `m`, so `m = 1` needs no special case |

---

# 14. Dry Run the Optimal Solution

`s = "cbaebabacd"`, `p = "abc"`, so `m = 3`, `need = {a:1, b:1, c:1}` and `wrong` starts at **3**
(three distinct letters in `p`).

Only the counts for `a`, `b`, `c` and `e`/`d` are worth showing; every other slot stays at 0 and
agrees with `need` throughout.

| right | s[right] | after insert | evicts | after evict | wrong | append? |
| ----- | -------- | ------------ | ------ | ----------- | ----: | ------- |
| 0 | `c` | `c:1` matches → `wrong 3→2` | — | — | 2 | window too short |
| 1 | `b` | `b:1` matches → `2→1` | — | — | 1 | window too short |
| 2 | `a` | `a:1` matches → `1→0` | — | — | **0** | **append 0** (`"cba"`) |
| 3 | `e` | `e:1` = need+1 → `0→1` | `s[0]='c'` | `c:0` = need−1 → `1→2` | 2 | no |
| 4 | `b` | `b:2` = need+1 → `2→3` | `s[1]='b'` | `b:1` matches → `3→2` | 2 | no |
| 5 | `a` | `a:2` = need+1 → `2→3` | `s[2]='a'` | `a:1` matches → `3→2` | 2 | no |
| 6 | `b` | `b:2` = need+1 → `2→3` | `s[3]='e'` | `e:0` matches → `3→2` | 2 | no |
| 7 | `a` | `a:2` = need+1 → `2→3` | `s[4]='b'` | `b:1` matches → `3→2` | 2 | no |
| 8 | `c` | `c:1` matches → `2→1` | `s[5]='a'` | `a:1` matches → `1→0` | **0** | **append 6** (`"bac"`) |
| 9 | `d` | `d:1` = need+1 → `0→1` | `s[6]='b'` | `b:0` = need−1 → `1→2` | 2 | no |

Result: `[0, 6]`.

Two things to read off this trace. At `right = 3` the window becomes `"bae"`, and `wrong` climbs by
one for the intruding `e` and one more for the departed `c` — a single step can move `wrong` by 2,
one per side. And at `right = 6` the eviction of `e` *decreases* `wrong`, because dropping a letter
that should not be there is progress; the counter does not care which side of the window caused the
improvement.

---

# 15. How I Would Explain This While Coding

> "An anagram of `p` has exactly `len(p)` letters, so I'm looking at every window of that fixed
> width, and the only thing that matters about a window is its letter counts. So: two arrays of 26
> integers, `need` for `p` and `window` for what I'm currently looking at.
>
> The naive version rebuilds `window` at every position, which is `O(n·m)`. But consecutive windows
> share all but two characters, so I'll maintain it instead: one increment for the letter arriving
> on the right, one decrement for the letter falling off the left.
>
> Now, if I compare the two arrays at each step that's 26 comparisons for a step that changed at
> most two slots, so I'll keep a counter of how many letters currently disagree — I'll call it
> `wrong` — and repair it on each update. A letter's verdict can only flip two ways: it just hit
> the target count, or it just left the target count. Since I test after updating, 'just left' is
> `need + 1` on an increment and `need - 1` on a decrement. `wrong` starts at the number of distinct
> letters in `p`, because an empty window disagrees on exactly those.
>
> Then the whole check is `wrong == 0`, and I gate it on the window actually being full — that's
> `right >= m - 1` — and append `right - m + 1`, the start index. No early return: the problem wants
> every match, and they can overlap.
>
> First line of the function is the `m > n` guard, otherwise the eviction index goes wrong.
> One pass, `O(n + m)` time, 52 integers of space."

---

# 16. How I Should Code It in an Interview

1. **Write the `if m > n: return []` guard first**, before you allocate anything. It is the only
   input shape that breaks the index arithmetic, and dealing with it at the top means the rest of
   the function can assume a window exists.
2. Build `need` from `p` with a simple loop. Say the indexing convention out loud once —
   "`ord(ch) - ord('a')` maps `a`–`z` to `0`–`25`" — and then stop repeating it.
3. **Initialise `wrong` from `need`, not from a constant.** Write it as "how many letters does an
   empty window get wrong", which is the number of nonzero entries of `need`. Saying that sentence
   as you write the line is what stops you from typing `0` or `26`.
4. Use a single loop variable `right` and derive the left edge as `right - m + 1`. Do not keep a
   separate `left` pointer that you have to remember to advance — with a fixed-width window it is
   redundant state and a place for bugs.
5. Insert, then evict, then check — in that order, as three separate blocks.
6. `append` and keep going. Resist the reflex to `return` or `break` on a match.

Order-of-operations traps to call out explicitly:

> **Update `wrong` after changing the count, and compare against the new value.** If you test
> before the update, both branches are wrong: the "just became correct" test would need the
> incoming value and the "just stopped being correct" test would need the outgoing one. Change
> first, then classify.

> **The eviction guard is `right >= m`, not `right >= m - 1`.** At `right = m - 1` the window is
> exactly full and nothing should leave yet. Using `m - 1` evicts one step too early and every
> window afterwards is off by one character — a bug that still produces plausible-looking output
> on small tests.

> **The check guard is `right >= m - 1`, not `right >= m`.** The first complete window ends at
> index `m - 1`. Getting this one wrong loses the match at index 0, which the official Example 1
> catches immediately.

> **Append `right - m + 1`, not `right`.** The window's *start* is the answer. If your tests use
> palindromic or symmetric strings you can pass by luck; `s = "cbaebabacd"` will not let you.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "cbaebabacd", p = "abc"
Expected: [0, 6]
The official example, and it catches four things at once: an off-by-one in the start index
(you would get [2, 8]), a missing first window (you would get [6]), a set-based comparison,
and any early return after the first hit.
```

```text
s = "abab", p = "ab"
Expected: [0, 1, 2]
Overlapping matches. Catches code that jumps the window forward by m after a hit, and code
that deduplicates results. Also confirms the final window at index 2 is examined.
```

```text
s = "a", p = "ab"
Expected: []
p longer than s. Catches a missing guard: without it, the eviction index s[right - m] is
negative and Python silently indexes from the end of the string instead of failing.
```

```text
s = "aab", p = "ab"
Expected: [1]
Duplicate letters. Catches "does the window contain all of p's letters" logic, which would
wrongly accept "aa" at index 0. The overshoot branch (need + 1) is what rejects it.
```

```text
s = "aaaaa", p = "aa"
Expected: [0, 1, 2, 3]
Every window matches. Catches an early return, and exercises the case where `wrong` returns
to 0 on consecutive steps without ever rising.
```

```text
s = "abcbac", p = "bac"
Expected: [0, 2, 3]
The last possible window is a match. Catches a loop that stops at n - 1 exclusive or a check
placed before the eviction rather than after it.
```

---

# 18. Common Interview Mistakes

- **Returning after the first match.** This is *Permutation in String* (problem 76) muscle memory.
  Here the answer is a list and matches overlap, so the scan must run to the end of `s`.
- **Comparing letter *sets* instead of counts**, which accepts `"aab"` as an anagram of `"abb"`.
  The overshoot branch exists precisely to reject too many copies of a letter.
- **Sorting each window** (`sorted(s[i:i+m]) == sorted(p)`). It is correct but `O(m log m)` per
  window — worse than the brute force it is meant to replace, and it signals that you did not spot
  the count vector.
- **Initialising `wrong` to 0 or to 26.** Zero makes the empty prefix look like a match; 26 never
  reaches zero unless `p` uses all 26 letters. It must be the count of distinct letters in `p`.
- **Evicting before the window is full**, i.e. writing `right >= m - 1` as the eviction guard. The
  window then holds `m - 1` characters forever and no match is ever found — or worse, spurious
  ones are.
- **Forgetting the `m > n` guard** and relying on Python not to complain. Negative indices do not
  raise; they wrap around to the end of the string, so the bug is silent and produces wrong
  answers rather than a crash.
- **Rebuilding a `Counter` inside the loop** while claiming `O(n)`. If any operation inside the
  loop is `Θ(m)`, the algorithm is `Θ(nm)` regardless of how it is described.
- **Maintaining the counts incrementally but still comparing whole dictionaries every step**, then
  calling the result "optimised". It is a genuine improvement over the brute force, but it is worth
  knowing that the comparison itself was still a scan — that is the second half of the idea.
- **Tracking a separate `left` pointer** and advancing it in the wrong branch, so the window
  silently changes width. Derive the left edge from `right` instead.

---

# 19. Pattern Recognition

## Main Pattern

**Fixed-size sliding window with an incrementally maintained frequency vector, plus a scalar that
summarises the match so the per-step check is `O(1)`.**

## What clues should make me think of it?

- The thing being searched for has a **known, fixed length**, so every candidate substring is the
  same width. That single fact converts a two-pointer grow/shrink problem into a one-pointer scan.
- The property being tested depends only on **which characters are present and how many**, not on
  their order — "anagram", "permutation", "same multiset", "same character counts".
- The alphabet is **small and fixed** ("lowercase English letters"), so the summary of a window is
  a constant-size array and the space is `O(1)`.
- Consecutive candidates **overlap heavily**, so the summary can be updated rather than rebuilt.
- The answer asks for positions in the original string, which rules out any approach that sorts or
  reorders `s`.

## When should I NOT use this pattern?

- When the window width is **not fixed** — "longest substring with at most `k` distinct
  characters", "smallest window containing all of `t`". Those need a variable window with an inner
  shrink loop, and the invariant is about a range of widths rather than one.
- When order **inside** the window matters (exact substring match). Then it is a string-matching
  problem: KMP, Z-algorithm or Rabin–Karp, not a count vector.
- When the alphabet is huge or unbounded and the pattern is short — a hash map still works, but the
  `O(1)` space claim disappears and you should say so.
- When you need **subsequences** rather than substrings. Nothing about a contiguous window applies.

## Related pattern

*Permutation in String* (problem 76) is the same machinery with a boolean return — it is worth
solving both and noticing that the only differences are the early exit and the result list.
*Minimum Window Substring* (problem 36) is the variable-width cousin: same "letter counts plus a
scalar summary" idea, but the scalar counts *satisfied* letters rather than *wrong* ones because a
window there may contain extra characters. And *Group Anagrams* (problem 5) uses the same
"multiset is the identity of a string" insight without any window at all, hashing the count vector
directly.

---

# 20. Interview Follow-Ups

**"What if the strings were arbitrary Unicode, not just lowercase?"**
Swap the two 26-slot lists for dictionaries (or `Counter`s) keyed by character. The algorithm is
unchanged; the auxiliary space becomes `Θ(|Σ|)` where `|Σ|` is the number of distinct characters in
`p` plus those seen in the window. This is where the `wrong` counter stops being a nicety and starts
being necessary — comparing two dictionaries every step would be `Θ(|Σ|)` per position.

**"What if you only need the number of matches, not the indices?"**
Replace the list with an integer counter. Time is unchanged, and total space drops to `O(1)`
including output, which matters when nearly every window matches.

**"What if `s` arrives as a stream?"**
The algorithm is already online in `s`: it looks only at `s[right]` and `s[right - m]`. Buffer the
last `m` characters in a deque or a ring buffer of size `m`, and the space becomes `Θ(m)`, which is
the minimum for a stream since you must remember what leaves the window.

**"What if you had many patterns to find in one `s`?"**
For patterns of the same length `L`, compute a canonical signature of each window (the tuple of 26
counts, or a rolling hash of it) once and look it up in a set of pattern signatures — `Θ(n)` for
all patterns at once. For patterns of different lengths, run one pass per distinct length. This is
the same idea as *Group Anagrams*, applied to windows instead of words.

**"Can you handle 'anagram with at most `k` character substitutions'?"**
`wrong` alone is no longer enough, because it counts letters not characters. Track
`excess = Σ_c max(0, window[c] - need[c])` instead, maintained the same incremental way; a window is
within `k` substitutions exactly when `excess <= k`.

**"Why not just hash each window?"**
A rolling hash of the *sorted* window would work but is awkward to maintain. A commutative hash —
for example `Σ prime[c]^count[c]` or a sum of random 64-bit values per character — updates in `O(1)`
and gives a probabilistic anagram test. It is a real technique for huge alphabets, but it trades
certainty for speed, and here the count vector is already exact and `O(1)`.

---

# 21. Alternative Optimal Approach

**Maintain the counts incrementally but compare the two vectors directly.**

This drops the `wrong` bookkeeping and asks Python to compare the lists on each full window:

```python
from typing import List


class Solution:
    def findAnagrams(self, s: str, p: str) -> List[int]:
        n, m = len(s), len(p)
        if m > n:
            return []

        need = [0] * 26
        window = [0] * 26
        for ch in p:
            need[ord(ch) - ord('a')] += 1

        result = []
        for right in range(n):
            window[ord(s[right]) - ord('a')] += 1
            if right >= m:
                window[ord(s[right - m]) - ord('a')] -= 1
            if right >= m - 1 and window == need:
                result.append(right - m + 1)

        return result
```

- **Time:** `Θ(26n + m)` = `Θ(n + m)` — same complexity class, roughly 10× more work per step in
  the abstract machine.
- **Space:** identical, `O(1)` auxiliary.

It is genuinely worth knowing, for two reasons that pull in opposite directions. In an interview it
is the version to write *first*: it is six lines shorter, has no `wrong` initialisation to get
wrong, and is much harder to break under pressure — then you say "and if the alphabet weren't a
constant I'd track the number of mismatched letters instead of comparing the vectors", which shows
the deeper understanding without risking the bug. In real CPython it is often *faster*, because
`window == need` is a C-level list comparison of 26 small integers while the branchy version runs
four interpreted comparisons per character.

The version in section 9 is still the one to understand, because its cost does not depend on the
alphabet size — and that is what makes the technique transfer to problems where `|Σ|` is not 26.

A third variant worth one line: `collections.Counter` with `+=`/`-=` and `del` when a count hits
zero, comparing `Counter` objects. It reads nicely, but each comparison is a dict comparison and
each update hashes a character, so it carries constant factors for no asymptotic gain.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Fixed-width sliding window over a 26-slot count vector, with a mismatch counter
**Brute Force:** `Counter(s[i:i+m]) == Counter(p)` for every start index `i`
**Brute Time:** `Θ(m(n-m))`, worst at `m = n/2` ≈ `2.25 × 10^8` operations
**Bottleneck:** Each window is recounted from scratch although it shares `m-1` characters with the
previous one
**Key Insight:** Sliding one step changes exactly two counts, so both the counts *and* the verdict
can be maintained instead of recomputed; track "how many letters disagree" and test it against 0
**Optimal Algorithm:** One pass with `right`; insert `s[right]`, evict `s[right-m]` once
`right >= m`, repair `wrong` after each `±1`, append `right-m+1` when `right >= m-1` and `wrong == 0`
**Optimal Time:** `Θ(n + m)` — every character enters once and leaves once
**Optimal Space:** `O(1)` auxiliary (52 integers); output `O(k)` for `k` matches
**Invariant:** After step `right`, `window` holds the counts of `s[right-m+1..right]` and `wrong`
is the number of letters where `window` and `need` disagree
**Main Edge Case:** `len(p) > len(s)` → return `[]` before touching any index
**Main Coding Trap:** Collect **all** matches — no early return — and append the window's *start*
(`right - m + 1`), not `right`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files; there are no source directories and no
Python or other implementation files in it. A search by problem title, by the LeetCode slug
`find-all-anagrams-in-a-string`, and by the normalised filename
`156_find_all_anagrams_in_a_string` found nothing to audit.

If code appears here later, the four checks are: (a) does it return **every** start index rather
than stopping at the first match; (b) does it guard `len(p) > len(s)` before doing index arithmetic;
(c) does it compare letter *counts* rather than letter sets, so `"aa"` is not accepted for `p = "ab"`;
and (d) is the reported index the window's start (`right - m + 1`) rather than its end.
