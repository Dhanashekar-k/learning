# Permutation in String

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/permutation-in-string
**Topics:** Hash Table, Two Pointers, String, Sliding Window
**Main Pattern:** Fixed-size sliding window over a 26-slot count vector, with an O(1) `matches` counter
**CSV Position:** 76
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given two lowercase strings `s1` and `s2`, decide whether **some rearrangement of `s1` appears as a
contiguous block inside `s2`**. Return a boolean — not the position, not the substring.

Unpacking the two words that carry all the weight:

- **Permutation.** A rearrangement uses every character of `s1` exactly as many times as `s1` has
  it. So "is this window a permutation of `s1`?" is the question "do these two strings have
  identical character *multisets*?" — an anagram test. Multiset, not set: `s1 = "aab"` is not
  satisfied by the window `"abb"`, even though both use exactly the letters `{a, b}`.
- **Substring.** Contiguous. If the problem said *subsequence*, it would be a completely different
  (and much easier) question — you would just check that `s2` contains enough of each letter
  anywhere at all, in one pass, with no window. The contiguity requirement is what forces us to
  look at windows.

Put those together and the structural fact falls out immediately: **every candidate window has
exactly the same length, `m = len(s1)`.** A permutation of `s1` cannot be shorter or longer than
`s1`. So this is not the "grow and shrink until valid" kind of sliding window — it is the rigid
kind, where the two ends move in lockstep and the only question is what the window *contains*.

Constraints:

- `1 <= s1.length, s2.length <= 10^4`. Both are non-empty, and either may be the longer one — if
  `len(s1) > len(s2)` the answer is trivially `False`, and the code must not walk off the end
  trying to find that out.
- Both strings are lowercase English letters only. The alphabet is a fixed 26 symbols, which is
  what makes a plain 26-element list the right container rather than a dictionary.

---

# 2. What Should I Say First in an Interview?

A sequence that works:

1. Restate with the two key words emphasised: *contiguous* window, *multiset* equality.
2. Say the structural consequence out loud — the window length is fixed at `len(s1)` — because
   that single sentence determines the entire shape of the solution.
3. Confirm the alphabet, since "26 lowercase letters" versus "arbitrary Unicode" changes the data
   structure and the complexity claim.
4. Handle `len(s1) > len(s2)` up front.
5. Give the brute force, put a number on it, then optimise.

Something you could actually say:

> "So I need to know whether any length-`len(s1)` block of `s2` is an anagram of `s1`. The
> important thing is that the length is fixed — a permutation of `s1` has exactly `len(s1)`
> characters — so I'm checking `len(s2) - len(s1) + 1` windows, all the same size, and inside each
> one order doesn't matter at all, only counts.
>
> On `s1 = "ab"`, `s2 = "eidbaooo"`: windows of size 2 are `ei`, `id`, `db`, `ba` — and `ba` has one
> `a` and one `b`, so that's a match, `True`.
>
> The brute force is to build the character counts of every window and compare against the counts
> of `s1`. That's O(n·m), and with both up to 10⁴ the worst case is around 2.5×10⁷ character
> operations, which I measured at roughly a second in Python. Too slow, and the reason is obvious —
> consecutive windows overlap in `m − 1` characters and I'm recounting all of them."

---

# 3. Clarifying Questions

- Contiguous substring or subsequence? (The statement says substring; confirming it is worth two
  seconds because the two problems have nothing in common algorithmically.)
- Is the alphabet really just lowercase `a`–`z`, or should I write it for arbitrary characters?
  (This one genuinely changes the answer: 26 fixed slots versus a hash map, and it changes whether
  the `matches` counter is a constant-factor win or an asymptotic one.)
- Do you want just a boolean, or the starting index of the match — or *all* matching indices?
  (Returning indices is LC 438, *Find All Anagrams in a String*, and it is the same loop without
  the early return.)
- Can `s1` be longer than `s2`? (Yes, nothing forbids it; answer `False`.)
- Should an empty `s1` be treated as always present? (Not reachable here — `1 <= s1.length` — but
  it is the first thing a follow-up will relax, and the answer is `True` by convention.)
- Case sensitivity / whitespace? (Ruled out by the constraints, but confirm rather than assume.)

**Which constraints actually decide the algorithm:** the product `(n − m + 1) · m` is what the
brute force costs, and it is maximised when `m ≈ n / 2`, giving about `(10^4/2)^2 = 2.5×10^7`
character operations at the constraint ceiling — measured on this machine at 0.84–1.1 s using
`Counter`, versus 0.002 s for the linear solution. So the sizes rule out the brute force. The
"lowercase English letters" constraint decides the *container*: 26 is a compile-time constant, so a
`[0] * 26` list indexed by `ord(ch) - ord('a')` beats a dictionary on every axis — no hashing, no
allocation, cache-friendly, and O(1) space by definition. And the fact that both strings can be
long in the *same* input is why we need a solution linear in `n + m`, not just in `n`.

---

# 4. What Should I Notice?

### "One of `s1`'s permutations is a substring of `s2`" → the window length is fixed

This is the observation to make first, because it eliminates a whole family of wrong approaches.
Most sliding-window problems have a *variable* window: you extend the right edge until some
condition breaks, then pull the left edge in. Here there is nothing to decide — the window is
always exactly `m` characters wide, both edges advance together on every step, and the loop is a
plain scan over `s2`. If you find yourself writing a `while` loop to shrink the window, you have
misread the problem.

### "Permutation" → compare counts, never sets, never sorted order

Order inside the window is irrelevant, so the window's only relevant summary is *how many of each
letter it contains*. Two things follow. First, a `set` is the wrong summary: it loses multiplicity,
so it cannot distinguish `"aab"` from `"abb"`. Second, `sorted(window) == sorted(s1)` is a *correct*
summary but an expensive one — O(m log m) per window, strictly worse than counting.

### Lowercase English letters → the alphabet is a constant

26 possible symbols means the entire character-count summary of any string is a fixed-size vector
of 26 integers, addressable by `ord(ch) - ord('a')`. That is why the space complexity of this
solution is O(1) rather than O(m), and why the per-step comparison cost is a constant rather than
something that grows. Whenever a string problem pins the alphabet, expect a fixed-width count
vector to be the intended data structure.

### Consecutive windows overlap in `m − 1` characters

Window starting at `k` and window starting at `k + 1` share everything except one character at each
end. That is the definition of a sliding window, and it says the summary should be *maintained*,
not *recomputed*: one increment for the character entering on the right, one decrement for the
character leaving on the left.

### The answer is a boolean, so we can stop at the first hit

No need to enumerate all matches or count them. Return `True` the moment the window matches. This
does not change the worst case — a `False` answer still requires scanning all of `s2` — but it is
free and it is what the signature asks for.

### `len(s1)` may exceed `len(s2)`

Both are bounded below by 1, but nothing orders them. The `m > n` case must return `False` without
attempting a single window, and any loop written as `range(n - m + 1)` needs that guard because
`range` of a negative number is empty (safe in Python) while `s2[start:start+m]` on a too-short
string silently yields a short slice (not safe, if you compare lengths carelessly).

---

# 5. Brute-Force Approach

## Intuition

Enumerate every window of length `m` in `s2` and test each one for anagram-ness against `s1`. The
test itself is the definition: build the character counts of the window and compare them with the
character counts of `s1`. Nothing clever — this is the statement translated directly into code, and
its correctness needs no argument beyond "that is what the problem says".

## Algorithm

1. Let `m = len(s1)`, `n = len(s2)`. If `m > n`, return `False`.
2. Build `need = Counter(s1)` once.
3. For each `start` from `0` to `n - m`:
4. &nbsp;&nbsp;Build `window = Counter(s2[start : start + m])`.
5. &nbsp;&nbsp;If `window == need`, return `True`.
6. Return `False`.

## Python Code

```python
from collections import Counter


class Solution:
    def checkInclusion(self, s1: str, s2: str) -> bool:
        m, n = len(s1), len(s2)
        if m > n:
            return False

        need = Counter(s1)

        for start in range(n - m + 1):
            window = Counter(s2[start:start + m])
            if window == need:
                return True

        return False
```

## Time Complexity

There are `n - m + 1` windows. Each iteration slices `m` characters (a copy), builds a `Counter`
over them (one hash-table update per character, so Θ(m)), and compares two counters (at most 26
entries, a constant). So the total is **Θ((n − m + 1) · m)**.

That expression is a downward parabola in `m`: it is small when `s1` is very short (few characters
per window) and small when `s1` is nearly as long as `s2` (few windows), and worst in the middle at
`m = n / 2`, where it becomes `Θ(n² / 4)`. At the constraint ceiling `n = 10^4` that is `2.5×10^7`
character operations. Measured on this machine with `s1 = "a" * 5000`, `s2 = "b" * 10000`:
**0.84–1.1 s** depending on the run, against **0.002 s** for the optimal version — a factor of
roughly 400–500.

The common variant `sorted(s2[start:start+m]) == sorted(s1)` is worse still, at
Θ((n − m + 1) · m log m); the sort adds a factor of ~13 at `m = 5000` for information we do not
need, since we never care about the order.

## Space Complexity

**O(m) auxiliary**, dominated by the slice `s2[start:start+m]`, which is a fresh string copy on
every iteration, plus a `Counter` with at most 26 entries. It is not the space that kills this
approach — it is the allocation *traffic*: Θ(n·m) characters copied over the run, all of it
immediately discarded.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is precise and easy to state: **every character of `s2` is counted up to `m`
times.** The character at position `k` belongs to every window that starts in
`[k − m + 1, k]` — up to `m` of them — and the brute force recounts it once for each. Meanwhile the
windows at `start` and `start + 1` differ by exactly two characters out of `m`; we throw away a
summary that was `(m − 2) / m` correct and rebuild it from nothing.

Concretely, with `m = 5000`, moving the window one position to the right changes 2 of the 5000
counted characters, and we do 5000 units of work to discover that.

---

# 6. The Key Interview Step: Brute Force → Optimal

This problem improves in **two** distinct steps, and the interesting one is the second. Most
candidates find the first and stop; the second is what the problem is actually testing.

## What work is being repeated?

**Step 1 — the window summary is rebuilt from scratch.** Windows `[k, k+m)` and `[k+1, k+m+1)`
share `m − 1` characters. Recounting all of them costs Θ(m) per step when the *change* is O(1).

**Step 2 — the comparison is redone from scratch.** Suppose we fix step 1 and maintain the count
vector incrementally. Now each step costs: one increment, one decrement, and then… a comparison of
two 26-element vectors. That comparison is 26 integer equality tests, and it happens `n` times, for
`26n` operations. The updates are 2 operations. So after fixing the obvious inefficiency, **93% of
the remaining work is re-verifying 26 facts of which at most two can possibly have changed.**

That second observation is the one worth transferring. Any time you maintain a structure
incrementally but then *query* it by scanning it, you have only done half the optimisation.

## What information do I wish I had?

Two wishes, matching the two steps:

> "When the window slides one position, I wish the letter counts updated in O(1) instead of being
> recomputed."

> "And when I ask 'do these two count vectors agree everywhere?', I wish the answer were a number I
> already had, not something I have to go and look for."

The second wish sounds like it is asking for magic — how can you know two vectors are equal without
comparing them? The way in is to ask what actually changes. A single window step touches exactly two
letters: one incremented, one decremented. Every other letter's count is *identical* to what it was
a moment ago, so every other letter's verdict — "does my window count equal my needed count?" — is
also identical. There is nothing to re-derive for 24 of the 26 letters.

So the quantity to maintain is not the comparison itself but its **aggregate**: how many of the 26
letters currently agree. Call it `matches`. Then "the two vectors are equal" is exactly
`matches == 26`, a single integer comparison, and each ±1 update can shift `matches` by at most 1.

## What data structure or technique provides that?

**A fixed-size count vector plus a scalar summary of the comparison.**

- `need = [0] * 26` — the target counts, built once from `s1`.
- `window = [0] * 26` — the counts of the current window, maintained incrementally.
- `matches` — the number of letters `c` for which `window[c] == need[c]`.

The whole trick is the update rule for `matches`, and it is worth deriving rather than memorising.
When a letter `c` enters and `window[c]` increases by one, exactly three things can have happened:

| after the increment | what it means | effect on `matches` |
| --- | --- | --- |
| `window[c] == need[c]` | we just *arrived* at the right count | `+1` |
| `window[c] == need[c] + 1` | we were exactly right and just *overshot* | `−1` |
| anything else | we were wrong before and are still wrong | `0` |

When a letter leaves and `window[c]` decreases by one, the mirror image:

| after the decrement | what it means | effect on `matches` |
| --- | --- | --- |
| `window[c] == need[c]` | we just *arrived* at the right count | `+1` |
| `window[c] == need[c] − 1` | we were exactly right and just *undershot* | `−1` |
| anything else | still wrong | `0` |

Both tables are checked *after* the count has been changed — that is the detail people get wrong.
And note the asymmetry: `+ 1` on insert, `− 1` on evict. It is the same condition ("the previous
value was the correct one") expressed relative to the new value, and the direction of travel flips
the sign.

Initialisation deserves one sentence of care: before any character has entered, `window` is all
zeros, so the letters that already agree are precisely those with `need[c] == 0` — the 26 minus the
number of *distinct* letters in `s1`. Starting `matches` at 0 is a classic bug that makes the
condition `matches == 26` unreachable.

## What complexity does that remove?

| | per window step | total |
| --- | --- | --- |
| brute force | Θ(m): rebuild the counter | Θ(n·m), up to 2.5×10⁷ |
| step 1 only (`window == need` each step) | 2 updates + 26 comparisons | Θ(26·n) |
| step 1 + `matches` | 2 updates + 2 branch tests + 1 comparison | Θ(n) |

**Θ(n·m) → Θ(n)**, with space falling from O(m) to O(1).

Now the honest accounting, because this is where it is easy to overclaim: 26 is a constant, so the
middle row is *also* O(n) asymptotically. The `matches` counter buys a constant factor of roughly
13× in the inner loop, not a change in complexity class. Two things make it worth doing anyway.
First, constant factors of 13 on the hot path of a 10⁴-element scan are real. Second — and this is
the reason to internalise the technique rather than the code — **the moment the alphabet stops being
a constant, the win becomes asymptotic.** For arbitrary Unicode, arbitrary words, or arbitrary
integers, comparing the two maps each step is Θ(|Σ|) and the total becomes Θ(n·|Σ|), while the
`matches` counter keeps it at Θ(n + |Σ|). The 26-letter version is the training-wheels case of a
technique that matters.

---

# 7. Optimal Approach

## Core Idea

Build `need` from `s1`. Sweep a window of width `m` across `s2` by advancing the right edge one
character at a time and, once the window is full, evicting one character from the left edge on the
same step. Maintain `window` incrementally and repair `matches` after each individual ±1. When
`matches` hits 26, every letter has exactly the required count, so the window is a permutation of
`s1` — return `True`.

Writing the loop as "always insert; evict too once `right >= m`" instead of "build the first window,
then slide" removes the special case for the first window and makes the `m > n` situation fall out
for free.

## Why This Works

`matches == 26` means `window[c] == need[c]` for every one of the 26 letters. Two strings over a
26-letter alphabet with identical per-letter counts are permutations of each other — that is
exactly what "permutation" means. And the window is a contiguous slice of `s2` by construction, so
finding one satisfies "some permutation of `s1` is a substring of `s2`".

Conversely, if such a substring exists, it starts at some index `k` and the loop reaches
`right = k + m − 1` with the window equal to `s2[k : k+m]`. At that moment every letter's count
agrees, so `matches == 26` and we return `True`. The scan cannot pass over a match without seeing
it, because it visits *every* window of width `m`.

One neat consequence, worth knowing because it removes a worry rather than adding a check:
`matches == 26` forces `sum(window) == sum(need) == m`, so it can only happen when the window is
already full. The `right >= m - 1` guard in the code is therefore provably redundant — it is kept
because it documents intent, not because anything depends on it. (I asserted this in testing rather
than trusting the argument: across every random case, whenever `matches` reached 26 the window size
was exactly `m`.)

## Invariant

**After the body of iteration `right` completes, `window` holds the exact per-letter counts of the
substring `s2[max(0, right − m + 1) : right + 1]`, and
`matches == |{ c : window[c] == need[c] }|`.**

Three readings of that:

- The first clause says the window is always the *last `m` characters seen*, or all of them if fewer
  than `m` have been seen. This is maintained by the paired insert/evict: insert always, evict once
  the window would otherwise exceed width `m`.
- The second clause is the one the algorithm's speed depends on. It is not something the code
  computes; it is something the code *preserves*, using the two update tables in section 6. Every
  time a single entry of `window` changes, `matches` is repaired for that entry alone — legitimate
  precisely because no other entry moved.
- Together they give the exit condition its meaning: `matches == 26` ⟺ `window == need` ⟺ the last
  `m` characters are a permutation of `s1`.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `m = len(s1)` and `n = len(s2)`. If `m > n`, return `False` — no window of the required width
   exists.
2. Create `need = [0] * 26` and `window = [0] * 26`. Fill `need` by walking `s1` and incrementing
   `need[ord(ch) - ord('a')]`.
3. Initialise `matches` to the number of letters `c` with `need[c] == 0`. With `window` all zeros,
   those are exactly the letters that already agree.
4. Loop `right` from `0` to `n - 1`:
5. &nbsp;&nbsp;**Insert.** Let `entering = ord(s2[right]) - ord('a')`; increment `window[entering]`.
   Then, *after* the increment: if `window[entering] == need[entering]`, add 1 to `matches`;
   else if `window[entering] == need[entering] + 1`, subtract 1 from `matches`.
6. &nbsp;&nbsp;**Evict, but only once the window is over-wide** — that is, when `right >= m`. The
   character leaving is `s2[right - m]` (not `right - m + 1`). Decrement its slot. Then, *after* the
   decrement: if `window[leaving] == need[leaving]`, add 1 to `matches`; else if
   `window[leaving] == need[leaving] - 1`, subtract 1 from `matches`.
7. &nbsp;&nbsp;**Test.** If the window is full (`right >= m - 1`) and `matches == 26`, return `True`.
8. If the loop finishes, return `False`.

---

# 9. Optimal Python Solution

```python
class Solution:
    def checkInclusion(self, s1: str, s2: str) -> bool:
        m, n = len(s1), len(s2)
        if m > n:
            return False

        need = [0] * 26
        window = [0] * 26
        for ch in s1:
            need[ord(ch) - ord('a')] += 1

        # matches = how many of the 26 letters currently have exactly the right count.
        # Every letter absent from s1 starts out correct, because window starts empty.
        matches = sum(1 for letter in range(26) if need[letter] == 0)

        for right in range(n):
            entering = ord(s2[right]) - ord('a')
            window[entering] += 1
            if window[entering] == need[entering]:
                matches += 1
            elif window[entering] == need[entering] + 1:
                matches -= 1

            if right >= m:
                leaving = ord(s2[right - m]) - ord('a')
                window[leaving] -= 1
                if window[leaving] == need[leaving]:
                    matches += 1
                elif window[leaving] == need[leaving] - 1:
                    matches -= 1

            if right >= m - 1 and matches == 26:
                return True

        return False
```

---

# 10. Optimal Complexity

## Time Complexity

**Θ(n + m)** in the worst case, where `n = len(s2)` and `m = len(s1)`.

Derived: building `need` walks `s1` once, Θ(m). Initialising `matches` is a fixed 26 iterations,
Θ(1) given the constant alphabet. The main loop runs at most `n` times; each iteration does one
character-to-index conversion, one list increment, at most two integer comparisons for the insert
repair, and — when `right >= m` — the same again for the evict, plus the final `matches == 26` test.
Every one of those is O(1), and there is no nested loop and no scan of the count vectors anywhere
inside the loop. So the loop is Θ(n) and the whole thing is Θ(n + m).

Each character of `s2` is touched exactly twice over the entire run: once when it enters the window
and once when it leaves. That "each element enters and leaves at most once" accounting is the
standard way to justify a sliding-window bound, and here it is not even amortised — it is exact,
because the window width is fixed.

The early `return True` can cut the scan short, but it cannot make the algorithm sublinear in `m`,
since `need` must be built first. The `False` case always costs the full Θ(n + m).

## Space Complexity

**O(1) auxiliary** — two lists of exactly 26 integers and a handful of scalars, regardless of input
size. No slicing (which would allocate), no `Counter`, no recursion.

Stated more generally: **O(|Σ|)**, where `|Σ|` is the alphabet size, which the constraints pin at
26. Say it that way in an interview and then note that the constraint makes it constant — it shows
you know which part of the bound came from the problem and which from the algorithm.

---

# 11. Why Is This Optimal?

Yes, with a real lower-bound argument for the time.

**Ω(n + m).** Any correct algorithm must read every character of `s2` in the worst case. Suppose it
returns an answer without reading `s2[j]`. Take `s1 = "a"` and `s2 = "b" * n`, for which the answer
is `False`; now change `s2[j]` to `"a"`, which makes the answer `True`. The algorithm cannot
distinguish the two inputs, so it is wrong on one of them. The same argument applies to `s1`:
changing one character of `s1` changes its multiset and therefore changes what counts as a match.
So Ω(n + m) reads are required, and this algorithm performs Θ(n + m) work. It is optimal up to
constant factors.

**Space is at the floor** given that we must remember `s1`'s composition in some form — and 26
integers is O(1) here, so there is nothing left to give back.

Where honesty is required: the `matches` counter is **not** an asymptotic improvement over comparing
the two 26-element vectors each step, because 26 is a constant. Both are Θ(n + m). What `matches`
buys is a constant factor of about 13× on the inner loop, and — more importantly — an algorithm
whose cost does not depend on the alphabet at all, which is what you need the moment the alphabet
is not small (section 20). Claiming that the counter changes the complexity class for *this*
problem would be overclaiming; claiming that it is the technique that generalises is exactly right.

---

# 12. Correctness Reasoning

**Setup is correct.** `need[c]` is the number of occurrences of letter `c` in `s1`, by construction.
`window` is all zeros, correctly describing the empty window. `matches` is initialised as
`|{c : need[c] == 0}|`, which equals `|{c : window[c] == need[c]}|` because `window[c] == 0` for
every `c`. So the invariant holds before the loop.

**The window clause is preserved.** At iteration `right`, we insert `s2[right]`. If `right >= m` we
also evict `s2[right - m]`. Before the step the window covered
`s2[max(0, right - m) : right]`; after inserting and (when applicable) evicting, it covers
`s2[max(0, right - m + 1) : right + 1]`, which has width `min(right + 1, m)`. So the window is
always the most recent `m` characters, or all of them if fewer have been seen.

**The `matches` clause is preserved.** Each update changes exactly one entry of `window`, say
`window[c]`, by ±1. For every letter `d ≠ c` neither `window[d]` nor `need[d]` changed, so its
contribution to `matches` is unchanged and nothing needs doing. For `c` itself there are three
cases, using the post-update value `w = window[c]` and `t = need[c]`:

- `w == t`: `c` now contributes. Before the update `c` did not contribute (its count was `t ∓ 1`,
  which is `≠ t`), so the contribution went 0 → 1 and `matches += 1` is right.
- `w == t + 1` after an increment (or `w == t − 1` after a decrement): the pre-update value was
  exactly `t`, so `c` contributed before and does not now; `matches -= 1` is right.
- otherwise: the pre-update value was `w ∓ 1 ≠ t` and the post-update value is `w ≠ t`, so `c`
  contributed neither before nor after; leaving `matches` alone is right.

Those three cases are exhaustive, so `matches` always equals `|{c : window[c] == need[c]}|`.

**The decision is correct.** `matches == 26` ⟺ `window[c] == need[c]` for all `c` ⟺ the window and
`s1` have identical letter multisets ⟺ the window is a permutation of `s1`. Returning `True` there
is sound. Conversely, if a permutation of `s1` occupies `s2[k : k+m]`, the iteration
`right = k + m − 1` has the window exactly equal to that substring, so `matches == 26` and the
function returns `True` no later than that point. Therefore returning `False` after the loop is
also sound.

**It terminates.** A single bounded `for` over `n` indices with no back-jumps and no inner loop.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `s1` longer than `s2` | `s1 = "abc"`, `s2 = "ab"` → `False` | `range(n - m + 1)` gives an empty loop (fine) but `s2[start:start+m]` silently returns a short slice in other formulations; index errors in a two-pointer version | Explicit `if m > n: return False`; even without it the `right >= m - 1` test never fires |
| Equal lengths — exactly one window | `s1 = "ab"`, `s2 = "ba"` → `True`; `s1 = "ab"`, `s2 = "bb"` → `False` | An eviction that runs on the last step and empties the window before the test; a loop over `range(m, n)` that never executes | Insert-always / evict-when-`right >= m` means with `n == m` nothing is ever evicted and the single full window is tested at `right = m - 1` |
| Repeated letters in `s1` | `s1 = "aab"`, `s2 = "abb"` → `False` | Comparing character *sets*, or checking "every letter of `s1` appears in the window" — both say `True` here | Counts are compared per letter, so `a` (1 vs 2) and `b` (2 vs 1) both disagree and `matches` stays below 26 |
| Match at the very first window | `s1 = "ab"`, `s2 = "abcdef"` → `True` | Code that builds the first window but forgets to test it before sliding | The test is inside the loop and fires at `right = m - 1`, which is the first full window |
| Match at the very last window | `s1 = "ef"`, `s2 = "abcdef"` → `True` | A loop bound of `range(m, n - 1)`, or testing before the final insert | `right` runs to `n - 1` inclusive, and the test comes after both the insert and the evict |
| Single-character `s1` | `s1 = "a"`, `s2 = "b"` → `False`; `s1 = "a"`, `s2 = "a"` → `True` | `m - 1 == 0`, so the test fires on the very first iteration — an implementation that assumes at least one eviction has happened breaks | The eviction is guarded by `right >= m`, which is simply false on the first step |
| All one letter | `s1 = "aaa"`, `s2 = "aabaa"` → `False` | Counting distinct letters instead of totals; concluding `True` because `s2` contains three `a`s somewhere | The `b` at index 2 makes `window['a']` fall to 2 in every window; `matches` never reaches 26 |
| Letters of `s1` present but never together | `s1 = "abc"`, `s2 = "ccccbbbbaaaa"` → `False` | Any check that ignores contiguity (a "does `s2` contain enough of each letter" one-pass count) | Only contiguous windows are ever summarised; the counts are of a window, never of all of `s2` |
| Maximum constraints | `s1 = "a" * 5000`, `s2 = "b" * 10000` → `False` | Θ(n·m) brute force times out at ~1 s per call | One pass, ~10⁴ constant-cost iterations, ~2 ms |

---

# 14. Dry Run the Optimal Solution

`s1 = "ab"`, `s2 = "eidbaooo"`, so `m = 2`, `n = 8`.

`need`: `a → 1`, `b → 1`, all other 24 letters `→ 0`. Since `window` starts empty, the 24 letters
with `need == 0` already agree, so **`matches` starts at 24**.

| right | s2[right] | insert → `matches` | evict (s2[right−m]) | evict → `matches` | window | `matches == 26`? |
| ----: | :-------: | -----------------: | :-----------------: | ----------------: | :----- | :--------------- |
| 0 | `e` | `window[e] = 1`, overshoots `need[e] = 0` → **23** | — (right < m) | 23 | `"e"` | window not full |
| 1 | `i` | `window[i] = 1`, overshoots → **22** | — (right < m) | 22 | `"ei"` | 22 ≠ 26 |
| 2 | `d` | `window[d] = 1`, overshoots → **21** | `e`: `window[e] = 0` = need → **22** | 22 | `"id"` | 22 ≠ 26 |
| 3 | `b` | `window[b] = 1` = `need[b]` → **23** | `i`: `window[i] = 0` = need → **24** | 24 | `"db"` | 24 ≠ 26 |
| 4 | `a` | `window[a] = 1` = `need[a]` → **25** | `d`: `window[d] = 0` = need → **26** | 26 | `"ba"` | **yes → return True** |

Read the `matches` column as a running score out of 26. It falls while junk letters accumulate
(`e`, `i`, `d` each overshoot their target of zero) and climbs back as those letters are evicted or
as the needed letters arrive at exactly the right count. The answer arrives the instant the score
is perfect, and the window at that moment is `"ba"` — a permutation of `"ab"`, sitting at index 3 of
`s2`.

Note row 4: the step both *added* the last needed letter and *removed* the last piece of junk, so
`matches` went up twice in one iteration. That is the maximum possible movement per step, which is
why a single `+1`/`−1` repair per operation suffices.

---

# 15. How I Would Explain This While Coding

> "The window length is fixed at `len(s1)`, and inside a window only letter counts matter. So the
> brute force is: for every window, build its 26 counts and compare with `s1`'s. That's O(n·m) and
> it's slow because consecutive windows share all but two characters.
>
> First fix, the standard one: keep the count vector and update it as the window slides — plus one
> for the character coming in on the right, minus one for the character going out on the left.
> That's O(1) per step for the *maintenance*.
>
> But now look at the comparison. Every step I'd be checking whether two 26-element vectors are
> equal, and only two of those 26 entries can possibly have changed since last time. So instead of
> asking 'are they equal?', I keep a running count of *how many* letters currently agree — call it
> `matches`. When a letter's count changes by one, only that letter's verdict can change, and it
> can only flip in two ways: I either just landed on the right count, which is `+1`, or I just left
> the right count by overshooting or undershooting by one, which is `−1`. Everything else is
> unchanged. So the repair is O(1) and the test is `matches == 26`.
>
> Two initialisation details I want to get right. `matches` starts at the number of letters that
> don't appear in `s1` at all, because those are already correct at zero — starting it at 0 would
> make the condition unreachable. And I'll write the loop as 'always insert, evict once
> `right >= m`', so I don't need a separate block to build the first window, and the case where
> `s1` is longer than `s2` handles itself.
>
> Θ(n + m) time, 52 integers of space. And the reason to prefer the counter over just comparing the
> vectors — which is also O(n) here, since 26 is a constant — is that this version doesn't depend on
> the alphabet size at all, which is what you'd need for Unicode or for arbitrary tokens."

---

# 16. How I Should Code It in an Interview

1. `m, n = len(s1), len(s2)` and the `if m > n: return False` guard first. Say that it is
   defensive rather than load-bearing, because the loop already handles it — the interviewer will
   appreciate that you know which of your lines are doing work.
2. Build `need` with an explicit loop over `s1`, not `Counter`. The 26-list is the point; reaching
   for `Counter` here means reaching for hashing and for a container whose equality semantics you
   then have to reason about.
3. Initialise `matches` and **say what it counts** before you write the expression: "how many of the
   26 letters currently have exactly the right count". Then
   `sum(1 for letter in range(26) if need[letter] == 0)`.
4. One loop, `for right in range(n)`. Insert block, then evict block, then test.
5. Name `entering` and `leaving` as variables. `window[ord(s2[right]) - ord('a')] += 1` inline is
   where index bugs hide.
6. Return `False` after the loop.

The order-of-operations traps that actually decide whether this works:

> **Repair `matches` *after* mutating the count, never before.** The two tables in section 6 are
> written in terms of the post-update value. If you test `window[c] == need[c]` before the
> increment you are asking about the previous window, and `matches` drifts out of sync within a few
> steps.

> **The evicted character is `s2[right - m]`, not `s2[right - m + 1]`.** Get this wrong and the
> window is width `m + 1` or `m − 1` forever. The sanity check: when `right == m`, the window
> should become `s2[1 : m+1]`, so the character leaving is `s2[0]` — and `right - m == 0`. ✓

> **Insert before evict, in that order, within one iteration.** The window momentarily holds `m + 1`
> characters, which is fine, and it keeps the "the window is the last `m` characters seen" invariant
> true at the point where you test it. Evicting first would drop a character that has not been
> replaced yet.

> **The `+ 1` on insert and the `− 1` on evict are not interchangeable.** Both express "the value
> before this change was the correct one", but the direction of travel flips the sign. Writing
> `need[c] + 1` in both branches is a real and very common bug; it makes `matches` too high and
> produces false positives on inputs with repeated letters.

> **`matches` starts at `26 − (distinct letters in s1)`, not at 0.** Starting at 0 makes
> `matches == 26` unreachable and the function always returns `False` — which passes Example 2 and
> fails Example 1, so a single sample test will not catch it.

Finally: check `matches == 26` **inside** the loop, after both blocks. Testing before the evict
means you are testing a window of width `m + 1`.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s1 = "ab", s2 = "eidbaooo"
Expected: True
The happy path, with the match in the middle and junk on both sides. Catches a `matches`
counter that is never repaired upward when junk letters are evicted, and catches
initialising `matches` to 0 (which returns False here).
```

```text
s1 = "ab", s2 = "eidboaoo"
Expected: False
The near-miss: both letters are present and adjacent-ish, but never inside one window
("bo" and "oa"). Catches any solution that checks membership rather than contiguity, and
catches an off-by-one in the eviction index that makes the window one character too wide.
```

```text
s1 = "aab", s2 = "abb"
Expected: False
Same letter set, wrong multiplicities, equal lengths so there is exactly one window.
Catches set-based comparison and catches using `+ 1` in the evict branch instead of `- 1`.
```

```text
s1 = "abc", s2 = "ab"
Expected: False
s1 longer than s2. Catches an unguarded loop that indexes past the end of s2, and confirms
the `right >= m - 1` test can never fire.
```

```text
s1 = "a", s2 = "a"
Expected: True
Minimum sizes, m == n == 1, so the window is full on the very first iteration and no
eviction ever happens. Catches code that assumes the first test comes after at least one
slide, or that builds the first window in a separate pre-loop of length m and then starts
the main loop at index m.
```

```text
s1 = "abc", s2 = "ccccbbbbaaaa"
Expected: False
Every needed letter appears in s2, in sufficient quantity, but never together. Catches the
"count all of s2 once and compare" non-solution, which returns True.
```

---

# 18. Common Interview Mistakes

- **Comparing sets instead of counts.** `set(window) == set(s1)` says `"aab"` and `"abb"` match. It
  is the single most common wrong answer here, and it passes both official examples.
- **Rebuilding the summary every step and calling it a sliding window.** `Counter(s2[i:i+m])` inside
  the loop is the brute force wearing a costume — Θ(n·m), and the slice allocates on top.
- **Sorting each window.** Correct but Θ(m log m) per step, strictly worse than counting, and it
  computes an ordering the problem explicitly does not care about.
- **Repairing `matches` before the count is updated**, so the counter describes the previous window.
- **Using `need[c] + 1` in both the insert and the evict branch.** The sign flips with the direction
  of travel; getting this wrong inflates `matches` and yields false positives.
- **Initialising `matches` to 0** instead of to the number of letters absent from `s1`.
- **Evicting `s2[right - m + 1]`**, which leaves the window one character too wide forever.
- **Testing `matches == 26` before the eviction** in the same iteration, i.e. against a window of
  width `m + 1`.
- **Solving the subsequence problem instead.** "Does `s2` contain enough of each letter?" ignores
  contiguity and answers `True` for `s1 = "abc"`, `s2 = "ccccbbbbaaaa"`.
- **Sliding a `Counter` and relying on its equality semantics.** Decrementing a `Counter` leaves
  zero-valued keys behind. On Python 3.10+ `Counter` equality treats missing keys as zero, so
  `Counter({'a':1,'b':1,'z':0}) == Counter('ab')` is `True` — I verified that on the 3.11 used
  here. On 3.9 and earlier it is plain dict equality and the same expression is `False`, so
  identical code silently returns the wrong answer. The 26-slot list has no such ambiguity, which
  is a decent reason to prefer it beyond speed.
- **Claiming the `matches` counter makes this O(n) "instead of O(26n)".** Those are the same
  complexity class. Say "constant factor here, asymptotic once the alphabet is unbounded" — that is
  the accurate and more impressive statement.
- **Forgetting that both strings can be at the ceiling simultaneously**, and quoting a complexity in
  terms of `n` alone. It is Θ(n + m).

---

# 19. Pattern Recognition

## Main Pattern

**Fixed-size sliding window over a frequency vector, with an O(1) aggregate (`matches`) standing in
for the expensive equality test.**

## What clues should make me think of it?

- The candidate substrings all have **the same, known length** — here because a permutation cannot
  change a string's length. Fixed length means both edges move together and there is no shrink
  phase.
- The property being tested is **order-independent within the window** — an anagram, a multiset, a
  count condition. That is what lets a window be summarised by a vector at all.
- The alphabet or value domain is **small and fixed**, so the summary is a constant-size array
  rather than a growing map.
- Consecutive windows **overlap heavily**, so the summary can be maintained rather than recomputed.
- The per-step check would otherwise be a **scan over the whole summary** — that is the cue for the
  aggregate counter.

## When should I NOT use this pattern?

- When the window length is **not fixed** — "longest substring with at most K distinct characters",
  "minimum window containing all of T" — you still slide, but with an inner shrink loop and a
  different termination condition. *Minimum Window Substring* (LC 76) needs `formed`/`required`
  bookkeeping precisely because its window grows and shrinks.
- When order **inside** the window matters. Then a count vector is not a sufficient summary and you
  need actual string matching — KMP, Z-function, or Rabin–Karp.
- When the condition is not **decomposable into independent per-symbol facts**. `matches` works
  because "the window is correct" factors into 26 independent "this letter is correct" facts. A
  condition like "the window's characters form a palindrome" does not factor that way.
- When the alphabet is huge and the windows are tiny. If `m` is 3 and `|Σ|` is a million,
  initialising a million-entry vector dwarfs the scan; use a dict keyed only on the symbols that
  actually appear.

## Related pattern

**Find All Anagrams in a String** (LC 438) is this exact algorithm with the early return replaced by
`result.append(right - m + 1)` — same loop, same counter, different output. **Minimum Window
Substring** (LC 76, problem 036 here) is the variable-width cousin and uses the same
"count-how-many-requirements-are-satisfied" scalar under the name `formed`, which is the clearest
evidence that the idea generalises. **Longest Substring Without Repeating Characters** (LC 3,
problem 003) and **Fruit Into Baskets** (LC 904, problem 029) are the variable-width windows whose
condition is a *distinct-count* rather than an exact multiset. And **Maximum Average Subarray I**
(LC 643, problem 043) is the same fixed-width skeleton where the summary is a single running sum
instead of a vector — the simplest member of the family.

---

# 20. Interview Follow-Ups

**"Return all starting indices, not just whether one exists."**
LC 438. Delete the early return and append `right - m + 1` when `matches == 26`. Still Θ(n + m)
time; space becomes O(number of matches), which can be Θ(n).

**"What if the alphabet is arbitrary — Unicode, words, or 32-bit integers?"**
Swap the two 26-lists for dictionaries and keep the same idea, but re-derive the exit condition.
Track `required = len(need)` (distinct symbols in `s1`) and `formed` = how many of those symbols
currently have exactly the right count. Because the window width is pinned at `m` and
`sum(need) == m`, `formed == required` already implies no foreign symbol is present — if every
needed symbol is at its exact count, those counts alone use up all `m` slots. Time stays Θ(n + m),
space becomes O(distinct symbols) instead of O(|Σ|), and now the counter is genuinely necessary:
comparing two maps each step would be Θ(n · |Σ|).

**"Why not just compare the two 26-element vectors every step?"**
That is section 21 — also Θ(n + m), simpler to write, about 13× more work in the inner loop. Say
that plainly rather than pretending the counter is asymptotically required.

**"What if `s1` may be empty?"**
`True` by convention — the empty string is a substring of everything. Out of constraints here, but
worth knowing what the shipped code already does, because it is not obvious: with `m = 0` and
`n >= 1` it returns `True`. The first iteration inserts `s2[0]` (dropping `matches` to 25) and then
immediately evicts it, because `right >= m` is `0 >= 0`, restoring `matches` to 26 — so the test
fires on the first step. The one case it gets wrong is `s1 == s2 == ""`, where the loop body never
runs and it returns `False`. If the constraint were relaxed, a leading `if m == 0: return True`
covers it. I checked both cases rather than reasoning about them.

**"Now allow at most one character mismatch."**
`matches == 26` no longer captures it. Track `deficit = Σ_c max(0, need[c] − window[c])`, also
maintainable in O(1) per update, and accept a window when `deficit <= 1`. Same skeleton, different
scalar — which is the point: the pattern is "maintain a scalar summary of the window's error",
and equality is only one choice of error function.

**"Could you do this with hashing instead?"**
Rabin–Karp over a *commutative* hash — for example `Σ 2^(26·count)` style tricks or a random-weight
sum `Σ w[c] · count[c]` — gives an O(1) update and an O(1) comparison, but it is probabilistic:
collisions produce false positives. The count-vector solution is exact at the same asymptotic cost,
so hashing is a worse trade here. Good to be able to name and dismiss.

**"What if `s2` is a stream you can only read once?"**
It still works: the algorithm only ever needs the incoming character and the one that left the
window `m` steps ago, so keep a ring buffer of the last `m` characters. O(m) space, Θ(1) per
character, and it never revisits the stream.

---

# 21. Alternative Optimal Approach

**Slide the window and compare the whole count vector each step.**

```python
class Solution:
    def checkInclusion(self, s1: str, s2: str) -> bool:
        m, n = len(s1), len(s2)
        if m > n:
            return False

        need = [0] * 26
        window = [0] * 26
        for ch in s1:
            need[ord(ch) - ord('a')] += 1
        for ch in s2[:m]:
            window[ord(ch) - ord('a')] += 1

        if window == need:
            return True

        for right in range(m, n):
            window[ord(s2[right]) - ord('a')] += 1
            window[ord(s2[right - m]) - ord('a')] -= 1
            if window == need:
                return True

        return False
```

This is the version most people write, and it deserves respect rather than dismissal:

- **Time:** Θ(m + 26·(n − m + 1)) = **Θ(n + m)**, because 26 is a constant. Same class as the
  `matches` version.
- **Space:** O(1), identical.
- **Readability:** better. There is no counter to keep in sync, no asymmetric `+1`/`−1` update rule,
  and the correctness argument is one line ("`window` is the window's counts; compare them").
- **Structure:** it builds the first window explicitly and then slides, which is a slightly
  different loop shape — note that `if window == need` has to be checked *before* the sliding loop,
  or the first window is never tested. That extra check is the price of the pre-loop.

So which do you present? Write this one first if you are short on time or nervous — it is correct,
it is linear, and a good interviewer will accept it. Then say: "the per-step comparison is 26
integer tests, and at most two of those entries can have changed, so I can keep a counter of how
many letters currently agree and make the test O(1)." Offering the upgrade *and* the honest caveat
that it is a constant-factor win at 26 letters, becoming an asymptotic win at unbounded alphabets,
is a stronger answer than either version alone.

Two approaches not worth presenting: sorting each window (Θ(m log m) per step — strictly dominated),
and a rolling *hash* over the counts (O(1) per step but probabilistic, so worse than an exact
solution of the same cost).

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Fixed-width sliding window over a 26-slot count vector + O(1) `matches` aggregate
**Brute Force:** Build `Counter(s2[i:i+m])` for every window and compare with `Counter(s1)`
**Brute Time:** Θ((n − m + 1)·m), worst at `m = n/2` → Θ(n²/4) ≈ 2.5×10⁷ ops, measured ~1 s
**Bottleneck:** Consecutive windows share `m − 1` characters yet the summary is rebuilt from
scratch — and once you fix that, 26 of the ~28 remaining ops per step are a re-comparison of
entries that cannot have changed
**Key Insight:** A window step changes exactly two letters' counts, so only those two letters'
verdicts can change — keep `matches` = how many of the 26 letters have the right count, and repair
it in O(1); `window == need` ⟺ `matches == 26`
**Optimal Algorithm:** For each `right`: insert `s2[right]` and repair; if `right >= m` evict
`s2[right − m]` and repair; return `True` when `matches == 26`
**Optimal Time:** Θ(n + m) — each character of `s2` enters and leaves the window exactly once
**Optimal Space:** O(1) — two 26-integer vectors (O(|Σ|) in general)
**Invariant:** `window` = counts of the last `min(right+1, m)` characters; `matches` = number of
letters `c` with `window[c] == need[c]`
**Main Edge Case:** `len(s1) > len(s2)` → `False`; and `s1 = "aab"`, `s2 = "abb"` → `False`
(same letter set, wrong multiplicities)
**Main Coding Trap:** Repair `matches` *after* the ±1; `+1` on insert vs `−1` on evict (the signs
differ); evict `s2[right − m]`; start `matches` at `26 − distinct(s1)`, not 0

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files, no
notebooks — so there is no prior implementation of this problem to review. I searched by title
(`Permutation in String`), by slug (`permutation-in-string`), by normalised filename
(`076_permutation_in_string`, `permutation_in_string`, `checkInclusion`) and by LeetCode number
(567); nothing matched.

If an implementation turns up later, five checks decide whether it is right: (a) does it compare
letter *counts* rather than sets — run `s1 = "aab"`, `s2 = "abb"`, which must be `False`; (b) does
the window summary get maintained incrementally, or is a `Counter` rebuilt per window (which is the
brute force and will be Θ(n·m)); (c) if it maintains a `matches`/`formed` counter, is that counter
repaired *after* each ±1 and does it use `need[c] + 1` on insert but `need[c] − 1` on evict; (d) is
the evicted index `right − m`, checked with `s1 = "ab"`, `s2 = "eidboaoo"`, which must be `False`
and comes out `True` if the window is one character too wide; and (e) does it guard
`len(s1) > len(s2)`, checked with `s1 = "abc"`, `s2 = "ab"`.
