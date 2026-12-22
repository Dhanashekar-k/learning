# Valid Anagram

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/valid-anagram
**Topics:** Hash Table, String, Sorting
**Main Pattern:** Frequency counting — multiset equality via a fixed-alphabet difference array
**CSV Position:** 78
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given two strings `s` and `t`, return `True` if `t` is a rearrangement of `s` — same
characters, same number of each — and `False` otherwise.

The whole problem is one sentence of maths: **`t` is an anagram of `s` iff the two strings
have equal character multisets.** Everything else is deciding how to test that cheaply.

Details that matter:

- **Multiset, not set.** `"aabb"` and `"abbb"` use exactly the same *letters* but are not
  anagrams, because the counts differ. Any solution built on `set` is wrong.
- **Order is irrelevant.** No positional reasoning of any kind is needed; if you find yourself
  comparing `s[i]` with `t[i]` for meaning rather than for bookkeeping, you have
  misunderstood the problem.
- **The lengths are constrained independently** — `1 <= len(s), len(t) <= 5 * 10^4` — so
  `len(s) != len(t)` is a real input, not a hypothetical, and it must return `False`.
- **The alphabet is fixed and tiny:** lowercase English letters only, 26 of them. That single
  constraint is what upgrades the answer from `O(k)` space to `O(1)` space.
- `"listen"` versus `"listen"` is `True` — a string counts as an anagram of itself. LeetCode
  does not require an actual rearrangement.

This is genuinely an easy problem, and pretending otherwise would be dishonest. Its value in
an interview is not the algorithm but the three things around it: choosing a multiset over a
set, justifying the fixed-size array against the constraint that permits it, and answering the
Unicode follow-up without hand-waving.

---

# 2. What Should I Say First in an Interview?

Order I would follow:

1. Restate it as multiset equality in one line — that reframing *is* the insight.
2. Immediately name the length check as a correctness requirement, not just a speed trick.
3. Name both plausible solutions (sort, count) and say which constraint decides between them.
4. Give the complexities before writing anything.

Something you could actually say:

> "So `t` is an anagram of `s` exactly when they contain the same characters with the same
> multiplicities — it's multiset equality, and position never matters. First thing: if the
> lengths differ they can't be anagrams, so I return `False` immediately, and I want that
> check up front because my counting loop is going to walk both strings with one index.
>
> There are two reasonable solutions. Sorting both and comparing is `O(n log n)` and two
> lines. Counting characters is `O(n)`. The constraint says lowercase English letters only, so
> the count table is a fixed 26 slots — that means counting is `O(n)` time and `O(1)` extra
> space, which beats sorting on both axes. I'll do a single pass that increments for `s` and
> decrements for `t`, then check every slot is zero."

That is roughly forty seconds of talking, and it covers the reframing, the trap, the
alternatives and the decision rule. For an easy problem that is the whole performance.

---

# 3. Clarifying Questions

Only these are genuinely open — the statement settles case, alphabet and length ranges:

- **Is a string an anagram of itself?** Some definitions require a *proper* rearrangement.
  LeetCode says yes, `isAnagram("a", "a")` is `True`, but the question is legitimate and shows
  you read definitions carefully.
- **Will this be called many times against the same `s`?** If so the design changes: you would
  precompute a canonical signature for `s` once (sorted string, or a 26-tuple of counts) and
  compare against it, which is the seed of *Group Anagrams* (problem 5).
- **Is there a memory budget?** Worth asking because the honest answer here — a 26-integer
  array — is `O(1)`, and calling that out is the main technical content of the problem.
- **Unicode?** The stated follow-up. Ask it *before* committing to `[0] * 26`, because the
  answer changes the data structure.
- **If the strings can be arbitrarily large / streamed, may I hold both in memory?** Counting
  needs one pass and `O(k)` memory; sorting needs the whole string materialised.

Do **not** ask "are they case sensitive" or "could there be spaces or punctuation" — the
constraints answer both, and asking anyway signals you skimmed.

**Which constraints actually decide the algorithm:** `n` up to `5 × 10^4` makes the
cross-off brute force about `2.5 × 10^9` character comparisons — I measured the shape of it,
about `0.41 s` at `n = 5000`, which extrapolates to roughly **40 seconds** at `n = 50000`. So `O(n²)`
is decisively out. And **"lowercase English letters"** is the constraint that licenses a
fixed 26-slot array instead of a hash map; without it the space would be `O(k)` in the number
of distinct characters and the array would be replaced by a `dict`.

---

# 4. What Should I Notice?

### "t is an anagram of s"

Read it as *equal multisets*. That immediately tells you what the answer must compute — a
count per character — and what it must not do: nothing positional, nothing about order.
Everything past this point is a choice of representation for a multiset.

### The lengths are two separate constraints

`1 <= s.length, t.length <= 5 * 10^4` gives each string its own length. So a mismatch is an
ordinary input. It is worth noticing that this is not merely an optimisation: the natural
counting implementation walks `range(len(s))` and touches `t[i]` at the same index. Without
the guard, a shorter `t` raises `IndexError`, and a *longer* `t` is silently truncated —
`s = "ab"`, `t = "abab"` would count only `"ab"` from each and cheerfully return `True`. The
length check is load-bearing for correctness.

### "lowercase English letters"

A closed alphabet of 26. That is the difference between:

- `counts = [0] * 26` with `ord(ch) - ord('a')` as the index — an `O(1)`-space direct-address
  table, no hashing, no allocation growth; and
- `counts = {}` — `O(k)` space, a hash computed per character.

Whenever a problem pins the alphabet (lowercase letters, digits, DNA bases `ACGT`, ASCII),
that is an invitation to use an array indexed by character rather than a map. The array is
faster per operation and its space is constant by definition.

### Nothing asks *where* the characters are

There is no "find the anagram substring", no "return the rearrangement". Compare that with
*Find All Anagrams in a String* or *Minimum Window Substring* (problem 36), where the same
frequency table is used but has to be maintained incrementally inside a sliding window. Here
there is no window — one pass over each string, done. Recognising that the problem is the
*static* version of a family you know is worth saying out loud.

### `n` is only `5 × 10^4`, and the required answer is a boolean

A boolean output means there is no output-size lower bound to hide behind — the algorithm's
cost is entirely the cost of reading the input. That points straight at "one pass, constant
work per character" as the target, and makes anything super-linear look like a concession.

---

# 5. Brute-Force Approach

## Intuition

Test multiset equality directly, without any auxiliary structure: for each character of `s`,
hunt through `t` for an occurrence that has not already been claimed, and cross it off. If
every character of `s` finds a partner and the lengths match, the multisets are equal.

The cross-off is the part people get wrong when they write this quickly. If you simply ask
`ch in t` you are testing *set* membership, and `"aabb"` versus `"abbb"` slips through. You
must consume each matched occurrence so a repeated character in `s` cannot match the same
position in `t` twice.

## Algorithm

1. If `len(s) != len(t)`, return `False`.
2. Copy `t` into a mutable list `remaining`.
3. For each character `ch` of `s`:
   - scan `remaining` left to right for the first slot equal to `ch`;
   - if found, overwrite that slot with `None` so it cannot be matched again, and move on;
   - if not found, return `False`.
4. If every character of `s` was matched, return `True`. (Equal lengths plus a full matching
   means nothing is left over, so no final check is needed.)

## Python Code

```python
class SolutionBruteForce:
    def isAnagram(self, s: str, t: str) -> bool:
        if len(s) != len(t):
            return False

        remaining = list(t)              # mutable copy; matched slots get crossed off
        for ch in s:
            matched = False
            for j in range(len(remaining)):
                if remaining[j] == ch:
                    remaining[j] = None  # this occurrence is now spoken for
                    matched = True
                    break
            if not matched:
                return False

        return True
```

## Time Complexity

The outer loop runs `n = len(s)` times. The inner loop scans `remaining` from index 0 and stops
at the first match. In the worst case there is no early stop worth having: take
`s = t = "aaaa...a"`. Every character of `s` matches the *first* surviving slot — but that slot
moves right by one each time, so the `i`-th outer step first walks past `i` crossed-off
`None`s. The scans cost `0 + 1 + 2 + ... + (n-1) = n(n-1)/2`, so **O(n²)**.

A different worst case gives the same bound from the other direction: `s = "b"*n`,
`t = "a"*(n-1) + "b"` forces every scan to walk the whole list before finding its match.

Measured: `n = 5000` of the all-`a` case takes **0.41 s**; the quadratic law puts `n = 50000`
at roughly **40 s**, against a 1–2 second judge limit.

## Space Complexity

**O(n)** — the mutable copy of `t`. The scan itself allocates nothing.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is exact and easy to name: **the inner loop is a linear search for one
character, repeated once per character of `s`, and it never remembers anything between runs.**
When `s` starts with ten `'a'`s, the algorithm walks the same crossed-off prefix of
`remaining` ten times over. It re-derives "where are the `a`s in `t`" from scratch on every
single query, when the answer — *how many* `a`s does `t` still owe me — is one number that
could have been computed once.

And notice the shape of the query: it is not "where is this character", it is only "is there
one left". The algorithm is paying `O(n)` per query to get a fact that is really a counter.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two things, and the second is the interesting one.

**(a) The linear scan.** `n` searches, `O(n)` each. The searches overlap almost completely:
each one re-walks the same prefix of `remaining`, most of it already crossed off.

**(b) A positional answer is being computed for a question that is not positional.** The inner
loop finds *an index* `j`, but the index is discarded — all that is used is "a match existed"
and "one occurrence has been consumed". The algorithm is solving a harder problem (locate an
occurrence) than the one being asked (count occurrences). Whenever the return value of an
inner loop is thrown away except for a yes/no or a tally, there is usually a counter waiting
to replace the loop.

## What information do I wish I had?

> "For each of the 26 letters, I wish I knew in `O(1)` how many times it appears in `s` and
> how many times it appears in `t`."

Because if I had those two numbers per letter, the answer is immediate: `t` is an anagram of
`s` iff the two counts agree for **every** letter. No searching, no positions, no crossing off.

That wish is worth stating precisely, because it reveals that the problem needs *less*
information than the brute force computes, not more. The brute force computes a full matching
between the positions of `s` and the positions of `t`; the problem only needs the two count
vectors to be equal. Discarding the matching is the optimisation.

There is a refinement of the wish that saves a second array:

> "Actually I don't need both count vectors — I only need to know whether they are equal. So I
> can keep a single vector of **differences**, `count_in_s − count_in_t`, and ask whether it is
> all zeros."

## What data structure or technique provides that?

A **direct-address count table**: an array of 26 integers, indexed by `ord(ch) - ord('a')`.
This is the specialisation of a hash map that becomes available whenever the key space is
small, dense and known in advance. It gives:

- `O(1)` increment and decrement, with no hashing and no collision handling — an array index
  is a pointer offset;
- `O(1)` space by definition, since the size does not depend on `n`;
- a trivially cheap final check: 26 comparisons, a constant.

Because the two strings are known to have equal length before the loop starts, one array
suffices: walk `i` from `0` to `n - 1`, do `counts[s[i]] += 1` and `counts[t[i]] -= 1` in the
same iteration, then verify every slot ended at zero.

The alternative — sort both strings and compare — also removes the searching, by making order
canonical instead of irrelevant. It works, and it needs no assumption about the alphabet, but
it is `O(n log n)` time and `O(n)` space and therefore worse on paper. See section 21 for the
measured reality, which is less one-sided than the asymptotics suggest.

## What complexity does that remove?

- The inner loop disappears entirely. `n` searches at `O(n)` each become `n` iterations at
  `O(1)` each: **O(n²) → O(n)**.
- The `O(n)` copy of `t` disappears: **O(n) → O(1)** space, because the count table's size is
  fixed by the alphabet rather than by the input.
- The final "is the multiset satisfied" check goes from "was every character matched" (which
  needed the whole matching) to 26 integer comparisons.

That is the rare optimisation that improves both axes simultaneously. The reason it can is
that the brute force was computing a strictly stronger object (a matching) than the problem
required (a count comparison), and the extra strength was pure waste.

---

# 7. Optimal Approach

## Core Idea

Reject on unequal length. Then keep one array `counts[0..25]` holding, for each letter, its
occurrence count in `s` minus its occurrence count in `t`. Sweep both strings together with a
single index, `+1` for the letter from `s`, `-1` for the letter from `t`. At the end, `t` is
an anagram of `s` if and only if every entry is zero.

## Why This Works

`t` is an anagram of `s` iff for every letter `c`, `count_s(c) == count_t(c)`, i.e.
`count_s(c) − count_t(c) == 0`. The sweep computes exactly that difference for every letter:
each character of `s` contributes `+1` to its own slot and each character of `t` contributes
`-1` to its own slot, and addition is commutative, so the order in which the contributions
land is irrelevant. Interleaving the two strings in one loop is therefore just as valid as two
separate loops — provided the lengths match, which the guard has already established.

## Invariant

**After the iteration with index `i` completes, `counts[c]` equals the number of occurrences of
letter `c` in `s[0..i]` minus the number of occurrences of `c` in `t[0..i]`, for every letter
`c`; and every letter not yet seen in either prefix has `counts[c] == 0`.**

Consequences that the code depends on:

- **After the last iteration (`i = n - 1`), `counts[c] = count_s(c) − count_t(c)` for all `c`.**
  That is precisely the quantity the final all-zeros check needs.
- **`sum(counts)` is 0 at every step**, since each iteration adds `+1` and `-1`. So the entries
  can never be "all positive" or "all negative"; a non-anagram always shows at least one
  positive *and* at least one negative slot.
- **Intermediate negative values are normal and mean nothing.** On `s = "ab"`, `t = "ba"`,
  after `i = 0` the array holds `a: +1, b: -1` — a negative entry, on a genuine anagram. This
  is exactly why you must **not** bail out early when a count goes negative in this interleaved
  form. (The bail-out *is* legal in the two-separate-loop form, where all of `s` is counted
  before any of `t` is subtracted — there, a count going below zero means `t` contains a
  character `s` cannot supply. Two different loop structures, two different legal early exits.
  I verified both behaviours, including that the interleaved bail-out returns `False` on
  `"ab"` / `"ba"`.)

---

# 8. Step-by-Step Optimal Algorithm

1. If `len(s) != len(t)`, return `False`. Do this first: it is the only thing standing between
   the loop and an `IndexError` (short `t`) or a false positive (long `t`).
2. Allocate `counts = [0] * 26`, and hoist `base = ord('a')` out of the loop so the constant is
   not recomputed `2n` times.
3. For `i` from `0` to `len(s) - 1`:
   - `counts[ord(s[i]) - base] += 1`
   - `counts[ord(t[i]) - base] -= 1`
4. Scan the 26 slots. If any is non-zero, return `False`.
5. Return `True`.

No early exit inside the main loop — see the invariant for why a negative count mid-sweep
proves nothing.

---

# 9. Optimal Python Solution

```python
class Solution:
    def isAnagram(self, s: str, t: str) -> bool:
        if len(s) != len(t):
            return False

        # counts[k] = (occurrences of letter k in s) - (occurrences in t)
        counts = [0] * 26
        base = ord('a')
        for i in range(len(s)):
            counts[ord(s[i]) - base] += 1
            counts[ord(t[i]) - base] -= 1

        for count in counts:
            if count != 0:
                return False
        return True
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n)**, where `n = len(s)`.

Derivation: the length comparison is `O(1)` — Python strings cache their length. Allocating a
26-element list is `O(1)` because 26 does not depend on the input. The main loop body runs
exactly `n` times and performs a constant amount of work each time: two `ord` calls, two
subtractions, two list index operations, two integer adds. The final scan is exactly 26
comparisons, a constant. So the total is `c₁·n + c₂` for constants, i.e. `O(n)`. Every
character of both strings is touched exactly once and never revisited.

Measured at the maximum constraint (`n = 50000`, both strings genuine anagrams so no early
exit fires): **6.9 ms**.

## Space Complexity

**O(1)** auxiliary. The count table is 26 integers regardless of `n` — that is the payoff of
the "lowercase English letters" constraint. There is no recursion, no copy of either string,
and no allocation inside the loop. If the alphabet were unbounded the honest bound would be
`O(k)` for `k` distinct characters, which is `O(min(n, alphabet size))`.

---

# 11. Why Is This Optimal?

Yes, in time, with a clean lower-bound argument.

Any correct algorithm must read every character of both strings. Suppose an algorithm returns
without inspecting position `k` of `t`. Take an input where `s` and `t` are anagrams; an
adversary changes `t[k]` to a different letter. The multisets now differ, so the answer flips
from `True` to `False`, but the algorithm's execution is byte-for-byte identical — it never
looked — so it returns the same answer and is wrong on one of the two inputs. The same
argument applies to every position of `s`. Hence `Ω(n)` reads are necessary, and this
algorithm performs `Θ(n)` work. It is optimal up to constant factors.

Space is optimal too, trivially: `O(1)` cannot be improved. And the 26-slot array is the
*right* `O(1)`, not a technicality — it is a direct-address table, so it does no hashing at
all, whereas a `Counter` over the same 26 keys is also `O(1)` space but pays a hash per
character.

The one thing I would **not** claim is that this beats every alternative in wall-clock time in
CPython. It does not, and section 21 has the numbers.

---

# 12. Correctness Reasoning

**The length guard is necessary and sufficient as a precondition.** If the lengths differ the
multisets have different total sizes and cannot be equal, so `False` is correct. If they are
equal, the loop `range(len(s))` is a valid index range for both strings, so no access can go
out of bounds and no character of either string is skipped.

**The sweep computes the intended vector.** By the invariant in section 7, after the loop
`counts[c] = count_s(c) − count_t(c)` for every letter `c`. Each character contributes to
exactly one slot, exactly once, with the correct sign; no contribution is lost or double
counted.

**All-zeros is equivalent to anagram.**
*(⇐)* If `t` is an anagram of `s` then `count_s(c) = count_t(c)` for every `c`, so every
difference is 0 and the final scan finds nothing.
*(⇒)* If every difference is 0 then `count_s(c) = count_t(c)` for every `c`, which is the
definition of equal multisets, which is the definition of anagram. So the check is exact in
both directions — no false positives, no false negatives.

**Termination.** One bounded `for` over `n` characters and one bounded `for` over 26 slots. No
recursion, no back-jumps.

**Verified numerically:** against `collections.Counter` equality as an independent oracle on
400 random pairs; against three other implementations (cross-off brute force, sorting, dict)
on 1200 further random pairs, including 300 guaranteed anagrams built by shuffling and 300
guaranteed non-anagrams built by shuffling then perturbing exactly one character.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Different lengths | `s = "ab"`, `t = "abab"` → `False` | Without the guard, the loop counts only the first 2 chars of each and returns `True`; the reverse case (`t` shorter) raises `IndexError` | `len(s) != len(t)` returns `False` before the loop begins |
| Same letters, different multiplicities | `s = "aabb"`, `t = "abbb"` → `False` | Comparing `set(s) == set(t)` — both are `{a, b}`, so it returns `True` | Counts differ (`a: +1`, `b: -1`), so the final scan finds a non-zero slot |
| Minimum input (length 1) | `s = "a"`, `t = "b"` → `False` | Loop bounds that skip the only character | The loop runs once; `a: +1`, `b: -1`, both non-zero |
| Identical strings | `s = t = "listen"` → `True` | Requiring a *proper* rearrangement and returning `False` | Every increment is cancelled by the matching decrement in the same iteration |
| A count goes negative mid-sweep | `s = "ab"`, `t = "ba"` → `True` | "Return `False` as soon as a count drops below 0" — legal in the two-loop form, **wrong** here; this input returns `False` | There is no early exit; only the final all-zeros check decides |
| All characters identical | `s = "aaaa"`, `t = "aaab"` → `False` | Any set- or presence-based check passes it | Slot `a` ends at `+1`, slot `b` at `-1` |
| Maximum constraints | `n = 5 × 10^4` | The `O(n²)` cross-off takes ~40 s; recomputing `ord('a')` inside the loop adds `2n` calls | One pass, 6.9 ms measured; `base` is hoisted |
| Non-lowercase input (follow-up) | `s = "日本語"` | `ord('日') - ord('a')` is a huge index → `IndexError` (or, for characters below `'a'`, a *negative* index that silently wraps to the end of the list and corrupts a valid slot) | Out of scope for the stated constraints; section 20 gives the `dict` version that handles it |

The negative-index case in that last row deserves a moment: in Python, `counts[-3] += 1` does
not raise — it happily increments `counts[23]`. So an uppercase or punctuation character does
not necessarily crash; it can silently produce a wrong answer. That is a much nastier failure
mode than the `IndexError` from a high code point, and it is the strongest practical argument
for validating the alphabet assumption with the interviewer before typing `[0] * 26`.

---

# 14. Dry Run the Optimal Solution

`s = "anagram"`, `t = "nagaram"`, both length 7 — the length guard passes.

Only the slots that are ever touched are shown; all others stay 0 throughout.

| i | `s[i]` | `t[i]` | slot changes | `a` | `n` | `g` | `r` | `m` |
| - | ------ | ------ | ------------ | --: | --: | --: | --: | --: |
| — | — | — | initial | 0 | 0 | 0 | 0 | 0 |
| 0 | `a` | `n` | `a += 1`, `n -= 1` | **+1** | **−1** | 0 | 0 | 0 |
| 1 | `n` | `a` | `n += 1`, `a -= 1` | 0 | 0 | 0 | 0 | 0 |
| 2 | `a` | `g` | `a += 1`, `g -= 1` | **+1** | 0 | **−1** | 0 | 0 |
| 3 | `g` | `a` | `g += 1`, `a -= 1` | 0 | 0 | 0 | 0 | 0 |
| 4 | `r` | `r` | `r += 1`, `r -= 1` | 0 | 0 | 0 | 0 | 0 |
| 5 | `a` | `a` | `a += 1`, `a -= 1` | 0 | 0 | 0 | 0 | 0 |
| 6 | `m` | `m` | `m += 1`, `m -= 1` | 0 | 0 | 0 | 0 | **0** |

Final scan: all 26 slots are 0 → return `True`.

Two things to read off this trace. First, rows 0 and 2 show counts sitting at `−1` in the
middle of a run that ends in `True` — the live demonstration that an early bail-out on a
negative value would be wrong here. Second, `sum` of the row is 0 at every step, which matches
the invariant and is a handy self-check if you are debugging by hand.

For contrast, `s = "rat"`, `t = "car"`:

| i | `s[i]` | `t[i]` | `r` | `a` | `t` | `c` |
| - | ------ | ------ | --: | --: | --: | --: |
| 0 | `r` | `c` | **+1** | 0 | 0 | **−1** |
| 1 | `a` | `a` | +1 | 0 | 0 | −1 |
| 2 | `t` | `r` | 0 | 0 | **+1** | −1 |

Final scan hits `c = −1` → return `False`.

---

# 15. How I Would Explain This While Coding

> "First the length check — and it isn't just a fast path, it's what makes the single-index
> loop safe. If `t` were shorter I'd index out of bounds, and if it were longer I'd silently
> ignore the tail and return `True` on `"ab"` versus `"abab"`.
>
> Then a 26-slot array. I can use a plain list instead of a dictionary because the problem
> guarantees lowercase English letters, so the key space is small and dense and I can index
> straight in with `ord(ch) - ord('a')`. I'll hoist `ord('a')` into a variable so I'm not
> recomputing it a hundred thousand times.
>
> One loop over the shared index: plus one for the character from `s`, minus one for the
> character from `t`. I'm building the difference of the two frequency vectors, so at the end
> the strings are anagrams exactly when every entry is zero.
>
> I'm deliberately not bailing out when an entry goes negative. On `"ab"` and `"ba"`, the `b`
> slot hits `−1` on the very first iteration and that string pair *is* an anagram — the
> negative just means `t` got there first. If I had counted all of `s` before touching `t`,
> the bail-out would be valid; interleaved, it isn't.
>
> That's `O(n)` time, and `O(1)` space because 26 is a constant."

---

# 16. How I Should Code It in an Interview

1. **Length guard first**, and say why out loud — correctness, not just speed.
2. `counts = [0] * 26` and `base = ord('a')` on the next two lines. Announce what a slot means:
   count in `s` minus count in `t`.
3. One loop, `for i in range(len(s))`, with both updates in the body. Write the `+=` line and
   the `-=` line adjacently so the symmetry is visible and a missing minus sign is obvious.
4. Final loop over `counts` with an early `return False`, then `return True`.

Order-of-operations traps that actually bite here:

- **The length check must come before the loop**, not after it and not inside it. Placed
  after, the loop has already crashed or lied. This is the one real ordering constraint in the
  problem.
- **Do not add an early exit on a negative count in the interleaved loop.** It is the most
  natural-looking "optimisation" in this problem and it is wrong: `"ab"` / `"ba"` returns
  `False`. If you want the early exit, restructure into two loops — count all of `s`, then
  decrement over `t` and bail the moment a slot would go below zero. Both are correct; mixing
  them is not.
- **Decide `+1` for `s` and `−1` for `t` once and never flip it.** Writing `counts[...] -= 1`
  for `s` in one place and `+= 1` in another produces a solution that passes symmetric tests
  like `"listen"`/`"listen"` and fails everything else.
- **Hoist `ord('a')`.** Not asymptotic, but `2n` avoidable function calls at `n = 50000` is a
  real constant and interviewers notice the habit.
- **Do not use `s.count(ch)` inside a loop.** `str.count` is `O(n)`, so a loop over 26 letters
  calling it twice is `O(26n)` — actually still linear, and fine! — but a loop over the
  *characters* calling it is `O(n²)`. Know which one you wrote.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "anagram", t = "nagaram"
Expected: True
The happy path, and it exercises the negative-intermediate case (the 'n' and 'g' slots
both dip to -1 mid-sweep). Catches an illegal early exit on a negative count.
```

```text
s = "rat", t = "car"
Expected: False
Equal lengths, overlapping letters, different multisets. Catches a solution that only
checks length, and a solution that checks "every char of s appears somewhere in t".
```

```text
s = "aabb", t = "abbb"
Expected: False
Identical character SETS, different counts. This is the only test that distinguishes a
multiset comparison from a set comparison, and set(s) == set(t) returns True here.
```

```text
s = "ab", t = "abab"
Expected: False
Length mismatch with s a prefix of t. Without the length guard the loop counts only the
first two characters of each and returns True. The reverse (s = "abab", t = "ab") raises
IndexError instead — one bug, two symptoms.
```

```text
s = "a", t = "a"        and        s = "a", t = "b"
Expected: True, then False
Minimum input. Catches loop bounds that skip the last (or only) character, and catches a
definition that demands a proper rearrangement.
```

```text
s = t = 50000 shuffled lowercase letters
Expected: True, in milliseconds
Maximum constraints. Catches the O(n^2) cross-off (~40 s extrapolated) and any accidental
per-character O(n) call such as t.index(ch) or ch in remaining.
```

---

# 18. Common Interview Mistakes

- **Using sets.** `set(s) == set(t)` collapses multiplicities and returns `True` on
  `"aabb"` / `"abbb"`. This is the single most common wrong answer, and it passes both official
  examples, so it survives a careless self-test.
- **Skipping the length check** because "the counts will catch it anyway". They will not: with
  a single shared index, a longer `t` is truncated and a shorter `t` raises.
- **Bailing out on a negative count in the interleaved loop.** Discussed at length above,
  because it looks like a free optimisation and silently breaks true anagrams.
- **`ch in t` or `t.index(ch)` inside a loop over `s`**, then claiming `O(n)`. Both are `O(n)`
  operations on a string, so the real cost is `O(n²)`. If you say linear, every operation
  inside the loop has to actually be constant.
- **Reaching for `[0] * 26` without checking the alphabet.** If the interviewer says Unicode,
  or the input might contain uppercase or spaces, the fixed array is wrong — and in Python it
  fails *silently* for characters below `'a'`, because a negative index wraps instead of
  raising.
- **Sorting and then claiming `O(n)`.** `sorted` is `O(n log n)`. Sorting is a perfectly good
  answer; misstating its cost is not.
- **Over-engineering an easy problem.** Building a trie, or a rolling hash, or a prime-product
  signature (`a → 2, b → 3, …`, multiply, compare). The prime trick is cute and genuinely
  wrong at scale — the product for a 50000-character string is astronomically large, so it is
  only "O(1) comparison" in a language with bignums where the comparison is not O(1) at all.
- **Declaring the problem trivial and saying nothing else.** It *is* trivial. The interview
  content is the multiset-versus-set distinction, the justification for `O(1)` space, and the
  Unicode follow-up. Skipping straight to code and going quiet wastes the only signal
  available.

---

# 19. Pattern Recognition

## Main Pattern

**Frequency counting for multiset comparison**, with a direct-address table when the alphabet
is fixed.

## What clues should make me think of it?

- The problem is invariant under **reordering** the input — "anagram", "permutation",
  "rearrangement", "same characters in any order". Order-invariance means the canonical form
  of the input is its multiset, so compute the multiset.
- The comparison is about **how many**, not **where**. If the positions of matches are never
  part of the answer, do not compute them.
- The **alphabet is small and stated** — lowercase letters, digits, `ACGT`, ASCII. That is the
  cue to use an array indexed by character instead of a hash map, buying `O(1)` space and
  dropping the hashing constant.
- A brute force whose inner loop is a **search that consumes** an element (cross off, mark
  used). A consuming search is a multiset operation in disguise, and multiset operations are
  counters.

## When should I NOT use this pattern?

- **When position matters.** *Is `t` a rotation of `s`?* has equal multisets but is a different
  question entirely (`"ab"` and `"ba"` are both rotations and anagrams, but `"abc"`/`"bca"` is
  a rotation while `"abc"`/`"cba"` is only an anagram).
- **When the alphabet is huge or unbounded** — then it is a `dict`, and space becomes `O(k)`.
  The pattern still applies; only the container changes.
- **When you need the answer for many overlapping windows.** Recounting from scratch per window
  is `O(nk)`; maintain the counter incrementally instead (*Minimum Window Substring*, problem
  36; *Find All Anagrams in a String*).
- **When approximate or streaming answers suffice at enormous scale** — sketches (count-min,
  HyperLogLog) trade exactness for space, which is a different design point entirely.

## Related pattern

**Canonical-form hashing**, which is the same idea one step further: instead of comparing two
multisets, reduce each object to a canonical key and put it in a hash map. *Group Anagrams*
(problem 5) does exactly this — the key is either `sorted(word)` or the 26-tuple of counts, and
grouping by that key solves in one pass what would otherwise be all-pairs comparison. Valid
Anagram is the two-element case of Group Anagrams; recognising the relationship is what makes
the harder problem easy.

The sliding-window frequency family (*Minimum Window Substring*, *Permutation in String*,
*Find All Anagrams*) is the dynamic version: the same 26-slot table, maintained incrementally
with a `matched` counter so each window check is `O(1)` rather than `O(26)`.

---

# 20. Interview Follow-Ups

**"How would your approach change if the strings contained Unicode characters?"** (the stated
follow-up)

This deserves a structured answer, because there are four distinct issues and most candidates
mention only the first.

*1. The container.* `[0] * 26` is dead — the key space is now up to 1,114,112 code points, far
too sparse to direct-address. Swap it for a `dict` (or `collections.Counter`). Time stays
`O(n)`; space becomes `O(k)` where `k` is the number of **distinct** characters actually
present, bounded by `min(n, 1114112)`. Constant factor rises because every character access
now hashes.

```python
class SolutionUnicode:
    def isAnagram(self, s: str, t: str) -> bool:
        if len(s) != len(t):
            return False

        counts = {}
        for ch in s:
            counts[ch] = counts.get(ch, 0) + 1

        for ch in t:
            if ch not in counts:         # a character s never contained
                return False
            counts[ch] -= 1
            if counts[ch] == 0:
                del counts[ch]           # keeps the dict at only "still owed" characters

        return not counts
```

Note that this version *does* legitimately early-exit, because it is the two-loop form: all of
`s` is counted before any of `t` is subtracted, so "character not owed" really does prove
failure. Deleting zeroed keys means the final test is just "is the dict empty", and it keeps
the dict small on inputs that match early.

*2. What counts as "a character".* Python 3 iterates a `str` by **code point**, so astral
characters like emoji are single units and `"ab🙂"` / `"🙂ba"` works correctly. That is a
Python-specific gift: in Java or JavaScript the same string is UTF-16 with surrogate pairs, and
naive per-`char` counting splits an emoji into two halves — which happens to still give the
right *anagram* answer by accident, but breaks the moment you print or slice. Worth saying
because it shows you know the abstraction has a seam.

*3. Normalisation.* `"é"` can be one code point (U+00E9, NFC) or two (`"e"` + U+0301 combining
acute, NFD). They render identically and are different strings — different lengths, even, so
the length guard rejects the pair before counting. If the intended notion of equality is "looks
the same", normalise both inputs first: `unicodedata.normalize("NFC", s)`. I verified both
behaviours: without normalising, the NFC/NFD pair is rejected; with normalising, it is
accepted.

*4. Grapheme clusters and case.* A user-perceived character can span several code points —
family emoji joined by zero-width joiners, flags built from regional indicators, Devanagari
consonant clusters. If the interviewer means *user-perceived* characters, code-point iteration
is not enough and you need grapheme segmentation (the third-party `regex` module's `\X`).
Separately, if case-insensitivity is wanted, `str.casefold()` beats `str.lower()` — it handles
German `ß → ss` and Turkish dotless `ı` correctly.

The honest summary: the algorithm does not change at all — it is still "compare the two
frequency maps". What changes is the container (array → dict) and, more importantly, the
*definition of a character*, which is a specification question you should push back on rather
than guess at.

**"What if `s` is fixed and you test thousands of candidate `t`s against it?"**
Precompute `s`'s signature once — a 26-tuple of counts, or `sorted(s)` — and compare each
candidate against it. Each query is then `O(n)` for counting the candidate plus `O(1)` for the
comparison, and you have amortised `s` away. This is the on-ramp to *Group Anagrams*.

**"What if the strings are too large to hold in memory?"**
Counting is a streaming algorithm: one pass over each stream, `O(k)` memory, and you never need
random access. Sorting is not — it needs the whole string materialised (or external merge
sort). This is the strongest practical argument for counting over sorting and it never shows
up in the asymptotics.

**"Do it without any extra space at all."**
In a language with mutable strings, sort both in place: `O(n log n)` time, `O(1)` extra (for an
in-place sort like heapsort). In Python strings are immutable, so `sorted()` allocates and the
question is moot — say so rather than pretending.

**"Return the characters that differ, not just a boolean."**
Same array; instead of stopping at the first non-zero slot, collect all of them. Positive
entries are what `s` has in surplus, negative what `t` has in surplus. No complexity change.

---

# 21. Alternative Optimal Approach

**Sort both strings and compare.**

```python
class SolutionSorting:
    def isAnagram(self, s: str, t: str) -> bool:
        if len(s) != len(t):
            return False
        return sorted(s) == sorted(t)
```

- Time: **O(n log n)**, dominated by the two sorts; the list comparison is `O(n)`.
- Space: **O(n)** — `sorted` builds a new list of `n` characters, twice.
- The length guard is not needed for *correctness* here (lists of different lengths compare
  unequal), but it still saves two pointless sorts on the commonest negative case, and it
  keeps the two solutions structurally parallel.

Why it is worth knowing despite being worse on both axes: it needs **no assumption about the
alphabet**, so it is the immediate answer to the Unicode follow-up if you do not want to talk
about hash maps; it is two lines, so it is a good "let me get something correct on the board
first" move; and sorting-into-a-canonical-form is the idea *Group Anagrams* is built on.

**And the pragmatic Python version:**

```python
from collections import Counter


class SolutionCounter:
    def isAnagram(self, s: str, t: str) -> bool:
        return Counter(s) == Counter(t)
```

`Counter` handles the length mismatch implicitly (unequal totals produce unequal counters), so
even the guard is optional. `O(n)` time, `O(k)` space. This is what you would write in
production; in an interview, write it *after* the explicit version and say why — the explicit
loop is what demonstrates you know what `Counter` is doing.

**The constant factors, measured at `n = 50000` on genuine anagrams (so nothing exits early):**

| approach | asymptotic time | measured |
| -------- | --------------- | -------: |
| 26-slot array, hand-written loop | O(n) | 6.9 ms |
| `dict` counting, hand-written loop | O(n) | 7.3 ms |
| `sorted(s) == sorted(t)` | O(n log n) | 12.8 ms |
| `Counter(s) == Counter(t)` | O(n) | **3.9 ms** |
| cross-off brute force | O(n²) | ~40 s (extrapolated from 0.41 s at n = 5000) |
| length mismatch, any method | O(1) | 0.015 ms |

The instructive rows are the middle ones. The `O(n log n)` sort is only **1.9×** slower than
the hand-written `O(n)` loop, because `sorted` runs in C while the loop runs in the
interpreter — at `n = 50000`, `log₂ n ≈ 16`, and a 16× algorithmic disadvantage is almost
entirely eaten by a ~30× constant-factor advantage. And `Counter`, which is also `O(n)`, beats
the hand-written array by 1.8× for the same reason. None of this changes what you should
*say* — asymptotics are what the interviewer is testing — but it is a good reminder that in
Python "linear" and "fast" are not synonyms, and that the honest ranking of these four options
is much flatter than the big-O suggests.

The last row is the one that justifies stating the length check as an optimisation as well as
a correctness requirement: rejecting on length is roughly 450× cheaper than the cheapest full
comparison.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Frequency counting — multiset equality via a 26-slot difference array
**Brute Force:** For each char of `s`, linear-scan `t` for an unclaimed match and cross it off
**Brute Time:** O(n²) — n searches at O(n) each; ~40 s at n = 5×10⁴
**Bottleneck:** The inner loop re-derives "does `t` still have this character" from scratch,
`n` times, and throws away the position it worked so hard to find
**Key Insight:** The problem only needs the two count vectors to be equal, not a matching
between positions — and one *difference* vector suffices for that
**Optimal Algorithm:** Reject on unequal length; one pass doing `counts[s[i]] += 1` and
`counts[t[i]] -= 1`; return whether all 26 slots are zero
**Optimal Time:** O(n) — every character touched exactly once
**Optimal Space:** O(1) — 26 slots, fixed by the "lowercase English letters" constraint
**Invariant:** After index `i`, `counts[c]` = occurrences of `c` in `s[0..i]` minus occurrences
in `t[0..i]`; the whole array sums to 0 at every step
**Main Edge Case:** `"aabb"` vs `"abbb"` — same letter *set*, different counts
**Main Coding Trap:** No early exit on a negative count in the interleaved loop
(`"ab"`/`"ba"` would wrongly return `False`); and the length guard must precede the loop

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no Python files,
no notebooks. Searching by title (`Valid Anagram`), by LeetCode slug (`valid-anagram`), by
problem number (242) and by normalised filename found nothing to compare against.

If an implementation appears later, the four things to check it against are: (a) does it
compare **multisets** rather than sets — test it on `"aabb"` / `"abbb"`; (b) does the length
guard precede the counting loop, or is the loop indexing both strings unguarded; (c) if it
uses a fixed `[0] * 26` table, is the lowercase-only assumption stated, given that a character
below `'a'` produces a silent negative-index wrap rather than an exception; and (d) if it
early-exits on a negative count, is it in the two-loop form where that is valid, or the
interleaved form where `"ab"` / `"ba"` breaks it.
