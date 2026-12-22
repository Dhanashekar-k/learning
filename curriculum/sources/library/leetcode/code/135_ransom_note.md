# Ransom Note

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/ransom-note
**Topics:** Hash Table, String, Counting
**Main Pattern:** Character counting — multiset containment with a bounded alphabet
**CSV Position:** 135
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given two lowercase strings. `magazine` is a **supply** of letters; `ransomNote` is a
**demand**. We cut individual letters out of the magazine to spell the note. Each physical
letter in the magazine can be cut out once. Return `True` if the note can be spelled, `False`
otherwise.

The details that decide the algorithm:

- **Order is irrelevant.** We are cutting letters out and rearranging them, not searching for a
  substring or a subsequence. `"abc"` and `"cba"` are the same demand. So this is a question
  about two **multisets** of letters, not about two strings.
- Formally the question is: *is the multiset of `ransomNote` contained in the multiset of
  `magazine`?* Equivalently: for every letter `c`, does `count(c, ransomNote) <= count(c,
  magazine)` hold?
- **"Each letter in `magazine` can only be used once"** is what makes counts, rather than
  membership, the right thing to track. If reuse were allowed the answer would just be
  `set(ransomNote) <= set(magazine)`.
- **Both strings are lowercase English letters**, so the alphabet has size 26 — a constant.
  That is why the space cost of this solution is O(1) rather than O(alphabet).
- Lengths up to `10^5` each, so anything quadratic is out.

There is no hidden difficulty here; the problem is a direct test of whether you reach for
counts rather than scans, and whether you get the **direction** of the comparison right — it
is the note that must fit inside the magazine, and that asymmetry is the one thing in this
problem people actually get backwards.

---

# 2. What Should I Say First in an Interview?

Restate it as a multiset question immediately — that reframing *is* the insight, and stating
it takes five seconds. Then confirm the alphabet, name the brute force, and move.

Something you could actually say:

> "Since I'm cutting letters out and rearranging them, order doesn't matter at all — this is
> really 'does the note's letter multiset fit inside the magazine's'. So for each of the 26
> letters I need the note's demand to be at most the magazine's supply.
> The brute force is: for each letter of the note, scan the magazine for an unused copy and
> mark it used — that's O(note × magazine), about 10¹⁰ here, so no.
> Instead I'll count the magazine once into a 26-entry table, then walk the note spending from
> that table, bailing out the moment a letter's count is already zero. That's one pass over
> each string, O(n + m) time, and O(1) space because the alphabet is fixed at 26.
> One cheap short-circuit first: if the note is longer than the magazine, it's impossible by
> pigeonhole, no matter which letters are involved."

---

# 3. Clarifying Questions

- Is the alphabet really just lowercase `a–z`, or should I handle arbitrary Unicode? (This
  decides between a 26-slot array and a hash map, and it decides whether "O(1) space" is
  honest.)
- Are spaces, punctuation or capitals possible, and if capitals are, is `'A'` interchangeable
  with `'a'`?
- Can either string be empty? (LeetCode says both have length ≥ 1, but an empty note should
  clearly be `True` and it is worth confirming the convention.)
- Will this be called many times against the **same** magazine? That changes the design: you
  would count the magazine once and reuse the table, making each query O(len(note)).

**Which constraints actually decide the algorithm:** lengths up to `10^5` on both sides kill
the O(n·m) scan-and-mark approach (10¹⁰ character comparisons). The fixed 26-letter alphabet
is what lets the counting table be a constant-size array and makes the space O(1) — with an
unbounded alphabet the same algorithm would be O(min(m, σ)) space. Nothing else in the
statement constrains the approach.

---

# 4. What Should I Notice?

### "Constructed by using the letters from `magazine`"

Letters, not substrings, not subsequences. The moment the answer is invariant to shuffling
either string, every position-based technique — two pointers, sliding window, KMP — is off the
table, and the only information that survives is **how many of each letter** there are.

### "Each letter in `magazine` can only be used once"

This is the difference between a **set** and a **count**. If a letter could be reused, `"aa"`
would be constructible from `"ab"`. It cannot, so the structure has to record multiplicity.
Any solution built on `set` or on `in` is wrong for this reason, and it is the failure that
`"aa"` / `"ab"` (official example 2) is specifically designed to catch.

### The demand/supply asymmetry

The condition is one-directional: `count(c, note) <= count(c, magazine)` for every `c`.
Nothing requires the magazine to be exhausted, and leftover letters are fine. So whichever
implementation you choose, it must ask "does the note run out of supply?" and never "does the
magazine have anything left over?". In `Counter` terms that means testing
`Counter(note) - Counter(magazine)` for emptiness; `Counter(magazine) - Counter(note)` is a
different question with a different answer, and — because `Counter` subtraction clips negative
results to zero — it fails silently rather than crashing.

### Lengths up to 10⁵, alphabet of size 26

`26 << 10^5`. Summarising a 100 000-character string into 26 numbers is an enormous
compression, and it is lossless *for this question*. Whenever the alphabet is tiny and order
does not matter, "compress to a frequency table" is the move.

### `len(ransomNote) > len(magazine)` settles it instantly

Pigeonhole: `len(note)` letters must be drawn from `len(magazine)` distinct physical letters,
so if the note is longer, it is impossible whatever the letters are. In Python `len()` on a
string is an O(1) field read, so this costs nothing and short-circuits an entire class of
inputs before any allocation happens.

---

# 5. Brute-Force Approach

## Intuition

Model the cutting literally. Keep the magazine as a mutable list of letters. For each letter
of the note, hunt through what remains for a matching letter, and physically remove it so it
cannot be used twice. If a hunt ever fails, the note is unspellable.

## Algorithm

1. Copy `magazine` into a list `remaining`.
2. For each `letter` in `ransomNote`:
3. &nbsp;&nbsp;Scan `remaining` from the left for the first position holding `letter`.
4. &nbsp;&nbsp;If there is none, return `False`.
5. &nbsp;&nbsp;Otherwise `pop` that position, consuming the letter.
6. If every letter of the note was matched, return `True`.

## Python Code

```python
class Solution:
    def canConstruct(self, ransomNote: str, magazine: str) -> bool:
        remaining = list(magazine)

        for letter in ransomNote:
            found = -1
            for position, candidate in enumerate(remaining):
                if candidate == letter:
                    found = position
                    break
            if found == -1:
                return False
            # Consume that physical letter so it cannot be reused.
            remaining.pop(found)

        return True
```

## Time Complexity

Let `n = len(ransomNote)` and `m = len(magazine)`. The outer loop runs up to `n` times. Each
iteration scans `remaining`, which holds up to `m` letters, so the scan is O(m); the `pop` then
shifts every element after the removed position, another O(m). Total **O(n · m)**. With both
at `10^5` that is `10^10` character comparisons — hours, not seconds.

The worst case is real, not theoretical: a note of `"z"*n` against a magazine of
`"a"*(m-n) + "z"*n` makes every single scan walk almost the whole list.

## Space Complexity

**O(m)** for the mutable copy of the magazine. (The copy is what allows the "consume it"
semantics; without it you would need a parallel array of used-flags, which costs the same.)

## Why This Approach Is Too Slow / Not Ideal

The wasted work has a precise shape: **the same prefix of the magazine is re-examined once per
note letter.** If the note is `"zzzz…"` and the magazine begins with thousands of `a`s, every
single hunt walks past that same block of `a`s again, learning nothing it did not already
learn on the previous hunt. The algorithm is answering "is there a spare `z` left?" `n`
separate times, from scratch, at O(m) each — and the answer to that question is a single
number that could have been maintained in O(1).

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two things, and they are worth separating:

1. **The scan.** Each hunt is a linear search for one letter. Searching for a letter in an
   unstructured list costs O(m); doing that `n` times costs O(n·m). Nothing is remembered
   between hunts.
2. **The bookkeeping.** `remaining.pop(found)` shifts the tail of a list to delete one
   element, which is O(m) of pure memory movement to record a fact that is really just
   "one fewer `z` is available".

Both stem from the same mistake: keeping the magazine as a **sequence** when the question does
not care about sequence at all.

## What information do I wish I had?

> "When I need a `z`, I wish I could ask in O(1): *how many unused `z`s are left?* — and
> decrement that number in O(1) when I take one."

Notice that this wish is not about strings at all any more. It is a request for a small
mutable table of counts, one entry per letter.

## What data structure or technique provides that?

A **frequency table over the alphabet**, built once from the magazine:

- `collections.Counter(magazine)` — a dict subclass, so lookup and update are O(1) expected;
- or, since the alphabet is exactly `a–z`, a plain `[0] * 26` list indexed by `ord(c) - 97`,
  which is O(1) *worst case* and avoids hashing entirely.

Then walking the note becomes: read the count, refuse if it is zero, otherwise decrement.
Each note letter costs O(1), and building the table costs one pass over the magazine.

**Which string do I count?** Count the **magazine** — the supply — and spend it while walking
the note. That ordering has two concrete advantages over counting the note:

- it lets you **return as soon as a single letter falls short**, without finishing the note,
  and without ever building a second table;
- it keeps the asymmetry visible in the code (`available[letter] -= 1` reads as "spend one"),
  which is exactly the asymmetry that gets reversed when people write the `Counter`
  subtraction the wrong way round.

Counting the note instead and then comparing per-letter is equally correct — `all(need[c] <=
Counter(magazine)[c] for c in need)` — but it builds both tables unconditionally and hides the
direction inside a comparison operator.

A useful detail: `Counter` returns `0` for a missing key **without inserting it**, because its
`__missing__` returns 0 rather than storing a default. A `defaultdict(int)` would insert a
`0` entry on every read of an absent letter — harmless here, but a habit worth knowing the
difference on.

## What complexity does that remove?

It removes the inner scan and the list shifting. The `n` searches at O(m) each become `n`
table reads at O(1) each, and the one-time table build is O(m). Total goes from
**O(n·m) → O(n + m)**, and space from O(m) → O(1) (26 counters, whatever `m` is). On the
maximum input that is roughly 2×10⁵ operations instead of 10¹⁰.

---

# 7. Optimal Approach

## Core Idea

Reject immediately if the note is longer than the magazine. Otherwise count every letter of
the magazine into a table of available copies, then walk the note spending one copy per letter,
returning `False` at the first letter whose available count has already reached zero. If the
walk completes, every letter was paid for out of distinct magazine letters, so return `True`.

## Why This Works

The greedy "just take a copy whenever you need one" never needs to backtrack, because all
copies of a letter are **interchangeable**. There is no choice to regret: which physical `a`
you cut out cannot affect whether a later `a`, or any other letter, is available. So a single
pass with no lookahead is exactly as powerful as an exhaustive search over assignments —
which is why this problem is Easy despite superficially looking like a matching problem.

## Invariant

**Before processing the `i`-th character of `ransomNote`, `available[c]` equals the number of
copies of letter `c` in `magazine` minus the number of copies of `c` among
`ransomNote[0 … i-1]`** — that is, the supply that is genuinely still uncut. It is never
negative, because the only decrement is guarded by a check that the value is non-zero.

The consequence: the test `available[letter] == 0` is exactly "the demand for this letter has
already exhausted its supply", which is exactly the condition
`count(letter, note) > count(letter, magazine)` becoming true for the first time.

---

# 8. Step-by-Step Optimal Algorithm

1. If `len(ransomNote) > len(magazine)`, return `False` — pigeonhole, and it costs two O(1)
   field reads.
2. Build `available = Counter(magazine)`: letter → number of copies not yet spent.
3. For each `letter` of `ransomNote`:
4. &nbsp;&nbsp;If `available[letter] == 0` — either the letter never appeared in the magazine,
   or every copy has already been spent — return `False`.
5. &nbsp;&nbsp;Otherwise `available[letter] -= 1`.
6. If the loop finishes, return `True`.

---

# 9. Optimal Python Solution

```python
from collections import Counter


class Solution:
    def canConstruct(self, ransomNote: str, magazine: str) -> bool:
        if len(ransomNote) > len(magazine):
            return False

        available = Counter(magazine)   # letter -> copies still unused

        for letter in ransomNote:
            if available[letter] == 0:
                return False
            available[letter] -= 1

        return True
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n + m)**, where `n = len(ransomNote)` and `m = len(magazine)`.

- The length comparison is O(1): CPython stores a string's length, so `len` is a field read.
- `Counter(magazine)` makes one pass over the magazine, hashing each of the `m` characters
  once and updating one bucket: O(m).
- The note loop runs at most `n` times; each iteration is one dictionary read, one comparison
  and at most one dictionary write, all O(1) expected. So O(n).

There is no nested iteration and no re-scan, so the two terms simply add. Early exits only
help: a shortfall on the first letter returns after O(m) work, and the length check can return
after O(1). Both strings are consumed at most once.

## Space Complexity

**O(1)**. `available` holds one entry per *distinct letter of the magazine*, and the alphabet
is fixed at 26, so the table never exceeds 26 entries no matter how large `m` is. This is a
genuine constant, not a hidden `O(σ)` — but it is worth saying "O(1) because the alphabet is
bounded at 26", since with Unicode input the same code would be O(min(m, σ)).

---

# 11. Why Is This Optimal?

Yes in time, up to constant factors, with a defensible worst-case argument.

To answer correctly you must in general read all of both strings. You must read the whole
note: any character you skip could be one the magazine cannot supply, so an adversary flips
your answer by changing it. And you must, on some inputs, read the whole magazine: take
`ransomNote = "z" * n` and `magazine = "a" * (m - n) + "z" * n`. The answer is `True`, but any
algorithm that stops before the end of the magazine has seen fewer than `n` copies of `z` and
cannot justify `True`; an adversary replaces the unread tail with `a`s and the answer becomes
`False`. So `Ω(n + m)` reads are necessary on that family of inputs, and this algorithm is
`O(n + m)`.

Space cannot be improved in any meaningful sense either — 26 counters is already constant.
The only remaining gains are constant-factor: the 26-slot array version (section 21) skips
hashing entirely.

---

# 12. Correctness Reasoning

**It never returns `True` wrongly.** Suppose the loop completes. By the invariant of section 7,
each decrement was guarded by `available[letter] > 0`, so for every letter `c` the number of
decrements applied to `available[c]` — which is exactly `count(c, ransomNote)` — never exceeded
its initial value `count(c, magazine)`. So `count(c, note) <= count(c, magazine)` for every
letter, which is precisely the multiset-containment condition, so a valid assignment of
physical letters exists.

**It never returns `False` wrongly.** There are two exits. The length check fires only when
`len(note) > len(magazine)`, and then no assignment can exist because the note needs more
physical letters than the magazine contains. The in-loop exit fires when some letter `c` is
demanded while `available[c] == 0`, meaning the note's first `count(c, magazine) + 1` copies of
`c` have been reached — so `count(c, note) > count(c, magazine)` and containment genuinely
fails.

**Greedy is safe.** Because all copies of a letter are identical, there is no "wrong copy" to
take, so no branch of the search tree is cut off by the greedy choice. Formally: any valid
assignment can be transformed into the greedy one by relabelling which physical copy serves
which demand, without changing feasibility.

**It terminates.** One bounded pass over the magazine and one bounded pass over the note.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Note longer than magazine | `note = "aab", magazine = "ab"` → `False` | Building tables and getting the right answer slowly, or an off-by-one that lets it through | The `len` check returns `False` before any allocation |
| Repeated letter with only one copy | `note = "aa", magazine = "ab"` → `False` | Using a `set` or `in` — both say the `a` "exists" twice | Counts drop to 0 after the first `a`, so the second one fails |
| Exactly enough copies | `note = "aa", magazine = "aab"` → `True` | An off-by-one that requires a strict surplus (`available[letter] <= 1`) | The guard is `== 0`, so spending the last copy is allowed |
| Same letters, different order | `note = "abc", magazine = "cba"` → `True` | Treating this as substring/subsequence search | Order is never consulted; only counts are |
| Equal lengths, shortfall in one letter and surplus in another | `note = "aabb", magazine = "aaab"` → `False` | Passing the length check and then comparing totals instead of per-letter counts | The second `b` finds `available['b'] == 0` |
| Letter absent from the magazine entirely | `note = "z", magazine = "abcdefghijklmnopqrstuvwxy"` → `False` | `KeyError` from a plain dict lookup | `Counter` returns `0` for a missing key (and does not insert it), so the guard fires |
| The blocking letter is the last one in the note | `note = "abcz", magazine = "abcabc"` → `False` | A loop that returns `True` early, or that breaks on the first *success* | The loop only returns `True` after every letter has been paid for |
| Maximum size, all one letter | `note = "a"*10**5, magazine = "a"*10**5` → `True` | O(n·m) scanning; here 10¹⁰ operations | One pass builds `{a: 100000}`, one pass spends it |

---

# 14. Dry Run the Optimal Solution

**A success:** `ransomNote = "aab"`, `magazine = "baa"`.
Length check: `3 > 3` is false, continue. `available = {'b': 1, 'a': 2}`.

| step | letter | `available` before | `available[letter]` | action |
| ---- | ------ | ------------------ | ------------------: | ------ |
| 1 | `a` | `{b:1, a:2}` | 2 | non-zero → spend, `a` → 1 |
| 2 | `a` | `{b:1, a:1}` | 1 | non-zero → spend, `a` → 0 |
| 3 | `b` | `{b:1, a:0}` | 1 | non-zero → spend, `b` → 0 |
| — | — | `{b:0, a:0}` | — | loop finished → **`True`** |

**A failure past the length check:** `ransomNote = "aab"`, `magazine = "abc"`.
Lengths are both 3, so the short-circuit does not fire. `available = {'a': 1, 'b': 1, 'c': 1}`.

| step | letter | `available` before | `available[letter]` | action |
| ---- | ------ | ------------------ | ------------------: | ------ |
| 1 | `a` | `{a:1, b:1, c:1}` | 1 | non-zero → spend, `a` → 0 |
| 2 | `a` | `{a:0, b:1, c:1}` | 0 | exhausted → **`False`**, return immediately |

The second trace is the one to remember: equal lengths, a letter the magazine *does* contain,
and the answer is still `False`. That is the case that breaks every membership-based
(`set` / `in`) solution.

---

# 15. How I Would Explain This While Coding

> "First the free short-circuit: if the note is longer than the magazine, no arrangement of
> letters can work, so I return `False` immediately — `len` is O(1) in Python, so this costs
> nothing and skips the whole allocation on hopeless inputs.
> Then I count the magazine, because the magazine is the supply. `Counter` gives me a
> letter-to-count table in one pass.
> Now I walk the note and spend. If the count for this letter is already zero — either it was
> never in the magazine, or I've used every copy — I can stop right there and return `False`;
> nothing later in the note can rescue it. Otherwise I decrement and carry on.
> Two small things worth noting: `Counter` gives back `0` for a letter it has never seen, so I
> don't need a `KeyError` guard; and the direction matters — I'm checking that the *note* runs
> out, not that the magazine is emptied, since leftover letters in the magazine are perfectly
> fine.
> One pass over each string, so O(n + m) time, and the table is at most 26 entries, so O(1)
> space."

---

# 16. How I Should Code It in an Interview

1. Write the length guard first, and say why (pigeonhole) rather than presenting it as a
   micro-optimisation. It is the only piece of *reasoning* in an otherwise mechanical
   solution, so it is worth the sentence.
2. Build the table **from the magazine**, and name the variable for what it means — `available`
   or `supply`, not `count` — so the direction is legible in the code.
3. Loop over the note, guard, decrement. Return `True` after the loop, not inside it.

Order-of-operations traps that actually matter here:

> **Check before you decrement.** `available[letter] -= 1` followed by
> `if available[letter] < 0: return False` also works, but it leaves the table in a state that
> no longer means "copies remaining", which breaks the invariant you just described out loud.
> Guard first, spend second.

> **Return `True` after the loop, never inside it.** Returning `True` as soon as one letter
> succeeds is a real mistake under time pressure, and it passes both of the first two official
> examples — it only fails when the blocking letter is not the first one, e.g. `"abcz"` against
> `"abcabc"`.

> **Get the subtraction direction right if you use the `Counter` one-liner.** The correct
> version is `not (Counter(ransomNote) - Counter(magazine))` — "does the note have any unmet
> demand?". `Counter(magazine) - Counter(ransomNote)` asks whether the magazine has leftovers,
> which is a different predicate: for `note = "aa"`, `magazine = "aab"` it returns `False`
> though the answer is `True`, and for `note = "aab"`, `magazine = "aa"` it returns `True`
> though the answer is `False`. Counter subtraction clips negatives to zero, so the wrong
> direction fails silently rather than raising.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
ransomNote = "aa", magazine = "ab"
Expected: False
The multiplicity test. Any solution built on `set(...)` or `in` returns True here, because
the letter 'a' does exist in the magazine — just not twice.
```

```text
ransomNote = "aa", magazine = "aab"
Expected: True
Exactly enough copies, with an unused letter left over. Catches an off-by-one guard such as
`if available[letter] <= 1: return False`, and confirms leftovers are allowed.
```

```text
ransomNote = "aabb", magazine = "aaab"
Expected: False
Equal lengths, so the pigeonhole short-circuit does not fire, and the totals match. Catches
comparing lengths or total counts instead of per-letter counts.
```

```text
ransomNote = "abcz", magazine = "abcabc"
Expected: False
The blocking letter is last. Catches returning True from inside the loop, and catches a
plain-dict lookup that raises KeyError on the unseen 'z'.
```

```text
ransomNote = "aab", magazine = "ab"
Expected: False
Note longer than magazine. Catches a missing length guard (still correct, just slower) and
confirms the guard's comparison is not reversed — reversing it would return False for every
input where the magazine is the longer string, which is most of them.
```

---

# 18. Common Interview Mistakes

- **Using a set, or `letter in magazine`.** Both answer "does this letter exist somewhere"
  rather than "is a copy still unused", so `"aa"` / `"ab"` comes back `True`. This is the
  mistake the problem is built to catch.
- **`magazine.remove(letter)` inside the loop.** It is the brute force wearing the costume of
  a clean solution: `list.remove` is O(m), so the total is still O(n·m).
- **Reversing the `Counter` subtraction.** See section 16 — it fails silently because negative
  counts are clipped, so nothing raises and the output is merely wrong.
- **Counting the note and then never comparing it against the magazine per letter** — for
  instance comparing `sum(need.values()) <= len(magazine)`, which is just the length check
  again and misses `"aabb"` / `"aaab"`.
- **Sorting both strings and comparing.** `sorted(note)` is not a subsequence check, and even
  the correct merge-style two-pointer version over the sorted strings costs
  O(n log n + m log m) for no benefit.
- **Claiming O(1) space without justifying it.** The table is bounded because the alphabet is
  26; say that, because the same code on Unicode input would be O(min(m, σ)).
- **Skipping the brute force because the problem is Easy.** For a problem this small the
  interviewer is watching the reasoning — multiset framing, the direction of the containment,
  the multiplicity trap — not whether you can call `Counter`.

---

# 19. Pattern Recognition

## Main Pattern

**Frequency counting over a bounded alphabet** — reduce each string to a 26-entry table and
answer the question on the tables instead of the strings.

## What clues should make me think of it?

- The answer is **invariant under shuffling** either input. As soon as that is true, positions
  carry no information and only counts remain.
- The question is a **multiset relation**: containment (this problem), equality (anagram
  checks), or a bounded difference (one-edit-distance style checks).
- The alphabet is **small and fixed**, so summarising a huge string into a tiny table is
  lossless for the question being asked.
- Elements are **consumable** — used once, then gone — which is what forces counts rather than
  membership.

## When should I NOT use this pattern?

- When **order matters** — substring search, subsequence checks, palindromes. Counts destroy
  exactly the information those need.
- When the alphabet is **unbounded and the strings are short**; then the counting table's
  overhead can exceed a direct comparison, though asymptotically it is still fine.
- When you need **positions** in the answer rather than a yes/no or a count — counts cannot
  tell you *where*.

## Related pattern

The immediate neighbours are **Valid Anagram** (counts must match exactly in both directions,
rather than one-directionally) and **Group Anagrams** (problem 5, which uses the count table as
a hash *key* to bucket strings together). One step further is the sliding-window count family —
**Minimum Window Substring** (problem 36) and **Find All Anagrams in a String** — where the same
"demand vs supply" table is maintained incrementally as a window moves, instead of being built
once. This problem is the static, single-window base case of that whole family, which is a
good reason to be precise about the demand/supply direction here.

---

# 20. Interview Follow-Ups

**"What if the strings could contain any Unicode character?"**
The code is unchanged — `Counter` already handles arbitrary hashables. What changes is the
honest space claim: O(min(m, σ)) instead of O(1). The 26-slot array version would have to go.

**"What if you get one magazine and a million different notes?"**
Count the magazine **once** into a table and answer each note against a copy of it, or, better,
walk the note and count its demand and compare per letter without mutating the shared table.
Each query then costs O(len(note)) with no repeated O(m) work.

**"What if letters could be reused?"**
The problem collapses to set containment: `set(ransomNote) <= set(magazine)`. Worth saying
because it isolates exactly what "used once" is buying.

**"What if you also had to report how many extra letters you'd need?"**
Return `sum((Counter(ransomNote) - Counter(magazine)).values())` — the same subtraction, in the
same direction, but reading the residual instead of testing it for emptiness.

**"Case-insensitive, ignoring spaces and punctuation?"**
Normalise first (`filter(str.isalpha, s.lower())`), then run exactly this algorithm. The
interesting part of the answer is that normalisation is a separate, testable step, not
something to smuggle into the counting loop.

**"Can you do it without extra space at all?"**
Only by sorting both strings in place and merging — O(n log n + m log m) time, and Python
strings are immutable so you would still allocate. The 26-entry table is already constant
space, so there is nothing to win.

---

# 21. Alternative Optimal Approach

**A 26-slot array instead of a hash map.**

Since the alphabet is exactly `a–z`, the counting table can be a plain list indexed by
`ord(letter) - 97` (`97` is `ord('a')`). Same algorithm, same complexity, no hashing.

```python
class Solution:
    def canConstruct(self, ransomNote: str, magazine: str) -> bool:
        if len(ransomNote) > len(magazine):
            return False

        counts = [0] * 26
        for letter in magazine:
            counts[ord(letter) - 97] += 1

        for letter in ransomNote:
            index = ord(letter) - 97
            if counts[index] == 0:
                return False
            counts[index] -= 1

        return True
```

- Time: **O(n + m)**, identical asymptotically, but with a smaller constant — array indexing
  replaces hashing, and the whole table fits comfortably in cache.
- Space: **O(1)**, and now visibly so — exactly 26 integers, with no dict overhead.
- The trade: it hard-codes the alphabet. The moment the input might contain an uppercase
  letter, a space, or any non-ASCII character, `ord(letter) - 97` silently indexes out of
  range or into the wrong slot.

Which to write in an interview: `Counter` first, because it is shorter and states intent; then
mention the array version as the constant-factor improvement you would make if the alphabet
were guaranteed and the code were hot. Volunteering the trade-off is worth more than either
implementation on its own.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Frequency counting over a 26-letter alphabet (multiset containment)
**Brute Force:** For each note letter, scan the remaining magazine and consume a copy
**Brute Time:** O(n·m) — every hunt re-walks the same prefix
**Bottleneck:** The magazine is kept as a sequence, so "is a spare `c` left?" costs O(m) and is
asked `n` times
**Key Insight:** Order is irrelevant, so only per-letter counts matter; count the **supply**
(magazine) and spend it against the **demand** (note)
**Optimal Algorithm:** Length guard → `Counter(magazine)` → for each note letter, fail if the
count is 0, else decrement
**Optimal Time:** O(n + m)
**Optimal Space:** O(1) — at most 26 entries
**Invariant:** `available[c]` is always `count(c, magazine)` minus the copies of `c` already
spent by the processed prefix of the note, and is never negative
**Main Edge Case:** `"aa"` / `"ab"` → `False` — the letter exists, but only once
**Main Coding Trap:** Direction — test `Counter(note) - Counter(magazine)`, never the reverse;
and return `True` only after the whole note is paid for

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`
files, no notebooks. Searching by title, by the LeetCode slug `ransom-note`, and by the
normalised filename returned nothing.

If an implementation appears here later, the three things to check are: (a) does it track
**counts** rather than membership, so that `"aa"` / `"ab"` returns `False`; (b) if it uses
`Counter` subtraction, is the direction `note - magazine`; and (c) does it return `True` only
after the entire note has been consumed, rather than on the first successful letter.
