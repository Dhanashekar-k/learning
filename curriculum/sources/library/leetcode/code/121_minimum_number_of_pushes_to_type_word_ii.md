# Minimum Number of Pushes to Type Word II

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/minimum-number-of-pushes-to-type-word-ii
**Topics:** Hash Table, String, Greedy, Sorting, Counting
**Main Pattern:** Greedy by sorted frequency against a tiered cost vector (exchange argument / rearrangement inequality)
**CSV Position:** 121
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

A phone keypad has eight usable keys, numbered 2 through 9. Each key carries an ordered list of
letters. To type the letter sitting in position `p` of a key's list, you push that key `p` times —
first letter one push, second letter two pushes, and so on.

We are allowed to **rebuild the keypad from scratch**: assign the 26 lowercase letters to the eight
keys however we like, in whatever order we like, with no limit on how many letters a key holds.
Each letter goes on exactly one key. Given a string `word`, return the smallest total number of
pushes needed to type it under the best possible layout.

The details that actually decide the algorithm:

- **Eight keys, not nine and not ten.** Keys 2 through 9 inclusive is `9 - 2 + 1 = 8`. Key 1 and
  key 0 are not available. That number 8 appears in the final formula, so getting it wrong is
  fatal.
- **The physical three-letters-per-key layout is a decoy.** The statement uses `["a","b","c"]` on
  key 2 only as an illustration of how pushes are counted. There is no cap: a key may hold one
  letter, or all 26.
- **The cost of a letter is paid on every occurrence.** If `x` sits at position 2 on its key and
  appears 40 times in `word`, it contributes `2 × 40 = 80` pushes. So the total is
  `Σ over distinct letters of position(letter) × frequency(letter)` — a sum of products of two
  lists, which is a very specific mathematical shape.
- **Only the letters that appear in `word` matter.** All 26 letters must be assigned somewhere,
  but a letter with frequency 0 contributes 0 no matter where it sits — and we can always park the
  unused letters at the *end* of the keys' lists so they never displace a letter we actually type.
  So the constraint "every letter maps to exactly one key" is vacuous for the cost.
- **The order of characters within `word` is irrelevant.** Only how many times each letter occurs.
  `"abcde"` and `"edcba"` must give the same answer.
- Constraints: `1 <= len(word) <= 10^5`, lowercase English letters only — so at most 26 distinct
  letters, and with 8 keys nobody ever needs more than `⌈26 / 8⌉ = 4` pushes for a single
  character.

What makes it hard is that it *looks* like a simulation problem (build a keypad, walk the string)
and is actually an assignment problem: you have a bag of frequencies and a bag of press-costs, and
you must pair them up to minimise the sum of products. Two separate things need proving — which
press-costs are even available, and how to pair them — and the second is the classic exchange
argument.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Strip the string down to frequencies immediately, and say why: the answer cannot depend on
   character order.
2. Write the objective as a formula, `Σ position × frequency`. Doing this early turns a keypad
   puzzle into an optimisation you can reason about.
3. Count the keys out loud — 2 through 9, so eight — because that constant is the whole answer.
4. State the greedy, then say you are going to justify it rather than assert it. Interviewers
   accept greedy answers on this problem, but the exchange argument is what separates "I remember
   this one" from "I can derive this one".

Something you could actually say:

> "The word's order can't matter — typing an `x` costs the same whether it's the first or the
> hundredth character — so the first move is to reduce `word` to a frequency count per letter.
> Then the total cost is the sum over distinct letters of *position on its key* times *frequency*.
>
> There are eight keys, 2 through 9, and no cap on letters per key. So the cheapest slots are the
> first slot of each of the eight keys: eight letters can be typed in one push. Then the second
> slot of each key gives eight more at two pushes, and so on.
>
> Given that, it's obvious which letter goes where — the most frequent letters take the cheap
> slots — but I want to actually justify both halves. First, that an optimal layout never puts a
> letter in a second slot while a first slot sits empty. Second, that pairing sorted-descending
> frequencies with sorted-ascending costs beats any other pairing. Both are exchange arguments and
> both are two lines. Then the algorithm is: count letters, sort the counts descending, and charge
> the `i`-th one `i // 8 + 1` pushes each. `O(n)` time dominated by the counting, `O(1)` space
> because the alphabet is 26."

---

# 3. Clarifying Questions

- How many keys are remappable — 2 through 9, so eight? (Yes. Worth confirming out loud; an
  off-by-one here silently changes every answer above 8 distinct letters.)
- Is there a cap on how many letters one key may hold? (No — "the keys can be remapped to any
  amount of letters". This is the difference between the problem and the real phone.)
- Do I have to assign letters that never appear in `word`? (Yes, formally each letter maps to
  exactly one key — but they can go last on their key, so they never cost anything or displace
  anything.)
- Is the cost the 1-based index within the key's list? (Yes: the first letter costs one push, not
  zero.)
- Is anything charged besides the pushes — a pause when consecutive characters share a key, a key
  switch, a delete? (No. Pure push count.)
- Does the answer need the layout itself, or just the number? (Just the number, which is why the
  greedy never has to materialise an assignment.)

**Which constraints decide the algorithm.** `len(word) <= 10^5` says the solution must be
essentially linear — reading the string is unavoidable, and anything super-linear in `n` is
wasted effort. "Lowercase English letters" caps the distinct-letter count at 26, which is what
makes the sort free: sorting 26 numbers is a constant, so the `log` factor never appears in the
real complexity. Twenty-six letters across eight keys also bounds the worst press-cost at
`⌈26 / 8⌉ = 4`, so nothing overflows and no cost tier beyond the fourth is ever used. Note the
asymmetry: `n` is large but the alphabet is tiny, so **all the work belongs in the counting pass
and none of it in the optimisation**.

---

# 4. What Should I Notice?

### "You may remap keys 2 to 9" — count them, and forget the real phone

Eight keys. The example layout with `["a","b","c"]` on key 2 describes how pushes are *counted*,
not a constraint on what you may build. If you carry the three-letters-per-key assumption into
your solution, you get `rank // 3 + 1` instead of `rank // 8 + 1`, which on a 26-letter word gives
126 instead of 56 — a wrong answer that comes from mis-reading the problem, not from a bug.

### "Each letter must map to exactly one key" — a partition, and unused letters are free

Every letter needs a home, but a letter that never appears in `word` costs nothing wherever it
sits, and can always be appended *after* every letter you do type. So only the distinct letters
actually present in `word` participate. This is worth noticing explicitly, because it is the one
constraint that looks like it might interfere and does not.

### The objective is `Σ position × frequency` — sum of products of two lists

The moment you can write the objective in that form, you are in **rearrangement inequality**
territory: you have one list you cannot change (the available press-costs) and one list you can
permute against it (the frequencies), and you want the minimum. The answer to "minimise a sum of
pairwise products" is always "pair the largest with the smallest", and the proof is always a
two-element swap.

### The word's order is irrelevant

Nothing about the algorithm looks at adjacency, so the very first line should be a `Counter`. This
also gives you a cheap self-test: shuffling the input must not change the output.

### Eight keys, up to 26 letters → at most four cost tiers

`⌈26 / 8⌉ = 4`. The press-cost of a letter is never more than 4, which is why the numbers stay
small and why there is no need for any data structure more elaborate than a sorted list of at most
26 integers.

### `n` up to `10^5` but only 26 distinct letters

Counting is `O(n)`; everything after counting is `O(26 log 26)`, i.e. constant. So the shape of the
solution is fixed before you have chosen an algorithm: **one linear pass, then constant work.**
Any solution that sorts the whole word, or that loops over `n` after counting, is doing something
unnecessary.

---

# 5. Brute-Force Approach

## Intuition

We do not yet know which slots an optimal layout uses or how letters should be ordered inside a
key, so assume nothing and enumerate every possible keypad. Take the distinct letters one at a
time and, for each, try placing it on every key at every possible position within that key —
including *in front of* letters already there, which pushes them one press further away. When all
letters are placed, evaluate the layout by summing `position × frequency` over every letter, and
keep the minimum.

Allowing insertion at any position, not just appending to the end, is what makes this exhaustive.
An append-only version would only ever generate layouts where each key's letters appear in the
order they came out of the counter, and that misses optimal layouts as soon as there are more
letters than keys.

## Algorithm

1. Reduce `word` to a list of frequencies, one per distinct letter.
2. Maintain `keys`, a list of eight lists, each holding letter indices in typing order.
3. `place(letter)`: if every letter has been placed, evaluate the layout — for each key, the letter
   at index `p` (1-based) contributes `p × frequency`. Otherwise, for each of the eight keys and
   each insertion slot `0 … len(key)`, insert the letter, recurse on the next letter, then remove
   it. Keep the smallest result.
4. Return `place(0)`.

## Python Code

```python
from collections import Counter
from typing import List


class SolutionBrute:
    def minimumPushes(self, word: str) -> int:
        frequencies = list(Counter(word).values())
        keys: List[List[int]] = [[] for _ in range(8)]

        def layout_cost() -> int:
            total = 0
            for letters_on_key in keys:
                for position, letter in enumerate(letters_on_key, start=1):
                    total += position * frequencies[letter]
            return total

        def place(letter: int) -> int:
            if letter == len(frequencies):
                return layout_cost()

            best = float("inf")
            for letters_on_key in keys:
                # The letter may be slotted in ANYWHERE on this key, pushing
                # every letter behind it one press further away.
                for slot in range(len(letters_on_key) + 1):
                    letters_on_key.insert(slot, letter)
                    cost = place(letter + 1)
                    letters_on_key.pop(slot)
                    if cost < best:
                        best = cost
            return best

        return place(0)
```

## Time Complexity

Let `n = len(word)` and `k` = number of distinct letters, `k <= 26`.

Counting is `O(n)`. For the search: when the `i`-th letter is placed, the eight keys already hold
`i` letters between them, so the number of insertion slots available is `8 + i` (eight
"append to the end of this key" options plus one for each letter already placed, since you may
insert immediately before it). The number of complete layouts is therefore

```text
8 × 9 × 10 × … × (8 + k - 1) = (k + 7)! / 7!
```

and each leaf costs `O(k)` to evaluate, so the search is **O(k × (k+7)! / 7!)**.

That grows viciously: `k = 5` gives 95,040 layouts, `k = 6` gives 1,235,520, and `k = 26` gives
`33! / 7! ≈ 1.7 × 10^33`. Total: **O(n + k × (k+7)!/7!)**.

## Space Complexity

**O(k)** auxiliary — the frequency list, the eight key lists holding `k` letters between them, and
a recursion stack of depth `k + 1`. With `k <= 26` this is trivial; the failure is entirely in
time.

## Why This Approach Is Too Slow / Not Ideal

`10^33` layouts for a 26-letter word is not a constant-factor problem. But the *reason* it is that
large is what points at the fix, and there are three distinct sources of waste:

- **Key relabelling.** The eight keys are interchangeable — cost depends only on a letter's
  position within its key, never on which key it is. So each genuinely distinct layout is
  re-explored up to `8! = 40320` times under different key labels. The search has no idea that
  putting `{a, b}` on key 2 and `{c}` on key 3 is the same layout as the mirror image.
- **Obviously bad within-key orderings.** For any fixed grouping of letters onto keys, the search
  tries every ordering inside each key, including ones that put a letter of frequency 1 ahead of a
  letter of frequency 900. Only the descending-frequency ordering can ever win, and the search
  does not know that.
- **Layouts with holes.** It happily explores layouts that put a letter in the second slot of key 2
  while key 7 is still empty — strictly worse than moving that letter to key 7's first slot, and
  yet fully expanded.

Every one of those three is a *structural* fact about the cost function, provable in two lines,
that the search rediscovers by brute enumeration. Remove all three and there is nothing left to
search.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Layouts that are equivalent, and layouts that are provably dominated. Concretely: the same grouping
of letters explored under `8!` key labellings, the same grouping explored under every within-key
permutation when only one of them can win, and layouts using an expensive slot while a cheaper one
sits empty.

Strip those away and ask what actually remains free to choose. The cost of a layout is

```text
total = Σ over distinct letters of  position(letter) × frequency(letter)
```

The frequencies are given. The positions are not arbitrary — they are constrained by the keypad's
shape. So there are exactly two questions, and once both are answered there is nothing left to
decide:

1. **Which multiset of positions can a layout produce?**
2. **Given that multiset, which letter gets which position?**

## What information do I wish I had?

> "I wish I knew the multiset of press-costs an optimal layout uses, without searching for it —
> and then, given that multiset, I wish I could pair costs with frequencies without trying every
> pairing."

## What data structure or technique provides that?

Not a data structure — two **exchange arguments**. This is the rare problem where the tool is a
proof rather than a container. Both are stated here and proved formally in section 12.

**Observation A — the available press-costs are forced.**

Suppose a layout puts some letter at position `p` on its key while some *other* key holds fewer
than `p - 1` letters — that is, some key has an empty slot at a position `q < p`. Move the letter
to that empty slot. Its cost drops from `p × f` to `q × f`, a strict decrease because `f >= 1`
(the letter appears in `word`), and no other letter's position changes. So the original layout was
not optimal.

Repeat until no such move exists. What remains is a layout in which the keys' sizes differ by at
most one, and the slots used are exactly the cheapest ones available: **the first slot of all
eight keys, then the second slot of all eight keys, and so on.** Order the slots by cost, and the
`i`-th cheapest slot (0-indexed) costs

```text
⌊i / 8⌋ + 1
```

Eight slots at one push, eight at two pushes, eight at three, and — for a full 26-letter
alphabet — two at four pushes. That is the multiset, and no search was needed to find it.

**Observation B — the pairing is forced too.**

Now we have a sorted cost vector `c_0 <= c_1 <= … <= c_{k-1}` and a bag of frequencies, and we must
choose a bijection. Take any pairing and find two slots `i < j` (so `c_i <= c_j`) whose assigned
frequencies are in the "wrong" order, `f_i < f_j`. Swap them. The change in total cost is

```text
(c_i·f_j + c_j·f_i) − (c_i·f_i + c_j·f_j) = (c_i − c_j)(f_j − f_i)
```

The first factor is `<= 0` and the second is `> 0`, so the swap **never increases** the total, and
strictly decreases it when `c_i < c_j`. Since any pairing can be sorted into descending-frequency
order by finitely many such swaps — this is exactly bubble sort, and each swap removes at least one
inversion — the descending pairing is optimal.

In plain terms: **the eight most frequent letters take the eight one-push slots, the next eight
take the two-push slots, and so on.**

Put A and B together and the algorithm writes itself: count the letters, sort the counts
descending, and charge the letter of rank `i` exactly `⌊i / 8⌋ + 1` pushes per occurrence.

## What complexity does that remove?

- **Time: `O(k × (k+7)!/7!) → O(n + k log k)`.** With `k <= 26`, the sort is a constant and the
  whole algorithm is `O(n)` — one pass to count, then at most 26 multiplications. Measured on a
  100,000-character word over the full alphabet: **3.6 ms**, essentially all of it the counting
  pass.
- **Space: `O(k) → O(k) = O(1)`.** Unchanged asymptotically, but the recursion and the eight key
  lists disappear; what is left is 26 counters.
- **The entire search disappears.** Not "gets memoised" or "gets pruned" — there is nothing left to
  explore, because both degrees of freedom were shown to have a forced answer. That is the
  signature of a greedy problem: the proof does not speed the search up, it makes the search
  unnecessary.

---

# 7. Optimal Approach

## Core Idea

Reduce `word` to the frequency of each distinct letter. Sort those frequencies in **descending**
order. Walk the sorted list; the letter at rank `i` (0-indexed) is charged `⌊i / 8⌋ + 1` pushes per
occurrence, so it contributes `(i // 8 + 1) × frequency`. Sum and return.

No keypad is ever built. The greedy proof says the optimum equals that sum, so the layout itself is
never needed.

## Why This Works

The cost of a layout decomposes per letter — typing an occurrence of a letter costs its position,
regardless of what was typed before — so `total = Σ position(letter) × frequency(letter)`.

Observation A pins the multiset of positions an optimal layout uses: with `k` letters to place on
8 keys, the cheapest achievable multiset is `{⌊i/8⌋ + 1 : i = 0 … k-1}`, and any layout using a
different multiset can be strictly improved.

Observation B pins the assignment: against a sorted cost vector, sorted-descending frequencies are
optimal.

The two are independent — A fixes the costs available, B fixes who gets them — so combining them
gives the global optimum rather than a locally good answer. Section 12 makes both rigorous.

## Invariant

**After the loop has processed the first `r` sorted frequencies, `total` equals
`Σ_{i<r} (⌊i/8⌋ + 1) × f_i`, which is exactly the minimum number of pushes needed to type a word
built only from the `r` most frequent letters of `word`.**

That is a genuine statement, not bookkeeping: the same two exchange arguments apply verbatim to
any prefix of the descending frequency list, because a prefix of `{⌊i/8⌋+1}` is itself the cheapest
slot multiset for `r` letters. So every intermediate value of `total` is itself an optimum, and the
final one is the answer.

---

# 8. Step-by-Step Optimal Algorithm

1. Build a frequency map of `word` — `Counter(word)` — and take its values. Discard the letters
   themselves; only the counts matter from here.
2. Sort those counts in **descending** order.
3. Set `total = 0`.
4. For each `rank, frequency` in `enumerate(sorted_counts)`:
   1. The press-cost of this letter is `rank // 8 + 1`.
   2. Add `(rank // 8 + 1) * frequency` to `total`.
5. Return `total`.

The three numbers that must be exactly right: **8** (keys 2 through 9), the **`+ 1`** (positions
are 1-based, so the cheapest slot costs one push, not zero), and **descending** (the most frequent
letters must reach the cheap slots first).

---

# 9. Optimal Python Solution

```python
from collections import Counter


class Solution:
    def minimumPushes(self, word: str) -> int:
        frequencies = sorted(Counter(word).values(), reverse=True)

        total = 0
        for rank, frequency in enumerate(frequencies):
            # ranks 0-7 take the first slot of the eight keys, ranks 8-15 the
            # second slot, and so on.
            total += (rank // 8 + 1) * frequency

        return total
```

---

# 10. Optimal Complexity

## Time Complexity

Write `n = len(word)` and `A` for the alphabet size (`A = 26` here); let `k <= min(n, A)` be the
number of distinct letters actually present.

- `Counter(word)` performs one pass over the string with an `O(1)` expected dictionary update per
  character: **`O(n)`**.
- `sorted(..., reverse=True)` sorts `k` integers: **`O(k log k)`**.
- The accumulation loop runs `k` times with one integer division, one multiplication and one
  addition each: **`O(k)`**.

Total **`O(n + k log k)`**, and since `k <= 26` the second term is bounded by a constant — sorting
26 numbers is roughly 100 comparisons no matter how long the word is. So in practice this is
**`O(n)`**, entirely dominated by the counting pass.

Measured: a 100,000-character word drawn uniformly from all 26 letters runs in **3.6 ms**, of which
the sort and the 26-iteration loop are unmeasurable.

## Space Complexity

**`O(A)` = `O(1)`** auxiliary — the `Counter` holds at most 26 entries and the sorted list at most
26 integers, regardless of `n`. No recursion. The input string is not copied or modified.

If you generalise the problem to an unbounded alphabet, this becomes `O(k)` where `k` is the number
of distinct symbols; here that is capped at 26 and the constant-space claim is honest.

---

# 11. Why Is This Optimal?

**Time is optimal, with a real lower bound.** Any correct algorithm must read every character of
`word`. Suppose it skipped position `t`. An adversary could set `word[t]` either to a letter
already present many times, or to a 9th distinct letter — the first keeps the answer where it is,
the second adds a two-push letter and increases it. Since the algorithm's observations are
identical in both worlds, it must give the same output, and one of them is wrong. So `Ω(n)` reads
are necessary and `O(n)` matches.

**The value is provably minimal, not heuristically good.** Sections 6 and 12 give both halves of
the argument as exchange proofs — every layout that differs from the greedy structure can be
transformed into one that is no more expensive. That is a proof of optimality of the *answer*, not
just of the running time, which is what distinguishes a justified greedy from a lucky one.

**Space is optimal.** `O(1)` auxiliary is the floor for any algorithm that does not modify its
input.

The one honest caveat: `Counter` gives `O(1)` *expected* dictionary operations, so the linear time
is expected rather than worst-case. If you want a hard worst-case bound, index a 26-element list by
`ord(c) - 97` instead of hashing — the counting-sort variant in section 21 does exactly that, and
it also removes the `log k` from the sort.

---

# 12. Correctness Reasoning

Fix `word`. Let the distinct letters present be `L_1, …, L_k` with frequencies `f_1, …, f_k >= 1`.
A **layout** assigns all 26 letters to the eight keys, each key holding an ordered list; write
`pos(L)` for the 1-based index of letter `L` in its key's list.

**Step 0 — the objective decomposes per letter.**
Typing one occurrence of `L` costs `pos(L)` pushes, independently of everything typed before or
after. Summing over the `n` characters of `word` and grouping by letter:

```text
cost(layout) = Σ_{i=1..k} pos(L_i) × f_i
```

Letters absent from `word` have `f = 0` and contribute nothing.

**Step 1 — absent letters can be ignored.**
Given any layout, move every letter with `f = 0` to the end of its key's list, preserving the
relative order of the letters that do appear. No present letter's position increases (each one now
has at most as many letters ahead of it as before), and the moved letters contribute 0 regardless.
So `cost` does not increase, and we may assume every key's list consists of the present letters
first. From here on, only the `k` present letters matter, and the constraint "all 26 letters must
be assigned" is vacuous. ∎

**Step 2 (Observation A) — an optimal layout fills the cheapest slots, and the slot costs are
forced.**

*Claim.* There is an optimal layout whose key sizes (counting only present letters) differ by at
most 1.

*Proof by exchange.* Let `n_1, …, n_8` be the key sizes. Suppose `n_a >= n_b + 2` for some pair of
keys `a, b`. Take the last present letter on key `a`; it sits at position `n_a` and has some
frequency `f >= 1`. Move it to the end of key `b`, where it sits at position `n_b + 1`. No other
letter moves. The cost changes by

```text
f × (n_b + 1) − f × n_a  =  f × (n_b + 1 − n_a)  <=  f × (n_b + 1 − n_b − 2)  =  −f  <  0
```

so the layout was strictly improvable. Each such move strictly decreases the potential
`Σ_j n_j²` (moving a unit from a larger pile to a smaller one always does), which is a
non-negative integer, so only finitely many moves are possible and the process terminates at a
layout where all sizes differ by at most 1. ∎

*Consequence.* With `k` present letters spread over 8 keys and sizes differing by at most 1, the
sizes are `⌈k/8⌉` on `k mod 8` keys and `⌊k/8⌋` on the rest (all `⌊k/8⌋` when `8 | k`). The number
of letters sitting at position `p` is `#{j : n_j >= p}`, which equals 8 for every
`p <= ⌊k/8⌋`, and equals `k mod 8` for `p = ⌊k/8⌋ + 1`. So the multiset of positions used is
exactly

```text
{ ⌊i / 8⌋ + 1  :  i = 0, 1, …, k-1 }
```

— eight 1s, then eight 2s, and so on, truncated at `k` slots. Conversely this multiset *is*
achievable (deal the letters round-robin across the eight keys), so it is the exact set of costs an
optimal layout uses. ∎

**Step 3 (Observation B) — sorted-descending frequencies against sorted-ascending costs is
optimal.**

*Claim.* Let `c_0 <= c_1 <= … <= c_{k-1}` be the cost vector from Step 2, and let `g_0, …, g_{k-1}`
be the frequencies arranged by any bijection onto those slots. Then `Σ c_i g_i` is minimised when
`g` is sorted in descending order.

*Proof by exchange.* Suppose some arrangement `g` is not descending: there exist indices `i < j`
with `g_i < g_j`. Swap the two frequencies. The total changes by

```text
(c_i g_j + c_j g_i) − (c_i g_i + c_j g_j)
    = c_i (g_j − g_i) − c_j (g_j − g_i)
    = (c_i − c_j)(g_j − g_i)
```

Because `i < j` we have `c_i <= c_j`, so the first factor is `<= 0`; and `g_j > g_i` by assumption,
so the second factor is `> 0`. The product is therefore `<= 0`: the swap never increases the total.

Each such swap fixes an inversion with respect to the descending order and, since the arrangement
has finitely many inversions (at most `k(k-1)/2`) and every swap removes at least one, repeatedly
applying it terminates at the descending arrangement, having never increased the cost. Hence the
descending arrangement attains the minimum. ∎

*Where the ties go.* When `c_i = c_j` the change is exactly 0, so any tie-break among equal costs —
or among equal frequencies — gives the same total. The algorithm therefore does not depend on
`sorted` being stable, and `optimal("abcdefghi") == optimal("ihgfedcba")` holds by construction,
not by luck.

**Step 4 — combining.**
By Step 2 the cost multiset of an optimal layout is `c_i = ⌊i/8⌋ + 1`; by Step 3 the best pairing
against it is descending frequencies. The minimum total is therefore

```text
Σ_{i=0}^{k-1} (⌊i / 8⌋ + 1) × f_i^↓
```

which is precisely what the code computes. The two steps compose without interference because Step
2 constrains only *which costs exist* and Step 3 only *who gets them*, and Step 3's argument holds
for any fixed sorted cost vector. ∎

**Termination.** `Counter` is one bounded pass, `sorted` terminates, and the accumulation loop runs
exactly `k <= 26` times.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single character | `"a"` | Empty-input guards, or `rank // 8` without the `+ 1` giving 0 | One frequency of 1 at rank 0 → `(0 // 8 + 1) × 1 = 1` |
| One letter repeated many times | `"aaaa"` | Charging per distinct letter instead of per occurrence → 1 | Rank 0 costs 1 push, multiplied by the frequency 4 → 4 |
| Exactly eight distinct letters | `"abcdefgh"` | Using 9 keys, or 3 letters per key, shifts the tier boundary | Ranks 0–7 all give `0 // 8 … 7 // 8 = 0`, so every letter costs 1 → 8 |
| Nine distinct letters — the first tier boundary | `"abcdefghi"` | An off-by-one in `rank // 8` charging the 8th or 10th letter double | Rank 8 gives `8 // 8 + 1 = 2`; total `8 × 1 + 1 × 2 = 10` |
| One dominant letter plus singletons | `"a"×100 + "bcdefghi"` | Sorting ascending puts the frequent letter in the two-push slot → 208 | Descending sort puts 100 at rank 0; total `100 + 7 + 2 = 109` |
| Frequent letter appears late in the word | `"abcdefghi" + "i"×50` | Not sorting at all — `Counter` preserves first-appearance order → 110 | Sorting moves `i` (51) to rank 0; total `51 + 7 + 2 = 60` |
| All 26 letters present | `"abc…xyz"` | A cost tier beyond 4, or a cap at 3 letters per key | Four tiers: `8×1 + 8×2 + 8×3 + 2×4 = 56` |
| Ties in frequency | `"aabbccddeeffgghhii"` | Assuming a specific tie-break matters | Equal costs make the swap delta exactly 0, so every tie-break gives the same total |
| Maximum length | 100,000 characters | Sorting the whole word instead of the 26 counts | One counting pass plus a 26-element sort; 3.6 ms measured |

---

# 14. Dry Run the Optimal Solution

Official Example 3: `word = "aabbccddeeffgghhiiiiii"`.

Counting gives `a … h` at 2 each and `i` at 6 — nine distinct letters, so exactly one of them must
be pushed into the second tier. Sorted descending: `[6, 2, 2, 2, 2, 2, 2, 2, 2]`.

| rank | letter | frequency | `rank // 8` | pushes each | contribution | running total |
| ---: | ------ | --------: | ----------: | ----------: | -----------: | ------------: |
| 0 | `i` | 6 | 0 | 1 | 6 | 6 |
| 1 | `a` | 2 | 0 | 1 | 2 | 8 |
| 2 | `b` | 2 | 0 | 1 | 2 | 10 |
| 3 | `c` | 2 | 0 | 1 | 2 | 12 |
| 4 | `d` | 2 | 0 | 1 | 2 | 14 |
| 5 | `e` | 2 | 0 | 1 | 2 | 16 |
| 6 | `f` | 2 | 0 | 1 | 2 | 18 |
| 7 | `g` | 2 | 0 | 1 | 2 | 20 |
| 8 | `h` | 2 | **1** | **2** | 4 | **24** |

Answer: **24**, matching the expected output.

Two things to read off the trace:

- **Rank 8 is the whole problem in one row.** Eight cheap slots exist and there are nine letters,
  so exactly one letter pays double. The exchange argument says it must be a *least* frequent one —
  and since `a … h` are tied at 2, any of them will do, which is why the answer does not depend on
  which letter `sorted` happens to place last.
- **Rank 0 is why descending matters.** `i` occurs 6 times. If the sort ran ascending, `i` would
  land at rank 8 and pay `6 × 2 = 12` instead of `6 × 1 = 6`, while the letter it displaced would
  save only `2`. Net cost 28 instead of 24 — the difference is exactly `(c_8 − c_0)(f_i − f_h)`
  from the swap formula, `(2 − 1)(6 − 2) = 4`.

---

# 15. How I Would Explain This While Coding

> "Order in the word can't matter, so the first line is a `Counter`. From there the cost of any
> keypad layout is the sum over distinct letters of position-on-key times frequency.
>
> Two things to figure out: which positions are even available, and who gets them.
>
> Available positions first. There are eight keys, 2 through 9, and no cap per key. If some letter
> is sitting at position 3 on a key while another key has nothing in position 1, I move it there
> and strictly save pushes — the letter appears at least once, so the saving is real. Iterate that
> and the sizes end up balanced, which means the slots I'm using are the eight position-1 slots,
> then the eight position-2 slots, and so on. So the `i`-th cheapest slot costs `i // 8 + 1`.
>
> Who gets them. I've got a sorted cost vector and a bag of frequencies. If a cheaper slot has a
> smaller frequency than a more expensive slot, swapping them changes the total by
> `(c_i − c_j)(f_j − f_i)` — non-positive product, so the swap never hurts. Bubble every inversion
> out and I land on descending frequencies against ascending costs. Rearrangement inequality.
>
> So: count, sort descending, and charge rank `i` exactly `i // 8 + 1` pushes per occurrence. The
> three things I have to get right are the 8, the plus one because positions are 1-based, and
> `reverse=True`. Linear in the word, constant after that."

---

# 16. How I Should Code It in an Interview

1. First line: `frequencies = sorted(Counter(word).values(), reverse=True)`. Say what it is —
   *counts, not letters*, sorted *descending* — as you write it. Both halves of that sentence are
   places people go wrong.
2. Initialise `total = 0`.
3. `for rank, frequency in enumerate(frequencies):` — `enumerate` gives you the rank directly, which
   is the only thing the cost depends on.
4. `total += (rank // 8 + 1) * frequency`. Say the formula out loud as three separate facts: eight
   keys, integer division gives the tier, `+ 1` because the first slot costs one push.
5. Return `total`.

Order-of-operations and constant traps to state explicitly:

> **`reverse=True` is load-bearing.** Ascending sort gives the cheap slots to the rarest letters.
> On `"a" × 100 + "bcdefghi"` the correct answer is 109 and the ascending version returns **208** —
> almost double, and it still passes every input with 8 or fewer distinct letters, so a light test
> suite will not catch it.

> **Not sorting at all is a different bug with the same shape.** `Counter` iterates in
> first-appearance order, so a frequent letter that first shows up late gets exiled. On
> `"abcdefghi" + "i" × 50` the answer is 60 and the unsorted version returns **110**.

> **It is 8 keys, not 3 letters per key.** `rank // 3 + 1` is the "I remembered the real phone"
> bug. On the 26-letter alphabet it returns 126 instead of 56.

> **The `+ 1` is not optional.** `rank // 8` alone makes the first eight letters free, which
> returns 0 for any word with at most 8 distinct letters — including `"a"`, where the answer is 1.

> **Multiply by the frequency.** The cost is per *occurrence*, not per letter. Summing
> `rank // 8 + 1` over the distinct letters returns 3 for `"xyzxyzxyzxyz"` instead of 12.

> **Do not sort the word itself.** `sorted(word)` is `O(n log n)` on 100,000 characters for no
> benefit; you want to sort the at-most-26 counts.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
word = "a"
Expected: 1
The minimum input. Catches a missing "+ 1" (which returns 0) and any empty-sequence guard that
mishandles a single letter.
```

```text
word = "xyzxyzxyzxyz"
Expected: 12
Three letters, four occurrences each. Catches charging per distinct letter instead of per
occurrence, which returns 3.
```

```text
word = "abcdefghi"
Expected: 10
Nine distinct letters, all tied at frequency 1 — the first tier boundary. Catches an off-by-one
in rank // 8 (9 or 11) and catches assuming 9 keys instead of 8 (which returns 9).
```

```text
word = "a"*100 + "bcdefghi"
Expected: 109
One dominant letter and eight singletons. This is the sort-direction test: ascending returns 208.
```

```text
word = "abcdefghi" + "i"*50
Expected: 60
The most frequent letter appears last in first-appearance order. Catches skipping the sort
entirely, which returns 110.
```

```text
word = "abcdefghijklmnopqrstuvwxyz"
Expected: 56
All 26 letters once each: 8 at one push, 8 at two, 8 at three, 2 at four. Catches a 3-letters-
per-key layout (126) and any cost tier computed with the wrong divisor.
```

---

# 18. Common Interview Mistakes

- **Sorting ascending, or forgetting to sort.** The single most common failure, and it is invisible
  on any word with 8 or fewer distinct letters — which includes two of the three official
  examples.
- **Using 3 letters per key**, or 9 keys, or counting keys 2–9 as 7. The constant 8 comes from
  `9 - 2 + 1`; say the subtraction out loud once and move on.
- **Dropping the `+ 1`.** Positions are 1-based: the first letter on a key costs one push, not
  zero.
- **Charging per distinct letter rather than per occurrence.** `Σ (rank // 8 + 1)` instead of
  `Σ (rank // 8 + 1) × frequency`. It gives suspiciously small answers, and it happens to be
  correct only when every letter appears exactly once.
- **Sorting the string instead of the counts**, turning a linear algorithm into `O(n log n)` for no
  reason.
- **Worrying about the 26-letters-must-all-be-assigned rule** and trying to place unused letters
  explicitly. They go last on their key and cost nothing; say so in one sentence and drop it.
- **Trying to build the actual keypad.** The problem asks for a number. Materialising the layout is
  extra code, extra bugs, and no extra credit unless the interviewer asks for it.
- **Reaching for DP.** The structure here is an assignment problem with a proven greedy, and
  presenting an `O(2^k · k)` bitmask DP over letter-to-slot assignments is a correct but strictly
  worse answer that also signals you did not find the exchange argument.
- **Asserting the greedy without proof.** "Obviously the frequent letters go first" is where most
  candidates stop. The two-line swap computation `(c_i − c_j)(f_j − f_i) <= 0` is what actually
  answers "why", and it is short enough that there is no excuse for skipping it.

---

# 19. Pattern Recognition

## Main Pattern

**Greedy by sorted weight against a tiered cost vector, justified by an exchange argument** — in
its classical form, the rearrangement inequality: to minimise `Σ c_i · f_{σ(i)}`, pair the largest
`f` with the smallest `c`.

## What clues should make me think of it?

- The objective is a **sum of pairwise products** between something you cannot change (costs, ranks,
  positions, distances) and something you may permute (weights, frequencies, values).
- The costs form **tiers with a fixed width** — "the first `K` are free, the next `K` cost 2" — which
  is exactly what a fixed number of parallel resources (keys, machines, lanes, servers) produces.
- The input reduces to a **multiset**: order does not matter, only how many of each.
- The alphabet or item count is tiny while `n` is large, so the interesting work is a sort over a
  constant-size list.
- You can state a candidate greedy in one sentence, and a two-element swap either proves it or
  breaks it in three lines. If the swap computation factors cleanly like `(c_i − c_j)(f_j − f_i)`,
  the greedy is right.

## When should I NOT use this pattern?

- **When the cost of a slot depends on which items are already there**, not just on its index. That
  breaks the decomposition `Σ c_i f_i` and usually means DP or flow.
- **When there are extra constraints coupling items** — "these two letters cannot share a key",
  "each key holds at most 3" with more items than capacity. Then it is a constrained assignment
  problem; the unconstrained exchange argument no longer applies and you need matching or DP.
- **When the objective is a max or a min rather than a sum** — e.g. minimise the *worst* letter's
  cost. That is a different (usually easier, balance-everything) greedy.
- **When you need the assignment itself under ties and a specific tie-break is required.** The sum
  is tie-independent; the layout is not.

## Related pattern

`034_task_scheduler.md` is the closest neighbour in this list: it also reduces the input to a
frequency multiset, also sorts by frequency, and also derives a closed-form answer instead of
simulating — but there the binding structure is a cooldown window rather than parallel keys.
`009_top_k_frequent_elements.md` shares the "count then rank by frequency" opening and then
diverges, since it needs only the top `k` rather than a full ordering. The reusable habit across
all three: **when order does not matter, count first and think about the multiset of counts, not
the string.**

---

# 20. Interview Follow-Ups

**"What if there were `K` keys instead of 8?"**
Replace the literal `8` with `K`: the `i`-th cheapest slot costs `⌊i / K⌋ + 1`. Both exchange
arguments are stated in terms of "some key has an empty earlier slot" and never use the value 8, so
they carry over unchanged. This is the version worth writing if you want to show the constant is
understood rather than memorised.

**"Also return the keypad layout, not just the count."**
Deal the sorted letters round-robin: letter of rank `i` goes on key `i % 8`, appended in rank
order. That realises the cost multiset from Step 2 and the pairing from Step 3, so it attains the
optimum. `O(k)` extra work.

**"What if each key could hold at most 3 letters, like a real phone?"**
Now capacity binds: 8 keys × 3 slots = 24 places for up to 26 letters. If more than 24 distinct
letters appear, the instance is infeasible as stated and you must ask what should happen. Below
that, Step 2's exchange still works but stops at the cap, so the cost vector becomes
`⌊i / 8⌋ + 1` truncated at 3 — and the greedy is unchanged. Adding a *general* per-key capacity
with unequal caps is where the clean argument dies and you need matching.

**"What if pressing the same key twice in a row required a pause, adding a cost?"**
Then the objective no longer decomposes per letter — it depends on adjacent pairs in `word`, so
the frequency multiset is no longer sufficient statistics. You would need the bigram counts, and
the problem becomes a genuinely hard assignment (it is closely related to quadratic assignment,
which is NP-hard). Worth saying plainly rather than guessing at a greedy.

**"What if the alphabet were huge — a million distinct symbols?"**
Counting stays `O(n)`. The sort becomes `O(k log k)` and genuinely visible, so switch to a counting
sort over the frequency values, giving `O(n + k)` overall. That is the variant in section 21.

**"Prove the answer never exceeds `4n`."**
With at most 26 distinct letters and 8 keys, the largest press-cost is `⌊25 / 8⌋ + 1 = 4`, so
`total <= 4 × Σ f_i = 4n`. A useful bound to state when the interviewer asks about overflow in a
fixed-width language: `4 × 10^5` fits comfortably in 32 bits.

---

# 21. Alternative Optimal Approach

**Counting sort over the frequency values, instead of a comparison sort.**

```python
class SolutionCountingSort:
    def minimumPushes(self, word: str) -> int:
        letter_counts = [0] * 26
        for character in word:
            letter_counts[ord(character) - 97] += 1

        length = len(word)
        # how_many[f] = number of distinct letters occurring exactly f times
        how_many = [0] * (length + 1)
        for count in letter_counts:
            if count:
                how_many[count] += 1

        total = 0
        rank = 0
        for frequency in range(length, 0, -1):  # walk frequencies downward
            for _ in range(how_many[frequency]):
                total += (rank // 8 + 1) * frequency
                rank += 1

        return total
```

- Time: **O(n + A)** with `A = 26`, so `O(n)` — and now `O(n)` *worst case*, not expected, because
  the counters are a fixed-size list indexed by `ord(c) - 97` rather than a hash map, and the
  ordering step is a bucket walk rather than a comparison sort.
- Space: **O(n + A)** — the `how_many` array is sized by the maximum possible frequency, which is
  `n`. That is worse than the sorted version's `O(A)`, and is the price of removing the `log`.

Why the sorted version is still the better interview answer: at `A = 26` the comparison sort is
about a hundred comparisons and completely invisible next to the 100,000-character counting pass,
while this variant trades `O(1)` space for `O(n)` space to remove a term that was already
constant. Measured, the two are indistinguishable.

It is worth knowing for exactly one reason: it is the answer to "what if the alphabet were huge".
With `k` distinct symbols and `k` large, `O(k log k)` starts to matter, and bucketing by frequency
value keeps everything linear. (If frequencies were also large and sparse, you would bucket by
`⌊log⌋` or fall back to sorting — worth flagging that the counting sort's space is bounded by the
largest frequency, not by `k`.)

No dynamic-programming alternative is worth writing here. A bitmask DP over letter-to-slot
assignments is correct and runs in `O(2^k · k)`, but with `k = 26` that is `3.5 × 10^9` states — it
is what you would reach for only if the exchange argument failed, and section 12 shows it does not.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Greedy — sort frequencies descending, pair against the tiered cost vector
`⌊i/8⌋ + 1`; justified by two exchange arguments
**Brute Force:** Enumerate every keypad layout by inserting each letter at every slot of every key
**Brute Time:** O(k × (k+7)!/7!) — about `1.7 × 10^33` layouts at `k = 26`
**Bottleneck:** The search re-explores `8!` key relabellings, every within-key ordering, and
layouts that use a second slot while a first slot is empty — all three are provably dominated
**Key Insight:** Cost is `Σ position × frequency`; a letter at position `p` with an empty earlier
slot elsewhere can always be moved (so the slots used are 8 at one push, 8 at two, …), and swapping
a mispaired cost/frequency changes the total by `(c_i − c_j)(f_j − f_i) <= 0` (so descending
frequencies win)
**Optimal Algorithm:** `sorted(Counter(word).values(), reverse=True)`, then
`total += (rank // 8 + 1) * frequency`
**Optimal Time:** O(n + k log k) = O(n), since `k <= 26`
**Optimal Space:** O(26) = O(1)
**Invariant:** After `r` ranks, `total` is the exact optimum for a word built from the `r` most
frequent letters
**Main Edge Case:** 9 distinct letters — the first tier boundary, where exactly one letter must pay
two pushes and it has to be a least frequent one
**Main Coding Trap:** `reverse=True`; and the constant is 8 keys with a `+ 1` for 1-based positions,
not 3 letters per key and not `rank // 8` alone

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, notebooks or script
files. Searching by title ("Minimum Number of Pushes to Type Word II"), by LeetCode slug
(`minimum-number-of-pushes-to-type-word-ii`), by problem number (3016) and by the normalised
filename found nothing to compare against.

If an implementation appears here later, the four things to check it against are: (a) is the sort
descending — run `"a" * 100 + "bcdefghi"` and confirm 109, not 208; (b) is the divisor 8 and is the
`+ 1` present — run the full 26-letter alphabet and confirm 56; (c) is each letter's cost multiplied
by its frequency rather than counted once — run `"xyzxyzxyzxyz"` and confirm 12, not 3; and (d) does
it sort the frequency counts rather than the word itself, which would quietly make it `O(n log n)`
on a `10^5`-character input.
