# First Unique Character in a String

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/first-unique-character-in-a-string
**Topics:** Hash Table, String, Queue, Counting
**Main Pattern:** Frequency table (count pass, then positional scan)
**CSV Position:** 65
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given a string `s`. We must return the **index** of the leftmost character that occurs
**exactly once in the entire string**. If every character occurs two or more times, return `-1`.

The wording that actually controls the algorithm:

- **"non-repeating"** means *globally* non-repeating — the character appears exactly once
  anywhere in `s`. It does **not** mean "different from the character next to it". In `"abab"`
  no two neighbours are equal, yet the answer is `-1`.
- **"first"** is by position in the original string. Among all characters with count 1, we want
  the one with the smallest index. So the answer has two parts: a *frequency* condition and a
  *positional* tiebreak.
- We return the **index**, not the character. `"leetcode"` returns `0`, not `'l'`.
- `-1` is the sentinel for "no such character", so the function is total — there is always an
  answer to return.

Constraints: `1 <= len(s) <= 10^5`, and `s` consists of **only lowercase English letters**.

What makes it interesting is not the algorithm — it is noticing that the property being tested
("does this character repeat?") depends on the *character*, not on the position, even though
the answer we return is a position. Once you separate those two things, the problem collapses.
Candidates who miss the separation write a nested loop and re-derive the same 26 facts
thousands of times.

One consequence of the alphabet being fixed: for `n > 26`, the pigeonhole principle guarantees
*some* character repeats — but that says nothing about whether a unique one exists.
`"aaaaab"` has 6 characters over a 26-letter alphabet and the answer is `5`.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the problem, and immediately pin down the meaning of "non-repeating" — global count
   of one, not "differs from its neighbour". This is the one genuine ambiguity in the wording.
2. Confirm the return type (index) and the sentinel (`-1`).
3. Do a tiny example out loud, ideally one where the answer is *not* index 0, so the
   interviewer sees you understood the positional tiebreak.
4. Name the O(n²) baseline and say what it is actually computing, then improve it.

Something you could actually say:

> "So I need the position of the first character that shows up exactly once in the whole
> string — global count of one, not just 'different from the character beside it'. Let me check
> that with `abab`: no two adjacent characters are equal, but 'a' and 'b' each appear twice, so
> the answer there is −1. And I return the index, with −1 if nothing qualifies.
> The obvious solution is: for each position, scan the rest of the string to see whether that
> character shows up again — that's O(n²). But notice what the inner loop is really asking:
> 'how many times does the letter `c` appear?' That's a question about the letter, not the
> position, and there are only 26 possible letters. So I should answer all 26 of those
> questions once, up front, and then take a single left-to-right walk."

---

# 3. Clarifying Questions

- Is the input guaranteed lowercase ASCII, or should I handle arbitrary Unicode? (This decides
  whether a fixed 26-slot array is legitimate or I need a hash map — and it changes the space
  claim from O(1) to O(k).)
- If the alphabet were larger, is the comparison case-sensitive — does `'A'` repeat `'a'`?
- Am I allowed more than one pass over `s`, or is it arriving as a one-shot stream?
- Should I return the index or the character itself?
- Is the string guaranteed non-empty? (Constraints say yes, but returning `-1` for `""` costs
  nothing and makes the function total.)

Do **not** ask "can characters repeat" — the entire problem is about repeats.

**Which constraints decide the algorithm.** `n` up to `10^5` makes O(n²) about `10^10`
character comparisons — completely out of reach in Python, so the baseline is only ever a
stepping stone. The far more useful constraint is **"only lowercase English letters"**: the
alphabet has size 26, a constant. That is what turns the frequency table from O(n) auxiliary
space into **O(1)** auxiliary space, and it also means the final "which of these is earliest?"
question can be answered over at most 26 candidates. If the interviewer relaxes it to Unicode,
the time stays O(n) but the space becomes O(k) with `k` = number of distinct characters.

---

# 4. What Should I Notice?

### "non-repeating character" is a statement about a character, not a position

`s[i]` is unique *iff* `count(s[i]) == 1`. That value is identical for every index holding the
same letter: if `'e'` appears four times, then all four of those positions get the same verdict.
So there are at most 26 distinct facts to establish, and any algorithm that recomputes a fact
per *index* rather than per *character* is doing redundant work by construction. That single
observation is the whole optimisation.

### "first ... return its index" forces a positional pass

Knowing *which letters* are unique is not the answer. Two things could be earliest and we need
the smaller index. The cheapest way to break the tie is to walk the original string left to
right and stop at the first qualifying index — the first hit is by definition the minimum,
so no comparison of candidate indices is needed at all.

### The answer depends on the last character, so a single "streaming decision" is impossible

You cannot commit to "index 0 is the answer" until you have read the final character, because
that final character might equal `s[0]`. This tells you up front that at least one full read of
the input is mandatory, which in turn tells you that a two-pass O(n) solution is not
asymptotically worse than any hypothetical one-pass one. Knowing that stops you from wasting
interview time hunting for a clever single-pass trick.

### "only lowercase English letters"

Whenever a string problem bounds the alphabet, the intended solution almost always keeps a
fixed-size table indexed by character — `[0] * 26`, or a bitmask when you only need presence.
Here it means the frequency table is O(1) space, and it means `collections.Counter` will
never hold more than 26 keys no matter how long `s` is.

### `n` up to 10^5 with a trivially decomposable question

There is no ordering structure to exploit (no sortedness, no monotonicity), and no subarray or
window in sight. When a large-`n` string problem has no structure other than character
identity, counting is nearly always the intended tool.

---

# 5. Brute-Force Approach

## Intuition

Take the definition literally. For each index `i`, ask "does `s[i]` occur anywhere else?" by
scanning every other index `j` and comparing characters. The first `i` that survives the scan
is the answer.

## Algorithm

1. For `i` from `0` to `n - 1`:
2. &nbsp;&nbsp;Assume `s[i]` is unique.
3. &nbsp;&nbsp;For `j` from `0` to `n - 1`:
4. &nbsp;&nbsp;&nbsp;&nbsp;If `j != i` and `s[j] == s[i]`, mark it not unique and break.
5. &nbsp;&nbsp;If it survived, return `i`.
6. After the outer loop, return `-1`.

The `j != i` guard is essential: without it, every character "matches itself" and the function
always returns `-1`. Scanning `j` over the whole string (rather than only `j > i`) is also
deliberate — a repeat can be to the *left* of `i`, as in `"aab"` where index 1 must be rejected
because of index 0.

## Python Code

```python
class Solution:
    def firstUniqChar(self, s: str) -> int:
        n = len(s)
        for i in range(n):
            is_unique = True
            for j in range(n):
                if j != i and s[j] == s[i]:
                    is_unique = False
                    break
            if is_unique:
                return i
        return -1
```

## Time Complexity

The outer loop runs at most `n` times. For each `i`, the inner loop runs until it finds a
duplicate or exhausts the string, so it costs between `1` and `n` comparisons. In the worst
case there is no duplicate for most positions — for example a string of 26 distinct letters
followed by nothing — but the truly bad shape is one where every character *does* repeat, and
repeats late: `"ab...zab...z"` style input forces roughly half a scan per index, and a string
like `"a" * n` forces the answer `-1` after `n` outer iterations. Summing gives Θ(n²) in the
worst case, i.e. **O(n²)** with a leading constant near `1/2` for the "duplicate found halfway"
shape.

With `n = 10^5` that is on the order of `10^9`–`10^10` character comparisons in a Python loop:
minutes, not milliseconds.

## Space Complexity

**O(1)** auxiliary. Two loop counters and a boolean; nothing allocated scales with `n`.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste: **the inner loop computes "how many times does this letter occur?" once per
index instead of once per letter.** If `s` is `"a" * 50000 + "b" * 50000`, then the inner scan
for index 0 finds an `'a'` at index 1 and stops quickly — but the outer loop still grinds
through 100 000 positions, and for the last block every scan has to walk backwards past 50 000
`'a'`s before it can reject. Every one of those 100 000 scans is answering one of exactly *two*
distinct questions ("does `'a'` repeat?", "does `'b'` repeat?"), and it re-derives the answer
from scratch every single time. The information is thrown away the instant it is computed.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The inner loop is a **frequency query**: "is `count(s[i]) == 1`?" The query's answer is a
function of `s[i]` alone. Since `s` is drawn from a 26-letter alphabet, there are at most 26
distinct queries — but the brute force issues `n` of them, up to `10^5`, each at O(n) cost.
The ratio of work done to information obtained is about `n / 26`, and that ratio is exactly the
speed-up available.

There is a second, subtler repetition. The scans overlap enormously: index 0's scan and
index 1's scan walk over almost the same characters. Neither remembers anything for the other.
Any algorithm that walks the string more than a constant number of times without accumulating
state is leaving that on the table.

## What information do I wish I had?

> "Before I start looking for the answer, I wish I had a table I could consult in O(1) that
> tells me, for any letter `c`, exactly how many times `c` occurs in the whole of `s`."

Note what the wish is *not*. I do not wish for "the set of characters seen so far", because
uniqueness is a property of the *complete* string — a prefix cannot decide it. I do not wish
for positions of duplicates, because I never need to know *where* a repeat is, only *whether*
one exists. Wishing for exactly the right thing — total counts, keyed by character — is what
keeps the solution small.

## What data structure or technique provides that?

A **frequency table keyed by character**. Two equivalent implementations:

- `collections.Counter(s)` — a dict subclass built in one pass, O(1) expected lookup, and it
  reads as intent (`counts[ch] == 1`).
- `counts = [0] * 26` with `counts[ord(ch) - ord('a')] += 1` — a plain array. Same asymptotics,
  better constants, and it makes the O(1) space claim visually obvious because the allocation
  literally does not mention `n`.

Both give the wish: constant-time count lookup by character. `Counter` is the better default
answer because it generalises the moment the interviewer says "what about Unicode?", and it is
harder to typo than `ord(ch) - ord('a')`.

Why not a `set`? A set answers "have I seen this character?" — that is the tool for *first
repeating* character, not first *non-repeating*. Membership loses the multiplicity, and
multiplicity is precisely what distinguishes count 1 from count 2.

## What complexity does that remove?

It removes the entire inner loop and replaces it with a single up-front pass:

- Build the table: one pass, `n` increments, **O(n)**.
- Find the answer: one pass, at most `n` iterations, each a single O(1) lookup, **O(n)**.

`n × O(n)` becomes `O(n) + n × O(1)` = **O(n²) → O(n)**. Space goes from O(1) to O(26) = O(1),
so — unusually for this kind of speed-up — we pay *nothing* asymptotically for the improvement.
The bounded alphabet is what makes that free lunch real; with an unbounded alphabet the same
algorithm costs O(k) space, which is the normal time-for-space trade.

---

# 7. Optimal Approach

## Core Idea

Two passes over `s`. The first pass builds a character → total-count table. The second pass
walks the string from left to right and returns the first index whose character has count 1.
If the walk finishes, return `-1`.

The order matters and is not negotiable: the counting pass must **complete** before the
scanning pass begins, because a character's count is only final once the whole string has been
consumed.

## Why This Works

Every index `i` with `counts[s[i]] == 1` is by definition a non-repeating character, and every
index with `counts[s[i]] >= 2` is not. So the predicate we test in pass two is exactly the
problem's predicate — no approximation. Scanning left to right and returning immediately means
the index we return is the smallest one satisfying the predicate, which is exactly "first".

## Invariant

**After the counting pass:** for every character `c`, `counts[c]` equals the number of indices
`i` with `s[i] == c` in the *entire* string. Nothing about the second pass modifies it, so this
holds unchanged throughout the scan.

**During the scanning pass, before examining index `i`:** every index `j < i` has been examined
and found to satisfy `counts[s[j]] >= 2`. Consequently, if the scan returns `i`, no smaller
index qualifies; and if the scan runs off the end, no index qualifies at all and `-1` is
correct.

---

# 8. Step-by-Step Optimal Algorithm

1. Create an empty frequency table `counts` mapping character → integer.
2. **Pass one:** for each character `ch` in `s`, increment `counts[ch]`. Do not inspect indices
   here; this pass is purely about totals. (`Counter(s)` does exactly this in C.)
3. **Pass two:** iterate over `s` with both index and character, `for index, ch in
   enumerate(s)`.
4. Look up `counts[ch]`. If it equals `1`, return `index` immediately — no further checking,
   because left-to-right order guarantees this is the smallest such index.
5. Otherwise continue to the next index.
6. If the loop completes without returning, every character repeats. Return `-1`.

Nothing in step 3–5 needs to look ahead or behind: the entire "look at the rest of the string"
job was pre-paid in step 2.

---

# 9. Optimal Python Solution

```python
from collections import Counter


class Solution:
    def firstUniqChar(self, s: str) -> int:
        counts = Counter(s)  # character -> number of occurrences in the whole string

        for index, ch in enumerate(s):
            if counts[ch] == 1:
                return index

        return -1
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** Pass one touches each of the `n` characters exactly once and performs one hash and
one increment per character — `Counter(s)` does this in a C loop, but even the hand-written
version is `n` constant-time steps. Pass two visits at most `n` indices; each iteration does
one dictionary lookup on a single-character key, which hashes in O(1) because the key length is
1, and compares against at most a handful of colliding entries in a table that never exceeds 26
keys. So both passes are Θ(n) and the total is `2n` constant-time steps → **O(n)**.

Note that "two passes" is a constant factor, not a complexity difference: `2n` and `n` are both
O(n). Do not let an interviewer's "can you do it in one pass?" make you think the current
solution is asymptotically deficient — see section 20 for what a genuine one-pass version buys
(nothing asymptotically).

## Space Complexity

**O(1)** auxiliary. The table is keyed by character, and the constraints promise only lowercase
English letters, so it holds at most 26 entries regardless of whether `n` is 10 or 100 000.
If the alphabet were unbounded, the honest bound would be **O(min(n, k))** for an alphabet of
size `k` — you never store more keys than there are distinct characters, and never more than
`n` of them.

The array variant makes this concrete: `[0] * 26` is 26 machine words, full stop.

---

# 11. Why Is This Optimal?

**Time: yes, with a real lower-bound argument.** Any correct algorithm must read every
character of `s`. Suppose an algorithm skipped index `k` and returned `0` on some input where
`s[0] = 'a'` and index `k` was never read. An adversary sets `s[k] = 'a'`. The algorithm's
observations are unchanged, so it still returns `0` — but `'a'` now occurs twice and `0` is
wrong. So `n` reads are necessary, giving **Ω(n)**, and this algorithm is O(n). Optimal up to
constant factors.

**Space: yes, and trivially so.** O(1) auxiliary cannot be beaten. What *is* worth saying is
that the O(1) is a gift from the constraint "lowercase English letters" — it is not a property
of the algorithm. State the assumption out loud, because an interviewer who is about to ask the
Unicode follow-up will notice whether you knew where the bound came from.

The constant factor is not optimal in the sense that a single pass over the string is possible
(section 21), but that changes `2n` to `n + 26`, which is a micro-optimisation, not an
algorithmic one.

---

# 12. Correctness Reasoning

**The counts are exact.** Pass one performs exactly one increment per index of `s`, attributed
to the character at that index. By induction over the pass, after consuming the prefix
`s[0..i]`, `counts[c]` equals the number of occurrences of `c` in that prefix; at `i = n - 1`
that is the number of occurrences in all of `s`. No character is counted twice and none is
missed, because the loop visits each index exactly once and does not skip or repeat.

**Anything returned is correct.** If the scan returns `index`, then `counts[s[index]] == 1`.
By the previous paragraph, `s[index]` occurs exactly once in `s`, so it is genuinely
non-repeating.

**It returns the *first* such index.** The scan proceeds in increasing index order and returns
on its first success. Therefore every index `j` less than the returned one was tested and
failed, i.e. `counts[s[j]] >= 2`. There is no smaller valid answer.

**`-1` is returned only when correct.** If the loop finishes, every index `i` in `[0, n)` was
tested and had `counts[s[i]] >= 2`, so no non-repeating character exists anywhere, and `-1` is
the specified output.

**It terminates.** Both passes are bounded `for` loops over finite sequences with no
back-jumps and no mutation of the sequence being iterated.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input (n = 1) | `"z"` | Loop bounds that require a "next" character; comparing against a neighbour that does not exist | `counts = {'z': 1}`, index 0 matches immediately → `0` |
| No unique character at all | `"aabb"` | Falling off the loop and returning `0`, `None`, or raising | The `return -1` after the loop fires → `-1` |
| Every character identical | `"aaaa"` | Self-comparison bug (`j == i` not excluded) claiming index 0 is unique | Count is 4, never equal to 1 → `-1` |
| Duplicates that are not adjacent | `"abcabd"` | "Compare with the neighbour" logic returns 0 | Counts are global: `a:2, b:2, c:1, d:1` → returns `2` |
| Interleaved duplicates | `"abab"` | Same neighbour bug; also "seen so far" set logic returns 0 | `a:2, b:2` → `-1` |
| Answer at the last index | `"aabbc"` | Loop that stops at `n - 2`, or returning `-1` on the first repeat found | The scan runs the full length and returns `4` |
| Answer only after a long repeated run | `"aaaaab"` | Early exit as soon as a repeat is detected | Repeats are skipped, not fatal; returns `5` |
| Maximum size, answer near the end | `"a" * 99975 + "bcd...z"` | An O(n²) solution times out; an O(n) one does not | Two linear passes, ~2×10⁵ steps → returns `99975` |

---

# 14. Dry Run the Optimal Solution

`s = "loveleetcode"` (indices 0–11).

Pass one builds `counts = {'l': 2, 'o': 3, 'v': 1, 'e': 4, 't': 1, 'c': 1, 'd': 1}`.

Pass two:

| index | ch | counts[ch] | == 1? | action |
| ----- | -- | ---------: | ----- | ------ |
| 0 | `l` | 2 | no | continue |
| 1 | `o` | 3 | no | continue |
| 2 | `v` | 1 | **yes** | return `2` |

Note that index 0 is rejected because of a duplicate at index **4** — far to the right of the
current position. That is exactly the information the counting pass pre-paid for, and it is
why "first" cannot be decided by looking at a prefix.

A second trace where the answer is `-1`, `s = "abab"`, with `counts = {'a': 2, 'b': 2}`:

| index | ch | counts[ch] | == 1? | action |
| ----- | -- | ---------: | ----- | ------ |
| 0 | `a` | 2 | no | continue |
| 1 | `b` | 2 | no | continue |
| 2 | `a` | 2 | no | continue |
| 3 | `b` | 2 | no | continue |
| — | — | — | — | loop ends → return `-1` |

---

# 15. How I Would Explain This While Coding

> "The brute force checks each position against every other position, which is O(n²), and the
> reason it's wasteful is that the inner loop is really asking 'how many times does this letter
> appear?' — a question about the letter, not the position. There are only 26 letters, so I
> want to answer all of those questions once and then look up the answers.
> So: first pass, build a `Counter` over the string — that's a character-to-count map, and it
> can never hold more than 26 entries because the alphabet is fixed, which is why my extra
> space is O(1) rather than O(n).
> Second pass, walk the string with `enumerate` so I have both the index and the character, and
> return the first index whose count is 1. I return immediately because scanning left to right
> means the first hit is automatically the smallest index — I don't need to collect candidates
> and take a minimum.
> If I get through the whole string with no hit, every character repeats, so I return −1.
> Two linear passes, so O(n) time, O(1) space. The one thing I can't do is merge the passes:
> I can't tell whether `s[0]` is unique until I've read the last character."

---

# 16. How I Should Code It in an Interview

1. Handle the trivial guard only if you want to — `if not s: return -1` is optional given the
   constraints, and the loop already returns `-1` for an empty string.
2. Build the counts **completely** before scanning: `counts = Counter(s)`. Say out loud that
   this is a full pass.
3. Scan with `enumerate(s)`, not `range(len(s))` — you need both pieces and `enumerate` gives
   them without a second indexing operation.
4. Compare `counts[ch] == 1` and `return index` on the spot.
5. `return -1` **after** the loop, at function scope.

Order-of-operations traps that actually bite here:

> **Do not interleave counting and checking.** A single loop that increments the count and
> then immediately tests `== 1` reports index 0 for `"aa"`, because at the moment index 0 is
> tested only one `'a'` has been counted. The count is only meaningful once the whole string
> has been consumed. If you catch yourself writing one loop, that is the bug.

> **Iterate the string, not the counter, unless you say why.** `for ch, c in counts.items()`
> happens to work in CPython 3.7+ because dicts preserve insertion order and `Counter` inserts
> in first-appearance order — but then you still need `s.index(ch)` to recover the position,
> which is an extra O(n) call. Scanning `s` directly gives you the index for free and does not
> depend on a language guarantee you would have to justify.

> **Return the index, not the character.** `return ch` type-checks fine in Python and fails
> every test. Re-read the signature — it says `-> int`.

> **Do not `break` out of the scan on the first repeated character.** A repeated character is
> not a stopping condition; it is a skip condition. `"aaaaab"` must keep going.

If asked to avoid the `collections` import, the 26-slot array version is two extra lines:
`counts = [0] * 26`, `counts[ord(ch) - ord("a")] += 1`, then `if counts[ord(ch) - ord("a")] == 1`.
Say why it is safe: the constraints promise lowercase letters, so the index is always in
`[0, 26)`.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "leetcode"
Expected: 0
Happy path where the answer is the very first character. Catches an off-by-one that starts
the scan at index 1, and catches returning the character instead of the index.
```

```text
s = "loveleetcode"
Expected: 2
The answer is not index 0, and index 0 is rejected by a duplicate that appears much later
(index 4). Catches any prefix-only / "seen so far" reasoning.
```

```text
s = "aabb"
Expected: -1
No unique character exists. Catches a missing final `return -1`, and catches a self-comparison
bug where a character matches itself and is declared unique.
```

```text
s = "abab"
Expected: -1
Nothing is adjacent to its own duplicate. Catches the "compare with the neighbour" mistake,
which reports 0 here.
```

```text
s = "aaaaab"
Expected: 5
The answer sits after a long run of repeats, at the last index. Catches a loop that breaks on
the first repeated character and catches a scan that stops before the final index.
```

```text
s = "a" * 99975 + "bcdefghijklmnopqrstuvwxyz"
Expected: 99975
Maximum-size input where the answer is near the end. The O(n^2) version does not finish; the
counting version does ~200000 steps.
```

---

# 18. Common Interview Mistakes

- **Interleaving the count and the check in a single loop.** The most common wrong "one-pass
  optimisation". It returns 0 for `"aa"` because the second `'a'` has not been counted yet.
- **Testing against neighbours** (`s[i] != s[i-1] and s[i] != s[i+1]`). Fails `"abab"` → 0
  instead of −1, and `"abcabd"` → 0 instead of 2. This is what "non-repeating" does *not* mean.
- **Using a `set` of seen characters and returning the first character not in it.** That solves
  *first repeating* character, a different problem. Uniqueness needs multiplicity, not presence.
- **Calling `s.count(ch)` inside the scan.** It looks like a one-liner improvement but
  `str.count` is O(n), so the loop is still O(n²) — just with a fast C inner loop that hides
  the problem until `n` gets large. If you claim O(n), every operation in the loop must be O(1).
  (`min(s.index(c) for c in set(s) if s.count(c) == 1)` is the same trap in disguise; it is
  O(26n) here only because the alphabet is capped, and it crashes on `min()` of an empty
  sequence when the answer is −1.)
- **Returning the character rather than its index**, or returning `None`/`0` instead of `-1`
  when nothing qualifies.
- **Claiming O(n) space for the counter.** With a 26-letter alphabet it is O(1); saying O(n)
  suggests you did not read the constraint that makes this problem easy.
- **Breaking out of the second pass on the first duplicate encountered**, which turns
  `"aaaaab"` into `-1`.
- **Jumping straight to `Counter` without stating the brute force.** On an Easy problem the
  code is not what is being assessed — the derivation is. Fifteen seconds of "the inner loop is
  a frequency query, and frequency is a property of the character" is worth more than the
  solution itself.

---

# 19. Pattern Recognition

## Main Pattern

**Frequency table — a counting pass followed by a decision pass.** Precompute a global
aggregate keyed by value, then make a single ordered walk that consults it in O(1).

## What clues should make me think of it?

- The predicate you must test is a **global aggregate over the input** (a count, a sum, a max)
  keyed by a *value*, while the answer you must return is a **position**. Whenever those two
  differ, "aggregate first, then walk" is the shape.
- The brute force's inner loop is asking the same question for every occurrence of the same
  value.
- The alphabet or value domain is small and fixed (`26`, `128`, `10`, "digits", "lowercase"),
  making the table O(1) space.
- The answer depends on the entire input, so no prefix-only/streaming decision is possible —
  which means you may as well take a full pass to precompute.

## When should I NOT use this pattern?

- When the property depends on **order or position**, not multiplicity. "First *repeating*
  character" is answered in one pass with a `set`; adding a counting pass there is wasted work.
- When each value occurs at most once anyway (all-distinct inputs) — the table costs a full
  pass and tells you nothing you did not already know.
- When the input is a **stream you cannot re-read** and answers are demanded mid-stream. Then
  you need an incremental structure — a queue of candidates plus a count map (see section 20) —
  because a "count everything first" pass does not exist.
- When the value domain is huge and sparse *and* you need range queries rather than exact-value
  lookups. A hash count map answers "how many `x`?", never "how many between `x` and `y`?" —
  that wants a sorted structure or a Fenwick tree.

## Related pattern

**Two-pass precompute-then-scan** in general: *Product of Array Except Self* (problem 31)
builds prefix and suffix products in two passes and then answers each index in O(1); *Group
Anagrams* (problem 5) uses a character-count signature as a hash key. The common move is the
same: identify a quantity that the naive inner loop recomputes, hoist it into a table keyed by
whatever it actually depends on, then make the outer loop a pure lookup.

---

# 20. Interview Follow-Ups

**"Can you do it in one pass over the string?"**
Yes, and it is worth knowing why it does not help asymptotically. Keep `first_index[ch]`, set
to the character's first index on first sight and overwritten with `-1` the moment it is seen
again. After the single pass, the answer is the minimum of the surviving indices, computed over
at most 26 entries — O(1) extra work. Total: `n + 26` steps instead of `2n`. Same O(n). Code is
in section 21.

**"What if the string is Unicode / the alphabet is unbounded?"**
The algorithm is unchanged if you used `Counter`; only the space claim moves, to O(min(n, k))
for `k` distinct characters. Two real complications to mention: normalisation (`é` as one code
point vs `e` + combining accent should probably be normalised with `unicodedata.normalize`
first), and whether "character" means code point or grapheme cluster. The 26-slot array version
breaks outright — `ord(ch) - ord('a')` goes out of bounds.

**"What if characters arrive as a stream and I must answer `firstUniq()` at any time?"**
That is *First Unique Number* / the `FirstUnique` design problem. Keep a count map plus a
**queue** of candidates. `add(x)`: increment the count and push `x` onto the queue. `query()`:
pop from the front while the front's count exceeds 1, then return the front (or −1 if empty).
Each element is pushed once and popped once, so `query` is amortised O(1). The queue is what
supplies the "first" ordering that a plain map cannot.

**"Return the first character that appears exactly `k` times."**
Change `counts[ch] == 1` to `counts[ch] == k`. Nothing else moves — which is a good sign the
decomposition (count, then scan) was the right one.

**"Return the *last* non-repeating character."**
Scan the second pass in reverse: `for index in range(len(s) - 1, -1, -1)`. Or keep scanning
forward and remember the last hit instead of returning early.

**"The string is 100 GB on disk — can you still do it?"**
Yes, and this is where the two-pass structure shines: pass one is a pure streaming reduction
into 26 counters (constant memory, sequential I/O), and pass two streams again and stops at the
first hit — often very early. A one-pass version that stores a first-index per character is
equally streaming-friendly and reads the file only once, which matters when I/O dominates.

**"What if the string can be modified between queries?"**
Then maintain the count map incrementally on each edit and keep a heap or ordered set of
indices whose character has count 1; each edit adjusts O(1) counts and O(log n) worth of
candidate bookkeeping.

---

# 21. Alternative Optimal Approach

**Single pass with a character → first-index map, using `-1` as a "poisoned" marker.**

```python
class Solution:
    def firstUniqChar(self, s: str) -> int:
        first_index = {}  # character -> first index, or -1 once it repeats

        for index, ch in enumerate(s):
            if ch in first_index:
                first_index[ch] = -1
            else:
                first_index[ch] = index

        candidates = [i for i in first_index.values() if i != -1]
        return min(candidates) if candidates else -1
```

- Time: **O(n)** — one pass of `n` constant-time steps, then a `min` over at most 26 values,
  which is O(1) given the alphabet bound (O(k) in general).
- Space: **O(1)** for the same reason as the main solution — at most 26 keys.

Worth learning because it reads the input **once**, which is the honest answer to "can you do
one pass?" and the right shape when the input is a stream you cannot rewind. The trade is that
it needs the explicit `min` and the empty-candidates guard, both of which the two-pass version
gets for free from left-to-right iteration. In an interview I would write the `Counter` version
first — it is shorter and harder to get wrong — and offer this one when asked.

A third variant worth *mentioning* but not writing: `min(s.index(c) for c in set(s) if
s.index(c) == s.rindex(c))`. It is O(26n) here purely because the alphabet is capped, it hides
two linear scans per character inside innocent-looking method calls, and it raises `ValueError`
instead of returning −1 when nothing is unique. Clever, fragile, and a bad interview answer.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Frequency table — count pass, then left-to-right positional scan
**Brute Force:** For each index, scan the whole string for another copy of that character
**Brute Time:** O(n²) — up to n scans of length n
**Bottleneck:** The inner loop answers "how often does this letter occur?", a question about
the *character*, and re-answers it once per *index*
**Key Insight:** Uniqueness depends only on the character's global count, so precompute all 26
counts once; "first" is then just the first hit of a left-to-right walk
**Optimal Algorithm:** `counts = Counter(s)`, then `enumerate(s)` and return the first index
with `counts[ch] == 1`, else `-1`
**Optimal Time:** O(n) — two linear passes
**Optimal Space:** O(1) — at most 26 keys because the alphabet is lowercase-only
**Invariant:** After pass one, `counts[c]` is the count of `c` in *all* of `s`; before index `i`
in pass two, every `j < i` has `counts[s[j]] >= 2`
**Main Edge Case:** `"abab"` → `-1` (nothing adjacent repeats, yet nothing is unique)
**Main Coding Trap:** Finish the counting pass **before** the scanning pass — a single merged
loop returns `0` for `"aa"`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`
files, no notebooks. Searching by problem title, by the LeetCode slug
(`first-unique-character-in-a-string`), by the normalised filename
(`065_first_unique_character_in_a_string`) and by the method name `firstUniqChar` turned up
nothing to compare against.

If an implementation shows up here later, the four things to check are: (a) does the counting
pass complete before any index is judged, or is it a single merged loop that mis-handles
`"aa"`; (b) does it return the **index** and `-1` rather than the character or `None`; (c) is
there a hidden O(n) call such as `s.count(...)` or `s.index(...)` inside the scan, which would
invalidate an O(n) claim; and (d) does it state the space bound as O(1) *because* the alphabet
is fixed, rather than mislabelling it O(n).
