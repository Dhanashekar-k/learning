# Valid Palindrome

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/valid-palindrome
**Topics:** Two Pointers, String
**Main Pattern:** Two pointers over a *virtual* filtered string (skip-and-compare, no copy)
**CSV Position:** 95
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given a string `s` of printable ASCII. Define a *cleaned* version of it: drop every
character that is not a letter or a digit, and lowercase what survives. Return `True` if that
cleaned string reads the same in both directions.

The wording that actually controls the code:

- **"alphanumeric"**, not "alphabetic". Digits stay. `"0P"` cleans to `"0p"`, which is **not** a
  palindrome, so the answer is `False`. If you filter with `isalpha()` you get `"p"` and answer
  `True` — a wrong submission that passes every hand-picked example you are likely to invent.
- **"converting all uppercase letters into lowercase"** is a comparison rule, not a
  transformation we must return. We never produce the cleaned string as output; nobody looks at
  it. That is a hint we may not need to build it at all.
- **Spaces, punctuation, and symbols are removed**, not treated as mismatches. `"A man, a plan"`
  and `"amanaplan"` are the same input as far as the palindrome test is concerned.
- The result is a plain **boolean**. There is no index to report and no string to reconstruct.
- Constraints: `1 <= len(s) <= 2 * 10^5`, and `s` consists only of printable ASCII. The upper
  bound rules out anything quadratic; the ASCII guarantee is what makes `str.isalnum()` and
  `str.lower()` safe to lean on without a Unicode discussion.

What makes it more than a one-liner: the problem defines the property on a string that does not
exist yet. The naive move is to *materialise* it. Everything interesting here — the O(1)-space
solution, the crash you will get if you are careless, and the case an interviewer will probe —
comes from deciding to walk the derived string **without ever building it**. The palindrome
check itself is the easy half.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate with the two filtering rules made explicit, and say "alphanumeric" out loud so the
   digit question is settled before you write code.
2. Pin down the degenerate input: what should `", . ; !"` return? Get agreement that a string
   with nothing left after filtering is a palindrome — the official example `" " -> true`
   settles it, but saying it first shows you looked.
3. Name the obvious solution — build the cleaned string, compare it to its reverse — and give
   its cost honestly: O(n) time, **O(n) space**.
4. Then say the sentence that turns an Easy problem into a real answer: "the O(n) space is the
   only thing wrong with that, and I think I can get rid of it by skipping the junk characters
   as I walk rather than removing them up front."

Something you could actually say:

> "So I'm testing a palindrome, but on a filtered, lowercased version of the string — letters
> and digits only, everything else deleted. The straightforward version is one pass to build the
> cleaned string and then compare it against its reverse; that's linear time but it allocates a
> second copy of up to 200 000 characters. Since I only ever *read* the cleaned string, I don't
> think I need to store it. I can put a pointer at each end of the original, have each pointer
> hop over anything that isn't alphanumeric, and compare what they land on. Same linear time,
> constant extra space, and it can bail out early — for a string that fails on the very first
> pair, the copying version still filters all 200 000 characters before it notices.
> The case I want to be careful about is a string with no alphanumeric characters at all,
> because then the pointers have nothing to land on and a naive skip loop walks off the end."

That last sentence is worth saying before you write the loop rather than after you crash on it.

---

# 3. Clarifying Questions

- Does "alphanumeric" include digits, or only letters? (It includes digits — this is the one
  clarification that changes the output on a real LeetCode test case.)
- If nothing survives the filter, is the empty string a palindrome? (Yes, and the official
  examples confirm it.)
- Is the input guaranteed ASCII, or could it contain accented characters, non-Latin scripts, or
  full-width digits? (ASCII here. It matters: `'²'.isalnum()` and `'٣'.isalnum()` are both
  `True` in Python, and `'İ'.lower()` produces two code points, so a Unicode input would need
  `casefold()` and a decision about what "alphanumeric" means.)
- Is underscore alphanumeric? (No — `'_'.isalnum()` is `False` — so `"ab_ba"` is `True`. Worth
  confirming because underscore is "word character" in regex, `\w`, which is a different set.)
- Am I allowed to allocate a filtered copy, or do you want constant extra space?
- Is `s` immutable / can I modify it in place? (Python strings are immutable, so this decides
  nothing here, but in C the in-place answer is different.)

Do **not** ask what a palindrome is, or whether case matters — the statement spells both out.

**Which constraints decide the algorithm.** `n` up to `2 × 10^5` means linear time is required
and comfortably achievable; it does *not* by itself force O(1) space, since a 200 000-character
copy is only a couple of hundred kilobytes. So the space target is an interview convention, not
a hard limit — which is exactly why it is what gets asked about. The "printable ASCII"
guarantee is what lets `isalnum()` and `lower()` stand in for the problem's definition without
argument; drop that guarantee and the filtering predicate becomes the hard part of the problem
rather than a detail.

---

# 4. What Should I Notice?

### The property is defined on a string the problem never asks you to produce

Read the statement again: *"after converting … and removing …, it reads the same forward and
backward"*. It describes a transformation `s -> t` and then asks a yes/no question about `t`.
The question never asks for `t`. Whenever a problem is shaped like "apply transformation X,
then test property P", the first thing to ask is whether P can be tested against the original
with X applied **lazily, one character at a time**. Here it can, because the transformation is
purely local: whether a character survives, and what it becomes, depends on that character
alone — not on its neighbours, not on its position, not on anything the filter has already
emitted. A filter with that property never needs to be materialised.

### "Reads the same forward and backward" is a condition on mirror *pairs*

It is not a condition on the string as a whole, so it does not need the whole string in hand. It
needs, repeatedly, "the next surviving character from the left" and "the next surviving
character from the right". Two indices moving inward supply both. Nothing else about the
cleaned string is ever consulted — notably, **you never need its length**, which is the reason
the algorithm does not need a pre-pass to compute one.

### The filter can eat an unbounded run of characters, including all of them

`"a,,,,,,,,,,a"` has a nine-character gap in the middle; `"!@#$%^&*()"` has nothing at all. So
the "advance one step" operation is really "advance an unbounded number of steps", i.e. an inner
loop, not `left += 1`. And an inner loop that scans for something which may not exist needs a
bound. That is where the only real bug in this problem lives.

### "Alphanumeric" and "lowercase" are two independent rules — keep them separate

Filtering decides *which* characters participate; case folding decides *how* they compare. It is
tempting to fuse them ("lowercase everything, then keep a–z"), which silently drops digits.
Keep the predicate (`isalnum`) at the skipping step and the fold (`lower`) at the comparing
step, and both rules stay visible in the code.

### `n` up to 2×10^5 with a boolean answer

Nothing to reconstruct, no output to build, no state worth caching. That combination —
pairwise-symmetric condition, no output, large `n` — is a two-pointer problem essentially by
elimination. There is no sensible hash map, stack, or DP formulation of "is this a palindrome".

---

# 5. Brute-Force Approach

## Intuition

Do exactly what the problem says, in the order it says it. Walk the string once, keep the
alphanumeric characters, lowercase them, collect the result, and then check whether that
collection equals its own reverse.

## Algorithm

1. Create an empty list `cleaned`.
2. For each character `ch` in `s`: if `ch.isalnum()`, append `ch.lower()` to `cleaned`.
3. Return `cleaned == cleaned[::-1]`.

Using a list rather than repeated string concatenation matters: `cleaned = cleaned + ch` inside
a loop is quadratic in the general case, and relying on CPython's in-place `+=` optimisation to
rescue it is not something to do in an interview.

## Python Code

```python
class Solution:
    def isPalindrome(self, s: str) -> bool:
        cleaned = []
        for ch in s:
            if ch.isalnum():
                cleaned.append(ch.lower())

        return cleaned == cleaned[::-1]
```

## Time Complexity

**O(n).** The filter loop runs exactly `n` times and does O(1) work per character: one
`isalnum()` test, and for survivors one `lower()` call and one amortised-O(1) list append.
Building `cleaned[::-1]` copies `m <= n` elements. The `==` comparison walks the two lists in
parallel and stops at the first difference, so it costs at most `m` element comparisons. Total:
`n + m + m <= 3n` element-touches, i.e. **O(n)** with a constant of roughly 3.

So this is *not* asymptotically slow. Saying otherwise would be overclaiming, and an interviewer
will catch it. The problem with this solution is elsewhere.

## Space Complexity

**O(n) auxiliary**, and that is the real cost. `cleaned` holds up to `n` entries, and
`cleaned[::-1]` allocates a second list of the same size, so the peak is `2m` list slots — for
`n = 2 × 10^5` that is two Python lists of 200 000 pointers, on the order of 3 MB, plus the
lowercased single-character strings (which CPython interns for ASCII, so those are cheap).

## Why This Approach Is Too Slow / Not Ideal

Three concrete costs, and each one points at a different part of the fix:

1. **It allocates a copy of the input to answer a yes/no question.** The cleaned string is
   write-once, read-once, and then thrown away. Every byte of that allocation is pure overhead
   for a function whose return value is one bit.

2. **It always reads the entire input, even when the answer is fixed by the first pair.** Take
   `s = "b" + "a" * 199998 + "c"`. The answer is decided by `s[0] = 'b'` and `s[-1] = 'c'`, but
   the filter loop still visits all 200 000 characters before the comparison is even allowed to
   start. There is no early exit available, because the comparison cannot begin until it knows
   where the cleaned string *ends* — and finding the end means reading everything. The
   two-pointer version answers this input after touching two characters.

3. **It walks the data three times** (filter, reverse, compare) where one partial pass suffices.
   In CPython the reverse and compare run in C so the wall-clock penalty is smaller than the
   factor of 3 suggests — but it is still three traversals of a 200 KB object where the optimal
   does at most one.

The fix for all three is the same, and it is worth stating as one sentence: **stop producing the
filtered string and start consulting it on demand.**

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

"Repeated" is slightly the wrong word for this problem, and noticing that is part of giving a
good answer. The brute force does not re-do the same computation `n` times the way a nested-loop
search does. What it does is **materialise an intermediate result that is consumed exactly
once, in a strictly predictable order, and never revisited.**

Look at how `cleaned` is used after it is built. The comparison `cleaned == cleaned[::-1]` reads
position 0 and position `m-1`, then 1 and `m-2`, then 2 and `m-3`, and so on. It touches each
entry at most twice, in a completely known sequence, and it never jumps around, never re-reads,
never needs a random-access lookup. A data structure whose only access pattern is "give me the
next one from the left, and the next one from the right" is not being used as a data structure
at all. It is being used as a **stream, in two directions** — and a stream you can regenerate on
demand does not need to be stored.

The second, sharper waste is the ordering dependency: building `cleaned` *completely* is a
prerequisite for starting the comparison, because the comparison needs `m`. That is what
destroys the early exit. The work is not repeated; it is **prematurely completed**.

## What information do I wish I had?

> "When I'm standing at some position in the original string and want to compare the next
> surviving character from the left against the next surviving character from the right, I wish
> I could get both of those *without having already scanned everything in between*."

Two things are packed into that wish, and both are needed:

- I need `t[k]` — the k-th surviving character from the left — cheaply. That is easy: keep an
  index and walk forward past the junk.
- I need `t[m-1-k]` — the k-th surviving character from the **right** — cheaply, *without
  knowing `m`*. This is the half that looks impossible until you look at it directly. Counting
  from the right end requires knowing where the right end is, and the right end of `t` is not
  the right end of `s`.

The resolution: I do not need to *count* from the right, I only need to *walk* from the right.
The original string has a right end (`n - 1`) that costs nothing to find, and the same
skip-forward trick run backwards from there produces the survivors of `t` in reverse order. `m`
never appears. That is the whole optimisation, and it works precisely because the filter is
position-independent — a character's survival does not depend on which direction you approached
it from.

## What data structure or technique provides that?

**Two pointers on the original string, each with its own skip loop.** No auxiliary structure at
all — which is unusual enough to be worth saying out loud, because the reflex on string problems
is to reach for a set, a counter, or a cleaned copy.

- `left` starts at `0` and, before each comparison, advances while `s[left]` is not
  alphanumeric. When it stops, `s[left]` is the next unconsumed survivor from the left — i.e.
  `t[k]` for the current `k`.
- `right` starts at `n - 1` and symmetrically retreats while `s[right]` is not alphanumeric,
  landing on `t[m-1-k]`.
- The comparison folds case at the point of use: `s[left].lower() != s[right].lower()`. Nothing
  is transformed in advance, so nothing is stored.

The one piece of engineering this needs is a **bound on the skip loops**. `while not
s[left].isalnum(): left += 1` will run past index `n-1` and raise `IndexError` on an input like
`".,"`, where there is no survivor to find. The bound is `left < right` — the same condition the
outer loop uses — and it is not merely defensive: it is what makes the all-punctuation case come
out `True` instead of crashing. Section 12 shows why that particular bound is exactly right and
not just "safe".

## What complexity does that remove?

- **O(n) auxiliary space → O(1).** The cleaned string is never allocated; two integers replace
  it. This is the headline change and the only one that is asymptotic.
- **Three passes → at most one, and often far less than one.** Each character of `s` is visited
  at most once in total, by exactly one of the two pointers, because the pointers move
  monotonically toward each other and stop when they meet. The `n + m + m` touch count collapses
  to at most `n`.
- **No early exit → early exit.** On `"b" + "a"*199998 + "c"` the optimal returns `False` after
  reading two characters; the brute force reads 200 000. Same asymptotic class, wildly different
  behaviour on the inputs that fail fast.

The honest summary — and the one to give an interviewer — is: **the time complexity does not
improve asymptotically; the space does, from O(n) to O(1), and the constant factor and
best-case behaviour improve substantially.** This is a problem where the optimisation is about
memory and mechanical honesty rather than about beating a quadratic. Claiming "I made it O(n)
from O(n²)" here would be wrong, and pretending the brute force is unusable would be wrong too:
it passes LeetCode comfortably. What it does not do is answer the question the interviewer is
actually asking.

---

# 7. Optimal Approach

## Core Idea

Put an index at each end of the **original** string. Repeatedly:

1. Slide `left` rightwards until it sits on an alphanumeric character (or reaches `right`).
2. Slide `right` leftwards until it sits on an alphanumeric character (or reaches `left`).
3. Compare the two characters case-insensitively. If they differ, return `False`.
4. Step both pointers inward by one and repeat.

If the pointers meet or cross without ever disagreeing, return `True`. The filtered string is
consumed one mirror pair at a time and never exists in memory.

## Why This Works

The skip loops make each pointer land on exactly the character that the cleaned string would
have at the corresponding position: `left` lands on the k-th survivor counting from the front,
`right` on the k-th survivor counting from the back. So the comparison the algorithm performs on
iteration `k` is character-for-character the comparison `t[k] == t[m-1-k]` that the definition
of "palindrome" demands — the algorithm is checking the right condition, it is just reading the
operands from a different place. When the pointers meet, every pair has been checked and at most
one unpaired middle character remains, which is a palindrome by itself.

## Invariant

**At the top of the outer `while left < right` loop**, for some `k >= 0`:

1. The alphanumeric positions of `s` that are strictly **before** `left` are exactly the first
   `k` alphanumeric positions of `s`, and the alphanumeric positions strictly **after** `right`
   are exactly the last `k`.
2. Those two groups mirror each other under case folding: for every `0 <= i < k`,
   `t[i] == t[m-1-i]`, where `t` is the cleaned string and `m = len(t)`.
3. `0 <= left <= right + 1 <= n`, so neither pointer has escaped the string.

In words: `s` decomposes as `A + M + B`, where `A = s[0 .. left-1]` and `B = s[right+1 .. n-1]`
contribute exactly `k` survivors each and those survivors are confirmed mirror images, and
`M = s[left .. right]` is the untested middle. Every iteration peels one more matched pair off
the outside and shrinks `M`.

**Inside the skip loops**, the invariant being maintained is narrower but is the one that keeps
the program from crashing: `left <= right` at all times, because each loop is guarded by
`left < right` and moves by one. Neither pointer can pass the other, so neither can leave
`[0, n-1]`.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `left = 0` and `right = len(s) - 1`.
2. While `left < right`:
3. &nbsp;&nbsp;While `left < right` **and** `s[left]` is not alphanumeric: `left += 1`.
4. &nbsp;&nbsp;While `left < right` **and** `s[right]` is not alphanumeric: `right -= 1`.
5. &nbsp;&nbsp;If `s[left].lower() != s[right].lower()`: return `False`.
6. &nbsp;&nbsp;`left += 1`; `right -= 1`.
7. Return `True`.

Three details that are easy to get wrong and are worth deciding before you type:

- The `left < right` guard appears in **both** inner loops, not just the outer one. Without it,
  step 3 runs off the end of an all-punctuation string.
- Step 5 runs even in the case where steps 3–4 left the pointers equal. That is deliberate and
  harmless — it compares one character with itself, which always succeeds — and it keeps the
  loop body to a single shape with no special case. If you prefer, you can guard it with
  `if left < right:`, but you do not need to.
- Step 6 advances both pointers unconditionally after a successful comparison. Advancing only
  one is an infinite loop.

---

# 9. Optimal Python Solution

```python
class Solution:
    def isPalindrome(self, s: str) -> bool:
        left, right = 0, len(s) - 1

        while left < right:
            # Skip anything that is not a letter or a digit. The `left < right`
            # guard is what keeps these loops from running off either end when
            # the string is all punctuation.
            while left < right and not s[left].isalnum():
                left += 1
            while left < right and not s[right].isalnum():
                right -= 1

            if s[left].lower() != s[right].lower():
                return False

            left += 1
            right -= 1

        return True
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** The bound comes from pointer movement, not from counting loop iterations, because the
outer loop and the two inner loops interleave.

`left` only ever increases and `right` only ever decreases, in steps of exactly 1, and the
guards keep `left <= right` throughout. So `left` takes at most `n` distinct values over the
entire run, `right` takes at most `n`, and together they take at most `n` steps in total —
every index of `s` is stepped onto by at most one of the two pointers, since they stop when they
meet. Each individual step costs O(1): one `isalnum()` test, or one `lower()` call plus one
character comparison, all of which are constant-time on a single ASCII character.

Total: at most `n` pointer steps at O(1) each, so **O(n)** with a constant near 1 — versus the
brute force's `~3n` element touches across three passes.

Best case is genuinely O(1): `"ba…ac"` returns after two character reads. Worst case is a true
palindrome with no punctuation, where the pointers walk the whole string and every character is
examined once.

## Space Complexity

**O(1) auxiliary.** Two integer indices, and the one-character strings produced by `.lower()`,
which are transient and interned for ASCII. Nothing scales with `n`: no cleaned list, no
reversed copy, no slice, no recursion frame.

The distinction worth stating: `s[left].lower()` allocates nothing meaningful (a one-character
ASCII string, which CPython has pre-allocated), whereas `s[left:right+1].lower()` would allocate
up to `n` characters. Character-at-a-time folding is what keeps the O(1) claim honest.

---

# 11. Why Is This Optimal?

**Time: yes, up to constant factors, with a real lower-bound argument.** Any correct algorithm
must read essentially every character of `s` in the worst case. Suppose an algorithm returns
`True` on some palindromic input without reading index `k`. An adversary replaces `s[k]` with
`'z'` (or with `'.'`, changing which characters pair with which). The algorithm's observations
are identical, so it still answers `True`, but the modified string need not be a palindrome. So
Ω(n) reads are necessary in the worst case and we achieve O(n). Note the worst-case qualifier
matters here: on *some* inputs — the ones that fail at the first pair — no algorithm needs more
than O(1) reads, and this one takes advantage of that.

**Space: yes, and this is the interesting half.** O(1) auxiliary space is the floor for any
algorithm that produces a one-bit answer, and we hit it. More usefully: the brute force's O(n)
is *not* forced by the problem, and demonstrating that is the actual content of the question.

**Where it is not optimal: the constant factor in CPython.** A Python-level loop doing `n`
iterations of attribute lookup, method call, and comparison is slower in wall-clock terms than
the O(n)-space version, whose filtering and reversal happen inside C. For `n = 2 × 10^5` the
copying version typically wins by a few times on a real interpreter. So this is the standard
interview-optimal solution — asymptotically best in both time and space — and the tradeoff it
makes is *asymptotic space in exchange for interpreter-level constant factor*. Section 21 is the
other side of that trade, and being able to state both is a better answer than championing
either.

---

# 12. Correctness Reasoning

Let `keep = [i for i in range(n) if s[i].isalnum()]` be the surviving positions in increasing
order, `m = len(keep)`, and `t[i] = s[keep[i]].lower()` the cleaned string. We must show the
function returns `True` exactly when `t[i] == t[m-1-i]` for all `i`.

### The pointers land on the right characters

Claim: at the top of the outer loop with the invariant of section 7 holding for some `k`, if the
two skip loops finish with `left < right`, then `left == keep[k]` and `right == keep[m-1-k]`.

*Proof.* By invariant (1), the survivors strictly before `left` are exactly `keep[0..k-1]`, so
the first survivor at or after `left` is `keep[k]`. The first skip loop advances `left` while
`s[left]` is not alphanumeric and `left < right`; if it exits with `left < right` then it exited
on the `isalnum()` test, so `s[left]` is a survivor at or after the old `left`, hence exactly
`keep[k]`. The second loop moves only `right`, so `left` is unaffected by it; the symmetric
argument gives `right == keep[m-1-k]`. Finally `left < right` implies `keep[k] < keep[m-1-k]`,
so `k < m-1-k` and the two are genuinely distinct positions of `t` — we are comparing a real
mirror pair, never an element with itself. ∎

So the comparison on this iteration is exactly `t[k] == t[m-1-k]`. Returning `False` there is
correct: a single violated mirror pair means `t` is not a palindrome.

### The exits are correct

The loop can end in two ways.

**(a) The skip loops leave `left == right`.** Then the comparison in the body compares
`s[left].lower()` with itself, which always succeeds, and the subsequent `left += 1; right -= 1`
makes `left > right`, ending the loop with `True`. Is that right? The survivors not yet consumed
are precisely those in `[left, right] = [left, left]` — a single position — so there are either
0 or 1 of them, i.e. `m - 2k` is 0 or 1. Combined with invariant (2), `t` splits as a confirmed
mirrored prefix of length `k`, a middle of length 0 or 1, and the mirrored suffix. Every pair
`(i, m-1-i)` is either one of the `k` confirmed pairs or the case `i == m-1-i`, which is trivial.
So `t` is a palindrome and `True` is correct.

**(b) The outer condition `left < right` fails at the top.** Then `right <= left`, so the window
`[left, right]` holds at most one position and therefore at most one unconsumed survivor. The
same argument as (a) applies. This covers `n = 1` (`left = right = 0`, body never runs) and the
already-finished case after the final pair.

### No out-of-range access, and no crash on all-punctuation input

`left` increases only inside loops guarded by `left < right`, so it never exceeds `right`;
`right` decreases only under the same guard, so it never falls below `left`. Since we start with
`0 <= left` and `right <= n-1`, we always have `0 <= left <= right <= n-1` whenever `s[left]` or
`s[right]` is indexed. For `s = ".,"`: `left = 0, right = 1`; the first skip loop moves `left` to
1 and then stops because `left < right` fails; the second loop does not run; the body compares
`s[1]` with `s[1]`, succeeds, and the pointers cross — returning `True`, which is the correct
answer for a string that filters to empty. Remove either guard and this input raises
`IndexError`. That single test is the reason both guards exist.

### Termination

Every completed outer iteration executes `left += 1` and `right -= 1`, decreasing `right - left`
by exactly 2. The skip loops only decrease it further, and never increase it. Since the loop
exits when `right - left <= 0`, and the quantity strictly decreases by at least 2 per iteration,
the loop runs at most `⌈n/2⌉` times. No recursion is involved, so `n = 2 × 10^5` poses no stack
risk.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Nothing survives the filter | `" "`, `".,"`, `"!@#$%^&*()"` | Unguarded skip loop walks past index `n-1` → `IndexError`; or returning `False` because "no characters matched" | `left < right` guard halts the skip; the pointers meet, the body compares one character with itself, and the function returns `True` |
| Digits vs letters | `"0P"` → `False` | Filtering with `isalpha()` instead of `isalnum()` drops the `0`, leaves `"p"`, returns `True` | `isalnum()` keeps digits, so `'0'` is compared against `'p'` and the mismatch is reported |
| Mixed case | `"Aa"`, `"Ab,Ba"` → `True` | Comparing raw characters; `'A' != 'a'` | Both sides are folded with `.lower()` at the moment of comparison |
| Long junk run between survivors | `"a,,,,,,a"` → `True` | Advancing the pointer by a single `if` instead of a `while`, so one hop is not enough | Each skip is a `while` loop that consumes the entire run before comparing |
| Junk run at one end only | `",,,,,a"`, `"a,,,,,"` → `True` | A skip loop bounded by `n` rather than by the other pointer overshoots and pairs junk with a letter | Both loops stop at the opposite pointer, so a one-survivor string ends with `left == right` → `True` |
| Underscore and other `\w` characters | `"ab_ba"` → `True`, `"0_0"` → `True` | Using a regex `\w` or "is not a space" as the filter keeps `_` and breaks the pairing | `'_'.isalnum()` is `False`, so it is skipped exactly like punctuation |
| Minimum input | `"a"`, `"."` → `True` | Indexing `s[1]`, or a `left <= right` outer condition that compares and then advances past the ends | `left == right == 0`, the outer condition `0 < 0` is false, so the body never runs |
| Mismatch at the outermost pair, maximum size | `"b" + "a"*199998 + "c"` → `False` | Building the cleaned copy first costs 200 000 reads before the answer is even reachable | Two character reads, one comparison, immediate `False` |

---

# 14. Dry Run the Optimal Solution

`s = "0a, A0!"` — length 7, indices 0–6. Cleaned it is `"0aa0"`, a palindrome, so the answer
should be `True`. It exercises digits, case folding, and a two-character junk run.

| step | left in | right in | skip left → | skip right → | s[left] | s[right] | folded compare | action |
| ---- | ------: | -------: | ----------: | -----------: | ------- | -------- | -------------- | ------ |
| 1 | 0 | 6 | 0 (`'0'` alnum) | 5 (`'!'` skipped) | `0` | `0` | `'0'` vs `'0'` ✔ | advance to 1, 4 |
| 2 | 1 | 4 | 1 (`'a'` alnum) | 4 (`'A'` alnum) | `a` | `A` | `'a'` vs `'a'` ✔ | advance to 2, 3 |
| 3 | 2 | 3 | 3 (`','`, `' '` skipped; stops at `left == right`) | 3 (guard already false) | `A` | `A` | same index ✔ | advance to 4, 2 |
| 4 | 4 | 2 | — | — | — | — | — | `4 < 2` false → return `True` |

Step 3 is the case worth watching: the left pointer consumed `s[2] = ','` and `s[3] = ' '`… and
stopped at index 3 not because it found a survivor but because `left < right` became false. The
body then compared `s[3]` with `s[3]`, which is why the unguarded-comparison shape is safe.

Now a failing case, `s = "0P"`, which is the digit trap:

| step | left | right | skip | s[left] | s[right] | folded compare | action |
| ---- | ---: | ----: | ---- | ------- | -------- | -------------- | ------ |
| 1 | 0 | 1 | neither moves — both alphanumeric | `0` | `P` | `'0'` vs `'p'` ✘ | return `False` |

An `isalpha()` filter would have discarded `'0'` here, compared `"p"` against itself, and
returned `True`.

---

# 15. How I Would Explain This While Coding

> "The definition is on a filtered, lowercased copy of the string, so the obvious version builds
> that copy and compares it against its reverse — linear time, but linear extra space, and it
> has to read the whole input before it can start comparing.
> I only ever read that copy, and I read it in a completely fixed order: front and back, moving
> inward. So I don't need to store it, I can generate it as I go. Two indices, one at each end
> of the original string.
> Before each comparison I move the left one forward past anything that isn't a letter or digit,
> and the right one backward the same way. Then I compare what they landed on with `.lower()` on
> both sides, so case folding happens at the point of comparison rather than up front — that
> way I never build a lowercased string either.
> The guard on those skip loops is the part I want to get right. If I write `while not
> s[left].isalnum(): left += 1` with no bound, then on an input like `'.,'` — nothing
> alphanumeric at all — the pointer runs off the end and I get an IndexError. So both inner
> loops carry the same `left < right` condition as the outer loop. That also gives me the right
> answer for that input: the pointers meet, the comparison degenerates to a character against
> itself, it passes, and I return True — which is correct, because an empty string is a
> palindrome and the official examples say so.
> I'm using `isalnum`, not `isalpha`, because digits count — `'0P'` has to come out false.
> For cost: each pointer only moves inward and they stop when they meet, so between them they
> take at most n steps, all constant work — O(n) time, O(1) space. And it exits early: if the
> outermost pair disagrees I'm done after two reads, where the copying version would still have
> filtered all 200 000 characters."

---

# 16. How I Should Code It in an Interview

1. Initialise `left, right = 0, len(s) - 1` on one line, and say what they mean: positions in the
   **original** string, not in some cleaned version.
2. Write the outer `while left < right:` — strictly less-than. With `<=` you would compare the
   centre character against itself and then step the pointers past each other, which is harmless
   *here* but is the kind of loose bound that breaks the moment the loop body gains a side
   effect.
3. Write **both** skip loops before the comparison, each with the `left < right` guard. Type the
   guard as part of the loop, not as an afterthought — this is the one line you must not forget.
4. Compare with `.lower()` on **both** sides. Folding only one side is a real bug that passes
   symmetric-case tests like `"aa"` and fails `"Aa"`.
5. Advance both pointers after a successful comparison.
6. `return True` at the bottom.

Order-of-operations traps that actually bite here:

> **Skip before you compare, and skip both sides before comparing either.** The natural but wrong
> shape is: compare, and if one side is junk, skip it and `continue`. That works, but it silently
> re-enters the outer loop and re-tests the outer condition, which changes when the guards apply.
> Doing both skips first, then one comparison, keeps the loop body a single straight line with
> one exit — much easier to narrate and to prove correct.

> **The guard belongs in the inner loops, not only the outer one.** The outer `while left < right`
> does not protect you: once you enter the body, an unguarded inner loop can run all the way to
> `n` before the outer condition is ever re-checked. `".,"` is the two-character test that
> catches it, and it costs nothing to run.

> **`isalnum`, not `isalpha`, and not "not a space".** Three different predicates, three
> different answers on `"0P"`, `"ab_ba"`, and `"a.b"` respectively. Pick the one the statement
> names.

> **Fold case at the comparison, not by rebuilding the string.** Writing `s = s.lower()` at the
> top is tempting and technically fine for time, but it allocates a full copy and quietly
> invalidates the O(1) space claim you are about to make. If you do it, say so.

> **Return `True` at the end, not `False`.** Falling out of the loop means every pair matched.

If you are under time pressure and the interviewer signals they only want it working, write the
filtered-copy version first — it is three lines — then immediately say "this is O(n) space; the
two-pointer version removes that", and write the real one. Leading with the honest cost of the
easy version is much stronger than being asked for it.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "A man, a plan, a canal: Panama"
Expected: True
The official happy path. Catches a missing .lower(), a skip loop that only handles spaces and
not punctuation, and an off-by-one in the initial `right = len(s) - 1`.
```

```text
s = ".,"
Expected: True
Nothing survives the filter. This is the single most important test in the problem: an
unguarded inner skip loop raises IndexError here, and a "no characters matched means false"
shortcut returns the wrong answer.
```

```text
s = "0P"
Expected: False
Digits are alphanumeric. Catches filtering with isalpha() instead of isalnum(), which drops the
'0', leaves a single 'p', and wrongly returns True.
```

```text
s = "a,,,,,,a"
Expected: True
A multi-character junk run in the middle. Catches an `if`-based skip (one hop only) where a
`while` was needed, which would compare 'a' against ','.
```

```text
s = "race a car"
Expected: False
The official negative case. Catches a solution that returns True whenever the pointers cross,
regardless of what it compared on the way.
```

```text
s = "ab_ba"
Expected: True
Underscore is not alphanumeric in Python. Catches a regex-based filter written with \w, which
keeps '_' and then pairs it against a letter.
```

---

# 18. Common Interview Mistakes

- **Unbounded skip loops.** `while not s[left].isalnum(): left += 1` with no `left < right`
  guard crashes on any string with no alphanumeric characters. This is the defining bug of the
  problem, and the input that triggers it — `" "` — is an official example, so it is not
  hypothetical.
- **`isalpha()` instead of `isalnum()`.** Silently drops digits. Passes `"A man, a plan…"`,
  fails `"0P"`.
- **Lowercasing only one side of the comparison**, e.g. `s[left].lower() != s[right]`. Every
  test where the mismatched pair happens to be same-case still passes, so this survives casual
  testing and fails on `"Aa"`.
- **Building a cleaned copy and then claiming O(1) space.** The copy is the thing being
  optimised away; keeping it and saying "constant space, I'm only using two pointers" is the
  claim an interviewer is most likely to push back on.
- **Slicing to fold case or to recurse**, e.g. `s[left:right+1].lower()` or a recursive call on
  `s[1:-1]`. Each slice copies up to `n` characters, which turns O(1) space into O(n) and — in
  the recursive form — O(n) time per level, so O(n²) overall.
- **Advancing only one pointer after a successful comparison**, producing an infinite loop
  rather than a wrong answer.
- **Using `s.replace(...)` chains or `strip()`** to remove punctuation. `strip()` only removes
  from the ends, and a chain of `replace` calls both misses characters and re-copies the string
  once per call.
- **Treating "removed" characters as mismatches**, i.e. returning `False` when `s[left]` is not
  alphanumeric. Re-read the statement: they are deleted, not compared.
- **Reaching for `reversed()` on the original string** and comparing pairwise without filtering,
  which pairs junk against letters and fails on almost every real input.

---

# 19. Pattern Recognition

## Main Pattern

**Two pointers converging from both ends, over a *virtual* transformed sequence.** The
transformation (filter + case fold) is applied one element at a time at the moment of use, so
the transformed sequence is consumed without ever being stored.

## What clues should make me think of it?

- The problem defines the property on a **derived** version of the input — "after removing X",
  "ignoring Y", "treating Z as equal" — and asks only for a yes/no answer about it. If the
  derivation is **element-local** (each element's fate depends on that element alone), it can
  always be applied lazily inside a pointer walk instead of materialised.
- The condition is **pairwise and symmetric**: element `i` must relate to element `n-1-i`. That
  is what makes both ends the natural starting points.
- The access pattern over the derived sequence is a **single, predictable sweep** — no random
  access, no re-reads, no lookups by value. A structure used that way is a stream, and a
  regenerable stream does not need storage.
- The interviewer asks about, or the problem hints at, **constant extra space** while the
  obvious solution allocates a copy.

## When should I NOT use this pattern?

- When the transformation is **not element-local**. "Remove every character that appears more
  than twice", "collapse runs of repeats", or "remove characters until the string is balanced"
  all need global information, so you cannot decide a character's fate while standing on it —
  you must pre-pass, and once you have pre-passed you may as well keep the result.
- When you need the derived sequence's **length or contents** for something else (indexing into
  the middle, binary searching it, returning it). The whole trick rests on never needing `m`.
- When the comparison is **not** between mirrored positions — e.g. "is this string a rotation of
  that one" or "find the longest palindromic substring". The latter (problem 28) needs the
  centres, not the ends.
- When random access is expensive: on a linked list or a forward-only stream you cannot start a
  pointer at the right end at all, so you fall back to reversing or to a stack.

## Related pattern

**Valid Palindrome II** (problem 66) is the same converging sweep with a deletion budget bolted
on; there the interesting content is proving which deletions can matter, whereas here it is
avoiding the copy. Worth solving both: they use the same six lines of skeleton for entirely
different reasons. **Palindrome Number** (problem 35) is the same idea with the "filter" replaced
by arithmetic digit extraction and the same "don't materialise it" instinct — you reverse half
the number rather than converting to a string. **Palindrome Linked List** (problem 62) is what
happens when you remove random access: no right-end pointer exists, so you reverse the second
half in place instead. Three variations on "check a mirror condition without building the mirror".

---

# 20. Interview Follow-Ups

**"What if the input is Unicode rather than ASCII?"**
Two things change. First, case folding: `str.lower()` is not the right operation for all
scripts — `'İ'.lower()` yields two code points, and German `'ß'` uppercases to `'SS'`. The
correct tool is `str.casefold()`, and even that can change the character count, which breaks the
one-character-at-a-time comparison. Second, `str.isalnum()` returns `True` for a much larger set
than `[a-zA-Z0-9]` — superscripts, Arabic-Indic digits, CJK ideographs — so you would have to
agree with the interviewer on what "alphanumeric" means. Also worth mentioning: combining
characters mean a "character" and a "code point" are no longer the same thing, so a strictly
correct implementation would normalise (NFC) and iterate grapheme clusters.

**"Do it with O(1) space but without `isalnum()` / `lower()`."**
Write the predicate by hand on ASCII code points: `'0' <= c <= '9' or 'a' <= c <= 'z' or
'A' <= c <= 'Z'`, and fold with `ord(c) | 32` — which maps `'A'`–`'Z'` to `'a'`–`'z'` and leaves
digits alone, since `ord('0') | 32 == ord('0')`. Useful to know because it is what you would
write in C, and because it shows you know why the bit trick is safe for exactly this character
set. Do not use it in Python unless asked: it is less readable and not faster.

**"Return the cleaned string as well as the verdict."**
Then the O(1)-space argument evaporates — the output *is* O(n) — so build it in one pass and
compare it to its reverse. This is the follow-up that legitimises the brute force, and saying so
demonstrates you understand *why* the two-pointer version was better rather than just that it
was.

**"Now allow deleting at most one character to make it a palindrome."**
That is *Valid Palindrome II* (problem 66) with the filtering rules layered on. The sweep is
unchanged; at the first genuine mismatch you branch into two sub-checks, one skipping the left
survivor and one skipping the right. The fiddly part is that the branch endpoints must also
respect the skipping rules, which is why LeetCode splits the two features across two problems.

**"How would you handle a string too large to fit in memory?"**
Two pointers need random access at both ends. That is fine for a memory-mapped file or a
seekable stream — read forward from the front and backward from the back simultaneously — and
the O(1) working set is exactly what makes it viable. It is *not* solvable in one forward-only
pass with constant memory, because you cannot know what the last surviving character is until
you have read everything.

**"What if you had to run this on millions of strings?"**
Then the CPython constant factor dominates and the copying version usually wins, because its
work happens inside C. Better still, precompile a `str.translate` table or a regex and reuse it
across calls. This is the point where the "optimal" answer and the "fast" answer diverge, and
noticing that is a stronger signal than either solution alone.

---

# 21. Alternative Optimal Approach

**Clean with a regex (or a comprehension) and compare against the reverse.**

```python
import re


class Solution:
    def isPalindrome(self, s: str) -> bool:
        cleaned = re.sub(r"[^a-z0-9]", "", s.lower())
        return cleaned == cleaned[::-1]
```

- Time: **O(n)** — `lower()`, the regex substitution, the reversal, and the comparison are each
  one linear pass, so about four passes total.
- Space: **O(n)** — three intermediate strings of up to `n` characters.

This is asymptotically *worse* in space than the two-pointer version, so it is not "optimal" in
the complexity sense. It earns its place for a different reason: **in CPython it is usually the
faster of the two on large inputs**, often by several times, because every one of its four
passes runs in compiled C while the two-pointer loop pays Python's per-iteration overhead on
every character. Note the pattern `[^a-z0-9]` is applied *after* `s.lower()`, so it does not need
`A-Z`; getting that ordering backwards is the classic bug in this version.

A middle option that keeps the code short without the regex, and which is the one to write if the
interviewer dislikes regular expressions:

```python
class Solution:
    def isPalindrome(self, s: str) -> bool:
        cleaned = [c for c in s.lower() if c.isalnum()]
        return cleaned == cleaned[::-1]
```

Same O(n) time and O(n) space. It is slower than the regex version — the comprehension's filter
predicate is a Python-level call per character — but it needs no import and reads as plainly as
the problem statement.

Which to give as your primary answer: the two-pointer one, always — the question is
transparently *about* the space. But knowing this version and being able to say "this is what I
would actually ship in Python, and here is why the asymptotically better solution is the slower
one here" is the answer that separates a memorised solution from an understood one.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Two pointers inward over a virtual filtered string; skip non-alphanumerics in place
**Brute Force:** Build the cleaned lowercase string, compare it with its reverse
**Brute Time:** O(n) — three passes, `~3n` touches; *not* asymptotically slow, just wasteful
**Bottleneck:** Materialises an O(n) intermediate that is read once in a fixed order, and must
finish building it before any comparison can start, which kills the early exit
**Key Insight:** The filter is element-local, so the cleaned string can be consumed one mirror
pair at a time from the original — and you never need its length
**Optimal Algorithm:** `left`/`right` at the ends; skip while `not isalnum()` (guarded by
`left < right`), compare with `.lower()` on both sides, step both inward
**Optimal Time:** O(n) — the two pointers together take at most `n` O(1) steps; O(1) best case
**Optimal Space:** O(1) — two integers, no copy, no slice, no recursion
**Invariant:** At the loop top, the survivors before `left` and after `right` are the first and
last `k` characters of the cleaned string, and they mirror each other
**Main Edge Case:** `".,"` / `" "` — nothing survives the filter; must return `True`, not crash
**Main Coding Trap:** Put the `left < right` guard inside **both** skip loops, and use
`isalnum()` not `isalpha()`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files, no
notebooks. Searching by title, by the LeetCode slug (`valid-palindrome`), by the normalised
filename (`095_valid_palindrome`) and by the method name `isPalindrome` turned up nothing to
compare against.

If an implementation shows up here later, four checks decide whether it is the real solution or
a lookalike: (a) run `".,"` and `" "` — an unguarded skip loop raises `IndexError` and a
"nothing matched" shortcut returns `False`; (b) run `"0P"` — an `isalpha()` filter returns
`True` here instead of `False`; (c) check that `.lower()` (or an equivalent fold) is applied to
**both** operands of the comparison, since one-sided folding passes most casual tests; and
(d) check whether it allocates a cleaned copy or a slice anywhere, which is fine as an answer
but makes any O(1)-space claim in the comments wrong.
