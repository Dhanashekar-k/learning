# Longest Substring Without Repeating Characters

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/longest-substring-without-repeating-characters
**Topics:** Hash Table, String, Sliding Window
**Main Pattern:** Variable-size sliding window with a hash map of last-seen indices
**CSV Position:** 3
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given a string `s`, find the length of the longest stretch of *consecutive* characters in which
no character appears twice.

Details that matter:

- **"Substring", not "subsequence".** The characters must be contiguous. LeetCode spells this
  out in Example 3: for `"pwwkew"` the answer is `"wke"` (length 3); `"pwke"` is a subsequence,
  and it does not count.
- **Return the length, not the substring.** Nothing has to be reconstructed, which simplifies
  the bookkeeping considerably.
- **The alphabet is not just lowercase letters.** "English letters, digits, symbols and spaces"
  — so `'A'` and `'a'` are different characters, and `' '` is a perfectly ordinary character
  that can be the whole answer for `s = " "`.
- **The empty string is legal** (`0 <= s.length`), and its answer is `0`.
- Constraints: `0 <= s.length <= 10^5`.

What makes it interesting: the property "this window has no repeats" is not something you can
test cheaply from scratch at every position, but it *is* something you can maintain
incrementally — and recognising that difference is the whole problem.

---

# 2. What Should I Say First in an Interview?

Restate it with the word "contiguous" in it, so the interviewer hears that you have not confused
substring with subsequence. Confirm the alphabet and whether the empty string is possible. Walk
one example that contains a repeat *in the middle* rather than at the end, because that is the
case that separates good solutions from lucky ones. Then name the brute force and its cost.

Something you could actually say:

> "I need the longest run of consecutive characters with no duplicates inside it, and I return
> just the length. So for `"pwwkew"`: `"pw"` works, then the second `w` kills it, and the best
> I can do is `"wke"` — three. Note `"pwke"` would be longer but it's a subsequence, not a
> substring, so it doesn't count. Quick check on the alphabet — letters, digits, symbols and
> spaces, so it's case-sensitive and I shouldn't assume 26 lowercase letters. The obvious
> solution is: for every starting index, walk right until I hit a repeat, and remember the
> longest. That's O(n²). Let me write that, then look at what it re-does."

---

# 3. Clarifying Questions

- Do I return the length, or the substring itself? (And if several tie for longest, does it
  matter which one I pick? Irrelevant for a length, decisive for the substring follow-up.)
- Is it case-sensitive — does `"Aa"` count as two distinct characters?
- Is the alphabet ASCII, or arbitrary Unicode? (This changes only the space bound and whether a
  fixed-size array is safe in place of a hash map.)
- Can the input be empty, and is `0` the expected answer if so?

Do **not** ask whether the characters have to be contiguous — Example 3 answers that
explicitly, and asking signals you skimmed the statement.

**Which constraints decide the algorithm:** `n` up to `10^5` makes O(n²) about `5 × 10^9`
character comparisons, which is minutes in Python — so the target is O(n) or O(n log n), and
since we must read every character anyway, O(n) is the thing to aim for. The bounded alphabet
("letters, digits, symbols and spaces" is a few hundred code points at most) means the auxiliary
structure holds `min(n, σ)` entries, which is effectively constant — so this is one of the rare
problems where the hash map costs nothing in space terms.

---

# 4. What Should I Notice?

### "substring" — contiguous, so the answer is described by two indices

Any candidate answer is a range `[left, right]`. That narrows the technique family to things
that manage two indices: two pointers, sliding windows, a prefix/suffix scan. It also means
there are `O(n²)` candidates, so the brute force is naturally quadratic.

### "without repeating characters" is a *downward-closed* property — the key clue

If `s[left..right]` has no repeats then **every** sub-range of it has no repeats; equivalently,
if a range does contain a repeat, so does every range containing it. That single structural fact
licenses the sliding window, and it is the difference between "I recognised the pattern" and "I
understood the pattern":

Fix the right end and let `L(right)` be the smallest left such that `s[left..right]` is
duplicate-free. Downward-closure gives **`L(right + 1) >= L(right)`**: if `s[left..right+1]` is
clean then `s[left..right]` is clean too, so every left legal for `right + 1` was already legal
for `right`, and the minimum can only have moved right. The left endpoint **never needs to move
backwards**, so two forward-sweeping pointers suffice and total pointer movement is `≤ 2n`.

Contrast: "longest substring whose sum is exactly `T`" with negatives allowed is *not*
downward-closed, which is exactly why the sliding window fails there and you need prefix sums
plus a hash map instead.

### "longest" plus a downward-closed predicate

Maximising window length under a shrink-stable predicate is the textbook variable-size sliding
window: push the right edge out one step, repair the left edge whenever the predicate breaks,
record the width after every repair.

### A small fixed alphabet, and `n` up to `10^5`

Whatever structure answers "is this character in the window, and where?" holds at most `σ`
entries, so a hash map — or a fixed-size array indexed by code point — costs essentially nothing
in space. And `10^5` rules out the quadratic scan; combined with "we must read every character",
it points squarely at a single linear pass.

---

# 5. Brute-Force Approach

## Intuition

Every answer is a range. Try every starting index and from each one walk right while the
characters stay new; the moment one repeats, that start can go no further, so record the width
and move on. Correct by construction: we consider the maximal clean window beginning at each
index, and the true answer begins at *some* index. Using a `set` for "seen since `start`"
already saves us from the truly naive O(n³) version that re-tests each candidate substring for
distinctness from scratch.

## Algorithm

1. `best = 0`.
2. For each `start` in `0 .. n - 1`: create an empty `seen` set, set `end = start`, and while
   `end < n` and `s[end]` is not in `seen`, add `s[end]` to `seen` and advance `end`. The clean
   window is `s[start..end-1]`, of width `end - start`; update `best`.
3. Return `best`.

## Python Code

```python
class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        n = len(s)
        best = 0

        for start in range(n):
            seen = set()
            end = start
            # Walk forward while the character is new to this window.
            while end < n and s[end] not in seen:
                seen.add(s[end])
                end += 1
            best = max(best, end - start)

        return best
```

## Time Complexity

The outer loop runs `n` times. For a given `start` the inner loop runs once per character of the
maximal clean window beginning there, so its cost is that window's width, and the total work is
the sum of those widths. The worst case is a string of **all distinct** characters: the window
from `start` then runs to the end of the string, giving `n + (n-1) + ... + 1 = n(n+1)/2` inner
steps. So **O(n²)**, and it is tight, not pessimistic. (Best case — one repeated character — is
O(n), since every inner loop stops after one step. We cannot rely on it.)

## Space Complexity

**O(min(n, σ))** where `σ` is the alphabet size. `seen` is rebuilt for each start and never
exceeds the number of distinct characters, capped both by `n` and by the alphabet — a few
hundred entries at most with the stated charset.

## Why This Approach Is Too Slow / Not Ideal

At `n = 10^5` and an all-distinct string, `n²/2 = 5 × 10^9` inner steps — minutes in Python
against a one-second limit.

The wasted work is very specific. Suppose the scan from `start` dies at index `end` because
`s[end]` already appeared. At that instant we know something valuable: **`s[start+1 .. end-1]`
is duplicate-free**, because it is a sub-range of the clean window we just built. The very next
iteration throws that away, allocates a fresh empty `seen`, and re-reads
`s[start+1], s[start+2], …` one at a time to rediscover the identical fact. Every scan
re-verifies a prefix of the previous scan's work, and the overlap is almost the entire window.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two things, and they compound.

**Re-verification.** As shown above, scan number `start + 1` re-derives duplicate-freeness for
`s[start+1..end-1]`, which scan number `start` already established. On an all-distinct string
every scan re-verifies all but one character of the previous scan.

**Blind retrying of the left endpoint.** When the window `s[start..end]` breaks because
`s[end]` duplicates something, the brute force's response is "try `start + 1`". But if the
earlier copy of `s[end]` sits at index `p`, then *every* start from `start` through `p` produces
a window that still contains both copies and will die at exactly the same index `end`. The
brute force discovers that one failed start at a time, at O(window) cost each.

## What information do I wish I had?

Two wishes:

> **Wish 1:** "When my window breaks at `right`, I wish I could move the left edge straight to
> the first position that fixes it, instead of trying `left + 1`, `left + 2`, … one at a time."

> **Wish 2:** "I wish I never had to re-verify a range I already verified — I want the left edge
> to be monotone, so the two pointers sweep the string once between them."

Wish 2 is already granted by the structure of the problem: section 4's `L(right + 1) >= L(right)`
says the smallest legal left never moves backwards, so a left pointer that only advances is
*sufficient* — refusing to look back throws away no answer.

Wish 1 needs one more observation. Say `s[left..right-1]` is clean and we want to admit
`s[right] = ch`. Because the window is clean, `ch` occurs **at most once** inside it, at some
index `p`. Then:

- Any window containing both `p` and `right` has a repeat, so the new left must exceed `p`.
- `s[p+1..right]` *is* clean: `s[p+1..right-1]` is a sub-range of a clean window, and `s[right]`
  cannot collide with it because `p` was `ch`'s only occurrence in the old window.

So the new smallest legal left is **exactly `p + 1`** — one assignment, not a loop. If `ch` does
not occur in the window at all, the left edge does not move.

## What data structure or technique provides that?

A **hash map from character to the index where it was most recently seen**, updated as we scan.
That answers "where is the earlier copy of `ch`?" in O(1), which is precisely `p`. A set would
answer "is `ch` in the window?" but not *where*, and the whole point is jumping to a specific
index. (A set does work if you shrink one character at a time — the alternative in section 21.)

One design decision falls out, and it is the source of every bug in this problem: **we do not
delete entries when the left edge advances.** Deleting would require knowing which characters
just fell out. Instead we keep every character ever seen and add a guard — an entry only matters
if `last_index[ch] >= left`, i.e. if that sighting is still *inside* the window. Without the
guard, a stale index from far to the left drags `left` backwards and silently inflates the
answer.

## What complexity does that remove?

It deletes the inner loop entirely. The right pointer advances `n` times; each step does one
dictionary lookup, at most one assignment to `left`, one dictionary write and one `max`. Every
character is read exactly once, and `left` is *assigned* rather than walked, so there is not even
an amortized argument to make. **O(n²) → O(n) time**, with space going from "a set rebuilt `n`
times" to "one map for the whole scan" — the same **O(min(n, σ))** bound, allocated once.

---

# 7. Optimal Approach

## Core Idea

Maintain a window `[left, right]` that is always duplicate-free. Move `right` forward one
character at a time. Before admitting `s[right]`, ask the map where that character was last seen;
if that sighting is inside the window, jump `left` to one past it. Then record the sighting and
measure the window.

## Why This Works

Section 6 established the two facts this rests on: **monotone left** — the smallest legal left is
non-decreasing in `right`, so a left pointer that only advances never skips a valid answer — and
the **exact jump** — when `s[right]` duplicates an in-window occurrence at `p`, the smallest
legal left becomes exactly `p + 1`.

Given those, after processing each `right` the window `[left, right]` is precisely the *longest*
duplicate-free window ending at `right`. Every substring ends somewhere, so taking the maximum
of `right - left + 1` over all `right` cannot miss the answer.

## Invariant

**After the body of the loop finishes for index `right`:**

- `s[left..right]` contains no repeated character, and `left` is the **smallest** index for which
  that is true.
- For every character `c` seen so far, `last_index[c]` is the largest index `<= right` at which
  `c` occurs. (Note the map covers the whole prefix scanned so far, **not** just the window —
  which is exactly why the `>= left` guard exists.)
- `best` is the maximum of `r - L(r) + 1` over all `r <= right`.

The first clause is what makes `right - left + 1` a legal window width. The second is what makes
the O(1) jump correct. The third is what makes the final `best` the answer.

---

# 8. Step-by-Step Optimal Algorithm

1. Create an empty dictionary `last_index` mapping character → most recent index.
2. Set `left = 0` and `best = 0`.
3. For each `right` with character `ch = s[right]`:
   1. If `ch` is in `last_index` **and** `last_index[ch] >= left`, the earlier copy is still
      inside the window: set `left = last_index[ch] + 1`.
   2. Set `last_index[ch] = right`. (Do this *after* step 3.1 — reading before writing is what
      keeps the jump correct.)
   3. Update `best = max(best, right - left + 1)`.
4. Return `best`.

Step 3.1 is equivalent to the common one-liner `left = max(left, last_index.get(ch, -1) + 1)`;
the explicit guard is easier to narrate and makes the "is that sighting stale?" question visible
in the code.

---

# 9. Optimal Python Solution

```python
class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        last_index = {}   # character -> the most recent index at which it was seen
        left = 0          # first index of the current duplicate-free window
        best = 0

        for right, ch in enumerate(s):
            # Only jump if the previous sighting is still INSIDE the window.
            if ch in last_index and last_index[ch] >= left:
                left = last_index[ch] + 1

            last_index[ch] = right
            best = max(best, right - left + 1)

        return best
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n) expected.** The loop runs exactly `n` times, once per character, and each iteration does
a constant number of operations: one membership test, one comparison, at most one integer
assignment, one dictionary write, one `max`. Dictionary operations hash the key and probe a
table, O(1) on average.

Worth stating precisely, because it separates this version from the set-based alternative: here
`left` is **assigned**, never walked, so each iteration is O(1) in the worst case too — no
amortized argument needed. The alternative in section 21 moves `left` one step at a time and
does need one. The "expected" caveat is the usual hash-table one; with a bounded alphabet it
never bites, and a fixed-size array indexed by code point makes it worst-case O(1).

## Space Complexity

**O(min(n, σ))**, `σ` the alphabet size. The map holds one entry per *distinct character in `s`*
— note "in `s`", not "in the window", since we never delete. With the stated charset (printable
ASCII, `σ ≈ 95`) that is a constant-size structure, so in practice **O(1)**. Say it as
`O(min(n, σ))` and then note the charset makes it constant: a flat O(1) hides the assumption,
and O(n) ignores information the statement gave you.

---

# 11. Why Is This Optimal?

Yes, with a defensible lower bound on both resources.

**Time is Ω(n).** Any correct algorithm must read every character. If it never looked at
`s[k]`, an adversary could set `s[k]` to a character that either extends a run or breaks it —
for example, in `"aaa?aaa"` the answer is 1 when `?` is `'a'` and 2 when `?` is `'b'`. So the
output would be wrong for one of the two inputs. Reading `n` characters is necessary and this
algorithm is O(n), so it is optimal in time up to constants.

**Space is Θ(1) under the stated alphabet.** We need to remember something about the current
window, and a fixed-size table of `σ` entries suffices. Since `σ` is a constant for this
problem, the space is constant and cannot be improved asymptotically.

So this is genuinely asymptotically optimal, not merely "the standard interview answer". The
only remaining freedom is the constant factor — see section 21 for the array-instead-of-dict
variant, which is faster in practice but identical asymptotically.

---

# 12. Correctness Reasoning

**The window is always duplicate-free** — induction on `right`. Initially `left = 0`, the window
is empty and trivially clean. Assume `s[left..right-1]` is clean and consider admitting
`ch = s[right]`.

- If `ch` has no entry in `last_index` it has never appeared, so it is certainly not in the
  window: `s[left..right]` is clean and `left` correctly stays put.
- If `last_index[ch] = p` but `p < left`, that sighting is outside the window. Since `p` is
  `ch`'s *most recent* occurrence before `right`, there is no `ch` in `s[left..right-1]` at all.
  Again clean, `left` unchanged. **This is the case the `>= left` guard exists for.**
- If `p >= left`, `ch` occurs in the window exactly once (the window is clean), at `p`. Setting
  `left = p + 1` drops it. The remaining `s[p+1..right-1]` is a sub-range of a clean window and
  so is clean, and contains no `ch` because `p` was `ch`'s only occurrence there. So
  `s[p+1..right]` is clean.

**`left` is the smallest legal index.** In the first two cases no shrink was needed and `left`
was already minimal by the inductive hypothesis; a smaller left was illegal for `right - 1` and
so remains illegal for the strictly larger range ending at `right`. In the third case every
window containing both `p` and `right` repeats `ch`, so no index `<= p` is legal, and `p + 1` is
legal by the paragraph above — hence it is the minimum.

**`best` ends up correct.** By those two clauses, at iteration `right` the value
`right - left + 1` is the length of the longest clean substring *ending at* `right`. Every clean
substring ends somewhere, so the maximum over all `right` is the global maximum. `best` is
exactly that, and it starts at `0` — the right answer for the empty string, where the loop never
runs. **It terminates**: a single bounded `for` with no inner loop and no back-jumps.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Empty string | `""` → `0` | Returning `-1`, or crashing on `s[0]` | The `for` body never executes and `best` is initialized to `0` |
| Single character | `"a"` → `1` | Off-by-one: reporting `0` for a width-1 window | `right - left + 1 = 0 - 0 + 1 = 1` |
| Stale index outside the window | `"abba"` → `2` | Jumping `left` back to `last['a'] + 1 = 1`, reporting `3` for `"bba"` | The `last_index[ch] >= left` guard: at `right = 3`, `last['a'] = 0 < left = 2`, so `left` does not move |
| Duplicate adjacent to the new character | `"dvdf"` → `3` | Setting `left = right` (restarting *at* the duplicate) instead of `last + 1`, giving `2` | `left = last_index['d'] + 1 = 1`, keeping `'v'` in the window so `"vdf"` is found |
| Every character identical | `"bbbbb"` → `1` | Window collapsing to width `0`, or `left` overshooting past `right` | Each step sets `left = right`, so the width stays exactly `1` |
| All characters distinct | `"abcdefghij"` → `10` | An unnecessary reset that caps the answer below `n` | `left` never moves; `best` grows to `n` |
| Non-letter characters | `" "` → `1`, `"a b!a b!"` → `4` | Hard-coding a 26-slot lowercase array and indexing with `ord(ch) - ord('a')` | A dict keys on the character itself, so spaces, digits and symbols work unchanged |
| Maximum length | 100 000 characters | An O(n²) solution that times out | One pass, `O(1)` per character |

---

# 14. Dry Run the Optimal Solution

`s = "pwwkew"` (Example 3, expected `3`).

| right | ch | `last_index` before | in window? | `left` after | width | `best` |
| ----: | -- | ------------------- | ---------- | -----------: | ----: | -----: |
| 0 | `p` | `{}` | not seen | 0 | 1 | 1 |
| 1 | `w` | `{p:0}` | not seen | 0 | 2 | 2 |
| 2 | `w` | `{p:0, w:1}` | `1 >= 0` → **yes** | 2 | 1 | 2 |
| 3 | `k` | `{p:0, w:2}` | not seen | 2 | 2 | 2 |
| 4 | `e` | `{p:0, w:2, k:3}` | not seen | 2 | 3 | **3** |
| 5 | `w` | `{p:0, w:2, k:3, e:4}` | `2 >= 2` → **yes** | 3 | 3 | 3 |

The winning window is `[2, 4] = "wke"`, exactly the substring the official explanation names.

Now the trap case, `s = "abba"` (expected `2`):

| right | ch | `last_index` before | in window? | `left` after | width | `best` |
| ----: | -- | ------------------- | ---------- | -----------: | ----: | -----: |
| 0 | `a` | `{}` | not seen | 0 | 1 | 1 |
| 1 | `b` | `{a:0}` | not seen | 0 | 2 | 2 |
| 2 | `b` | `{a:0, b:1}` | `1 >= 0` → **yes** | 2 | 1 | 2 |
| 3 | `a` | `{a:0, b:2}` | `0 >= 2` → **no, stale** | 2 | 2 | 2 |

Row 3 is the whole point. `'a'` *is* in the map, but its last sighting sits at index 0, which is
already to the left of the window. Dropping the `>= left` guard makes `left = 1` here, the
reported width becomes 3, and the answer comes out as `"bba"` — a substring that contains two
`b`s.

---

# 15. How I Would Explain This While Coding

> "Brute force is: for every start, walk right until a character repeats. That's O(n²), and the
> waste is that when a scan dies, I already know the tail of that window is duplicate-free, but
> I throw it away and re-scan it from the next start.
>
> The structural fact that fixes it: 'no repeats' is closed under shrinking, so if a window is
> clean every sub-window is clean. That means the smallest legal left for a given right end can
> only move rightwards as the right end advances — it never needs to back up. So one forward
> pass with two pointers is enough.
>
> And I can jump the left pointer instead of stepping it. If the character I'm adding already
> sits in the window at index `p`, then every left up to `p` is doomed, and `p + 1` works — so
> I go straight there. To know `p` I keep a dictionary from character to its most recent index.
>
> The one subtlety is that I don't clean the dictionary when left advances. So a character's
> stored index can be behind the window, and I have to check `last_index[ch] >= left` before I
> trust it. `"abba"` is the case that catches this: at the last `'a'`, its stored index is 0 but
> left is already 2, so I must not move left backwards. Then it's a single pass — O(n) time, and
> the map holds at most one entry per distinct character, so O(1) space for a fixed alphabet."

---

# 16. How I Should Code It in an Interview

1. **Name the three pieces of state before writing the loop**: `last_index` (character → most
   recent index), `left` (start of the current clean window), `best`. This problem is short
   enough that the narration *is* the interview.
2. **Loop with `for right, ch in enumerate(s)`** — you need both the index and the character.
3. **Write the guard as a full condition**, `if ch in last_index and last_index[ch] >= left:`,
   rather than the `max(...)` one-liner. Both are correct; the explicit version lets you say
   "and this second half is the stale-index check" while you type it.
4. **Use `right - left + 1`** for the width — closed interval on both ends — and initialize
   `best = 0`, not `1`, since the empty string must return `0` and nothing else special-cases it.

Order-of-operations traps that actually bite here:

> **Read `last_index[ch]` before writing it.** If you write `last_index[ch] = right` first, then
> the guard `last_index[ch] >= left` is trivially true (`right >= left` always), so `left` jumps
> to `right + 1` on *every* character and the window is permanently empty. Same discipline as
> Two Sum's "check the complement before inserting".

> **Move `left` before measuring the width.** Compute `best` after the jump, not before —
> otherwise on `"pwwkew"` at `right = 2` you would measure a window that still contains both
> `w`s and report 3.

> **Never let `left` decrease.** This is the `>= left` guard, and it is the single most common
> bug in the problem. If you prefer the compact form, write
> `left = max(left, last_index.get(ch, -1) + 1)` — the `max` is doing exactly the same job, and
> writing `left = last_index.get(ch, -1) + 1` without it is wrong.

> **Do not delete map entries when `left` advances.** Tempting ("keep the map equal to the
> window"), but you would have to know which characters just fell out. Keeping stale entries and
> guarding on `>= left` is simpler and faster. If you *do* want the map to equal the window, use
> the set-based variant in section 21 — but then you are stepping `left`, not jumping it.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "abba"
Expected: 2
The stale-index trap. Without the `last_index[ch] >= left` guard (or the `max`) this returns 3,
claiming "bba" is duplicate-free.
```

```text
s = "dvdf"
Expected: 3
The jump-target trap. Setting left = right instead of last_index[ch] + 1 discards the still-legal
'v' and returns 2.
```

```text
s = ""
Expected: 0
Empty input is inside the constraints. Catches `best = 1` initialization and code that touches
s[0] before the loop.
```

```text
s = "bbbbb"
Expected: 1
Every character identical. Catches a width formula missing the +1 (returns 0) and a left pointer
that runs past right.
```

```text
s = "abcdefghijklmnopqrstuvwxyz" repeated to 100000 characters
Expected: 26
Maximum-size input with a genuinely long clean window. Catches an O(n²) solution by not
finishing, and a left pointer that resets too aggressively.
```

---

# 18. Common Interview Mistakes

- **Dropping the "is this sighting still in the window?" check**, so `left` moves backwards.
  `"abba"` is the counterexample, and the wrong answer *looks* plausible, which is what makes it
  dangerous.
- **Setting `left = right` on a collision** instead of `last_index[ch] + 1`. Feels like "restart
  the window here", but it throws away characters between the old duplicate and the new one.
  `"dvdf"` returns 2 instead of 3.
- **Updating the map before consulting it**, which empties the window on every step.
- **Solving the subsequence problem by accident** — e.g. tracking the count of distinct
  characters overall. The answer to `"pwwkew"` gives it away: 4 instead of 3.
- **Using `s.index(ch)` or `ch in s[left:right]` inside the loop.** Both are O(n), quietly making
  the whole thing O(n²) while you claim O(n). Slicing a string in Python also *copies* it.
- **Hard-coding a 26-element array with `ord(ch) - ord('a')`.** The statement allows digits,
  symbols and spaces, so this either crashes with a negative index or silently corrupts state.
  A 128-entry array indexed by `ord(ch)` is fine; 26 is not.
- **Returning the substring when the question asked for the length** (or vice versa). Cheap to
  avoid, embarrassing to do.
- **Claiming O(n) for the set-based variant without explaining the amortization.** It is O(n),
  but only because each character is added and removed at most once — say that.

---

# 19. Pattern Recognition

## Main Pattern

**Variable-size sliding window over a downward-closed predicate, with a hash map giving the
left pointer an O(1) jump target.** The window grows on the right unconditionally and is
repaired on the left exactly when the predicate breaks.

## What clues should make me think of it?

- The answer is a **contiguous** range and the question asks for the **longest** (or shortest,
  or the count) subject to a condition.
- The condition is **stable under shrinking**: if a range satisfies it, so does every sub-range
  ("no duplicates", "at most k distinct", "sum ≤ T with non-negative values"). Check this
  explicitly — it is the licence for the whole technique.
- Repairing a broken window needs to know **where** the offending element is, not merely that it
  exists → a hash map of positions rather than a set.
- The brute force is "for each start, extend until it breaks", with heavily overlapping scans.

## When should I NOT use this pattern?

- **When the predicate is not shrink-stable.** "Sum exactly `T`" with negatives, or "sum `>= T`"
  while looking for the *longest* window, both break the monotone-left argument. Use prefix sums
  plus a hash map, or a monotonic deque.
- **When the answer need not be contiguous** — that is a subsequence problem and usually DP
  (longest increasing subsequence, edit distance).
- **When the window must satisfy a global aggregate** like "median of the window", needing an
  order-statistic structure (two heaps, a BIT) rather than a set.

## Related pattern

**"Longest substring with at most `k` distinct characters"** is the same skeleton with a
different repair rule: keep a `Counter` and shrink from the left *while* the distinct count
exceeds `k` — stepping the left pointer rather than jumping it, exactly like section 21's
variant. **"Longest repeating character replacement"** is the skeleton again with the predicate
"window length − most frequent count ≤ k". Once you can name the predicate and check that it is
shrink-stable, the whole family writes itself.

---

# 20. Interview Follow-Ups

**"Return the substring itself, not the length."**
Track the best window's start alongside `best`: whenever `right - left + 1 > best`, record
`best_left = left`. Return `s[best_left : best_left + best]`. Note the strict `>` — it keeps the
*first* longest window; use `>=` for the last.

**"Longest substring with at most `k` distinct characters."**
Same window, different repair. Keep a `Counter` for the window and, after adding `s[right]`,
`while len(counter) > k:` decrement `s[left]`, delete the key when its count hits zero, advance
`left`. Still O(n) amortized because `left` only moves forward.

**"How many substrings have no repeating characters?"**
Run the identical window and accumulate `right - left + 1` at each step instead of taking a max
— that counts every clean substring ending at `right`. O(n) time, though the answer's *value*
can be Θ(n²) on an all-distinct string.

**"What if the alphabet is arbitrary Unicode, or the string is a one-pass stream?"**
Unicode changes nothing algorithmically (a dict keys on any hashable character), but the space
bound becomes a genuine `O(min(n, σ))` rather than "effectively constant", and a fixed-size array
is no longer viable. Streaming is free: the algorithm is already single-pass and forward-only,
which the brute force is not.

---

# 21. Alternative Optimal Approach

**Sliding window with a set, shrinking one character at a time.** Instead of jumping the left
pointer, evict from the left until the offending duplicate is gone. The set then holds *exactly*
the characters currently in the window, so no staleness guard is needed.

```python
class SetShrinkSolution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        window = set()    # exactly the characters at indices left .. right - 1
        left = 0
        best = 0

        for right, ch in enumerate(s):
            while ch in window:
                window.discard(s[left])
                left += 1
            window.add(ch)
            best = max(best, right - left + 1)

        return best
```

- Time: **O(n) amortized.** The `while` looks like a nested loop, but `left` only increases and
  is bounded by `n`, so total evictions across the whole run are at most `n`. Each character is
  added once and removed at most once — `2n` set operations overall.
- Space: **O(min(n, σ))**, same as the map version; here the structure really is just the window.

**Which to prefer.** The set version is easier to get right — no stale-index guard, so the
`"abba"` trap cannot occur — and it generalises directly to "at most `k` distinct" by swapping
the set for a `Counter`. The map version is a true single pass (each character touched once
rather than twice) and is the one usually expected as "the optimal solution". Both are O(n);
saying which you chose and why is worth more than the choice itself.

A third variant: replace the dict with `last_index = [-1] * 128` indexed by `ord(ch)`. Same
algorithm, worst-case O(1) lookups instead of expected, noticeably faster in practice — but only
valid if the alphabet really is bounded ASCII, so confirm that first.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Variable-size sliding window + hash map of last-seen index
**Brute Force:** For every start, extend right with a `set` until a character repeats
**Brute Time:** O(n²) — all-distinct input makes the scans sum to `n(n+1)/2`
**Bottleneck:** Consecutive scans re-verify almost the same range, and a broken window retries
the left endpoint one index at a time
**Key Insight:** "No repeats" is closed under shrinking, so the smallest legal left is monotone
in the right end; and when `s[right]` duplicates an in-window copy at `p`, the new left is
exactly `p + 1`
**Optimal Algorithm:** One pass; if `last_index[ch] >= left` set `left = last_index[ch] + 1`;
then write `last_index[ch] = right` and take `max` of `right - left + 1`
**Optimal Time:** O(n) expected, one pass, no amortization needed
**Optimal Space:** O(min(n, σ)) — effectively O(1) for a bounded alphabet
**Invariant:** `s[left..right]` is duplicate-free and `left` is the smallest index for which that
holds; `last_index` covers the whole scanned prefix, not just the window
**Main Edge Case:** `"abba"` — the stored index of `'a'` is stale, so `left` must not move back
**Main Coding Trap:** Consult `last_index[ch]` **before** overwriting it, and guard the jump with
`last_index[ch] >= left`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`/`.java`/
`.cpp` files, no notebooks. Searching by title, by LeetCode slug
(`longest-substring-without-repeating-characters`), by problem number (3) and by normalised
filename found no implementation to audit.

If one appears later, check it on four points: (a) does it guard the left jump with
`last_index[ch] >= left` (or use `max`), i.e. does it return 2 on `"abba"`; (b) does it jump to
`last + 1` rather than to `right`, i.e. does it return 3 on `"dvdf"`; (c) does it return `0` for
the empty string; and (d) does the loop body contain any hidden O(n) call such as `s.index(...)`
or a slice, which would invalidate an O(n) claim.
