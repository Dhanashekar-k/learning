# Group Anagrams

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/group-anagrams
**Topics:** Array, Hash Table, String, Sorting
**Main Pattern:** Hash Map keyed by a canonical form (signature bucketing)
**CSV Position:** 5
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed a list of strings. Two strings belong together when one is a rearrangement of
the other — same letters, same multiplicities, order irrelevant. We must hand back a list of
buckets such that every input string sits in exactly one bucket, and two strings share a
bucket precisely when they are rearrangements of each other.

The wording details that change the code:

- **"in any order"** applies twice — the buckets can come back in any order, and the strings
  inside a bucket can come back in any order. This is a much bigger licence than it looks: it
  means whatever arbitrary order a hash table happens to produce is already an accepted
  answer, and we never have to sort anything for presentation.
- **The output is a partition, not a selection.** Every input string appears exactly once
  somewhere in the output. Nothing is filtered out, nothing is merged away.
- **Duplicates survive.** `["ab", "ab"]` must return `[["ab", "ab"]]`, not `[["ab"]]`. A word
  is an anagram of itself, so identical copies land in the same bucket and both are printed.
  If you build the buckets with a `set`, you silently fail this.
- **The empty string is legal** (`0 <= strs[i].length`) and Example 2 is exactly `[""]`. The
  empty string is an anagram of the empty string and of nothing else, so all empty strings in
  the input form one bucket together.
- **Alphabet is fixed:** lowercase English letters only. Twenty-six symbols, known in advance.
  That single fact is what makes an O(k) fingerprint per word possible instead of O(k log k).

Constraints: `1 <= len(strs) <= 10^4`, `0 <= len(strs[i]) <= 100`. So there are at most
10⁴ words and at most 10⁶ characters in total across the whole input.

What actually makes this hard is not the anagram test — everybody can write that. It is that
"is an anagram of" is a *relation between two strings*, and the output demands *groups*.
Turning a pairwise relation into groups is where the O(n²) trap lives, and escaping it needs
one specific idea: replace the pairwise test with a per-string **canonical form**.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it as a partition problem and say the word "equivalence" — anagram-ness is
   reflexive, symmetric and transitive, so the groups are well-defined and disjoint.
2. Pin down the alphabet, because the answer genuinely differs for 26 lowercase letters
   versus arbitrary Unicode.
3. Confirm the two freedoms (group order, in-group order) and the one obligation
   (duplicates are kept).
4. Run a three-word example by hand.
5. Name the quadratic baseline and its cost before improving it.

Something you could actually say:

> "So I need to partition the strings into anagram classes. Anagram-ness is an equivalence
> relation, so the classes are well-defined and I don't have to worry about a word belonging
> to two groups. Take `["eat", "tea", "bat"]` — `eat` and `tea` are the same multiset of
> letters, `bat` isn't, so I get two groups. The naive thing is: keep a list of groups, and
> for each new word compare it against one representative of each existing group. That's
> quadratic in the number of words, and each comparison itself costs a sort. Before I optimise
> that — can I assume lowercase ASCII only, or should I handle arbitrary characters? And do I
> keep duplicate strings, or collapse them?"

That last pair of questions is not filler. The alphabet decides between two different optimal
solutions, and duplicates decide between `list` and `set` as the bucket type.

---

# 3. Clarifying Questions

- Is the alphabet really restricted to lowercase `a`–`z`, or could uppercase, digits, spaces
  or Unicode appear? (Fixed small alphabet → counting array. Open alphabet → sorted key or a
  `Counter`-based key.)
- Should identical strings be preserved as separate entries, or deduplicated?
- Does the order of the groups matter — for instance, ordered by first appearance in the input?
- Is the comparison case-sensitive, if uppercase were ever allowed?
- Roughly what is the shape of the input — many short strings, or few long ones? (That decides
  whether the `k log k` sort factor is worth removing.)

**Which constraints actually decide the algorithm:** `n` up to `10^4` makes the all-pairs
approach about 5×10⁷ string comparisons, each up to 100 characters — on the order of 10⁹
character operations in Python, which is far past the time limit. Total input size is bounded
by 10⁴ × 100 = 10⁶ characters, which tells us a single pass over every character is cheap and
therefore that the target complexity is "linear in the total number of characters". The fixed
26-letter alphabet tells us a count vector is a *complete* fingerprint of constant width, so
we can build that fingerprint in O(k) rather than paying O(k log k) to sort. Strings up to
length 100 mean the per-word work is not negligible — complexity has to be stated in terms of
both `n` and `k`, and saying just "O(n)" here is wrong.

---

# 4. What Should I Notice?

### "Group the anagrams together" — this is bucketing by an equivalence relation

Anagram-ness satisfies the three equivalence properties: a word is an anagram of itself; if
`a` rearranges to `b` then `b` rearranges to `a`; and if `a` and `b` share a letter multiset
and so do `b` and `c`, then so do `a` and `c`. That matters practically, not just formally: it
guarantees a word cannot belong to two groups, so a greedy "drop it in the first matching
bucket" strategy is safe, and — more importantly — it means the relation can be represented by
a **function**. Whenever a problem asks you to group by an equivalence relation, the move is
always the same: find a `canonical(x)` such that `canonical(a) == canonical(b)` exactly when
`a` and `b` are related, then group by that value. The pairwise test disappears.

### "You can return the answer in any order"

An interviewer writes this when the intended solution produces groups in an order nobody can
predict — i.e. hash-table iteration order. It is a strong hint that the reference solution is
a dictionary keyed by something, and it also tells you not to waste time sorting output.

### "Consist of lowercase English letters" plus length ≤ 100

The alphabet size is a compile-time constant. A word's entire anagram identity is its vector
of 26 letter counts, and that vector is built with one pass over the word. If the alphabet
were unbounded, a fixed-width count array would be impossible and you would fall back to
sorting the word (O(k log k)) or to a hashable `Counter`. So this line in the statement is
what unlocks the strictly linear variant.

### The output type is `List[List[str]]`, not counts or keys

We must return the original strings, so the map's value is a list of the actual words we were
given. That is why the canonical form is only a *key* — it is never returned, and it never
replaces the word.

### `n` up to 10⁴ but total characters only up to 10⁶

Two different sizes appear in this problem and they behave differently. Anything quadratic in
`n` is dead. Anything linear in the total character count is essentially free. That gap tells
you exactly which loop to attack: the loop over *groups*, not the loop over *characters*.

---

# 5. Brute-Force Approach

## Intuition

Build the groups incrementally. Keep a list of groups discovered so far. For each new word,
walk the existing groups and ask "does this word belong here?" Because every member of a group
is an anagram of every other member (transitivity again), comparing against a single
representative — say the group's first element — is enough; there is no need to check the
whole group. If some group matches, append the word there. If none matches, the word starts a
new group of its own.

The anagram test itself is the obvious one: two words are anagrams exactly when their sorted
character sequences are identical.

## Algorithm

1. Start with an empty list `groups`.
2. For each `word` in `strs`:
3. &nbsp;&nbsp;For each `group` already in `groups`:
4. &nbsp;&nbsp;&nbsp;&nbsp;If `sorted(group[0]) == sorted(word)`, append `word` to that group and stop scanning.
5. &nbsp;&nbsp;If no group matched, append `[word]` as a brand-new group.
6. Return `groups`.

## Python Code

```python
from typing import List


class Solution:
    def groupAnagrams(self, strs: List[str]) -> List[List[str]]:
        groups: List[List[str]] = []

        for word in strs:
            placed = False
            for group in groups:
                # Every member of a group is an anagram of every other member,
                # so comparing against the first member is enough.
                if sorted(group[0]) == sorted(word):
                    group.append(word)
                    placed = True
                    break
            if not placed:
                groups.append([word])

        return groups
```

## Time Complexity

Let `n = len(strs)` and `k` be the maximum word length.

The outer loop runs `n` times. The inner loop runs over the groups that exist so far. The
worst case for the number of groups is "every word is its own class" — for example
`["a", "b", "c", ...]` — because then the `i`-th word compares against all `i` previously
created groups and never breaks early. Summing, that is `0 + 1 + 2 + ... + (n-1) = n(n-1)/2`
comparisons, i.e. Θ(n²) of them.

Each comparison sorts two words of length up to `k`, costing O(k log k), and then compares two
length-`k` lists, costing O(k). So the total is **O(n² · k log k)**.

With `n = 10^4` and `k = 100`, that is roughly 5×10⁷ comparisons, each doing hundreds of
character operations — comfortably 10⁹–10¹⁰ elementary steps. Not close to feasible.

An obvious partial repair is to pre-sort every word once, storing `signature[i] = sorted(strs[i])`,
which removes the repeated sorting: `O(n · k log k)` for the preprocessing plus `O(n² · k)` for
the comparisons. That is better, and it is worth mentioning out loud, but it is still quadratic
in `n` — about 5×10⁷ × 100 character comparisons. The `n²` is the real enemy, not the sort.

## Space Complexity

**O(n · k)** for the output itself, which we have to produce regardless. Auxiliary space beyond
the output is **O(k)** — the two temporary sorted lists created by each comparison, which are
discarded immediately. Nothing else scales.

## Why This Approach Is Too Slow / Not Ideal

Two concrete pieces of wasted work, and it is worth separating them because they get fixed by
the same idea:

1. **`sorted(word)` for the current word is recomputed on every group comparison.** If the
   word ends up in the 500th group, we sorted the same string 500 times and got the same
   answer 500 times.
2. **More fundamentally, the inner loop is a lookup done by linear scan.** We are asking
   "which existing group has representative-signature equal to mine?" — that is a search for
   one specific key among the groups, executed by touching every group in turn. It is the exact
   shape of a dictionary lookup being simulated with an array walk, and it costs O(number of
   groups) every time instead of O(1).

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The inner loop performs a **membership query on a collection of groups**, and it performs it
`n` times, each time from scratch, each time in linear time. Nothing learned by one query is
reused by the next: after placing word 300, we still have no index that lets word 301 jump
straight to its home. Every word rediscovers the layout of the group list by walking it.

On top of that, the *only* thing the inner loop actually uses from each group is the group's
signature — one derived value per group. We recompute those derived values (or at least
re-touch them) on every single scan, for every single word.

So the repeated work is: recomputing a canonical form, and scanning a container to find the
entry that matches it.

## What information do I wish I had?

> "Given a word, I wish I could compute one value from that word alone — not from any
> comparison with another word — and use that value to jump directly to the group it belongs
> to, without ever looking at the other groups."

Unpacking that wish reveals the requirement precisely. I need a function `f` on strings with
**both** directions of the following property:

- if `a` and `b` are anagrams, then `f(a) == f(b)` — otherwise a group gets split;
- if `f(a) == f(b)`, then `a` and `b` are anagrams — otherwise two different groups get merged,
  which is a wrong answer, not just an inefficiency.

That is exactly "`f` is a complete invariant of the anagram relation", or in plain interview
language, a **canonical form** or **signature**. The pairwise relation becomes an equality of
values, and equality of values is what hash tables index on.

This is also the moment to reject the *lossy* signatures that candidates reach for:

- **Sum of character codes.** `"ad"` gives 97 + 100 = 197 and `"bc"` gives 98 + 99 = 197. Not
  anagrams, same key — they would be merged. Fails the second direction.
- **XOR of character codes.** Same disease; any two multisets with the same XOR collide, and
  `"abc"` vs `"cba"` sharing a key is not evidence that a non-anagram pair cannot.
- **Product of a prime per letter.** This one is actually injective by unique factorisation,
  so it is mathematically correct — but for a 100-character word the product exceeds 2⁶⁴ and
  overflows in C++/Java (silent wrong answer), while in Python it becomes a big integer whose
  multiplication and hashing are no longer O(1). It is a fun answer and a bad engineering one.
- **Set of distinct letters.** `"ab"` and `"aab"` have the same letter set and are not
  anagrams. Multiplicity matters; a set throws it away.

Two signatures survive scrutiny:

- **The sorted string.** `sorted("eat") == sorted("tea") == ['a','e','t']`. Correct in both
  directions because sorting is a canonical representative of a multiset. Costs O(k log k).
- **The 26-slot count vector.** `(1,0,0,0,1,0,...,1,...)`. Correct in both directions because a
  multiset over a finite alphabet *is* its count vector. Costs O(k + 26).

## What data structure or technique provides that?

A **hash map from signature → list of original words**, in Python a `defaultdict(list)`. One
pass over the input: compute the word's signature, append the word to `groups[signature]`. At
the end, `list(groups.values())` is the answer.

The value must be a **list**, not a set: duplicates are part of the required output.

The key must be **hashable**, which is why the count vector is converted with `tuple(counts)`
— a Python `list` is mutable and therefore unhashable, and using one raises
`TypeError: unhashable type: 'list'`. For the sorted-string signature the same issue applies
to `sorted(word)` (a list), so you write `''.join(sorted(word))`.

## What complexity does that remove?

It removes the inner loop entirely, which is the whole `n²`:

| | brute force | hash map + sorted key | hash map + count key |
|---|---|---|---|
| find the right group | O(#groups) scan | O(1) expected | O(1) expected |
| per-word signature cost | recomputed per comparison | O(k log k) once | O(k + 26) once |
| total | O(n² · k log k) | O(n · k log k) | O(n·26 + total characters) |

The count-vector version reduces the total work to *one pass over every input character plus a
constant 26 slots per word* — which, as section 11 argues, is within a constant factor of the
information-theoretic minimum, because you cannot decide anagram classes without reading every
character.

---

# 7. Optimal Approach

## Core Idea

Give every word a fingerprint that depends only on its multiset of letters, then throw the
words into a dictionary keyed by that fingerprint. Words that are anagrams collide by
construction; words that are not, cannot collide. The dictionary's buckets *are* the answer.

The fingerprint: a 26-element tuple where slot `i` is the number of occurrences of the `i`-th
lowercase letter.

## Why This Works

`counts(w)` is exactly the multiset of characters of `w`, written down in a fixed order.

- Rearranging a word permutes its positions, which cannot change how many times each letter
  occurs. So anagrams always produce identical tuples — no group is ever split.
- Conversely, if two words have identical count tuples then they contain each letter the same
  number of times, so one can be produced from the other by a permutation of positions — they
  really are anagrams. (Equal tuples also force equal lengths, since the length is the sum of
  the counts, so a length mismatch can never sneak through.) No two groups are ever merged.

Both directions hold, so bucket membership and anagram-class membership are literally the same
relation.

## Invariant

**After processing the first `i` words of `strs`, `groups` maps each distinct count-tuple
occurring among `strs[0..i-1]` to the list of exactly those words in `strs[0..i-1]` whose count
tuple equals it, in their original input order — and to nothing else.**

Three things fall straight out of this:

- The values of `groups` always form a partition of the processed prefix: each word was
  appended to exactly one list, so nothing is lost and nothing is duplicated.
- Because Python dictionaries preserve insertion order, the groups come out ordered by the
  first appearance of each class, and each group is in input order. The problem does not
  require this, but it is a free, deterministic property worth knowing for follow-ups.
- Duplicate identical strings are appended twice to the same list, which is precisely the
  required behaviour.

---

# 8. Step-by-Step Optimal Algorithm

1. Create `groups = defaultdict(list)`, mapping a 26-tuple key to a list of words.
2. For each `word` in `strs`:
3. &nbsp;&nbsp;Allocate a fresh `counts = [0] * 26`. **Fresh, inside the loop** — reusing one
   array across iterations accumulates counts from previous words.
4. &nbsp;&nbsp;For each character `ch` in `word`, increment `counts[ord(ch) - ord('a')]`.
5. &nbsp;&nbsp;Convert to a hashable key: `key = tuple(counts)`.
6. &nbsp;&nbsp;Append: `groups[key].append(word)`. With `defaultdict`, a missing key creates an
   empty list automatically, so there is no "first time" special case.
7. After the loop, return `list(groups.values())`.

Note what step 4 does for the empty string: the loop body never executes, `counts` stays all
zeros, and every empty string maps to the all-zeros key. They group together, and they group
with nothing else, because any non-empty word has at least one positive count.

---

# 9. Optimal Python Solution

```python
from typing import List
from collections import defaultdict


class Solution:
    def groupAnagrams(self, strs: List[str]) -> List[List[str]]:
        groups = defaultdict(list)  # canonical letter-count key -> words with that key

        for word in strs:
            counts = [0] * 26
            for ch in word:
                counts[ord(ch) - ord('a')] += 1
            key = tuple(counts)  # tuple is hashable, list is not
            groups[key].append(word)

        return list(groups.values())
```

---

# 10. Optimal Complexity

Let `n = len(strs)`, `k` = maximum word length, and `T` = total number of characters across all
words (`T <= n * k <= 10^6` here).

## Time Complexity

Per word we do three things:

- allocate and zero a 26-element list: Θ(26), independent of the word;
- one pass over the word incrementing counters: Θ(len(word)), each increment O(1);
- build a 26-tuple and hash it: Θ(26) to copy, Θ(26) to hash, then an expected-O(1) probe into
  the dictionary and an amortised-O(1) `list.append`.

Summing over all words: `Θ(26n) + Θ(T) + Θ(26n)` = **Θ(n·26 + T)**, which, treating the
alphabet size as the constant it is, is **O(n + T)** — linear in the size of the input.

Written in the `n`/`k` notation interviewers usually expect, that is **O(n · k)**, and it is
worth saying the sharper version out loud, because `T` can be much smaller than `n·k` when most
words are short.

The `append` bound is *amortised* O(1), not worst case: a Python list occasionally reallocates
and copies, but the copies are geometric, so `m` appends cost O(m) in total. The dictionary
probe is *expected* O(1) — with adversarially chosen keys it can degrade, though 26-tuples of
small integers are not adversarial in practice.

## Space Complexity

The output holds references to all `n` original strings in `n` list slots: **O(n)** references,
plus the strings themselves which we did not allocate.

Auxiliary space beyond the output is the dictionary's keys: one 26-tuple per *distinct anagram
class*, so **O(26 · c)** where `c ≤ n` is the number of classes — **O(n)** with a constant of
26 integers per class. The temporary `counts` list is Θ(26) and is replaced each iteration.

Total: **O(n · 26)** auxiliary in the worst case where every word is its own class.

---

# 11. Why Is This Optimal?

There is a defensible lower bound here. Any correct algorithm must read every character of
every word: if it skipped a single character position of a single word, an adversary could
change that character to a different letter, moving the word into a different anagram class
(or out of one), and the correct output would change without the algorithm being able to tell.
So **Ω(T)** character reads are necessary, where `T` is the total input length. It must also
produce `n` output entries, giving **Ω(n)** on top. Our algorithm runs in Θ(T + 26n), which is
within a constant factor of Ω(T + n). So it is asymptotically optimal.

The honest caveats:

- The constant 26 is not free. For 10⁴ single-character words, `T = 10^4` but we still do
  26 × 10⁴ ≈ 2.6×10⁵ units of work zeroing and hashing tuples. In that regime the sorted-string
  key is genuinely faster in wall-clock terms. The count vector wins when `k` is large relative
  to 26 — which is the case at the stated maximum of 100.
- The Θ(n) space is not avoidable while keeping linear time: an O(1)-space method would have to
  compare words against each other, which is the quadratic approach again.

---

# 12. Correctness Reasoning

Let `f(w)` denote the 26-tuple of letter counts of `w`, and let `~` denote "is an anagram of".

**Step 1 — `f` is a complete invariant of `~`.**
If `w ~ v`, then `v` is a permutation of `w`'s positions. Permuting positions does not create or
destroy occurrences of any letter, so `f(w) = f(v)`. Conversely, suppose `f(w) = f(v)`. Then for
every letter `c`, `w` and `v` contain `c` the same number of times. Lay out for each letter the
positions where it occurs in `w` and in `v`; these two position sets have equal size for every
letter, so we can pair them up letter by letter, and the resulting global pairing is a bijection
between positions of `w` and positions of `v` that maps every position to one holding the same
letter. That bijection is a permutation witnessing `w ~ v`. (Lengths automatically agree, since
`len(w) = sum(f(w)) = sum(f(v)) = len(v)`.)

**Step 2 — no class is split.** Two anagrams produce equal keys by Step 1, and equal keys index
the same dictionary entry, so they are appended to the same list. Therefore every anagram class
lives entirely inside one output group.

**Step 3 — no two classes are merged.** Two words in the same output group were appended under
the same key, so `f(w) = f(v)`, so `w ~ v` by Step 1. Therefore every output group lies entirely
inside one anagram class.

Steps 2 and 3 together say each output group is exactly one anagram class.

**Step 4 — every input word appears exactly once.** The loop visits each word once and performs
exactly one `append`. No word is skipped, none is added twice, none is removed. So the output is
a genuine partition of the input multiset — including duplicate identical strings, which are
appended independently and therefore both appear.

**Step 5 — termination.** A `for` loop over a finite list with an inner `for` over a finite
string; no recursion, no back-jumps, no unbounded loop.

**Step 6 — the empty string.** With `word = ""`, the inner loop does not execute and the key is
the all-zeros tuple. Any non-empty word has some positive count, so its key differs. Hence all
empty strings form exactly one group, matching Example 2's `[[""]]`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single word | `["a"]` → `[["a"]]` | Code that only creates a group when a *second* match arrives | The first word creates its bucket via `defaultdict`; no match is ever required |
| Empty string present | `[""]` → `[[""]]` | Sorting/indexing code that assumes at least one character | Inner loop runs zero times; the all-zeros key is a perfectly valid key |
| Several empty strings | `["", ""]` → `[["", ""]]` | Treating `""` as "no key" and dropping it | Both map to the same all-zeros key and land in one bucket |
| Exact duplicates | `["ab", "ab", "ab"]` → one group of 3 | Using a `set` as the bucket, collapsing to `["ab"]` | Bucket is a `list`; `append` keeps every copy |
| No anagrams at all | `["a", "b", "c"]` → 3 singleton groups | A "merge into the first group" bug, or forgetting to create new groups | Three distinct keys → three distinct buckets |
| Same letters, different counts | `["ab", "aab"]` → 2 groups | A key based on the *set* of distinct letters merges them | Counts differ in slot `a` (1 vs 2), so the tuples differ |
| Non-anagrams with equal ASCII sum | `["ad", "bc"]` (both sum to 197) → 2 groups | A sum-of-codes or XOR "hash" key merges them into one group | The count tuples differ in four slots; no lossy arithmetic is involved |
| Maximum-length words | `["a"*100, "a"*100]` → one group | Fixed-size buffers, or prime-product keys overflowing 64 bits | Counts are Python ints in a fixed 26-slot tuple; length has no effect on key width |

---

# 14. Dry Run the Optimal Solution

`strs = ["eat", "tea", "tan", "ate", "nat", "bat"]`

The real key is a 26-tuple; below it is abbreviated as the non-zero slots only, e.g.
`a1e1t1` means "one `a`, one `e`, one `t`, zeros everywhere else".

| step | word | counts built | key (abbrev.) | key already present? | `groups` after this step |
| ---- | ---- | ------------ | ------------- | -------------------- | ------------------------ |
| 1 | `eat` | e→1, a→1, t→1 | `a1e1t1` | no | `{a1e1t1: [eat]}` |
| 2 | `tea` | t→1, e→1, a→1 | `a1e1t1` | **yes** | `{a1e1t1: [eat, tea]}` |
| 3 | `tan` | t→1, a→1, n→1 | `a1n1t1` | no | `{a1e1t1: [eat, tea], a1n1t1: [tan]}` |
| 4 | `ate` | a→1, t→1, e→1 | `a1e1t1` | **yes** | `{a1e1t1: [eat, tea, ate], a1n1t1: [tan]}` |
| 5 | `nat` | n→1, a→1, t→1 | `a1n1t1` | **yes** | `{a1e1t1: [eat, tea, ate], a1n1t1: [tan, nat]}` |
| 6 | `bat` | b→1, a→1, t→1 | `a1b1t1` | no | `{a1e1t1: [...], a1n1t1: [...], a1b1t1: [bat]}` |

Return `[["eat","tea","ate"], ["tan","nat"], ["bat"]]`. LeetCode's sample output lists the same
three groups in a different order and with different in-group orders — both are accepted,
which is what "in any order" buys us.

Notice steps 2 and 5: the word never gets compared against `eat` or `tan`. It computes its own
key and the dictionary does the finding.

---

# 15. How I Would Explain This While Coding

> "The brute force keeps a list of groups and, for each word, scans the groups comparing
> against a representative. That's O(n²) group comparisons and each one sorts, so it's far too
> slow at n = 10⁴. The reason it's slow is that finding the right group is being done by linear
> search, when it should be a lookup. To make it a lookup I need a key computable from a single
> word — a canonical form where two words get the same key exactly when they're anagrams.
> Sorting the word works and gives O(k log k). But since the alphabet is fixed at 26 lowercase
> letters, I can do better: the vector of letter counts is a complete fingerprint, and I build
> it in one pass over the word. I'll use a `defaultdict(list)` keyed by that count vector
> converted to a tuple — it has to be a tuple because lists aren't hashable — and append each
> word to its bucket. At the end the dictionary's values are the groups. That's one pass over
> every character, so O(total characters + 26n) time, and O(26 × number of classes) extra space
> for the keys. Duplicates are preserved because the buckets are lists, and the empty string is
> fine because it just maps to the all-zeros key."

---

# 16. How I Should Code It in an Interview

1. `from collections import defaultdict` at the top. Say why: it removes the
   "does this key exist yet?" branch, which is where off-by-one style bugs creep into
   group-building code.
2. Declare `groups = defaultdict(list)` and **say what the key means out loud**: "26 letter
   counts, as a tuple". If you can't state what the key means, you will not be able to defend
   its correctness.
3. Write the outer `for word in strs:` and, as the very first line of its body,
   `counts = [0] * 26`.
4. Inner loop `for ch in word: counts[ord(ch) - ord('a')] += 1`.
5. `key = tuple(counts)`, then `groups[key].append(word)`.
6. `return list(groups.values())`.

Order-of-operations and detail traps that actually bite here:

> **Allocate `counts` inside the outer loop, not above it.** Hoisting it is the single most
> common bug in this problem: the counts from `"eat"` are still there when `"tan"` arrives, so
> `"tan"` gets key `a2e1n1t2`, every word after the first gets a unique polluted key, and you
> return `n` singleton groups. It fails silently — no exception, just a wrong answer.

> **`tuple(counts)`, not `counts`.** Using the list directly raises
> `TypeError: unhashable type: 'list'` the moment you index the dict. It is an instant fix if
> you know it and a lost minute if you don't.

> **Append the original `word`, never the key or the sorted form.** The output must contain the
> input strings verbatim. Writing `groups[key].append(key)` or `.append(''.join(sorted(word)))`
> passes your mental model and fails every test.

> **Use a `list` for the bucket, not a `set`.** `["ab","ab"]` must come back as a two-element
> group. A set silently deduplicates and there is no error to tell you.

> **`ord(ch) - ord('a')` assumes lowercase.** If an uppercase letter ever appears, the index is
> negative — `ord('A') - ord('a') == -32` — and Python's negative indexing happily writes into
> `counts[-32]` with no `IndexError`. That is a silent corruption, not a crash. Say this out
> loud and add a `.lower()` normalisation if the interviewer relaxes the alphabet.

> **`list(groups.values())`, not `groups.values()`.** The view object usually works on the
> judge, but the declared return type is `List[List[str]]` and materialising it costs nothing.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
strs = ["eat","tea","tan","ate","nat","bat"]
Expected: three groups — {eat,tea,ate}, {tan,nat}, {bat}
The happy path with two multi-member groups and one singleton. Catches the hoisted-counts bug,
which turns this into six singleton groups.
```

```text
strs = [""]
Expected: [[""]]
The empty string. Catches code that skips empty words, or that keys on word[0], or that treats
"no characters" as "no key".
```

```text
strs = ["ab","ab","ab"]
Expected: [["ab","ab","ab"]]
Exact duplicates. Catches using a set as the bucket, or deduplicating "to be tidy".
```

```text
strs = ["ad","bc"]
Expected: two separate groups
Both words have ASCII sum 197. Catches any lossy key — sum of codes, XOR, or a hand-rolled
polynomial hash used as if it were a canonical form.
```

```text
strs = ["ab","aab"]
Expected: two separate groups
Same distinct-letter set, different multiplicities, and different lengths. Catches a key built
from set(word), and catches any signature that ignores repetition.
```

---

# 18. Common Interview Mistakes

- **Allocating the 26-slot array once, outside the word loop.** Counts leak between words. The
  output is wrong but plausible-looking, which makes it hard to spot without a trace.
- **Inventing a lossy signature** — summing character codes, XOR-ing them, multiplying them
  without primes — and calling it a hash. Grouping requires a *canonical form*, not a hash: two
  different classes sharing a value is a wrong answer, not a collision to be resolved. If you
  do use a hash, you must still verify equality inside the bucket.
- **Prime products.** Correct in theory, overflow in practice for 100-character words in
  fixed-width languages, and slow big-integer arithmetic in Python. Mention it as trivia, do
  not ship it.
- **Using a `set` for the bucket** and losing duplicate input strings.
- **Keying on `sorted(word)` directly** — that is a list, which is unhashable. It needs
  `''.join(...)` or `tuple(...)`.
- **Sorting the output to "make it deterministic".** It is not required and it adds
  O(n log n · k) for nothing. Only do it if the interviewer asks for a specific order.
- **Claiming O(n) time.** The per-word work is not constant; it is Θ(k). The honest statement is
  O(total characters + 26n), or O(n·k) if you prefer the coarse form. An interviewer who hears
  a flat "O(n)" for a string-grouping problem will probe it.
- **Comparing every pair of words** to build a graph and then running union-find or connected
  components. It is correct, it demonstrates knowledge, and it is O(n²·k) — strictly worse for
  an equivalence relation that admits a canonical form. Union-find is the tool for relations
  you *cannot* canonicalise.
- **Skipping the brute force** and writing the dictionary immediately. The problem is Medium
  because of the canonical-form insight; narrating the insight is the answer, and jumping to
  the code hides it.

---

# 19. Pattern Recognition

## Main Pattern

**Hash map keyed by a canonical form** — sometimes called signature bucketing or
group-by-key. Compute one derived value per item such that "same value" means "same group",
then let the dictionary do the grouping.

## What clues should make me think of it?

- The problem asks you to **group / cluster / partition** items rather than pick one.
- The grouping criterion is an **equivalence relation** — check reflexive, symmetric,
  transitive. If any one fails, this pattern does not apply and you probably want union-find or
  a graph traversal.
- The criterion **ignores some aspect of the item** (order of letters here; absolute position
  in "Group Shifted Strings"; case and whitespace in a normalisation problem). Whatever is
  being ignored tells you what the canonical form must erase.
- The statement says the output may be returned **in any order**, which is what you get from
  dictionary iteration.
- The brute-force inner loop is a **search for the matching bucket**, not a computation.

## When should I NOT use this pattern?

- When the relation is **not transitive** — for example "differs in at most one character".
  `abc` relates to `abd` (last character), and `abd` relates to `aad` (middle character), but
  `abc` and `aad` differ in two positions and are not related. There is no well-defined class,
  therefore no canonical form. Use union-find over explicit related pairs instead, and accept
  that you now have to *find* those pairs.
- When **no cheap canonical form exists**. Grouping graphs by isomorphism is the standard
  example: canonical labelling is not known to be polynomial, so you fall back on invariants
  plus explicit pairwise checks inside each bucket.
- When the keys are so large that storing them dominates memory. Then hash the canonical form
  down to a fixed-size digest and verify equality within buckets — at which point it is a hash,
  not a canonical form, and the in-bucket check becomes mandatory.

## Related pattern

**Union-find / connected components** solves the same "partition by a relation" shape, but it
consumes explicit pairs and costs near-O(α) per union. It is what you reach for exactly when
the canonical form does not exist. Also directly adjacent: *Group Shifted Strings* (key = the
tuple of consecutive character differences mod 26), *Isomorphic Strings* (key = the pattern of
first-occurrence indices), and *Find Duplicate File in System* (key = file content). Same
skeleton every time — only the definition of `canonical(x)` changes.

---

# 20. Interview Follow-Ups

**"What if the strings can contain arbitrary Unicode, not just `a`–`z`?"**
The 26-slot array dies. Two replacements: `''.join(sorted(word))`, which costs O(k log k) and
works for any comparable characters; or a `Counter`-based key,
`key = tuple(sorted(Counter(word).items()))`, which costs O(k + d log d) where `d` is the number
of distinct characters in the word. The `Counter` version wins when words are long but use few
distinct characters.

**"Return the groups ordered by first appearance in the input."**
Already true. Python dictionaries have preserved insertion order since 3.7, and each key is
first inserted at the first word of its class, so `list(groups.values())` is exactly that
ordering. Say this rather than adding bookkeeping — but say it as a language guarantee, not an
accident.

**"Make it case-insensitive and ignore spaces and punctuation."**
Normalise before fingerprinting: `cleaned = [c for c in word.lower() if c.isalpha()]`, then
count. The group still stores the *original* word; only the key uses the cleaned form. Worth
noting explicitly that key-normalisation and output-value are independent choices.

**"What if `strs` doesn't fit in memory?"**
Compute `(canonical_key, word)` pairs streaming, external-sort by key, then a linear scan emits
each run of equal keys as a group. This is the classic map-reduce shuffle: the canonical form is
the reducer key, so the framework's group-by does the work. Cost is dominated by the external
sort, O(T log T) I/O-bounded.

**"Can you do it without extra space?"**
Not in linear time. Sorting the array by canonical key in place gives O(n·k log k) to build keys
plus O(n log n · k) for the comparison sort, then one linear scan to cut it into runs — but you
still need somewhere to hold the keys unless you recompute them inside every comparison, which
is far worse. There is no O(1)-space linear-time method.

---

# 21. Alternative Optimal Approach

**Hash map keyed by the sorted string.**

```python
from typing import List
from collections import defaultdict


class Solution:
    def groupAnagrams(self, strs: List[str]) -> List[List[str]]:
        groups = defaultdict(list)
        for word in strs:
            groups[''.join(sorted(word))].append(word)
        return list(groups.values())
```

- Time: **O(n · k log k)** — the sort per word dominates; the dictionary work is unchanged.
- Space: **O(n · k)** for the keys, since each key is a full-length string rather than a
  fixed 26-slot tuple. Strictly worse than the count key when `k > 26`.

Why it is still worth knowing: it is three lines and essentially impossible to get wrong under
pressure — no index arithmetic, no fresh-array-per-iteration trap — it does not assume a fixed
alphabet (so it is the right answer to the Unicode follow-up), and for short words it is
measurably *faster* than the count version, because Python's `sorted` on a handful of
characters beats allocating and hashing a 26-tuple.

The count-vector version is the better answer for the stated constraints (`k` up to 100, well
above the alphabet size of 26) and is the one to present as optimal — but it is the same
canonical-form idea with a different representative, not a different algorithm.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Hash map keyed by a canonical form (26-letter count tuple)
**Brute Force:** Keep a list of groups; for each word, scan the groups and compare against each
group's representative
**Brute Time:** O(n² · k log k) — Θ(n²) comparisons when every word is its own class, each
sorting two length-`k` words
**Bottleneck:** Finding the right group is done by linear scan; the canonical form is
recomputed on every comparison
**Key Insight:** Anagram-ness is an equivalence relation, so replace the pairwise test with a
per-word canonical form `f` where `f(a) == f(b)` **iff** `a` and `b` are anagrams — and a
fixed 26-letter alphabet makes the letter-count vector such an `f`, computable in O(k)
**Optimal Algorithm:** One pass; build `counts[26]` per word, key on `tuple(counts)`, append the
word to `defaultdict(list)[key]`, return `list(groups.values())`
**Optimal Time:** O(total characters + 26n), i.e. O(n·k)
**Optimal Space:** O(26 × number of classes) ≤ O(26n) auxiliary, plus the output
**Invariant:** After `i` words, each key maps to exactly the words among `strs[0..i-1]` sharing
that letter multiset, in input order
**Main Edge Case:** `[""]` → `[[""]]`, and `["ad","bc"]` must stay split despite equal ASCII sums
**Main Coding Trap:** Allocate `counts = [0]*26` **inside** the loop, and key on `tuple(counts)`
— a list is unhashable

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — there is no source tree, no `.py`
module, and no notebook anywhere in it. Looking for this problem by title ("Group Anagrams"),
by LeetCode slug (`group-anagrams`), by problem number (49), and by the snake-case filename
convention used for these notes turned up nothing to compare against.

If an implementation shows up here later, the four things to check it against are: (a) is the
bucket a `list` rather than a `set`, so duplicate input strings survive; (b) is the count array
allocated fresh per word rather than hoisted above the loop; (c) is the key a genuine canonical
form rather than a lossy sum/XOR hash — feed it `["ad", "bc"]` to find out; and (d) does it
handle `[""]` without an index error or a dropped group.
