# Word Break

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/word-break
**Topics:** Hash Table, String, Dynamic Programming, Trie, Memoization
**Main Pattern:** 1-D DP over prefixes ("is `s[:i]` reachable?"), with a bounded-length transition window
**CSV Position:** 132
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We get a string `s` and a list of words `wordDict`. Question: can `s` be chopped into a
sequence of pieces, laid end to end with nothing left over and nothing overlapping, such that
**every** piece is a word in the dictionary? Return just `True`/`False` — not the split itself.

The wording details that change the algorithm:

- **"a space-separated sequence of one or more dictionary words"** — the concatenation must
  reproduce `s` exactly. Every character is consumed by exactly one piece. We are not looking
  for words *inside* `s`; we are looking for a **tiling** of `s`.
- **"the same word in the dictionary may be reused multiple times"** — there is no budget, no
  per-word count, no "used" set to carry around. This is what keeps the state one-dimensional.
  (Section 20 covers what happens if reuse is banned; it gets much worse.)
- Dictionary words that are never used are simply irrelevant. There is no requirement to use
  them all.
- **Return type is a boolean.** *Word Break II* asks for every valid sentence and is genuinely
  exponential in its output; this one is not, and confusing the two is a real interview
  hazard.
- Constraints: `1 <= len(s) <= 300`, `1 <= len(wordDict) <= 1000`,
  `1 <= len(wordDict[i]) <= 20`, all lowercase, all dictionary strings unique.

What makes it hard: **greedy does not work in either direction.** Matching the longest
dictionary word at each position strands you — `s = "aaaab"` with `["aaaa", "aaa", "ab"]` takes
`"aaaa"` and then chokes on the leftover `"b"`, even though `"aaa" + "ab"` is a perfect split.
Matching the shortest word strands you too — `s = "aab"` with `["a", "aab"]` takes `"a"`, then
`"a"`, then dies on `"b"`, even though `"aab"` is itself a word. Because a locally reasonable
cut can be globally fatal, you must be able to reconsider cuts, and that is what turns this
into a search — and then into a DP.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it as a tiling/segmentation question and say explicitly that all of `s` must be
   covered.
2. Immediately kill greedy out loud with a two-word counterexample. This is the fastest way to
   show you understand *why* the problem is not trivial.
3. Name the recursive formulation: pick where the first word ends, recurse on the rest.
4. Point out that the recursion's only parameter is an index — which is the entire reason
   memoization collapses it.
5. Read the constraint `wordDict[i].length <= 20` aloud and say what you plan to do with it.

Something you could actually say:

> "So I need to cut `s` into pieces where every piece is in the dictionary, covering the whole
> string, and words can repeat. First thing: greedy won't work. If the dictionary is
> `['aaaa','aaa','ab']` and the string is `'aaaab'`, taking the longest match `'aaaa'` leaves
> `'b'` and I'm stuck, but `'aaa' + 'ab'` works fine — so a cut that looks good locally can be
> wrong globally, which means I need to try alternatives.
>
> The recursive shape is: choose where the first word ends; if that prefix is a dictionary
> word, solve the same problem for the remaining suffix. That's exponential on its own, but
> notice the recursive call only depends on one number — the starting index. There are only
> 301 possible starting indices, so almost all of those exponentially many calls are duplicates.
> That's a memoisation, and I'd rather write it bottom-up as a DP over prefixes.
>
> One more thing from the constraints: every dictionary word is at most 20 characters. So a
> word ending at position `i` can only start in the last 20 positions. That turns the inner
> loop from 'all previous positions' into 'the last 20 positions'."

---

# 3. Clarifying Questions

- Do I have to use every dictionary word, or just some of them? (Just some — but it is worth
  confirming, because "use them all" is a completely different, much harder problem.)
- Can `s` be empty? (Constraints say `len(s) >= 1`, so no. But I still want `reachable[0]` to
  mean "the empty prefix is trivially segmentable", which is the base case.)
- Do I need to return the actual segmentation, or just whether one exists? (Just the boolean —
  this decides whether I need back-pointers.)
- Can the dictionary contain a word longer than `s`? (Nothing forbids it. Worth asking because
  it is exactly the input that breaks a sloppy window computation — see section 16.)
- Are there duplicates in the dictionary? (Constraints say all unique, so a `set` loses
  nothing.)
- Case sensitivity / non-letter characters? (All lowercase English letters, so no
  normalisation needed — but it is the right question for a real system.)

**Which constraints decide the algorithm:** `len(s) <= 300` is small enough that even an
`O(n³)` solution (about `2.7 × 10^7`) would pass, so the interviewer is not testing raw speed
— they are testing whether you can *find* the DP and *state* its cost honestly. The genuinely
useful constraint is `len(wordDict[i]) <= 20`: a hard cap on word length means the transition
window at each position has constant width `L = 20`, which is what takes the solution from
`O(n²)` transitions down to `O(n · L)`. And `len(wordDict) <= 1000` matters for the *choice* of
inner loop: iterating over 1000 dictionary words at each position is 50× more work than
iterating over 20 possible word lengths, so I iterate over lengths.

---

# 4. What Should I Notice?

### "can be segmented into a sequence of dictionary words"

The structure is **self-similar**: `s` splits iff some prefix of `s` is a word *and* the
remaining suffix splits the same way. A problem whose solution is defined in terms of the same
problem on a smaller input is a recursion; the only question is whether the recursion has few
enough distinct inputs to memoise. Here it does, spectacularly.

### The recursive call takes only an index

This is the observation the whole solution hangs on, and it is easy to skate past. Whether the
suffix `s[i:]` can be segmented **does not depend on how `s[:i]` was segmented**. Two different
ways of chopping up the prefix lead to *identical* remaining subproblems. So the state space is
`{0, 1, …, n}` — at most 301 states — even though the number of ways to reach those states is
exponential. Exponentially many paths through polynomially many states is the signature of a
DP.

### "the same word may be reused multiple times"

If reuse were forbidden, the state would have to record *which* words were already spent, and
with up to 1000 words that is `2^1000` states — hopeless (and the problem becomes NP-hard in
general). Reuse being free is precisely what keeps the state a single integer. When a statement
goes out of its way to permit reuse, it is telling you the state is small.

### "1 <= wordDict[i].length <= 20"

Constraints do not bound irrelevant quantities. A cap on *word* length is a cap on the
**transition width**: a word that ends at position `end` must begin at some
`start >= end - 20`. Everything further back is unreachable in one step and does not need
testing. Recognising that a bounded parameter is really a bounded window is a transferable
skill — the same reading turns "coins have value ≤ C" or "jump length ≤ K" into a bounded DP
transition.

### Only lowercase letters, dictionary given up front

A fixed 26-letter alphabet and a static dictionary is exactly the setting where a **Trie**
pays: it lets you walk `s` forward one character at a time and discover *all* dictionary words
starting at a position in a single pass, without building or hashing any substrings at all.
That is section 21.

### A useful reframing: this is reachability on a line

Put nodes `0 … n` on a line, one per gap between characters. Draw a directed edge `i → j`
whenever `s[i:j]` is a dictionary word. Then the question "can `s` be segmented?" is exactly
"is node `n` reachable from node 0?" in a DAG where every edge goes forward by at most `L`.
Reachability in a DAG processed in topological order (left to right) *is* the DP. This framing
is worth carrying, because it immediately tells you the answer is a single left-to-right sweep
and it explains why a BFS over positions is an equally valid implementation.

---

# 5. Brute-Force Approach

## Intuition

Ask the question literally. Standing at position `start`, try every possible place the first
word could end. If `s[start:end]` is in the dictionary, recursively ask whether the rest,
`s[end:]`, can be segmented. If any choice works, the answer is `True`. If we have consumed the
whole string (`start == n`), we have succeeded.

No cleverness, no memory — just the definition turned into code.

## Algorithm

1. Put the dictionary in a `set` so that membership is a single hash lookup rather than a scan.
2. Define `can_split(start)`:
   - If `start == len(s)`, return `True` — nothing left, so the split succeeded.
   - For each `end` from `start + 1` up to `len(s)`:
     - If `s[start:end]` is in the set **and** `can_split(end)` is `True`, return `True`.
   - Return `False` — no first-word choice worked.
3. Return `can_split(0)`.

## Python Code

```python
from typing import List


class SolutionBrute:
    def wordBreak(self, s: str, wordDict: List[str]) -> bool:
        words = set(wordDict)
        n = len(s)

        def can_split(start: int) -> bool:
            if start == n:
                return True
            for end in range(start + 1, n + 1):
                if s[start:end] in words and can_split(end):
                    return True
            return False

        return can_split(0)
```

## Time Complexity

Let `n = len(s)`. Ignore the dictionary lookups for a moment and count calls. `can_split(start)`
branches into calls at `start+1, start+2, …, n`, so the number of leaves `T(n)` of the
recursion tree satisfies

`T(n) = T(n-1) + T(n-2) + … + T(0)`, with `T(0) = 1`,

which solves to `T(n) = 2^(n-1)`. That count is exactly the number of ordered ways to write `n`
as a sum of positive parts — the number of compositions of `n` — and it is what the recursion
enumerates when every prefix happens to be a dictionary word. Each call also builds up to `n`
substrings of length up to `n`, adding a factor of `n²` of character work per call, so the
honest bound is **O(n² · 2^n)** worst case.

A realistic adversarial input caps parts at length 20 rather than `n`, which lowers the base
slightly but not usefully: with `s = "a"*300 + "b"` and
`wordDict = ["a", "aa", …, "aaaaaaaaaa"]` the number of explored compositions grows like
`1.999^n`, and every one of them ends in failure on the trailing `"b"`. For `n = 300` that is
on the order of `10^90` calls.

## Space Complexity

**O(n)** for the recursion stack: the depth is at most `n + 1` because each nested call
strictly increases `start`. Plus `O(W)` for the set, where `W` is the total number of
characters across all dictionary words. Note that at `n = 300` the depth (301) is under
Python's default recursion limit of 1000, so this version fails by *timing out*, not by
crashing — which makes it more insidious, not less.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste: **the same suffix is re-solved over and over from scratch.**

Take `s = "aaaa…"` with `"a"` and `"aa"` in the dictionary. `can_split(4)` is reached from
`can_split(0)` by the cut sequences `1+1+1+1`, `1+1+2`, `1+2+1`, `2+1+1`, and `2+2` — five
different call paths, five identical computations of the identical question "can `s[4:]` be
segmented?". At position `i` the number of distinct paths that arrive there is itself
exponential in `i`, and every single one of them re-runs the whole subtree below.

Meanwhile the number of *distinct questions* being asked is only `n + 1`. We are performing
`2^n` work to answer 301 questions. That gap is the entire problem, and closing it is the
entire solution.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two separate repetitions, and it is worth separating them because they get fixed by two
different ideas.

**Repetition 1 — duplicate subproblems.** `can_split(i)` is reached once for every distinct way
of segmenting `s[:i]`, and that count is exponential, while the *answer* is one bit that never
changes. The explosion is easiest to see on a *failing* input, since a success returns early:
for `s = "a"*20 + "b"` with `wordDict = ["a", "aa"]`, the recursion makes **28 656 calls to
answer 21 distinct questions** — I counted them. The call count grows by a factor of the golden
ratio per extra character (the number of ways to compose `n` from parts of size 1 and 2 is
`Fib(n+1)`), so at the constraint ceiling `n = 300` it is on the order of `10^63`.

**Repetition 2 — hopeless transitions.** Even after fixing repetition 1, each state `start`
loops over every `end` up to `n` — up to 300 candidate cuts. But a dictionary word is at most 20
characters, so at least 280 of those 300 candidates are substrings that *cannot possibly* be in
the dictionary. Worse, in Python each of those doomed candidates still costs a slice: building
`s[start:end]` copies `end - start` characters and then hashes them, so testing a hopeless
250-character candidate costs 250 character operations to learn nothing.

## What information do I wish I had?

For repetition 1:

> "The first time I work out whether the suffix starting at `i` can be segmented, I wish I
> could write that bit down somewhere and never recompute it."

That is memoisation, and it works here *only because of the observation in section 4*: the
answer for position `i` is independent of the history that led to `i`. If the answer depended
on which words had already been consumed, caching on `i` alone would be flat-out wrong. Saying
this out loud — "the state is memoisable because the future does not depend on the past, only
on the position" — is the difference between reciting a technique and justifying it.

For repetition 2:

> "When I'm looking for a word that ends at position `end`, I wish I only had to consider start
> positions that could actually host a word."

And I know exactly which those are: `max_len = max(len(w) for w in wordDict) <= 20`, so
`start` must lie in `[end - max_len, end)`. That is a **bounded transition window** — the same
idea as a sliding window, applied to DP transitions rather than to a subarray.

## What data structure or technique provides that?

- **A boolean array `reachable` of length `n + 1`**, indexed by position, replacing the memo
  dictionary. Once you notice that `reachable[end]` only ever reads `reachable[start]` for
  `start < end`, the recursion can be flipped to a bottom-up left-to-right sweep with no
  recursion at all — no stack, no cache-miss overhead, and no risk of depth problems if `n`
  ever grows.
- **A `set` of the dictionary** for O(1)-expected membership, rather than the raw list. This is
  not a micro-optimisation: `substring in wordDict` on a *list* compares the substring against
  up to 1000 stored words, each comparison up to 20 characters — `O(m · L)` per test instead of
  `O(L)`. Getting this wrong silently multiplies the runtime by 1000.
- **`max_len`, computed once**, to clamp the inner loop. Computing it inside the loop would
  reintroduce an `O(m)` factor per position for no reason.

I choose to index by **prefixes** (`reachable[i]` = "`s[:i]` is segmentable") rather than
suffixes. Both work and are mirror images. Prefixes read more naturally in a left-to-right
sweep, they make the base case `reachable[0] = True` ("the empty string is trivially split"),
and they match the reachability-on-a-line picture from section 4, where you are marching a
frontier rightwards.

## What complexity does that remove?

- Memoising alone collapses `O(n² · 2^n)` to `O(n³)`: `n + 1` states × up to `n` transitions ×
  up to `n` characters per substring slice-and-hash. At `n = 300` that is roughly `2.7 × 10^7` —
  already fast enough to be accepted, which is worth knowing but is not the answer to give.
- Adding the `max_len` window drops the transition count per state from `n` to `L`, and it also
  drops the cost of each transition from `O(n)` to `O(L)`, because we never construct a
  substring longer than `L`. That is `O(n³) → O(n · L²)`.

At `n = 300, L = 20`: `2.7 × 10^7` character operations become about `1.2 × 10^5`. And the
exponential version's `10^90` is not in the same universe as either.

---

# 7. Optimal Approach

## Core Idea

Sweep positions `1 … n` left to right, maintaining one boolean per position:

> `reachable[i]` is `True` exactly when `s[:i]` — the first `i` characters — can be split
> entirely into dictionary words.

Seed `reachable[0] = True`, because the empty prefix needs zero words and "zero words" is a
valid (vacuous) split of nothing. Then for each `end`, look back at most `max_len` characters:
if some `start` in that window has `reachable[start]` true and `s[start:end]` is a dictionary
word, then `s[:end]` splits as (a valid split of `s[:start]`) followed by that word, so mark
`reachable[end]` and stop looking. The answer is `reachable[n]`.

## Why This Works

Every valid segmentation of `s[:end]` has a **last word**. That word occupies `s[start:end]`
for some `start`, and what precedes it is a valid segmentation of `s[:start]`. So

`reachable[end] = OR over start of ( reachable[start] AND s[start:end] ∈ dictionary )`

is not a heuristic — it is a complete case analysis over the only thing that can vary (where
the final word begins). Restricting `start` to `[end - max_len, end)` loses nothing, because a
`start` outside that range would make `s[start:end]` longer than the longest dictionary word,
so the membership test would fail anyway.

Because the recurrence for `end` reads only indices strictly smaller than `end`, processing
`end` in increasing order guarantees every value it reads is already final. That is exactly the
topological order of the DAG from section 4 — positions on a line, all edges pointing forward.

## Invariant

**At the moment the loop body for a given `end` begins, `reachable[i]` holds its final, correct
value for every `i < end`, and `reachable[j]` is still `False` for every `j >= end`.**

Three things follow from it:

- The inner loop only ever consults finalised entries, so no value is read before it is decided.
- `reachable[end]` is set at most once, and the `break` after setting it is safe: the array is a
  boolean OR, so the first witness is as good as any other. (If we needed to *count* the number
  of segmentations, the `break` would be wrong — the difference is worth noticing.)
- The final answer sits at index `n`, not `n - 1`, because index `i` refers to a **length**, not
  to a character.

---

# 8. Step-by-Step Optimal Algorithm

1. Build `words = set(wordDict)` so membership costs one hash of the candidate substring.
2. Compute `max_len = max(len(word) for word in words)` — once, before the loop.
3. Let `n = len(s)` and allocate `reachable = [False] * (n + 1)`.
4. Set `reachable[0] = True` (the empty prefix is segmentable by definition).
5. For `end` from `1` to `n` inclusive:
   1. For `start` from `max(0, end - max_len)` up to `end - 1`:
      - If `reachable[start]` is `False`, skip — there is no way to arrive at `start` in the
        first place, so no word starting there can help.
      - Otherwise test `s[start:end] in words`. On a hit, set `reachable[end] = True` and
        `break` out of the inner loop.
6. Return `reachable[n]`.

The `max(0, …)` in step 5.1 is not decoration — see section 16 for the specific input that
turns its absence into a crash.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def wordBreak(self, s: str, wordDict: List[str]) -> bool:
        words = set(wordDict)
        max_len = max(len(word) for word in words)
        n = len(s)

        # reachable[i] == True  <=>  s[:i] splits cleanly into dictionary words.
        reachable = [False] * (n + 1)
        reachable[0] = True

        for end in range(1, n + 1):
            # The last word ending at `end` is at most max_len characters long,
            # so only those start positions can matter.
            for start in range(max(0, end - max_len), end):
                if reachable[start] and s[start:end] in words:
                    reachable[end] = True
                    break

        return reachable[n]
```

---

# 10. Optimal Complexity

Notation: `n = len(s)`, `m = len(wordDict)`, `L = max word length` (≤ 20 here), and
`W = Σ len(word)` the total characters in the dictionary.

## Time Complexity

- **Building the set:** hashing a word of length `ℓ` costs `O(ℓ)`, so inserting all of them is
  `O(W)`, bounded by `m · L = 20 000`.
- **Computing `max_len`:** `O(m)`.
- **The double loop:** the outer loop runs `n` times. The inner loop runs
  `min(end, max_len) <= L` times, so there are at most `n · L` iterations. Each iteration does
  one O(1) array read; when that read is `True` it also builds the slice `s[start:end]`
  (copying `end - start <= L` characters) and hashes it (another `O(L)`), then compares against
  at most a couple of colliding entries. So each iteration is `O(L)` worst case.

Total: **O(W + n · L²)**. With `n = 300` and `L = 20` that is about `1.2 × 10^5` character
operations — microseconds.

Be precise about this in an interview rather than reciting a slogan. The number people usually
say is "`O(n · L)` substring lookups" or just "`O(n²)`", and both quietly assume that slicing
and hashing a substring is free. In Python neither is: `s[start:end]` allocates and copies, and
hashing a `str` walks its characters. Saying "`n · L` candidate substrings, each costing `O(L)`
to build and hash, so `O(n · L²)`" is the accurate version, and it is the version that explains
why the Trie variant in section 21 is genuinely better rather than merely different.

**Why iterate over lengths rather than over the dictionary.** The other natural inner loop is
"for each word in `wordDict`, does it end here?", which costs `O(n · m · L)` — at these
constraints `300 × 1000 × 20 = 6 × 10^6`, fifty times more work. The rule of thumb: loop over
whichever of `L` and `m` is smaller. Here `L = 20 < m = 1000`, so lengths win; with a
three-word dictionary of 200-character words, the dictionary loop would win.

## Space Complexity

**O(n + W)**. The `reachable` array is `n + 1` booleans; the set holds every dictionary word,
`O(W)` characters. No recursion, so no stack. If you wrote the memoised top-down version
instead, add `O(n)` of call stack — fine at `n = 300`, but a reason to prefer the iterative
form if `n` could grow.

---

# 11. Why Is This Optimal?

It is the standard interview-optimal solution, and I would not claim more than that.

The defensible lower bound is weak: any correct algorithm must read essentially all of `s` (an
adversary can flip an unexamined character to change the answer) and must read every dictionary
word at least once, giving **Ω(n + W)**. Our bound is `O(W + n · L²)`, so there is a gap of
`L²`.

Part of that gap is genuinely closable. The Trie version in section 21 removes all substring
construction and hashing: it walks `s` one character at a time through the trie, so the cost
becomes `O(W + n · L)` **character comparisons** — a factor of `L` better, and the version I
would reach for if `n` were `10^6` instead of `300`. Aho–Corasick can report all dictionary
occurrences in `O(n + W + occurrences)`, but the number of occurrences here is itself up to
`n · L`, so it does not asymptotically beat the trie walk for this particular task.

Whether `Θ(n + W)` is reachable in general I would not assert. What I *would* say: `O(n · L)`
is the right target, the hash-set DP reaches `O(n · L²)` with far less code, and at
`n = 300` the difference is irrelevant — so the hash version is the correct thing to write
first and the trie is the correct thing to offer when asked to scale.

---

# 12. Correctness Reasoning

**The recurrence is exhaustive.** Fix `end`. If `s[:end]` has any valid segmentation at all,
that segmentation has a last word `w`, occupying `s[start:end]` where `start = end - len(w)`.
Then `w ∈ dictionary` and the words before it form a valid segmentation of `s[:start]`, so
`reachable[start]` is true (by induction on `end`, since `start < end`). Because
`len(w) <= max_len`, this `start` lies inside the scanned window `[end - max_len, end)`, so the
inner loop reaches it and sets `reachable[end]`. Nothing valid can be missed.

**The recurrence is sound.** Conversely, `reachable[end]` is set only when the loop has found a
`start` with `reachable[start]` true and `s[start:end]` in the dictionary. Unfolding
`reachable[start]` inductively gives an actual list of dictionary words whose concatenation is
`s[:start]`; appending `s[start:end]` gives one whose concatenation is `s[:end]`. So a true
flag always corresponds to a real segmentation.

**The base case is right.** `reachable[0] = True` encodes "the empty prefix is segmented by the
empty list of words". It is not a hack: without it the recurrence has no ground truth and every
entry stays `False`. Note it also correctly makes the whole-string-is-one-word case work —
`reachable[n]` is then set directly from `reachable[0]`.

**The evaluation order is valid.** `reachable[end]` depends only on `reachable[start]` with
`start < end`, and `end` is processed in increasing order, so every dependency is final when
read. That is a topological order of the position-DAG from section 4.

**The `break` is safe.** `reachable[end]` is a disjunction; once one disjunct is true the value
is determined and further witnesses cannot change it. (This is exactly the step that becomes
invalid if the problem is changed to counting segmentations or to minimising word count.)

**It terminates.** Two nested bounded `for` loops with no back-jumps: at most `n · (L + 1)`
iterations.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, single character | `s = "a"`, `wordDict = ["a"]` | Loop bounds that never reach `end = n`; returning `reachable[n-1]` | `end = 1`, `start = 0`, `reachable[0]` is true, `"a"` hits → returns `reachable[1]` |
| The whole string is one word | `s = "abcd"`, `["abcd"]` | Assuming at least two pieces are needed | `end = 4` reads `reachable[0]`, slices `"abcd"`, hits |
| Dictionary word longer than `s` | `s = "ab"`, `["abcdef"]` | `range(end - max_len, end)` goes negative → `IndexError` or a silent wrap-around read | `max(0, end - max_len)` clamps the window to `0` |
| Greedy-longest trap | `s = "aaaab"`, `["aaaa","aaa","ab"]` | A longest-match-first greedy returns `False` | The DP tries every start in the window, so `reachable[3]` via `"aaa"` survives and `"ab"` completes it |
| Greedy-shortest trap | `s = "aab"`, `["a","aab"]` | A shortest-match-first greedy returns `False` | `reachable[3]` is set from `reachable[0]` using the 3-letter word directly |
| Answer is `False` with many near misses | `s = "catsandog"`, `["cats","dog","sand","and","cat"]` | Returning `True` because dictionary words merely *appear* in `s` (`"dog"` is in the dictionary and `"og"` is in `s`) | Only positions reachable from 0 are ever extended; the frontier stalls at index 7 and never produces `reachable[9]` |
| Heavy reuse of one word | `s = "a"*300`, `["a"]` | Treating each dictionary word as usable once | Nothing in the DP tracks usage; `reachable[i]` chains straight through |
| Long run then a mismatch (the TLE shape) | `s = "a"*300 + "b"`, `["a","aa",…,"a"*10]` | Plain recursion explores ~`2^300` compositions | Each position is decided once; `301 × 20` window tests total, answer `False` |

---

# 14. Dry Run the Optimal Solution

`s = "leetcode"`, `wordDict = ["leet", "code"]` → `words = {"leet","code"}`, `max_len = 4`,
`n = 8`. Start with `reachable = [T, F, F, F, F, F, F, F, F]`.

| end | window `[max(0,end−4), end)` | starts with `reachable[start]` true | substring tested | hit? | `reachable[end]` |
| --- | ---------------------------- | ----------------------------------- | ---------------- | ---- | ---------------- |
| 1 | 0 | 0 | `"l"` | no | F |
| 2 | 0–1 | 0 | `"le"` | no | F |
| 3 | 0–2 | 0 | `"lee"` | no | F |
| 4 | 0–3 | 0 | `"leet"` | **yes** | **T** |
| 5 | 1–4 | 4 | `"c"` | no | F |
| 6 | 2–5 | 4 | `"co"` | no | F |
| 7 | 3–6 | 4 | `"cod"` | no | F |
| 8 | 4–7 | 4 | `"code"` | **yes** | **T** |

Return `reachable[8] = True`. ✓

Notice how few substrings were actually built: at `end = 5..8` only `start = 4` had a true flag,
so the other three window entries were rejected by an O(1) boolean read without any slicing.
That is the `if reachable[start] and …` short-circuit earning its keep.

**Contrast — `s = "catsandog"`, `["cats","dog","sand","and","cat"]`,** `max_len = 4`. The true
positions come out as `{0, 3, 4, 7}`: 3 via `"cat"`, 4 via `"cats"`, and 7 via **both**
`"cat"+"sand"` and `"cats"+"and"`. Position 8 is *not* reachable — `s[:8] = "catsando"` and none
of `"ando"`, `"ndo"`, `"do"`, `"o"` is a word. So at `end = 9` the window is `5..8`, the only
true entry inside it is 7, the single candidate is `s[7:9] = "og"`, and that is not a word:
`reachable[9]` stays `False` → answer `False`. ✓

Two things worth taking from that trace. First, positions 3 and 4 are *both* reachable by
different first words, and the DP keeps both alive — a greedy walker commits to one and never
sees the other. Second, those two routes **converge** at position 7, which is precisely the
shared subproblem that the exponential recursion would have solved twice.

---

# 15. How I Would Explain This While Coding

> "I'll keep one boolean per position in the string, `reachable[i]`, meaning 'the first `i`
> characters can be fully split into dictionary words'. Position 0 is true for free — the empty
> prefix needs no words.
>
> Then I sweep left to right. For each end position, I ask: is there a dictionary word that
> *ends* here, and did I already know how to reach where that word *starts*? Those are the only
> two things that matter, and both are cheap: the second is one array lookup, the first is one
> set lookup.
>
> The window is the constraint doing work for me. Dictionary words are at most 20 characters,
> so a word ending at `end` starts no earlier than `end - 20`. I clamp with `max(0, ...)`
> because early on that would go negative, and in Python a negative index silently reads from
> the wrong end of the list rather than erroring — or crashes outright if the dictionary has a
> word longer than the string.
>
> I also check `reachable[start]` *before* slicing, not after. If I can't get to `start` in the
> first place, whatever word starts there is irrelevant, and skipping the slice saves me
> building a string I'd throw away.
>
> The answer is `reachable[n]`, index `n` not `n-1`, because these indices are lengths, not
> character positions. Time is `n` positions times a 20-wide window times the cost of hashing a
> 20-character slice; space is the boolean array plus the set."

---

# 16. How I Should Code It in an Interview

1. Convert `wordDict` to a `set` on the first line and say why: `in` on a list is `O(m · L)`,
   on a set it is one hash. Claiming `O(n · L²)` while doing list membership would be a factor
   of 1000 lie.
2. Compute `max_len` **once**, outside both loops.
3. Allocate `n + 1` booleans, not `n`. Say out loud that index `i` means "length `i`", so
   valid indices run `0 … n` and the answer is at `n`.
4. **Set `reachable[0] = True` before the loop.** Forget it and every entry stays `False` and
   the function always returns `False` — a bug that passes zero tests but is easy to leave out
   when you are focused on the recurrence.
5. **Write the window as `range(max(0, end - max_len), end)`.** Dropping the `max(0, …)` is the
   nastiest trap in this problem *in Python specifically*, because there is no bounds error to
   warn you: `range(-3, 2)` happily yields `-3, -2, -1, 0, 1`, and `reachable[-3]` reads the
   third entry from the *end* of the array. On `s = "ab"` with a 6-letter dictionary word it
   goes further out of range and raises `IndexError` — I checked. In C++ this would be an
   obvious crash; in Python it can be a silent wrong answer.
6. **Order of operations inside the inner loop: test `reachable[start]` first, then slice.**
   `if reachable[start] and s[start:end] in words` short-circuits, so unreachable starts cost
   one array read instead of a string copy plus a hash. Writing the conjunction the other way
   round is still correct but does strictly more work, and an interviewer who is watching for
   it will notice.
7. `break` out of the inner loop the moment you set `reachable[end]` — and be able to say why
   it is safe (a disjunction needs only one witness) and when it would *not* be (counting or
   minimising).
8. Return `reachable[n]`. Say the index out loud before you type it; `reachable[n-1]` is the
   single most common off-by-one here and it silently answers a different question ("can
   `s` minus its last character be split?").

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "leetcode", wordDict = ["leet","code"]
Expected: True
The happy path with two distinct words. Catches an off-by-one that returns reachable[n-1]
(which would be False here, since "leetcod" is not splittable).
```

```text
s = "applepenapple", wordDict = ["apple","pen"]
Expected: True
Word reuse. Catches any implementation that consumes dictionary entries, e.g. removing a word
from the set once it has been matched.
```

```text
s = "catsandog", wordDict = ["cats","dog","sand","and","cat"]
Expected: False
The classic false case: two different first words ("cat" and "cats") both lead somewhere, both
converge at index 7, and then the frontier dies. Catches "do the dictionary words appear in s?"
reasoning, and catches greedy walkers that commit to one route and never explore the other.
```

```text
s = "aaaab", wordDict = ["aaaa","aaa","ab"]
Expected: True
Greedy-longest fails here (takes "aaaa", strands "b"). Catches a longest-match-first solution.
The mirror case s = "aab", wordDict = ["a","aab"] catches shortest-match-first.
```

```text
s = "ab", wordDict = ["abcdef"]
Expected: False
A dictionary word longer than the entire string. Catches a missing max(0, end - max_len):
without it this raises IndexError rather than returning False.
```

```text
s = "a"*300 + "b", wordDict = ["a","aa","aaa","aaaa","aaaaa","aaaaaa","aaaaaaa","aaaaaaaa","aaaaaaaaa","aaaaaaaaaa"]
Expected: False, and it must return essentially instantly
Maximum-length input engineered so that every prefix except the last character is splittable.
Catches un-memoised recursion (which explores ~2^300 compositions) and catches a regex-based
"solution", which backtracks catastrophically on exactly this shape.
```

---

# 18. Common Interview Mistakes

- **Reaching for greedy.** Both directions are wrong, and you should have a counterexample
  ready for each: longest-first dies on `"aaaab" / ["aaaa","aaa","ab"]`, shortest-first dies on
  `"aab" / ["a","aab"]`. Offering the counterexample unprompted is a much stronger move than
  waiting to be corrected.
- **Writing the plain recursion and stopping there.** It is the right *first* step and the
  wrong *final* answer; at `n = 300` it does not finish. Crucially it does not crash either —
  recursion depth stays under 301 — so "it didn't blow the stack" is not evidence it works.
- **Memoising on the wrong key.** Caching on `(start, something-about-words-used)` throws away
  the whole benefit. The point is that the key is `start` *alone*, and being able to justify
  that is the insight being tested.
- **Leaving `wordDict` as a list.** `substring in wordDict` scans up to 1000 words comparing up
  to 20 characters each. The code looks identical; the runtime is 1000× worse and your stated
  complexity becomes false.
- **Forgetting `reachable[0] = True`.** Returns `False` for every input.
- **Returning `reachable[n-1]`** — or allocating only `n` slots. The array is indexed by
  *length*, so it needs `n + 1` entries.
- **Dropping `max(0, …)` from the window bound.** In Python this is either an `IndexError`
  (when a dictionary word is longer than `s`) or a silent read from the wrong end of the array.
  Neither failure mode is loud.
- **Recomputing `max_len` inside the loop**, quietly adding an `O(m)` factor per position.
- **Solving Word Break II by accident** — building and returning all the sentences. The output
  alone can be exponential (`s = "a"*n`, `wordDict = ["a","aa"]` has Fibonacci-many
  segmentations), so you would turn a linear-ish problem into an exponential one for a boolean
  answer.
- **Trying a regex** such as `re.fullmatch("(?:leet|code)+", s)`. It is correct in principle and
  a trap in practice: on `"a"*n + "b"` with alternatives `a|aa|aaa` the backtracking engine
  explores the same exponential space as the naive recursion — measurably tripling in time for
  every two extra characters. It also signals that you skipped the reasoning the question is
  actually about.

---

# 19. Pattern Recognition

## Main Pattern

**1-D dynamic programming over prefixes of a string** — `dp[i]` describes the first `i`
characters, transitions look back over a bounded window, and the answer is `dp[n]`. Equivalently
(and often more usefully): **forward reachability along a line of `n + 1` positions**, where an
edge `i → j` exists iff `s[i:j]` is a dictionary word.

## What clues should make me think of it?

- The object must be **partitioned into contiguous pieces**, and each piece is validated by a
  local test. "Segment", "split", "cut", "partition into substrings" — all the same shape.
- A greedy cut can be **locally fine but globally fatal**, which means you must be able to
  reconsider; but the number of distinct positions you can be *at* is small.
- The recursive subproblem depends only on **where you are**, not on how you got there. That is
  the memoisability test, and it is the one to actually verify rather than assume.
- A constraint bounding **piece size** (`word length ≤ 20`, `coin value ≤ C`, `jump ≤ K`) is a
  hint that the transition window is constant-width, not `O(n)`.
- Answer is a **boolean or a count or a min**, not an enumeration. Enumeration means the output
  itself can be exponential and a different technique applies.

## When should I NOT use this pattern?

- When pieces may **overlap** or need not cover the whole input. Then it is a matching/search
  problem (Aho–Corasick, suffix automaton), not a tiling DP.
- When the validity of a piece depends on **which pieces were used earlier** — for example if
  each dictionary word could be used at most once. The state stops being a single index and the
  problem becomes exponential (see section 20).
- When you must **enumerate all segmentations**. The DP still helps as a feasibility filter,
  but the enumeration itself is output-bound and needs backtracking with pruning.
- When the string is enormous and the dictionary is tiny and structured — then string-matching
  automata beat a per-position DP scan.

## Related pattern

*Coin Change* is the same recurrence with a different alphabet: `dp[amount]` reachable from
`dp[amount - coin]` for each coin, exactly as `reachable[end]` comes from `reachable[start]` for
each word length. *Palindrome Partitioning II* is the same prefix DP with "is this piece a
palindrome?" replacing "is this piece a word", and it shows what happens when the piece test is
`O(L)` rather than `O(1)` — you precompute it. The direct sequel, *Word Break II*, keeps this DP
as a feasibility oracle and layers backtracking on top so that no dead branch is ever explored.

---

# 20. Interview Follow-Ups

**"Now return one valid segmentation, not just `True`."**
Add `cut = [-1] * (n + 1)` and record `cut[end] = start` at the moment you set
`reachable[end]`. If `reachable[n]` is true, walk backwards from `n` via `cut`, collecting
`s[cut[i]:i]`, then reverse. Same `O(n · L²)` time, `O(n)` extra space.

**"Now return *all* valid segmentations."**
That is *Word Break II*. Run this boolean DP first, then backtrack from position 0 but only
step into positions from which the end is still reachable — which requires the *suffix*-indexed
version of the DP as the pruning oracle. Without the oracle you re-explore the exponential dead
ends; with it, every branch you enter leads to at least one real answer, so the cost becomes
`O(n · L² + total output size)`. The output alone can be exponential: `s = "a"*n` with
`["a","aa"]` has `Fib(n+1)` distinct segmentations.

**"Minimum number of words instead of a boolean?"**
Replace the boolean with an integer: `best[end] = min(best[start] + 1)` over the same window,
initialised to `+inf` with `best[0] = 0`. Identical structure, identical complexity. Note the
`break` must go — with a minimum you have to examine every candidate, not just the first.

**"The dictionary has a million words and `s` is a million characters."**
Drop the hash-set entirely and use the **Trie** walk from section 21 — `O(W + n · L)`
character comparisons, with no substring allocation. If words can be very long, Aho–Corasick
gives `O(n + W + occurrences)`. Either way, memory becomes the binding constraint and you would
compress the trie (double-array or DAWG).

**"What if each dictionary word may be used at most once?"**
This is a genuinely different problem. The state must record which words are spent, so it is
`(position, subset)`, and with up to 1000 words that is hopeless — the general version is
NP-hard. If the dictionary were capped at ~20 words you could do bitmask DP over
`(position, mask)` in `O(n · 2^m · L)`.

**"What if the split doesn't have to consume all of `s`?"**
Then the answer is trivially `True` whenever any dictionary word occurs anywhere in `s`, which
tells you how much of the problem's difficulty comes from the *exact cover* requirement.

**"Can you make it use less than `O(n)` space?"**
Not meaningfully. The window is `L` wide, so you only ever read the last `L` booleans — a
circular buffer of size `L + 1` works and gives `O(L + W)` auxiliary space. At `L = 20` that is
a cute trick but the `O(W)` dictionary dominates anyway, so it buys nothing real.

---

# 21. Alternative Optimal Approach

**Trie of the dictionary, walked forward from each reachable position.**

The hash-set DP pays `O(L)` per candidate to *build* a substring and `O(L)` to hash it, and it
does that up to `L` times per position — that is where the `L²` comes from. A trie removes both
costs: from a reachable position, walk `s` forward one character at a time, descending the
trie. Every time you land on a node marked end-of-word, the substring you just walked is a
dictionary word, so the position after it becomes reachable. You discover *all* words starting
at that position in a single left-to-right walk of at most `L` characters, with no allocation
and no hashing.

```python
from typing import List


class SolutionTrie:
    def wordBreak(self, s: str, wordDict: List[str]) -> bool:
        END = "$"
        root = {}
        for word in wordDict:
            node = root
            for ch in word:
                node = node.setdefault(ch, {})
            node[END] = True

        n = len(s)
        reachable = [False] * (n + 1)
        reachable[0] = True

        for start in range(n):
            if not reachable[start]:
                continue
            node = root
            for end in range(start, n):
                node = node.get(s[end])
                if node is None:
                    break
                if END in node:
                    reachable[end + 1] = True

        return reachable[n]
```

Note the orientation flip: this version pushes *forward* from reachable starts, where the DP
version pulls *backward* from each end. Both compute the same array; forward-pushing is what
lets the trie walk be shared across all the words that start at the same place.

- **Time:** `O(W)` to build the trie (one node insertion per dictionary character), plus at
  most `L` character steps for each of at most `n` reachable start positions —
  **`O(W + n · L)`**. The inner `break` fires as soon as the walked prefix leaves the trie,
  which in practice is far sooner than `L`.
- **Space:** `O(W)` trie nodes (a `dict` per node, so a large constant factor in Python) plus
  `O(n)` for `reachable`.

**Which to write in an interview.** The hash-set version, first, every time: it is eight lines,
it is obviously correct, and at `n = 300` the `L²` factor is invisible. Offer the trie when
asked "what if the input were much bigger" or "can you avoid building all those substrings" —
it is the honest answer to both. The one place the trie clearly wins on its own merits is when
the dictionary is huge and highly prefix-shared, where the trie is also smaller in memory than
the set of full strings.

A third framing worth mentioning but not writing out: run a **BFS over positions** `0 … n` with
a visited array, expanding position `i` to every `j` such that `s[i:j]` is a word. It is
literally the same graph from section 4 explored in a different order, has the same complexity,
and is a good thing to say out loud because it shows you see the DP as reachability rather than
as a formula to memorise.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** 1-D DP over prefixes / forward reachability on positions `0 … n`
**Brute Force:** Recursion — try every end position for the first word, recurse on the suffix
**Brute Time:** `O(n² · 2^n)` — it enumerates compositions of `n`, i.e. every possible cut set
**Bottleneck:** The same suffix is re-solved along exponentially many different cut paths, even
though only `n + 1` distinct questions exist
**Key Insight:** Whether `s[i:]` can be split depends only on `i`, not on how `s[:i]` was split
— so the state is a single index; and since words are ≤ 20 chars, the last word ending at `i`
must start within the previous 20 positions
**Optimal Algorithm:** `reachable[0] = True`; for each `end`, scan `start` in
`[max(0, end - max_len), end)` and set `reachable[end]` if `reachable[start]` and
`s[start:end] ∈ set(wordDict)`; answer `reachable[n]`
**Optimal Time:** `O(W + n · L²)` — `n · L` candidate substrings, each `O(L)` to slice and hash
(`L ≤ 20`, so ~`10^5` operations at `n = 300`)
**Optimal Space:** `O(n + W)`
**Invariant:** When the loop reaches `end`, every `reachable[i]` with `i < end` is final and
every `reachable[j]` with `j >= end` is still `False`
**Main Edge Case:** A dictionary word longer than `s` (`s = "ab"`, `["abcdef"]`) — the window
lower bound must be clamped with `max(0, …)` or it goes negative
**Main Coding Trap:** Test `reachable[start]` **before** slicing, clamp the window with
`max(0, …)`, and return `reachable[n]` — not `reachable[n-1]`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` /
`.ipynb` / other implementation files. Searching by problem title, by the LeetCode slug
`word-break`, by the numeric id `139`, and by the snake-cased filename found nothing to compare
against.

If an implementation appears here later, five things are worth checking: (a) is `wordDict`
converted to a `set` rather than left as a list; (b) is `reachable[0]` initialised to `True`;
(c) is the inner window clamped with `max(0, end - max_len)`; (d) does it return the entry at
index `n` rather than `n - 1`; and (e) if it is the top-down form, is the memo keyed on the
start index *alone* — anything richer means the author did not spot the observation the problem
is testing.
