# Longest Substring with At Least K Repeating Characters

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/longest-substring-with-at-least-k-repeating-characters
**Topics:** Hash Table, String, Divide and Conquer, Sliding Window
**Main Pattern:** Divide and conquer on an impossible character (split at forbidden positions)
**CSV Position:** 153
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given a lowercase string `s` and an integer `k`, find the length of the **longest contiguous
substring** in which **every letter that appears inside it appears at least `k` times**. If no
such substring exists, return 0.

The wording detail that decides everything:

> The condition is on the letters **present in the substring**, not on the letters of `s`.

A letter that does not occur in the chosen window is unconstrained — it has frequency 0 inside the
window and that is fine. So `"ababb"` is valid for `k = 2` (a appears twice, b three times) even
though the surrounding string also contains a `c` that appears only once. If the condition applied
to all 26 letters, almost nothing would ever be valid.

Other things that matter:

- **Substring, not subsequence.** Contiguous. You cannot skip the offending character in the
  middle; you have to cut around it.
- **Alphabet is exactly 26 lowercase letters.** That tiny fixed bound is not decoration — it
  becomes the constant factor in both accepted solutions, and it is what makes "try every possible
  number of distinct characters" a legal move.
- Constraints: `1 <= len(s) <= 10^4`, `1 <= k <= 10^5`. Note that **`k` can exceed `len(s)`** —
  `k` goes up to 10⁵ while the string only reaches 10⁴ — in which case the answer is always 0.
  That asymmetry is a deliberate trap.
- The empty substring vacuously satisfies the condition, which is why "no valid substring" is
  reported as length 0 rather than `-1`.

What makes this genuinely hard: the shape screams "sliding window" — a string, substrings, a
frequency condition — and **the sliding window does not work here**, at least not in its standard
form. The interesting content of the problem is understanding *why* the reflex fails, which is
covered in section 6.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate, and immediately pin down that the constraint applies only to characters present in the
   window.
2. Work a tiny example that shows a valid window is not just "one long run".
3. Say "my reflex is a sliding window" and then **test that reflex out loud** on a two-character
   example instead of coding it. Discovering the non-monotonicity yourself is the strongest
   possible signal in this problem.
4. Name the brute force, price it, and then look for a way to eliminate whole families of
   substrings at once.

Something you could actually say:

> "I need the longest contiguous stretch where every letter inside it shows up at least k times —
> letters outside the stretch don't matter. For `ababbc` with k = 2, `ababb` works: a twice, b
> three times; the c at the end breaks it because c only appears once.
>
> My first instinct is a sliding window, but let me check whether that's justified before I write
> it. The usual template needs the badness of a window to be fixable by shrinking. Here, if my
> window is bad because some letter appears only once, I could fix it either by shrinking that
> letter out, *or* by growing to pick up more copies of it. So the repair rule is ambiguous — the
> predicate isn't monotone in the window size, and the standard template has no justification.
>
> So let me start with the honest brute force — every substring, check its counts — and then look
> for structure. One thing I notice: if a letter appears fewer than k times in the entire string,
> it can never be inside any valid substring, so it acts like a wall and cuts the problem into
> independent pieces."

---

# 3. Clarifying Questions

- "Substring" means contiguous, not a subsequence — confirming?
- Does the frequency requirement apply to every letter of the alphabet, or only to letters that
  actually occur in the chosen substring? (Only the latter; this is the crux and worth
  confirming.)
- Can `k` be larger than `len(s)`? (Yes — up to 10⁵ against a 10⁴ string — so the answer can be
  forced to 0 by `k` alone.)
- Is the alphabet guaranteed lowercase `a`–`z`, or should I write it for an arbitrary alphabet?
  (The bound of 26 changes what counts as an acceptable complexity.)
- Do you want the length only, or the substring itself?
- If several substrings tie at the maximum length, is any of them acceptable? (For "length only"
  it does not matter; it matters for the follow-up.)

**Which constraints actually decide the algorithm:** `n <= 10^4` makes the O(n²) brute force about
10⁸ character-count updates in Python — comfortably over the time limit (tens of seconds), so
quadratic is out even though it is not astronomically bad. The **alphabet size of 26** is the
constraint that shapes both solutions: it caps the recursion depth of the divide-and-conquer at 26
and makes "loop over every possible distinct-character count" a 26-iteration outer loop rather
than an intractable one. `k <= 10^5` with `n <= 10^4` is the reminder to handle `k > n` without
special-casing it by hand.

---

# 4. What Should I Notice?

### "the frequency of **each character in this substring**"

The condition is a property of the window as a whole — it quantifies over the letters present.
That is different from a local condition (like "no repeats", problem 003) which can be checked
incrementally as a window moves. A whole-window condition is precisely the kind that breaks the
usual two-pointer bookkeeping, so this phrase should make you *check* monotonicity rather than
assume it.

### A character with fewer than `k` occurrences in a range is a wall

This is the key observation of the problem, and it is worth deriving slowly. Suppose the letter
`c` appears only 1 time in the whole string and `k = 3`. Can any valid substring contain that
occurrence of `c`? No: a substring containing it would contain `c` at least once and at most once,
so `c`'s count inside it is 1 < 3, and the substring is invalid by definition.

So that position is **forbidden**. Every valid substring lies entirely to the left of it or
entirely to the right of it. The problem has just decomposed into two strictly smaller, completely
independent subproblems — and the pieces no longer contain `c` at all, so the alphabet shrinks.

Generalise the shape: **when you can prove some element can never appear in any valid answer, it
becomes a separator and the problem splits.** That is a divide-and-conquer signal, and it shows up
whenever an element is "globally impossible" rather than "locally inconvenient".

### Only 26 letters

Two consequences. First, the splitting above can happen at most 26 times before there are no
letters left to eliminate, so the recursion is at most 26 deep — no recursion-limit risk, and a
provable bound on the work. Second, an entirely different attack becomes available: the number of
**distinct characters** in the optimal answer is an integer between 1 and 26, so we can afford to
*guess* it — all 26 possibilities — and solve each guess separately.

### The validity predicate is not monotone in window size

Take `s = "aabbbb"`, `k = 2`, and pin the left end at index 0. Extend the right end one step at a
time:

| window | `a` count | `b` count | valid? |
| ------ | --------: | --------: | ------ |
| `a` | 1 | 0 | no |
| `aa` | 2 | 0 | **yes** |
| `aab` | 2 | 1 | no |
| `aabb` | 2 | 2 | **yes** |
| `aabbb` | 2 | 3 | **yes** |
| `aabbbb` | 2 | 4 | **yes** |

Valid → invalid → valid as the window grows. The standard sliding-window template needs one of two
monotonicity properties to be true ("once bad, always bad as you grow" or "good windows have good
sub-windows"), and **neither holds here**. Noticing this table is the difference between solving
the problem and writing a plausible-looking wrong answer.

---

# 5. Brute-Force Approach

## Intuition

Enumerate every substring and check it. To avoid recounting from scratch for each substring, fix
the left end and extend the right end one character at a time, maintaining a 26-slot count array
that is updated by a single increment per step. Then a substring is valid exactly when every
non-zero count is at least `k`.

## Algorithm

1. `best = 0`.
2. For each `start` in `0 .. n-1`:
3. &nbsp;&nbsp;Reset a 26-entry count array to zeros.
4. &nbsp;&nbsp;For each `end` in `start .. n-1`:
5. &nbsp;&nbsp;&nbsp;&nbsp;Increment the count of `s[end]`.
6. &nbsp;&nbsp;&nbsp;&nbsp;If every count is either 0 (letter absent) or `>= k`, the substring
   `s[start..end]` is valid — update `best` with its length `end - start + 1`.
7. Return `best`.

Step 6 is where the "only letters present are constrained" reading is encoded: `count == 0` is
explicitly allowed.

## Python Code

```python
class SolutionBrute:
    def longestSubstring(self, s: str, k: int) -> int:
        n = len(s)
        best = 0

        for start in range(n):
            counts = [0] * 26
            for end in range(start, n):
                counts[ord(s[end]) - ord('a')] += 1
                # Every letter that occurs in s[start..end] must occur >= k times.
                if all(count == 0 or count >= k for count in counts):
                    best = max(best, end - start + 1)

        return best
```

## Time Complexity

**O(26 · n²).** The outer loop runs `n` times; for a fixed `start` the inner loop runs `n - start`
times, giving `n(n+1)/2 ≈ n²/2` iterations in total. Each iteration does one O(1) increment plus
the validity scan over all 26 counters, so the constant is 26 rather than 1. At `n = 10^4` that is
roughly `5·10^7 × 26 ≈ 1.3·10^9` elementary operations in interpreted Python — minutes, not
seconds.

You can shave the 26 by maintaining two counters incrementally (`distinct` letters in the window
and how many of them have already reached `k`), which makes the check O(1) and the total
**O(n²)** — still about `5·10^7` Python loop iterations, still too slow, and now with more state
to get wrong. It is not worth it for a baseline you intend to replace.

## Space Complexity

**O(1)** auxiliary — one fixed 26-entry array, reallocated per `start` but never growing with `n`.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste: **it examines substrings that provably cannot be valid, over and over.**

Take `s = "abcdefghij…"` with all letters distinct and `k = 2`. Every one of the ~`n²/2`
substrings gets built and checked, and every single one fails, because *no* letter occurs twice
anywhere in the string. One pass over `s` — a single frequency count — would have proven the
answer is 0. The brute force has no mechanism for using global information to eliminate a family
of candidates; it can only reject them one at a time.

The same waste in milder form is everywhere: as soon as a window contains one hopeless character,
every window that also contains that character is doomed, yet the brute force will happily test
all `O(n²)` of them.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinguishable kinds of repetition:

1. **Rejecting doomed windows one at a time.** If `s[p]` is a character whose count in the whole
   string is below `k`, then *every* substring straddling position `p` is invalid. There are up to
   `p · (n - p)` such substrings — quadratically many — and the brute force checks each one
   individually, reaching the same conclusion from the same cause every time.
2. **Recounting the same characters.** Even with the incremental count array, every restart of the
   outer loop rebuilds counts for a region already counted from a different starting point.

The first is the big one, and it is the one with structure to exploit.

## What information do I wish I had?

> "I wish I knew a position that no valid substring is allowed to cross. Then I could cut the
> string there and never again consider anything that spans the cut."

That wish is grantable, and cheaply: **count the characters of the current range once.** Any
character whose count in the range is below `k` gives exactly such a position — in fact one
position per occurrence. This is a global fact obtained in a single O(length) pass that kills
quadratically many candidates at once.

### The rival wish, and why it fails

The other instinct is:

> "I wish I could slide a window and repair it locally, like every other substring problem."

Test the wish before spending time on it. The sliding-window template is:

```python
class SolutionNaiveWindow:          # BROKEN -- kept only to show what goes wrong
    def longestSubstring(self, s: str, k: int) -> int:
        counts = [0] * 26
        left = 0
        best = 0

        for right in range(len(s)):
            counts[ord(s[right]) - ord('a')] += 1
            while any(0 < count < k for count in counts):   # "repair" by shrinking
                counts[ord(s[left]) - ord('a')] -= 1
                left += 1
            best = max(best, right - left + 1)

        return best
```

On `s = "aabbbb"`, `k = 2` this returns **0**, when the correct answer is **6** (the whole string:
a twice, b four times). It collapses because the very first character makes the window "bad" —
`a` appears once — and the loop's only repair is to shrink, so it throws that `a` away before the
second `a` ever arrives. The same happens on `ababbc`, `k = 2`: it returns 0 against the correct 5.

The reason is exactly the table in section 4: **the validity predicate is not monotone in window
size.** A window can be bad because a letter is *too rare*, and rarity is fixed by **growing**, not
shrinking. The template only knows how to shrink, so it cannot be correct. This is the general
lesson: a sliding window is licensed by monotonicity, not by the problem having the word
"substring" in it. Always name the monotone property before reaching for two pointers.

## What data structure or technique provides that?

**Divide and conquer, splitting on a character that cannot appear.**

For the current range:

- count its characters (a `Counter`, or a 26-slot array);
- if **no** character in the range falls below `k`, the whole range is valid and its own length is
  the answer for that range — no recursion needed;
- otherwise pick any character `c` with count `< k` in the range. Every valid substring inside the
  range must avoid every occurrence of `c`, so split the range at each occurrence of `c` and
  recurse on the gaps. The answer for the range is the best answer among the gaps.

Each recursive call works on a range whose alphabet is the parent's alphabet **minus `c`**, so the
nesting can only go 26 deep. That bound is what turns a recursion that superficially looks like it
could be `O(n)` deep into something linear.

### Restoring monotonicity instead — the other accepted solution

There is a second, equally valid route: rather than abandoning the sliding window, **add a
constraint that is monotone** and enumerate over it. Fix a number `t` and search only among windows
containing **exactly `t` distinct letters**. Now:

- "at most `t` distinct letters" *is* monotone — removing characters from a window can never
  increase its distinct count — so the classic "shrink from the left while the window has too many
  distinct letters" repair is justified;
- inside that constrained search we additionally track how many of those `t` letters have reached
  count `k`, and record the window whenever all `t` have;
- the true optimum has some distinct count `t* ∈ [1, 26]`, so running the scan for all 26 values of
  `t` and taking the maximum is exhaustive.

Same asymptotics, no recursion. It is written out in section 21.

## What complexity does that remove?

From **O(26 · n²)** to **O(26 · n)** — quadratic to linear in `n`, with a constant tied to the
alphabet size rather than the string length.

For the divide and conquer, the accounting is: the segments at a given recursion depth are pairwise
disjoint substrings of `s`, so their total length is at most `n`, and the work in a segment is
linear in its own length. That makes each depth level O(n), and there are at most 26 levels. At
`n = 10^4` that is around 2.6·10⁵ character operations instead of 1.3·10⁹ — four orders of
magnitude.

---

# 7. Optimal Approach

## Core Idea

Solve the problem on a range `s[start:end)` recursively:

1. If the range is shorter than `k` it cannot contain a valid non-empty substring at all — a valid
   substring has some character occurring `k` times, so its length is at least `k`. Return 0.
2. Count the characters of the range.
3. If every character present occurs at least `k` times, the entire range is itself valid, and no
   substring of it can be longer. Return `end - start`.
4. Otherwise take a character `c` whose count is below `k`. It is forbidden everywhere in this
   range. Walk the range, cut at each occurrence of `c`, recurse on each gap (including the gap
   after the final occurrence), and return the largest result.

## Why This Works

Step 3 is the only place a positive answer is produced, and it produces the length of a range that
has just been verified valid — so the algorithm never overstates.

Step 4 never loses the true answer: let `T` be any valid substring inside the range. If `T`
contained an occurrence of `c`, then `c`'s count inside `T` would be at least 1 and at most `c`'s
count in the whole range, which is `< k` — contradicting `T`'s validity. So `T` contains no `c`,
which means `T` fits entirely inside one of the gaps between consecutive occurrences of `c`. The
recursion examines every gap, so `T` is examined. Taking the maximum therefore returns the true
optimum.

Step 1 is a shortcut, not a requirement — without it the recursion still terminates and still
returns 0 for short ranges — but it prunes a lot of pointless splitting on tiny fragments.

## Invariant

**`longest_in(start, end)` returns the length of the longest substring of `s[start:end)` in which
every character present occurs at least `k` times — 0 if only the empty substring qualifies.**

Two structural facts keep that recursion finite and cheap:

- **Every recursive call is made on a range that contains no occurrence of `c`.** The set of
  distinct characters available to a child is therefore a strict subset of its parent's. Since a
  parent's set has at most 26 members, the nesting depth is at most 26 — no recursion-limit risk,
  and no need to raise Python's limit.
- **The ranges produced at one level are pairwise disjoint** (they are the gaps between the
  occurrences of a single character), so the total length processed at any fixed depth is at most
  `n`. This is what makes the per-level cost O(n) rather than something quadratic.

---

# 8. Step-by-Step Optimal Algorithm

1. Define a helper `longest_in(start, end)` over the half-open range `s[start:end)`; call it
   initially with `(0, len(s))`.
2. If `end - start < k`, return 0. A valid non-empty substring needs at least `k` characters.
3. Build a frequency map of `s[start:end)`.
4. Scan the map's entries. If none has a frequency below `k`, return `end - start`: the whole range
   is valid.
5. Otherwise let `char` be the first entry found with frequency `< k`.
6. Set `best = 0` and `piece_start = start`.
7. For `i` from `start` to `end - 1`: if `s[i] == char`, then the gap `[piece_start, i)` is a
   maximal `char`-free piece — set `best = max(best, longest_in(piece_start, i))` and set
   `piece_start = i + 1`.
8. After the scan, handle the trailing piece: `best = max(best, longest_in(piece_start, end))`.
   **Forgetting this line is the most common implementation bug** — it drops everything after the
   last occurrence of `char`.
9. Return `best`.

Note that step 4 returns the full range length rather than continuing to search: no substring can
be longer than the range that contains it, so once the range itself is valid we are finished with
it.

---

# 9. Optimal Python Solution

```python
from collections import Counter


class Solution:
    def longestSubstring(self, s: str, k: int) -> int:
        def longest_in(start: int, end: int) -> int:
            """Longest valid substring inside the half-open range s[start:end)."""
            if end - start < k:
                return 0

            counts = Counter(s[start:end])

            for char, freq in counts.items():
                if freq < k:
                    # `char` can never sit inside a valid substring of this range,
                    # so every valid substring lies strictly between its occurrences.
                    best = 0
                    piece_start = start
                    for i in range(start, end):
                        if s[i] == char:
                            best = max(best, longest_in(piece_start, i))
                            piece_start = i + 1
                    best = max(best, longest_in(piece_start, end))
                    return best

            # No offending character: the whole range is already valid.
            return end - start

        return longest_in(0, len(s))
```

---

# 10. Optimal Complexity

## Time Complexity

**O(26 · n)** — that is, linear in `n` with the alphabet size as the constant.

Derivation, level by level:

- **Cost of one call on a range of length `L`.** `Counter(s[start:end])` copies and scans the range:
  O(L). Iterating `counts.items()` visits only the characters actually present, which is at most
  `min(26, L) <= L`. The splitting scan walks the range once: O(L). So one call costs O(L),
  excluding its children.
- **Cost of one recursion level.** The ranges at a fixed depth are disjoint substrings of `s`, so
  their lengths sum to at most `n`. Level cost is therefore O(n).
- **Number of levels.** Each child's alphabet excludes the parent's chosen `char`, so the number of
  distinct characters strictly decreases with depth. Starting from at most 26, the depth is at most
  26.

Total: **O(26 · n) ≈ O(n)** for a fixed lowercase alphabet. For `n = 10^4` this is a few hundred
thousand character operations.

Worth stating honestly: 26 levels is a worst case that requires a specifically adversarial string
(each level must eliminate exactly one letter). Typical inputs bottom out in two or three levels.
The verification script builds a 26-letter staggered string precisely to exercise the deep case and
confirms it still runs in milliseconds.

## Space Complexity

**O(n)** as written, **O(26 · 26) = O(1)** if you want to be strict about it.

The `O(n)` comes from `Counter(s[start:end])` materialising a copy of the range — at the top level
that copy is the whole string. Each of the at-most-26 stack frames holds a `Counter` of at most 26
entries plus a handful of integers, so the frames themselves are O(26 · 26) = O(1). If the copying
bothers you (it should, if the interviewer asks about memory), replace the slice with a 26-slot
array filled by a loop over `range(start, end)` indexed by `ord(s[i]) - ord('a')`, then scan those
26 slots for one with a count strictly between 0 and `k`. Same asymptotic time, auxiliary space
down to O(1).

The `Counter` version is written above because it is shorter to produce under pressure and because
iterating `counts.items()` — only the letters actually present — is what keeps the per-call cost
O(L) rather than O(L + 26), which is what the level-by-level accounting above depends on.

---

# 11. Why Is This Optimal?

Linear in `n`, and `Ω(n)` is a valid lower bound: any correct algorithm must read every character,
because changing a single character can change the answer (flip one letter of `"aaa"` with `k = 3`
and the answer drops from 3 to 0), and an algorithm that never read that position could not notice.
So O(n) time for a fixed alphabet is asymptotically optimal.

The honest caveats:

- The **26 factor is not proven necessary**. Both accepted solutions carry it — the divide and
  conquer as recursion depth, the sliding window as an outer loop — and no materially simpler
  linear algorithm without it is known at interview level. Describe this as "linear in `n` for a
  fixed alphabet", not as "provably optimal in every parameter".
- Space cannot go below O(1) auxiliary, and the in-place-counting variant already achieves that,
  so there is nothing left to buy there.

This is the standard interview-optimal solution; the tradeoff worth naming is recursion (elegant,
short, 26 frames deep) versus the iterative window (no recursion, 26 passes over the string,
easier to reason about under a stack-depth constraint).

---

# 12. Correctness Reasoning

Prove `longest_in(start, end)` satisfies the invariant of section 7, by induction on the number of
distinct characters in the range.

**Base case — the range's characters are all frequent enough.** Then the whole range satisfies the
condition, and no substring can exceed its container's length, so `end - start` is the maximum.
Returned by the final line. Correct.

**Base case — the range is shorter than `k`.** A valid non-empty substring contains at least one
character, and that character must occur at least `k` times inside it, so its length is `>= k`.
A range shorter than `k` cannot contain one, so only the empty substring qualifies and 0 is
correct.

**Inductive step.** Suppose some character `c` has frequency `f < k` in the range. Let `T` be an
arbitrary valid substring of the range.

- `T` cannot contain any occurrence of `c`: if it did, `c`'s frequency in `T` would be between 1
  and `f`, hence `< k`, contradicting `T`'s validity.
- Therefore `T` lies entirely within one maximal `c`-free gap of the range. The algorithm
  enumerates exactly those gaps: `[start, i₁)`, `(i₁, i₂)`, …, `(i_f, end)` where `i₁ … i_f` are the
  positions of `c`. Each gap contains only characters distinct from `c`, so its distinct-character
  count is strictly smaller and the induction hypothesis applies: each recursive call returns the
  true optimum for its gap.
- `best` is the maximum over the gaps, so it is `>= |T|` for every valid `T`, and it is achieved by
  some genuinely valid substring (the recursion only ever returns lengths of verified-valid
  ranges). Hence it is the true optimum.

**Termination.** Every recursive call is on a range whose distinct-character set strictly shrinks,
and the set starts finite (≤ 26), so the recursion cannot descend more than 26 levels. Within a
level, each call's scan is a bounded `for` over a finite range.

**No overcounting.** The only positive value ever returned comes from the "whole range is valid"
line, so every reported length corresponds to an actual valid substring; the algorithm cannot
invent a length that no substring achieves. The verification script asserts this independently:
for every tested input, it checks that a substring of the returned length really does satisfy the
condition.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `k = 1` | `s = "abcde", k = 1` → `5` | Special-casing `k = 1`, or splitting on characters with frequency 1 | No character has frequency `< 1`, so the first count scan returns the whole length immediately |
| `k` larger than the string | `s = "ab", k = 100000` → `0` | Recursing pointlessly, or an index error on an empty piece | `end - start < k` returns 0 at the very first call |
| Minimum input | `s = "a", k = 1` → `1`; `s = "a", k = 2` → `0` | Loop bounds that skip a length-1 range | Length-1 range with `k = 1` has no offending letter → returns 1; with `k = 2` the short-range guard returns 0 |
| No valid substring anywhere | `s = "abab", k = 3` → `0` | Returning `-1`, or returning the last piece's length instead of `max` | Every letter is below `k`, every split yields pieces shorter than `k`, so 0 propagates up |
| Splitter at the very end | `s = "aaacb", k = 3` → `3` | Forgetting the trailing piece after the last occurrence — or, symmetrically, the leading piece | The scan handles interior cuts and the line after the loop handles the final gap |
| Splitter at the very start | `s = "bcaaa", k = 3` → `3` | An initial `piece_start` set to 0 rather than `start`, breaking nested calls | `piece_start` is initialised to `start`, not to 0, so sub-ranges cut correctly |
| Nested splitting (two levels) | `s = "bbcaaadb", k = 3` → `3` | Assuming one split suffices; returning after the first level | Each gap is solved by a full recursive call, which may split again on a different letter |
| Answer is the whole string | `s = "aaabbb", k = 3` → `6` | Always recursing, never checking "is this range already valid?" | The "no offending character" branch returns `end - start` without recursing |
| Interleaved letters, no long run | `s = "aabcbbc", k = 2` → `7` | Assuming a valid substring must be a contiguous run of one letter | Counting is over the whole range, so interleaving is irrelevant |
| Maximum size | `n = 10^4`, 26 letters | Recursion-depth errors, or O(n²) behaviour hidden in slicing | Depth ≤ 26 by the alphabet argument; each level costs O(n) |

---

# 14. Dry Run the Optimal Solution

`s = "bbcaaadb"` (indices 0–7), `k = 3`. Expected answer: **3** (the run `"aaa"`).

Character counts of the whole string: `b:3, c:1, a:3, d:1`. `Counter` preserves first-appearance
order, so the scan meets `b` first (fine, 3 ≥ 3), then `c` (1 < 3) — `c` is the splitter.

| call | range | substring | counts | first char with freq < k | action |
| ---- | ----- | --------- | ------ | ------------------------ | ------ |
| 1 | `[0, 8)` | `bbcaaadb` | b:3, c:1, a:3, d:1 | `c` at index 2 | split → recurse on `[0,2)` and `[3,8)` |
| 2 | `[0, 2)` | `bb` | — | — | length 2 < k = 3 → **return 0** |
| 3 | `[3, 8)` | `aaadb` | a:3, d:1, b:1 | `d` at index 6 | split → recurse on `[3,6)` and `[7,8)` |
| 4 | `[3, 6)` | `aaa` | a:3 | none | whole range valid → **return 3** |
| 5 | `[7, 8)` | `b` | — | — | length 1 < k = 3 → **return 0** |
| 3 (resume) | `[3, 8)` | — | — | — | `max(3, 0)` → **return 3** |
| 1 (resume) | `[0, 8)` | — | — | — | `max(0, 3)` → **return 3** |

Two things to notice. Call 3 splits on `d`, a *different* letter from call 1's `c` — each level
eliminates its own letter, which is why the depth is bounded by the alphabet. And call 5 exists
only because of the "trailing piece" line after the split loop; drop that line and the `b` at index
7 would be silently ignored (harmless here, but fatal when the trailing piece holds the answer, as
in `"bcaaa"`).

---

# 15. How I Would Explain This While Coding

> "The brute force is every substring with a rolling count array — O(n²) with a factor of 26 for
> the check — and it's too slow at n = 10⁴. Before optimising I want to check whether a sliding
> window is even legal here, and it isn't: with `aabbbb` and k = 2, growing the window from the
> left end gives invalid, valid, invalid, valid, valid, valid. The predicate isn't monotone in the
> window size, so 'shrink whenever the window is bad' has no justification — a window can be bad
> because a letter is too *rare*, and that's fixed by growing, not shrinking.
>
> So instead I'll use a fact the brute force ignores. If a letter appears fewer than k times in the
> range I'm looking at, no valid substring can contain it — its count inside would be at most the
> count in the range, which is already too small. That letter is a wall. I cut the range at every
> occurrence of it and solve the gaps independently.
>
> The recursion is: if the range is shorter than k, return 0. Count the range. If nothing is below
> k, the whole range is valid, so return its length. Otherwise pick a letter that is below k, walk
> the range cutting at each of its occurrences, recurse on each gap — including the piece after the
> last occurrence, which is the line people forget — and return the maximum.
>
> Each recursive call works on a range that no longer contains the letter we split on, so the
> alphabet strictly shrinks and the recursion is at most 26 deep. The ranges at one depth are
> disjoint, so each level costs O(n). That's O(26n) time, and O(1) extra space if I count in place
> instead of slicing."

---

# 16. How I Should Code It in an Interview

1. Write the helper over **index bounds**, `longest_in(start, end)` with `end` exclusive, not over
   substrings. It keeps the slicing cost visible and makes the "trailing piece" line obvious.
2. Put the `if end - start < k: return 0` guard first. It is one line and it removes an entire
   class of tiny-fragment recursion.
3. Count with `Counter(s[start:end])` and iterate `counts.items()` — say out loud that iterating
   the map (not all 26 slots) is what keeps a call O(range length).
4. Inside the `freq < k` branch, do the split **and return from inside the branch**. Do not fall
   through to the "whole range is valid" line.
5. Initialise `piece_start = start`, not `0`. With index-based recursion, `0` is right only for the
   top-level call and silently wrong for every nested one.
6. After the split loop, write `best = max(best, longest_in(piece_start, end))` **before**
   returning.
7. The final line, reached only when no character is short, is `return end - start`.

Order-of-operations traps that actually bite here:

> **Handle the trailing piece after the loop.** The loop only recurses when it *sees* an occurrence
> of the splitter, so the region after the last occurrence is never visited from inside it. On
> `"bcaaa"` with `k = 3`, the splitter `b` occurs at index 0 and the answer `"aaa"` lives entirely
> in the trailing piece — omit that line and you return 0 instead of 3.

> **Check "is this range already valid?" before splitting, not after.** If you always split first,
> you recurse forever on ranges that need no work; and the whole-range-valid case is the only place
> a positive answer is ever produced.

> **Do not raise the recursion limit "just in case".** The depth bound is 26, proven by the
> shrinking alphabet. If you feel the urge to call `setrecursionlimit`, it means you have not
> convinced yourself of the bound — go back and state it instead.

> **Do not add a "start from the longest window and shrink" outer loop.** Length is not monotone
> here either (section 4's table), so trying lengths in decreasing order and stopping at the first
> hit is not a valid shortcut — it just re-derives the brute force with worse constants.

If you prefer a shorter spelling, the same recursion in three lines is:

```python
from collections import Counter


class SolutionSplit:
    def longestSubstring(self, s: str, k: int) -> int:
        for char, freq in Counter(s).items():
            if freq < k:
                return max(self.longestSubstring(piece, k)
                           for piece in s.split(char))
        return len(s)
```

It is correct and very quick to write, but say the cost out loud: `str.split` materialises a copy
of every piece, so it does the same asymptotic work while allocating O(n) of new strings per level.
Fine for an interview; the index version is what you would ship.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "ababbc", k = 2
Expected: 5
The official example with a single trailing splitter. Catches an implementation that returns
the whole string length without checking, and confirms interleaved letters are handled.
```

```text
s = "aabbbb", k = 2
Expected: 6
The non-monotonicity witness. Any sliding-window-with-shrinking solution returns 0 or 4 here.
If your answer isn't 6, you reached for the wrong template.
```

```text
s = "bcaaa", k = 3
Expected: 3
The answer lives in the piece after the last splitter. Catches the missing
`max(best, longest_in(piece_start, end))` line after the split loop.
```

```text
s = "bbcaaadb", k = 3
Expected: 3
Two levels of splitting on two different letters. Catches an implementation that splits once
and then evaluates the pieces without recursing.
```

```text
s = "abab", k = 3      and      s = "ab", k = 100000
Expected: 0            and      0
No valid substring, and k larger than the whole string. Catches a -1 return, an empty-range
crash, and a missing short-range guard.
```

```text
s = "a" * 10000, k = 1
Expected: 10000
Maximum size, single letter, trivial k. Catches accidental O(n^2) behaviour and confirms the
"already valid" fast path returns without recursing.
```

---

# 18. Common Interview Mistakes

- **Reaching for a sliding window because the problem says "substring".** The template needs a
  monotone predicate and this one is not monotone. Writing it costs you both the time and the
  credibility, since it fails on inputs as small as `"aabbbb"`.
- **Reading the condition as "every letter of the alphabet must appear `k` times".** Then nothing
  is ever valid unless the substring contains all 26 letters. Restate the condition in your own
  words before coding.
- **Forgetting the piece after the last splitter occurrence.** The single most common bug in the
  divide-and-conquer version, and it passes both official examples, so it survives casual testing.
- **Recursing on substring copies without noticing the allocation.** `s.split(char)` is fine if you
  say why; silently doing it while claiming O(1) space is not.
- **Splitting on a character with frequency `>= k`.** Only characters *below* the threshold are
  forbidden. Splitting on a frequent one is not just wasteful, it is wrong — it can cut a valid
  substring in half.
- **Using the string's global counts inside a recursive call.** The counts must be recomputed for
  the current range: a letter can be frequent overall and rare inside a piece.
- **Assuming a valid substring is a run of one repeated character.** `"aabcbbc"` with `k = 2` is
  valid in full, length 7, with no run longer than 2.
- **Raising the recursion limit instead of proving the depth bound.** The bound is 26 and comes
  from the strictly shrinking alphabet; if you cannot state it, you do not yet understand why the
  algorithm is linear.

---

# 19. Pattern Recognition

## Main Pattern

**Divide and conquer on a forbidden element.** Identify an element that provably cannot appear in
any valid answer, treat every occurrence of it as a wall, and solve the independent pieces between
the walls recursively.

## What clues should make me think of it?

- The validity condition is a **property of the whole window** (a global count, a global sum) rather
  than something checkable incrementally at the window's edge.
- You can point at an element and say "this can never be part of any answer" using a **cheap global
  computation** (one frequency pass, one min/max, one prefix sum).
- The obvious sliding window fails a monotonicity check — always run that check explicitly before
  discarding the idea *or* before adopting it.
- The recursion has a natural bounded parameter — here the alphabet — that guarantees a shallow
  depth. Without such a bound, splitting can degrade to O(n) depth and O(n²) work.

## When should I NOT use this pattern?

- When **no element is globally impossible** — if every element could appear in some valid answer,
  there is nothing to split on and the recursion never fires.
- When the pieces are **not independent** — splitting is only valid if a solution can never span a
  wall. If solutions may cross the cut, you need a merge step (classic divide and conquer, like
  maximum subarray across the midpoint) rather than a plain maximum over pieces.
- When the predicate **is** monotone: then a plain sliding window is simpler, iterative, and O(n)
  with a constant of 1 rather than 26 (compare 003 *Longest Substring Without Repeating
  Characters*, where "no duplicates" survives shrinking, so two pointers just work).

## Related pattern

**Sliding window with a pinned number of distinct characters** (section 21) attacks the same
problem from the opposite direction: instead of removing the non-monotone part, it *adds* a
monotone constraint and enumerates over it. That "guess the value of the awkward parameter, then
the rest becomes a standard scan" move is worth internalising on its own — it also solves
*at most K distinct characters* problems and shows up in 080 *Length of Longest Subarray With at
Most K Frequency* and 029 *Fruit Into Baskets*, both of which are the monotone case where the guess
is handed to you.

---

# 20. Interview Follow-Ups

**"Return the substring itself, not its length."**
Thread the range through: have the helper return `(length, start_index)` and propagate the winning
pair upwards, or record the best `(start, end)` in an enclosing variable whenever the
"whole range is valid" branch improves on it. No change to the complexity.

**"What if the alphabet is arbitrary — Unicode, or a list of integers?"**
The divide and conquer still works, but the depth bound becomes the number of *distinct* symbols
`D`, which can be as large as `n`. Two consequences: the worst-case time becomes O(n · D), and the
recursion can exceed Python's stack, so convert it to an explicit stack of `(start, end)` ranges.
The sliding-window alternative is worse off — its outer loop over distinct counts becomes `D`
iterations of an O(n) scan for the same O(n · D), with no easy escape.

**"What if the condition were 'each character appears **at most** k times'?"**
That version *is* monotone: shrinking a window can only lower counts, so a violated window is
repaired by shrinking and the standard two-pointer solves it in O(n) with a single pass. Worth
saying explicitly — it shows you understand that the difficulty here comes from the direction of
the inequality, not from the counting.

**"Can you do it without recursion?"**
Yes — the sliding-window-with-fixed-distinct-count solution in section 21 is fully iterative, and
the divide and conquer can be rewritten with an explicit stack of ranges.

**"How would you handle streaming input, where `s` arrives character by character?"**
Badly, in general: the answer depends on global frequencies that a prefix cannot know (a rare
letter may become frequent later). If only append operations happen and queries are occasional,
recomputing from scratch per query is the honest answer; there is no neat incremental structure
here.

**"What is the answer when `k = 1`?"**
`len(s)`, always. Every character trivially occurs at least once. Good sanity check to state
because it exercises the "no offending character" fast path.

---

# 21. Alternative Optimal Approach

**Sliding window with the number of distinct characters pinned.**

The reason the plain window fails is that the validity predicate is not monotone in window size.
The fix is to bolt on a constraint that *is* monotone — "at most `t` distinct characters" — and
enumerate `t` from 1 to 26. For a fixed `t`:

- expand `right`, updating the 26-slot count array;
- track `unique` (distinct letters in the window) and `satisfied` (how many of them have reached
  count `k`);
- while `unique > t`, shrink from the left. This repair is justified: removing a character can only
  keep `unique` the same or lower it, so the constraint is monotone under shrinking;
- whenever `unique == t` **and** `satisfied == unique`, every letter in the window has reached `k`,
  so record the length.

The optimum has some distinct-character count between 1 and 26, so one of the 26 passes finds it.

```python
class SolutionWindow:
    def longestSubstring(self, s: str, k: int) -> int:
        n = len(s)
        distinct_in_s = len(set(s))
        best = 0

        for target_unique in range(1, distinct_in_s + 1):
            counts = [0] * 26
            unique = 0          # distinct letters currently inside the window
            satisfied = 0       # how many of those already occur >= k times
            left = 0

            for right in range(n):
                entering = ord(s[right]) - ord('a')
                if counts[entering] == 0:
                    unique += 1
                counts[entering] += 1
                if counts[entering] == k:
                    satisfied += 1

                # "At most target_unique distinct letters" IS monotone, so the
                # usual shrink-from-the-left repair is valid here.
                while unique > target_unique:
                    leaving = ord(s[left]) - ord('a')
                    if counts[leaving] == k:
                        satisfied -= 1
                    counts[leaving] -= 1
                    if counts[leaving] == 0:
                        unique -= 1
                    left += 1

                if unique == target_unique and satisfied == unique:
                    best = max(best, right - left + 1)

        return best
```

- **Time: O(26 · n).** The outer loop runs at most 26 times; each inner pass moves `right` forward
  `n` times and `left` forward at most `n` times in total (never backwards), so each pass is O(n)
  amortized.
- **Space: O(26) = O(1).** One count array, reused per pass. No recursion at all.

Which to prefer: the divide and conquer is shorter and its insight ("a rare character is a wall")
is the more transferable idea, so it is the better thing to *say*. The window version is easier to
get right under time pressure — no trailing-piece bug, no recursion — and it is the one to reach
for if the interviewer bans recursion or asks about stack depth. Note the two `if counts[...] == k`
tests: they must compare against exactly `k` (on the way up and on the way down), not `>= k`, or
`satisfied` drifts.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Divide and conquer, splitting on a character that cannot appear
**Brute Force:** Every substring, with a rolling 26-slot count array
**Brute Time:** O(26 · n²) — about 1.3·10⁹ ops at n = 10⁴
**Bottleneck:** Doomed windows are rejected one at a time; a character that is globally too rare
invalidates quadratically many substrings, each rediscovered separately
**Key Insight:** If a character occurs fewer than `k` times in a range, no valid substring may
contain it — every occurrence is a wall, and the range splits into independent pieces
**Optimal Algorithm:** Count the range; if nothing is below `k`, return its length; else split at
every occurrence of an offending character and recurse on the gaps (including the trailing one)
**Optimal Time:** O(26 · n) — at most 26 levels, each level's ranges are disjoint so each costs O(n)
**Optimal Space:** O(n) with `Counter(s[start:end])` slicing; O(1) if you count in place
**Invariant:** every recursive call is on a range that excludes the split character, so the
alphabet strictly shrinks and depth ≤ 26
**Main Edge Case:** `"bcaaa"`, `k = 3` → 3 — the answer lives after the last splitter
**Main Coding Trap:** The piece after the final occurrence must be recursed on explicitly, after
the split loop — and the validity predicate is **not** monotone, so a plain sliding window is
wrong (`"aabbbb"`, `k = 2` → 6, not 0)

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no Python files, no
notebooks. Searching by problem title, by the LeetCode slug
`longest-substring-with-at-least-k-repeating-characters`, and by the normalised filename found
nothing to compare against.

If an implementation appears later, the three things to check are: (a) does it recurse on the piece
after the **last** occurrence of the split character, or does it stop at the final cut;
(b) does it recompute frequencies **per range** rather than reusing the whole string's counts
inside nested calls; and (c) if it is a sliding-window solution, does it pin the number of distinct
characters — an unpinned window is unsound here and will return 0 on `"aabbbb"` with `k = 2`.
