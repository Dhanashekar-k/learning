# Reorganize String

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/reorganize-string
**Topics:** Hash Table, String, Greedy, Sorting, Heap (Priority Queue), Counting
**Main Pattern:** Greedy placement driven by a max-heap of character counts
**CSV Position:** 41
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We get a lowercase string `s`. We must **permute its characters** so that no two neighbours in
the result are the same letter, and return any one such permutation. If no permutation has that
property, return the empty string.

Details that actually matter:

- We are **rearranging, not editing**. The output must be an anagram of the input: same letters,
  same multiplicities, different order. We never insert, delete or substitute a character.
- **Any** valid arrangement is accepted. There is no "lexicographically smallest" requirement,
  so we are free to pick whatever order is easiest to construct correctly. That freedom is what
  makes a greedy solution legal here — with a "smallest" requirement it would not be.
- The constraint is purely **local**: only positions `i` and `i+1` interact. `"abab"` is fine
  even though `a` appears at distance 2 from itself.
- Only the **counts** matter, not the original positions. `"aab"`, `"aba"` and `"baa"` are the
  same problem instance. The moment you see that, the input collapses from a 500-character
  string to a 26-entry count vector.
- Constraints: `1 <= len(s) <= 500`, lowercase English letters only.

What makes it hard is that there are two questions bundled together and they need different
kinds of reasoning: **"is it possible at all?"** (a counting argument) and **"if so, build one"**
(a construction). Most wrong solutions get one and fumble the other — typically they build
greedily and then have no principled way to say when to give up, or they hard-code a
feasibility rule they cannot justify.

The `n <= 500` bound is small enough that almost anything polynomial passes, so the constraints
are *not* the interesting part here. What is being tested is whether you can derive the
feasibility condition and argue the greedy is correct.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it as a permutation problem and say out loud that only counts matter.
2. Confirm the two things that shape the code: any valid answer is fine (not the smallest), and
   the failure signal is `""` rather than an exception or `None`.
3. Do a tiny example both ways — one feasible, one not — and try to articulate *why* the second
   one fails. That is where the feasibility condition comes from.
4. Name a baseline (try permutations) and its cost, then say you will look for the counting rule.

Something you could actually say:

> "So I'm rearranging the letters — the output has to be an anagram of the input — and the only
> rule is that no two adjacent characters are equal. Any valid arrangement is accepted, which
> is helpful, it means I don't need a tie-break rule. Let me look at `aab`: two a's and one b,
> and `aba` works. Now `aaab`: three a's and one b. I've only got one b to separate them, and
> three a's need two separators, so it's impossible — return `""`. That's already telling me
> the answer is about counts. The dumb version is to try every permutation until one works,
> which is `O(n! · n)` and hopeless at n = 500, but let me write it down first because it makes
> the feasibility question concrete: 'does *any* permutation work?'"

---

# 3. Clarifying Questions

- Do I return **any** valid rearrangement, or is there an ordering requirement like
  lexicographically smallest? (Big difference: the second one needs a different greedy.)
- What exactly should I return when it is impossible — `""`, `None`, or raise?
- Is the alphabet really only the 26 lowercase letters, or should I write it for an arbitrary
  character set? (This changes whether I can use a fixed-size array and whether `log(alphabet)`
  is a constant.)
- Is the input guaranteed non-empty? (Stated: length ≥ 1, so I never have to decide what an
  empty input means.)
- Is a single character considered valid output? (Yes — there is no adjacent pair to violate.)

Do **not** ask "can there be duplicate characters" — duplicates are the entire problem.

**Which constraints actually decide the algorithm:** `n <= 500` means even an `O(n²)` placement
would pass comfortably, so speed is not what is being graded — correctness of the feasibility
rule is. The **26-letter alphabet** is the constraint that matters for the data structure: with
at most 26 distinct keys, a heap holds ≤ 26 entries, so every heap operation is `O(log 26)`,
which is a constant. That is why both the heap solution and the slot-filling solution are
effectively linear here, and why "which is faster" is not a real question at this size.

---

# 4. What Should I Notice?

### "Rearrange the characters" — positions are irrelevant

Nothing about the input's order survives into the answer. Two inputs with the same multiset of
letters have exactly the same set of valid outputs. So the real input is a **count vector**, and
the real problem is: *given counts, lay them out on a line.* Recognising that the input has 500
characters but only 26 degrees of freedom is the first compression.

### "Any two adjacent characters are not the same"

The constraint is between neighbours only, and it involves **equality**, not order. That rules
out sorting-based reasoning about values (there is no "smaller/larger" relation being asked
about) and points at a **placement/scheduling** problem: I have items of several types, and
identical types must not touch. This is the same shape as *Task Scheduler* (identical tasks need
a cooldown of 1) and *Distant Barcodes*.

### The impossible case is driven by one letter

Look at `"aaab"` again. The failure is not about all four letters — it is entirely about `a`.
A single letter with too many copies dooms the whole string no matter what the others are. So
there should be a rule of the form "the **maximum** count must be at most *something*". That is
the shape of the answer, and it means my algorithm needs fast access to *the current maximum
count* — which is precisely what a max-heap gives, and what a plain dict does not.

### "Return any possible rearrangement"

Freedom in the output is what licenses a greedy. When any valid answer is accepted, a greedy
only needs an **exchange/feasibility argument** ("this choice never destroys solvability"), not
an optimality argument. If the problem had demanded the lexicographically smallest, the greedy
would have to be "smallest letter that keeps the rest feasible", which is a different and
strictly harder algorithm.

### `n` is tiny (500) but the answer must be exactly right

Small `n` with a "return `""` if impossible" clause is a strong hint that the graded part is a
**proof-like counting condition**, not asymptotics. Expect to have to justify the threshold.

---

# 5. Brute-Force Approach

## Intuition

The problem literally says "rearrange the characters". So: generate rearrangements, and return
the first one that satisfies the adjacency rule. If we exhaust every rearrangement without
finding one, then no valid arrangement exists and `""` is provably the right answer.

This baseline is worth writing precisely because it *defines* the ground truth for feasibility:
"impossible" means "no permutation works", and the brute force checks exactly that.

## Algorithm

1. Enumerate every permutation of the characters of `s`.
2. For each permutation, scan positions `0 .. n-2` and check `candidate[i] != candidate[i+1]`.
3. Return the first permutation that passes, joined into a string.
4. If none passes, return `""`.

## Python Code

```python
from itertools import permutations


class Solution:
    def reorganizeString(self, s: str) -> str:
        for candidate in permutations(s):
            ok = True
            for i in range(len(candidate) - 1):
                if candidate[i] == candidate[i + 1]:
                    ok = False
                    break
            if ok:
                return "".join(candidate)
        return ""
```

## Time Complexity

`itertools.permutations` on a length-`n` sequence yields `n!` tuples — it treats positions as
distinct, so duplicate letters produce many identical strings and it does not dedupe. For each
tuple the adjacency scan costs up to `n - 1` comparisons. The total is therefore
`O(n! · n)`.

To make that concrete: at `n = 10` that is about 3.6 million permutations — fine. At `n = 13`
it is 6.2 billion — already hours. At `n = 500` the number of permutations has more than a
thousand digits. This is not "slow", it is *never going to finish*.

Worse, the worst case is the **impossible** input: when the answer is `""` we do not get to
return early, so we pay the full `n!` before concluding.

## Space Complexity

`O(n)` auxiliary. `permutations` is a generator, so it holds one tuple of length `n` at a time
plus `O(n)` internal index state; we never materialise the list of permutations.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is enormous and very specific: **it re-explores orderings that differ only by
swapping two identical letters.** For `s = "aaaaab"` there are `6! = 720` permutations but only
`6` distinct strings — every one of the 120 tuples that spell the same string is checked from
scratch. And even among genuinely distinct strings, the search treats each candidate as an
independent object rather than noticing that a prefix which already contains `"aa"` can never
be fixed by anything appended after it.

But the deeper problem is conceptual, not just constant-factor: the brute force is *searching*
for something that can be **decided by counting**. Whether a valid arrangement exists is a
property of the 26 counts, not of any particular ordering, and once you know it exists you can
*build* one directly instead of hunting for it. That is the gap section 6 closes.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Three distinct kinds of repetition, and they suggest different fixes:

1. **Identical strings re-tested.** `permutations` distinguishes the first `a` from the second
   `a`. With counts `c_1 … c_26`, the number of *distinct* strings is
   `n! / (c_1! · … · c_26!)`, so we are re-checking each distinct candidate `∏ c_i!` times.
   Deduping helps but does not save us — the distinct count is still exponential.
2. **Doomed prefixes extended anyway.** If a candidate's first two characters are `aa`, all
   `(n-2)!` continuations of it are still generated and checked. A backtracking search that
   only ever appends a letter different from the previous one fixes this and is a real
   improvement — but it is still exponential in the worst case, because it can still explore
   deep branches that dead-end near the end of the string.
3. **The feasibility question is answered by search.** This is the expensive one. We are running
   an exponential search to answer a yes/no question that (as `"aaab"` hinted) depends only on
   the counts.

## What information do I wish I had?

Two wishes, in this order:

> **Wish 1:** "Before I build anything, I wish I could look at the counts and know immediately
> whether *any* valid arrangement exists."

Let me actually derive it rather than recall it. Suppose in some valid arrangement the letter
`c` occurs `f` times, at positions `p_1 < p_2 < … < p_f`. Validity says no two of these are
adjacent, so `p_{t+1} >= p_t + 2` for every `t`: between consecutive copies of `c` there is at
least one non-`c` character. That forces at least `f - 1` separator characters. Every position
in the string is either one of the `f` copies of `c` or one of those separators (or extra
characters beyond them), so

```
n >= f + (f - 1) = 2f - 1     ⟹     f <= (n + 1) / 2
```

and since `f` is an integer, `f <= (n + 1) // 2` — i.e. `ceil(n / 2)`. Applied to the most
frequent letter, this is a **necessary** condition. Check it against the examples: `"aab"` has
`n = 3`, `maxFreq = 2`, threshold `(3+1)//2 = 2` — allowed, and `"aba"` exists. `"aaab"` has
`n = 4`, `maxFreq = 3`, threshold `(4+1)//2 = 2` — violated, so `""`, which matches. Good.

Whether it is also **sufficient** is not obvious from this argument, and I should say so out
loud rather than assume it. Sufficiency is exactly what the construction below proves: if the
condition holds, the algorithm produces a valid string, so no other obstruction exists.

> **Wish 2:** "While I am building the string left to right, I wish I could ask in `O(1)`:
> *which letter still has the most copies left?*"

Why that specific question? Because the letter with the largest remaining count is the one
closest to violating the bound I just derived. Every character I place shrinks the remaining
length by one; if I place some *other* letter, the top letter's count stays put while the space
available to it shrinks, so its ratio gets worse. Deferring the most frequent letter is exactly
how you paint yourself into a corner. So the greedy rule is: **always spend the scarcest
resource first — place the currently most frequent letter.**

Then the very next character just has to be *different* from it, and by the same argument the
best "different" letter to spend is the **second** most frequent. So I want the top two.

## What data structure or technique provides that?

A **max-heap keyed by remaining count**, holding one entry per distinct letter. Python only
ships a min-heap (`heapq`), so I store `(-count, char)` and the negation turns "smallest tuple"
into "largest count".

Why a heap rather than the alternatives:

- A plain `dict`/`Counter` gives me counts in `O(1)` but finding the maximum is an `O(26)` scan
  each time — fine here, but the heap expresses the intent ("I repeatedly need the extreme
  element") and generalises to a large alphabet.
- A **sorted list** would be wrong to re-sort every step (`O(σ log σ)` per placement), and
  keeping it sorted under decrements is just a worse heap.
- Sorting **once** at the start is not obviously enough, because counts change as I place
  letters and the ranking can change with them. (It turns out that with the right layout order
  one initial sort *is* enough — that is the alternative in section 21 — but that requires an
  extra insight, and a heap needs none.)

The other half of the wish, the feasibility test, needs no data structure at all: one pass over
the `Counter` to get `max(counts.values())` and one comparison.

## What complexity does that remove?

It removes the **search** entirely. We stop asking "does a valid arrangement exist somewhere in
`n!` candidates?" and instead answer it with one comparison on the count vector, then *construct*
an answer in a single sweep. Each of the `n` output characters is produced by `O(1)` heap
operations of cost `O(log σ)` where `σ <= 26`.

`O(n! · n)` collapses to `O(n log σ)` — and with `σ` fixed at 26, `log σ` is a constant, so this
is linear in `n` for this problem's alphabet. Space goes from `O(n)` (permutation state) to
`O(σ)` for the heap plus `O(n)` for the output we are required to produce anyway.

---

# 7. Optimal Approach

## Core Idea

Two phases.

**Phase 1 — decide.** Count the letters. If the largest count exceeds `(n + 1) // 2`, return
`""` immediately; the derivation in section 6 shows no arrangement can exist.

**Phase 2 — construct.** Put every distinct letter in a max-heap keyed by remaining count.
Repeatedly pop the **two** most frequent distinct letters, append them to the output in that
order, decrement both, and push back whichever still has copies left. When fewer than two
distinct letters remain, at most one letter is left with exactly one copy — append it.

Popping *two* at a time is what makes the adjacency rule automatic: the two letters came from
two different heap entries, so they are different letters, and the letter we placed last in a
round is the second-most-frequent one, which is never the same as the first letter of the next
round unless it is still the maximum — and if it is, it was placed one step ago as the *second*
character, so the next round's first character is a different entry. (Section 12 makes this
airtight; the short version is that a letter placed in round `k` is pushed back with a strictly
smaller count and cannot be popped again until round `k+1`, where it can only land in the first
of the two slots — never adjacent to itself.)

## Why This Works

The greedy is safe because of a **feasibility invariant**, not an optimality argument. Write
`m` for the number of characters still to be placed and `f` for the largest remaining count.
Claim: if `f <= (m + 1) // 2` before a round, then after placing the top two letters,
`f' <= (m' + 1) // 2` where `m' = m - 2`.

Let the three largest remaining counts be `f >= g >= t`. After the round the counts become
`f - 1`, `g - 1`, and `t` unchanged, so `f' = max(f - 1, t)` (note `g - 1 <= f - 1`). We need
`f' <= (m - 1) // 2`.

- If `f' = f - 1`: from `f <= (m + 1) // 2` we get `f - 1 <= (m + 1) // 2 - 1 = (m - 1) // 2`.
  (That identity holds for every integer `m >= 1`: for even `m`, `m/2 - 1 = (m-1)//2`; for odd
  `m`, `(m+1)/2 - 1 = (m-1)/2`.)
- If `f' = t`: `t` is the *third* largest, so `3t <= f + g + t <= m`, giving `t <= m / 3`. For
  `m >= 3` we have `m/3 <= (m-1)/2`, so `t <= (m - 1) // 2`. (For `m < 3` there is no third
  letter, so this case cannot arise.)

So the condition we checked once at the start is re-established after every round. Since it
holds when the loop ends, whatever single letter is left over has count `f <= (1 + 1) // 2 = 1`
— exactly one copy — and appending it is safe.

This is why the algorithm never needs to backtrack: the invariant guarantees the remaining
subproblem is still solvable after every greedy choice.

## Invariant

At the top of each loop iteration:

- `result` is a valid arrangement (no two adjacent characters equal) of exactly the characters
  that have been removed from the heap so far.
- The heap contains one entry `(-count, letter)` for every letter with `count >= 1` remaining,
  and nothing else — a letter is pushed back only when its count is still positive.
- Writing `m` for the total remaining count across the heap, the largest remaining count is at
  most `(m + 1) // 2`.
- The last character of `result` is the second-most-frequent letter of the *previous* round, so
  it is not the letter that this round will pop first.

---

# 8. Step-by-Step Optimal Algorithm

1. Build `counts = Counter(s)` and let `n = len(s)`.
2. If `max(counts.values()) > (n + 1) // 2`, return `""`. Nothing else is needed for the
   impossible case.
3. Build a list `[(-freq, ch) for ch, freq in counts.items()]` and `heapq.heapify` it. Negating
   the frequency turns Python's min-heap into a max-heap on count.
4. Create an empty list `result` for the output characters.
5. While the heap holds **at least two** entries:
   1. Pop the top entry as `(first_neg, first_ch)` — the most frequent remaining letter.
   2. Pop the next entry as `(second_neg, second_ch)` — the second most frequent, guaranteed to
      be a *different* letter because it is a different heap entry.
   3. Append `first_ch` then `second_ch` to `result`.
   4. Push `(first_neg + 1, first_ch)` back **only if** `first_neg + 1 < 0` (i.e. copies remain).
   5. Push `(second_neg + 1, second_ch)` back **only if** `second_neg + 1 < 0`.
6. If exactly one entry remains in the heap, append its letter to `result`. The invariant in
   section 7 guarantees its remaining count is exactly 1, so one append is enough.
7. Return `"".join(result)`.

Note step 5 pops *both* letters before pushing *either* back. If you pushed the first one back
before popping the second, you would immediately pop the same letter again and write it twice
in a row.

---

# 9. Optimal Python Solution

```python
import heapq
from collections import Counter


class Solution:
    def reorganizeString(self, s: str) -> str:
        counts = Counter(s)
        n = len(s)

        # A letter appearing f times needs f - 1 separators between its copies,
        # so it needs 2f - 1 <= n positions. Anything more is impossible.
        if max(counts.values()) > (n + 1) // 2:
            return ""

        # Python's heapq is a min-heap, so store negative counts.
        heap = [(-freq, ch) for ch, freq in counts.items()]
        heapq.heapify(heap)

        result = []
        while len(heap) >= 2:
            first_neg, first_ch = heapq.heappop(heap)
            second_neg, second_ch = heapq.heappop(heap)

            result.append(first_ch)
            result.append(second_ch)

            if first_neg + 1 < 0:
                heapq.heappush(heap, (first_neg + 1, first_ch))
            if second_neg + 1 < 0:
                heapq.heappush(heap, (second_neg + 1, second_ch))

        if heap:
            # Only one distinct letter is left. The feasibility test above
            # guarantees its remaining count is exactly 1.
            result.append(heap[0][1])

        return "".join(result)
```

---

# 10. Optimal Complexity

## Time Complexity

Let `n = len(s)` and `σ` be the number of **distinct** letters, so `σ <= 26` here.

- Building the `Counter` touches every character once: `O(n)`.
- `max(counts.values())` scans `σ` entries: `O(σ)`.
- `heapify` on `σ` items is `O(σ)`.
- The main loop appends exactly two characters per iteration (plus at most one at the end), so
  it runs `⌊n/2⌋` times. Each iteration does two pops and at most two pushes, each `O(log σ)`.
  Total loop cost: `O(n log σ)`.
- The final `"".join` is `O(n)`.

Overall **`O(n log σ)`**, and because `σ` is capped at 26 the `log σ` factor is a constant
bounded by ~4.7 — so in practice this is `O(n)` for this problem. At `n = 500` it is a few
thousand operations.

The reason the loop cannot run more than `⌈n/2⌉` times is worth stating explicitly: every
iteration removes two characters from the multiset held by the heap and that multiset only ever
shrinks, so the loop is strictly decreasing on a quantity bounded by `n`. It terminates.

## Space Complexity

**`O(σ)`** auxiliary — the `Counter` and the heap each hold at most 26 entries, independent of
`n`. The `result` list holds `n` characters, but that is the output we are required to produce,
not working space; if you count it, the total is `O(n + σ)`. There is no recursion, so no stack
cost.

---

# 11. Why Is This Optimal?

Time is optimal up to constant factors, with a defensible lower bound. Any correct algorithm
must read all `n` input characters — if it skipped one, an adversary could change that character
from `b` to `a` and flip a feasible instance into an infeasible one (`"aab"` → `"aaa"`) without
the algorithm noticing. And when the answer is non-empty the algorithm must *write* `n`
characters. So `Ω(n)` is forced, and this runs in `O(n log σ)` with `log σ` constant for a
26-letter alphabet.

Where I would *not* overclaim: for a **general** alphabet of size `σ`, the `log σ` factor is
real, and the slot-filling approach in section 21 runs in `O(n + σ log σ)`, which is
asymptotically better when `σ` is large (it pays the log only once per distinct letter, not once
per placement). So the heap solution is the standard interview-optimal answer for this problem's
constraints, not the asymptotically best algorithm in every regime. Say that if pressed.

Space is genuinely minimal: you cannot decide feasibility without knowing the counts, and
storing counts for `σ` distinct letters needs `Ω(σ)` words.

---

# 12. Correctness Reasoning

**When it returns `""`, that is right.** Section 6 derived that a letter occurring `f` times
forces `n >= 2f - 1`. If `maxFreq > (n + 1) // 2` then `n < 2·maxFreq - 1`, so no arrangement —
valid or otherwise — can place that letter without two copies touching. Returning `""` is
correct, and this is a proof, not a heuristic.

**When it returns a string, the string is an anagram of `s`.** Every character appended to
`result` comes from decrementing a heap entry by one, and an entry is pushed back only with its
decremented count. The multiset "characters in `result`" plus "counts still in the heap" is
therefore constant and starts equal to the multiset of `s`. The loop exits when the heap is
empty or holds a single entry, and the final append empties that too, so `result` ends up
holding exactly the characters of `s`.

**No two adjacent characters are equal.** Two cases.

*Within a round:* `first_ch` and `second_ch` come from two separate heap entries, and the heap
holds at most one entry per letter (each letter is pushed back at most once per round, after
being popped once), so `first_ch != second_ch`.

*Across a round boundary:* the last character written in round `k` is `second_ch`, and the first
character written in round `k+1` is the letter with the maximum remaining count. Could that be
`second_ch` again? Yes — `second_ch` may well still be the largest. But that is not a violation,
because the character *between* them is... nothing; they are adjacent. So we must rule it out
properly. Here is the argument: at the start of round `k`, `first_ch` had count `f` and
`second_ch` had count `g` with `f >= g`. After decrementing, they hold `f - 1` and `g - 1`. Any
other letter has count `t <= g`. For round `k+1` to pop `second_ch` first, we would need
`g - 1 >= f - 1` and `g - 1 >= t` — the first gives `g >= f`, so `g = f`. But heap ties are
broken by the character itself, and both entries now hold the same count `f - 1`; the entry that
sorts first by letter is popped first. If that is `second_ch`, then `second_ch < first_ch`
alphabetically — yet `second_ch` was popped *second* in round `k` from equal counts, which by
the same tie-break means `first_ch < second_ch`. Contradiction. So `second_ch` cannot be the
first pop of round `k+1`, and the boundary is safe.

**It never gets stuck.** The invariant proof in section 7 shows `maxRemaining <= (m + 1) // 2`
is preserved by every round, so when the loop ends with one entry left (`m = 1`) that entry's
count is 1 and appending it cannot create a duplicate pair — the character before it was written
as the `second_ch` of the last round, which is a different letter by the argument above.

**It terminates.** Each iteration removes exactly two characters from the heap's total count,
which is a non-negative integer starting at `n`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, single character | `"a"` | Loop that requires two heap entries returns `""`, or an index error reading `result[-1]` | `max=1 <= (1+1)//2 = 1` passes; loop body never runs; the trailing `if heap` appends `"a"` |
| Two identical characters | `"aa"` | Greedy places `a`, finds nothing else, and emits `"aa"` | `max=2 > (2+1)//2 = 1` → `""` before any construction |
| Every character identical | `"zzzzzzzzzz"` | Infinite loop, or output with adjacent duplicates | Same up-front check: `10 > (10+1)//2 = 5` → `""` |
| Exactly at the feasibility boundary | `"aaabc"` (`n=5`, `maxFreq=3`) | An off-by-one such as `> n // 2` wrongly rejects it (`3 > 2`) | `(5+1)//2 = 3`, so `3 > 3` is false — accepted, and the heap builds `"abaca"`-style output |
| One past the boundary | `"aaaabc"` (`n=6`, `maxFreq=4`) | Using `>= (n+1)//2` wrongly rejects the feasible `n=5` case above, or `> (n+1)//2` with `ceil` written as `n//2 + 1` | `(6+1)//2 = 3`, `4 > 3` → `""` |
| Odd length with a maximal letter | `"vvvlo"` (`n=5`, `maxFreq=3`) | Ending with the leftover letter adjacent to its own copy | Invariant forces the leftover count to 1; output `"vlvov"` puts `v` at both ends |
| All distinct characters | `"abcdefghij"` | Over-thinking; some heap variants stall when every count is 1 | Every round pops two count-1 entries and pushes neither back; the loop drains cleanly |
| Maximum size, tight ratio | 250 `a`s + 250 assorted, `n = 500` | Quadratic re-sorting per placement; or a feasibility test using floats (`maxFreq > n/2` fails at exactly `n/2`) | Integer arithmetic only; 250 rounds of `O(log 26)` heap work |

---

# 14. Dry Run the Optimal Solution

`s = "aaabbc"` → counts `a:3, b:2, c:1`, `n = 6`. Feasibility: `3 <= (6+1)//2 = 3` ✔, so we
build. Heap entries shown as `(-count, letter)`, sorted for readability.

| Round | Heap before | Pop 1st | Pop 2nd | `result` after | Pushed back |
| ----- | ----------- | ------- | ------- | -------------- | ----------- |
| 1 | `(-3,a) (-2,b) (-1,c)` | `(-3,a)` | `(-2,b)` | `"ab"` | `(-2,a)`, `(-1,b)` |
| 2 | `(-2,a) (-1,b) (-1,c)` | `(-2,a)` | `(-1,b)` | `"abab"` | `(-1,a)` only — `b` hit 0 |
| 3 | `(-1,a) (-1,c)` | `(-1,a)` | `(-1,c)` | `"ababac"` | nothing — both hit 0 |
| — | empty | — | — | `"ababac"` | loop ends, `if heap` is false |

Result `"ababac"`: `a·b·a·b·a·c`, no adjacent pair equal, and it uses exactly three `a`, two `b`,
one `c`. ✔

Round 2 is the one to notice: `b` is popped second with a count of 1, is written, drops to 0, and
is **not** pushed back — the `if second_neg + 1 < 0` guard is what keeps a dead letter out of the
heap. Without that guard the heap would keep serving zero-count entries and the output would
contain phantom characters.

Now the rejection path, `s = "aaab"`: counts `a:3, b:1`, `n = 4`, threshold `(4+1)//2 = 2`.
`3 > 2`, so we return `""` without touching the heap at all.

---

# 15. How I Would Explain This While Coding

> "Only the counts matter here, so the first thing I'll do is build a `Counter`. Before I build
> anything I want to know whether it's even possible, and I can derive that: if some letter
> appears `f` times, every pair of consecutive copies needs a separator between them, so I need
> `f - 1` separators plus the `f` copies themselves — that's `2f - 1` positions minimum. So `f`
> can be at most `(n + 1) // 2`. If the max count is bigger than that, I return the empty string
> right away.
>
> For the construction: the letter with the most copies left is the one that's closest to
> breaking that bound, so I want to spend it as early as possible — every character I place
> shrinks the space available without shrinking its count. So I'll keep a max-heap of
> `(-count, letter)` and each round I pop the two most frequent letters and write both. They're
> two different heap entries, so they're two different letters, which is the adjacency rule for
> free. Then I push each back only if it still has copies left — that guard matters, otherwise
> zero-count entries stay in the heap.
>
> At the end there might be one entry left over. Because that bound is preserved after every
> round, the leftover always has count exactly 1, so a single append finishes it. That's
> `O(n log 26)` time, which is linear for a fixed alphabet, and `O(26)` extra space."

---

# 16. How I Should Code It in an Interview

1. `counts = Counter(s)` first, and say out loud that this collapses a 500-character input into
   26 numbers.
2. Write the feasibility check **before** the heap, and **derive the threshold out loud** while
   you write it. `(n + 1) // 2` — say "ceiling of n over 2" so the interviewer hears that you
   know why the `+1` is there.
3. Build the heap as `[(-freq, ch) for ch, freq in counts.items()]` and `heapify`. Say
   "negated because `heapq` is a min-heap" — a one-line explanation that pre-empts a question.
4. `while len(heap) >= 2:` — not `while heap:`. Two entries is exactly what a round needs.
5. **Pop both before pushing either back.** Then append both. Then push both back conditionally.
6. Handle the single leftover entry after the loop.

Order-of-operations traps that actually bite here:

> **Pop both, then push back.** If you write `pop → append → push` for the first letter before
> popping the second, the same letter is immediately at the top of the heap again and you write
> `"aa"`. This is the single most common bug in this problem.

> **The push-back guard is `count - 1 > 0`, not unconditional.** With negated counts that reads
> `if first_neg + 1 < 0`. Pushing back a zero-count entry means the heap can later hand you a
> letter you have no copies of, and the output stops being an anagram of the input. If you find
> `-x` confusing under pressure, store `(count, ch)` in a list and use a `heapq` with negated
> keys only at push time — but pick one convention and stick to it.

> **`(n + 1) // 2`, not `n // 2` and not `n / 2`.** `n // 2` rejects the feasible `"aaabc"`
> (3 a's in 5 slots). `n / 2` is a float and the comparison `3 > 2.5` happens to work here, but
> mixing floats into an integer feasibility test is the kind of thing that breaks at scale for
> no reason. Keep it integer.

> **Don't skip the feasibility check and hope the loop notices.** A heap loop with no up-front
> check *can* detect failure — check at the end whether the single leftover entry has count > 1
> and return `""` if so — but then you have to remember that branch, and candidates who go that
> route usually forget it and return a string with a trailing `"aa"`. The up-front check is one
> line and it is the line the interviewer is actually grading.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "aab"
Expected: any valid rearrangement, e.g. "aba"
The happy path. Catches a loop that never runs (wrong `while` condition) and catches
forgetting to append the single leftover character after the loop.
```

```text
s = "aaab"
Expected: ""
The impossible case. Catches a missing feasibility check entirely — a naive heap loop on
this input produces "abaa" or similar, which is silently wrong.
```

```text
s = "aaabc"
Expected: a valid rearrangement (max count 3 in n = 5 is exactly the limit)
The boundary. Catches an off-by-one in the threshold: `n // 2` gives 2 and wrongly rejects
this; `>=` instead of `>` also wrongly rejects it.
```

```text
s = "a"
Expected: "a"
Minimum input. Catches code that assumes the heap always has two entries, and catches an
index error if you peek at result[-1] before writing anything.
```

```text
s = "abcdefghij"
Expected: any permutation (all counts are 1, so nothing can conflict)
All-distinct. Catches push-back logic that re-inserts zero-count entries: with that bug the
output is longer than the input, which an anagram check catches immediately.
```

```text
s = "a" * 250 + "bcde" * 62 + "bc"   (n = 500, max count 250 = (500+1)//2 exactly)
Expected: a valid rearrangement
Maximum size at the tight ratio. Verify the output length equals 500, the character counts
match the input, and no two neighbours are equal — do not eyeball a 500-character string.
```

The right way to test this problem is with a **validator**, not with expected strings: assert
`Counter(out) == Counter(s)` and `all(out[i] != out[i+1] for i in range(len(out)-1))`. Any
valid answer is accepted, so comparing to a hard-coded string will produce false failures.

---

# 18. Common Interview Mistakes

- **Pushing a letter back before popping the second one**, which lets the same letter be popped
  twice in a row and emits `"aa"`. Pop, pop, write, push, push.
- **Guessing the feasibility threshold instead of deriving it.** `n // 2` and `(n + 1) // 2`
  differ on exactly the boundary cases the tests target, and if you cannot say *why* `2f - 1`
  positions are needed you will guess wrong under pressure.
- **Skipping the feasibility check and relying on the loop.** Then `"aaab"` yields a
  well-formed-looking but invalid string, and you have no place to return `""` from.
- **Re-inserting zero-count entries**, which makes the output longer than the input. Compare
  `len(out)` with `len(s)` in your own testing — it catches this instantly.
- **Sorting once by count and laying the letters down in order** (`"aaabbc"` → `"aaabbc"`).
  Sorting is part of the *alternative* solution in section 21, but only in combination with the
  even-indices-then-odd-indices placement. Sorting alone does nothing.
- **Building the string with `result = result + ch` inside the loop.** Python strings are
  immutable, so each concatenation copies the whole prefix and the loop becomes `O(n²)`. Append
  to a list and `"".join` once.
- **Testing against a fixed expected string.** `"aab"` may legitimately return `"aba"` from one
  implementation and `"bab"`-style variants from another (well, not for this input, but for
  larger ones yes). Write a validator.
- **Claiming `O(n)` while calling `max(counts.values())` inside the loop.** Once, before the
  loop, it is `O(26)`. Inside the loop it makes the whole thing `O(26n)` — still fine here, but
  it contradicts the complexity you just claimed, and interviewers notice.

---

# 19. Pattern Recognition

## Main Pattern

**Greedy construction driven by a max-heap of frequencies** — repeatedly spend the most
constrained resource, with a counting argument establishing feasibility up front.

## What clues should make me think of it?

- The input is a **multiset**: the answer depends only on how many of each item there are, not
  on their original order.
- There is a **spacing / cooldown constraint** between identical items ("not adjacent", "at
  least `k` apart", "cannot run the same task twice in a row").
- The problem asks for **any** valid arrangement, not an optimal or lexicographically-extreme
  one — that is what makes a greedy legal without an exchange argument about optimality.
- There is an explicit **"return `""` / `-1` if impossible"** clause, which almost always means
  there is a clean counting condition to derive.
- The alphabet or item-type count is small (26 letters, 26 tasks), so per-step `log σ` is free.

## When should I NOT use this pattern?

- When the output must be **lexicographically smallest** (or otherwise optimised). Then "take
  the two most frequent" is wrong — you need "take the smallest letter that keeps the remainder
  feasible", which requires a feasibility test inside the loop, not just at the start.
- When the constraint is **non-local** — e.g. "no letter may appear twice in any window of
  length 5" with interacting windows — a frequency heap does not capture the state.
- When items are **not interchangeable** (they carry positions, deadlines or weights that matter
  individually). Then it is a scheduling/DP problem, not a counting one.
- When you need to **count** the valid arrangements rather than produce one. That is a
  combinatorics/DP problem; a greedy tells you nothing about how many solutions exist.

## Related pattern

**Task Scheduler (LeetCode 621)** is the same skeleton with a cooldown of `k` instead of 1, and
it has the same two-part structure: a closed-form feasibility/length formula derived from the
most frequent task, plus a heap-driven simulation. **Rearrange String k Distance Apart (358)**
is the direct generalisation of *this* problem to distance `k` and needs a FIFO cooldown queue
alongside the heap. **Distant Barcodes (1054)** is literally this problem with integers instead
of letters and is the cleanest place to reuse the section-21 slot-filling trick. **Longest Happy
String (1405)** is the same heap greedy with a cap of two consecutive identical letters.

---

# 20. Interview Follow-Ups

**"What if identical characters must be at least `k` apart, not just non-adjacent?"**
That is LeetCode 358. Keep the max-heap, but after writing a letter park it in a FIFO queue
together with the index at which it becomes eligible again; before each write, move anything
whose cooldown has expired from the queue back into the heap. If the heap is empty while the
queue is non-empty, the arrangement is impossible. The feasibility bound generalises: with the
most frequent letter appearing `f` times you need at least `(f - 1) · k + 1` positions.

**"Prove that `maxFreq <= (n+1)//2` is not just necessary but sufficient."**
The construction *is* the proof: section 7 shows the bound is preserved after every round, so
the algorithm never gets stuck and always emits a full valid string. That is a constructive
sufficiency proof, which is stronger than a counting one.

**"Return the lexicographically smallest valid rearrangement."**
The greedy changes shape. At each position, try letters in alphabetical order; tentatively place
the smallest one that differs from the previous character, then check whether the *remaining*
counts still satisfy `maxRemaining <= (remaining + 1) // 2`. Take the first letter that passes.
That is `O(n · σ)` and needs the feasibility test in the loop rather than once at the start.

**"What if the alphabet is arbitrary Unicode instead of 26 letters?"**
Nothing structural changes, but the complexity claim does: `σ` is no longer a constant, so the
heap version is `O(n log σ)`. If `σ` is large, prefer the slot-filling method in section 21,
which pays `O(σ log σ)` for one sort and then places every character in `O(1)`.

**"Can you do it without a heap?"**
Yes — see section 21. Sort the distinct letters once by descending count and fill positions
`0, 2, 4, …` then `1, 3, 5, …`. That is the more elegant answer and it is `O(n + σ log σ)`.

**"What if characters arrive as a stream and you must emit output online?"**
You cannot, in general: whether the current character can be emitted depends on how many copies
of each letter are still coming. Without lookahead an adversary can always force a violation, so
the honest answer is that this problem is inherently offline.

---

# 21. Alternative Optimal Approach

**Fill the even positions first, then the odd ones, in descending-frequency order.**

This is the same feasibility check followed by a completely different construction — one with no
heap and no loop-carried state at all.

```python
from collections import Counter


class Solution:
    def reorganizeString(self, s: str) -> str:
        counts = Counter(s)
        n = len(s)
        if max(counts.values()) > (n + 1) // 2:
            return ""

        # Most frequent letter first, so the only block long enough to wrap
        # dangerously is the one that starts at slot 0.
        letters = sorted(counts, key=lambda ch: -counts[ch])

        slots = [""] * n
        position = 0
        for ch in letters:
            for _ in range(counts[ch]):
                slots[position] = ch
                position += 2
                if position >= n:
                    position = 1  # even slots exhausted, switch to odd ones

        return "".join(slots)
```

**Why it works.** Let `h = (n + 1) // 2` be the number of even positions. The fill order visits
even index `2t` at step `t` and odd index `2u + 1` at step `h + u`. So for adjacent string
positions:

- `2t` and `2t + 1` are filled at steps `t` and `h + t` — **`h` steps apart**.
- `2u + 1` and `2u + 2` are filled at steps `h + u` and `u + 1` — **`h - 1` steps apart**.

Each letter occupies a *contiguous block* of fill steps of length equal to its count `f`. Two
positions receive the same letter only if their fill steps lie in the same block, which requires
their step distance to be at most `f - 1`. The first case needs `f >= h + 1`, impossible under
the feasibility check. The second case needs `f >= h`, so `f = h` exactly — and since letters are
placed in descending-count order, a letter with the maximum possible count `h` is the *first*
one, occupying steps `[0, h-1]`. For both steps `u + 1` and `h + u` to fall inside `[0, h-1]` we
need `h + u <= h - 1`, i.e. `u <= -1`, which is not a real position. So no conflict is possible.
**The descending sort is load-bearing** — remove it and this construction breaks.

- **Time:** `O(n + σ log σ)`. The sort is over the ≤ 26 distinct letters, not over `n`; the fill
  loop writes each of the `n` slots exactly once at `O(1)` each.
- **Space:** `O(n)` for the slot array plus `O(σ)` for the counts.

**Which to bring to an interview.** The heap version is the safer answer: the greedy rule ("take
the two most frequent") is easy to state, easy to justify, and generalises directly to the
`k`-distance and Task Scheduler follow-ups. The slot-filling version is shorter, faster, and more
impressive — but its correctness argument is a step-distance argument that is easy to get wrong
under pressure, and it does not generalise to `k > 1`. Know the heap one cold; offer this one as
"there's also a way to do it with no heap at all" if there is time.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Counting + greedy construction via a max-heap of remaining frequencies
**Brute Force:** Enumerate permutations, return the first with no equal neighbours
**Brute Time:** `O(n! · n)` — worst case is the *impossible* input, where nothing returns early
**Bottleneck:** Using an exponential search to answer a yes/no question that only depends on the
26 counts, then re-testing orderings that differ only by swapping identical letters
**Key Insight:** A letter appearing `f` times needs `f - 1` separators, so `n >= 2f - 1` and
`maxFreq <= (n + 1) // 2`; and the letter with the most copies left is always the safest one to
spend next, because waiting only shrinks the space available to it
**Optimal Algorithm:** Reject if `maxFreq > (n + 1) // 2`; else pop the two most frequent letters
off a max-heap, write both, push back only those with copies left; append the final leftover
**Optimal Time:** `O(n log σ)` with `σ <= 26`, i.e. linear for this alphabet
**Optimal Space:** `O(σ)` auxiliary (`O(n)` counting the output string)
**Invariant:** After every round, `maxRemaining <= (remaining + 1) // 2`, so the leftover letter
always has count exactly 1
**Main Edge Case:** `"aaabc"` — max count 3 in `n = 5` is exactly at the limit and must be
accepted; `n // 2` wrongly rejects it
**Main Coding Trap:** Pop **both** letters before pushing **either** back, and push back only
when the decremented count is still positive

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`
implementations, no notebooks. Searching by title (*Reorganize String*), by LeetCode slug
(`reorganize-string`), by problem number (767) and by normalised filename found nothing.

If an implementation turns up later, the three things to check it against are: (a) does the
feasibility test use `(n + 1) // 2` rather than `n // 2` or a float comparison — test it on
`"aaabc"` and `"aaaabc"`; (b) does the heap loop pop both letters before pushing either back,
and does it push back only when the decremented count is positive — test that the output length
equals the input length; (c) does it validate the answer with a `Counter` comparison plus an
adjacency scan rather than against a hard-coded expected string, since any valid rearrangement
is accepted.
