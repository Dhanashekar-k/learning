# Fruit Into Baskets

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/fruit-into-baskets
**Topics:** Array, Hash Table, Sliding Window
**Main Pattern:** Variable-size sliding window with a frequency map ("at most K distinct")
**CSV Position:** 29
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

The statement is dressed up as a story, and the entire difficulty of this problem is undressing
it. Here is the story: trees stand in a row, `fruits[i]` is the *type* of fruit growing on tree
`i`. You carry two baskets. A basket may only ever hold one type of fruit, but it holds an
unlimited amount of it. You pick a tree to start at, then walk right, and you **must** take
exactly one fruit from every tree you pass. The moment you reach a tree whose fruit fits in
neither basket, you stop. Return the largest number of fruits you can end up with.

Now translate it, phrase by phrase, into array language. This translation *is* the problem:

| Story phrase | What it means about the array |
| ------------ | ----------------------------- |
| "start at any tree, then move right" | you choose a **starting index** freely |
| "pick from **every** tree you pass" — no skipping | the trees you harvest form a **contiguous subarray** |
| "exactly one fruit per tree" | number of fruits picked = **length** of that subarray |
| "two baskets, one fruit type each" | the subarray contains **at most 2 distinct values** |
| "no quantity limit" | *counts* of each type are irrelevant — only the number of distinct types matters |
| "stop at the first tree that doesn't fit" | the harvest ends immediately before a violation, i.e. the subarray is maximal |

Put those together and the question becomes one sentence:

> **Return the length of the longest contiguous subarray of `fruits` containing at most two
> distinct values.**

Once you have written that sentence down, the fruit, the farm and the baskets never appear
again. Everything after this point is an ordinary subarray problem.

Wording details that change the algorithm:

- **"Two baskets" is a limit on distinct *types*, not on the number of fruits.** Candidates
  who misread this try to return `min(2, n)` or start counting pairs. The 2 is a cap on
  *variety*, and variety is unbounded in quantity.
- **You may not skip a tree.** That single rule is what forces contiguity. If skipping were
  allowed, the answer would be the sum of the counts of the two most frequent types in the
  entire array — a completely different (and much easier) problem.
- **"At most", not "exactly", two types.** A row that is entirely one type is legal; you just
  leave one basket empty. `[2,2,2,2,2]` answers `5`, not `0`.
- Constraints: `1 <= fruits.length <= 10^5` and `0 <= fruits[i] < fruits.length`. The array is
  never empty, and the type labels are already dense integers in `[0, n)`.

What actually makes it hard: not the algorithm, but (a) noticing the translation above, and
(b) maintaining "how many distinct types are in my current window" correctly as the window's
left edge slides — which, as section 6 shows, is where a `set` quietly fails and a counter
is needed.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the story as the array question, out loud, in one sentence. This is the single
   highest-value thing you can say on this problem — it proves you can strip a narrative down
   to a spec.
2. Confirm the two rules that make it contiguous: you must pick from every tree, and you stop
   at the first tree that doesn't fit.
3. Check "at most two" versus "exactly two".
4. Run one tiny example by hand.
5. Name the brute force and its cost before optimising.

Something you could actually say:

> "Let me re-say this without the fruit. The trees are an array of type labels. Because I have
> to pick from every tree as I walk right, whatever I harvest is a contiguous block. Because
> one fruit comes off each tree, the number of fruits is just the length of that block. And two
> baskets, one type each, unlimited size, means the block can contain at most two distinct
> labels. So I'm looking for the longest contiguous subarray with at most two distinct values —
> is that a fair restatement?
>
> Quick check on `[1,2,3,2,2]`: the block `[2,3,2,2]` has two labels and length 4, and I can't
> do better, so the answer is 4. Matches the expected output.
>
> The obvious first solution is to try every starting tree and walk right until a third type
> shows up — that's O(n²) in the worst case, like an array that's all one type. Let me write
> that, and then look at what it's recomputing."

---

# 3. Clarifying Questions

Questions that are genuinely open here:

- Do you want the **number of fruits**, or the actual start and end tree? (The count — but the
  index range is a natural follow-up and costs two extra variables.)
- Must I use **both** baskets, or is one enough if the whole row is a single type? ("At most
  two" — one is fine.)
- Are the type labels arbitrary integers, or bounded? (Here `0 <= fruits[i] < n`, which is a
  gift: the labels are already compressed into a dense range.)
- Am I ever allowed to walk past a tree without picking, or to walk left? (No to both — this is
  what forces a contiguous window rather than a subsequence.)
- Can I dump a basket and start it on a new type mid-walk? (No. If that were allowed the
  problem would collapse: you could take the whole row.)

Do **not** ask whether the array is sorted or whether you may reorder it — the row of trees is
physically fixed, and the statement says so.

**Which constraints actually decide the algorithm:** `n` up to `10^5` means an O(n²) scan is
about `5 × 10^9` steps — hopeless in any language and absurd in Python, so the target is O(n),
or at worst O(n log n). The cap of **2** distinct types is a *constant*, not an input, which is
what makes the per-step state O(1) and lets the whole solution run in O(1) auxiliary space.
Finally, `0 <= fruits[i] < n` means a plain `[0] * n` list could serve as the frequency counter
instead of a dictionary — irrelevant asymptotically, but it is the right answer if an
interviewer asks how you would avoid hashing in a language where hashing is expensive.

---

# 4. What Should I Notice?

### "Start at any tree and pick from every tree while moving right"

This is the sentence that makes it a **subarray** problem rather than a subset problem. You do
not get to choose *which* trees — you only choose where to start and, implicitly, where you are
forced to stop. The harvested trees are an interval `[left, right]`. Whenever a problem's answer
is "some interval of the array, chosen to maximise something", there are only two serious
families to reach for: **prefix sums** (when the condition is additive and you need range
values) and **sliding window / two pointers** (when the condition is a feasibility test that
behaves predictably as the interval grows). Which one applies is decided by the next clue.

### "Two baskets, each holding one type, with no quantity limit"

The *only* property of the interval that matters is how many **distinct** values it contains.
Not the sum, not the maximum, not the counts — just the size of the set of labels. So the
feasibility test is `distinct(left, right) <= 2`.

### The feasibility test is monotone — this is the real clue

Ask the question that decides sliding window versus everything else:

> If `[l, r]` is invalid, is `[l, r+1]` necessarily invalid too?

Yes. Adding a tree on the right can only add labels to the set, never remove one. Equivalently:
**every sub-interval of a valid interval is valid**, and **every super-interval of an invalid
interval is invalid**. That downward-closed structure has a direct consequence:

> For each right endpoint `r`, let `L(r)` be the smallest left endpoint for which `[L(r), r]` is
> valid. Then `L` is **non-decreasing** in `r`.

Proof sketch: `[L(r), r+1]` might be invalid, in which case `L(r+1) > L(r)`; but `[L(r) - 1, r]`
is invalid by minimality of `L(r)`, and `[L(r) - 1, r+1]` contains it, so it is invalid too —
so `L(r+1)` can never drop below `L(r)`. Two pointers that both only ever move forward are
therefore sufficient, and that is exactly what buys the linear time.

### "Maximum number of fruits" is really "maximum length"

Because exactly one fruit comes off each tree, the objective is unweighted: maximise
`right - left + 1`. There is no sum to maintain, no product, no max — just a length. That keeps
the window state tiny.

### `1 <= fruits.length <= 10^5`

Rules out the quadratic brute force. Combined with "the answer is an interval", O(n) sliding
window is the obvious target.

### `0 <= fruits[i] < fruits.length`

The labels are pre-compressed into `[0, n)`. This is a hint that the problem setters expect you
to count occurrences by label, and it tells you an array-based counter is available. It also
warns you that **`0` is a legitimate fruit type** — do not use `0` as a "no fruit here"
sentinel, and do not write `if fruits[i]:` anywhere.

### Where this sits among problems you already know

This is the `K = 2` instance of "longest substring with at most K distinct". Problem 3 in this
list, *Longest Substring Without Repeating Characters*, is the same window shape with the
predicate "no label repeats"; problem 168, *Maximum Length Substring With Two Occurrences*, has
the predicate "no label appears more than twice"; problem 138, *Max Consecutive Ones III*, uses
"at most k zeros flipped". Once you see that these are one template with a swappable predicate,
this problem stops being memorisation.

---

# 5. Brute-Force Approach

## Intuition

The answer is an interval, so enumerate intervals. Fix the starting tree, then simulate the
walk literally as the story describes it: keep a set of the types currently in the baskets,
step right one tree at a time, and stop the moment a tree carries a third type. Record how far
you got. Repeat for every starting tree.

This has the pleasant property of being a direct transcription of the problem statement, which
makes it very hard to get wrong — exactly what you want from a baseline.

## Algorithm

1. `best = 0`.
2. For each `start` in `0 .. n-1`:
   1. `types = set()`, `end = start`.
   2. While `end < n`:
      - If `fruits[end]` is already in `types`, it fits in a basket you have already opened —
        advance `end`.
      - Otherwise it is a new type. If you already hold 2 types, **stop** (the third fruit does
        not fit). If you hold fewer than 2, add it to `types` and advance `end`.
   3. The walk harvested trees `start .. end-1`, so update `best = max(best, end - start)`.
3. Return `best`.

Note the order inside the loop: the "would this be a third type?" check happens **before**
adding, otherwise the set would briefly hold three labels and the walk would run one tree too
far.

## Python Code

```python
from typing import List


class BruteForceSolution:
    def totalFruit(self, fruits: List[int]) -> int:
        n = len(fruits)
        best = 0

        for start in range(n):
            types = set()
            end = start
            while end < n:
                if fruits[end] not in types:
                    if len(types) == 2:
                        break          # a third type would not fit in the baskets
                    types.add(fruits[end])
                end += 1
            best = max(best, end - start)

        return best
```

## Time Complexity

The outer loop runs `n` times. The inner walk from a given `start` runs until it meets a third
type or falls off the end, so it costs `O(e - start)` where `e` is where it stopped — anywhere
from 1 step to `n - start` steps. The worst case is an array with at most two distinct labels
overall, such as `[1] * n`: then *every* start walks all the way to the end, and the total work
is `n + (n-1) + (n-2) + ... + 1 = n(n+1)/2`. That is **O(n²)**, and with `n = 10^5` it is about
`5 × 10^9` set operations — minutes, not milliseconds.

Even the "typical" case is bad: any array whose runs of two types are long keeps the inner loop
long for many consecutive starts.

## Space Complexity

**O(1)** auxiliary. `types` never holds more than 2 labels because the loop breaks before a
third is inserted; everything else is a handful of integers.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is easy to name precisely: **each start re-walks a suffix that the previous
start already walked, and it throws away everything the previous walk learned.**

Take `fruits = [1,1,1,1,1,1,2,2,2,3]`. The walk from `start = 0` covers indices `0..8` and stops
at the `3`. The walk from `start = 1` then rebuilds an empty set and re-examines indices
`1..8` — eight trees it has already been told about — to reach exactly the same stopping point.
So does `start = 2`. The stopping index is *the same or later* every time (that is the
monotonicity from section 4), yet we recompute it from scratch `n` times, at O(n) each.

There are two separate pieces of repeated work hiding in there, and it is worth separating them
because they need different fixes:

1. The **right endpoint restarts** at `start` every time, even though it provably never needs to
   move backwards.
2. The **set of current types is rebuilt** from scratch every time, even though moving the left
   edge one step right changes it by at most one label.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Write down what the brute force computes for each start `s`: the largest `e_s` such that
`fruits[s .. e_s - 1]` holds at most two distinct labels. That is `n` separate scans producing
`n` numbers `e_0, e_1, ..., e_{n-1}`.

Two facts about that sequence:

- `e_s` is **non-decreasing**. Dropping the leftmost tree can only remove a label from the set,
  never add one, so the walk from `s + 1` can go at least as far as the walk from `s`.
- The scan for `s + 1` re-reads every tree in `[s+1, e_s)` and re-derives a fact it already had:
  those trees carry at most two labels between them.

So we compute a monotone sequence by `n` independent forward scans, when a monotone sequence is
exactly what a single forward pointer can produce. The total *useful* movement of the right
endpoint across the whole problem is `n` steps. The brute force spends `Θ(n²)` steps producing
those `n` steps of progress.

## What information do I wish I had?

Two wishes, and both matter:

> **Wish 1:** "When I advance the start by one tree, I want to *resume* the previous walk from
> where it stopped, not restart it."

The monotonicity argument above says this is legal: the new stopping point is at or after the
old one, so nothing before it needs re-examining. That converts `n` scans into one pointer
sweeping forward `n` times in total.

> **Wish 2:** "At any moment I want to know, in O(1), how many distinct types are currently
> inside my window — and I want that answer to stay correct when I drop a tree off the left
> end."

The second half of Wish 2 is the subtle part, and it is where the natural first idea breaks.

## What data structure or technique provides that?

**A frequency map (a multiset), not a set.**

Think about why a plain `set` of labels fails. Suppose the window is `[1, 2, 1]` and the set is
`{1, 2}`. Now the left pointer moves past the leading `1`. Should `1` leave the set? No — there
is still a `1` at the right end. A set cannot tell you that, because it forgot how many `1`s
there were. To answer "is this label still present after removing one copy?" you would have to
rescan the window, which puts the O(n) back.

A dictionary `label -> count of that label inside the window` answers it in O(1):

- Tree enters on the right: `count[label] += 1`.
- Tree leaves on the left: `count[label] -= 1`, and **if the count reaches 0, delete the key.**
- Number of distinct labels in the window: `len(count)`.

That deletion is not cosmetic. If you leave zero-valued keys in the dictionary, `len(count)`
counts labels that are no longer in the window, the shrink loop never terminates for the right
reason, and `left` runs off the end of the array. It is the number one bug in this problem.

Combined with Wish 1, this gives the standard **variable-size sliding window**: `right` advances
once per iteration; `left` advances only as much as needed to restore `len(count) <= 2`; both
pointers are monotone.

Why not the alternatives:

- **Sorting** destroys adjacency, and adjacency is the whole point. Non-starter.
- **Prefix sums** work for additive predicates (`sum <= X`). "Number of distinct values in a
  range" is not additive — you cannot subtract two prefix distinct-counts and get the range's
  distinct count. So the prefix-sum family does not apply here.
- **Binary search on the answer length** would work (for a fixed length `L`, sweep all windows
  of that length and test validity, which is monotone in `L`) but it costs an extra `log n`
  factor and more code for nothing.

## What complexity does that remove?

It removes the restart entirely. Over the whole algorithm:

- `right` takes exactly `n` steps.
- `left` takes at most `n` steps, because it never decreases and is bounded by `n`.
- Each step of either pointer performs O(1) dictionary work.

Total: **O(n²) → O(n)**. And unusually, the trade is free — the dictionary holds at most three
keys at any instant (two allowed types plus the intruder that triggered the shrink), so space
stays **O(1)**. Most brute-force-to-optimal jumps buy time with space; this one does not.

---

# 7. Optimal Approach

## Core Idea

Maintain a window `fruits[left .. right]` that is always allowed to contain at most two distinct
labels, plus a dictionary `count` giving the multiplicity of each label inside it.

Sweep `right` from `0` to `n - 1`. At each step:

1. Add `fruits[right]` to the window (`count[fruits[right]] += 1`).
2. If the window now holds three distinct labels, walk `left` forward — decrementing counts and
   deleting labels whose count hits zero — until only two remain.
3. Record `right - left + 1` as a candidate answer.

## Why This Works

After step 2, `left` is the *smallest* index such that `fruits[left .. right]` has at most two
distinct labels. So `right - left + 1` is the length of the **longest valid window whose right
endpoint is `right`**.

Why "smallest left gives longest window" is legitimate here: validity is downward closed. If
`fruits[left .. right]` is valid then so is every `fruits[l .. right]` with `l >= left`, and if
`fruits[left - 1 .. right]` is invalid then so is every `fruits[l .. right]` with `l < left`.
So the valid left endpoints for a fixed `right` form a contiguous suffix `[left, right]` of the
index range, and the longest window is the one starting at its first element.

Every valid window in the whole array has *some* right endpoint, and at that iteration we
computed the longest valid window ending there, which is at least as long as it. So the maximum
we report is at least the true answer; and every value we report is the length of an actually
valid window, so it is at most the true answer. Therefore it is exact.

## Invariant

At the moment `best` is updated for a given `right`:

1. **`count` is exact:** its keys are precisely the distinct labels occurring in
   `fruits[left .. right]`, each mapped to how many times it occurs there, and no key has
   value `0`.
2. **`len(count) <= 2`:** the window is a legal harvest.
3. **`left` is minimal for this `right`:** either `left == 0`, or `fruits[left - 1 .. right]`
   contains three distinct labels.
4. **Monotone pointers:** `left` never decreases across iterations, and `right` increases by
   exactly one per iteration.

Invariant 1 is maintained by the `+= 1` on entry and the `-= 1`-plus-delete on exit; invariant 2
by the `while` loop; invariant 3 because the `while` loop stops the instant the window becomes
legal, so it never advances `left` one step further than necessary.

---

# 8. Step-by-Step Optimal Algorithm

1. If the array is empty return `0`. (Not required by the constraints — `n >= 1` — but the code
   below handles it naturally, so no special case is written.)
2. Create `count`, a dictionary from fruit label to its multiplicity inside the window. A
   `defaultdict(int)` avoids a `get(...)` dance.
3. Set `left = 0` and `best = 0`.
4. For each `right` from `0` to `n - 1`, with `fruit = fruits[right]`:
   1. **Extend:** `count[fruit] += 1`.
   2. **Repair:** while `len(count) > 2`:
      - let `leaving = fruits[left]`;
      - `count[leaving] -= 1`;
      - if `count[leaving] == 0`, **delete the key** `leaving` from `count`;
      - `left += 1`.
   3. **Record:** `best = max(best, right - left + 1)`.
5. Return `best`.

Three ordering rules to say out loud while writing it: extend before repairing (the window must
actually contain the new tree before you ask whether it is legal), repair before recording (never
record the length of an illegal window), and read `fruits[left]` before incrementing `left`.

---

# 9. Optimal Python Solution

```python
from collections import defaultdict
from typing import List


class Solution:
    def totalFruit(self, fruits: List[int]) -> int:
        count = defaultdict(int)   # fruit type -> how many of that type sit in the window
        left = 0
        best = 0

        for right, fruit in enumerate(fruits):
            count[fruit] += 1

            # A third type just entered: shrink from the left until only two remain.
            while len(count) > 2:
                leaving = fruits[left]
                count[leaving] -= 1
                if count[leaving] == 0:
                    del count[leaving]   # must delete, or len(count) still counts it
                left += 1

            best = max(best, right - left + 1)

        return best
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n) expected.**

Derive it by counting pointer movement rather than by staring at the nesting. The `for` loop
body executes exactly `n` times, so `right` contributes `n` units of work. The inner `while` is
*not* O(n) per iteration — the right way to bound it is amortized: every execution of the loop
body advances `left` by exactly one, `left` starts at `0`, never decreases, and can never exceed
`n`. Therefore the `while` body runs **at most `n` times in total across the entire algorithm**,
no matter how it is distributed across iterations. (One iteration may shrink 500 times; then 500
later iterations cannot shrink at all.)

Each unit of pointer movement does a constant number of dictionary operations — one increment,
or one decrement plus possibly one delete — and `len()` on a dict is O(1). So the total is
`O(n) + O(n) = O(n)` expected. "Expected" because dictionary operations are expected O(1); with
`0 <= fruits[i] < n` you could swap the dict for a `[0] * n` list plus an explicit `distinct`
counter and make it worst-case O(n) at the price of O(n) space.

## Space Complexity

**O(1)** auxiliary. The dictionary momentarily holds at most **three** keys — the two allowed
labels plus the intruder that triggered the shrink — and is back to at most two by the time
`best` is updated. Nothing else scales with `n`; there is no recursion, so no stack.

Worth stating carefully in an interview: this is O(1) *because the basket count 2 is a constant*.
The generalised "at most K distinct" version is O(K) space, and the generalised
"all distinct labels" version would be O(n).

---

# 11. Why Is This Optimal?

**Time: yes, up to constant factors, with a real lower-bound argument.** Any correct algorithm
must read every element. Suppose an algorithm never inspects index `k` on the input
`fruits = [0] * n`, for which the answer is `n`. An adversary can set `fruits[k] = 1` — the
answer is still `n` — or, on the input `[0,1] * (n//2)` (answer `n`), set `fruits[k] = 2`, which
drops the answer below `n`. Since the algorithm cannot distinguish these, it must be wrong on
one of them. So `Ω(n)` reads are necessary, and this algorithm is `O(n)`.

**Space: yes, trivially.** The algorithm uses a constant number of machine words, and no
algorithm uses less than that. There is nothing to improve.

This is one of the rare problems where you can claim both bounds honestly. The only remaining
freedom is constant factors — swapping the hash map for a fixed-size array of counts (legal
here because labels are bounded by `n`) removes hashing overhead and makes the time bound
worst-case rather than expected, at the cost of O(n) space. That is a real engineering trade,
not an asymptotic improvement.

---

# 12. Correctness Reasoning

**The dictionary always describes the window.** Induction over the loop. Initially `left = 0`,
`right = -1`, the window is empty and `count` is empty. Each iteration adds exactly `fruits[right]`
(one increment) and removes exactly the elements the `while` loop steps over (one decrement
each, with the key deleted at zero). Since increments and decrements are in one-to-one
correspondence with elements entering and leaving `fruits[left..right]`, `count[x]` always equals
the number of occurrences of `x` in the window, and a key exists iff that number is positive.
Hence `len(count)` is the exact number of distinct labels in the window.

**Every recorded window is legal.** `best` is only updated after the `while` loop has exited,
and the loop's exit condition is `len(count) <= 2`. So the length being recorded always belongs
to a window with at most two distinct labels — the algorithm can never over-report.

**No legal window is missed.** Let the optimal harvest be `fruits[a .. b]`, of length `b - a + 1`.
Consider the iteration `right = b`. At that point `left` is minimal with `fruits[left .. b]`
legal (invariant 3). Since `fruits[a .. b]` is legal, minimality gives `left <= a`, so
`b - left + 1 >= b - a + 1`, and that value is offered to `max`. Combined with the previous
paragraph (`best` never exceeds a legal length), `best` equals the optimum exactly.

**The shrink loop terminates.** Each pass removes one element from the window. A window of size
1 has exactly one distinct label, so `len(count) > 2` must become false before the window
empties; in fact the loop always stops with at least two elements' worth of labels present.
`left` therefore never passes `right`, and never runs off the array.

**The whole algorithm terminates.** The `for` loop is bounded by `n`, and the amortized argument
in section 10 bounds the total inner work by `n`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, one tree | `[0]` → `1` | Loop that needs two elements; `best` initialised to something that never updates | `right = 0` gives `count = {0: 1}`, `len == 1`, `best = 1` |
| Whole row is one type | `[2,2,2,2,2]` → `5` | Assuming both baskets must be used, or forcing a shrink whenever a type repeats | `len(count)` stays `1`, the `while` never runs, window grows to `n` |
| Exactly two types overall | `[1,0,1,1,0,0,1]` → `7` | Shrinking on any change of type instead of on a third type | `len(count)` reaches `2` and stops there |
| Three types cycling | `[1,2,3,1,2,3,1,2,3]` → `2` | Returning `3` by allowing a third type in for one step | The third label triggers the shrink in the same iteration, before `best` is updated |
| Stale zero counts | `[5,6,6,6,7,7]` → `5` | Decrementing without `del`, so `len(count)` counts departed labels; `left` then runs past `right` and `fruits[left]` raises `IndexError` | The `if count[leaving] == 0: del count[leaving]` line |
| Type label `0` | `[0,0,0]` → `3` | Truthiness tests such as `if fruits[i]:` treating `0` as "no fruit" | Only membership and counts are used; no value is ever tested for truthiness |
| Answer touches the last tree | `[4,5,6,1,1,1,2,1,2,1]` → `7` | Restarting the window at the offending tree, or advancing `left` before reading `fruits[left]` — both return `4` here | `best` is recomputed at every `right`, including the last, from a window whose left edge only moved as far as forced |
| Answer starts at index 0 | `[1,1,2,3]` → `3` | Off-by-one in `right - left + 1`, or recording before the shrink (returns `4`) | The window `[0,2]` gives `2 - 0 + 1 = 3`, and it is recorded only after the repair loop exits |
| Maximum scale | `10^5` trees of three cycling types | O(n²) brute force times out | Two monotone pointers, `≤ 2n` dictionary operations total |

---

# 14. Dry Run the Optimal Solution

`fruits = [1, 2, 3, 2, 2]` (official example 3, expected answer `4`)

| right | fruit | `count` after extend | `len` | shrink steps | left after | window | length | best |
| ----: | ----: | -------------------- | ----: | ------------ | ---------: | ------ | -----: | ---: |
| 0 | 1 | `{1:1}` | 1 | none | 0 | `[1]` | 1 | 1 |
| 1 | 2 | `{1:1, 2:1}` | 2 | none | 0 | `[1,2]` | 2 | 2 |
| 2 | 3 | `{1:1, 2:1, 3:1}` | 3 | drop `fruits[0]=1`, count → 0, **delete key 1** | 1 | `[2,3]` | 2 | 2 |
| 3 | 2 | `{2:2, 3:1}` | 2 | none | 1 | `[2,3,2]` | 3 | 3 |
| 4 | 2 | `{2:3, 3:1}` | 2 | none | 1 | `[2,3,2,2]` | 4 | **4** |

Answer `4`. Note row 2: exactly one shrink step was enough because the departing `1` was the
only `1` in the window, so its key vanished immediately.

A second trace that exercises multi-step shrinking — `fruits = [3, 3, 3, 1, 2]`:

| right | fruit | `count` after extend | shrink steps | left after | length | best |
| ----: | ----: | -------------------- | ------------ | ---------: | -----: | ---: |
| 0 | 3 | `{3:1}` | none | 0 | 1 | 1 |
| 1 | 3 | `{3:2}` | none | 0 | 2 | 2 |
| 2 | 3 | `{3:3}` | none | 0 | 3 | 3 |
| 3 | 1 | `{3:3, 1:1}` | none | 0 | 4 | **4** |
| 4 | 2 | `{3:3, 1:1, 2:1}` | drop `3` (→2, key stays), drop `3` (→1, key stays), drop `3` (→0, **key deleted**) | 3 | 2 | 4 |

Row 4 shows why the repair step is a **loop** rather than a single step: three separate removals
were needed before the label `3` actually left the window, because the first two only decremented
its count. It also shows why the key must be deleted *at zero rather than on the first
decrement* — an eager delete would have retired `3` after one removal, stopped shrinking with
`left = 1`, and reported a window that still held three labels. (`fruits = [0,0,1,2,1]` is the
smallest input where that eager-delete bug actually changes the answer: it returns `4` instead
of `3`.)

---

# 15. How I Would Explain This While Coding

> "First I'm going to drop the fruit story. Because I have to pick from every tree as I walk
> right, the trees I harvest are a contiguous block, and since it's one fruit per tree, the
> number of fruits is the block's length. Two baskets, one type each, means the block has at
> most two distinct labels. So: longest subarray with at most two distinct values.
>
> The brute force is one walk per starting tree — O(n²), and its worst case is an array that's
> all one type, where every walk goes to the end. What it wastes is obvious once you look at it:
> when I move the start one step right, the walk can only end at the same place or later, but I
> restart it from zero anyway.
>
> So I'll keep two pointers that only move forward. `right` steps once per loop; `left` only
> moves when I'm forced to. To know whether I'm forced to, I need the number of distinct labels
> between them. A set doesn't work here — when I drop a tree off the left I need to know whether
> that label still occurs elsewhere in the window, and a set has forgotten. So I keep a
> dictionary from label to count, and a label is 'in the window' exactly while its count is
> positive. That's why I delete the key when the count hits zero; if I leave a zero behind,
> `len(count)` lies to me.
>
> Then the loop is three lines of logic: add the new tree, while there are three labels shrink
> from the left, then record the length. `right` moves n times and `left` moves at most n times,
> so the whole thing is linear, and the dictionary never holds more than three keys, so it's
> constant extra space."

---

# 16. How I Should Code It in an Interview

1. Say the restatement — "longest subarray with at most two distinct values" — **before** you
   write anything. If the interviewer disagrees, you have lost thirty seconds instead of ten
   minutes.
2. Declare `count = defaultdict(int)` and immediately say what its key and value mean: label →
   multiplicity **inside the window**. Naming the semantics out loud is what stops you writing
   `count[fruit] = right` by accident.
3. Initialise `left = 0` and `best = 0`.
4. Write `for right, fruit in enumerate(fruits):` — `enumerate` gives you the index for the
   length arithmetic and the value for the counter without indexing twice.
5. Extend, repair, record. In that order.

The order-of-operations traps that actually bite on this problem:

- **`while`, not `if` — but for the honest reason.** Removing one tree from the left may not
  remove a *label*, because that label can still occur further right; the dry run above needs
  three removals in one iteration. With an `if`, the window is left holding three labels and is
  therefore illegal. Be precise about the consequence, because this is a place candidates
  overclaim: for *this* objective the `if` version still returns the right number, since the
  window can then never shrink and its final size equals the largest legal size (section 21
  explains why). What it loses is the invariant — the window it holds is not a legal harvest, so
  it cannot report *which* trees to pick, and the counting variant in section 20
  (`total += right - left + 1`) becomes wrong. Write the `while`; you want the window to mean
  what it says.
- **Delete the key when its count hits zero — at zero, not on the first decrement.** Otherwise
  `len(count)` counts labels that left
  the window, the `while` condition stays true forever, `left` walks past `right`, and you get
  an `IndexError` on `fruits[left]` — which, ironically, is the *lucky* failure mode; on a
  variant that guards the index, you would just get silently wrong answers.
- **Shrink before you record.** If you compute `best = max(best, right - left + 1)` before the
  `while` loop, you are measuring a window that currently holds three types.
- **Read `fruits[left]` before `left += 1`.** Incrementing first decrements the count of the
  wrong tree, and the dictionary stops describing the window — a corruption that shows up
  several iterations later and is miserable to debug.
- **Do not reset `count` or `best` inside the loop.** The whole point is that state persists
  across iterations.

If you are asked to also return the range, keep `best_left` and update it in the same place you
update `best`; do not try to reconstruct it afterwards from `best` alone.

---

# 17. Test Cases I Should Run Before Saying "Done"

Each of these was checked against a deliberately broken variant, so the "catches" line is the
number that variant actually returns — not a guess.

```text
fruits = [1, 2, 3, 2, 2]
Expected: 4
The official example, and the smallest case where the answer is neither a prefix nor the whole
array. Catches "restart the window at the offending tree" (left = right), which returns 3; and
catches incrementing left before reading fruits[left], which also returns 3.
```

```text
fruits = [1, 2, 3]
Expected: 2
The minimal three-type case. Catches recording the length BEFORE the shrink loop, which measures
the illegal three-label window and returns 3.
```

```text
fruits = [0, 0, 1, 2, 1]
Expected: 3
Type 0 appears twice, so one removal must not retire it. Catches deleting the key on the first
decrement instead of at zero: that version stops shrinking early and returns 4. Also the
smallest input here whose shrink loop must run twice in a single iteration.
```

```text
fruits = [5, 6, 6, 6, 7, 7]
Expected: 5
The mirror bug: label 5 leaves the window entirely and must stop counting toward the limit.
Catches decrementing without ever deleting the zero-count key — len(count) stays > 2 forever,
left walks past the end, and fruits[left] raises IndexError.
```

```text
fruits = [0, 1, 2, 0]
Expected: 2
Catches incrementing left before reading fruits[left]: that decrements the count of the wrong
tree, corrupts the dictionary, and returns 3.
```

```text
fruits = [0]
Expected: 1
Minimum input, and the label is 0. Catches loops written for n >= 2 and any truthiness test on
the fruit value.
```

---

# 18. Common Interview Mistakes

- **Misreading "two baskets" as "two fruits"** and answering `min(n, 2)`. Read the quantity rule
  again: baskets are unlimited in size, limited in variety.
- **Using a `set` for the window's labels.** It cannot answer "is this label still present after
  I remove one copy?", so people patch it by rescanning the window, which reinstates O(n²) while
  looking like a sliding window.
- **Forgetting `del count[label]` when the count reaches zero.** The single most common bug here;
  `len(count)` becomes permanently wrong, the shrink loop never exits for the right reason, and
  `fruits[left]` eventually raises `IndexError`.
- **Deleting the key on the first decrement instead of at zero** — the opposite mistake, and a
  quieter one. It retires a label that is still in the window, so the shrink stops too early and
  the answer is too large: `[0,0,1,2,1]` returns `4` instead of `3`.
- **Updating `best` before repairing the window**, so an illegal three-type window gets measured:
  `[1,2,3]` returns `3` instead of `2`.
- **Moving `left` all the way to `right`** when a third type appears ("restart the window here").
  After `[1,2,3]` the correct new window is `[2,3]`, not `[3]`. This one under-reports, so it can
  survive casual testing — but the official example already exposes it: `[1,2,3,2,2]` returns `3`
  instead of `4`.
- **Incrementing `left` before reading `fruits[left]`**, which decrements the count of the wrong
  tree: `[0,1,2,0]` returns `3` instead of `2`.
- **Overclaiming that `if` instead of `while` is simply wrong.** It is a weaker invariant, not a
  wrong answer, for *this* objective — see section 21. Saying "that's a bug" when the interviewer
  knows it is the standard non-shrinking-window trick is worse than saying "that works for the
  maximum but the window it holds isn't legal, so I'd lose the range and the counting variant".
- **Rebuilding `count` from `fruits[left:right+1]` inside the loop** to "make sure it's right".
  Each rebuild is O(n); the whole point is incremental maintenance.
- **Claiming O(n) while calling `len(set(...))` or slicing inside the loop.** If you say linear,
  every operation in the loop body must be O(1).
- **Jumping straight to "sliding window"** without stating the translation to "at most two
  distinct values". The pattern is not the hard part of this problem; the reading is.

---

# 19. Pattern Recognition

## Main Pattern

**Variable-size sliding window with a frequency map** — the "longest subarray satisfying a
downward-closed predicate" template, here instantiated with the predicate *at most K = 2 distinct
values*.

The template, worth memorising as a shape rather than as code:

```text
for right in range(n):
    add element at right to the window state
    while the window is illegal:
        remove element at left from the window state
        left += 1
    best = max(best, right - left + 1)
```

Swap the two lines "add/remove" and the predicate, and this same skeleton solves a large family
of problems.

## What clues should make me think of it?

- The answer is a **contiguous** run, and the statement forces contiguity with a physical rule
  ("you must pick from every tree", "you cannot skip a character").
- The validity test is **downward closed**: any sub-range of a valid range is valid. Equivalently,
  growing a range can only ever break it, never fix it. Check this explicitly — it is what makes
  a monotone left pointer correct, and it is false for predicates like "sum is exactly K" with
  negative numbers, where sliding windows are *not* valid.
- The objective is **maximise length** (or maximise a monotone function of the window).
- The window state is cheap to update incrementally on both ends — a counter, a sum, a max via
  monotonic deque.
- Small, constant bound in the statement ("two baskets", "at most k zeros", "no repeats") that
  reads like a cap on the window's *contents*, not its size.

## When should I NOT use this pattern?

- When the predicate is **not monotone** in the window. The classic trap: "longest subarray with
  sum ≤ K" is a valid sliding window only if all values are non-negative; with negatives,
  shrinking can *increase* the sum, `left` would need to move backwards, and you need prefix sums
  plus a monotonic deque instead (problem 130 in this list, *Shortest Subarray with Sum at Least
  K*, is exactly that trap).
- When the answer is a **subsequence** rather than a subarray. If skipping trees were allowed
  here, the answer would be "sum of the counts of the two most frequent labels" — a `Counter`
  and a `most_common(2)`, no window at all.
- When you need the window's **k-th largest / median**, which a plain counter cannot maintain in
  O(1) (see problem 136, *Sliding Window Median*, which needs two heaps or an ordered structure).
- When the window size is **fixed**. Then you do not need a `while` loop at all — just add the
  entering element and remove the leaving one every step (problem 43, *Maximum Average Subarray
  I*, and problem 156, *Find All Anagrams in a String*).

## Related pattern

The direct generalisation is **"longest substring with at most K distinct characters"**: replace
the literal `2` with a parameter `K`, and space becomes O(K). Problem 3 in this list is the same
template with predicate "every label appears at most once"; problem 168 uses "at most twice";
problem 80, *Length of Longest Subarray With at Most K Frequency*, caps a frequency instead of a
distinct count; problem 138, *Max Consecutive Ones III*, caps the number of zeros. The
**counting** cousin — "how many subarrays have at most K distinct?" — uses the same window but
accumulates `right - left + 1` instead of taking a max, and the "exactly K" version is then
`atMost(K) - atMost(K-1)` (problem 129, *Count Number of Nice Subarrays*, is built on that trick).

---

# 20. Interview Follow-Ups

**"Now you have K baskets instead of 2."**
Replace the literal `2` with `k` in the `while` condition and you are done. Time stays O(n);
space becomes O(k) since the dictionary can hold up to `k + 1` keys. Mention that `k = 1` gives
"longest run of a single value" and `k >= number of distinct labels` gives `n` — both fall out
without special cases.

**"Return which trees you picked, not just how many."**
Track `best_left` alongside `best`: when `right - left + 1 > best`, set `best = right - left + 1`
and `best_left = left`. The range is `[best_left, best_left + best - 1]`. Use a strict `>` so you
report the first optimal window; use `>=` if the interviewer wants the last.

**"What if you may skip trees you don't want?"**
Contiguity dies and the problem collapses. The answer becomes the sum of the two largest values
in `Counter(fruits).values()` — O(n) time, O(number of distinct labels) space. Worth naming
because it shows you understand *which* rule was doing the work.

**"What if you must use both baskets — exactly two distinct types?"**
Keep the same window, but only record `best` when `len(count) == 2`. That is correct because the
minimal-left window at each `right` has the maximum distinct count among windows ending there:
if it holds fewer than two labels, no window ending at `right` holds exactly two. Return `0` (or
`-1`) if it never fires, e.g. on `[7,7,7]`.

**"Count the harvests instead of maximising: how many contiguous blocks contain at most two
types?"**
Same window; accumulate `total += right - left + 1` each iteration, since every window ending at
`right` and starting at or after `left` is valid. For "exactly two", compute
`atMost(2) - atMost(1)`.

**"The row is a stream — trees arrive one at a time and you cannot look back."**
The algorithm already works as-is for the *current* window, since it only ever reads
`fruits[left]`. To be truly O(1)-memory over an unbounded stream you cannot index backwards, so
switch to the last-seen-index formulation in section 21, which needs only the two labels and
their most recent positions.

**"Fruit labels are arbitrary 64-bit integers, not bounded by `n`."**
Nothing changes — the dictionary never assumed a bounded range. Only the "use a `[0] * n`
counting array" micro-optimisation is lost.

---

# 21. Alternative Optimal Approach

**Track the last-seen index of each of the (at most two) live types.**

Instead of counting multiplicities, remember for each live label the most recent index at which
it appeared. When a third label enters, the label to evict is the one whose most recent sighting
is furthest to the left, and the new window starts one position after that sighting.

```python
from typing import List


class LastSeenSolution:
    def totalFruit(self, fruits: List[int]) -> int:
        last_seen = {}   # fruit type -> the most recent index at which it appeared
        left = 0
        best = 0

        for right, fruit in enumerate(fruits):
            last_seen[fruit] = right

            if len(last_seen) > 2:
                # Drop the type whose latest sighting is furthest left; the window
                # restarts one step past that sighting.
                oldest_type = min(last_seen, key=last_seen.get)
                left = last_seen[oldest_type] + 1
                del last_seen[oldest_type]

            best = max(best, right - left + 1)

        return best
```

- **Time:** O(n). The `min` runs over a dictionary of at most three entries, so it is O(1); the
  loop body is O(1) and there is no inner loop at all.
- **Space:** O(1) — at most three entries.

Why it works: the tree immediately before the evicted label's last sighting cannot be in any
window that also contains the new label, so jumping `left` directly there is exactly the same
position the shrink loop would have walked to, reached in one step instead of many.

**Which to write in an interview:** the counter version from section 9. It generalises to any
`K` by changing one number, whereas this one relies on the "at most two" cap to make the `min`
constant-time (with `K` baskets the eviction needs a heap or a linear scan over `K` entries).
The last-seen version is worth knowing because it removes the inner loop entirely, which makes
it the natural choice in the streaming follow-up, and because "evict the label whose most recent
occurrence is oldest" is a genuinely different way to think about window maintenance.

**A third variant worth understanding rather than writing — the non-shrinking window.** Replace
the `while` with a single `if` that shrinks by exactly one step, and return `n - left` at the end
(or keep the `max`, which gives the same number). This really is correct, and the reason is worth
knowing: each iteration grows the window by one on the right and shrinks it by at most one on the
left, so **the window size never decreases**. It therefore ends at the largest size it ever
reached, and it can only ever reach a size that was legal at the moment it was reached. Both the
final `n - left` and the running `max` equal the true answer.

What it gives up is the invariant, and that has teeth:

- The window it holds at the end is generally **not** a legal harvest. On `[3,3,3,1,2]` it
  finishes with `left = 1`, i.e. the window `[3,3,1,2]` — four trees, three types. The *length* 4
  is right; the *window* is nonsense. So you cannot answer the "which trees did I pick?"
  follow-up from it.
- The counting follow-up in section 20 (`total += right - left + 1` for the number of valid
  subarrays) becomes **wrong**, because it sums lengths of windows that are not valid.
- It only works because the objective is a maximum over lengths. Change the objective — a
  weighted sum over the window, a minimum-length target — and it collapses.

So: know why it works, and write the `while` version anyway. An interviewer who spots the `if`
will ask you to justify it, and "the window never shrinks so the max is the final size" is a good
answer — but you will have spent your credibility on a micro-optimisation instead of on a window
that means what it says.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Variable-size sliding window + frequency map ("at most K distinct", K = 2)
**Brute Force:** For every starting tree, walk right until a third type appears
**Brute Time:** O(n²) — worst case `[1]*n`, where every start walks to the end
**Bottleneck:** Each start restarts the right pointer and rebuilds the type set from scratch,
even though the stopping point never moves backwards
**Key Insight:** "Two baskets, one type each, pick from every tree" = longest contiguous subarray
with at most two distinct values; validity is downward closed, so the minimal left endpoint is
non-decreasing in the right endpoint
**Optimal Algorithm:** Extend `right`, `while len(count) > 2` advance `left` (decrement, delete
key at zero), then record `right - left + 1`
**Optimal Time:** O(n) expected — `right` moves `n` times, `left` moves at most `n` times, each
move O(1)
**Optimal Space:** O(1) — the dictionary holds at most three keys
**Invariant:** `count` holds exactly the labels of `fruits[left..right]` with positive
multiplicities, `len(count) <= 2` when `best` is updated, and `left` is minimal for that `right`
**Main Edge Case:** `[0,0,1,2,1]` → `3` — a label that occurs twice must not be retired by a
single removal (eager delete returns `4`); and `[5,6,6,6,7,7]` → `5`, where never deleting at all
sends `left` off the end
**Main Coding Trap:** `del count[label]` exactly when its count reaches zero — not earlier, not
never — and shrink *before* recording the length

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`/`.java`/
`.cpp` files, no notebooks. Searches by title ("Fruit Into Baskets"), by LeetCode slug
(`fruit-into-baskets`), by problem number (904) and by normalised filename returned nothing.

If an implementation shows up later, check it against four things: (a) does it delete a label's
key exactly when its count reaches zero — not eagerly on the first decrement (`[0,0,1,2,1]` would
return `4`) and not never (`[5,6,6,6,7,7]` would raise `IndexError`); (b) is `best` updated
*after* the shrink, not before (`[1,2,3]` would return `3`); (c) if the shrink is an `if` rather
than a `while`, is it deliberately the non-shrinking-window trick — correct for the maximum but
unusable for reporting the range or counting subarrays — or an accident; and (d) does the loop
body avoid hidden O(n) calls such as `len(set(fruits[left:right+1]))`, which would quietly turn
the claimed O(n) back into O(n²).
