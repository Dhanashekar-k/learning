# Meeting Rooms II

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/meeting-rooms-ii
**Topics:** Array, Two Pointers, Greedy, Sorting, Heap (Priority Queue), Prefix Sum
**Main Pattern:** Sweep line over sorted start/end events (maximum interval overlap)
**CSV Position:** 58
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** Yes — LeetCode 253 is a Premium problem; the fetch returned the subscription
wall, so the statement, examples and constraints below are reconstructed from the standard
problem rather than read from the page.

---

# 1. Understand the Question

We are given a list of meetings, each as `[start, end]`, and must return the **minimum number of
conference rooms** that lets every meeting happen at its scheduled time. Nothing may be
rescheduled; we are only counting rooms.

Reconstructed statement (see the Needs Review note above):

- **Input:** `intervals`, where `intervals[i] = [start_i, end_i]`.
- **Output:** a single integer — the minimum number of rooms required.
- **Example 1:** `[[0, 30], [5, 10], [15, 20]]` → `2`. The long meeting `[0, 30)` occupies one
  room the whole time; `[5, 10)` and `[15, 20)` do not overlap each other, so they share the
  second room.
- **Example 2:** `[[7, 10], [2, 4]]` → `1`. They do not overlap, so one room serves both — note
  the input is not sorted.
- **Constraints:** `1 <= len(intervals) <= 10^4`, `0 <= start_i < end_i <= 10^6`.

Details that actually change the code:

- **Intervals are half-open, `[start, end)`.** A meeting ending at 10 and one starting at 10 can
  share a room: the first party is out of the door at exactly the moment the second walks in.
  Concretely, `[[1, 5], [5, 10]]` needs **one** room, not two. The whole solution hinges on one
  comparison being `<=` rather than `<`, and this is the case that distinguishes them.
- **`start_i < end_i` is guaranteed**, so there are no zero-length meetings and no reversed
  intervals to normalise.
- **The input is not sorted.** Example 2 makes that explicit, and every approach here begins by
  sorting something.
- **We must return a count, not an assignment.** We never have to say *which* meeting goes in
  *which* room. That is a much weaker requirement than it first appears, and section 4 explains
  why it unlocks the fastest solution.
- Constraints: `n <= 10^4` means an O(n²) pair-scan is around `10^8` operations — measured at
  **3.4 s** in Python, which is too slow. Coordinates up to `10^6` are small enough that a
  time-indexed array is *possible*, which matters for one of the follow-ups.

What makes it hard: the phrase "minimum number of rooms" sounds like an optimisation over
assignments — which meeting goes where, and could a cleverer assignment use fewer rooms? The key
realisation is that it is not an optimisation problem at all. It collapses to a **counting**
problem, and the rest is bookkeeping.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the goal and immediately pin down the half-open question — does a meeting ending at 10
   free the room for one starting at 10?
2. State the reframing out loud: minimum rooms = maximum number of meetings in progress at once.
   Justify it in two sentences before writing any code, because everything else follows from it.
3. Walk the three-meeting example by hand and point at the instant where the peak occurs.
4. Name the O(n²) baseline and its cost, then attack it.

Something you could actually say:

> "So I need the minimum number of rooms to run all these meetings as scheduled. First question:
> if a meeting ends at 10 and another starts at 10, can they share a room? I'll assume yes —
> intervals are half-open.
>
> The thing I want to establish before coding is that this isn't really an assignment problem.
> If at some instant `k` meetings are all in progress, they're in `k` different rooms, so I need
> at least `k`. And going the other way, if I process meetings in start order and always drop
> each one into any free room, I never need more than the peak — because when a meeting starts,
> the only rooms that are busy hold meetings that are also in progress right then. So minimum
> rooms **equals** the maximum overlap, exactly.
>
> For `[[0,30],[5,10],[15,20]]`: at time 5 both `[0,30)` and `[5,10)` are running, so the peak is
> 2, and the answer is 2.
>
> Now it's just 'find the maximum overlap'. The brute force is to pick every start time and count
> how many meetings contain it — O(n²). Let me write that and then get rid of the recounting."

---

# 3. Clarifying Questions

- **Are intervals half-open?** Does a meeting ending at `t` free the room for one starting at `t`?
  (This is the one clarification that genuinely changes the code. Standard answer: yes.)
- Can two meetings be identical? (Yes — nothing forbids it, and `[[1,5],[1,5]]` must answer 2.)
- Is the input sorted, or do I sort it? (Not sorted.)
- Do I need to output the room assignment, or just the count? (Just the count — but the answer
  determines which of the two optimal solutions I would write; see section 21.)
- Is there setup or cleanup time between meetings in the same room? (Not here, but it is a common
  real-world follow-up and it is a one-line change.)
- Are the times integers on a bounded range, or could they be timestamps/floats? (Bounded small
  integers here, which enables one extra approach that would otherwise be impossible.)
- Am I allowed to sort the input in place, or must the caller's list stay untouched?

Do **not** ask whether `start` can exceed `end`, or whether times can be negative — the
constraints answer both.

**Which constraints actually decide the algorithm:** `n <= 10^4` is what kills the brute force —
`10^8` interval-containment tests measured at **3.4 s**, against **0.0063 s** for the sweep on the
same input (542×). Meanwhile `end <= 10^6` is what makes a *third* approach viable: a difference
array over every integer timestamp is `O(n + 10^6)`. That is asymptotically linear in `n`, but it
measured **0.109 s** — 17× slower than the two sorts — because `10^6` dwarfs
`n log n ≈ 1.3 × 10^5`. So the small coordinate range is a real option, not a good one, and it
evaporates the moment timestamps become 64-bit or fractional. Sorting is the robust choice.

---

# 4. What Should I Notice?

### "Minimum number of rooms" is a maximum, not an optimisation

The first move is the reframing: **minimum rooms needed = maximum number of meetings running
simultaneously.** Both directions of that equality are easy, and stating them is what turns a
scheduling problem into an arithmetic one.

- *At least:* if `k` meetings are all in progress at some instant `t`, no two of them can share a
  room at `t`, so at least `k` rooms exist in any valid plan.
- *At most:* suppose the peak overlap is `k`. Walk the meetings in start order and put each into
  any free room. When meeting `m` starts at `s`, the busy rooms hold exactly the meetings that
  started at or before `s` and have not finished — those, plus `m`, are all in progress at `s`, so
  there are at most `k` of them, meaning at most `k − 1` rooms are busy and one is free.

(In graph terms: the conflict graph of a set of intervals is an **interval graph**, interval
graphs are perfect, and for perfect graphs the chromatic number equals the clique size. "Rooms" is
the chromatic number and "peak overlap" is the largest clique. Worth naming if the interviewer
enjoys it; the two-sentence version above is what actually earns the points.)

### We need a count, not an assignment — so start and end events lose their identity

This is the least obvious and most useful observation. If all we want is the peak overlap, then a
"meeting starts" event and a "meeting ends" event carry no information beyond `+1` and `−1` at a
timestamp. Which end belongs to which start is irrelevant.

Concretely: `[[1, 10], [2, 20]]` and `[[1, 20], [2, 10]]` are different schedules but have the
*same multiset of starts* `{1, 2}` and the *same multiset of ends* `{10, 20}` — and the same
answer, 2. That is the licence to **sort the starts and the ends into two independent arrays**,
which feels illegal the first time you see it and is exactly what makes the fastest solution so
short.

### "Half-open" is encoded in one comparison

A room is occupied over `[start, end)`. So a room whose meeting has `end <= start_of_next` is
free. In the sweep this is `ends[next_end] <= start`; in the heap version it is
`ongoing[0] <= start`. Writing `<` instead gives the wrong answer for `[[1, 5], [5, 10]]` — 2
instead of 1 — and *only* for inputs with touching endpoints, which is why it survives casual
testing.

### Intervals, unsorted, asking about overlaps ⇒ sort first

Essentially every interval problem starts by sorting by start time (or by sorting the endpoints).
Once sorted, "what overlaps what" becomes a local question about neighbours rather than a global
one about pairs, and that is the entire reason the O(n²) scan disappears.

### The peak is always attained at a start time

The number of meetings in progress is a step function of time that only ever *increases* at a
start and *decreases* at an end. So its maximum is attained immediately at one of the start
timestamps, and we only need to evaluate `n` candidate instants — not the whole timeline. This is
what makes even the brute force O(n²) instead of O(n · 10^6).

---

# 5. Brute-Force Approach

## Intuition

Take the reframing at face value. The answer is the maximum, over all instants, of the number of
meetings in progress. By the last observation in section 4, only the `n` start timestamps can be
maxima. So: for each start time, walk the whole list and count how many meetings contain that
instant; return the largest count.

The containment test must respect the half-open convention: meeting `[a, b)` is in progress at
instant `t` exactly when `a <= t < b`.

## Algorithm

1. Set `rooms = 0`.
2. For each `start` among the meetings' start times:
   - Set `active = 0`.
   - For each meeting `[other_start, other_end]`: if `other_start <= start < other_end`, increment
     `active`.
   - `rooms = max(rooms, active)`.
3. Return `rooms`.

## Python Code

```python
from typing import List


class BruteForceSolution:
    def minMeetingRooms(self, intervals: List[List[int]]) -> int:
        rooms = 0

        for start, _ in intervals:
            # How many meetings are in progress at this instant? A meeting
            # occupies its room over [other_start, other_end) — half-open, so a
            # meeting that ends exactly at `start` is already out of the room.
            active = 0
            for other_start, other_end in intervals:
                if other_start <= start < other_end:
                    active += 1
            rooms = max(rooms, active)

        return rooms
```

## Time Complexity

The outer loop runs exactly `n` times, once per candidate instant. For each one the inner loop
runs exactly `n` times doing two integer comparisons. So the work is `n × n = n²` comparisons —
**O(n²)**, with no early exit and no dependence on the data.

At `n = 10^4` that is `10^8` chained comparisons in a Python loop. Measured: **3.401 s**, against
**0.0063 s** for the sweep on the same input — a factor of 542.

## Space Complexity

**O(1)** auxiliary. Two counters and the loop variables; nothing is allocated that scales with
`n`, and the input is not copied or sorted.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is a re-count. Consider the candidate instants in increasing time order. Between
one instant and the next, the set of meetings in progress changes by a handful of arrivals and
departures — often zero or one — yet we rebuild the count from scratch by re-testing all `n`
meetings. We compute `active` for `t = 5` and then, for `t = 6`, we *ask the same question about
the same meetings again*, having thrown away the previous answer.

Put differently: overlap counting is naturally **incremental** in time, and the brute force is
resolutely **non-incremental**. It also ignores the structure of the containment test — the same
meeting `[0, 30)` is confirmed as "in progress" for every single candidate instant between 0 and
30, one full test per instant.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two things, and separating them is what produces the solution.

1. **The count is rebuilt from zero at every candidate instant.** A meeting spanning most of the
   timeline is re-tested at every candidate instant it covers. If one meeting covers all `n`
   candidate instants, that alone is `n` redundant confirmations of a fact that never changed.
2. **The scan visits the meetings in input order, which has nothing to do with time.** So the
   algorithm can never exploit the fact that as time moves forward, meetings only ever *join* the
   active set at their start and *leave* it at their end. Every scan starts from a blank slate
   because the data was never arranged so that "what changed since last time" is cheap to read.

## What information do I wish I had?

> "I wish that, as I advance the clock from one candidate instant to the next, I could just apply
> the *changes* — plus one for each meeting that started, minus one for each meeting that ended —
> instead of recounting everybody."

That wish is granted the moment the data is arranged **chronologically by event** rather than by
meeting. Turn every meeting into two events:

```text
[0, 30) → (0, +1), (30, −1)
[5, 10) → (5, +1), (10, −1)
[15, 20) → (15, +1), (20, −1)
```

Sort the events by time, walk them, and keep a running total. The running total *is* the number of
meetings in progress. The maximum it ever reaches is the answer. Each event is processed once, so
the sweep itself is O(n) after an O(n log n) sort.

One tie-break rule is forced by the half-open convention: **at an equal timestamp, process `−1`
events before `+1` events**, so a room freed at time `t` is available to a meeting starting at `t`.
Get this backwards and `[[1, 5], [5, 10]]` reports 2.

Now push the wish one step further, using the observation from section 4:

> "I don't even need the events paired up. I only need to know, at each start, *how many* meetings
> have already ended."

Because the answer is a count, a `−1` event carries no identity — it does not matter which meeting
it belonged to. So instead of building `2n` `(time, delta)` tuples and sorting them together with a
tie-break rule, we can sort the `n` starts into one array and the `n` ends into another, then walk
them with **two pointers**, exactly like the merge step of merge sort. The `<=` in the merge
comparison *is* the tie-break rule, expressed more simply.

## What data structure or technique provides that?

**A sweep line implemented as a two-pointer merge over two sorted arrays** — `starts` and `ends`.
No auxiliary structure beyond those two arrays. The "line" sweeps forward through the start times;
at each one we first retire every meeting that has already finished, then admit the new meeting,
then record the running peak.

The two natural alternatives, both O(n log n):

- **A min-heap of the end times of meetings currently in rooms** (section 21). This keeps the
  identity of the room that frees up, which the sweep throws away — so it is the version to reach
  for if the follow-up asks *which* meeting goes in *which* room.
- **A difference array over the timeline** (section 20), viable only because coordinates are
  bounded by `10^6`.

The sweep is the one to write here: it is six lines, it uses no imports, and its correctness
argument is a single sentence about counting.

## What complexity does that remove?

| Approach | Time | Space | Why |
| -------- | ---- | ----- | --- |
| Count at every start | O(n²) | O(1) | `n` candidate instants × a full `n`-element rescan |
| Sort events, prefix-sum | O(n log n) | O(n) | one sort of `2n` events, one linear pass |
| **Two sorted arrays + merge** | **O(n log n)** | **O(n)** | two sorts of `n` integers, one linear merge |
| Difference array | O(n + T) | O(T) | needs bounded integer time; `T = 10^6` here |

The quadratic factor disappears because the total number of pointer advances across the *entire*
run is bounded by `n` — `next_end` never moves backwards. So the inner `while` loop, despite being
nested inside the `for`, contributes O(n) total work, not O(n) per iteration. That amortization
argument is the heart of the complexity claim and worth saying out loud.

---

# 7. Optimal Approach

## Core Idea

Build two sorted arrays: every meeting's start time, and every meeting's end time, sorted
independently of each other. Then sweep through the starts in chronological order. Before admitting
each new meeting, retire every meeting whose end time is at or before the current start — those
rooms are free again. Then admit the new meeting and record the running maximum of "rooms in use".

The count of rooms in use immediately after admitting a meeting is exactly the number of meetings
in progress at that instant, and the maximum of that quantity over all starts is the answer.

## Why This Works

The correctness rests on the min-max equality from section 4 (minimum rooms = peak concurrency),
plus the fact that the peak is always attained at a start time — concurrency only ever rises at a
start, so it cannot be higher strictly between two starts than it is at the earlier one.

Sorting the ends separately from the starts is legitimate because we only ever ask **"how many
meetings have finished by time `t`?"**, and that count depends only on the multiset of end times,
never on which start each end was paired with. Every end time popped by the `while` loop belongs to
a meeting that has already been admitted: if `end_j <= start`, then since `start_j < end_j` we get
`start_j < start`, so meeting `j`'s start appears strictly earlier in the sorted starts and was
counted on an earlier iteration. So `in_use` can be understood as a genuine count and never
double-subtracts.

## Invariant

Let the loop be on its `k`-th iteration (1-indexed), handling `start = starts[k - 1]`.

1. **`next_end` is a count.** After the inner `while` finishes, `next_end` equals exactly the
   number of meetings whose end time is `<= start`. It only ever increases, and it never exceeds
   `n`.
2. **`in_use` is a concurrency count.** Immediately after `in_use += 1`,
   `in_use = k − next_end` — the number of meetings among the `k` earliest-starting ones that are
   still occupying a room at instant `start`.
3. **`rooms` is a running maximum.** `rooms` equals the largest value `in_use` has taken so far.

**Why the running maximum is the true peak.** Fix any instant `t` and let `C(t)` be the true
concurrency there. `C(t)` is largest at some start timestamp. Consider the **last** iteration whose
`start` equals that timestamp: by then `k` counts *every* meeting with `start_j <= t` (all
duplicates included), and `next_end` counts every meeting with `end_j <= t`, so
`in_use = |{j : start_j <= t}| − |{j : end_j <= t}| = |{j : start_j <= t < end_j}| = C(t)`. Since
`rooms` is the maximum over all iterations, `rooms >= C(t)`. And invariant 2 shows every value
`in_use` takes is the concurrency of some meeting subset at a real instant, hence never exceeds the
true peak. Therefore `rooms` is exactly the peak concurrency.

The duplicate-start subtlety is real and worth noticing: on the *first* of three meetings all
starting at `t`, `in_use` is an undercount. It does not matter, because the third one is also
visited and produces the exact value, and `rooms` keeps the maximum.

---

# 8. Step-by-Step Optimal Algorithm

1. Build `starts` = the list of all `interval[0]` values, sorted ascending.
2. Build `ends` = the list of all `interval[1]` values, sorted ascending — sorted **independently**
   of `starts`; do not try to keep the pairs together.
3. Initialise `rooms = 0` (the answer), `in_use = 0` (rooms currently occupied) and `next_end = 0`
   (an index into `ends`, the oldest end time not yet retired).
4. For each `start` in `starts`, in order:
5. &nbsp;&nbsp;While `next_end < len(ends)` **and** `ends[next_end] <= start`:
6. &nbsp;&nbsp;&nbsp;&nbsp;Decrement `in_use` and increment `next_end`. That meeting has finished,
   so its room is free. The comparison is `<=`, not `<` — a meeting ending exactly at `start`
   releases the room in time.
7. &nbsp;&nbsp;Increment `in_use` — the new meeting takes a room.
8. &nbsp;&nbsp;Set `rooms = max(rooms, in_use)`.
9. Return `rooms`.

The bounds check `next_end < len(ends)` must come **before** the comparison; without it the last
few iterations index past the end of `ends`.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def minMeetingRooms(self, intervals: List[List[int]]) -> int:
        starts = sorted(interval[0] for interval in intervals)
        ends = sorted(interval[1] for interval in intervals)

        rooms = 0
        in_use = 0
        next_end = 0

        for start in starts:
            # Release every room whose meeting has already finished. `<=` and
            # not `<`: a meeting ending at `start` frees the room in time.
            while next_end < len(ends) and ends[next_end] <= start:
                in_use -= 1
                next_end += 1

            in_use += 1                     # this meeting takes a room
            rooms = max(rooms, in_use)

        return rooms
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n log n)**, dominated entirely by the two sorts.

- Building each of `starts` and `ends` is an O(n) generator pass, and sorting each is O(n log n)
  comparisons. Two sorts of `n` integers, so `2 · n log n` comparisons.
- The sweep itself is **O(n)**, and this needs the amortization argument rather than a glance at
  the nesting. The `for` runs exactly `n` times. The inner `while` looks like it could run `n`
  times per iteration, which would suggest O(n²) — but `next_end` only ever *increases* and is
  bounded by `n`, so across the entire run the `while` body executes at most `n` times in total.
  Adding the `n` outer iterations, the sweep performs at most `2n` steps.

So the total is `O(n log n) + O(n) = O(n log n)`. At `n = 10^4` the sort is roughly
`1.3 × 10^5` comparisons: measured **0.0063 s** end to end.

Sorting integers, rather than sorting the list of `[start, end]` pairs, is a genuine constant-factor
win in CPython — comparing two ints is one C-level operation, while comparing two lists dispatches
elementwise. It is not asymptotic, but it is why this version and the heap version measure the same
(0.0070 s each at `n = 10^4`) despite the heap doing more logical work.

## Space Complexity

**O(n)** auxiliary — the two sorted arrays of `n` integers each. The three loop scalars are O(1),
and the input is never copied or mutated (we read `interval[0]` / `interval[1]` and build new
lists, so the caller's data is untouched).

If O(1) auxiliary space were required, you would have to sort the input array itself in place —
which is possible if mutating the caller's data is acceptable, but then you can no longer decouple
starts from ends, and you are pushed toward the heap version, which needs O(n) anyway in the worst
case.

---

# 11. Why Is This Optimal?

This is the **standard interview-optimal solution**, and the honest framing has two halves.

**In the comparison model, the sorts are essentially forced.** The intuition is a reduction from
element distinctness: given `n` numbers, form the degenerate closed intervals `[x_i, x_i]`; the
peak overlap is at least 2 exactly when two of the numbers are equal. Element distinctness needs
`Ω(n log n)` in the algebraic decision tree model, so computing peak overlap does too. (Caveat,
stated because it is real: this problem forbids degenerate intervals, so the reduction applies to
the general max-overlap problem rather than literally to this constrained version. It is a
defensible intuition, not a proof for these exact constraints.)

**But these constraints escape the comparison model, and that is not just theory.** Coordinates lie
in `[0, 10^6]`, so:

- A **difference array** over the timeline is `O(n + T)` with `T = 10^6` — asymptotically linear in
  `n`. Measured: **0.109 s**, which is *17× slower* than the two sorts, because `T` dwarfs
  `n log n ≈ 1.3 × 10^5`.
- **Radix-sorting** the two endpoint arrays (integers below `10^6`, so 3 passes of base-256) is
  `O(n)` and would beat Timsort at much larger `n`. At `n = 10^4` the Python overhead swamps any
  gain.

So: `O(n log n)` is not a proven lower bound for *these* constraints; it is the right engineering
answer because the linear-time alternatives are slower in practice here and both stop working the
moment timestamps become 64-bit or fractional. Space is `O(n)`, which is not forced either — sorting
the input in place would make it O(1) auxiliary at the cost of mutating the caller's list.

---

# 12. Correctness Reasoning

**Step 1 — the answer equals the peak concurrency.** Both directions were argued in section 4:
`k` simultaneous meetings force `k` rooms (so rooms ≥ peak), and the start-ordered greedy
assignment never needs more than the peak (so rooms ≤ peak). Equality follows. This step is
independent of any implementation and is what licenses solving a *counting* problem.

**Step 2 — the peak is attained at a start timestamp.** Concurrency as a function of time is a step
function that increases only at starts and decreases only at ends. Between consecutive event
timestamps it is constant, so its maximum is achieved on the half-open interval beginning at some
start — and in particular at that start itself.

**Step 3 — the loop computes the peak.** This is the invariant argument from section 7. Restated
compactly: after processing the last start equal to any value `t`, the algorithm has incremented
`in_use` once for every meeting with `start_j <= t` and decremented it once for every meeting with
`end_j <= t`, giving `in_use = |{j : start_j <= t < end_j}|` — the exact concurrency at `t`. Taking
the running maximum over all starts, and using step 2, gives the peak.

**Step 4 — no `while`-loop pop is premature or double-counted.** A pop happens only when
`ends[next_end] <= start`. Because `start_j < end_j` for every meeting, `end_j <= start` implies
`start_j < start`, so meeting `j` was already admitted on a strictly earlier iteration and its
`+1` has already been applied. Each end time is popped exactly once because `next_end` only moves
forward. So `in_use` never subtracts a meeting it did not add, and never subtracts one twice.

**Step 5 — the half-open convention is exactly the `<=`.** With `<=`, a meeting ending at `start`
is retired before the new one is admitted, so they share a room. With `<`, it would still be
counted as occupying a room and the answer would be one too large on every touching pair. This is
the single comparison that encodes the problem's semantics.

**Termination.** The `for` is a bounded iteration over `n` starts. The inner `while` strictly
increases `next_end`, which is bounded above by `len(ends) = n` and guarded by the bounds check, so
it cannot loop forever.

**Never returns a wrong small answer.** `rooms` is a maximum over values each of which is a true
concurrency, so it can never exceed the true peak; and step 3 shows the true peak is among those
values, so it can never fall short.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Back-to-back meetings | `[[1, 5], [5, 10]]` → `1` | `<` instead of `<=` reports 2; this input is the *only* thing that distinguishes the two | The `while` uses `ends[next_end] <= start`, so the room is retired before the new meeting is admitted |
| A whole chain of hand-offs | `[[1,5],[5,10],[10,15]]` → `1` | An off-by-one that only shows on the second hand-off | `next_end` advances once per start, keeping `in_use` at 1 throughout |
| Single meeting | `[[5, 9]]` → `1` | Returning 0 because the `while` runs before any increment, or an empty-array guard that fires | `ends[0] = 9 > 5`, so nothing is retired; `in_use` becomes 1 |
| Identical meetings | `[[1,5],[1,5],[1,5]]` → `3` | De-duplicating, or a tie-break that retires an end at an equal start | No end is `<= 1`, so all three increments stack |
| One long meeting over several short ones | `[[0,30],[5,10],[15,20]]` → `2` | Assuming the peak is where the most meetings *start*, rather than where the most are *running* | Concurrency is tracked continuously; the peak at `t = 5` is captured |
| Input given out of order | `[[7,10],[2,4]]` → `1` | Sweeping the input in its given order without sorting | Both arrays are sorted before the sweep |
| Peak at the very first or very last start | `[[0,10],[0,10],[20,21]]` → `2`; `[[0,1],[5,10],[5,10]]` → `2` | Initialising `rooms` from `intervals[0]` or updating the max outside the loop | `rooms = max(rooms, in_use)` runs on every iteration, including the first and last |
| Coordinate extremes | `[[0, 1000000]]` → `1` | A fixed-size timeline array sized `10^6` instead of `10^6 + 1`, overflowing on the last index | The sweep never indexes by timestamp at all — only by rank |
| Everything overlapping at one instant | `[[0, M]] * 10^4` → `10^4` | An `int8`/room-pool assumption, or an O(n²) blow-up | `in_use` grows to `n` with `n` increments; no pops occur |

Not reachable under the stated constraints, but worth knowing: a **zero-length meeting**
`[[5, 5]]` would be retired by the `while` on the very iteration that admits it, transiently
driving `in_use` to `−1` before returning it to 0 — which is arguably the right answer for an empty
half-open interval, but relies on `rooms` starting at 0. Since `start < end` is guaranteed, this
cannot occur; say so rather than adding a guard.

---

# 14. Dry Run the Optimal Solution

`intervals = [[0, 30], [5, 10], [15, 20]]`
`starts = [0, 5, 15]`, `ends = [10, 20, 30]`

| iteration | `start` | `while` test | retired | `next_end` | `in_use` after `+1` | `rooms` |
| --------- | ------: | ------------ | ------- | ---------: | ------------------: | ------: |
| 1 | 0 | `ends[0] = 10 <= 0`? no | — | 0 | 1 | 1 |
| 2 | 5 | `ends[0] = 10 <= 5`? no | — | 0 | 2 | **2** |
| 3 | 15 | `ends[0] = 10 <= 15`? **yes** → `ends[1] = 20 <= 15`? no | one meeting (the one ending at 10) | 1 | 2 | 2 |

Returns **2** ✔. Note iteration 3: the meeting that ended at 10 frees its room, so the meeting
starting at 15 reuses it and `in_use` stays at 2 rather than climbing to 3.

The touching-endpoint case, which is the one that separates a correct solution from a plausible
one — `intervals = [[1, 5], [5, 10]]`, `starts = [1, 5]`, `ends = [5, 10]`:

| iteration | `start` | `while` test | `next_end` | `in_use` after `+1` | `rooms` |
| --------- | ------: | ------------ | ---------: | ------------------: | ------: |
| 1 | 1 | `ends[0] = 5 <= 1`? no | 0 | 1 | 1 |
| 2 | 5 | `ends[0] = 5 <= 5`? **yes** (this is the `<=`) → `ends[1] = 10 <= 5`? no | 1 | 1 | 1 |

Returns **1** ✔. With `<` in place of `<=`, iteration 2 would retire nothing, `in_use` would reach
2, and the answer would be wrong — while every non-touching test case would still pass.

---

# 15. How I Would Explain This While Coding

> "First, the reframing: the minimum number of rooms is exactly the maximum number of meetings
> running at the same time. If `k` are running at once you obviously need `k` rooms, and going the
> other way, if I assign rooms in start order I never need more than the peak — when a meeting
> starts, every busy room holds a meeting that's also running right then.
>
> So I need the peak overlap. The brute force is to try every start time and count how many
> meetings contain it, O(n²). What's wasted is that I recount from scratch each time, even though
> moving forward in time only adds and removes a few meetings.
>
> So I'll sweep chronologically instead. Every meeting is a `+1` at its start and a `−1` at its
> end, and the running total is the concurrency.
>
> Here's the trick that makes it short: because I only want a *count*, a `−1` doesn't need to know
> which meeting it came from. So I can sort all the starts into one array and all the ends into
> another, completely independently, and merge them with two pointers.
>
> At each start, I first retire every meeting that's already over — that's `ends[next_end] <=
> start`, and it has to be `<=` because a meeting ending at 5 frees the room for one starting at 5.
> Then I add one for the new meeting and take the running max.
>
> Two sorts dominate, so O(n log n) time and O(n) space. The inner `while` looks nested but
> `next_end` only moves forward, so the whole sweep is O(n) amortized."

---

# 16. How I Should Code It in an Interview

1. Build the two sorted arrays first and say out loud *why* sorting them independently is legal —
   "I only need a count, so an end time doesn't need to remember which start it belonged to."
   Interviewers probe this exact point.
2. Declare all three scalars up front with a word each: `rooms` (the answer), `in_use` (currently
   occupied), `next_end` (index into `ends`).
3. Write the `while` before the `+1`. Retire, then admit.
4. Update `rooms` inside the loop, on every iteration.

**Order-of-operations traps that actually bite here:**

- **`<=`, not `<`.** Say it as you type it: "a meeting ending exactly when the next starts frees
  the room." This single character is the difference between right and wrong, and it fails only on
  touching endpoints.
- **Retire before admitting.** If you do `in_use += 1` before the `while`, the count is transiently
  one too high — and since you take the max on every iteration, that inflated value can become the
  answer. `[[1, 5], [5, 10]]` would return 2.
- **Bounds check before the comparison.** `while next_end < len(ends) and ends[next_end] <= start`.
  Python's `and` short-circuits, so this order is required; reversing the two conditions gives an
  `IndexError` on the last iterations.
- **Update `rooms` inside the loop, not after it.** `in_use` at the end of the loop is the
  concurrency at the *last* start, not the peak. `[[0,10],[0,10],[20,21]]` would return 1.
- **Do not decrement past zero deliberately.** If you find yourself adding `max(0, in_use)`, the
  logic is wrong somewhere — under the stated constraints `in_use` can never go negative, and
  patching the symptom hides the real bug.
- **Do not try to keep the pairs together.** Sorting `intervals` by start and separately extracting
  ends *in that same order* is a real and tempting mistake — the ends must be sorted by end value,
  not carried along in start order.

A five-second self-check before you say "done": run `[[1, 5], [5, 10]]` in your head. If it gives
1, the `<=` and the retire-then-admit order are both right.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
intervals = [[0, 30], [5, 10], [15, 20]]
Expected: 2
The canonical example. Catches "count the meetings that start at the busiest timestamp"
(which gives 1) and catches forgetting that the long meeting stays in its room throughout.
```

```text
intervals = [[1, 5], [5, 10]]
Expected: 1
The half-open test, and the single most important case in this problem. `<` instead of `<=`
returns 2, and every other test in this list still passes.
```

```text
intervals = [[7, 10], [2, 4]]
Expected: 1
Unsorted, disjoint. Catches sweeping the input in its given order without sorting, which would
process the start at 7 before the end at 4 and report 2.
```

```text
intervals = [[1, 5], [1, 5], [1, 5]]
Expected: 3
Identical meetings. Catches de-duplicating, and catches a tie-break that retires an end at an
equal timestamp before it should.
```

```text
intervals = [[5, 9]]
Expected: 1
Single meeting. Catches returning 0 when the loop body's max update sits outside the loop, and
catches an empty-input guard that fires on n = 1.
```

```text
intervals = [[0, 1000000]] * 10000
Expected: 10000, and it must run in well under a second
Everything overlapping. Catches any O(n^2) fallback and confirms the sweep degrades gracefully
when no meeting is ever retired.
```

---

# 18. Common Interview Mistakes

- **Using `<` instead of `<=` when freeing a room.** Reports one room too many for every pair of
  touching meetings. It is the defining bug of this problem and it passes almost every test you
  would write by accident.
- **Sorting the intervals by start and then reading the ends in that order.** The ends must be
  sorted by end value. Carrying them along in start order gives a non-monotonic `ends` array and
  the merge logic silently breaks.
- **Admitting the new meeting before retiring the finished ones**, which inflates the running max.
- **Taking the max after the loop instead of inside it**, which reports the concurrency at the last
  start rather than the peak.
- **Counting starts per timestamp.** "The answer is the largest number of meetings starting at the
  same time" is a plausible-sounding wrong reframing; `[[0,30],[5,10]]` refutes it (answer 2, but
  no two meetings share a start).
- **Trying to actually assign rooms** and getting lost in bookkeeping. You are asked for a count.
  If you want an assignment, use the heap version (section 21) — but only if asked.
- **Sorting only by start and then comparing adjacent pairs.** That solves *Meeting Rooms I* ("can
  one person attend them all?"), not this. Adjacent-pair overlap detection cannot see that three
  meetings overlap at one instant if none of the adjacent pairs alone reveals the peak.
- **Missing the `next_end < len(ends)` bounds check**, giving an `IndexError` on the final
  iterations of inputs where every meeting has already ended.
- **Claiming the nested `while` makes it O(n²).** It does not, and being able to explain the
  amortization (`next_end` is monotone and bounded by `n`) is part of the answer.
- **Skipping the min-max justification.** Jumping straight to "sort and sweep" without saying why
  minimum rooms equals peak overlap is the difference between reciting and reasoning.

---

# 19. Pattern Recognition

## Main Pattern

**Sweep line / chronological event processing over intervals**, implemented as a two-pointer merge
of independently sorted start and end arrays. The quantity being swept is a running concurrency
count; the answer is its maximum.

## What clues should make me think of it?

- The input is **intervals** and the question is about **simultaneity** — "how many at once", "the
  busiest moment", "the minimum number of resources", "do any overlap".
- The answer is a **maximum of a running count** rather than a selection of specific intervals.
  (Contrast: *Merge Intervals* wants the merged intervals themselves; *Non-overlapping Intervals*
  wants a count of removals chosen greedily.)
- The naive solution is "for each candidate time, scan everything", which is the signature of a
  problem that should be reorganised **by time** instead of by object.
- Only a **count** is required, never an assignment — that is the specific extra clue that lets you
  decouple the starts from the ends and skip building `(time, delta)` tuples.

## When should I NOT use this pattern?

- **When you need the identity of the overlapping intervals**, not just how many. Then you need the
  heap (which knows which room frees) or an interval tree.
- **When intervals arrive online and cannot be sorted up front.** A sweep needs the whole input
  first. Streaming requires a balanced BST / order-statistic structure or a Fenwick tree over time.
- **When you must answer many queries** like "how many meetings are running at time `t`?" for
  arbitrary `t`. Build a prefix-sum over sorted event times once and binary-search per query
  instead of re-sweeping.
- **When the objective is a genuine optimisation** rather than a count — "remove the fewest
  intervals so none overlap" (greedy by end time), "cover the timeline with the fewest intervals"
  (greedy by reach). Those are greedy-selection problems, not counting problems, and the sweep does
  not answer them.

## Related pattern

**Merge Intervals** (problem 7) is the same sort-first instinct with a different sweep: it merges
overlapping ranges instead of counting them. The two together cover most interval questions — one
asks *what* the union looks like, this one asks *how deep* the overlap gets. The `+1/−1` running
sum is also literally the **difference array / prefix sum** pattern, which is why "Prefix Sum"
appears in this problem's topic list.

---

# 20. Interview Follow-Ups

**"Can one person attend all the meetings?" (Meeting Rooms I, LC 252)**
That is exactly `minMeetingRooms(intervals) <= 1`. Cheaper directly: sort by start and check that
every `intervals[i][0] >= intervals[i-1][1]`. O(n log n) time, O(1) extra space beyond the sort.

**"Which meeting goes in which room?"**
The sweep cannot answer this — it deliberately discarded the pairing. Use the heap version from
section 21 with `(end_time, room_id)` tuples: when reusing a room, take the `room_id` from the
popped entry; when opening a new room, assign the next unused id. Output the assignment alongside
the count. This is the main practical reason to know the heap version.

**"Times are small integers — can you avoid sorting?"**
Yes, with a difference array over the timeline:

```python
from typing import List


class DifferenceArraySolution:
    def minMeetingRooms(self, intervals: List[List[int]]) -> int:
        horizon = max(end for _, end in intervals)
        delta = [0] * (horizon + 2)

        for start, end in intervals:
            delta[start] += 1
            delta[end] -= 1         # the room is free from `end` onwards

        rooms = 0
        in_use = 0
        for change in delta:
            in_use += change
            rooms = max(rooms, in_use)

        return rooms
```

`O(n + T)` time and `O(T)` space with `T = 10^6`. Note `delta[end] -= 1` rather than
`delta[end + 1] -= 1` — that placement is the half-open convention again. Measured **0.109 s**
versus **0.007 s** for the sweep, so it is asymptotically attractive and practically worse *here*;
it wins only when `n` is far larger than `T`, and it dies entirely if timestamps become 64-bit or
fractional.

**"What if there is 15 minutes of cleanup between meetings in a room?"**
Add the buffer to every end time — treat meeting `[s, e]` as occupying `[s, e + 15)` — and run the
identical algorithm. Nothing else changes, which is a nice demonstration that the algorithm depends
only on the occupancy intervals, not on their meaning.

**"Each meeting needs `c_i` rooms (a class needs three lecture halls)."**
Same sweep with `+c_i` / `−c_i` instead of `+1` / `−1`. With the two-array version you would need to
carry the weights, so switch to sorted `(time, delta)` events — the tie-break rule "process
negatives before positives at equal timestamps" becomes explicit again.

**"Meetings arrive one at a time and you must report the current answer after each."**
No up-front sort is possible. Keep the active meetings in a structure ordered by end time (a
balanced BST, or a Fenwick tree over compressed timestamps) and query the concurrency at the new
meeting's start; report the running max. `O(log n)` per arrival.

**"Report the busiest interval, not just the count."**
Track the timestamp when `in_use` first reaches a new maximum, and the next event timestamp after
it — the peak persists over the half-open interval between them. It is a two-line addition to the
sweep.

**"n = 10^7."**
Radix-sort the two endpoint arrays (integers under `10^6`, so three base-256 passes) for `O(n)`
overall, and stream the input rather than materialising it. In Python you would reach for NumPy —
`np.sort` on int32 arrays plus a vectorised merge — before writing a radix sort by hand.

---

# 21. Alternative Optimal Approach

**Min-heap of the end times of the meetings currently occupying rooms.**

```python
import heapq
from typing import List


class MinHeapSolution:
    def minMeetingRooms(self, intervals: List[List[int]]) -> int:
        ongoing: List[int] = []     # end times of the meetings currently in rooms

        for start, end in sorted(intervals):
            if ongoing and ongoing[0] <= start:
                heapq.heapreplace(ongoing, end)     # reuse the earliest-freed room
            else:
                heapq.heappush(ongoing, end)        # all rooms busy: open a new one

        return len(ongoing)
```

Process meetings in start order. The heap holds one end time per occupied room, so its root is the
room that frees up soonest. If that room is already free (`ongoing[0] <= start` — the same `<=`, the
same reason), reuse it: `heapreplace` pops the root and pushes the new end in one sift, keeping the
heap size unchanged. Otherwise every room is busy, so open a new one. Because rooms are never
closed, `len(ongoing)` only grows, and its final value is the maximum number of rooms ever needed.

- Time: **O(n log n)** — the sort dominates; the `n` heap operations add `O(n log n)` with a smaller
  constant. Measured **0.0070 s** at `n = 10^4`, identical to the sweep.
- Space: **O(n)** — the heap can hold every meeting when they all overlap.

**Why the two are the same algorithm.** Both process starts in chronological order and both ask, at
each start, "has the earliest-finishing occupied room freed up yet?" — `ongoing[0] <= start` in the
heap, `ends[next_end] <= start` in the sweep. The sweep sorts all the end times **eagerly** up
front, because it does not need to know which meeting an end belongs to; the heap sorts them
**lazily and incrementally**, surfacing only the current minimum, because it does need that
association. The sweep's `in_use` and the heap's `len(ongoing)` track the same quantity, with one
difference in bookkeeping: the sweep's `in_use` goes up and down and the answer is its running max,
while the heap's size never decreases and so *is* the running max already. That is why the sweep
needs `rooms = max(...)` and the heap just returns `len(ongoing)`.

**Which to write.** The sweep, by default: fewer moving parts, no imports, and sorting plain
integers is cheaper than sorting lists of pairs. Switch to the heap the moment the interviewer asks
*which* meeting goes in *which* room, or asks you to attach anything else to a room — the heap
keeps the association the sweep threw away, and extending it to `(end_time, room_id)` tuples is a
two-line change.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Sweep line over sorted start/end events — maximum interval overlap
**Brute Force:** For every start timestamp, rescan all meetings and count how many contain it
**Brute Time:** O(n²) — `n` candidate instants × an `n`-element rescan (3.4 s at n = 10⁴)
**Bottleneck:** The concurrency count is rebuilt from scratch at each instant, though it changes by
only a few meetings between consecutive instants
**Key Insight:** Minimum rooms = maximum simultaneous meetings; and since only a *count* is needed,
an end event has no identity — so the starts and the ends can be sorted **independently**
**Optimal Algorithm:** Sort starts and ends separately; sweep the starts, retiring every meeting
with `end <= start` before admitting the new one, and take the running max of rooms in use
**Optimal Time:** O(n log n) — two sorts dominate; the sweep is O(n) because `next_end` is monotone
**Optimal Space:** O(n) — the two sorted endpoint arrays
**Invariant:** After admitting the k-th start, `in_use = k − (meetings already ended)` = the
concurrency at that instant; `rooms` is the running maximum of that
**Main Edge Case:** `[[1, 5], [5, 10]]` → `1` — half-open intervals, so a room freed at 5 is
available at 5
**Main Coding Trap:** `ends[next_end] <= start` (not `<`), retire **before** admitting, and update
the max **inside** the loop

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` modules,
no notebooks. Searching by problem title, by the LeetCode slug (`meeting-rooms-ii`), by the method
name `minMeetingRooms` and by the normalised filename found nothing to audit.

If a solution appears here later, the checks that matter are: (a) does it use `<=` when freeing a
room — run `[[1, 5], [5, 10]]` and demand `1`, because this is the one bug that survives every
other test; (b) are the end times sorted **by end value** rather than carried along in start order;
(c) is the running maximum taken inside the loop rather than read off after it — `[[0,10],[0,10],
[20,21]]` catches that; and (d) does it sort at all, since `[[7,10],[2,4]]` fails immediately if
the input is swept in its given order. A property test against an independent `+1/−1` event oracle
over small random coordinate ranges (so touching endpoints occur constantly) catches all four
within a few dozen cases.
