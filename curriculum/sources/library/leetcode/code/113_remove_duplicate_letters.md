# Remove Duplicate Letters

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/remove-duplicate-letters
**Topics:** String, Stack, Greedy, Monotonic Stack
**Main Pattern:** Monotonic stack (greedy lexicographically-smallest subsequence)
**CSV Position:** 113
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

**This is the same problem as LeetCode 1081, *Smallest Subsequence of Distinct Characters*,
which is already covered in this folder as `099_smallest_subsequence_of_distinct_characters.md`.**
LeetCode itself prints that note at the bottom of the statement. The two pages have different
titles and different examples, but identical input, identical output rule and identical
constraints — one accepted solution passes both. This file is written from scratch rather than
as a cross-reference, so if you are revising, treat it as a second independent pass over the
same idea with different examples and a different set of traps called out. If a mixed problem
list ever gives you both, solve one and skim the other.

The problem itself: given a string `s` of lowercase letters, delete characters so that

- every letter that occurs anywhere in `s` occurs **exactly once** in the result, and
- among all strings satisfying that, the result is the **lexicographically smallest**.

Details that actually drive the algorithm:

- **The result is a subsequence.** We delete characters; we never reorder them. `"cbacdcbc"`
  cannot become `"abcd"` — the letters must stay in their original relative order.
- **The length of the answer is fixed before we start.** It is exactly the number of *distinct*
  letters in `s`. There is no "how much to delete" decision, unlike *Remove K Digits*. Every
  candidate answer has the same length, so lexicographic comparison degenerates into
  plain position-by-position comparison of two equal-length strings.
- **What we are really choosing is *which occurrence* of each letter to keep.** If `c` appears
  at indices 2, 5 and 9, an answer is fixed once we pick one of those three positions for `c`
  (and one position for each other letter); reading the chosen positions in increasing index
  order spells the answer.
- Constraints: `1 <= len(s) <= 10^4`, lowercase English letters only. So at most **26 distinct
  letters** and the answer is at most 26 characters long.

What makes it hard: the two goals fight each other. You want small letters early, which pushes
you to *delete* a big letter you already passed. But you may only delete it if it shows up
again later — otherwise the answer loses that letter entirely and becomes invalid. The whole
problem is managing that "can I take this back?" question cheaply.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and immediately pin down the output length — "the answer always has exactly
   `k` characters where `k` is the number of distinct letters". That single sentence removes a
   lot of confusion for both of you.
2. Confirm it is a subsequence problem (no reordering) and that ties cannot happen (with a fixed
   letter set and a fixed length, the lexicographic minimum is unique).
3. Do one tiny example by hand where the greedy choice is *not* just "take the first
   occurrence".
4. Name the exponential baseline and its size before optimising.

Something you could actually say:

> "So the output has to contain each distinct letter of `s` exactly once, in the original
> relative order, and of all the strings like that I want the smallest one alphabetically.
> The important thing is that the length is not a choice — it's the number of distinct letters,
> so all the candidates have the same length and I'm just comparing them character by
> character. What I'm really choosing is which copy of each letter to keep.
> Take `"bacbd"`: I need one each of a, b, c, d. The `b` can come from index 0 or index 3.
> Taking index 0 gives `"bacd"`, taking index 3 gives `"acbd"`, and `"acbd"` wins — so the
> greedy 'keep the first copy you see' is wrong, and I need to be able to change my mind.
> The brute force is to enumerate every combination of occurrences and take the min, which is
> a product of the letter frequencies — exponential. Let me start there and then find the
> repeated work."

---

# 3. Clarifying Questions

- Is the input guaranteed non-empty? (Yes — `1 <= s.length`. Worth asking anyway so you know
  whether to write a `""` guard.)
- Can I assume lowercase ASCII only, or should the solution work for an arbitrary alphabet?
  This decides whether "26" may be treated as a constant in the complexity.
- Should the answer be returned as a string, or is a list of characters acceptable?
- Is the input a `str` I may not mutate, and is O(alphabet) extra space acceptable? (It is, but
  saying it shows you know the space bound is *not* O(n).)
- Ties: none exist here, but confirming out loud that "smallest" is total and unique on
  equal-length strings shows you have thought about it.

Do **not** ask "can I sort the letters?" — the subsequence requirement already answers it. And
do not ask whether letters can repeat; the title says they do.

**Which constraints decide the algorithm:** `n` up to `10^4` is small, but the *candidate count*
is not bounded by `n` — it is the product of the letter frequencies, which for a string like
`"abababab…"` is `(n/2)²` and for a 26-letter alphabet with equal frequencies is `(n/26)^26`.
That is what kills enumeration, not `n` itself. The lowercase-only constraint is the gift: the
alphabet is 26, so "does this letter appear again later?" can be answered from a 26-entry table,
and the answer, the stack and every auxiliary structure are all O(26) — constant space.

---

# 4. What Should I Notice?

### "every letter appears once and only once" fixes the output length

Count the distinct letters of `s` and you know the answer's length before doing any work. Two
consequences. First, comparing candidates is trivial: same length, so compare left to right and
the first differing position decides. Second, **greedy is licensed**: because all candidates
have the same length, making position 0 as small as possible can never be paid for later — a
string starting with `a` beats every string starting with `b`, no matter what follows.
(That licence is exactly what you *don't* get in problems where a shorter answer might win.)

### "smallest in lexicographical order" plus "subsequence" means "decide one output slot at a time"

Lexicographic order is decided at the earliest position where two strings differ. So the optimal
strategy is: pick the smallest letter you can legally put in slot 0; then, having committed to
that, pick the smallest letter you can legally put in slot 1; and so on. The only word doing any
work is **legally** — see the next clue.

### "must contain every distinct letter" is a *feasibility* constraint, not an objective

If I commit to taking letter `c` from index `i`, then everything I still owe must appear in
`s[i+1:]`. That turns the greedy into: *smallest letter I can take such that the rest is still
completable*. Feasibility is the thing that stops a naive "grab the smallest letter anywhere"
from being correct.

### A choice made early may need to be un-made later

Scanning left to right, I might place `c` in slot 0 because it is the smallest letter seen so
far, and then meet an `a` two positions later. If `c` occurs again after that `a`, I want to
take back the `c` and put `a` in slot 0 instead. "Undo the most recent commitment, possibly
several times, then continue" is the definition of a **stack**, and the fact that I only ever
undo commitments that are *larger* than the arriving letter makes it a **monotonic stack**.
That is the signature of the whole family: *Remove K Digits* (LC 402), *Smallest Subsequence*
(LC 1081), *Maximum Swap*-style problems, *Create Maximum Number*.

### Alphabet size 26

Any structure indexed by letter is constant-size. "Does this letter appear after index `i`?"
becomes a comparison against a precomputed last-occurrence table, which is 26 integers. There is
no need for a per-position suffix structure or binary search over occurrence lists.

---

# 5. Brute-Force Approach

## Intuition

An answer is completely determined by choosing **one occurrence index per distinct letter**.
So enumerate the Cartesian product of the occurrence lists, turn each choice into a string by
reading the chosen positions in increasing index order, and keep the smallest string.

This is obviously correct — it literally enumerates every candidate the problem allows — which
makes it the right baseline to state, and the right reference implementation to test against.

## Algorithm

1. Build `positions`: for each letter, the sorted list of indices where it occurs.
2. Let `letters` be the sorted list of distinct letters (any fixed order works).
3. For every tuple in the Cartesian product of the occurrence lists (one index per letter):
   - Pair each chosen index with its letter, sort the pairs by index, and join the letters.
     Sorting by index is what re-imposes the "subsequence keeps original order" rule.
4. Return the lexicographically smallest string produced.

## Python Code

```python
from itertools import product


class Solution:
    def removeDuplicateLetters(self, s: str) -> str:
        # Every distinct letter must be kept exactly once, so an answer is
        # fully described by *which occurrence* of each letter we keep.
        positions = {}
        for i, ch in enumerate(s):
            positions.setdefault(ch, []).append(i)

        letters = sorted(positions)
        occurrence_lists = [positions[ch] for ch in letters]

        best = None
        for chosen in product(*occurrence_lists):
            # Sorting by index puts the kept letters back in string order.
            candidate = "".join(ch for _, ch in sorted(zip(chosen, letters)))
            if best is None or candidate < best:
                best = candidate
        return best
```

## Time Complexity

Let `k` be the number of distinct letters and `f_1 … f_k` their frequencies, so `Σ f_j = n`.
The product loop runs `Π f_j` times, and each iteration sorts `k` pairs and joins them,
costing `O(k log k)`. Total: **O(k log k · Π f_j)**.

`Π f_j` is maximised, for a fixed `n` and `k`, when the frequencies are equal (AM–GM), giving
`(n/k)^k`. For `n = 10^4` and `k = 26` that is roughly `384^26` — about `10^67` candidates. Even
a modest case like `"abababab…"` of length `10^4` gives `5000² = 2.5 × 10^7` candidates, already
slow, and adding a third letter cubes it. This is exponential in `k`, not polynomial in `n`.

## Space Complexity

**O(n)** for the `positions` lists (they hold every index exactly once), plus `O(k)` per
candidate, which is reused. The `product` iterator holds only `k` cursors, so it does not
materialise the candidate set — but that only saves memory, not time.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste: the enumeration re-derives the *same prefix decision* over and over.
Every candidate whose first kept index is the `b` at position 0 shares the same first character;
there are `Π_{j≠b} f_j` of them and they are all worse than the best candidate starting with `a`
— but the loop still builds and compares each one in full. It never uses the fact that
**lexicographic order is decided at the first differing position**, so a decision about slot 0
should eliminate an entire exponential block of candidates in one step, not be re-litigated
inside every one of them.

Second waste, subtler: the loop keeps asking, implicitly, "is this combination even the best
one for its prefix?" It has no notion of feasibility, so it happily constructs candidates whose
prefix was doomed from the start.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two things, and they are different in kind.

**(a) Re-comparing prefixes.** The brute force compares complete strings. But lexicographic
comparison never looks past the first difference. Every candidate is therefore over-built:
we construct 26 characters to make a decision that was settled by character 0. The
`Π f_j` candidates naturally partition into blocks by their first character, and one comparison
per *block* would be enough.

**(b) Re-checking feasibility from scratch.** Deciding "may I take `a` at index 2?" means asking
"do all the other letters I still owe occur somewhere in `s[3:]`?". The brute force does not ask
this at all; it enumerates and lets bad choices die at comparison time. If we *did* ask it
naively, per candidate, we would rescan the suffix — an O(n) question asked an exponential
number of times, when the suffix hardly changes between consecutive questions.

## What information do I wish I had?

Two wishes, matching the two wastes.

> **Wish 1:** "Let me decide the answer one output slot at a time, from left to right, and never
> revisit a slot once every candidate consistent with it has been eliminated."

That is licensed *because the answer length is fixed*. If I can prove that letter `x` is the
smallest legal choice for slot 0, then every candidate not starting with `x` is dead, full stop
— no lookahead, no tie-break, no regret. Greedy is not a heuristic here; it is exact.

> **Wish 2:** "When I am standing at index `i` and thinking about throwing away a letter I
> already committed to, tell me in O(1) whether that letter appears again after `i`."

Because that is precisely the legality test for undoing a commitment. Undoing is safe if and
only if the letter can be re-acquired later.

There is also a third, quieter wish that the single-pass structure grants for free:

> **Wish 3:** "Don't restart the scan for every output slot."

The natural first optimisation — "find the smallest feasible letter for slot 0, cut the string
there, recurse" — already collapses the exponential blow-up. But it rescans a shrinking suffix
once per output slot, i.e. up to 26 passes. One pass would be better.

## What data structure or technique provides that?

**Wish 2 → a last-occurrence table.** One pre-pass building `last_index[ch] = the largest index
where ch occurs`. Then "does `ch` occur after `i`?" is exactly `last_index[ch] > i`: one integer
comparison, O(1), from a table of 26 entries. Note it must be the *last* occurrence, not a
count and not the *next* occurrence — "is there any copy left" is a max query, and the max of a
suffix is answered by the global max as long as we compare against the current position.

**Wish 1 + Wish 3 → a stack.** Process the string once, left to right, keeping the best answer
*so far* on a stack. The stack's slot `p` holds the letter currently assigned to output slot `p`.
When a smaller letter arrives, the only commitments it can improve are the most recent ones, and
it must undo them innermost-first — a stack is exactly the structure whose "undo the most recent
decision" is O(1). Combined with the last-occurrence table, each undo is legality-checked in
O(1), so the whole "should I change my mind?" question costs O(1) per attempt.

**Why the stack ends up monotonic-ish.** We pop only while the top is *strictly greater* than
the arriving letter. So the only reason a bigger letter survives beneath a smaller one is that
it was un-poppable — its last copy is already behind us. That gives the stack its shape:
non-decreasing except where a letter is pinned by its last occurrence.

## What complexity does that remove?

- The exponential enumeration disappears entirely: one greedy pass makes `k ≤ 26` decisions
  instead of examining `Π f_j` candidates. `O(k log k · Π f_j) → O(n)`.
- The feasibility question drops from an O(n) suffix rescan to an O(1) table lookup.
- The 26-pass "cut and recurse" version drops to a single pass by amortisation: every character
  is pushed at most once per occurrence and popped at most once per push, so the total number
  of stack operations over the entire run is at most `2n`, not `26n`.

Space goes the other way but barely: **O(26) = O(1)** for the table, the stack and the
membership set, because the alphabet is bounded. This is a rare case where the optimal solution
is better than the brute force in *both* time and space.

---

# 7. Optimal Approach

## Core Idea

Sweep `s` once, maintaining on a stack the best answer achievable for the part of the string
already read. For each character `ch` at index `i`:

- If `ch` is already on the stack, skip it — a second copy is illegal, and moving the existing
  copy rightwards cannot help (argued below).
- Otherwise, while the stack's top is a letter strictly greater than `ch` **and** that letter
  occurs again after `i`, pop it. Each pop moves a smaller letter into an earlier output slot,
  which strictly improves the answer, and the popped letter can be recovered later.
- Push `ch`.

At the end the stack, read bottom to top, is the answer.

## Why This Works

Three separate claims, each small.

**1. Popping is an improvement when the guard holds.** Suppose the stack currently reads
`t_0 … t_p` and `t_p > ch` with `last_index[t_p] > i`. Popping `t_p` and eventually placing `ch`
in slot `p` produces an answer that agrees with the old one on slots `0 … p-1` and is smaller at
slot `p`. Lexicographic order is decided at the first difference, so this is strictly better
regardless of what happens in later slots. And nothing is lost: `t_p` still has a copy ahead of
`i`, so it can be re-acquired.

**2. Not popping is correct when the guard fails.** If `t_p < ch` there is nothing to gain —
putting a bigger letter earlier can only hurt. If `last_index[t_p] == i` or less, then `t_p`'s
final copy is at or before the current position, so popping it would make the answer *invalid*,
which is worse than any lexicographic loss. (`t_p == ch` cannot happen: if `ch` were on the
stack we would already have skipped it.)

**3. Skipping an already-stacked letter loses nothing.** Say `ch` sits at stack slot `p` and the
letters above it are `t_{p+1} … t_m`. Could the arrival of this second `ch` justify popping some
of them? Popping is only worth doing when a smaller letter immediately takes the vacated slot,
and `ch` cannot — it is already placed. So the vacated slot would be filled by some later letter
`y`. But if `y < t_{p+1}` and `t_{p+1}` is still poppable when `y` arrives, then `y`'s own
arrival triggers that pop anyway. And if `t_{p+1}` is *not* poppable by then, popping it now
would have been a mistake, because its remaining copies all lie before `y` and re-pushing them
recreates exactly the same stack. Deferring the decision to the letter that actually benefits
from it is never worse.

Put together: at every moment, each stack slot holds the smallest letter that can legally occupy
that output slot given the slots before it — which is the definition of the lexicographic
minimum.

## Invariant

**After processing index `i`:**

1. `stack` contains **distinct** letters and is a subsequence of `s[0..i]`; `on_stack` is exactly
   the set of letters in `stack`.
2. **Nothing is lost:** every letter of `s` that is not in `on_stack` has an occurrence in
   `s[i+1..n-1]`. This holds because a letter only leaves the stack through a pop, and the pop
   guard `last_index[stack[-1]] > i` is precisely "there is another copy strictly ahead".
3. **Greedy optimality of the prefix:** reading `stack` bottom to top, letter `stack[p]` is the
   smallest letter that could occupy output slot `p` given the letters in slots `0 … p-1`
   and given that all still-owed letters remain obtainable.

At the end (`i = n-1`), invariant 2 says nothing is missing, invariant 1 says nothing repeats,
and invariant 3 says every slot is as small as possible — so the stack is the answer.

---

# 8. Step-by-Step Optimal Algorithm

1. Build `last_index`, a dict mapping each letter to the largest index at which it occurs. In
   Python, `{ch: i for i, ch in enumerate(s)}` does this in one line: later assignments
   overwrite earlier ones, so each key ends up holding its last position.
2. Create an empty list `stack` (the answer under construction) and an empty set `on_stack`
   (which letters are currently in `stack`).
3. For each index `i` and character `ch` in `s`:
   1. If `ch in on_stack`, `continue` — do this **before** anything else in the loop body.
   2. While `stack` is non-empty **and** `stack[-1] > ch` **and** `last_index[stack[-1]] > i`:
      pop the stack and remove that letter from `on_stack`. Keep popping; one arriving letter
      may undo several commitments.
   3. Append `ch` to `stack` and add it to `on_stack`.
4. Return `"".join(stack)`.

Two things worth saying aloud while writing step 3.2: the condition is a conjunction of three
parts and each one has a job (non-empty guard, improvement test, legality test), and the loop is
a `while`, not an `if`, because a single small letter can displace a run of bigger ones.

---

# 9. Optimal Python Solution

```python
class Solution:
    def removeDuplicateLetters(self, s: str) -> str:
        last_index = {ch: i for i, ch in enumerate(s)}  # last position of each letter
        stack = []        # the answer so far, built left to right
        on_stack = set()  # letters currently in `stack`, for O(1) membership

        for i, ch in enumerate(s):
            if ch in on_stack:
                # Already placed. Placing it again is illegal, and moving the
                # earlier copy rightwards could never make the answer smaller.
                continue

            # Drop a bigger letter sitting on top, but only if that letter has
            # another copy still ahead of us to fall back on.
            while stack and stack[-1] > ch and last_index[stack[-1]] > i:
                on_stack.remove(stack.pop())

            stack.append(ch)
            on_stack.add(ch)

        return "".join(stack)
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n)**, with a small constant.

- Building `last_index` is one pass: `n` dict writes, O(1) each, so O(n). The dict never exceeds
  26 entries.
- The main loop body runs `n` times. Everything in it is O(1) *except* the inner `while`.
- Amortise the `while`: each iteration of the outer loop performs **at most one push**, so over
  the whole run there are at most `n` pushes. Every `while` iteration performs exactly one pop,
  and a pop requires a matching earlier push, so there are at most `n` pops in total across the
  entire run — not per character. The inner loop's total work is therefore O(n), giving
  **amortised O(1) per character**.
- `"".join(stack)` is O(k) ≤ O(26).

So the total is O(n) time. Note the amortised bound is what makes the claim honest: a single
character can trigger up to 25 pops (`"zyxw…a"`), but it can only do so if 25 pushes happened
first.

## Space Complexity

**O(A)** where `A` is the alphabet size — here 26, i.e. **O(1) auxiliary**.

`last_index` has one entry per distinct letter (≤ 26). `stack` and `on_stack` hold distinct
letters only, so ≤ 26 each. Nothing grows with `n`. The returned string has length ≤ 26 and is
output, not auxiliary. If the alphabet were unbounded (say arbitrary Unicode) the bound becomes
`O(min(n, A))`.

---

# 11. Why Is This Optimal?

Yes, asymptotically, with a defensible lower bound.

Any correct algorithm must read every character of `s`. Suppose it skipped index `j`. An
adversary can change `s[j]` from a repeated letter to a brand-new letter `z` — this changes the
required output (it must now contain `z`), and by construction the algorithm cannot notice. So
**Ω(n)** reads are necessary, and this solution is O(n): optimal up to constant factors.

Space is O(1) auxiliary for a fixed alphabet, which cannot be beaten by more than a constant —
you must at least hold the answer, which is O(A) itself.

The only caveat worth stating out loud: dict and set operations are expected O(1). For a fixed
26-letter alphabet you can make that worst-case O(1) by replacing the dict with a length-26 list
indexed by `ord(ch) - ord('a')` and the set with a length-26 boolean array. That is the version
to write if an interviewer pushes on worst-case guarantees; it is also measurably faster.

---

# 12. Correctness Reasoning

**The output is a valid subsequence.** Letters are only ever appended in the order they are met
in the scan, and popping removes suffixes of the stack, never reorders it. So the stack is always
a subsequence of the processed prefix, and at the end, of `s`.

**The output has no duplicates.** A letter is pushed only when `ch not in on_stack`, and
`on_stack` is updated in lockstep with `stack` (add on push, remove on pop). Invariant 1 holds by
induction: it is true for the empty stack, push preserves it because the guard checked absence,
and pop preserves it because we remove from both containers together.

**The output contains every distinct letter.** By invariant 2, a letter absent from the stack
always has an occurrence strictly ahead. Consider the last occurrence of any letter `c`, at index
`last_index[c]`. Two cases. If `c` is on the stack when we reach that index, it can never be
popped afterwards: any later pop attempt requires `last_index[c] > i` with `i > last_index[c]`,
which is false. If `c` is not on the stack at that index, the loop pushes it there (the skip
branch does not fire), and by the same argument it can never be popped again. Either way `c`
survives to the end.

**The output is the smallest such string.** By invariant 3 and the three claims in section 7:
every pop strictly improves an earlier output slot while keeping feasibility; every non-pop is
either an improvement that is impossible or a pop that would destroy feasibility; and skipping a
duplicate defers nothing that matters. Since all candidates share the same length, being smallest
at the earliest slot, then the next, and so on, is exactly being lexicographically smallest.

**It terminates.** The outer loop is a bounded `for` over `n` characters. The inner `while` pops
from a finite stack and each iteration shrinks it, so it cannot spin.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single character | `"a"` → `"a"` | Empty-string guards or off-by-one in the pre-pass | `last_index = {"a": 0}`; the loop pushes once and the stack is `"a"` |
| One distinct letter repeated | `"aaaaaa"` → `"a"` | Emitting every copy because the duplicate check is missing | After the first push, `"a" in on_stack` is true for every later index, so all are skipped |
| Already strictly increasing | `"abcd"` → `"abcd"` | A pop condition using `>=` instead of `>`, which would delete letters | `stack[-1] > ch` is false at every step; nothing is popped |
| Strictly decreasing, all unique | `"dcba"` → `"dcba"` | Popping greedily and losing letters — the classic wrong answer | Each `last_index[stack[-1]] == its only index < i`, so the legality test blocks every pop |
| A pop that must be blocked | `"bacbd"` → `"acbd"` | Dropping the `last_index` guard gives `"abcd"`, which is not a subsequence of `s` | At `i = 3` the top is `c` with `last_index["c"] = 2 < 3`, so `c` stays and `b` is pushed on top of it |
| Duplicate arrives while the letter is deep in the stack | `"abab"` → `"ab"` | Without the `on_stack` skip, the second `a` pops `b` and pushes a second `a` → `"aab"` | The `continue` fires before any popping happens |
| All 26 letters, reverse order | `"zyx…a"` → `"zyx…a"` | Assuming the answer is always sorted | Every letter is unique, so no pop is ever legal and the answer is `s` itself |
| Long input at the constraint limit | 10⁴ random lowercase letters | An O(n·26) rescan per output slot, or an accidental `s.index(...)` inside the loop | One pass, amortised O(1) per character; `last_index` is precomputed once |

---

# 14. Dry Run the Optimal Solution

`s = "bacbdb"`. Distinct letters: `a, b, c, d` — so the answer has length 4.

Pre-pass: `last_index = {"b": 5, "a": 1, "c": 2, "d": 4}`.

| i | ch | on stack? | pop check on top | stack after | on_stack after |
| - | -- | --------- | ---------------- | ----------- | -------------- |
| 0 | `b` | no | stack empty | `b` | `{b}` |
| 1 | `a` | no | top `b` > `a` and `last_index[b] = 5 > 1` → **pop `b`**; stack now empty | `a` | `{a}` |
| 2 | `c` | no | top `a` > `c`? no → stop | `ac` | `{a, c}` |
| 3 | `b` | no | top `c` > `b` yes, but `last_index[c] = 2 > 3`? **no** → blocked | `acb` | `{a, b, c}` |
| 4 | `d` | no | top `b` > `d`? no → stop | `acbd` | `{a, b, c, d}` |
| 5 | `b` | **yes** | skipped entirely | `acbd` | `{a, b, c, d}` |

Result: **`"acbd"`**.

Check it by hand against the brute force. The `b` may come from index 0, 3 or 5:

- `b` at 0 → indices `{0, 1, 2, 4}` → `"bacd"`
- `b` at 3 → indices `{1, 2, 3, 4}` → `"acbd"`
- `b` at 5 → indices `{1, 2, 4, 5}` → `"acdb"`

`min("bacd", "acbd", "acdb") = "acbd"`. ✓

The two interesting rows are `i = 1` and `i = 3`. At `i = 1` the pop is what turns `"bacd"` into
something starting with `a`. At `i = 3` the pop is *blocked*, and that block is what prevents the
tempting-but-illegal `"abcd"` — there is no `c` after index 3, so `c` cannot be moved later.

---

# 15. How I Would Explain This While Coding

> "The answer's length is fixed — it's the number of distinct letters — so I can be greedy
> position by position: put the smallest letter I can in the first slot, then the smallest I can
> in the second, and so on. The word 'can' is doing the work: I can only take a letter here if
> everything I still owe appears after it.
>
> Brute force is choosing one occurrence per letter and taking the min, which is a product of
> the frequencies — exponential, and it wastes all its time comparing candidates that already
> lost at position 0.
>
> So I'll scan once and keep the answer-so-far on a stack. When a new letter comes in and it's
> smaller than the letter on top, I'd like to demote that top letter to a later slot — but only
> if it appears again later, otherwise I'd lose it. That's an O(1) test if I precompute each
> letter's last index up front, so that's my first line.
>
> Then the loop: if the letter is already on the stack, skip it — I can't use it twice, and its
> current position is at least as good as any later one. Otherwise pop while the top is bigger
> and still recoverable, then push. It's a `while`, not an `if`, because one small letter can
> displace a whole run.
>
> Every character is pushed at most once per occurrence and popped at most once per push, so
> total stack operations are bounded by 2n — one pass, O(n) time, and O(26) space because
> everything is indexed by letter."

---

# 16. How I Should Code It in an Interview

1. Write the last-occurrence table first, as a one-liner dict comprehension, and *say why later
   writes overwriting earlier ones is exactly what you want*.
2. Declare `stack` and `on_stack` together, and state what each holds. Do not try to survive on
   `stack` alone — `ch in stack` is an O(k) list scan and quietly makes your loop O(26n); with
   `k ≤ 26` it still passes, but it contradicts an O(n) claim, and interviewers notice.
3. Loop with `enumerate` — you need both the character and the index, because the legality test
   compares `last_index[top]` against the current index.
4. Write the three parts of the pop condition in this order: `stack` (non-empty), then
   `stack[-1] > ch` (is this an improvement?), then `last_index[stack[-1]] > i` (is it legal?).
   Narrating them in that order makes the guard self-explaining.
5. Push and add to the set on adjacent lines so they cannot drift apart.

Order-of-operations traps to state explicitly:

> **The `if ch in on_stack: continue` must come *before* the pop loop.** If you check it after
> popping, you will pop letters off the stack and then `continue` without pushing anything —
> the popped letters are gone from the stack but their occurrences are behind you, and the
> answer silently loses characters.

> **The pop loop must remove the letter from `on_stack` at the same moment it pops it.**
> `on_stack.remove(stack.pop())` in one statement is the safest way to write it. If you forget,
> the letter is permanently "already present" and can never be re-added, so the answer comes out
> short — and the bug shows up only on inputs where a pop actually happens, so a test like
> `"abc"` will not catch it.

> **The legality test compares against the *current index*, not against zero.** Writing
> `if last_index[stack[-1]] > 0` or `if stack[-1] in s[i:]` are the two ways people get this
> wrong; the second is also an O(n) slice and destroys the complexity.

One more: some people track a `remaining` counter (`Counter(s)`, decremented as you pass each
character) instead of `last_index`. That works, but it couples two things — if you `continue`
on a duplicate *before* decrementing, the counter for that letter never reaches zero, and later
a pop of that letter looks legal when it is not. The `last_index` table has no such coupling
because it is computed once and never mutated. Prefer it under pressure.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "bcabc"
Expected: "abc"
The official happy path. Catches a missing pop loop entirely — without popping you would
return "bca".
```

```text
s = "cbacdcbc"
Expected: "acdb"
The official hard case. Catches a pop guard that ignores last occurrences: an over-eager
solution returns "abcd", which is not a subsequence of s. Also catches an answer with the
right letters in the wrong order.
```

```text
s = "abab"
Expected: "ab"
The duplicate-skip rule. Without `if ch in on_stack: continue`, the second `a` pops the `b`
and pushes a second `a`, giving "aab" — wrong letters and wrong length.
```

```text
s = "dcba"
Expected: "dcba"
Every letter is unique, so no pop is legal. Catches a solution that pops purely on
`stack[-1] > ch` and returns "abcd" or loses letters.
```

```text
s = "aaaaaa"
Expected: "a"
One distinct letter, many copies. Catches a stack that grows on duplicates and an off-by-one
in the last-occurrence table.
```

```text
s = "leetcode"
Expected: "letcod"
A case where almost every pop is blocked by a last occurrence. Catches the temptation to
believe the answer is always alphabetically sorted.
```

---

# 18. Common Interview Mistakes

- **Sorting the distinct letters and returning them.** `"cbacdcbc"` would give `"abcd"`, which
  is not a subsequence of `s`. The subsequence constraint is the whole difficulty; if the answer
  were "sort the letter set", the problem would be trivial.
- **Popping without the last-occurrence guard.** This is the single most common wrong answer.
  It produces a smaller-looking string that is missing a letter or violates the order.
- **Forgetting the "already on the stack" skip**, which duplicates letters and produces an
  answer longer than the distinct-letter count.
- **Popping and forgetting to update the membership set**, so a legitimately re-arriving letter
  is skipped forever and the answer comes out short.
- **Using `ch in stack` or `stack[-1] in s[i + 1:]`** — both are linear scans. On a 26-letter
  alphabet the first is a bounded constant and will still pass, but claiming O(n) while writing
  a slice like `s[i + 1:]` inside the loop is a genuine O(n²) and an easy thing for an
  interviewer to catch.
- **Believing that keeping the *first* occurrence of each letter is correct.** `"bacbd"` refutes
  it: first occurrences give `"bacd"`, the answer is `"acbd"`.
- **Believing that keeping the *last* occurrence of each letter is correct.** `"bacbdb"`
  refutes it: last occurrences give `"acdb"`, the answer is `"acbd"`.
- **Reaching for DP.** The state would be "set of letters used" × position, i.e. `2^26 · n`.
  The fixed-length observation makes greedy exact, so DP is both slower and unnecessary — but
  you have to *say* why greedy is exact, otherwise it looks like a guess.

---

# 19. Pattern Recognition

## Main Pattern

**Monotonic stack driving a greedy "lexicographically smallest subsequence" construction**, with
a feasibility guard supplied by a last-occurrence table.

## What clues should make me think of it?

- The objective is **lexicographically smallest/largest** and the output is a **subsequence**
  of the input. That pairing almost always means a greedy left-to-right build with a stack.
- The **output length is fixed or bounded in advance** (here: the distinct-letter count; in
  *Remove K Digits*: `n - k`). Fixed length is what makes position-by-position greedy exact.
- The natural algorithm needs to **regret an earlier choice**, and only the most recent choices
  are ever regretted. That is a stack, not a queue and not a heap.
- There is a **legality condition on undoing** — a budget (`k` deletions left) or a
  recoverability test (`this letter appears again later`). The guard on the `while` is where that
  condition lives.

## When should I NOT use this pattern?

- When the objective is **not** decided at the first differing position — e.g. "maximise the
  sum of the kept characters' values" or "maximise length". A local improvement can be paid for
  later there, so greedy stops being exact and you need DP.
- When you are allowed to **reorder** the characters. Then it is a sorting/counting problem and
  the stack contributes nothing.
- When the alphabet is huge *and* you must answer "does `x` appear after `i`?" for many
  different `x`. Here the alphabet is 26, so a flat table works; with a large alphabet you would
  need occurrence lists plus binary search, and the constant stops being free.

## Related pattern

**Remove K Digits (LC 402)** — same machinery, different guard: the pop condition is "I still
have deletion budget" instead of "this character reappears later", and the answer length is
`n - k` instead of the distinct-letter count. Solve them back to back; the contrast between the
two guards is the clearest way to internalise what the `while` condition is actually *for*.
**Smallest Subsequence of Distinct Characters (LC 1081)** is literally this problem.
**Next Greater Element / Daily Temperatures** share the stack but not the greedy-construction
idea — there the stack answers queries rather than holding the answer.

---

# 20. Interview Follow-Ups

**"What if you wanted the lexicographically *largest* result instead?"**
Flip the comparison in the pop guard to `stack[-1] < ch`. Everything else — the last-occurrence
legality test, the duplicate skip, the amortisation — is unchanged. Worth writing out, because
it demonstrates that you understand which line encodes the objective and which lines encode the
constraints.

**"What if the alphabet is arbitrary Unicode instead of 26 lowercase letters?"**
Nothing structural changes: `last_index` is still a dict, and the algorithm is still O(n) time.
Space becomes `O(min(n, A))` instead of `O(1)`, and the fallback "use a 26-length array" trick
is no longer available.

**"What if each letter must appear exactly `m` times instead of once?"**
The stack idea survives but the guard gets harder: you need, for each letter, how many copies
remain ahead, and a per-letter count of how many are already on the stack. The duplicate skip
becomes "skip only if I already hold `m` copies", and the pop guard becomes "this letter has
enough copies remaining to restore what I am about to drop". Doable, but say out loud that the
correctness argument needs redoing — the "moving a copy rightwards never helps" step is no
longer obviously true.

**"Can you do it without a set?"**
Yes, and you probably should for a fixed alphabet: replace `on_stack` with a 26-length boolean
list indexed by `ord(ch) - ord('a')`, and `last_index` with a 26-length int list. Same
asymptotics, worst-case O(1) rather than expected O(1), and noticeably faster in practice.

**"Prove that greedy is exact here."**
The key sentence is *all candidate answers have the same length*, so an improvement at an
earlier position can never be outweighed by anything later. Then give the exchange argument from
section 7: any answer differing from the greedy one first differs at some slot `p`, where the
greedy letter is strictly smaller and still feasible, so the greedy answer is smaller.

---

# 21. Alternative Optimal Approach

**Repeated "smallest feasible letter, then cut and restart".**

This is the version most people derive first, and it is worth knowing because it is a direct
transcription of the greedy definition — no stack, no amortisation argument.

For the current string, walk left to right tracking the smallest letter seen so far and
decrementing a count of remaining copies. Stop at the first index whose character has no copies
left, because you cannot look past it without losing that letter. The smallest letter in the
window you just scanned is the next output character; emit it, then throw away everything up to
and including it, delete all further copies of it, and repeat.

```python
from collections import Counter


class Solution:
    def removeDuplicateLetters(self, s: str) -> str:
        result = []

        while s:
            remaining = Counter(s)
            best = 0  # index of the smallest letter in the reachable prefix
            for i, ch in enumerate(s):
                if ch < s[best]:
                    best = i
                remaining[ch] -= 1
                if remaining[ch] == 0:
                    break  # s[i] was the last copy of ch, so we cannot look further

            chosen = s[best]
            result.append(chosen)
            s = s[best + 1:].replace(chosen, "")

        return "".join(result)
```

- Time: each outer iteration emits one distinct letter, so it runs at most `A = 26` times, and
  each iteration costs O(len(s)) for the `Counter`, the scan and the `replace`. That is
  **O(A · n)** — linear for a fixed alphabet, but with a factor of 26, and genuinely O(n²) if
  the alphabet is unbounded.
- Space: **O(A)** for the counter plus O(n) for the rebuilt string each round.

Why the stack version is the better interview answer: one pass instead of 26, no string
rebuilding, and the amortisation argument is a nice thing to be able to give. Why this one is
still worth knowing: it *is* the greedy definition, so if you get lost mid-interview you can
fall back on it, state its O(26n) cost honestly, and then optimise to the stack. It is also the
easier of the two to prove correct on a whiteboard.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Monotonic stack + greedy smallest subsequence, with a last-occurrence legality guard
**Brute Force:** Choose one occurrence index per distinct letter; take the min over the Cartesian product
**Brute Time:** O(k log k · Π frequencies) — up to `(n/k)^k`, exponential
**Bottleneck:** Rebuilds and compares whole candidates when lexicographic order is settled at the first differing slot; feasibility is never checked cheaply
**Key Insight:** The answer's length is fixed (= number of distinct letters), so per-slot greedy is exact; a letter already placed may be demoted only if it occurs again later
**Optimal Algorithm:** Precompute `last_index`; scan once; skip letters already on the stack; `while stack[-1] > ch and last_index[stack[-1]] > i: pop`; push
**Optimal Time:** O(n) — at most `n` pushes and `n` pops overall, so the inner loop is amortised O(1)
**Optimal Space:** O(26) = O(1) auxiliary
**Invariant:** After index `i`, the stack is the greedy-optimal prefix, holds distinct letters, and every letter not on it still occurs after `i`
**Main Edge Case:** `"bacbd"` → `"acbd"` — the pop of `c` must be *blocked* because `c` never comes back
**Main Coding Trap:** `if ch in on_stack: continue` must run **before** the pop loop, and popping must update `on_stack` in the same statement

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`,
`.java`, `.cpp` or notebook files. A search by title, by LeetCode slug (`remove-duplicate-letters`
and the equivalent `smallest-subsequence-of-distinct-characters`), by normalised filename and by
folder name found no implementation to compare against.

If a solution shows up here later, check it against three things: (a) does the pop condition
include the *last occurrence* guard, or does it pop purely on `stack[-1] > ch`; (b) does it skip
characters already on the stack, and does it keep the membership structure in sync on every pop;
and (c) does the loop body contain any hidden linear operation such as `ch in stack`, `s.index`,
`s[i + 1:]` or a `count` call, which would invalidate an O(n) claim. Also confirm it returns a
`str` rather than a list of characters.
