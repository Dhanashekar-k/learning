# Isomorphic Strings

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/isomorphic-strings
**Topics:** Hash Table, String
**Main Pattern:** Two-way hash map (bijection consistency check in one pass)
**CSV Position:** 164
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We get two strings `s` and `t` of equal length. We must decide whether there is a way to
**rename the characters of `s` so that it becomes exactly `t`**, position by position.

Unpacking "rename" precisely, because the whole problem lives in this definition:

- The renaming is **positional**. Position `i` of `s` becomes position `i` of `t`. This is not
  an anagram question — order matters completely, and we never rearrange anything.
- The renaming must be **consistent**: every occurrence of a given character in `s` must turn
  into the *same* character of `t`. So `s = "aab"` can never become `t = "abb"` — the first
  `a` would have to become `a` and the second `a` would have to become `b`.
- The renaming must be **injective**: two *different* characters of `s` may not turn into the
  same character of `t`. `s = "ab"`, `t = "aa"` is rejected for exactly this reason, even
  though the "every `a` becomes `a`, every `b` becomes `a`" rule is perfectly consistent.
- A character **may** map to itself. There is no requirement that anything move.

Put those together and the renaming is a **bijection between the set of characters that
actually occur in `s` and the set that actually occurs in `t`**. Not a bijection on the whole
ASCII alphabet — only on the characters that appear.

The official examples: `"egg"` / `"add"` → `True` (`e→a`, `g→d`); `"f11"` / `"b23"` → `False`
(the character `'1'` would have to become both `'2'` and `'3'`); `"paper"` / `"title"` → `True`.
Note that all three official examples fail or succeed for the *first* reason above — none of
them exercises the injectivity rule, which is exactly why so many one-map solutions pass the
samples and then fail on submission.

Constraints that matter:

- `1 <= s.length <= 5 * 10^4`, and `t.length == s.length`. Equal lengths are guaranteed, so
  we never have to *decide* what an unequal-length pair means — though a defensive length
  check costs nothing and protects the code if it is ever reused.
- `s` and `t` consist of **any valid ASCII character**. Not just lowercase letters. Digits,
  spaces, punctuation and control characters are all fair game. This kills the reflex of
  writing `ord(c) - ord('a')` into a 26-slot array.

What makes it (mildly) hard: the word "isomorphic" hides a *two-directional* condition, and
the natural first implementation only enforces one direction. The problem is a trap dressed
as a bookkeeping exercise.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate what "isomorphic" means in your own words, and say the word **bijection** out
   loud — that is the signal that you understood the injectivity half.
2. Confirm the two facts that shape the code: lengths are equal, and the alphabet is full
   ASCII rather than lowercase-only.
3. Walk one example that passes and one that fails *for the injectivity reason specifically*,
   not for the obvious reason. That demonstrates you spotted the trap before writing code.
4. Name the O(n²) baseline (compare the equality patterns of all position pairs) and then say
   what you intend to replace it with.

Something you could actually say:

> "So I need to know whether there's a consistent renaming of characters that turns `s` into
> `t`, position by position. Two conditions really: every occurrence of a character in `s` has
> to become the same character, and no two distinct characters of `s` are allowed to collapse
> onto the same character of `t`. So it's a bijection between the characters that appear in
> `s` and the characters that appear in `t`. `"egg"` and `"add"` works — `e→a`, `g→d`. The
> case I want to be careful about is `"ab"` and `"aa"`: the rule `a→a`, `b→a` is perfectly
> consistent going left to right, but it merges two characters, so the answer is false. The
> baseline I can describe immediately is comparing every pair of positions — `s[i] == s[j]`
> must hold exactly when `t[i] == t[j]` — that's O(n²). Let me start there and then cut it
> down."

---

# 3. Clarifying Questions

- Is the character set really full ASCII, or can I assume lowercase letters? (Changes whether
  I can index a fixed 26-slot array or need a hash map / 128-slot array.)
- Are `s` and `t` guaranteed to be the same length, or should I return `False` on a mismatch?
- Is the relation supposed to be symmetric — i.e. should `isIsomorphic(s, t)` always equal
  `isIsomorphic(t, s)`? (Yes, and confirming it is a polite way of surfacing the injectivity
  requirement.)
- Do I need to *return* the mapping, or only a boolean?
- Case sensitivity: is `'A'` a different character from `'a'`? (Yes — they are different ASCII
  characters, but it is worth saying, because it is exactly the kind of thing a follow-up
  changes.)

Do **not** ask whether a character may map to itself — the statement answers that explicitly,
and asking it signals you skimmed.

**Which constraints decide the algorithm:** `n` up to `5 × 10^4` makes the pairwise check
`n(n-1)/2 ≈ 1.25 × 10^9` comparisons. Measured in CPython that extrapolates to roughly
**108 seconds** — so O(n²) is not a borderline call, it is a hard rejection, and we need a
single pass. The "any valid ASCII character" clause caps the alphabet at 128 symbols, which
is what lets us claim the auxiliary maps are **O(1)** space rather than O(n): they can never
hold more than 128 entries no matter how long the strings are.

---

# 4. What Should I Notice?

### "the characters in `s` can be replaced to get `t`"

"Replaced" means a **function on characters**, not on positions. That immediately tells you
the answer depends only on the *pattern of repeats*, not on which specific characters are
used. `"egg"` and `"add"` are the same shape: first character, then a doubled second
character. This "the identity of the symbols does not matter, only where they repeat"
framing is the doorway to the canonical-form solution in section 21.

### "No two characters may map to the same character"

This single sentence is the entire difficulty of the problem. It is an **injectivity**
requirement, and it is *not* enforced by the obvious `s_char -> t_char` dictionary. A
dictionary naturally guarantees "one key, one value"; it says nothing about "one value, one
key". Whenever a problem says "no two X may map to the same Y", you need either a second map
in the reverse direction or an explicit "is this target already taken?" set.

### "A character may map to itself"

Prevents a misreading where you require every character to change. It also means `s == t` is
always `True`, and it means fixed points are ordinary — you must not special-case them.

### `t.length == s.length` and the positional pairing

Positions line up one-to-one, so the input is really a **stream of character pairs**
`(s[0], t[0]), (s[1], t[1]), …`. Once you see it that way, the whole problem is "are these
pairs consistent with a single bijection?", which is a one-pass consistency check, not a
search.

### "any valid ASCII character"

Two consequences. First, no `ord(c) - ord('a')` indexing — `'1'` and `' '` produce negative
indices and either crash or silently corrupt a 26-slot table. Second, the alphabet is
**bounded by a constant (128)**, so the maps cannot grow with `n`. That is what makes the
space O(1) rather than O(n), and saying so is worth a point in an interview.

### The relation must be symmetric

`isIsomorphic(s, t)` and `isIsomorphic(t, s)` must agree, because a bijection is invertible.
If your solution is asymmetric, it is wrong — and asymmetry is exactly the fingerprint of the
one-map bug. This is a free self-test you can run in your head: apply your algorithm to
`("bar", "foo")` and then to `("foo", "bar")`. If you get different answers, you found your
bug without needing the interviewer to point at it.

---

# 5. Brute-Force Approach

## Intuition

Forget mappings for a moment and describe isomorphism purely in terms of **where characters
repeat**. Two strings are isomorphic exactly when they agree about which positions hold equal
characters:

> for every pair of positions `i` and `j`: `s[i] == s[j]` **if and only if** `t[i] == t[j]`.

Why that captures both rules at once:

- The **forward** direction (`s[i] == s[j] ⟹ t[i] == t[j]`) says the renaming is a
  well-defined function — the same source character never produces two different results.
- The **backward** direction (`t[i] == t[j] ⟹ s[i] == s[j]`) says the renaming is injective —
  two different source characters never land on the same result.

So the brute force is: test that biconditional on every pair of positions. No data structures,
no cleverness, and it is impossible to get the semantics wrong because it *is* the definition.

## Algorithm

1. If the lengths differ, return `False`.
2. For every `i` from `0` to `n - 1`, and every `j` from `i + 1` to `n - 1`:
3. &nbsp;&nbsp;Compute `same_in_s = (s[i] == s[j])` and `same_in_t = (t[i] == t[j])`.
4. &nbsp;&nbsp;If those two booleans differ, the strings disagree about the repeat structure at
   this pair, so return `False`.
5. If no pair disagreed, return `True`.

## Python Code

```python
class Solution:
    def isIsomorphic(self, s: str, t: str) -> bool:
        if len(s) != len(t):
            return False

        n = len(s)
        for i in range(n):
            for j in range(i + 1, n):
                # The two strings must agree on *which positions hold equal
                # characters*. If they disagree at any pair, no consistent
                # one-to-one renaming can exist.
                if (s[i] == s[j]) != (t[i] == t[j]):
                    return False

        return True
```

## Time Complexity

The outer loop runs `n` times; for a fixed `i` the inner loop runs `n - 1 - i` times. Summing
gives `(n-1) + (n-2) + … + 1 + 0 = n(n-1)/2` pairs, each costing two character comparisons and
one boolean comparison. So the work grows like `n²/2` — **O(n²)**.

Concretely: at `n = 2000` this takes about **0.17 s** in CPython, which is about 87 ns per
pair. Scaling quadratically to the maximum `n = 5 × 10^4` gives roughly `1.25 × 10^9` pairs,
i.e. about **108 seconds**. Nowhere near a 1–2 second limit.

## Space Complexity

**O(1)** auxiliary. Two loop counters and three booleans; nothing is stored.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is very specific, and naming it precisely is what leads to the optimal
solution: **the question asked at each pair depends only on the four characters involved, not
on the positions.** There are at most 128 distinct ASCII characters, so there are at most
`128 × 128 = 16384` genuinely distinct questions to ask — but with `n = 5 × 10^4` we ask
`1.25 × 10^9` of them. Every repeated character in `s` causes its whole equality relationship
to be re-derived from scratch against every other position.

Put another way: if `s = "aaaa…a"` (50 000 times), the brute force checks `s[i] == s[j]` a
billion times and gets `True` a billion times, learning nothing new after the second position.
The information "the character `a` has already been assigned to some character of `t`" is
recomputed instead of remembered.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The pairwise loop re-answers a **character-level** question at every **position-level** pair.
Fix a position `j`. The inner loop compares `s[j]` against `s[0..j-1]` and `t[j]` against
`t[0..j-1]`. But all of that is really asking two things:

1. Has the character `s[j]` appeared before, and if so, what character of `t` did it sit
   opposite?
2. Has the character `t[j]` appeared before, and if so, what character of `s` did it sit
   opposite?

Once you know those two answers, every one of the `j` comparisons is determined. The brute
force performs `j` comparisons to extract two facts that a lookup table could hand over
instantly.

There is a second, subtler redundancy: the brute force scans *forward* as well as backward
(pairs `(i, j)` with `j > i`), but the biconditional is symmetric in `i` and `j`. Checking
each pair once when we reach the later index is sufficient — we never need to look ahead.

## What information do I wish I had?

> "When I arrive at position `k` with the character pair `(a, b) = (s[k], t[k])`, I wish I
> could ask in O(1): **has `a` already been assigned an image, and was it `b`? And has `b`
> already been claimed as somebody's image, and was that somebody `a`?**"

Notice that this is deliberately **two** questions, one per direction. The instinct is to ask
only the first one, and that instinct is exactly the bug. Consider what the one-question
version does on `s = "ab"`, `t = "aa"`:

| k | (a, b) | one map before | first question | verdict |
| - | ------ | -------------- | -------------- | ------- |
| 0 | (a, a) | `{}` | `a` unassigned | store `a → a` |
| 1 | (b, a) | `{a: a}` | `b` unassigned | store `b → a` |

It never notices anything wrong and returns `True`. The correct answer is `False`, because
`a` and `b` both became `a`. A dictionary enforces "each key has one value" for free; it does
**not** enforce "each value has one key". You must add that yourself.

A second, sharper counterexample: take the classic failing pair and swap the arguments.
`s = "foo"`, `t = "bar"` is `False` under one map (`o` would need to be both `a` and `r`).
But `s = "bar"`, `t = "foo"` with one map gives `b → f`, `a → o`, `r → o` — no key conflict, so
it returns `True`. The one-map solution is **asymmetric**, and isomorphism is not. If your
answer changes when you swap the arguments, you have proved your own solution wrong without
needing a test harness. A third, less obvious one: `s = "badc"`, `t = "baba"` also fools the
one-map version (`b→b`, `a→a`, `d→b`, `c→a` — all distinct keys) while `b` and `d` collide on
`b`.

## What data structure or technique provides that?

**Two hash maps, maintained in lockstep:**

- `s_to_t`: character of `s` → the character of `t` it has been renamed to.
- `t_to_s`: character of `t` → the character of `s` that produced it.

`t_to_s` is not a duplicate of `s_to_t` — it is the *inverse* relation, and its only job is to
answer "is this target already taken, and by whom?" in O(1). Python's `dict` gives expected
O(1) membership and lookup, which is precisely the primitive the wish list asked for.

An equally valid alternative, worth knowing because it generalises: **canonicalise both
strings** by replacing every character with the index of its first occurrence, then compare
the two resulting integer sequences. `"paper"` becomes `[0, 1, 0, 3, 4]` and `"title"` becomes
`[0, 1, 0, 3, 4]` — equal, so isomorphic. This works because the canonical form throws away
character identity and keeps exactly the repeat structure, which is what section 5 showed the
problem is really about. It is the natural tool when you need to *group* strings by
isomorphism class rather than compare two of them (see section 21).

Why not a `set` of used target characters instead of the second map? It works, and it is
essentially the same thing: `if b in used and s_to_t.get(a) != b: return False`. But the
second map is easier to narrate ("here is the mapping and here is its inverse"), easier to
extend when a follow-up asks you to return the mapping, and symmetric in a way that makes the
code obviously correct. Prefer it.

Why not sorting, counting, or `Counter` comparison? Because the problem is positional. Sorting
destroys the position alignment that defines the renaming, and a frequency count throws away
*which* positions repeat. `s = "aab"` and `t = "abb"` have identical distinct-character counts
(2 and 2) and identical multiset shapes {2, 1}, yet are not isomorphic. Frequency information
alone can never decide this problem.

## What complexity does that remove?

It removes the inner loop entirely. Each of the `n` positions now performs a constant number
of dictionary operations — two membership tests, up to two lookups, two stores — instead of an
O(n) scan over earlier positions. Total work drops from `n × O(n)` to `n × O(1)`:

**O(n²) → O(n) time.** Space goes from O(1) to "two maps", but because ASCII bounds the
alphabet at 128 symbols, those maps hold at most 128 entries each regardless of `n` — so the
space is still **O(1)** in the problem's own terms. This is unusually good: we bought a
quadratic speedup for essentially nothing.

---

# 7. Optimal Approach

## Core Idea

Walk the two strings together, one aligned character pair `(a, b)` at a time. At each step
enforce the two directions of the bijection using two dictionaries, then record the pair. If
no step contradicts what we already recorded, the renaming exists and we return `True`.

## Why This Works

Section 5 established that isomorphism is equivalent to: for all `i, j`,
`s[i] == s[j] ⟺ t[i] == t[j]`. The two dictionary checks enforce exactly the two implications
of that biconditional, but only against **earlier** positions rather than all positions. That
is sufficient because the biconditional is symmetric: any violating pair `(i, j)` with `i < j`
is caught when the scan reaches `j`, since position `i` has already been recorded. So checking
backwards at every position covers every pair exactly once.

## Invariant

**Before processing index `k`, `s_to_t` contains exactly the pairs `(s[i], t[i])` for all
`i < k`, and `t_to_s` contains exactly their inverses `(t[i], s[i])`. Both are single-valued
maps, which means: the renaming restricted to the first `k` positions is a well-defined
bijection between the characters seen so far in `s` and those seen so far in `t`.**

Three things follow from that invariant:

- Both maps are **kept in perfect lockstep** — every write updates both. If they ever went out
  of sync, the second check would consult a stale inverse and could pass when it should fail.
- Re-storing an already-present pair is a **no-op**, so there is no need to guard the two
  writes with an `if`. When `s_to_t[a] == b` already holds, `s_to_t[a] = b` changes nothing.
  This is why the code has no `else` branch.
- The two maps live in **separate namespaces**, and the same character can legitimately be a
  key in both. Tracing `"paper"` / `"title"` below, `e` ends up as a key of `s_to_t` (mapping
  to `l`) *and* a key of `t_to_s` (mapping back to `r`). That is not a bug and not a
  collision — one map is about characters of `s`, the other about characters of `t`.

---

# 8. Step-by-Step Optimal Algorithm

1. If `len(s) != len(t)`, return `False`. (Guaranteed not to happen here, but it makes the
   function total and stops `zip` from silently truncating if the guarantee is ever relaxed.)
2. Create two empty dictionaries: `s_to_t` and `t_to_s`.
3. Iterate over aligned pairs with `for a, b in zip(s, t)`.
4. **Direction 1 (function):** if `a` is already a key of `s_to_t` and `s_to_t[a] != b`, then
   an earlier occurrence of `a` was renamed to something else. Return `False`.
5. **Direction 2 (injective):** if `b` is already a key of `t_to_s` and `t_to_s[b] != a`, then
   `b` is already the image of a different character. Return `False`.
6. Record the pair in both directions: `s_to_t[a] = b` and `t_to_s[b] = a`. (Unconditional —
   if the pair was already there, this rewrites the same value.)
7. If the loop finishes without returning, return `True`.

The order matters in one respect only: **both checks must happen before either write.** If you
write `s_to_t[a] = b` first and then test direction 2, the test still works here (because you
wrote to the other map), but the code stops reading as a clean "verify, then commit" and it is
easy to introduce a real ordering bug while editing it. Keep both checks above both writes.

---

# 9. Optimal Python Solution

```python
class Solution:
    def isIsomorphic(self, s: str, t: str) -> bool:
        if len(s) != len(t):
            return False

        s_to_t = {}  # character of s -> the character of t it is renamed to
        t_to_s = {}  # character of t -> the character of s it came from

        for a, b in zip(s, t):
            # Direction 1: a must always be renamed to the same character.
            if a in s_to_t and s_to_t[a] != b:
                return False
            # Direction 2: b must never be the target of two different sources.
            if b in t_to_s and t_to_s[b] != a:
                return False
            s_to_t[a] = b
            t_to_s[b] = a

        return True
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n) expected**, where `n = len(s)`. The loop body runs at most `n` times. Inside it we do
two `in` tests, at most two lookups, and two stores — six dictionary operations, each expected
O(1) because a `dict` hashes the key rather than comparing it against every stored key. Keys
are single-character strings, whose hashes are computed in constant time and cached by CPython
after the first use.

The honest caveat: dictionary operations are O(1) *expected*, not worst case. An adversary
choosing colliding keys could degrade a hash table, though with at most 128 distinct
single-character keys this is a theoretical remark, not a practical one. If you want a strict
worst-case O(1) per operation, replace the dictionaries with two fixed 128-entry lists indexed
by `ord(c)` — see section 20.

Early exit only helps: the loop returns as soon as a contradiction appears, so the worst case
(a full scan) happens exactly when the answer is `True`.

## Space Complexity

**O(1)** under this problem's constraints. The two dictionaries store one entry per *distinct
character*, not per position, and ASCII bounds the number of distinct characters at 128. So
the maps hold at most 128 entries each — a fixed ceiling that does not grow with `n`.

If you want the alphabet-agnostic statement (the one to give if a follow-up switches to
Unicode): **O(min(n, |Σ|))**, where `|Σ|` is the alphabet size. Both bounds are worth stating,
because "O(1)" is only true thanks to a constraint the interviewer chose deliberately.

---

# 11. Why Is This Optimal?

**Time: yes, up to constant factors.** Any correct algorithm must read every position of both
strings. Suppose an algorithm never examined position `k`. Then take an input where the answer
is `True` and rewrite `t[k]` to a character that already appears elsewhere in `t` as the image
of a *different* character of `s`. The answer flips to `False`, but the algorithm's view of
the input is unchanged, so it must give the same (now wrong) answer. Hence **Ω(n)** reads are
necessary and our O(n) algorithm is asymptotically optimal.

**Space: yes, given a streaming single pass.** To decide the answer you must remember the
mapping built so far — if you forgot the image of some character, a later occurrence of it
could not be checked. That forces Ω(min(n, |Σ|)) memory in a one-pass model, which is what we
use. Under this problem's ASCII bound that is a constant, so there is nothing left to save.

The only remaining freedom is the constant: the two-map version does about six dictionary
operations per character. The array version in section 20 does the same number of list index
operations, which is meaningfully faster in CPython but not asymptotically different. Neither
is worth optimising for in an interview.

---

# 12. Correctness Reasoning

Write `P` for the pairwise characterisation from section 5:
*for all `i, j`: `s[i] == s[j]` if and only if `t[i] == t[j]`.*
Section 5 argued that `P` holds exactly when `s` and `t` are isomorphic. It remains to show
the one-pass algorithm returns `True` exactly when `P` holds.

**If the algorithm returns `False`, then `P` fails.** Suppose it returns at index `k` with
pair `(a, b) = (s[k], t[k])`.

- Case direction 1: `a in s_to_t` and `s_to_t[a] != b`. By the invariant, `s_to_t[a]` was
  written at some earlier index `i < k` with `s[i] == a` and `t[i] == s_to_t[a]`. So
  `s[i] == s[k]` but `t[i] != t[k]` — the pair `(i, k)` violates `P`.
- Case direction 2: `b in t_to_s` and `t_to_s[b] != a`. Symmetrically there is an earlier
  index `i` with `t[i] == b == t[k]` but `s[i] != a == s[k]` — again `(i, k)` violates `P`.

**If the algorithm returns `True`, then `P` holds.** In that case no check ever fired, so by
the invariant `s_to_t` is a well-defined function with `s_to_t[s[i]] == t[i]` for every index
`i`, and `t_to_s` is a well-defined function with `t_to_s[t[i]] == s[i]` for every `i`. Take
any `i, j`.

- If `s[i] == s[j]`, apply `s_to_t` to both: `t[i] == s_to_t[s[i]] == s_to_t[s[j]] == t[j]`.
- If `t[i] == t[j]`, apply `t_to_s` to both: `s[i] == t_to_s[t[i]] == t_to_s[t[j]] == s[j]`.

Both implications hold, so `P` holds.

**Termination.** A single bounded `for` over `zip(s, t)`, no back-jumps, no recursion.

**Symmetry check as a sanity proof.** The algorithm is manifestly symmetric: swapping `s` and
`t` swaps the roles of the two maps and the two checks, and returns the same verdict. Since
isomorphism *is* a symmetric relation, this is evidence the two-direction check is the right
shape — and the fact that the one-map version fails this test is evidence it is not.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum length, genuine rename | `s = "a"`, `t = "b"` → `True` | Assuming a character must map to itself, or an empty-loop bug that returns `False` | One iteration stores `a→b` and `b→a`, no check fires, returns `True` |
| Two sources collapsing to one target | `s = "ab"`, `t = "aa"` → `False` | A single map has no key conflict and wrongly returns `True` | Direction 2 fires at `k = 1`: `a` is in `t_to_s` mapped from `a`, but the current source is `b` |
| Argument order swapped | `s = "bar"`, `t = "foo"` → `False` | One-map solutions return `True` here and `False` for `("foo","bar")` — asymmetric | Both directions are checked, so the verdict is identical either way |
| One source needing many targets | `s = "aaa"`, `t = "abc"` → `False` | Only checking injectivity and not functionality | Direction 1 fires at `k = 1`: `s_to_t['a'] == 'a'` but the current target is `'b'` |
| Equal distinct-character counts, still not isomorphic | `s = "aab"`, `t = "abb"` → `False` | "Just compare `len(set(s))` and `len(set(t))`" — both are 2 | Direction 1 fires at `k = 1`: `a` was mapped to `a`, now needs `b` |
| Identity mapping / fixed points | `s = "paper"`, `t = "paper"` → `True` | Code that forbids `a == b` or treats self-maps as collisions | A character mapping to itself is stored like any other pair; re-storing is a no-op |
| Non-letter ASCII | `s = "13:45"`, `t = "24:56"` → `True` | `ord(c) - ord('a')` indexing gives negative indices; a 26-slot array crashes or corrupts | Dictionary keys are the characters themselves, so any ASCII value works |
| Maximum length | `n = 5 × 10^4`, e.g. `"ab"*25000` vs `"xy"*25000` | O(n²) pairwise check takes ~108 s and times out | One pass with O(1) work per character finishes in milliseconds |

---

# 14. Dry Run the Optimal Solution

`s = "paper"`, `t = "title"` — the official example 3.

| k | a = s[k] | b = t[k] | `s_to_t` before | `t_to_s` before | direction 1 | direction 2 | action |
| - | -------- | -------- | --------------- | --------------- | ----------- | ----------- | ------ |
| 0 | `p` | `t` | `{}` | `{}` | `p` absent, pass | `t` absent, pass | store `p→t`, `t→p` |
| 1 | `a` | `i` | `{p:t}` | `{t:p}` | `a` absent, pass | `i` absent, pass | store `a→i`, `i→a` |
| 2 | `p` | `t` | `{p:t, a:i}` | `{t:p, i:a}` | `p→t` matches `t`, pass | `t→p` matches `p`, pass | re-store, no change |
| 3 | `e` | `l` | `{p:t, a:i}` | `{t:p, i:a}` | `e` absent, pass | `l` absent, pass | store `e→l`, `l→e` |
| 4 | `r` | `e` | `{p:t, a:i, e:l}` | `{t:p, i:a, l:e}` | `r` absent, pass | `e` absent from `t_to_s`, pass | store `r→e`, `e→r` |

Return `True`. Note step 4: `e` is already a **key of `s_to_t`** (from step 3) but that is
irrelevant — direction 2 consults `t_to_s`, where `e` is absent. Confusing the two maps here is
a real bug, and this example catches it.

Now the failing case, `s = "ab"`, `t = "aa"`:

| k | a = s[k] | b = t[k] | `s_to_t` before | `t_to_s` before | direction 1 | direction 2 | action |
| - | -------- | -------- | --------------- | --------------- | ----------- | ----------- | ------ |
| 0 | `a` | `a` | `{}` | `{}` | `a` absent, pass | `a` absent, pass | store `a→a`, `a→a` |
| 1 | `b` | `a` | `{a:a}` | `{a:a}` | `b` absent, pass | `t_to_s['a'] == 'a' != 'b'` | **return `False`** |

Direction 1 passes at `k = 1` — which is exactly why a single map answers `True` here.

---

# 15. How I Would Explain This While Coding

> "The definition of isomorphic is really two conditions, so I want both of them visible in the
> code. First: each character of `s` always becomes the same character of `t`. Second: no two
> characters of `s` become the same character of `t`. A single dictionary from `s`-characters
> to `t`-characters gives me the first condition for free — a key can only hold one value — but
> it gives me nothing for the second, because nothing stops two keys sharing a value. So I keep
> a second dictionary in the reverse direction whose only job is to answer 'is this target
> already taken, and by whom?'.
>
> Then I zip the two strings and look at aligned pairs. For each pair, I check both directions
> against what I've already recorded, and if either check contradicts, I return false
> immediately. Otherwise I record the pair in both maps. Writing an already-present pair is a
> no-op so I don't need to guard it.
>
> The test I keep in my head is `"ab"` versus `"aa"`. One map says true, the correct answer is
> false. And a quick way to convince yourself a solution is right is that isomorphism is
> symmetric — if swapping the arguments changes your answer, you're only checking one
> direction. One pass, six constant-time dictionary operations per character, so O(n) time.
> Space is bounded by the alphabet — 128 ASCII characters — so it's O(1), not O(n)."

---

# 16. How I Should Code It in an Interview

1. Start with the length guard. One line, and it turns a `zip` truncation bug into an explicit
   `False`.
2. Declare **both** dictionaries at once, with comments naming their direction. Doing them
   together makes it much less likely you write one and forget the other.
3. Write `for a, b in zip(s, t):`. `zip` is clearer than `range(len(s))` here because the
   problem is fundamentally about aligned pairs, and it removes two indexing expressions from
   every line below.
4. Write both checks **before** either write, in the same shape (`X in map and map[X] != Y`),
   so the symmetry is visually obvious.
5. Write both stores unconditionally, on adjacent lines.
6. `return True` at the end.

Order-of-operations traps to state explicitly:

> **Both checks come before both writes.** If you interleave — check direction 1, write
> `s_to_t`, check direction 2 — the code still happens to work, but the moment you refactor it
> (say, into a single `if/elif/else` chain) you can end up validating a pair against a map that
> already contains it, which makes the check vacuously pass.

> **Do not wrap the writes in `else`.** A common shape is
> `if a in s_to_t: check... else: s_to_t[a] = b`. That is correct only if you also handle the
> `t_to_s` write in every branch, and people routinely forget one branch. Unconditional writes
> have no branches to forget.

> **Do not use `s_to_t.get(a) != b` as the only check.** For an unseen `a`, `get` returns
> `None`, which is `!= b`, so this returns `False` on the first character of every input. If
> you want the `get` form you need `s_to_t.get(a, b) != b`, which is cute and easy to get
> wrong under pressure. Prefer the explicit `in`.

> **Consult the right map in each direction.** Direction 2 must look at `t_to_s`, not at
> `s_to_t`. Checking `b in s_to_t` compiles fine and is nonsense — it asks whether a character
> of `t` happens to also appear in `s`.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "egg", t = "add"
Expected: True
The happy path with a repeat in both strings. Catches a loop that never records the
mapping (which would return True for everything) only weakly — but it catches an
inverted return value or a broken zip immediately.
```

```text
s = "ab", t = "aa"
Expected: False
THE test for this problem. A single s->t dictionary returns True here. If this passes,
your injectivity check exists and consults the right map.
```

```text
s = "bar", t = "foo"
Expected: False
The classic failing pair with the arguments swapped. Catches asymmetry: a one-map
solution says False for ("foo","bar") and True for ("bar","foo"). Run both orders.
```

```text
s = "aaa", t = "abc"
Expected: False
One source character needing three different targets. Catches a solution that only
checks injectivity (t_to_s) and forgot the functional direction (s_to_t).
```

```text
s = "13:45", t = "24:56"
Expected: True
Digits and punctuation. Catches any ord(c) - ord('a') indexing into a 26-slot array,
which produces negative indices here and silently reads the wrong slot.
```

```text
s = "a", t = "b"
Expected: True
Minimum length with a genuine rename. Catches an off-by-one that skips the only
character, and catches a wrong belief that a character must map to itself.
```

---

# 18. Common Interview Mistakes

- **Using a single dictionary.** The defining mistake of this problem. It enforces "one key,
  one value" but never "one value, one key", so it accepts `"ab"` / `"aa"` and `"bar"` /
  `"foo"`. If you write only one map, you will pass the sample tests and fail the submission.
- **Checking injectivity with `if b in s_to_t.values()`.** This *is* correct, and it is O(k)
  per lookup where `k` is the number of stored keys, silently turning the solution into
  O(n·|Σ|). It looks like a one-line fix and it is a complexity regression. Use the inverse
  map.
- **Comparing `set(s)` and `set(t)` sizes and stopping there.** Necessary but nowhere near
  sufficient: `"aab"` and `"abb"` both have two distinct characters and are not isomorphic.
- **Treating it as an anagram problem** — sorting, or comparing `Counter(s)` with `Counter(t)`.
  Isomorphism is positional; frequency multisets discard the position information the problem
  is built on. (`"ab"` and `"ba"` happen to be isomorphic, but `"aab"` and `"abb"` show the
  frequency shapes can match while the answer is `False`.)
- **Indexing a 26-slot array by `ord(c) - ord('a')`.** The constraint says *any valid ASCII
  character*. Digits give negative indices, which in Python wrap around to the end of the list
  and corrupt state without raising. Use a dict, or a 128-slot list.
- **Assuming a character cannot map to itself**, and rejecting `s == t`. The statement
  explicitly permits fixed points.
- **Forgetting that `zip` truncates.** If lengths ever differ, `zip(s, t)` silently walks the
  shorter one and can return `True` for a mismatched pair. The explicit length guard costs one
  line.
- **Jumping straight to two maps without articulating why one fails.** For an Easy problem the
  code is not what is being assessed — the ability to notice the injectivity requirement, and
  to produce a counterexample for the naive version, is.

---

# 19. Pattern Recognition

## Main Pattern

**Two-way hash map — one-pass bijection consistency check.** Equivalently: canonical-form
comparison, where the canonical form is "replace each symbol by the index of its first
occurrence".

## What clues should make me think of it?

- The statement contains a phrase of the form **"no two different X may map to the same Y"**.
  That sentence is a literal instruction to maintain the inverse map.
- The problem asks whether a **consistent renaming / substitution / correspondence** exists,
  rather than asking you to compute or find something.
- Two sequences of **equal length** whose elements are compared **position by position** — the
  input is really a stream of aligned pairs.
- The answer would be unchanged if you renamed all the symbols — a sign that only the *repeat
  structure* matters, which is exactly what a canonical form captures.
- The alphabet is small and bounded, so the bookkeeping is O(1) space and there is no reason
  to be clever about it.

## When should I NOT use this pattern?

- When the mapping is **not required to be injective** — "can every character of `s` be
  replaced by some character of `t`" with collisions allowed. Then one map suffices and the
  second is dead weight.
- When the correspondence is **not positional**: anagrams, subsequences, or "same multiset of
  characters" questions want counting, not mapping.
- When the mapping is between **units of different sizes** — e.g. a character maps to a whole
  word. The pattern still applies but you must tokenize first and re-check lengths after the
  split (that is *Word Pattern*, LeetCode 290, and the length mismatch after `split()` is its
  signature bug).
- When you must find the mapping that **optimises** something rather than merely exist. A
  greedy one-pass consistency check cannot search over choices; there are no choices here,
  because each pair forces its own mapping.

## Related pattern

**Canonical form / fingerprinting** is the generalisation, and it is the same idea used in
*Group Anagrams* (problem 5 in this list): reduce each object to a normalised representative
so that equivalent objects become literally equal. There, the representative is the sorted
character multiset; here it is the first-occurrence index sequence. The moment a problem asks
you to *group* by isomorphism instead of comparing two strings, the two-map version stops
scaling and the canonical form is the only reasonable tool — you cannot pairwise-compare
`m` strings in less than O(m²) map-checks, but you can hash `m` canonical forms in O(total
length).

---

# 20. Interview Follow-Ups

**"Do it with O(1) worst-case lookups instead of hashing."**
ASCII means 128 possible characters, so replace the dictionaries with two fixed lists and
index them by `ord(c)`:

```python
class Solution:
    def isIsomorphic(self, s: str, t: str) -> bool:
        if len(s) != len(t):
            return False

        s_to_t = [-1] * 128
        t_to_s = [-1] * 128

        for a, b in zip(s, t):
            code_a, code_b = ord(a), ord(b)
            if s_to_t[code_a] == -1 and t_to_s[code_b] == -1:
                s_to_t[code_a] = code_b
                t_to_s[code_b] = code_a
            elif s_to_t[code_a] != code_b or t_to_s[code_b] != code_a:
                return False

        return True
```

Same O(n) time, strict worst-case O(1) per operation, and noticeably faster in practice. The
`-1` sentinel works because no valid character code is negative. Note the branch structure
changed: either *both* slots are free (record the pair) or *both* must already agree.

**"What if the mapping only has to be a function, not a bijection?"**
Drop `t_to_s` and the second check. `"ab"` / `"aa"` then correctly becomes `True`. Say out loud
that this makes the relation asymmetric, so it is no longer an equivalence.

**"Now solve Word Pattern."**
`pattern = "abba"`, `s = "dog cat cat dog"`. Split `s` into words and run the identical
two-map algorithm over `zip(pattern, words)` — the only change is that one side's units are
words instead of characters. The trap: check `len(pattern) == len(words)` *after* splitting.
`pattern = "aaaa"`, `s = "dog dog dog"` must be `False`, and `zip` will not tell you.

**"Group a list of strings into isomorphism classes."**
Two-map comparison is pairwise and costs O(m²·n). Instead compute each string's
first-occurrence canonical form (section 21), use it as a dictionary key, and bucket. That is
O(total length) and is the reason the canonical form is worth learning.

**"What if the strings are Unicode, or arbitrarily large symbol IDs?"**
The algorithm is unchanged — dictionaries do not care about the alphabet. Only the space
claim changes, from O(1) to **O(min(n, |Σ|))**. The 128-slot array version stops working.

**"Can you decide it online, as characters stream in?"**
Yes, and this is a nice property to point out: the algorithm never revisits a position, and
once a prefix violates the condition, no suffix can repair it. So it can emit `False` the
instant it knows, with O(|Σ|) memory and no buffering.

**"Can you do it with one dictionary and one set?"**
Yes: keep `s_to_t` plus a `used_targets` set, and when `a` is unseen, reject if `b` is already
in `used_targets`. It is the same information in a slightly leaner container. The two-map form
is preferable because it generalises to "return the mapping" for free.

---

# 21. Alternative Optimal Approach

**Canonical form: replace every character by the index of its first occurrence, then compare.**

`"paper"` → `[0, 1, 0, 3, 4]`, `"title"` → `[0, 1, 0, 3, 4]`. Equal, so isomorphic.
`"ab"` → `[0, 1]`, `"aa"` → `[0, 0]`. Different, so not isomorphic — the injectivity failure
shows up automatically, with no second map and no explicit reverse check.

```python
from typing import List


def first_occurrence_pattern(word: str) -> List[int]:
    """Replace every character by the index where that character first appears."""
    first_index = {}
    pattern = []
    for i, ch in enumerate(word):
        if ch not in first_index:
            first_index[ch] = i
        pattern.append(first_index[ch])
    return pattern


class Solution:
    def isIsomorphic(self, s: str, t: str) -> bool:
        if len(s) != len(t):
            return False
        return first_occurrence_pattern(s) == first_occurrence_pattern(t)
```

**Why it is correct.** The canonical form records, for each position, the earliest position
holding the same character. Two strings have the same canonical form exactly when they have
the same equality-of-positions relation — which is condition `P` from section 5, and section 5
showed `P` is equivalent to isomorphism. Both directions of the bijection are enforced at once
because the canonical form is symmetric by construction: neither string's characters appear in
it at all, only their repeat structure.

- **Time:** O(n) — one pass per string to build the patterns, one pass to compare.
- **Space:** O(n) for the two integer lists, plus O(min(n, |Σ|)) for the index dictionaries.

**When to prefer which.** The two-map version is better for *this* problem: it is O(1) space,
it short-circuits on the first contradiction instead of always building two full lists, and it
hands you the actual mapping if a follow-up asks. The canonical form is better the moment you
need to **group or hash** strings by isomorphism class, because it turns "are these two
equivalent?" into "are these two equal?", which a dictionary can answer for many strings at
once.

**A third one-liner worth recognising but not writing:**

```python
len(set(zip(s, t))) == len(set(s)) == len(set(t))
```

`set(zip(s, t))` is the set of distinct aligned pairs. If the renaming is a well-defined
function, each distinct character of `s` contributes exactly one pair, so the pair count
equals `len(set(s))`; if it is injective, the same argument on the other side gives
`len(set(t))`. Both equalities together are exactly the bijection condition. It is correct,
it is O(n), and it silently returns nonsense if the lengths differ (because `zip` truncates) —
recognise it in someone else's code, but do not offer it as your interview answer, because you
will be asked to prove it and the proof takes longer than writing the two maps.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Two hash maps, `s→t` and `t→s`, checked in one pass
**Brute Force:** For every pair of positions, require `s[i]==s[j]` **iff** `t[i]==t[j]`
**Brute Time:** O(n²) — `n(n-1)/2` pairs, ≈108 s at `n = 5×10^4`
**Bottleneck:** A character-level question re-answered at every position pair; at most 128
distinct characters but a billion comparisons
**Key Insight:** "No two characters may map to the same character" is an **injectivity**
requirement, and a dictionary enforces only "one key, one value" — you must add the inverse
**Optimal Algorithm:** For each aligned pair `(a, b)`: fail if `s_to_t[a]` exists and differs
from `b`, fail if `t_to_s[b]` exists and differs from `a`, else store both
**Optimal Time:** O(n) expected
**Optimal Space:** O(1) — at most 128 entries per map (O(min(n, |Σ|)) in general)
**Invariant:** Before index `k`, the two maps are exact inverses holding the pairs
`(s[i], t[i])` for `i < k`, so the renaming so far is a bijection
**Main Edge Case:** `s = "ab"`, `t = "aa"` → `False` — one map wrongly says `True`
**Main Coding Trap:** Both direction checks must run **before** both writes, and direction 2
must consult `t_to_s`, not `s_to_t`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`, and no
notebooks. Searching by title, by the LeetCode slug `isomorphic-strings`, by problem number
205, and by the normalised filename found nothing to compare against.

If an implementation shows up here later, the three things to check are: (a) does it maintain
**two** maps (or a map plus a used-target set), or does a single dictionary silently accept
`"ab"` / `"aa"`; (b) does it index a fixed array by `ord(c) - ord('a')`, which breaks on the
digits and punctuation the constraints allow; and (c) does the injectivity check use an
O(1) inverse lookup rather than `b in s_to_t.values()`, which would quietly make the loop body
non-constant.
