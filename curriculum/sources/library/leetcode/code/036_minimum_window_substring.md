# Minimum Window Substring

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/minimum-window-substring
**Topics:** Hash Table, String, Sliding Window
**Main Pattern:** Variable-size sliding window with a satisfied-character counter
**CSV Position:** 36
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given two strings, `s` (length `m`) and `t` (length `n`). We must return the shortest
**contiguous** slice of `s` that contains every character of `t`, counting multiplicity. If no
slice of `s` qualifies, return `""`.

The wording details that change the algorithm:

- **"Substring", not "subsequence".** The answer must be a contiguous block `s[i..j]`. This is
  what makes a sliding window legal at all — a subsequence version of this problem (LeetCode
  727) is a completely different, DP-shaped problem.
- **"Including duplicates."** If `t = "AABC"` we need *two* `A`s inside the window, not one.
  This single clause is what forces a **count map** rather than a set, and it is the detail
  most candidates skim past. `s = "ABC"`, `t = "AABC"` must return `""`.
- **Order inside the window does not matter.** The window has to *contain* the characters of
  `t`; it does not have to contain `t` as a contiguous or ordered piece. For
  `s = "cabefgecdaecf"`, `t = "cae"`, the answer is `"aec"`.
- **Extra characters in the window are fine.** A valid window may contain characters that are
  not in `t` at all, and may contain *more* copies of a needed character than required. We are
  minimising length, not purity.
- **The answer is unique**, so there is no tie-breaking rule to agree on. (Our algorithm happens
  to return the leftmost shortest window anyway, which is worth knowing when you write your own
  brute-force oracle for testing.)
- **Case matters.** `s` and `t` are upper- and lowercase English letters and `'a' != 'A'`.
  `s = "a"`, `t = "A"` returns `""`.
- **`1 <= m, n <= 10^5`.** Both strings are large. `n` can exceed `m`, in which case the answer
  is trivially `""`.

What makes this genuinely Hard is not any one idea — it is that you need *two* separate
observations stacked on top of each other: that the window pointers only ever move forward
(so you never restart), and that window validity can be tracked with a single integer instead
of re-comparing two maps. Getting only the first gives you an `O(m * 52)` solution; getting
neither gives you `O(m^2)`.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and say the word **"multiplicity"** out loud so the interviewer knows you saw
   the duplicates clause.
2. Give a tiny example that is not the one on the page, to prove you understand "contains" is
   about counts and not about order.
3. Name the brute force — all `O(m^2)` substrings — and its cost against `m = 10^5`.
4. State the monotonicity observation that makes a window legal, then go looking for the
   validity check.

Something you could actually say:

> "So I want the shortest contiguous piece of `s` that covers `t` as a multiset. Order inside
> the window doesn't matter, extra junk characters are allowed, but if `t` has two `A`s the
> window needs two `A`s. Quick check: `s = 'abbca'`, `t = 'ab'` — the answer is `'ab'` at the
> front, length 2. And `s = 'a'`, `t = 'aa'` is `''` because I can't find two `a`s.
>
> The obvious thing is to try every substring — `O(m^2)` of them, each needing a containment
> check — which at `m = 10^5` is nowhere near feasible. But there's something useful here:
> if a window is valid, then any window that contains it is also valid. Validity is monotone
> under growth. That's exactly the condition that lets me use two forward-only pointers instead
> of enumerating pairs. Let me start with the brute force and then squeeze out the two things
> it repeats."

---

# 3. Clarifying Questions

- **Is the comparison case-sensitive?** The constraint line says "uppercase and lowercase
  English letters", which strongly implies yes, but confirming costs one sentence and rules out
  a whole class of wrong answers.
- **If several windows tie for the shortest length, which do I return?** LeetCode guarantees
  uniqueness; in a real interview this is worth pinning down, because "leftmost" versus "any"
  changes how you write your test oracle (and it is the reason a naive random test can
  false-alarm).
- **Can `t` contain characters that never appear in `s`?** Yes — then the answer is `""`, and
  a good implementation discovers that naturally rather than pre-scanning for it.
- **Is the alphabet really just the 52 ASCII letters, or should I assume arbitrary Unicode?**
  This decides whether I use a fixed 128-slot array or a hash map, and whether my space bound
  is `O(1)` or `O(n)`.
- **Should the returned value be the substring itself or its `(start, end)` indices?** The
  signature says the string; returning indices and slicing at the end is the same work, but
  worth confirming that the `O(m)` slice at the end is acceptable.

Do *not* ask whether `t` can be longer than `s` — the constraints allow it and it is a
one-line guard, not a design question.

**Which constraints actually decide the algorithm:** `m` and `n` up to `10^5` is the whole
story. `O(m^2)` is `10^10` character operations — dead on arrival. Even `O(m * n)` is `10^10`.
That leaves `O(m + n)`, or `O(m * 52)` if we tolerate an alphabet factor. The follow-up asks
for `O(m + n)` explicitly, which tells you the alphabet factor must be eliminated too — and
that is precisely what the `formed`/`required` counter buys. Separately, "English letters"
means at most 52 distinct keys, so the auxiliary space is a small constant rather than
something that scales with the input.

---

# 4. What Should I Notice?

### "Minimum window" + "substring" = contiguity is fixed, only the endpoints vary

The search space is pairs `(i, j)` with `i <= j`. That is `O(m^2)` candidates, and the answer
is a minimisation over them. Whenever a problem is "optimise over all contiguous ranges", the
first question to ask is: **can I avoid enumerating pairs by moving two pointers forward
only?** The answer is yes exactly when the feasibility predicate is monotone in the window, so
that is what to check next.

### Validity is monotone under growth

If `s[i..j]` contains all of `t`, then so does `s[i..j+1]` — adding a character can never
remove one. Equivalently, for each right endpoint `j` there is a well-defined **largest** left
endpoint `L(j)` such that `s[L(j)..j]` is still valid, and `L` is non-decreasing in `j`. That
"non-decreasing" is the licence to move `left` forward and never back, and it is what collapses
`O(m^2)` pairs into `O(m)` pointer moves. If validity were *not* monotone — e.g. "the window
sums to exactly `k`" over an array containing negatives — a sliding window would be flatly
wrong, and you would need prefix sums plus a hash map instead.

### "Including duplicates" means a count map, not a set

A set answers "is this character present?". We need "are there at least `need[c]` copies?".
So the state is `Counter(t)` (what we need) compared against `Counter(window)` (what we have),
and the comparison is `>=` per key, not equality — surplus copies are allowed.

### The validity test is the real bottleneck, not the enumeration

Once you have two pointers, the loop body still has to answer "is the window valid now?".
Written naively that is `all(window[c] >= need[c] for c in need)` — up to 52 lookups every
time a pointer moves, so `O(m * 52)`. But between two consecutive checks, **exactly one
character's count changed, and it changed by exactly one.** At most one key can therefore have
crossed its threshold. Re-examining the other 51 is pure waste. That observation is the whole
reason this problem is rated Hard rather than Medium, and it is what section 6 turns into the
`formed` counter.

### `m` and `n` up to `10^5`, and a stated `O(m + n)` follow-up

An explicit linear-time follow-up on a problem whose obvious solution has an alphabet factor is
a direct instruction: get rid of the alphabet factor. Sliding window alone does not; sliding
window plus an incrementally maintained satisfaction count does.

---

# 5. Brute-Force Approach

## Intuition

The answer is some substring, so enumerate substrings and keep the shortest valid one. To avoid
rebuilding a counter for every substring from scratch, fix the left endpoint `i` and extend `j`
rightwards, maintaining the window counter incrementally. The moment `s[i..j]` becomes valid we
can stop extending, because every longer window starting at `i` is longer — so the *first*
valid `j` gives the best window for that `i`. Then restart from `i + 1`.

## Algorithm

1. Build `need = Counter(t)`.
2. For each start index `i` in `0 .. m-1`:
   1. Reset an empty `window` counter.
   2. For each end index `j` from `i` upwards:
      1. Add `s[j]` to `window`.
      2. If `window[c] >= need[c]` for every `c` in `need`, then `s[i..j]` is the shortest
         valid window starting at `i`: record it if it beats the best so far, and `break`.
3. Return the best window found, or `""`.

## Python Code

```python
from collections import Counter


class SolutionBrute:
    def minWindow(self, s: str, t: str) -> str:
        need = Counter(t)
        m = len(s)
        best = ""

        for i in range(m):
            window = Counter()
            for j in range(i, m):
                window[s[j]] += 1
                if all(window[ch] >= need[ch] for ch in need):
                    # [i..j] is the shortest valid window that starts at i,
                    # so extending j further can only make it longer.
                    if best == "" or j - i + 1 < len(best):
                        best = s[i:j + 1]
                    break

        return best
```

## Time Complexity

Let `S` be the number of distinct characters in `t`, so `S <= min(n, 52)`.

The outer loop runs `m` times. For a given `i`, the inner loop runs until the window becomes
valid, which in the worst case is all the way to `m - 1` — for example `s = "aaaa...ab"`,
`t = "b"`, where every start index must scan to the end. So the inner loop performs `O(m)`
iterations in the worst case. Each inner iteration does one counter increment (`O(1)`) plus the
`all(...)` scan over `S` keys (`O(S)`).

Total: `O(m^2 * S)`. With `m = 10^5` and `S = 52` that is roughly `5 * 10^11` operations.

Even if you replaced the `all(...)` scan with a perfect `O(1)` validity oracle, the enumeration
alone is `O(m^2) = 10^10`. Both factors have to go.

## Space Complexity

**O(S)** auxiliary — `need` holds at most `S` entries and `window` holds at most 52 (one per
distinct character seen in the window, and the alphabet is bounded). The `best` string is
output, not scratch space. Nothing here scales with `m`.

## Why This Approach Is Too Slow / Not Ideal

Two concrete pieces of repeated work, and they are independent:

1. **Every start index rebuilds its window from nothing.** When we finish with `i` and move to
   `i + 1`, we discard a counter describing `s[i..j]` and start recounting from
   `s[i+1]`. But `s[i+1..j]` is just `s[i..j]` with one character removed — a single decrement
   would have got us there. Instead we redo up to `m` increments. This is where the `m^2`
   comes from.
2. **Every single-character change triggers a full validity re-scan.** Adding `s[j]` changes
   exactly one counter by exactly one, yet `all(window[ch] >= need[ch] for ch in need)` walks
   every key in `need` again. Fifty-one of those fifty-two comparisons produce the same answer
   they produced on the previous iteration. This is where the `* S` comes from.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Look at the brute force's inner loop as a state machine. Its state is `(left, right, window)`.
The transitions it actually performs are:

- **Extend right by one:** `window[s[right]] += 1`. Cheap, and genuinely new information.
- **Advance left from `i` to `i + 1`:** implemented as *throw the whole counter away and rebuild*.
  Cost `O(m)`. But the correct state after that move differs from the state before it by a
  single decrement — cost `O(1)`. We are paying `O(m)` for an `O(1)` change.
- **Test validity:** `O(S)` scan after a change of size one.

So the same window contents get recomputed `O(m)` times, and the same 52 comparisons get
re-evaluated after changes that could only possibly have affected one of them.

Concretely, with `s = "ADOBECODEBANC"` and `t = "ABC"`: the start index `i = 0` counts
`A,D,O,B,E,C` and finds a window. Then `i = 1` starts over and counts `D,O,B,E,C,O,D,E,B,A`
— re-reading `D,O,B,E,C` that we had counted moments earlier. Then `i = 2` re-reads `O,B,E,C`.
The prefix work is re-done `m` times.

## What information do I wish I had?

Two wishes, and it is worth separating them because they are granted by different mechanisms:

> **Wish 1:** "When I move `left` forward by one, I wish I could update the window in `O(1)`
> instead of rebuilding it — and I wish I never had to move `left` *backwards*, so that across
> the whole run `left` costs `O(m)` in total rather than `O(m)` per start index."

> **Wish 2:** "After adding or removing one character, I wish I could answer *is the window
> valid now?* in `O(1)`, without re-comparing the whole `need` map against the whole `window`
> map."

## What data structure or technique provides that?

**Wish 1 is granted by the monotonicity of validity, which licenses two forward-only pointers.**

Here is the argument, and it is the one to say out loud. Fix a right endpoint `j` and let
`L(j)` be the largest left endpoint with `s[L(j)..j]` valid (undefined if none). Because adding
characters never breaks validity, `s[L(j)..j+1]` is also valid, so `L(j+1) >= L(j)`: the
optimal left endpoint never moves backwards as `j` grows. Therefore a single `left` pointer,
advanced only when the current window is valid, visits every `L(j)` in order — and it moves at
most `m` times *in total across the entire algorithm*, not per start index.

Second half of the argument, which is what makes it *correct* to only look at those windows:
any minimum window `s[a..b]` must satisfy `a = L(b)`. If it did not, then `s[a+1..b]` would
still be valid and strictly shorter, contradicting minimality. So the set
`{ (L(j), j) : j = 0..m-1 }` provably contains the answer, and it has only `m` elements
instead of `m^2`.

**Wish 2 is granted by one integer, `formed`.**

Define `required` = the number of *distinct* characters in `t` (`len(need)`, **not** `len(t)`),
and maintain

```
formed = |{ c in need : window[c] >= need[c] }|
```

Validity is then exactly `formed == required`, an `O(1)` test.

Why `formed` is maintainable in `O(1)`: each pointer move changes exactly one character's count
by exactly `+1` or `-1`. A quantity that changes by one crosses a threshold at most once, and
we can detect the crossing with an equality test rather than a scan:

- On adding `c`: `window[c]` went from `window[c] - 1` to `window[c]`. It crossed from
  unsatisfied to satisfied **iff** the new value is exactly `need[c]`. So `if window[c] == need[c]: formed += 1`.
  Using `>=` here would be a bug: for a character with `need[c] = 1` appearing three times in the
  window, `>=` would increment `formed` three times and it would sail past `required`, after which
  `formed == required` never fires again.
- On removing `c`: it crossed from satisfied to unsatisfied **iff** the new value is strictly
  below `need[c]`. So `if window[c] < need[c]: formed -= 1`. Using `<=` here would be a bug for
  the symmetric reason — at `window[c] == need[c]` the character is still satisfied.

Notice that this is where the duplicates clause finally pays off in the code: `need[c]` is a
*count*, `formed` counts *distinct satisfied characters*, and the two must not be confused.
For `t = "AABC"`: `required = 3` (A, B, C), and the `A` slot only counts towards `formed` once
`window['A']` reaches 2.

## What complexity does that remove?

- **The `O(m)` rebuild per start index disappears.** `right` advances `m` times total; `left`
  advances at most `m` times total, because it never decreases and is bounded by `m`. That is
  `O(m)` pointer movement for the entire run, amortized `O(1)` per outer step even though a
  single outer step may advance `left` many times.
- **The `O(S)` validity scan disappears**, replaced by an integer comparison. This is the part
  that turns `O(m * 52)` into `O(m)` and satisfies the stated `O(m + n)` follow-up.

Net: `O(m^2 * S)` → `O(m + n)`, with auxiliary space still `O(S)`. The `n` term is the one-time
cost of building `need` from `t`.

---

# 7. Optimal Approach

## Core Idea

Sweep `right` from left to right over `s`, growing the window one character at a time. Every
time the window becomes valid, shrink it from the left as far as it can go while staying valid,
recording the length before each shrink step. Because both pointers only move forward, the
whole sweep is linear; because `formed` tracks satisfaction incrementally, the validity test in
the shrink condition is free.

Track the best answer as a `(best_left, best_length)` pair rather than slicing out a candidate
string each time — slicing on every improvement would reintroduce `O(m)` work inside the loop.

## Why This Works

Section 6 established the two halves:

1. Every minimum window has the form `(L(j), j)` — its left endpoint is maximal for its right
   endpoint.
2. The `left` pointer, advanced only while `formed == required`, ends each `right` iteration
   exactly one past `L(right)`, so every pair `(L(j), j)` is examined and its length recorded.

Together: the algorithm examines a set of windows that provably contains a minimum one, and it
never records an invalid window (the length update happens at the top of the `while`, while
`formed == required` still holds, *before* the character at `left` is removed).

It also never *misses* a valid window it should have shrunk into: the `while` loop keeps
shrinking as long as validity holds, so it stops precisely at the first invalid position.

One more fact worth knowing even though the problem guarantees uniqueness: among windows of
equal minimum length, this returns the leftmost one. The update uses a strict `<`, and windows
are examined in increasing order of `right` (and within a `right`, increasing `left`), so the
first minimum-length window encountered wins. That is what lets a brute-force oracle be
compared for *string* equality rather than just length during testing.

## Invariant

**At the top of every iteration of the outer `for` loop, and again after the inner `while`
terminates:**

- For every character `c` in `need`, `window[c]` equals the exact number of occurrences of `c`
  in `s[left..right]`. Characters outside `need` are never counted at all.
- `formed` equals the number of characters `c` in `need` with `window[c] >= need[c]`, so
  `formed == required` is equivalent to "`s[left..right]` is a valid window".
- `left <= right + 1`, and `left` never decreases over the lifetime of the run.
- Every window `s[i..j]` with `j <= right` and `i < left_at_the_time_j_was_processed` has
  either already been recorded or is provably not shorter than the best recorded so far.
- `best_length` is the length of the shortest valid window found among all `(i, j)` examined so
  far, and `best_left` is its start index; `best_length == len(s) + 1` means none has been found.

The sentinel choice matters: using `len(s) + 1` rather than `float('inf')` keeps `best_length`
an `int`, so the final slice `s[best_left:best_left + best_length]` cannot raise a
`TypeError` even if you forget to guard it.

---

# 8. Step-by-Step Optimal Algorithm

1. If `len(t) > len(s)`, return `""` — no window can be long enough. (Not strictly necessary;
   the main loop would also return `""`. It documents the intent and saves a pass.)
2. Build `need = Counter(t)`: character → how many copies are required.
3. Set `required = len(need)` — the number of **distinct** characters. Not `len(t)`.
4. Initialise `window = Counter()`, `formed = 0`, `left = 0`,
   `best_length = len(s) + 1`, `best_left = 0`.
5. For each `right`, `ch` in `enumerate(s)`:
   1. If `ch` is in `need`:
      1. `window[ch] += 1`.
      2. If `window[ch] == need[ch]` — exact equality — then this character has *just* become
         satisfied, so `formed += 1`.
   2. While `formed == required` (the window is valid):
      1. If `right - left + 1 < best_length`, record `best_length` and `best_left = left`.
         **Do this before removing anything**, while the window is still valid.
      2. Let `leaving = s[left]`, then `left += 1`.
      3. If `leaving` is in `need`: `window[leaving] -= 1`, and if `window[leaving] < need[leaving]`
         — strictly less — then `formed -= 1`.
6. If `best_length == len(s) + 1`, return `""`. Otherwise return
   `s[best_left : best_left + best_length]`.

---

# 9. Optimal Python Solution

```python
from collections import Counter


class Solution:
    def minWindow(self, s: str, t: str) -> str:
        if len(t) > len(s):
            return ""

        need = Counter(t)            # character -> how many copies t demands
        required = len(need)         # number of DISTINCT characters to satisfy
        window = Counter()           # counts of needed characters inside [left, right]
        formed = 0                   # how many distinct characters are fully satisfied

        best_length = len(s) + 1
        best_left = 0
        left = 0

        for right, ch in enumerate(s):
            if ch in need:
                window[ch] += 1
                # Fires exactly once per character, when it first becomes satisfied.
                if window[ch] == need[ch]:
                    formed += 1

            # Every window valid at this `right` is examined; shrink while it stays valid.
            while formed == required:
                if right - left + 1 < best_length:
                    best_length = right - left + 1
                    best_left = left

                leaving = s[left]
                left += 1
                if leaving in need:
                    window[leaving] -= 1
                    if window[leaving] < need[leaving]:
                        formed -= 1

        return "" if best_length == len(s) + 1 else s[best_left:best_left + best_length]
```

---

# 10. Optimal Complexity

## Time Complexity

**O(m + n)**, where `m = len(s)` and `n = len(t)`.

Derived:

- Building `need` reads `t` once and does `n` `O(1)` counter increments: **O(n)**.
- The outer `for` runs exactly `m` times. Its non-loop body is a dictionary membership test, at
  most one increment and one integer comparison — all `O(1)` expected.
- The inner `while` does **not** make the outer loop quadratic, because its work is charged to
  `left`, not to `right`. `left` starts at 0, only ever increases, and is bounded by `m`, so
  the inner loop body executes at most `m` times *summed over the whole run*. Each execution is
  a length comparison, a character read, one decrement and one comparison: `O(1)`. This is the
  classic amortized argument — a single outer iteration may run the inner loop many times, but
  the total across all outer iterations is bounded by `m`.
- The final slice copies `best_length <= m` characters: **O(m)**.

Total: `O(n) + O(m) + O(m) + O(m) = O(m + n)`. Every character of `s` is touched at most twice —
once when `right` passes it, once when `left` passes it.

The honest caveat: `Counter` is a `dict`, so its operations are `O(1)` *expected*, not worst
case. With adversarial keys a hash table can degrade; for single-character keys drawn from 52
letters this never happens in practice, and swapping in a fixed 128-slot list (see section 21)
makes the bound worst-case rather than expected, at the cost of a little generality.

## Space Complexity

**O(S)** auxiliary, where `S` is the number of distinct characters in `t`. `need` holds `S`
entries; `window` holds at most `S` entries as well, since we only ever count characters that
are in `need`. Given the stated alphabet, `S <= 52`, so this is **O(1)** with respect to the
input size — a genuinely constant amount of memory regardless of how big `s` and `t` get. If
the alphabet were unbounded (Unicode, arbitrary tokens), the correct statement would be `O(n)`.

The output string is `O(m)` in the worst case but is the return value, not scratch space.

---

# 11. Why Is This Optimal?

**Time: optimal up to constant factors, with a defensible lower bound.** Any correct algorithm
must read every character of `t` — the required multiset is part of the problem, and missing
one copy of one character changes the answer. It must also read essentially all of `s`: if it
never examined `s[k]`, an adversary could set `s[k]` to a character that completes a shorter
window (or breaks the reported one) without the algorithm noticing. So `Omega(m + n)` character
reads are necessary, and this algorithm is `O(m + n)`. No asymptotically faster algorithm
exists.

**Space: also optimal, for a slightly different reason.** You cannot decide the answer without
knowing the required multiset of `t`, which takes `Theta(S)` space to represent (`S` distinct
characters with their counts). Since the algorithm uses `O(S)`, it is within a constant of the
information it provably must retain. Under the problem's 52-letter alphabet, that is `O(1)`.

The one place to be careful about overclaiming: the constant factor. Each character of `s` is
touched at most twice, which is close to the ideal single pass but not equal to it. There is no
known single-pass variant that avoids the second touch, because the shrink step is what
distinguishes "some valid window" from "the shortest valid window".

---

# 12. Correctness Reasoning

**The window counts are always exact.** `window[c]` is incremented exactly when `right` passes
an occurrence of `c` and decremented exactly when `left` passes one, and both pointers move
monotonically forward through `s`. So `window[c]` is (occurrences of `c` in `s[0..right]`)
minus (occurrences in `s[0..left-1]`) = occurrences in `s[left..right]`. Characters outside
`need` are skipped by both guards, symmetrically, so their absence never desynchronises
anything.

**`formed` is always correct.** It starts at 0 with an empty window, which trivially has zero
satisfied characters (every `need[c] >= 1`). Each update changes one `window[c]` by exactly one,
so `[window[c] >= need[c]]` can flip at most once per update, and the equality/strict-inequality
tests detect exactly that flip: rising to `need[c]` is the unique moment the predicate becomes
true, and falling to `need[c] - 1` is the unique moment it becomes false. Therefore
`formed == required` iff every needed character is satisfied iff `s[left..right]` is a valid
window.

**No invalid window is ever recorded.** The `best_length` update is the first statement inside
`while formed == required`, so the window `s[left..right]` is valid at that instant. The
character at `left` is removed only afterwards.

**No minimum window is ever missed.** Let `s[a..b]` be a minimum window. Then `s[a+1..b]` is
invalid (otherwise it would be a strictly shorter valid window), so `a = L(b)`, the maximal
valid left endpoint for `b`. When the outer loop reaches `right = b`, the inner `while` runs
while the window is valid, so `left` advances up to and including the value `a` — and at the
iteration where `left == a` the length `b - a + 1` is compared against `best_length`. Two things
must be checked for that to hold: (i) `left <= a` on entry to `right = b`, and (ii) the loop
actually reaches `a`. For (i): if `left > a` at that point, then at some earlier `right = r < b`
the loop advanced `left` past `a`, which required `s[a..r]` to be valid — a valid window
strictly shorter than `s[a..b]`, contradicting minimality. For (ii): the loop only stops when
validity fails, and `s[a..b]` is valid, so it cannot stop before `left` reaches `a`.

**It terminates.** The outer loop is a bounded `for` over `m` characters. The inner `while`
increments `left` on every iteration, and `left` is bounded above by `right + 1`, at which point
the window is empty and `formed` is 0 (since every `need[c] >= 1`), so `formed == required`
fails — unless `required == 0`, which cannot happen because `n >= 1`.

**The `""` result is correct.** `best_length` is only ever written from inside a valid window,
so if it still equals `len(s) + 1` at the end, no valid window was ever examined — and by the
"no minimum window is missed" argument, none exists.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `t` longer than `s` | `s = "ab"`, `t = "abc"` | Slicing with an `inf` sentinel, or an index error on the final slice | Early `return ""`; even without it, `formed` never reaches `required` and the sentinel path returns `""` |
| `t` has duplicates that `s` cannot supply | `s = "a"`, `t = "aa"` | Using a `set` for `need`, so one `a` looks sufficient | `need = Counter(t)` gives `{'a': 2}`; `window['a']` peaks at 1, `formed` never reaches 1 |
| `t` has duplicates that `s` can supply | `s = "aXbXc"`, `t = "aabc"` → `""`; `s = "aaflslflsldkalskaaa"`, `t = "aaa"` → `"aaa"` | `required = len(t)` instead of `len(need)`, making the condition unsatisfiable | `required` counts distinct characters; the `A` slot only counts once `window['a']` reaches `need['a']` |
| No valid window at all | `s = "bbbbb"`, `t = "a"` | Returning `s` or crashing on the sentinel | `best_length` stays `len(s) + 1`, so `""` is returned |
| Answer sits at the very end | `s = "ADOBECODEBANC"`, `t = "ABC"` → `"BANC"` | Returning the first valid window found and breaking out early | No early exit; the sweep runs to the end of `s` and keeps improving `best_length` |
| Answer is the whole of `s` | `s = "abc"`, `t = "cba"` | Off-by-one in `right - left + 1`, or in the final slice | Length is computed as `right - left + 1` and the slice uses `best_left + best_length` |
| Case sensitivity | `s = "a"`, `t = "A"` → `""`; `s = "aA"`, `t = "Aa"` → `"aA"` | Calling `.lower()` "to normalise" | Characters are compared as-is; `'a'` and `'A'` are distinct dictionary keys |
| Characters of `t` scattered out of order | `s = "cabefgecdaecf"`, `t = "cae"` → `"aec"` | Searching for `t` as a contiguous or ordered piece | Only counts are compared, never positions or order |
| Every character of `s` is irrelevant to `t`, at scale | `s = "b" * 100000`, `t = "a"` | An inner loop that scans the whole `need` map per character, giving `O(m * 52)` | `ch in need` fails immediately; `formed` never changes, `left` never moves |

---

# 14. Dry Run the Optimal Solution

`s = "ADOBECODEBANC"` (indices 0–12), `t = "ABC"`.
`need = {A: 1, B: 1, C: 1}`, `required = 3`, `best_length = 14`.

Indices 1, 2, 4, 6, 7, 8 and 11 hold `D`, `O`, `E`, `O`, `D`, `E`, `N` — none is in `need`, so
those iterations change nothing and are omitted from the table.

| right | s[right] | window after add | formed | inner `while` activity | left after | best |
| ----: | :------: | ---------------- | -----: | ---------------------- | ---------: | ---- |
| 0 | A | `{A:1}` | 1 | not valid | 0 | — |
| 3 | B | `{A:1, B:1}` | 2 | not valid | 0 | — |
| 5 | C | `{A:1, B:1, C:1}` | **3** | record len 6 → `"ADOBEC"`; drop `A` at 0 → `formed` 2 | 1 | `(0, 6)` |
| 9 | B | `{A:0, B:2, C:0}` | 2 | `B` count is 2, not `== 1`, so `formed` unchanged | 1 | `(0, 6)` |
| 10 | A | `{A:1, B:2, C:0}` | **3** | lengths 10, 9, 8, 7, 6 all `>= 6`; drop `D,O,B,E` (B falls 2→1, still satisfied), then drop `C` at 5 → `formed` 2 | 6 | `(0, 6)` |
| 12 | C | `{A:1, B:1, C:1}` | **3** | len 7 (left 6) no; len 6 (left 7) no; len 5 (left 8) → record `"EBANC"`; len 4 (left 9) → record `"BANC"`; drop `B` at 9 → `formed` 2 | 10 | `(9, 4)` |

Loop ends. `best_length = 4 != 14`, so return `s[9:13] = "BANC"`.

Two things to notice in the trace. At `right = 9` the second `B` does *not* bump `formed`,
because the test is `== need[ch]` and not `>=` — this is exactly the guard that keeps `formed`
from overshooting `required`. And at `right = 10` the window shrinks through five positions in
one outer iteration; that burst is what the amortized argument in section 10 is about, and
`left` never goes back.

---

# 15. How I Would Explain This While Coding

> "The brute force is every substring — fix a start, extend until the window covers `t`, then
> restart one to the right. That's `O(m^2)` windows and each validity check costs another
> factor of the alphabet, so it's hopeless at `10^5`.
>
> The first thing that saves me is that validity is monotone: if a window covers `t`, any
> bigger window does too. So for each right endpoint there's a furthest-right left endpoint that
> still works, and that position never moves backwards as the right endpoint grows. That means
> two forward-only pointers, `O(m)` total movement, no restarts.
>
> The second thing is the validity test itself. If I write `all(window[c] >= need[c] ...)` I'm
> re-checking 52 counters after a change that touched one of them. So instead I keep a single
> number, `formed` — how many distinct characters of `t` are currently fully covered — and
> `required`, which is the count of *distinct* characters in `t`, not its length. When I add a
> character I bump `formed` only if its count lands exactly on what's needed; when I remove one
> I drop `formed` only if the count falls strictly below. Exactly one counter changes by one per
> step, so at most one threshold can be crossed, and that equality test catches it.
>
> Then the loop is: extend right, and while `formed == required`, record the length and shrink
> from the left. I store the best as an index and a length rather than slicing, so I don't do
> `O(m)` work inside the loop. That's `O(m + n)` time, and `O(1)` extra space since the alphabet
> is 52 letters."

---

# 16. How I Should Code It in an Interview

1. Guard `len(t) > len(s)` first — one line, and it makes the intent explicit.
2. Build `need = Counter(t)`, then **immediately** write `required = len(need)` and say out loud
   *"distinct characters, not the length of `t`"*. Writing these two lines adjacent to each
   other is the cheapest way to avoid the most common bug in this problem.
3. Declare `window`, `formed`, `left`, `best_length`, `best_left` up front. Use
   `best_length = len(s) + 1` as the "not found" sentinel, not `float('inf')`.
4. Write the outer `for right, ch in enumerate(s):` and the add step, with the `if ch in need`
   guard.
5. Write the inner `while formed == required:` with the record step first, then the removal.
6. Return the sentinel check and the slice.

Order-of-operations traps that actually bite here:

> **Record the best length *before* you remove `s[left]`.** The `while` condition guarantees the
> window is valid at the top of the body; once you decrement, it may not be. Swapping these two
> statements yields answers that are one character too short and sometimes invalid entirely.

> **Increment `formed` with `==`, decrement it with `<`.** On the add side, `>=` would increment
> once per surplus copy and push `formed` past `required`, after which `formed == required`
> never holds again and you return `""`. On the remove side, `<=` would decrement while the
> character is still satisfied, ending the shrink one step early and returning a window that is
> one longer than the true minimum.

> **`required = len(need)`, not `len(t)`.** With `t = "AABC"`, `len(t)` is 4 but there are only
> three distinct characters, so `formed` (which counts distinct satisfied characters) can never
> reach 4 and the function always returns `""`. This bug passes example 1 and 2 and fails every
> test with a repeated character in `t`, which is a miserable way to lose an interview.

> **Don't slice inside the loop.** `best = s[left:right+1]` on every improvement makes the loop
> `O(m)` in the worst case per improvement. Store `(best_left, best_length)` and slice once at
> the end.

> **Guard both the add and the remove with `if ch in need`.** With `Counter` you can get away
> with omitting it (a missing key reads as 0 without being inserted, so the comparisons happen
> to work out), but it wastes memory on irrelevant characters and it breaks outright if you
> later swap `Counter` for a plain `dict` with `[]` access. Keep the two guards symmetric —
> asymmetric guards desynchronise `window` from the true window contents.

> **The final slice is `s[best_left : best_left + best_length]`.** Writing
> `s[best_left : best_length]` type-checks, runs, and returns garbage.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "ADOBECODEBANC", t = "ABC"
Expected: "BANC"
The happy path, with the answer at the very end and an earlier longer candidate ("ADOBEC")
found first. Catches returning the first valid window instead of the shortest, and catches an
off-by-one in `right - left + 1`.
```

```text
s = "a", t = "aa"
Expected: ""
Duplicates in t that s cannot supply. Catches using a set for `need`, and catches any check of
the form "every character of t appears somewhere in the window" that ignores multiplicity.
```

```text
s = "aaflslflsldkalskaaa", t = "aaa"
Expected: "aaa"
Duplicates in t that s CAN supply, and `t` has only one distinct character. Catches
`required = len(t)` (which makes this return "") and catches incrementing `formed` with `>=`
(which makes `formed` overshoot on the surplus 'a's).
```

```text
s = "aA", t = "Aa"
Expected: "aA"
Case sensitivity plus reordering. Catches a stray `.lower()` and catches any attempt to search
for t as an ordered or contiguous piece.
```

```text
s = "bbbbb", t = "a"
Expected: ""
No valid window exists at all. Catches a missing sentinel guard on the final slice, which
would otherwise return "b" or raise.
```

```text
s = "b" * 99998 + "ac", t = "ac"
Expected: "ac"
Near-maximum input where the answer is the final two characters and every earlier character is
irrelevant. Catches an accidental O(m^2) — e.g. slicing inside the loop, or rebuilding the
counter — which will visibly hang here rather than merely being slow.
```

---

# 18. Common Interview Mistakes

- **`required = len(t)` instead of `len(need)`.** The single most common bug. It silently
  passes the two official examples with distinct-character `t` and fails everything else.
- **Using a set for `need`**, losing multiplicity. `s = "a"`, `t = "aa"` immediately exposes it.
- **Incrementing `formed` with `>=` rather than `==`**, so surplus copies push `formed` past
  `required` and the shrink loop never fires again.
- **Decrementing `formed` with `<=` rather than `<`**, so the shrink stops one position early
  and the returned window is one character too long.
- **Recording the best length after removing the left character**, producing lengths that are
  off by one and windows that are not actually valid.
- **Re-checking the full map inside the loop** (`if all(window[c] >= need[c] for c in need)`).
  It is correct, and it is `O(m * 52)` — which passes LeetCode but misses the `O(m + n)`
  follow-up. If you write this, say so and then say how you would remove the factor.
- **Slicing `s` on every improvement**, quietly turning the solution quadratic on inputs where
  the best window improves many times.
- **Returning early on the first valid window.** The first valid window is almost never the
  shortest; `"ADOBEC"` is found long before `"BANC"`.
- **Moving `left` backwards** (for instance resetting `left = right` after a hit). That breaks
  the amortized argument and can also skip windows.
- **Forgetting the `best_length` sentinel check** and slicing with `len(s) + 1`, which returns
  a suffix instead of `""`.
- **Claiming `O(m + n)` while using `float('inf')` and `min()` over slices**, or while calling
  `s.count()` / `in` inside the loop — those are `O(m)` each and invalidate the claim.

---

# 19. Pattern Recognition

## Main Pattern

**Variable-size sliding window with an incrementally maintained satisfaction counter**
(`formed` / `required`): grow the right edge unconditionally, shrink the left edge while the
window remains feasible, and record the optimum at the moment before each shrink.

## What clues should make me think of it?

- The answer is a **contiguous** range, and you are **minimising its length** subject to a
  "contains at least ..." constraint. Minimise-length-subject-to-at-least is the canonical
  shrinking-window shape; maximise-length-subject-to-at-most is its mirror image (LeetCode 3,
  *Longest Substring Without Repeating Characters*).
- **Feasibility is monotone under growth**: adding an element can never make a valid window
  invalid. Verify this explicitly before committing — it is the licence for the whole technique.
- The constraint is expressed as **counts of things**, so the state is a small multiset that can
  be updated in `O(1)` per pointer move.
- The stated target complexity is **linear** while the obvious solution has an alphabet or
  distinct-element factor. That gap is the signal to compress the feasibility test into a single
  counter.

## When should I NOT use this pattern?

- **When feasibility is not monotone.** "Shortest subarray with sum exactly `k`" over an array
  containing negatives breaks the invariant — shrinking from the left can make an infeasible
  window feasible again — so the two-pointer sweep is simply wrong. Use prefix sums plus a hash
  map (LeetCode 560), or a monotonic deque for the "at least `k`" version with negatives
  (LeetCode 862).
- **When the requirement is "exactly `k`" rather than "at least `k`".** A window cannot
  directly enforce an equality that growth destroys; the standard fix is
  `exactly(k) = atMost(k) - atMost(k-1)`, running the window twice (LeetCode 992).
- **When order inside the window matters** — if the answer must contain `t` as a *subsequence*
  in order, counts are not enough. That is LeetCode 727, *Minimum Window Subsequence*, and it is
  a DP / two-pass-scan problem, not a counting window.
- **When the range is not contiguous** — if you may delete characters from the middle, the whole
  two-pointer framing collapses.

## Related pattern

The closest relatives are **LeetCode 209** (*Minimum Size Subarray Sum* — same shrinking shape,
with a running sum instead of a counter, and the same monotonicity requirement that all values
be positive) and **LeetCode 438 / 567** (*Find All Anagrams* / *Permutation in String* — the
same `need`/`window` counters, but with a **fixed** window size, so the shrink is an
unconditional single step rather than a `while` loop). Being able to say "this is 209's
structure with 438's state" is a compact way to show you see the family rather than the trick.

---

# 20. Interview Follow-Ups

**"Can you get it to `O(m + n)`?"**
That is the built-in follow-up and it is the solution in section 9 — specifically the
`formed`/`required` counter, which is what removes the alphabet factor from the naive window.
Volunteer the derivation rather than waiting to be asked.

**"What if `s` is huge but only a handful of its characters appear in `t`?"**
Precompute the list of `(index, character)` pairs for positions whose character is in `need`,
and slide over that filtered list instead of over `s`. The asymptotics are unchanged, but the
pointer movement drops from `O(m)` to `O(k)` where `k` is the number of relevant positions.
Code and caveats in section 21.

**"What if the alphabet is arbitrary Unicode instead of 52 letters?"**
Nothing in the algorithm changes — `Counter` is already a hash map. Only the space statement
changes, from `O(1)` to `O(S)` where `S` is the number of distinct characters in `t`, bounded
by `n`. This is a good moment to note that a fixed 128-slot array (section 21) is *not* a
general improvement; it trades generality for a constant factor.

**"Return all minimum-length windows, not just one."**
Drop the strict `<` in favour of tracking a list: reset the list when a strictly shorter window
appears, append when an equal-length one does. Output size is `O(m)` windows in the worst case
(`s = "aaaa...a"`, `t = "a"`), so the complexity becomes `O(m + n + output)`.

**"What if `t` is fixed and you get many different `s` strings?"**
`need` and `required` are built once from `t` and reused; per query the cost is `O(m)`. There is
nothing further to precompute about `t` itself, because the algorithm's per-character work
already depends on `t` only through two `O(1)` lookups.

**"What if `s` arrives as a stream you can only read once?"**
The algorithm reads `right` forward and `left` forward, but it *reads* `s[left]` at shrink time,
which is a random access into the past. Buffer the current window — a `deque` of the characters
between `left` and `right` — and the algorithm works on a single-pass stream with `O(window)`
memory. That is `O(m)` in the worst case, and there is no way around it: the answer is a
substring, so you must be able to reproduce it.

**"How would you test this without a reference implementation?"**
Write the `O(m^2 * S)` brute force from section 5 as an oracle and differential-test on a few
thousand random short strings over a two- or three-letter alphabet — small alphabets are what
force duplicate-heavy `t` values, which is exactly where the `formed` logic breaks if you got
`==` versus `>=` wrong. Compare the full returned strings, not just their lengths, since both
implementations return the leftmost shortest window.

---

# 21. Alternative Optimal Approach

**Filtered sliding window** — LeetCode's own "Approach 2", and a genuinely useful variant when
`s` is long but only sparsely relevant.

Precompute the positions of `s` that carry a character `t` actually wants, then slide the two
pointers over *that* list rather than over `s`:

```python
from collections import Counter


class SolutionFiltered:
    def minWindow(self, s: str, t: str) -> str:
        if len(t) > len(s):
            return ""

        need = Counter(t)
        required = len(need)

        # Only the positions of s carrying a character t actually wants.
        relevant = [(i, ch) for i, ch in enumerate(s) if ch in need]

        window = Counter()
        formed = 0
        best_length = len(s) + 1
        best_left = 0
        left = 0

        for right in range(len(relevant)):
            ch = relevant[right][1]
            window[ch] += 1
            if window[ch] == need[ch]:
                formed += 1

            while formed == required:
                start = relevant[left][0]
                end = relevant[right][0]
                if end - start + 1 < best_length:
                    best_length = end - start + 1
                    best_left = start

                leaving = relevant[left][1]
                left += 1
                window[leaving] -= 1
                if window[leaving] < need[leaving]:
                    formed -= 1

        return "" if best_length == len(s) + 1 else s[best_left:best_left + best_length]
```

- Time: **O(m + n)** still — building `relevant` is one pass over `s`, and the sweep is `O(k)`
  where `k = len(relevant) <= m`.
- Space: **O(k)** for the filtered list, which is *worse* than the main solution's `O(S)`.

The trade is explicit: you spend `O(k)` memory to make the pointer sweep proportional to the
number of *relevant* characters instead of all of them. That is a real win when `k << m` — a
long DNA-like string with a tiny `t` — and a real loss when nearly every character of `s` is in
`t`, where you have allocated an `m`-element list of tuples for nothing. In an interview, write
the section 9 version and mention this one as the answer to "what if `s` is mostly noise".

**A second, smaller variant worth naming:** replace both `Counter`s with fixed 128-element
lists indexed by `ord(ch)`. Same algorithm, same asymptotics, but the `O(1)` operations become
worst-case rather than expected and the constant factor drops noticeably. It only works for a
small fixed alphabet, so it is a constant-factor optimisation to mention, not a different idea.

There is no fundamentally different *algorithm* here — no useful sort-based or DP formulation —
so the sliding window is the answer, and these are its two dialects.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Variable-size sliding window + `formed`/`required` satisfaction counter
**Brute Force:** For every start `i`, extend `j` until the window covers `t`, then restart at `i+1`
**Brute Time:** O(m² · S) — quadratic enumeration times an alphabet-sized validity scan
**Bottleneck:** Each start rebuilds its counter from scratch, and each one-character change
triggers a full re-comparison of `window` against `need`
**Key Insight:** Validity is monotone under growth, so both pointers move forward only; and
since exactly one count changes by one per step, at most one character can cross its threshold —
so a single integer `formed` replaces the whole map comparison
**Optimal Algorithm:** Extend `right`; `if window[ch] == need[ch]: formed += 1`; while
`formed == required`, record `right - left + 1` **then** shrink from `left`, decrementing
`formed` when `window[leaving] < need[leaving]`
**Optimal Time:** O(m + n) — each character touched at most twice, `left` amortized over the run
**Optimal Space:** O(S) ≤ O(52) = O(1) for the stated alphabet
**Invariant:** `window` holds exact counts of needed characters in `s[left..right]`; `formed`
counts how many meet their requirement; `left` never decreases
**Main Edge Case:** `t` with duplicates — `s = "a"`, `t = "aa"` → `""`; and
`required = len(need)`, never `len(t)`
**Main Coding Trap:** Record the best length **before** removing `s[left]`; increment `formed`
with `==` and decrement it with `<`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files,
no notebooks. Searching by title, by LeetCode slug (`minimum-window-substring`), by normalised
filename and by folder name found no implementation of this problem.

If code appears here later, four checks decide whether it is right: (a) is `required` the count
of **distinct** characters in `t` rather than `len(t)`, (b) is `formed` incremented on `==` and
decremented on `<` (not `>=` / `<=`), (c) is the best length recorded *before* the left
character is removed, and (d) does the loop body contain any hidden `O(m)` call — a slice, an
`s.count()`, or a full `all(...)` scan over `need` — which would quietly break the `O(m + n)`
claim. Beyond that, the fastest way to trust it is to differential-test it against the section 5
brute force on random short strings over a two-letter alphabet, where duplicate-heavy `t` values
occur constantly.
