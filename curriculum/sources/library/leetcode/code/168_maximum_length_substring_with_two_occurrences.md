# Maximum Length Substring With Two Occurrences

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/maximum-length-substring-with-two-occurrences
**Topics:** Hash Table, String, Sliding Window, Counting
**Main Pattern:** Variable-size sliding window with a character-frequency map
**CSV Position:** 168
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given a lowercase string `s`, find the length of the longest **substring** in which **no
character appears more than twice**. Return the length, not the substring itself.

The wording to pin down:

- **"Substring"** means contiguous. `"bcbbbcba"` contains `"bcbb"` as a substring but not
  `"bcba"` (that is a subsequence). If it were subsequences, the answer would be a counting
  problem, not a window problem — `min(2, count(c))` summed over all characters.
- **"At most two occurrences of each character"** is an upper bound, not a requirement.
  A character appearing zero or one time is perfectly fine, so `"abc"` is valid.
- Constraints: `2 <= len(s) <= 100`, `s` is lowercase English letters only.

Because `n >= 2` and any two adjacent characters form a valid substring (two identical
characters are still "at most two"), the answer is always **at least 2**. There is no
"no valid answer" case to handle.

What makes it slightly interesting: the validity condition is a property of the *whole*
window, but only one character's count changes when you extend the window by one. Noticing
that is what turns a re-check of all 26 counters into an O(1) check.

---

# 2. What Should I Say First in an Interview?

1. Restate it, saying "contiguous" explicitly so the interviewer knows you did not read
   "subsequence".
2. Note the answer is never zero, given `n >= 2`.
3. Give a two-line example.
4. Name the brute force, then say what you want to exploit.

Something you could actually say:

> "So I need the longest contiguous stretch where every letter shows up at most twice.
> `'aaaa'` gives 2 — the moment I take a third `a` I'm over the limit, and there's nothing
> else in the string to make up the length.
>
> Let me check the other example by hand, because it's the one that could bite me.
> `'bcbbbcba'` — indices 0 to 7, and there's a run of three `b`s at 2, 3, 4, so any answer has
> to avoid containing all three. If I start at index 4 I get `b c b a`: two `b`s, one `c`, one
> `a`, length 4. Can I do 5? Any window of length 5 either reaches back into that run of `b`s
> or picks up the `b` at index 6 as a third one. So 4, which matches.
>
> The brute force is to try every start, walk right, and stop when some letter hits three —
> that's O(n²). The thing I want to exploit is that once a window is bad, extending it to the
> right keeps it bad, so I never need to restart from scratch. That should give me one pass
> with two pointers."

Counting a non-obvious example out loud, rather than asserting the given answer, is worth
imitating — it is where you demonstrate that you understood the condition rather than pattern-
matched the title.

---

# 3. Clarifying Questions

Only a handful are genuinely open here — the statement is short and specific:

- **"At most two" — so one occurrence or zero is fine?** Yes. Worth a five-second confirmation
  because "with two occurrences" in the *title* could be misread as "exactly two".
- **Do you want the length, or the substring itself?** The statement says length; asking
  signals you know the substring version is a one-line change (track the window's start).
- **Is 2 a fixed rule or a parameter?** If the interviewer says "let's call it `k`", the
  problem instantly generalises and the code barely changes — worth surfacing early because
  it is the obvious follow-up.

Do **not** ask about uppercase, digits, or Unicode — the statement says lowercase English
letters. Do not ask whether the string can be empty — the constraint says `n >= 2`.

**Which constraints decide the algorithm.** Honestly: none of them force the good solution.
`n <= 100` means even a fully naive O(n³) check of every substring is `10^6` operations and
passes instantly. So the sliding window is not required by the constraints — it is required by
the *interview*. Say that out loud; recognising when a problem's limits are generous is itself
a skill. The alphabet constraint does matter for one claim: with only 26 possible characters,
the frequency map holds at most 26 entries, so its space is **O(1)**, not O(n).

---

# 4. What Should I Notice?

### "substring" + "maximum length"

Contiguous plus an extremum over all contiguous ranges is the signature of a **window**
problem. The only question is which kind: fixed-size (when the width is given) or variable-size
(when the width is what you are maximising). Here the width is the answer, so it is a
variable-size window with two pointers.

### The condition is downward-closed

This is the property that actually licenses two pointers, and it is worth stating explicitly:

> If `s[i..j]` is valid, then every substring of it is valid; equivalently, if `s[i..j]` is
> **invalid**, then `s[i..j']` is invalid for every `j' > j`.

Why: counts within a window can only grow when you extend it rightward, so a character already
at three occurrences stays at three or more. That means for each left endpoint `i` there is a
single furthest legal right endpoint `R(i)`, and everything past it is hopeless — so scanning
rightward and stopping is correct, and (crucially) `R(i)` is **non-decreasing** in `i`.

### Only one counter changes per step

When the window grows by one character `ch`, `ch` is the only character whose count went up.
So the *only* way the window can have become invalid is `count[ch] > 2`. You never need to
re-inspect the other 25 counters. That turns an O(26) validity check into O(1) and is the
detail that separates a clean solution from a sloppy one.

### "two occurrences" is just `k = 2`

This is the same shape as *Longest Substring Without Repeating Characters* (problem 3), which
is the `k = 1` case, and the same shape as *Fruit Into Baskets* (problem 29), which caps the
number of *distinct* values rather than the count of each. Recognising the family means you
already know the template and can spend your time on the specifics instead.

---

# 5. Brute-Force Approach

## Intuition

Try every starting index. From each start, extend rightward one character at a time, keeping a
running frequency map. The moment some character reaches three, stop — by the downward-closed
property, no longer window from this start can help. Track the best length seen.

## Algorithm

1. Set `best = 0`.
2. For each `start` in `0 .. n-1`:
   1. Reset an empty `counts` map.
   2. For each `end` from `start` to `n-1`:
      1. Increment `counts[s[end]]`.
      2. If that count now exceeds 2, `break`.
      3. Otherwise update `best` with `end - start + 1`.
3. Return `best`.

## Python Code

```python
class Solution:
    def maximumLengthSubstring(self, s: str) -> int:
        n = len(s)
        best = 0

        for start in range(n):
            counts = {}
            for end in range(start, n):
                ch = s[end]
                counts[ch] = counts.get(ch, 0) + 1
                if counts[ch] > 2:
                    break  # extending further can only keep this character over the limit
                best = max(best, end - start + 1)

        return best
```

## Time Complexity

The outer loop runs `n` times. The inner loop runs until a third occurrence appears, which in
the worst case never happens — take `s = "abcdefghij..."` with all distinct characters, and the
inner loop runs `n - start` times for every `start`. Summing gives
`n + (n-1) + ... + 1 = n(n+1)/2`, so **O(n²)**. Each inner step is one dictionary read, one
write, and one comparison — all O(1). Allocating a fresh `counts` per start adds O(n) total
allocations, which does not change the bound.

For `n = 100` that is about 5,000 steps. It passes comfortably.

## Space Complexity

**O(1)**. `counts` never holds more than 26 keys, since `s` is lowercase English only.

## Why This Approach Is Too Slow / Not Ideal

At these constraints it is not too slow — it is simply the wrong answer to give, and the reason
is specific: **every time `start` advances by one, we throw away the entire frequency map and
rebuild it from scratch**, even though the new window `[start+1, ...]` overlaps the old one in
all but one character. The counts for `s[start+1..end]` were already computed one iteration
ago; we discard them and recount.

Concretely on `"abcdefghij"`: the pass from `start = 0` counts all ten characters. The pass
from `start = 1` counts nine of those same ten again. The pass from `start = 2` counts eight
of them. We perform `n(n+1)/2` counter updates to learn what `n` updates could have told us.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two things, and the second one is the useful observation:

1. **The frequency map is rebuilt `n` times.** Adjacent starts share almost all of their
   characters, yet nothing is carried across.
2. **The right endpoint is walked backwards.** After `start = 0` stops at some index `R(0)`,
   `start = 1` begins scanning again from index 1 — re-walking everything from `1` to `R(0)`
   that we already know is fine.

Point 2 is the one to attack, because there is a fact that makes it obviously wasteful:

> **`R(i)`, the furthest valid right endpoint for left endpoint `i`, is non-decreasing in `i`.**

Proof: `s[i+1..j]` is a substring of `s[i..j]`, so every character's count in it is no larger.
If `s[i..R(i)]` is valid, so is `s[i+1..R(i)]`, hence `R(i+1) >= R(i)`. ∎

So the right endpoint never needs to move backwards. Both pointers are monotone.

## What information do I wish I had?

> "When I move the left edge forward by one, I wish I could update the frequency map in O(1)
> instead of rebuilding it — and I wish I could resume the right edge where it stopped instead
> of rewinding it."

Both wishes are granted by the same change: stop treating each window as a fresh computation
and start treating the window as a **mutable object** that gets edited at its two ends.

## What data structure or technique provides that?

A **frequency map plus two monotone indices** — the sliding window. The map is maintained
incrementally: `+1` when a character enters at the right, `-1` when one leaves at the left. The
left index only ever increases, and the right index is the loop variable, so it only ever
increases too.

The remaining design question is *when* to move the left edge, and the "only one counter
changes" observation from section 4 answers it: after adding `ch` at the right, the window is
invalid **iff** `count[ch] > 2`. So the shrink condition is a single lookup.

It has to be a `while`, not an `if`. The shrink must continue until an occurrence of **`ch`
specifically** falls out of the window, and the characters sitting at the left edge are
generally *not* `ch`. On the official example `"bcbbbcba"`, the third `b` arrives at index 4
while `left` is at 1 and `s[1] = 'c'`: dropping that `c` does nothing for `count['b']`, so a
second step is needed to drop `s[2] = 'b'`. Writing `if` there stops one step early, leaves
`count['b'] == 3`, records a window that is not valid, and returns 5 instead of 4.

## What complexity does that remove?

The outer loop over starts disappears entirely. Instead of `n` scans of length up to `n`, there
is one scan in which `right` advances `n` times and `left` advances **at most `n` times in
total across the whole run** — because `left` never decreases and is bounded by `n`. That is
the amortised argument that gets us from **O(n²) to O(n)**.

Space stays **O(1)** (≤ 26 counters). Unusually for this kind of optimisation, we pay nothing
for the speedup — the brute force was already O(1) space.

---

# 7. Optimal Approach

## Core Idea

Sweep `right` from left to right. Add `s[right]` to the frequency map. If that made
`count[s[right]]` exceed 2, advance `left`, decrementing counts as characters leave, until it
does not. Then record `right - left + 1` as a candidate answer.

## Why This Works

Every valid substring ends at some index `right`. For a fixed `right`, the **longest** valid
substring ending there starts at `L(right)`, the smallest legal left endpoint. If the algorithm
holds `left == L(right)` at the moment it records the length, then the maximum over all `right`
is the true answer — because the optimal substring ends somewhere, and at that step it is
exactly what gets measured.

So correctness reduces to one claim: `left` is always minimal. That is the invariant.

## Invariant

**After the shrink loop finishes on iteration `right`:**

1. `counts` holds exactly the character frequencies of `s[left..right]`;
2. every count in `counts` is at most 2 — the window is valid;
3. `left` is the **smallest** index for which (2) holds, i.e. `left == L(right)`.

(1) holds because every entry into the window is a `+1` and every exit is a `-1`, with no other
writes.

(2) holds because the loop exits only when `counts[ch] <= 2` for the just-added `ch`, and every
other character's count is unchanged from the previous iteration (where it was `<= 2` by
induction) or was decremented during the shrink.

(3) is the interesting one. `left` only moves while the window is invalid, so it stops at the
first position that makes it valid. If `left` had been left one smaller, `counts[ch]` would
still be 3 and the window would be invalid. And validity is monotone in `left` — increasing
`left` only decreases counts — so the set of legal left endpoints for a given `right` is a
contiguous suffix `[L(right), right]`, and stopping at its lower boundary is exactly right.
Combined with `L` being non-decreasing (section 6), never rewinding `left` is safe.

---

# 8. Step-by-Step Optimal Algorithm

1. Create an empty counter `counts`, set `best = 0` and `left = 0`.
2. For each `right` from `0` to `n-1`, with `ch = s[right]`:
   1. Increment `counts[ch]`.
   2. While `counts[ch] > 2`:
      - Decrement `counts[s[left]]`.
      - Increment `left`.
   3. Update `best = max(best, right - left + 1)`.
3. Return `best`.

Two ordering details that are not optional: the increment in 2.1 must happen **before** the
shrink in 2.2 (otherwise you are testing a stale count), and the measurement in 2.3 must happen
**after** the shrink (otherwise you measure an invalid window).

---

# 9. Optimal Python Solution

```python
from collections import Counter


class Solution:
    def maximumLengthSubstring(self, s: str) -> int:
        counts = Counter()
        best = 0
        left = 0

        for right, ch in enumerate(s):
            counts[ch] += 1
            # Only `ch` can be over the limit, so shrink until this one is legal again.
            while counts[ch] > 2:
                counts[s[left]] -= 1
                left += 1
            best = max(best, right - left + 1)

        return best
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).**

The `for` loop body runs exactly `n` times, and everything in it except the `while` is O(1):
one dictionary increment, one comparison, one subtraction, one `max`.

The `while` needs an **amortised** argument rather than a per-iteration one. In a single
iteration it can run many times — up to `n` in the worst case. But `left` starts at 0, only
ever increases, and can never exceed `right < n`. So across the entire run the `while` body
executes at most `n` times in total, no matter how it is distributed across iterations. Total
work is therefore at most `n` right-steps plus `n` left-steps: **O(n)**, with each character
of `s` entering the window exactly once and leaving at most once.

Saying "each character is added once and removed at most once, so 2n operations" is the
compact way to state this in an interview.

## Space Complexity

**O(1).** `counts` is keyed by characters of `s`, which are lowercase English letters, so it
holds at most 26 entries regardless of `n`. `best` and `left` are scalars. If the alphabet were
unbounded (arbitrary Unicode), this would become **O(min(n, |Σ|))**.

---

# 11. Why Is This Optimal?

**Ω(n) is forced**: any correct algorithm must read every character. If it skipped `s[k]`, an
adversary could change `s[k]` from a fresh letter to a third copy of a letter already in the
best window, shrinking the answer without the algorithm noticing. So reading all `n` characters
is necessary, and the algorithm is O(n) — optimal in time up to constant factors.

Space is optimal too, in a weaker sense: O(1) auxiliary is the floor for anything that is not
zero, and 26 counters is the minimum state needed to know whether the current window is legal.
You genuinely cannot do better than "constant".

The only thing left to trade is the constant factor: `Counter` has more overhead than a
26-element list indexed by `ord(ch) - ord('a')`. That is a real speedup in tight loops and a
non-issue at `n <= 100`.

---

# 12. Correctness Reasoning

**Every window measured is valid.** `best` is only updated after the `while` loop, at which
point `counts[ch] <= 2` for the character just added, and all other characters were `<= 2`
before this iteration and were not incremented. So the measured window satisfies the condition.

**No valid window is missed.** Let the optimal answer be `s[a..b]`. Consider iteration
`right = b`. By invariant (3) of section 7, `left = L(b)`, the smallest valid start for a window
ending at `b`. Since `s[a..b]` is valid, `a >= L(b)`, so `b - left + 1 >= b - a + 1`. The
algorithm therefore records a length at least as large as the optimum at that step — and since
every recorded length corresponds to a genuinely valid window, it cannot exceed the optimum
either. So `best` ends exactly equal to the answer.

**The shrink loop terminates.** Each pass increments `left`. When `left` reaches `right`, the
window is the single character `ch` and `counts[ch] == 1 <= 2`, so the condition fails. `left`
therefore never passes `right`, and the window is never empty or inverted — meaning
`right - left + 1 >= 1` always.

**`counts` never goes negative.** A character is only decremented when it is at `s[left]` and
`left <= right`, so it is currently inside the window and was incremented when it entered.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, two identical characters | `"aa"` | Treating "two occurrences" as a violation, returning 1 | `counts['a'] == 2` is not `> 2`, so the window is never shrunk → 2 |
| Minimum input, two distinct characters | `"ab"` | Off-by-one in `right - left + 1` (returning 1) | Window `[0, 1]` is valid, length computed as `1 - 0 + 1 = 2` |
| One character repeated many times | `"aaaa"` (or `"a" * 100`) | Measuring `best` before the shrink → returns 3; forgetting to shrink at all → returns `n` | Each new `a` pushes the count to 3, one shrink step brings it back to 2, and `best` is only read afterwards → 2 |
| All characters distinct | `"abcdefg"` | Shrinking when nothing is wrong; checking all 26 counters and mis-reading one | No count ever reaches 3, `left` stays at 0 → 7 |
| Violating character sits far from the left edge | `"abcaadea"` | Assuming one shrink step is enough, or shrinking by resetting `left = right` | The `while` walks `left` forward one at a time until the third `a` leaves → 6 (`"bcaade"`) |
| Best window is at the very end | `"aaabca"` | Recording `best` before the shrink, or breaking out of the loop early | `best` is updated on every iteration after shrinking, so the final window is measured → 4 (`"abca"`) |
| Repeated shrink-then-regrow | `"aabbccaabbcc"` | `left` rewound or reset per iteration, breaking the amortised bound and the answer | `left` is monotone; the window shrinks then regrows to width 6 repeatedly → 6 |
| Alternating characters | `"abababab"` | Believing the window can keep growing since no character is adjacent to itself | The third `a` at index 4 forces a shrink → 4 (`"abab"`) |

---

# 14. Dry Run the Optimal Solution

`s = "bcbbbcba"` (indices 0–7). Columns show the state *after* the shrink loop for each `right`.

| right | ch | counts after `+1` | shrink steps | left | window | length | best |
| ----: | -- | ----------------- | ------------ | ---: | ------ | -----: | ---: |
| 0 | `b` | `b:1` | — | 0 | `b` | 1 | 1 |
| 1 | `c` | `b:1 c:1` | — | 0 | `bc` | 2 | 2 |
| 2 | `b` | `b:2 c:1` | — | 0 | `bcb` | 3 | 3 |
| 3 | `b` | `b:3 c:1` | drop `s[0]='b'` → `b:2` | 1 | `cbb` | 3 | 3 |
| 4 | `b` | `b:3 c:1` | drop `s[1]='c'` → `c:0`; drop `s[2]='b'` → `b:2` | 3 | `bb` | 2 | 3 |
| 5 | `c` | `b:2 c:1` | — | 3 | `bbc` | 3 | 3 |
| 6 | `b` | `b:3 c:1` | drop `s[3]='b'` → `b:2` | 4 | `bcb` | 3 | 3 |
| 7 | `a` | `b:2 c:1 a:1` | — | 4 | `bcba` | 4 | **4** |

Final answer: **4**, matching the official output.

Two things this trace is worth reading for:

- **Row 4 is where the `while` earns its keep.** Adding the third `b` at index 4 requires two
  shrink steps, because the character sitting at `left` is a `c`, not a `b` — dropping it does
  nothing for `counts['b']`. An `if` would have stopped after one step and left the window
  `s[2..4] = "bbb"` recorded as valid, length 3, and the run would end with `best = 5` instead
  of 4.
- **The answer only appears on the very last character.** Until `right = 7` the best is 3. Any
  implementation that stops early on a violation, or that only updates `best` when the window
  grows, misses `"bcba"` entirely.

---

# 15. How I Would Explain This While Coding

> "I'll keep a window `[left, right]` and a frequency map of what's inside it. `right` is just
> my loop variable, so it always moves forward. Each step I add the new character to the map.
>
> Now, the only character whose count went up is the one I just added — so the only possible
> violation is that one being over 2. I check exactly that, not all 26 counters. If it is over,
> I walk `left` forward, decrementing counts as characters leave, until it isn't.
>
> This has to be a `while`, not an `if`, and the reason is that the character I need to evict
> usually isn't the one sitting at the left edge. On `'bcbbbcba'` the third `b` shows up at
> index 4 while `left` is pointing at a `c` — dropping that `c` doesn't reduce the `b` count at
> all, so I need another step. One shrink per iteration isn't enough in general.
>
> Then I record the length, and the ordering matters: I record *after* shrinking, so I only
> ever measure a valid window.
>
> Cost-wise, `right` moves `n` times and `left` moves at most `n` times over the whole run
> because it never goes backwards — so each character enters once and leaves at most once, and
> it's O(n) with O(1) space, since the map holds at most 26 letters."

---

# 16. How I Should Code It in an Interview

1. Declare `counts`, `left = 0`, `best = 0` and say what the window means before writing the
   loop.
2. Use `for right, ch in enumerate(s)` — you need both the index (for the length) and the
   character (for the map), and `enumerate` gives both without a second index into `s`.
3. Increment `counts[ch]` **first**.
4. Write the shrink as `while counts[ch] > 2:` — check the *just-added* character only.
5. Inside the shrink, decrement `counts[s[left]]` **before** `left += 1`. Reversing those two
   lines decrements the wrong character.
6. Update `best` **after** the shrink loop, outside it.

Order-of-operations traps specific to this problem:

> **Shrink *after* adding, measure *after* shrinking.** Both halves matter. If you measure
> before shrinking, `"aaaa"` returns 3 instead of 2, because you record the window at the moment
> it holds three `a`s.

> **`while`, not `if`.** With `if`, one shrink step happens per iteration, which is not always
> enough. It survives `"aaaa"` (where one step *is* enough) and returns 5 on `"bcbbbcba"` —
> which is why testing only `"aaaa"` is not testing this at all.

> **Only check the character you just added.** Writing
> `while any(v > 2 for v in counts.values())` is correct but silently makes each iteration
> O(26), and, more importantly, shows you have not noticed why the single check suffices.

> **Do not reset `left`.** A tempting "fix" for a failing test is `left = right` or
> `left = last_seen[ch] + 1` without a `max`. Both can move `left` backwards on some input,
> which corrupts the counts (you would be re-adding characters that were already removed) and
> destroys the O(n) bound.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "bcbbbcba"
Expected: 4
Official example 1. Requires a shrink that walks left past more than one position
(at right = 4), so it catches "if" instead of "while" — that bug returns 5 here.
It also only reaches its answer on the final character, catching an early break.
```

```text
s = "aaaa"
Expected: 2
Official example 2. Catches "measure before shrinking" (returns 3) and catches forgetting
the shrink entirely (returns 4).
```

```text
s = "abcdefg"
Expected: 7
No character ever repeats. Catches an over-eager shrink condition such as >= 2 instead
of > 2, which would return 2 here.
```

```text
s = "aabbccaabbcc"
Expected: 6
The window shrinks and regrows several times. Catches any code that rewinds `left`, and
catches a stale `counts` map after a shrink.
```

```text
s = "aaabca"
Expected: 4
The best window ("abca") ends at the last character. Catches recording `best` only on
successful growth, or breaking out of the loop when a violation occurs.
```

```text
s = "aa"
Expected: 2
Minimum input with the count exactly at the limit. Catches an off-by-one in
right - left + 1 and catches treating "two occurrences" as already illegal.
```

---

# 18. Common Interview Mistakes

- **Using `if` instead of `while` for the shrink.** Passes `"aaaa"` — which is exactly why it
  is dangerous, since that is the example most people test with — and fails as soon as the
  offending character is not sitting at the left edge. It returns 5 on the other official
  example, `"bcbbbcba"`.
- **Updating `best` before shrinking**, which measures a window that is currently illegal.
- **Using `>= 2` as the violation test.** The limit is "at most two", so three is illegal and
  two is fine. This inverts the whole problem and returns 2 on `"abcdefg"`.
- **Re-scanning all counters** with `any(v > 2 for v in counts.values())` every iteration. Not
  wrong, but it discards the observation the problem is testing and costs a factor of 26.
- **Decrementing `counts[s[left]]` after incrementing `left`**, so the wrong character is
  removed from the map. The counts drift and the bug surfaces far from its cause.
- **Rebuilding the counter inside the loop** (`Counter(s[left:right+1])`), which is
  "sliding window" in shape but O(n²) in cost — and then claiming O(n).
- **Reading "substring" as "subsequence"**, which turns this into
  `sum(min(2, c) for c in Counter(s).values())` — a completely different (and much easier)
  problem. Say "contiguous" out loud to prove you did not make this mistake.
- **Over-engineering it.** This is an EASY problem with `n <= 100`. Reaching for a segment tree,
  a prefix-sum-per-letter table, or binary search on the answer length is a signal you are not
  calibrating effort to difficulty.

---

# 19. Pattern Recognition

## Main Pattern

**Variable-size sliding window with a frequency map**, shrinking on a per-character count cap.

## What clues should make me think of it?

- The word **"substring"** (contiguous) combined with **"maximum length"** — you are optimising
  over ranges, and the range boundaries are the unknowns.
- The validity condition is **downward-closed**: dropping characters from either end can never
  turn a valid window invalid. This is what makes monotone pointers legal, and it is worth
  checking explicitly, because when it fails (e.g. "the window must contain at least one
  vowel") the two-pointer template breaks.
- Extending the window changes **O(1) state**, so validity can be re-tested in O(1).
- The cap is on **counts of things**, so the state is a frequency map rather than a single sum.

## When should I NOT use this pattern?

- **When the condition is not monotone in the window's size.** "Longest substring where every
  character appears *at least* `k` times" (problem 153) looks identical but is not
  downward-closed — shrinking can *break* an at-least condition — so it needs divide-and-conquer
  or a window run once per distinct-count target.
- **When negative contributions exist.** For "longest subarray with sum ≤ S" over an array with
  negative numbers, extending can *decrease* the sum, so the right endpoint is not monotone;
  prefix sums plus a sorted structure are needed instead.
- **When the answer is a subsequence**, not a substring. Then there is no window at all.

## Related pattern

*Longest Substring Without Repeating Characters* (problem 3) is the `k = 1` version of exactly
this code — change `> 2` to `> 1` and it solves that problem. *Fruit Into Baskets* (problem 29)
uses the same skeleton but caps the number of **distinct** characters instead of each
character's count, so the shrink condition becomes `len(counts) > 2` and the map needs entries
deleted when they hit zero. Knowing which quantity the cap applies to — per-character count vs
distinct count — is the whole difference between the two.

---

# 20. Interview Follow-Ups

**"Generalise it to at most `k` occurrences of each character."**
Change the literal `2` to `k`. Nothing else moves — same invariant, same complexity. This is
the follow-up most likely to be asked, and answering it in one word demonstrates you wrote the
general solution rather than a special case.

**"Return the substring itself, not just its length."**
Track `best_left` alongside `best`: when `right - left + 1 > best`, store both. Return
`s[best_left:best_left + best]`. Note the comparison must be strictly `>` if you want the
earliest such substring, `>=` for the latest.

**"What if the alphabet is arbitrary Unicode?"**
The code is unchanged — `Counter` is keyed by whatever the characters are. Only the space bound
changes, from O(1) to O(min(n, |Σ|)), because the map can now hold up to `n` distinct keys.

**"What if `s` arrives as a stream and you must report the answer so far after each character?"**
Also unchanged: the algorithm is already online. It only ever looks at `s[right]` and at
positions between `left` and `right` that it has already seen, so you can emit `best` after
every step with no extra work.

**"What if you also cap the number of distinct characters at `d`?"**
Two conditions, one window. Shrink while `counts[ch] > 2` **or** `len(counts) > d`, and delete
keys from the map when they reach zero so `len(counts)` stays accurate. Still O(n), because
`left` is still monotone — the intersection of two downward-closed conditions is
downward-closed.

---

# 21. Alternative Optimal Approach

**Jump `left` directly instead of walking it.**

Instead of decrementing counters one at a time, remember where each character's last two
occurrences were. When a character appears for the third time inside the window, you know
immediately how far `left` must jump: past the oldest of those three occurrences.

```python
class Solution:
    def maximumLengthSubstring(self, s: str) -> int:
        newest = {}  # char -> index of its most recent occurrence
        second = {}  # char -> index of its second most recent occurrence
        best = 0
        left = 0

        for right, ch in enumerate(s):
            if ch in second:
                # `ch` now has three occurrences; the oldest of them must fall out
                left = max(left, second[ch] + 1)
            if ch in newest:
                second[ch] = newest[ch]
            newest[ch] = right
            best = max(best, right - left + 1)

        return best
```

- Time: **O(n)** with no amortisation needed — the loop body is genuinely O(1), no inner loop
  at all.
- Space: **O(1)** (two maps of at most 26 entries each).

The `max(left, ...)` is load-bearing: `second[ch] + 1` can be *behind* the current `left` if
`ch`'s older occurrences were already evicted for a different reason, and letting `left` move
backwards would corrupt the window.

This is the same trick that turns the `while`-based solution to *Longest Substring Without
Repeating Characters* into the "jump to `last_seen[ch] + 1`" one-liner, generalised from
remembering one previous index per character to remembering two. It is worth knowing because
it makes the constant factor better and because the generalisation to `k` occurrences is
"remember the last `k` indices" — a deque of `maxlen=k` per character.

For this problem, though, the counter version is the better interview answer: it is shorter, it
generalises to `k` by changing one literal, and the two-index bookkeeping above is exactly the
kind of thing that gets an index wrong under pressure.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Variable-size sliding window + frequency map
**Brute Force:** Try every start, extend right until some character hits 3
**Brute Time:** O(n²) — `n(n+1)/2` counter updates
**Bottleneck:** Rebuilding the frequency map and rewinding the right pointer for every new start
**Key Insight:** Validity is downward-closed, so the furthest valid right endpoint is
non-decreasing in the left endpoint — neither pointer ever moves backwards; and only the
just-added character can be the one that broke the window
**Optimal Algorithm:** Add `s[right]`; `while counts[s[right]] > 2` drop `s[left]` and advance
`left`; then record `right - left + 1`
**Optimal Time:** O(n) — each character enters once and leaves at most once
**Optimal Space:** O(1) — at most 26 counters
**Invariant:** After the shrink, `counts` describes `s[left..right]` exactly, every count is
`<= 2`, and `left` is the smallest index making that true
**Main Edge Case:** `"aaaa"` → 2 (measure *after* shrinking, not before)
**Main Coding Trap:** `while` not `if`, and update `best` after the shrink loop, not inside it

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` or
other implementation files, no notebooks. Searching by title, by LeetCode slug
(`maximum-length-substring-with-two-occurrences`), by number (3090) and by normalised filename
found nothing.

If code turns up later, the three checks that matter are: (a) is the shrink a `while` rather
than an `if`; (b) is `best` updated **after** the shrink loop rather than inside or before it;
and (c) does the loop body avoid rebuilding the counter from a slice (`Counter(s[left:right+1])`),
which would quietly make an "O(n)" solution O(n²).
