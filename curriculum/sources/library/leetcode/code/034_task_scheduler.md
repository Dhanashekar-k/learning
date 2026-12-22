# Task Scheduler

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/task-scheduler
**Topics:** Array, Hash Table, Greedy, Sorting, Heap (Priority Queue), Counting
**Main Pattern:** Counting + greedy — a closed-form bound from the bottleneck label's frequency
**CSV Position:** 34
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given a list of CPU tasks, each labelled with an uppercase letter, and a cooldown
number `n`. Each CPU interval does exactly one thing: run one task, or sit idle. We may run
the tasks in **any order**, but two runs of the **same label** must be separated by at least
`n` intervals. Return the smallest possible total number of intervals.

Wording that changes the algorithm:

- **"a gap of at least `n` intervals between two tasks with the same label"** means: if label
  `A` runs at interval `t`, the earliest it may run again is `t + n + 1`. Check it against
  Example 1: `A B idle A B idle A B` for `n = 2` puts `A` at intervals 1, 4, 7 — a distance of
  3 = `n + 1`, with exactly `n = 2` intervals in between. Getting this off by one is the most
  common way to produce an answer that is consistently `f − 1` too small or too large.
- **"Tasks can be completed in any order"** is the biggest simplification in the problem. It
  means the input array's *order* is irrelevant and the *labels themselves* are irrelevant —
  only the multiset of frequencies matters. `["A","A","B"]` and `["X","B","X"]` have the same
  answer.
- **We return a count, not a schedule.** That is a hint that we may not have to construct
  anything at all.
- Idle intervals count towards the total; there is nothing else useful to do with them.

Constraints:

- `1 <= tasks.length <= 10^4`
- `tasks[i]` is an uppercase English letter — so **at most 26 distinct labels**
- `0 <= n <= 100`, and `n = 0` means no cooldown at all

What makes it hard is that it looks like a scheduling/simulation problem and is really a
counting problem. The instinct is to build the schedule; the insight is that the answer is
determined by one number — the frequency of the most common label — plus a tie-break term,
and that everything else either fits into the gaps or does not.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and immediately pin down the off-by-one: "at least `n` between" means the same
   label repeats no sooner than `n + 1` intervals later. Verify it against a given example out
   loud.
2. Say the reduction: since order is free, the answer depends only on the frequency histogram.
3. Give a tiny worked example that shows why the *most frequent* label is the bottleneck.
4. Name the simulation as the baseline, then say you suspect a closed form.

Something you could actually say:

> "So I can run the tasks in any order, and the only rule is that the same label can't repeat
> within `n` intervals — checking against their example, `AAABBB` with `n = 2` gives
> `A B _ A B _ A B`, so `A` lands on 1, 4, 7, meaning consecutive copies are `n + 1` apart.
>
> The first thing I notice is that the input order doesn't matter at all, and neither do the
> actual letters — only how many times each one appears. So step one is a `Counter`, which
> shrinks a 10⁴-element array down to at most 26 numbers.
>
> The second thing is that the most frequent label drives everything. If `A` appears `f`
> times, its first and last copies are at least `(f − 1)(n + 1)` apart no matter what else I
> do, so the schedule can't be shorter than that. Everything else is filler I try to stuff
> into the gaps.
>
> I'll write the tick-by-tick simulation first, because it's obviously correct and I can test
> against it — always run whichever available label has the most work left. Then I'd like to
> replace it with arithmetic, because the simulation counts idle intervals one at a time and
> the answer can be around 10⁶ while the input is only 10⁴."

---

# 3. Clarifying Questions

- Does "at least `n` intervals between" mean `n` slots strictly in between (distance `n + 1`),
  or distance `n`? Confirm against a provided example before writing anything.
- `n = 0` is allowed — that means no cooldown at all and the answer is just the number of
  tasks, correct?
- Do you want the number of intervals, or an actual valid schedule? (These are genuinely
  different problems — the second cannot be answered by arithmetic alone.)
- Can the CPU do anything useful during an idle interval, or does idling always cost a full
  interval?
- Does every task take exactly one interval? (Yes here; variable durations would make this a
  much harder problem.)
- Do I have to preserve the given order of tasks? (No — and if the answer were yes, this
  becomes a completely different, much easier problem; see the follow-ups.)

**Which constraints actually decide the algorithm:** `tasks[i]` being an uppercase letter caps
the distinct labels at 26, which makes counting, sorting the counts, or a heap over the counts
all effectively O(1) work — the histogram is the real input, and it is tiny. `n <= 100` with
`tasks.length <= 10^4` bounds the answer at `(10^4 − 1) × 101 + 1 = 1,009,900`, so a
tick-by-tick simulation is *feasible* (about 10⁶ steps) but does roughly 100× more work than
the input size warrants. Those two facts together — a 26-number input and an answer up to 10⁶
— are what tell you to look for a formula rather than a simulation.

---

# 4. What Should I Notice?

### "Tasks can be completed in any order"

The input is a permutation-invariant multiset. Any solution that reads `tasks[i]` for anything
other than incrementing a counter is doing unnecessary work. The very first line should be
`Counter(tasks)`, and from that point the array is gone: an instance of this problem is fully
described by "at most 26 counts, plus `n`".

### "A gap of at least `n` intervals between two tasks with the same label"

This is a *per-label* constraint, and labels do not constrain each other. So the label that
suffers most from it is the one with the most copies. If a label appears `f` times, its copies
sit at positions `p₁ < p₂ < ... < p_f` with each step at least `n + 1`, so the schedule spans
at least `(f − 1)(n + 1) + 1` intervals **whatever else you do**. That is a lower bound falling
straight out of the problem statement, which is a strong hint that the answer *is* a bound —
that the interesting work is proving it is achievable rather than searching for a schedule.

### "Return the **minimum** number of CPU intervals"

We are asked for a number. Combine that with "any order" and you should be actively looking for
a closed form. If the question had asked for a schedule, no formula could answer it.

### Only 26 possible labels

The histogram has at most 26 entries regardless of `n` or the input length, so `max()` over it,
sorting it, and heapifying it are all constant-time in terms of the input size. This is why the
optimal solution's complexity is O(len(tasks)) — the counting pass dominates, and everything
after it is O(26).

### `n <= 100` and `len(tasks) <= 10^4`

The answer can be around 10⁶ while the input is 10⁴. Any algorithm whose running time is
proportional to the *answer* rather than to the *input* is doing up to 100× avoidable work —
and it also means you cannot afford to materialise the schedule if you only need its length.

### The frequencies of the *other* labels barely matter individually

Only two things about the histogram end up mattering: the maximum frequency `f`, and how many
labels are tied at it. Everything else collapses into the single number `len(tasks)`. Noticing
that the answer cannot depend on the fine structure of the histogram is a big step towards the
formula.

---

# 5. Brute-Force Approach

## Intuition

The truly naive idea — try every ordering of the tasks and take the shortest legal one — is a
non-starter: `10^4!` permutations, and even 10 tasks is 3.6 million. So the honest baseline is
the natural *correct* algorithm most people write first: **simulate the CPU one interval at a
time**.

At each interval, look at the labels that still have work left and are not cooling down, and
run the one with the **most remaining copies**. That greedy choice is the right one because the
label with the most work left is the one most likely to become the bottleneck later; delaying
it can only push the finish time out. If nothing is available, idle.

To do that efficiently we need "the available label with the largest remaining count" quickly,
which is a max-heap, plus a queue holding the labels that are cooling down along with the
interval at which each becomes usable again.

## Algorithm

1. Count the labels. Push the negated counts into a min-heap (Python has no max-heap, so
   negating gives us largest-first pops).
2. Keep a FIFO `cooling` queue of `(ready_interval, negated_remaining)` pairs. Because exactly
   one label enters cooling per interval, ready times are strictly increasing, so a plain deque
   stays sorted and we only ever need to inspect its front.
3. Loop while any label is available or cooling:
   1. Advance the clock by one interval.
   2. If the front of `cooling` becomes ready at exactly this interval, move it back to the
      heap.
   3. If the heap is non-empty, pop the label with the most work, decrement it, and if it still
      has copies left, push it into `cooling` with ready time `interval + n + 1`.
      If the heap is empty, this interval is an idle — we simply do nothing, having already
      advanced the clock.
4. The clock value when everything is done is the answer.

## Python Code

```python
import heapq
from collections import Counter, deque
from typing import List


class Solution:
    def leastInterval(self, tasks: List[str], n: int) -> int:
        # Python's heapq is a min-heap, so store negated counts to pop the label
        # with the most work left.
        available = [-count for count in Counter(tasks).values()]
        heapq.heapify(available)
        cooling = deque()          # (interval at which it is usable again, -remaining)
        interval = 0

        while available or cooling:
            interval += 1

            if cooling and cooling[0][0] == interval:
                heapq.heappush(available, cooling.popleft()[1])

            if available:
                remaining = heapq.heappop(available) + 1   # one fewer copy left
                if remaining < 0:
                    cooling.append((interval + n + 1, remaining))

        return interval
```

## Time Complexity

Let `L = len(tasks)`, `k <= 26` the number of distinct labels, and `T` the answer. Building the
counter is O(L). The main loop runs exactly `T` times — once per interval of the final schedule,
idle intervals included. Each iteration does at most one heap push and one heap pop over a heap
of size at most `k <= 26`, i.e. O(log 26) ≈ constant, plus O(1) deque work. So the total is
**O(L + T log k)**.

The problem is `T`, not `L`. `T` is the length of the schedule itself, and at the constraint
ceiling — 10⁴ copies of a single label with `n = 100` — that is
`(10^4 − 1) × 101 + 1 = 1,009,900` intervals. About 100 times the size of the input, and
essentially all of it spent emitting idle intervals one at a time.

## Space Complexity

**O(k) = O(1)** — the heap and the cooling deque each hold at most 26 entries, since a label is
in exactly one of the two at any moment. Bounded by the alphabet, not by the input.

## Why This Approach Is Too Slow / Not Ideal

Two concrete complaints.

**It counts to a million by ones.** For `tasks = ["A"] * 10^4, n = 100` the loop body executes
1,009,900 times, and 999,900 of those iterations do literally nothing except `interval += 1`.
We are enumerating the schedule when we were only asked for its length.

**It re-derives the same periodic pattern `f` times.** Look at the schedule the simulation
produces for `AAABBB, n = 2`: `A B _ A B _ A B`. It is a repeating block — `A B _`, `A B _`,
then a short tail `A B`. The simulation discovers that block from scratch on every repetition,
making the same decisions in the same order 10⁴ times over, and never notices it is in a loop.
The regularity of its own output is the clue that the whole thing can be replaced by
arithmetic.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The structure of one "frame" of the schedule. The simulation lays out `n + 1` slots, fills them
with the busiest labels, pads the leftover with idles, and then does exactly the same thing
again — with counts one lower — until it runs out. Every frame is decided by the same rule
applied to a histogram that has just been uniformly decremented, so the sequence of frames is
completely predictable from the first one.

## What information do I wish I had?

> "I wish I could compute the schedule's *length* directly from the histogram, without laying
> out a single interval."

## Reading the answer out of the simulation's own output

Take the simulation's output for `tasks = AAAABBC`, `n = 2` and chop it into blocks of
`n + 1 = 3`:

```
frame 1:  A  B  C
frame 2:  A  B  _
frame 3:  A  _  _
frame 4:  A
```

Three observations, and they are the whole solution:

1. **The most frequent label anchors every frame.** `A` occurs `f = 4` times, so there are `f`
   frames. Frames 1..`f−1` are exactly `n + 1` long (that is precisely `A`'s cooldown), and the
   last frame holds `A`'s final copy.
2. **The length of the skeleton is therefore `(f − 1)(n + 1) + 1`** — `f − 1` full frames plus
   the one interval that holds the last `A`.
3. **If several labels tie at frequency `f`, they all need a slot in that final frame.** With
   `AAABBB, n = 2` the output is `A B _ A B _ A B`: the last frame is `A B`, length 2, not 1.
   So the last frame's length is `m`, the number of labels tied at the maximum frequency, and
   the skeleton is `(f − 1)(n + 1) + m`.

That gives the candidate answer

```
skeleton = (max_frequency - 1) * (n + 1) + num_at_max
```

## The second term: when the skeleton is wrong

Now push filler in. `AAABBBCCCDDD` with `n = 2`: `f = 3`, `m = 4`, so the skeleton says
`2·3 + 4 = 10`. But there are 12 tasks, and 12 tasks cannot possibly fit in 10 intervals — one
task per interval. The actual schedule is `A B C D A B C D A B C D`, length 12, with no idles at
all.

What happened is that the extra labels filled every idle slot in the skeleton and then
*overflowed*, which stretches the frames beyond `n + 1` — which is harmless, because a longer
frame only pushes repeats *further* apart. Once the idles are gone, the only remaining
constraint is the trivial one: one task per interval, so at least `len(tasks)` intervals.

So the answer is the larger of the two bounds:

```
answer = max(len(tasks), (max_frequency - 1) * (n + 1) + num_at_max)
```

Both are lower bounds; section 12 proves that the larger of them is always achievable, which is
the part that actually needs an argument.

## What data structure or technique provides that?

A single `Counter` — one pass over `tasks` — followed by two O(26) scans of its values: one for
the maximum, one to count how many attain it. No heap, no queue, no schedule, no sort. The heap
in the brute force existed only to *choose* the next task; once we stop building a schedule, we
stop needing to choose.

## What complexity does that remove?

It removes the dependence on the answer entirely: **O(L + T log k) → O(L + k) = O(L)**, with
`T` up to 100× larger than `L` at the constraint ceiling. Space goes from O(k) to O(k), which
is O(1) either way — the win here is purely in time, and in the fact that the reasoning is now
a two-line proof obligation instead of a simulation you have to trust.

---

# 7. Optimal Approach

## Core Idea

Count the labels. Take `f`, the largest count, and `m`, how many labels achieve it. The answer
is

```
max( len(tasks) , (f - 1) * (n + 1) + m )
```

The second term is the length of the "skeleton" forced by the busiest labels; the first is the
length forced by having to run every task at all. Whichever is bigger is the answer.

## Why This Works

Both expressions are lower bounds on any valid schedule — one from counting intervals, one from
the enforced spacing of the busiest label (both proven in section 12). And a schedule of length
exactly `max(...)` can always be constructed, in two distinct regimes:

- When the skeleton is longer, there are genuinely not enough other tasks to fill the gaps, and
  the leftover gap slots stay idle.
- When `len(tasks)` is longer, there are so many distinct labels that every gap gets filled and
  the schedule is packed solid with no idles.

The `max` is exactly the switch between those two regimes.

## Invariant

**Any optimal schedule can be laid out as `f` frames: frames 1 through `f − 1` of length
`n + 1` (or longer, when there is overflow) and a final frame; every label appears at most once
per frame; and the `m` labels tied at the maximum frequency appear in *every* frame, at a fixed
offset within it.**

That invariant is what makes the arithmetic legal. "At most once per frame" is what guarantees
the cooldown — two occurrences of a label in adjacent frames at the same offset are exactly
`n + 1` apart. "The tied-at-max labels appear in every frame" is what forces the final frame to
have length `m` rather than 1. And "frames may be longer than `n + 1` when overflowing" is what
allows the packed-solid case to exist without breaking any cooldown, since stretching a frame
only increases the distance between repeats.

---

# 8. Step-by-Step Optimal Algorithm

1. Build `counts = Counter(tasks)` in one pass. From here on, the original array is irrelevant.
2. `max_frequency = max(counts.values())` — the count of the busiest label. Scans at most 26
   values.
3. `num_at_max = ` the number of labels whose count equals `max_frequency`. Another scan of at
   most 26 values. Note this is at least 1 by construction.
4. `skeleton = (max_frequency - 1) * (n + 1) + num_at_max`.
   - `max_frequency - 1` is the number of *gaps* between consecutive copies of the busiest
     label — not the number of copies. This is where off-by-ones live.
   - `n + 1` is the length of one frame: the task itself plus its `n` cooldown intervals.
   - `+ num_at_max` is the final frame, which holds one copy of every label tied at the maximum.
5. Return `max(len(tasks), skeleton)`.

Step 5 is not a safety clamp bolted on afterwards — it is the second of the two lower bounds,
and it is the value returned whenever enough distinct labels exist to fill every gap.

---

# 9. Optimal Python Solution

```python
from collections import Counter
from typing import List


class Solution:
    def leastInterval(self, tasks: List[str], n: int) -> int:
        counts = Counter(tasks)
        max_frequency = max(counts.values())
        num_at_max = sum(1 for count in counts.values() if count == max_frequency)

        # (max_frequency - 1) full frames of n + 1 slots, then a final frame that
        # holds one copy of every label tied at the maximum.
        skeleton = (max_frequency - 1) * (n + 1) + num_at_max

        # If there are so many other labels that they fill every idle slot, the
        # schedule is packed solid and its length is just the number of tasks.
        return max(len(tasks), skeleton)
```

---

# 10. Optimal Complexity

## Time Complexity

**O(L)** where `L = len(tasks)`. Building the `Counter` reads each of the `L` labels once and
does one O(1) dictionary update per label. After that, `max(counts.values())` and the
generator-expression `sum` each iterate over `counts`, whose size `k` is at most 26 because
`tasks[i]` is an uppercase letter — so those two scans cost O(26), a constant. `len(tasks)` is
O(1) in Python. Total: `O(L + 26) = O(L)`.

Nothing here depends on `n`, and — crucially — nothing depends on the *answer*, which is what
separates it from the simulation. At the constraint ceiling the simulation performs ~1.01×10⁶
loop iterations and this performs 10⁴.

If the input arrived pre-counted as a histogram, this would be **O(k) = O(1)**: the linear term
is entirely the cost of reading the tasks.

## Space Complexity

**O(k) = O(1)** — the `Counter` holds at most 26 entries no matter how long `tasks` is, and
everything else is a handful of integers. No schedule is materialised, no recursion, no copy of
the input.

---

# 11. Why Is This Optimal?

Yes in time, with a defensible bound; and the space is optimal in the only sense available.

**Time — Ω(L).** Any correct algorithm must read every element of `tasks`. Suppose one skipped
`tasks[j]`; an adversary could change that one entry and shift the answer. Concretely, with
`tasks = ["A"] * 5 + ["B"], n = 2`, the answer is 13; change the `"B"` to an `"A"` and it
becomes 16. Since a single unread label can change the result, all `L` labels must be examined.
Our algorithm reads each exactly once, so it is **Θ(L)** — asymptotically optimal.

**Space — O(1) auxiliary given the 26-letter alphabet.** The histogram is bounded by the
alphabet, not by the input, so the space does not grow at all. You cannot do better than
constant.

The honest caveat: "optimal" here means optimal *for computing the length*. If the interviewer
changes the question to "produce a valid schedule", the output alone is Θ(answer) — up to 10⁶
intervals — and no formula can help; section 21 gives the construction for that case.

---

# 12. Correctness Reasoning

Write `L = len(tasks)`, `f = max_frequency`, `m = num_at_max`, `d = n + 1` (one frame), and
`S = (f − 1)d + m`. The claim is that the minimum number of intervals is exactly
`max(L, S)`. That needs two halves: nothing shorter is possible, and something that short is
actually constructible.

## Part 1 — the answer is at least `L`

Each interval runs at most one task and every task must be run, so a schedule that completes all
`L` tasks occupies at least `L` intervals. Trivial, but it is one of the two bounds and it is
the one people forget to include in the formula.

## Part 2 — the answer is at least `S`

Take any label `X` with count exactly `f`, at positions `p₁ < p₂ < ... < p_f`. The rule gives
`p_{i+1} − p_i >= d` for each `i`, so telescoping, `p_f >= p₁ + (f − 1)d >= 1 + (f − 1)d`.

That alone only gives `(f − 1)d + 1`. To get the `+ m` we use the *other* labels tied at the
maximum. Let `X₁, ..., X_m` be the `m` labels with count `f`, and let `Λⱼ` be the position of
the **last** occurrence of `Xⱼ`. No two tasks share an interval, so the `Λⱼ` are `m` distinct
positive integers. Sort them so that `Λ₍₁₎ < Λ₍₂₎ < ... < Λ₍ₘ₎`. By the previous paragraph
applied to whichever label attains `Λ₍₁₎`, we get `Λ₍₁₎ >= (f − 1)d + 1`. Since the rest are
strictly larger distinct integers, `Λ₍ⱼ₎ >= Λ₍₁₎ + (j − 1)`, so

```
Λ₍ₘ₎ >= (f − 1)d + 1 + (m − 1) = (f − 1)d + m = S
```

The schedule is at least as long as its last occupied interval, so the answer is at least `S`. ∎

Combining Parts 1 and 2: **answer ≥ max(L, S)**.

## Part 3 — a lemma that splits the two regimes

> **Lemma.** If the number of distinct labels `k` satisfies `k <= d`, then `L <= S`.

Proof: `m` labels have count `f` and the remaining `k − m` have count at most `f − 1`, so
`L <= m·f + (k − m)(f − 1) = k(f − 1) + m <= d(f − 1) + m = S`. ∎

The contrapositive is what we use: **if `L > S` then `k >= d + 1 = n + 2`** — there are strictly
more distinct labels than a single frame can hold. That is exactly the situation in which idles
become unnecessary, and it is why the two cases below are genuinely different.

## Part 4 — achievability when `S >= L` (idles are needed)

If `f = 1` every label occurs once, `m = k = L = S`, and running the labels in any order in `L`
intervals is legal — no label ever repeats. So assume `f >= 2`.

First, `m <= d`. Otherwise `L >= m·f = m(f − 1) + m > d(f − 1) + m = S` (strict because
`f − 1 >= 1`), contradicting `S >= L`.

Now build the schedule explicitly. Lay out `f` frames: frames `1..f−1` of exactly `d` slots and
frame `f` of exactly `m` slots. Total length `(f − 1)d + m = S`.

**(a) Place the `m` maximum-frequency labels.** Put the `j`-th of them at offset `j` of *every*
frame, for `j = 1..m` — legal since `m <= d`. Its occurrences are at absolute positions
`(i − 1)d + j` for `i = 1..f`, so consecutive copies are exactly `d = n + 1` apart, and all `f`
copies are used.

**(b) The remaining labels all have count `c <= f − 1`.** The free cells are offsets `m+1..d` of
frames `1..f−1`, i.e. `(f − 1)(d − m)` cells. The tasks still to place number
`L − m·f <= S − m·f = (f − 1)d + m − m·f = (f − 1)(d − m)`, so they fit exactly or with room to
spare.

**(c) Fill those cells column by column**, where a "column" is one offset across frames `1..f−1`:
offset `m+1` in frames `1, 2, …, f−1`, then offset `m+2` in frames `1, 2, …, f−1`, and so on.
Take the remaining labels in **non-increasing order of count**, each label's copies occupying
consecutive cells in that order.

**(d) Check the spacing for a remaining label with count `c <= f − 1`.**
- It occupies `c <= f − 1` consecutive cells in a fill order that cycles through the `f − 1`
  frames, so all its copies land in **distinct frames** — no frame ever gets two copies.
- If all its copies sit in one column, consecutive copies are one frame apart, i.e. exactly `d`
  intervals. Legal.
- If it wraps from column `q` into column `q+1`, note first that labels with `c = f − 1`
  *cannot* wrap: they come first in non-increasing order, each consumes one complete column
  starting at frame 1, and once a label with `c < f − 1` appears, every later label also has
  `c < f − 1`. So a wrapping label has `c <= f − 2`. Say it covers frames `r..f−1` at offset `q`
  and frames `1..t` at offset `q+1`, with `(f − r) + t = c`, i.e. `t = c − f + r`. Ordering its
  copies by frame gives frames `1..t` first, then frames `r..f−1`. Inside each block consecutive
  copies are `d` apart. Across the seam the positions are `(t − 1)d + q + 1` and `(r − 1)d + q`,
  a distance of `(r − t)d − 1`, and `r − t = f − c >= 2`, so the distance is at least
  `2d − 1 = 2n + 1 >= n + 1` for every `n >= 0`. Legal.

Every unfilled cell becomes an idle interval, and the last slot of frame `f` is occupied by a
maximum-frequency label, so the schedule has length exactly `S`. With Part 2, the answer is
exactly `S`. ∎

## Part 5 — achievability when `L >= S` (no idles at all)

Here we must show a schedule of length exactly `L`, i.e. one with no idle intervals. The
construction is the **round greedy**: repeatedly take the `min(k, d)` labels with the most work
remaining, run one copy of each in that order, and move to the next round. (This is the code in
section 21.)

**Validity — the round greedy never violates a cooldown, on any instance.** Within a round all
labels are distinct, so no repeat can occur inside a round. Across rounds, the key sub-claim is:

> A label's *offset within its round* never decreases from one round to the next.

Proof: a label `X`'s offset is `1 +` (number of labels ranked ahead of it), where ranking is by
remaining count with a fixed tie-break. Let `Z` be ranked ahead of `X` in round `r`; then `Z`'s
count is `>=` `X`'s, both get decremented (both are scheduled, since `X` was and `Z` outranks
it), so `Z` still outranks `X` in round `r+1` — unless `Z` has run out. But `Z`'s count was `>=`
`X`'s, so if `Z` hit zero then `X` did too, and `X` is not in round `r+1` at all. Meanwhile any
label that was *not* scheduled in round `r` can only be inserted ahead of `X`, which pushes its
offset later. So the offset is non-decreasing. ∎

Consequently, if `X` appears at offset `p` of round `r` and next at offset `p' >= p` of round
`r+1`, and every non-final round has exactly `d` slots, the distance is
`(d − p) + p' >= d = n + 1`. Legal.

**No idles — by induction on `L`.** An idle appears only in a round where fewer than `d` labels
are live. We show that never happens while `L >= S`.

- *Base, `f = 1`:* all counts are 1, no label repeats, and the rounds simply enumerate the
  labels with no padding. Length `L`. ✓
- *Step, `f >= 2`:* first, `k >= d`. Otherwise the Lemma in Part 3 (with `k < d`) gives
  `L <= k(f − 1) + m < d(f − 1) + m = S`, contradicting `L >= S`. So the round is full: we run
  one copy of each of the `d` busiest labels, no idle. It remains to show the sub-instance still
  satisfies `L' >= S'`, where `L' = L − d`. Sort the counts `c₁ >= c₂ >= … >= c_k`; the new
  maximum is `f' = max(c₁ − 1, c_{d+1})`.
  - *If `m > d`:* then `c_{d+1} = c₁`, so `f' = f` and the new tie count is `m' = m − d`. Then
    `f'·d + m' = f·d + m − d = (f − 1)d + m = S <= L`, and `S' = (f' − 1)d + m' = f'd + m' − d
    <= L − d = L'`. ✓
  - *If `m <= d`:* then all `m` maximum labels are decremented, so `f' = f − 1` and the new tie
    count is `m' = m + B`, where `B` is the number of labels *outside* the top `d` whose count
    is exactly `f − 1`. If `B > 0`, then sortedness forces `c_i = f − 1` for every `i` with
    `m < i <= d`, so
    `L >= m·f + (d − m)(f − 1) + B(f − 1) = (f − 1)d + m + B(f − 1) = S + B(f − 1) >= S + B`
    (using `f − 1 >= 1`), i.e. `B <= L − S`. Therefore
    `S' = (f − 2)d + m + B = S − d + B <= S − d + (L − S) = L − d = L'`. ✓ (If `B = 0` the same
    line holds because `L >= S`.)

  Either way `L' >= S'`, so the induction applies to the sub-instance and no round ever idles.
  The total length is therefore exactly `L`. ∎

With Part 1, the answer is exactly `L` in this regime, and `max(L, S)` covers both. ∎

*(The verification script machine-checks Parts 3–5: it asserts the Lemma, the `m <= d`
corollary, and the inductive step `L' >= S'` on 200,000 random count vectors, and it asserts
that the round-greedy schedule it constructs is legal, runs exactly the input multiset, has
length equal to the formula, and contains no idle whenever `L >= S`.)*

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `n = 0` (no cooldown) | `["A","A","A","A"], n = 0` | Multiplying by `n` instead of `n + 1` gives 1 instead of 4 | `skeleton = 3·1 + 1 = 4`; `max(4, 4) = 4` |
| Enough distinct labels to fill every gap | `["A","A","A","B","C","D","E","F"], n = 2` | Returning the skeleton (7) and ignoring that there are 8 tasks | `max(8, 7) = 8` — the `len(tasks)` term wins |
| Several labels tied at the maximum | `["A","A","B","B","C","C"], n = 3` | Adding 1 for the final frame instead of `m` gives 5 | `skeleton = 1·4 + 3 = 7`; schedule `A B C _ A B C` |
| More tied labels than fit in a frame (`m > n + 1`) | `["A","A","B","B","C","C"], n = 1` | An idle-counting form producing a negative idle count | `skeleton = 1·2 + 3 = 5`, but `max(6, 5) = 6` — the clamp handles it |
| Single task | `["A"], n = 100` | Computing `(f − 1)(n + 1)` as `f(n + 1)` gives 102 | `skeleton = 0·101 + 1 = 1`; `max(1, 1) = 1` |
| Cooldown larger than the whole input | `["A","B","C","D","E"], n = 100` | Assuming idles are always required | `f = 1`, `skeleton = 0 + 5 = 5`; `max(5, 5) = 5`, no idles |
| Maximum constraints, one label | `["A"] * 10^4, n = 100` | A tick-by-tick simulation doing ~10⁶ iterations, or building the schedule | Pure arithmetic: `9999·101 + 1 = 1,009,900` |
| All tasks identical, `n = 0` | `["A"] * 10^4, n = 0` | Same off-by-one as row 1, at scale | `9999·1 + 1 = 10^4 = len(tasks)` |

---

# 14. Dry Run the Optimal Solution

**Case 1 — the skeleton wins.** `tasks = ["A","A","A","A","B","B","C"]`, `n = 2`.

`counts = {A: 4, B: 2, C: 1}` → `max_frequency = 4`, `num_at_max = 1`, `len(tasks) = 7`.
`skeleton = (4 − 1) × 3 + 1 = 10`, and `max(7, 10) = 10`.

The frame layout that realises it (frames of `n + 1 = 3`, final frame of `m = 1`):

| frame | interval range | offset 1 | offset 2 | offset 3 |
| ----- | -------------- | -------- | -------- | -------- |
| 1 | 1–3  | **A** | B | C |
| 2 | 4–6  | **A** | B | idle |
| 3 | 7–9  | **A** | idle | idle |
| 4 | 10   | **A** | — | — |

`A` sits at intervals 1, 4, 7, 10 — gaps of exactly `n + 1 = 3`. `B` at 2 and 5, also 3 apart.
Three idles appear because there is not enough filler. Total length **10**.

**Case 2 — `len(tasks)` wins.** `tasks = ["A"]*3 + ["B"]*3 + ["C"]*3 + ["D"]*3`, `n = 2`.

`counts = {A: 3, B: 3, C: 3, D: 3}` → `max_frequency = 3`, `num_at_max = 4`, `len(tasks) = 12`.
`skeleton = 2 × 3 + 4 = 10`, and `max(12, 10) = 12`.

| frame | interval range | contents |
| ----- | -------------- | -------- |
| 1 | 1–4  | A B C D |
| 2 | 5–8  | A B C D |
| 3 | 9–12 | A B C D |

Here `m = 4 > n + 1 = 3`, so the four tied labels do not fit in a 3-slot frame; the frames
stretch to 4 and every idle disappears. Stretching is always safe — `A` is now 4 apart instead
of 3, which more than satisfies the cooldown. Total length **12**, which is why the `max` with
`len(tasks)` is not a patch but a genuine second bound.

---

# 15. How I Would Explain This While Coding

> "First, the input order and the letters themselves don't matter — only the frequencies — so
> everything starts with a `Counter`, and I'm down to at most 26 numbers.
>
> My baseline would be simulating interval by interval with a max-heap, always running the
> available label with the most work left. That's correct, but its cost is proportional to the
> *answer*, which can be about 10⁶ here while the input is only 10⁴, so it does about a hundred
> times more work than it should.
>
> Looking at what that simulation actually prints, it's periodic. The busiest label — say it
> appears `f` times — anchors a frame of `n + 1` slots, and there are `f − 1` of those full
> frames plus a short tail. So the length is `(f − 1)(n + 1)` plus the tail. The tail has one
> slot for each label that ties for the maximum frequency, because they all need one more copy
> after the last full frame. That's `(f − 1)(n + 1) + m`.
>
> But that's only a lower bound. If there are lots of distinct labels, they fill all the idle
> slots and start stretching the frames — and a longer frame is always fine, it just spaces
> repeats further apart. Once there are no idles, the only limit is one task per interval, so
> the length is `len(tasks)`. Both are lower bounds and the bigger one is always achievable, so
> I return the max of the two.
>
> Careful on the off-by-one: it's `f − 1` gaps, not `f`, and each gap is `n + 1` intervals, not
> `n`. And the `max` with `len(tasks)` is not defensive coding — it's the case where there's
> enough filler, and it's the most commonly missed line in this problem."

---

# 16. How I Should Code It in an Interview

1. `counts = Counter(tasks)` first, and say why out loud: order and identity are irrelevant, so
   this is the entire input from here on.
2. `max_frequency = max(counts.values())`. Name it `max_frequency`, not `f` — you will be saying
   it many times and the arithmetic below reads better.
3. `num_at_max = sum(1 for count in counts.values() if count == max_frequency)`. Write it as a
   separate named line rather than inlining it; the formula is easier to defend when each term
   has a name.
4. Write the skeleton on its own line with a comment naming the two pieces:
   `(max_frequency - 1) * (n + 1) + num_at_max`.
5. `return max(len(tasks), skeleton)`.

Order-of-operations and arithmetic traps that actually bite here:

> **`max_frequency − 1`, not `max_frequency`.** You are counting *gaps* between consecutive
> copies of the busiest label, and `f` copies have `f − 1` gaps. Getting this wrong inflates
> every answer by `n + 1`. Sanity check with a single task: `["A"], n = 100` must give 1.

> **`n + 1`, not `n`.** A frame is the task plus its `n` cooldown intervals. Sanity check with
> `n = 0`: the answer must equal `len(tasks)`, and `(f − 1)·0 + m` would give `m`.

> **`+ num_at_max`, not `+ 1`.** The final frame holds one copy of *every* label tied at the
> maximum, not just one label. `["A","A","B","B"], n = 2` must give 5 (`A B idle A B`), and
> `+ 1` gives 4 — which is not even enough intervals to run the four tasks.

> **Take `max` with `len(tasks)` — this is the line people forget.** It is not a clamp; it is
> the second of two lower bounds, and it is the answer whenever there are enough distinct
> labels to fill the gaps. `["A","A","A","B","C","D","E","F"], n = 2` must give 8, not 7.

> **Do not sort `tasks`.** Sorting the 10⁴-element array is O(L log L) and buys nothing —
> you want the counts, and `Counter` gives them in O(L). If you do want them ordered,
> `counts.values()` has at most 26 entries and sorting *those* is free.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
tasks = ["A","A","A","B","B","B"], n = 2
Expected: 8
The official example. Schedule: A B _ A B _ A B. Catches (f-1) vs f and n vs n+1 —
using n gives 6, using f gives 11.
```

```text
tasks = ["A","A","A","B","B","B"], n = 0
Expected: 6
No cooldown at all. Catches anything that multiplies by n instead of n+1: that formula
returns num_at_max = 2 here, which is not even as large as the task count.
```

```text
tasks = ["A","A","B","B","C","C"], n = 1
Expected: 6
Three labels tied at the maximum with m = 3 > n + 1 = 2. The skeleton is only 5, so this
is the test that catches a missing max(len(tasks), ...) — and an idle-counting variant
that forgets to clamp negative idles at zero.
```

```text
tasks = ["A","A","A","B","C","D","E","F"], n = 2
Expected: 8
One dominant label plus exactly enough distinct filler to erase every idle. The skeleton is
7. Catches the missing len(tasks) clamp from the other direction — a single dominant label
rather than a wide tie.
```

```text
tasks = ["A"], n = 100
Expected: 1
Minimum input with a huge cooldown. Catches f instead of f-1 (would give 102) and any
attempt to add cooldown after the last task.
```

```text
tasks = ["A"] * 10000, n = 100
Expected: 1009900
The constraint ceiling with a single label. Catches a tick-by-tick simulation (about 10^6
iterations, and far worse if it materialises the schedule) and confirms the arithmetic on
large values.
```

---

# 18. Common Interview Mistakes

- **Omitting `max(len(tasks), ...)`.** By far the most common wrong submission. It passes every
  example in the problem statement and fails the moment there is enough filler to remove all
  idles — e.g. `["A","A","A","B","C","D","E","F"], n = 2`.
- **`(f) * (n + 1)` instead of `(f − 1) * (n + 1)`.** Off by one frame. `["A"], n = 100` catches
  it instantly.
- **`(f − 1) * n` instead of `(f − 1) * (n + 1)`.** Forgetting that the frame contains the task
  itself as well as its cooldown. `n = 0` catches it instantly.
- **`+ 1` instead of `+ num_at_max`.** Works for every input with a unique busiest label, so it
  survives the official examples. `["A","A","B","B"], n = 2` catches it.
- **Using the idle-count form without clamping.** `idle = (f − 1)(n + 1 − m) − (L − m·f)` is a
  correct alternative derivation, and `answer = L + max(0, idle)` is correct — but dropping the
  `max(0, …)` produces answers *shorter* than the number of tasks whenever `m > n + 1`.
- **Sorting `tasks` or the whole array of counts** when all you need is a maximum and a tally.
- **Assuming the input order constrains the schedule.** It does not — that is *Task Scheduler
  II* (LeetCode 2645), a genuinely different problem with a genuinely different answer.
- **Simulating and calling it done.** It is correct and it will pass, but its running time is
  proportional to the answer, not the input, and the interviewer asked for the *minimum number*
  — not the schedule. Say what the simulation costs and why arithmetic replaces it.
- **Stating the formula without justifying achievability.** Anyone can memorise
  `max(len, (f−1)(n+1)+m)`. The interview value is in explaining that both terms are lower
  bounds *and* that a schedule attaining the larger one always exists — the frame construction
  when idles remain, and "enough distinct labels means no idles" when they do not.

---

# 19. Pattern Recognition

## Main Pattern

**Counting + greedy bound** — reduce the input to a frequency histogram, identify the bottleneck
resource, and turn the schedule length into a closed-form expression rather than constructing
the schedule.

## What clues should make me think of it?

- **"In any order"** in the statement. That is permission to throw away the input's structure
  and keep only the histogram, and it is usually the single largest simplification available.
- **The answer is a count**, not an arrangement. If a valid arrangement were required, you would
  have to build one; if only its size is required, look for a formula.
- **One element dominates.** When a per-item constraint (a cooldown, a separation, a capacity)
  applies independently to each label, the label with the largest count sets a floor that
  nothing else can lower.
- **A tiny fixed alphabet** (26 uppercase letters) so the histogram is O(1)-sized, together with
  an answer that can be much larger than the input — the signature of "do not simulate".

## When should I NOT use this pattern?

- **When the order is fixed** — *Task Scheduler II* (2645). Then there is no freedom to
  rearrange, the histogram is irrelevant, and the answer comes from a single scan tracking the
  last day each label ran.
- **When you must output the schedule itself.** No formula returns an arrangement; use the round
  greedy or the heap simulation.
- **When cooldowns differ per label, or tasks have different durations.** The frame argument
  depends on every label sharing the same `n`; with heterogeneous constraints the closed form
  collapses and you are into simulation or (for durations) NP-hard scheduling.
- **When idle intervals can be used for something else**, so that minimising total span is no
  longer the objective.

## Related pattern

**Rearrange String k Distance Apart** (LeetCode 358) and **Reorganize String** (767, which is
exactly this problem with `n = 1`) are the feasibility versions of the same theorem: an
arrangement with **no** padding exists precisely when `len >= (f − 1)(n + 1) + m`, which is
Part 5 of section 12. Recognising that this problem, those two, and "can these be scheduled at
all?" are one theorem in three costumes is worth more than memorising the formula.

---

# 20. Interview Follow-Ups

**"Now return an actual valid schedule, not just its length."**
The formula cannot. Use the round greedy from section 21 — repeatedly emit the `n + 1` labels
with the most work remaining, padding with idles when fewer than `n + 1` are live. Output size
is Θ(answer), up to ~10⁶, so this is unavoidably slower than the count.

**"What if the tasks must be run in the given order?"**
That is LeetCode 2645. Completely different: keep a dictionary of the last day each label ran,
and for each task set `day = max(day + 1, last[label] + n + 1)`. O(L) time, O(26) space, and the
histogram never enters the picture.

**"What if `n = 1`?"**
That is *Reorganize String*. The answer is `len(tasks)` — i.e. no idles are needed — exactly
when `f <= ceil(L / 2)`, which is the `L >= (f − 1)·2 + m` condition specialised to `d = 2`.

**"What if each label has its own cooldown `n_label`?"**
The frame argument breaks: frames no longer have a common length, so no closed form. Fall back
to the heap simulation, and note that "run the label with the most work left" is no longer
obviously optimal either — you would want to weigh remaining count against cooldown length.

**"What if there were `c` CPUs running in parallel?"**
The two lower bounds still have obvious analogues — you need at least `ceil(L / c)` intervals to
run `L` tasks, and the busiest label still forces `(f − 1)(n + 1) + 1` intervals of span — but
do **not** guess a combined formula. The tie-breaking term changes (several copies of different
max-frequency labels can now share one interval), and the frame construction of section 12 has
to be redone before you can claim the larger bound is achievable. The right answer in an
interview is to state the bounds, say the achievability argument is the part that needs work,
and offer the simulation as the safe fallback.

**"Can you express the answer as tasks plus idles?"**
Yes, and it is a useful cross-check: `idle = max(0, (f − 1)(n + 1 − m) − (L − m·f))` and
`answer = L + idle`. It computes the same number — the free slots in the skeleton minus the
filler available to fill them — and reproducing both forms is a good way to catch an arithmetic
slip under pressure.

---

# 21. Alternative Optimal Approach

**Round-based greedy that produces an actual schedule.**

```python
from collections import Counter
from typing import List


class Solution:
    def leastIntervalSchedule(self, tasks: List[str], n: int) -> List[str]:
        remaining = Counter(tasks)
        schedule = []

        while remaining:
            # One round = one frame of n + 1 slots. Take the n + 1 labels with the
            # most work left; each may appear at most once per frame.
            batch = [label for label, _ in remaining.most_common(n + 1)]
            for label in batch:
                schedule.append(label)
                remaining[label] -= 1
                if remaining[label] == 0:
                    del remaining[label]
            if remaining:
                # Not finished: pad this frame out to a full n + 1 slots.
                schedule.extend("idle" for _ in range(n + 1 - len(batch)))

        return schedule
```

- Time: **O(f · (k log k + n) + answer)** — there are `f` rounds, each doing an O(k log k)
  `most_common` over at most 26 labels and emitting up to `n + 1` slots. At the constraint
  ceiling that is ~10⁶ operations against the closed form's 10⁴.
- Space: **O(answer)** for the schedule itself, up to ~10⁶ entries — versus O(1) for the count.

Why it is worth knowing anyway:

- It is the **constructive half of the correctness proof**. Section 12, Part 5 shows that its
  offsets never move earlier from one round to the next, which is what makes every schedule it
  emits legal; and that it never pads when `len(tasks) >= skeleton`. The formula tells you the
  number; this tells you a schedule attaining it, which is what turns "here's a formula I
  remember" into "here's why the formula is right".
- It is the answer to the "give me the schedule" follow-up, and it degrades gracefully into a
  heuristic when the problem is varied (per-label cooldowns, multiple CPUs) and the closed form
  stops existing.
- `Counter.most_common` breaks ties by insertion order, which stays fixed as counts are
  decremented, so the tie-break is consistent across rounds — which is exactly the condition the
  offset-monotonicity argument needs.

The tick-by-tick heap simulation in section 5 is a third option; prefer this round-based one
when you actually want the schedule, since it emits a whole frame per iteration instead of
crawling through idle intervals one at a time.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Counting + greedy bound; the busiest label's frequency dictates the length
**Brute Force:** Simulate interval by interval with a max-heap of remaining counts plus a
cooldown queue; always run the available label with the most work left
**Brute Time:** O(L + T log 26) where `T` is the answer — up to ~1.01×10⁶ at the ceiling, ~100×
the input size
**Bottleneck:** The simulation's cost scales with the *answer*, not the input, and it re-derives
the same periodic frame `f` times
**Key Insight:** The schedule is `f − 1` frames of `n + 1` slots plus a final frame holding one
copy of each label tied at the maximum — unless there is enough filler to erase every idle, in
which case the length is just the task count
**Optimal Algorithm:** `max(len(tasks), (max_frequency − 1) × (n + 1) + num_at_max)`
**Optimal Time:** O(L) — one counting pass, then two O(26) scans
**Optimal Space:** O(1) — the histogram has at most 26 entries
**Invariant:** Every label appears at most once per frame; the max-frequency labels appear in
every frame at a fixed offset
**Main Edge Case:** `["A","A","A","B","C","D","E","F"], n = 2` → 8, not the skeleton's 7 — the
`len(tasks)` term wins
**Main Coding Trap:** `(f − 1)`, not `f`; `(n + 1)`, not `n`; `+ num_at_max`, not `+ 1`; and
never drop the `max` with `len(tasks)`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no Python or
notebook files. Searching by title, by the LeetCode slug (`task-scheduler`) and by the
normalised filename `034_task_scheduler` found nothing to audit.

If an implementation appears later, five things are worth checking: (a) is the `max` with
`len(tasks)` present, (b) is it `(max_frequency − 1) * (n + 1)` rather than any of the three
neighbouring off-by-one variants, (c) is the final term the *count of labels tied at the
maximum* rather than a literal `1`, (d) if it uses the idle-counting form, is the idle count
clamped at zero, and (e) if it simulates instead, does it terminate in reasonable time on
`["A"] * 10^4` with `n = 100` — that instance runs ~1.01×10⁶ intervals.
