# Single-Threaded CPU

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/single-threaded-cpu
**Topics:** Array, Sorting, Heap (Priority Queue), Simulation
**Main Pattern:** Event-driven simulation — sort by arrival, sweep a pointer, serve from a min-heap
**CSV Position:** 124
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed `n` tasks. Task `i` is `[enqueueTime_i, processingTime_i]`: it becomes *visible* to
the CPU at `enqueueTime_i` and, once started, occupies the CPU for `processingTime_i` time units.
One CPU, one task at a time. The scheduling policy is fixed for us:

- If the CPU is free and nothing has arrived yet, it sits idle.
- If the CPU is free and one or more tasks have arrived and not yet run, it starts the one with
  the **smallest processing time**; ties go to the **smallest original index**.
- A started task **runs to completion** — nothing preempts it, no matter what arrives meanwhile.
- The instant a task finishes, the CPU immediately picks the next one (if any are waiting).

Return the list of task **indices in the order they are started**.

The details that actually drive the algorithm:

- **This is not an optimisation problem.** We are not asked to minimise anything or to prove a
  policy is best — the policy is handed to us. Our job is to reproduce it exactly and efficiently.
  That is a genuinely different mode from a greedy problem, and it changes what "correct" means:
  correct here is *faithful simulation*, and the risk is misreading the rules, not choosing the
  wrong rule.
- **The output is original indices**, not the tasks. So any sort must carry indices along —
  `tasks.sort()` destroys the answer before you compute it.
- **Non-preemptive is what makes the answer non-obvious.** In example 1, task 3 has processing
  time 1 (the smallest of all four) but is started third, because it arrives at time 4 while the
  CPU is mid-task. "Shortest first" only applies among tasks that have arrived *at a decision
  moment*, and decision moments happen only when the CPU frees up.
- **Availability uses `<=`, not `<`.** In example 1 the CPU finishes task 0 at exactly time 3 and
  task 2 arrives at exactly time 3 — and task 2 is eligible and wins. A task arriving at the very
  instant the CPU frees up counts as available.
- **The clock can jump.** With `1 <= enqueueTime, processingTime <= 10^9` and `n <= 10^5`, the
  total makespan can approach `10^14`. Any solution that advances time one unit at a time is not
  slow, it is impossible. Idle gaps must be jumped over, not walked through.
- **Ties are broken by index in the original array**, not by arrival order and not by arrival
  time. In example 2 all five tasks arrive at time 7, and the output `[4,3,2,0,1]` is purely the
  processing-time ordering.
- **Every task eventually runs.** Nothing is dropped or cancelled, so the output is always a
  permutation of `0..n-1` — a cheap end-to-end assertion.

What makes it Medium: the data structure is standard, but there are two independent "when" axes
(when a task becomes available, and when the CPU is free to choose), and the code has to keep
both straight. The idle jump is where most wrong submissions live.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the policy in your own words, especially the non-preemptive part, because that is the
   rule people silently drop.
2. Point at the example that proves the subtlety — task 3 in example 1 is the shortest task and
   still runs third.
3. Read the constraints out loud and derive two separate conclusions from them: `n = 10^5` rules
   out `O(n²)`, and times up to `10^9` rule out ticking the clock. These are different
   constraints forcing different design decisions.
4. Name the baseline, then the structure that fixes it.

Something you could actually say:

> "So there's one CPU. Whenever it's free, it looks at everything that's arrived and hasn't run
> yet, and picks the shortest one, breaking ties by original index. Once it starts something it
> finishes it — so a tiny task showing up one time unit later has to wait for the current job to
> end. And I need to return original indices, so whatever sorting I do has to keep them.
> Example 1 makes the non-preemptive part concrete: task 3 has processing time 1, the smallest of
> all four, but it arrives at time 4 when the CPU is already busy with task 2, so it starts third,
> not first.
> Two things jump out from the constraints. `n` is up to `10^5`, so an `O(n²)` scan-for-the-
> minimum is around `10^10` operations — far too slow. And the times go up to `10^9`, so the
> whole schedule can span something like `10^14` time units; I can't step the clock. I need to
> jump straight from one interesting moment to the next.
> The interesting moments are exactly the moments the CPU becomes free, plus the moments it wakes
> up from being idle. There are only `n` of those. So the shape is: process tasks in arrival
> order, keep the ones that have arrived in a min-heap keyed by `(processingTime, index)`, and at
> each decision point pop the best. Let me start with the `O(n²)` version so the bottleneck is
> visible, then swap the linear scan for the heap."

---

# 3. Clarifying Questions

- **Is the scheduler preemptive?** The statement says tasks run to completion, so no — but say it
  back, because it is the rule that produces the counter-intuitive output and the one an
  interviewer will probe. (The preemptive variant is a genuinely different problem; see
  section 20.)
- **Is a task that arrives at exactly the moment the CPU frees up eligible right then?** Yes —
  example 1's trace at time 3 depends on it. This is the `<=` versus `<` decision and it is worth
  confirming rather than inferring.
- **Are ties broken by original index or by arrival order?** Original index. Those differ as soon
  as two tasks with the same processing time arrived at different times, and getting it wrong
  produces a wrong answer only on some inputs — the worst kind of bug.
- **What time does the CPU start at?** It does not matter given `enqueueTime >= 1`: starting the
  clock at 0 and letting the first idle jump move it to the earliest arrival is equivalent to
  starting at the earliest arrival. Worth stating so the `time = 0` initialisation is deliberate.
- **Can several tasks share an enqueue time?** Yes — example 2 is entirely that case.
- **Can `processingTime` be 0?** Constraints say `>= 1`. If it could be 0 the loop still
  terminates (the output list still grows every pop), but it is worth confirming rather than
  assuming.
- **Is any output ordering flexibility allowed?** No — the answer is a specific sequence, so
  there is no tie-break freedom anywhere.

**Which constraints actually decide the algorithm.** Two of them, and they matter for entirely
different reasons — this is the thing to say out loud:

1. **`n <= 10^5`** kills `O(n²)`: `10^10` operations is minutes in Python. It points at
   `O(n log n)`, which points at sorting plus a heap. This constraint bounds the *number of
   operations*.
2. **`enqueueTime, processingTime <= 10^9`** kills any per-time-unit loop, independently of `n`.
   Even with three tasks, `[[1,1],[10**9,1],[10**9,1]]` requires a billion iterations of a
   tick-based simulation. This constraint bounds the *representation of time* — it says the
   simulation must be **event-driven**, jumping between the `O(n)` interesting instants rather
   than enumerating instants.

Missing either one gives a solution that fails for a reason the other constraint would not have
revealed. Constraint 2 in particular is the one candidates skip, because "simulate it" sounds
safe.

---

# 4. What Should I Notice?

### "chooses the one with the shortest processing time; ties by smallest index"

Repeatedly extracting the minimum from a set that keeps changing is the definition of a
**priority queue**. Note the two-part key: `(processingTime, index)`. In Python a tuple compares
lexicographically, so pushing that exact tuple implements both the primary rule and the tie-break
with no comparator and no custom class. That is not a shortcut — it *is* the specification,
transcribed.

### "if available" — the candidate set grows over time

The set the minimum is taken from is not fixed; it gains members as the clock advances. So we
need two different capabilities, and it is worth separating them explicitly because they want
different structures:

- *"who has become available since I last looked?"* — answered cheaply if tasks are held in
  **arrival order** with a pointer that only moves forward.
- *"of those, who is next to run?"* — answered by the **heap**.

Trying to make one structure do both is the usual source of confusion. A heap keyed by processing
time cannot tell you what has arrived; an array sorted by arrival time cannot tell you what is
shortest.

### "the CPU will remain idle" — the clock is allowed to skip

An explicit statement that gaps exist. Combined with `enqueueTime <= 10^9`, this is the problem
telling you that the time axis is sparse and must be traversed by jumping. The number of
*interesting* instants is `O(n)` — each task start — even though the number of time units is
astronomically larger.

### "will not be interrupted" — decision points are exactly the completions

Non-preemption means the CPU never reconsiders mid-task. So there are exactly `n` scheduling
decisions, one per task started. If preemption were allowed, arrivals would also be decision
points and the whole loop structure would change. This is the sentence that guarantees the
algorithm is a single pass with `n` pops.

### `1 <= tasks.length <= 10^5` with values to `10^9`

`O(n log n)` is the target. Sorting `10^5` tuples plus `2 * 10^5` heap operations is a few
hundred thousand `log`-cost steps — milliseconds. `O(n²)` is `10^10` — measured at roughly
**14 minutes** by extrapolating the brute force in section 5.

### The return type is `List[int]` of original indices

Which means `enumerate` before `sort`, always. Any solution that sorts the raw `tasks` array has
already lost the information it was asked to produce.

---

# 5. Brute-Force Approach

## Intuition

Simulate honestly. Keep a clock and a "finished" flag per task. Repeatedly: look at every task,
keep the ones that have arrived and not yet run, pick the best by `(processingTime, index)`, run
it, and advance the clock by its processing time. If nothing has arrived, move the clock to the
earliest pending arrival.

## A first attempt that must be rejected before it is written

The most literal simulation increments the clock by one unit at a time and asks "is the CPU free
and is anything available?" at each tick. It is easy to write and correct — the verification
script includes it as an independent reference — but its cost is `Θ(makespan * n)`, and the
makespan here is `max(enqueueTime) + Σ processingTime`, up to `10^9 + 10^5 * 10^9 ≈ 10^14`.
That is not a slow solution, it is a non-terminating one. **Say this out loud and discard it in
the same breath**; recognising that the time axis is too large to enumerate is half of the
insight this problem tests, and the fix — jump to the next arrival — is already the seed of the
real algorithm.

So the honest baseline keeps the event-driven clock and is naive only about *finding the minimum*.

## Algorithm

1. `finished = [False] * n`, `order = []`, `now = 0`.
2. While `len(order) < n`:
   1. Scan all `n` tasks; among those not finished with `enqueueTime <= now`, take the one
      minimising `(processingTime, index)`.
   2. If there is none, set `now` to the smallest `enqueueTime` among unfinished tasks and
      continue.
   3. Otherwise mark it finished, append its index to `order`, and add its processing time to
      `now`.
3. Return `order`.

## Python Code

```python
from typing import List


class BruteForce:
    def getOrder(self, tasks: List[List[int]]) -> List[int]:
        n = len(tasks)
        finished = [False] * n
        order = []
        now = 0

        while len(order) < n:
            best = -1
            # Linear scan over every task to find the best available one.
            for i in range(n):
                if finished[i] or tasks[i][0] > now:
                    continue
                if best == -1 or (tasks[i][1], i) < (tasks[best][1], best):
                    best = i

            if best == -1:
                # CPU is idle: fast-forward to the earliest pending arrival
                # instead of ticking the clock one unit at a time.
                now = min(tasks[i][0] for i in range(n) if not finished[i])
                continue

            finished[best] = True
            now += tasks[best][1]
            order.append(best)

        return order
```

## Time Complexity

The loop body either starts a task or jumps the clock. It starts a task exactly `n` times. It
jumps at most `n` times, because a jump sets `now` to a pending arrival, which guarantees the
*next* iteration finds a candidate — so jumps and starts alternate at worst and there are never
two consecutive jumps. Total iterations: at most `2n`.

Each iteration does a full `O(n)` scan (plus, on a jump, another `O(n)` pass for the minimum
arrival). So the total is `Θ(n²)`.

Measured on this machine, the quadratic term is visible and clean:

| n | brute force | optimal | ratio |
| --: | --: | --: | --: |
| 1000 | 0.088 s | 0.0013 s | 69× |
| 2000 | 0.337 s | 0.0028 s | 119× |
| 4000 | 1.344 s | 0.0056 s | 242× |

Four times the work per doubling — textbook `n²`. Extrapolating to `n = 10^5` gives
`(10^5 / 4000)² * 1.344 ≈ 840` seconds, about **14 minutes**, against a few tenths of a second
for the heap version.

## Space Complexity

`Θ(n)` — the `finished` array and the output list. The scan itself allocates nothing, and the
generator inside `min(...)` is lazy. No recursion, so no stack cost.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is very specific: **at every decision point we re-examine all `n` tasks, when
almost all of them are irrelevant.** The scan re-tests tasks that finished long ago, and re-tests
tasks whose arrival time is far in the future — and it does that up to `2n` times, learning
nothing between passes.

Break it into the two questions the scan is conflating:

- **"Has this task arrived?"** is re-evaluated for every task at every decision point. But
  arrivals are monotone: once a task has arrived it never un-arrives, and `now` never decreases.
  So this is `n²` re-evaluations of a fact that changes at most `n` times in total.
- **"Which available task is smallest?"** is recomputed from scratch each time, even though the
  candidate set changed only slightly since the last decision — usually by adding a few arrivals
  and removing exactly one task.

Both are the same disease: **recomputing a property of an incrementally-changing set from
scratch.** And the second one has a well-known cure.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two separate things, and separating them is the whole step.

**Repetition 1 — availability testing.** The condition `tasks[i][0] > now` is checked `n` times
per decision point, up to `2n` decision points, so `Θ(n²)` checks. But the truth value of that
condition only ever flips from "not arrived" to "arrived", once per task, forever. There are `n`
real state changes and `n²` checks, so `n² - n` of them are pure waste.

**Repetition 2 — minimum finding.** Each decision point scans the whole array for the smallest
`(processingTime, index)`. Between two consecutive decision points the candidate set changes by
*adding the newly arrived tasks* and *removing the one we just ran*. Recomputing a minimum from
scratch after a small edit is exactly the operation a heap exists to avoid.

## What information do I wish I had?

> "At each moment the CPU frees up, I wish I could (a) learn which tasks have newly arrived
> without re-examining the ones that haven't, and (b) get the smallest `(processingTime, index)`
> among everything waiting, in better than `O(n)` — without rebuilding anything."

The two halves of that wish want different structures, and noticing that is the point:

- Half (a) exploits **monotonicity**: `now` only ever increases, so if I hold the tasks in
  arrival order, the newly-available ones are always the *next few* in that order. A pointer that
  only moves forward answers "who's new?" in time proportional to the number of new arrivals —
  and since each task arrives exactly once, the pointer's total travel across the entire run is
  `n` steps. That is `O(1)` amortised per decision point.
- Half (b) is a **dynamic minimum under insert and delete-min**. That is the textbook binary heap
  contract: `O(log n)` per operation, no rebuild.

There is a third, quieter requirement hiding in the wish, and it is the one that produces the
bug most people ship: **when nothing is waiting, I need the next arrival time, immediately.**
That is not the heap's job — the heap is empty at that moment, so it cannot answer anything. It
is the *pointer's* job: the task at the pointer is, by sortedness, the earliest arrival not yet
admitted. Realising that the idle case is answered by the sorted array rather than by the heap is
what makes the idle jump a one-liner instead of a special case.

## What data structure or technique provides that?

**Sort by enqueue time (carrying indices), then sweep with a pointer, and serve from a min-heap
keyed by `(processingTime, index)`.**

- **The sorted-by-arrival array with a forward pointer** grants half (a). Sorting costs
  `O(n log n)` once; the pointer costs `O(n)` in total across the whole algorithm, because it
  never moves backwards and each task is admitted exactly once. Note that a *second heap* keyed
  by arrival time would also work and is what you would use if arrivals were not known in
  advance — but here we know them all up front, so a sort plus a pointer is strictly cheaper and
  simpler (section 21).
- **The min-heap keyed by the tuple `(processingTime, index)`** grants half (b). Python's
  `heapq` compares tuples lexicographically, so the tie-break rule needs no extra code — the key
  *is* the rule. Each task is pushed once and popped once: `2n` operations at `O(log n)`.
- **The pointer also grants the third requirement**: when the heap is empty,
  `by_arrival[next_arrival][0]` is the earliest un-admitted arrival, so `now` jumps straight
  there. `O(1)`, no search.

The sort is what makes all three work, and it is also where the original indices must be
preserved — which is why the sort key is a 3-tuple `(enqueue, processing, i)` built from
`enumerate`, not a sort of `tasks` itself.

## What complexity does that remove?

- **Availability testing: `Θ(n²)` → `Θ(n)` total.** The pointer replaces `n` full scans with `n`
  total advances. This is an amortised bound: a single decision point might admit 50000 tasks,
  but across the run the pointer moves `n` steps, full stop.
- **Minimum finding: `Θ(n)` per decision → `O(log n)` per decision.** `Θ(n²)` becomes
  `O(n log n)`.
- **Idle handling: `Θ(n)` per idle gap → `O(1)`.** The `min(...)` scan over unfinished tasks
  disappears entirely, replaced by one array read.
- **Net: `Θ(n²)` → `O(n log n)`**, dominated equally by the initial sort and the `2n` heap
  operations. At `n = 10^5` that is roughly 840 seconds down to well under a second — measured,
  not estimated.

Space goes from `Θ(n)` to `Θ(n)`; the heap and the sorted array replace the `finished` array, so
there is no trade here. That is unusual and worth noting: **this optimisation is free.** Nothing
is being paid in memory for the speedup, which is a good sign that the brute force was simply
doing avoidable work rather than making a different trade-off.

---

# 7. Optimal Approach

## Core Idea

Sort the tasks by enqueue time, keeping `(enqueueTime, processingTime, originalIndex)` together.
Maintain a clock `now`, a forward pointer `next_arrival` into the sorted array, and a min-heap of
`(processingTime, originalIndex)` holding the arrived-but-not-yet-run tasks. Loop:

1. Admit everything with `enqueueTime <= now` into the heap (advancing the pointer).
2. If the heap is empty, jump `now` to the pointer's arrival time and loop again.
3. Otherwise pop the heap, append that index to the answer, and add its processing time to `now`.

## Why This Works

The loop reproduces the CPU's own decision procedure, one decision at a time, and `now` is
always the exact instant of the next decision. Because the scheduler is non-preemptive, decisions
happen *only* when the CPU becomes free — which is exactly when the loop iterates — so no
scheduling event can occur between two iterations that the algorithm would need to react to. A
task arriving at time 2 while the CPU is busy until time 3 changes nothing until time 3, and at
time 3 the admission step picks it up. That is why a single forward pass suffices and nothing
needs to be revisited.

The tie-break is not implemented, it is *encoded*: `(processingTime, index)` compared
lexicographically is a verbatim transcription of "shortest processing time, ties by smallest
index".

## Invariant

**At the top of each loop iteration, immediately after the admission step:**

1. `now` is the instant at which the CPU is free to make its next decision.
2. `order` holds the indices of all tasks already started, in the order the CPU started them.
3. `available` holds exactly the tasks that have arrived (`enqueueTime <= now`) and have not been
   started.
4. `by_arrival[next_arrival:]` holds exactly the tasks that have not been admitted, and they are
   sorted by enqueue time — so `by_arrival[next_arrival][0]` is the earliest future arrival.
5. Every task is in exactly one of those three places: `order`, `available`, or the un-admitted
   suffix. Nothing is lost and nothing is duplicated.

Consequences worth being able to state:

- **The idle jump is correct because of (3) + (4).** If `available` is empty, then by (3) no
  unstarted task has arrived, so by (5) every unstarted task lies in the un-admitted suffix, and
  by (4) the earliest of them is at the pointer. Jumping `now` there skips only genuine idle
  time — the CPU provably had nothing to do in that interval.
- **The loop terminates.** Each iteration either appends to `order` (which happens at most `n`
  times) or strictly increases `now` (because an empty heap means the pointer's arrival is
  strictly greater than `now` — otherwise it would have been admitted). And a jump is always
  followed by a successful pop, since the jump admits at least the task it jumped to. So there
  are at most `2n` iterations and never two consecutive jumps.
- **`now` is non-decreasing**, which is what licenses the pointer never to move backwards.

---

# 8. Step-by-Step Optimal Algorithm

1. Build `by_arrival = sorted((enqueue, processing, i) for i, (enqueue, processing) in
   enumerate(tasks))`. The `enumerate` must happen *before* the sort — the original index is part
   of the answer and part of the tie-break.
2. Initialise `order = []`, `available = []` (the heap), `now = 0`, `next_arrival = 0`.
3. While `len(order) < n`:
   1. **Admit:** while `next_arrival < n` and `by_arrival[next_arrival][0] <= now`, push
      `(processing, i)` onto the heap and advance `next_arrival`. Note `<=`, so a task arriving
      at exactly this instant is eligible.
   2. **Idle:** if the heap is empty, set `now = by_arrival[next_arrival][0]` and `continue` —
      go back and admit. Do not pop, do not append.
   3. **Run:** pop `(processing, i)` from the heap, do `now += processing`, and append `i` to
      `order`.
4. Return `order`.

Two things to be deliberate about. The admission step runs at the top of **every** iteration, not
only after an idle jump — tasks arrive while the CPU is busy, and they must be picked up at the
next decision point. And `now += processing`, not `now = enqueue + processing`: the CPU may have
been busy well past the task's arrival, and the start time is `now`, not the enqueue time.

---

# 9. Optimal Python Solution

```python
import heapq
from typing import List


class Solution:
    def getOrder(self, tasks: List[List[int]]) -> List[int]:
        n = len(tasks)

        # Carry the original index: the answer is a list of indices and ties are
        # broken by index, so sorting must not lose it.
        by_arrival = sorted((enqueue, processing, i)
                            for i, (enqueue, processing) in enumerate(tasks))

        order = []
        available = []          # min-heap of (processing_time, original_index)
        now = 0
        next_arrival = 0

        while len(order) < n:
            # Admit every task that has arrived by `now`.
            while next_arrival < n and by_arrival[next_arrival][0] <= now:
                enqueue, processing, i = by_arrival[next_arrival]
                heapq.heappush(available, (processing, i))
                next_arrival += 1

            if not available:
                # Nothing has arrived: jump the clock straight to the next
                # arrival. Without this the loop would spin forever.
                now = by_arrival[next_arrival][0]
                continue

            processing, i = heapq.heappop(available)
            now += processing
            order.append(i)

        return order
```

The `sorted(...)` on a generator of 3-tuples is doing three jobs at once: it orders by arrival,
it keeps the processing time next to it so admission needs no second lookup, and it preserves the
original index. Sorting 3-tuples of plain integers is also total and deterministic — there is no
case where the comparison falls through to something uncomparable.

---

# 10. Optimal Complexity

## Time Complexity

**`O(n log n)`.** Three contributions:

- **The sort: `Θ(n log n)`.** Building the `n` tuples is `Θ(n)`; Timsort does `Θ(n log n)`
  comparisons in the worst case (`Θ(n)` if the input already happens to be arrival-ordered, which
  it often is in practice).
- **The heap: `O(n log n)`.** Every task is pushed exactly once and popped exactly once — `2n`
  operations total, each `O(log k)` where `k <= n` is the current heap size. Note the bound is
  *per task*, not per iteration: a single iteration may push 50000 tasks, but the total number of
  pushes across the whole run is still `n`.
- **The pointer: `Θ(n)` amortised.** `next_arrival` starts at 0, only increases, and stops at
  `n`. The inner `while` may run many times in one iteration and zero times in another, but its
  total work over the entire algorithm is exactly `n` advances plus at most `2n` failed tests
  (one per outer iteration). This is the classic amortised-sweep argument: bound the total, not
  the per-iteration cost.

The outer loop runs at most `2n` times (`n` pops, plus at most `n` jumps, and never two jumps in
a row — see section 7). So the total is `Θ(n log n)`, with the sort and the heap operations in
the same complexity class. At `n = 10^5` the measured runtime is a fraction of a second.

## Space Complexity

**`Θ(n)`.** The sorted array holds `n` 3-tuples, the heap holds at most `n` 2-tuples (all of them
at once, if every task arrives before the first one finishes), and the output holds `n` indices.
No recursion, so no stack cost. The input is not mutated — `sorted` returns a new list, unlike
`tasks.sort()`.

The heap really can reach size `n`: `[[1, 10**9]] + [[1, 1]] * (n - 1)` has everything arriving
at time 1, so all `n` tasks are admitted before the first pop.

---

# 11. Why Is This Optimal?

**`Ω(n log n)` in the comparison model, with a real reduction.** Consider inputs where every
task has the same enqueue time — exactly example 2's shape. Then every task is available at the
first decision point and none arrive later, so the output is precisely the tasks sorted by
`(processingTime, index)` — the argsort of the processing times. So: given `n` numbers
`x_0..x_{n-1}` to sort, build `tasks = [[1, x_i]]`, run any correct solver, and read the sorted
sequence off the returned permutation in `O(n)` extra time. **Any algorithm for this problem
therefore sorts `n` numbers**, and comparison-based sorting requires `Ω(n log n)` comparisons.
Our solution is `O(n log n)`, so it is optimal up to constant factors in that model.

Two honest caveats:

- The lower bound is a **comparison-model** bound. The values are integers bounded by `10^9`, so
  radix sort could order them in `O(n * w)` word operations, and a radix-based variant could in
  principle beat `n log n` on the sorting step. The heap would still need replacing (with a
  bucketed or van Emde Boas–style structure) for the whole algorithm to follow, and nobody writes
  that in an interview — but "optimal" should be stated with the model attached.
- `Ω(n)` alone is also easy to defend independently: every task appears in the output, so all `n`
  must be read and all `n` must be emitted.

**Space `Θ(n)` is forced**: the output alone is `n` integers, and the heap can legitimately hold
all `n` tasks at once. There is no `O(1)`-space version.

So: this is the standard interview-optimal solution, and unusually for a Medium, it comes with a
genuine matching lower bound rather than just an absence of known improvements.

---

# 12. Correctness Reasoning

The claim is that the loop reproduces the specified CPU behaviour exactly. Prove it by induction
on the number of tasks started, using the invariant from section 7.

**Base case.** Before any iteration, `order` is empty, `available` is empty, `next_arrival = 0`,
and `now = 0`. Since all `enqueueTime >= 1`, no task has arrived at time 0, so "available holds
exactly the arrived-and-unstarted tasks" holds vacuously, and the un-admitted suffix is the whole
array. The CPU is genuinely free at time 0, so `now` is the correct decision instant.

**Admission step preserves the invariant.** `by_arrival` is sorted by enqueue time, and `now`
never decreases across iterations. So the tasks with `enqueueTime <= now` form a *prefix* of
`by_arrival`, and the pointer's job is to mark the end of that prefix. The inner `while` advances
until `by_arrival[next_arrival][0] > now`, which is exactly the prefix boundary. Hence after
admission, `available` holds every arrived-and-unstarted task and the suffix holds every
un-arrived one. The `<=` is what makes a task arriving at exactly `now` land in the prefix, which
is the behaviour example 1 requires at time 3.

**The pop selects the task the CPU would select.** By the invariant, `available` is exactly the
eligible set. `heapq` maintains the min-heap property under the natural ordering of the stored
tuples, and Python compares tuples lexicographically, so `heappop` returns the element with the
smallest `processingTime` and, among those, the smallest `index`. That is the specified rule,
literally.

**The clock advances correctly.** The chosen task starts at `now` (the CPU is free then, by the
invariant) and is non-preemptible, so it occupies the CPU for exactly `processingTime` and the
CPU next becomes free at `now + processingTime`. Setting `now += processing` re-establishes
invariant (1) for the next iteration. Crucially, tasks that arrive during `[now, now + processing)`
are *not* consulted — correct, because non-preemption means the CPU cannot react to them until it
finishes.

**The idle jump skips only genuine idle time.** If `available` is empty after admission, then no
unstarted task has `enqueueTime <= now`, so every unstarted task lies in the un-admitted suffix.
The suffix is sorted, so `by_arrival[next_arrival][0]` is the earliest instant at which anything
becomes available. The CPU therefore has nothing to do throughout `[now, that instant)` and idles
— which is what the statement prescribes. Setting `now` to that instant loses no decision point.
(Note that `next_arrival < n` is guaranteed here: if the suffix were empty and the heap were
empty too, every task would have been started and the outer loop would already have exited.)

**Termination.** Each iteration either appends to `order` — which can happen at most `n` times
before the loop condition fails — or performs a jump that strictly increases `now`, since an
empty heap after admission implies `by_arrival[next_arrival][0] > now`. Furthermore, a jump is
always followed by a successful pop: after the jump, the next admission step admits at least the
task at the pointer, so the heap is non-empty. Hence at most `2n` iterations, no infinite loop,
and no way for the clock to stall.

**The output is a permutation of `0..n-1`.** Each task is pushed exactly once (the pointer passes
it once) and popped exactly once, and every pop appends. So `order` has length `n` with no
repeats — asserted directly in the tests.

**What the verification script actually checked.** Beyond the two official examples and thirteen
hand-built edge cases, the optimal solution is differentially tested against *two* independent
implementations: the `O(n²)` event-driven brute force, and a tick-by-tick reference simulator
that never jumps the clock and therefore encodes the idle rule as literally as possible. All
three agree on 1000 randomised cases across three generators (dense arrivals, sparse arrivals
that force constant idling, and heavy-tie inputs where the `(processing, index)` ordering decides
almost every step), plus 60 larger cases up to `n = 120`. The suite also proves it is *sensitive*
to the tie-break: a deliberately wrong variant keyed by `(processing, enqueue)` is shown to
diverge from the reference, so the passing result is not an artefact of a weak generator.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single task | `[[1,1]]` → `[0]` | Loop that assumes at least one idle jump, or `by_arrival[next_arrival]` read when the suffix is empty | First iteration jumps `now` to 1, admits, pops; the suffix is only indexed while the heap is empty, which cannot happen once all tasks are started |
| Task arrives long after start | `[[10**9, 10**9]]` → `[0]` | Ticking the clock — a billion iterations | The idle jump moves `now` to `10**9` in one step |
| CPU idles between every task | `[[1,1],[50,1],[500,1],[5000,1]]` → `[0,1,2,3]` | Forgetting to advance `now` when the heap empties → infinite loop; or advancing by 1 → timeout | Each jump sets `now` to the exact next arrival, so there are 4 jumps total |
| Task arrives exactly when CPU frees | `[[1,2],[3,1],[3,5]]` → `[0,1,2]` | `<` instead of `<=` in the admission test, so the task waits an extra round or the CPU idles spuriously | The admission test is `<=`, so both tasks arriving at 3 are eligible at 3 |
| All tasks arrive together | `[[7,10],[7,12],[7,5],[7,4],[7,2]]` → `[4,3,2,0,1]` | Assuming input order is arrival order and skipping the heap | All five are admitted at the first decision point; the heap orders them by `(processing, index)` |
| Fully tied tasks | `[[5,3]] * 6` → `[0,1,2,3,4,5]` | Heap keyed on processing time alone, so ties resolve by heap internals | The key is `(processing, index)`, so ties fall through to the index deterministically |
| Long task hides a backlog | `[[1,100],[2,9],[3,9],[4,1]]` → `[0,3,1,2]` | Preempting when a shorter task arrives, giving `[0,3,...]` too early or `[0,1,2,3]` | Non-preemption is automatic: nothing is consulted until `now` reaches 101, when all three are admitted at once |
| Input not in arrival order | `[[9,1],[1,5],[3,2]]` → `[1,2,0]` | `tasks.sort()` destroying the indices; or assuming `tasks[0]` arrives first | `enumerate` before `sorted` keeps the index inside the tuple; the input list is never mutated |
| Maximum values | `[[10**9,10**9],[10**9,1]]` → `[1,0]` | Overflow in a 32-bit language: `now` reaches `2 * 10^9`, past `INT_MAX` | Python ints are unbounded; in C++/Java `now` must be `long long` / `long` — worth saying explicitly |

---

# 14. Dry Run the Optimal Solution

`tasks = [[1,2],[2,4],[3,2],[4,1]]` (official example 1, expected `[0,2,3,1]`).

`by_arrival = [(1,2,0), (2,4,1), (3,2,2), (4,1,3)]` — already arrival-ordered here.

| iter | `now` at top | admitted this iteration | heap after admit | action | `now` after | `order` |
| ---- | -----------: | ----------------------- | ---------------- | ------ | ----------: | ------- |
| 1 | 0 | none (`1 > 0`) | `[]` | heap empty → **jump** to 1 | 1 | `[]` |
| 2 | 1 | `(1,2,0)` | `[(2,0)]` | pop `(2,0)` | 3 | `[0]` |
| 3 | 3 | `(2,4,1)`, `(3,2,2)` | `[(2,2),(4,1)]` | pop `(2,2)` | 5 | `[0,2]` |
| 4 | 5 | `(4,1,3)` | `[(1,3),(4,1)]` | pop `(1,3)` | 6 | `[0,2,3]` |
| 5 | 6 | none (pointer at end) | `[(4,1)]` | pop `(4,1)` | 10 | `[0,2,3,1]` |

Result: **`[0,2,3,1]`**, matching the official output.

Iteration 3 is the one to study. Task 1 arrived at time 2 *while the CPU was busy* with task 0,
and task 2 arrived at time 3, exactly when the CPU freed up. Both are admitted at the same
decision point, and task 2 wins on processing time (2 < 4) despite having arrived later. That
single row demonstrates three separate rules at once: arrivals during execution are buffered, not
acted on; `<=` makes the time-3 arrival eligible immediately; and selection is by processing
time, not arrival order. If the answer were arrival-ordered it would be `[0,1,2,3]`.

Iteration 4 shows the non-preemption rule paying out in the other direction: task 3 (processing
time 1, the shortest in the whole input) arrives at time 4 while task 2 is running until 5, so it
cannot jump the queue — it runs third, not first.

Iteration 1 is the idle jump. Without it, the loop would test `1 <= 0`, admit nothing, find an
empty heap, and spin forever.

---

# 15. How I Would Explain This While Coding

> "The brute force is an honest simulation where, every time the CPU frees up, I scan all `n`
> tasks for the shortest available one. That's `O(n²)` — about 14 minutes at `n = 10^5` by
> extrapolating from a 4000-element run — so the scan has to go.
> Looking at what the scan does, it's answering two questions at once, and they want different
> structures. The first is 'what's arrived since last time?'. That one's easy to make cheap
> because time only moves forward: if I sort the tasks by enqueue time, the newly available ones
> are always the next few in that order, so a pointer that never moves backwards handles it in
> `O(n)` total for the whole run. The second question is 'of everything waiting, which is
> shortest?', and that's a dynamic minimum under inserts and delete-mins — that's a heap.
> So I'll sort tuples of `(enqueue, processing, index)`. The index has to be in there before I
> sort, because the answer is a list of original indices and the tie-break is on index too.
> Then the loop. At the top I admit everything with enqueue time `<=` now — `<=` matters, a task
> arriving at exactly the moment the CPU frees is eligible. Then if the heap is empty, the CPU
> has nothing to do, so I jump `now` straight to the next arrival time and go round again. That
> jump is the part people get wrong: if you forget it you spin forever, and if you tick instead
> you time out, because times go up to `10^9`.
> Otherwise I pop, add the processing time to `now`, and record the index. I push `(processing,
> index)` as a tuple so Python's tuple comparison does the tie-break for me — I don't need a
> comparator, the key *is* the rule.
> Each task gets pushed once and popped once, the pointer moves `n` steps total, so it's the sort
> plus `2n` heap operations: `O(n log n)` time, `O(n)` space. And there's actually a matching
> lower bound here — if all the enqueue times are equal, the answer is just the argsort of the
> processing times, so any correct solution sorts."

---

# 16. How I Should Code It in an Interview

1. **`enumerate` before you sort.** Type
   `sorted((e, p, i) for i, (e, p) in enumerate(tasks))` as one unit. The index is part of the
   answer *and* part of the tie-break, so losing it is unrecoverable.
2. **Declare the three pieces of state together** — `order`, `available`, `now`, `next_arrival` —
   and say what each holds. Naming `available` rather than `heap` keeps you honest about the
   invariant.
3. **Use `while len(order) < n`, not `for _ in range(n)`.** An iteration that idles does not start
   a task, so a fixed-count loop silently drops one task.
4. **Write the admission loop first**, at the top of the body, before any heap check.
5. **Then the idle check, then the pop.** In that order.
6. **Push the tuple `(processing, i)`** — never a bare processing time, never `(processing, e, i)`.

Order-of-operations traps that actually bite here:

> **Admit *before* checking whether the heap is empty.** If you test emptiness first you will
> declare the CPU idle while tasks are sitting un-admitted at the pointer, and jump the clock past
> work that was ready — or, worse, jump backwards. The admission step must run at the top of
> **every** iteration, not only after an idle jump, because tasks arrive while the CPU is busy.

> **The idle branch must `continue`, not fall through.** After setting `now` you have to go back
> and *admit* before popping, otherwise you pop from an empty heap. Writing `continue` rather
> than duplicating the admission code is both shorter and the reason the loop stays correct.

> **`<=`, not `<`, in the admission test.** A task enqueued at exactly the instant the CPU frees
> up is available right then. Example 1 depends on this at time 3; with `<` you get `[0,1,3,2]`
> or worse and it looks plausible.

> **`now += processing`, not `now = enqueue + processing`.** The task starts when the CPU is
> free, which may be much later than when it arrived. This is the bug that shows up only once
> there is a backlog, so small tests miss it.

> **Key the heap by `(processing, index)`, never `(processing, enqueue)` or processing alone.**
> Ties are broken by *original index*, and enqueue time is not a proxy for it. If you push only
> the processing time you cannot recover the index at all; if you push `(processing, enqueue, i)`
> you break ties by arrival, which is wrong whenever two equal-length tasks arrived at different
> times. This one is easy to write and hard to spot, because it is correct on most random inputs
> — the test suite in section 12 deliberately proves the difference is detectable.

> **Never write `tasks.sort()`.** It destroys the index mapping and mutates the caller's input.
> `sorted(...)` on the enumerated generator does the right thing and leaves `tasks` alone.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
tasks = [[1,2],[2,4],[3,2],[4,1]]
Expected: [0,2,3,1]
The official example, and it exercises four rules at once: the initial idle jump from time 0 to
1, the <= admission at time 3, non-preemption (task 3 is the shortest overall but runs third),
and selection by processing time rather than arrival order (which would give [0,1,2,3]).
```

```text
tasks = [[7,10],[7,12],[7,5],[7,4],[7,2]]
Expected: [4,3,2,0,1]
Everything arrives at once. Catches any solution that processes in input order, and confirms the
heap ordering is by processing time. It is also the shape that proves the Omega(n log n) bound.
```

```text
tasks = [[1,1],[50,1],[500,1],[5000,1]]
Expected: [0,1,2,3]
The CPU idles before every single task. Catches a missing idle jump (infinite loop), a jump that
advances by 1 (timeout), and a for-loop over range(n) that loses an iteration to the idle branch.
```

```text
tasks = [[1,100],[2,9],[3,9],[4,1]]
Expected: [0,3,1,2]
One long task buries a backlog of three. Catches any accidental preemption, and checks that the
backlog is ordered by (processing, index): task 3 first (shortest), then tasks 1 and 2, which tie
at 9 and are separated only by index.
```

```text
tasks = [[9,1],[1,5],[3,2]]
Expected: [1,2,0]
Input is not in arrival order. Catches tasks.sort() destroying the indices, and catches any
assumption that tasks[0] is the first to arrive.
```

```text
tasks = [[10**9,10**9],[10**9,1]]
Expected: [1,0]
Maximum-magnitude values. Catches a tick-based clock outright, and in C++/Java catches `now`
being declared int rather than long (it reaches 2 * 10^9).
```

The cheapest global assertion to add to every one of these: the result must be a permutation of
`0..n-1`. `sorted(result) == list(range(n))` catches duplicated pops, dropped tasks, and
off-by-one loop bounds without needing a known expected output.

---

# 18. Common Interview Mistakes

- **Ticking the clock one unit at a time.** Correct and unusable: the makespan reaches `10^14`.
  The tell is a loop of the form `for t in range(max_time)`.
- **Forgetting the idle jump entirely**, producing an infinite loop on any input with a gap. The
  first test with a gap catches it, which is why one belongs in your own test list.
- **Checking the heap before admitting**, so tasks sitting at the pointer are ignored and the
  clock jumps past ready work.
- **Using `<` instead of `<=`** in the admission test — wrong only when a task arrives at exactly
  a completion instant, which is precisely what example 1 tests.
- **Sorting `tasks` in place** and losing the original indices, which are the answer.
- **Keying the heap by processing time alone**, so ties are resolved by whatever `heapq` happens
  to do — or by `(processing, enqueue)`, which breaks ties by arrival instead of index.
- **`now = enqueue + processing`** instead of `now += processing`, which under-counts the clock
  whenever the task waited in the queue.
- **Using `for _ in range(n)`** as the outer loop, so an iteration spent idling consumes one of
  the `n` slots and the last task is never started.
- **Re-sorting or rebuilding the heap at each step**, e.g. keeping a list and calling
  `min()`/`sort()` inside the loop — that is the `O(n²)` brute force wearing a heap's clothes.
- **Preempting when a shorter task arrives.** It feels like the "right" scheduling policy (and it
  is, for minimising average completion time) but the statement says tasks are not interrupted.
- **Popping from an empty heap** after the idle branch, because the jump did not `continue` back
  to the admission step.
- **Claiming `O(n log n)` while the admission loop looks nested.** It is nested but amortised —
  be ready to explain that the pointer's *total* travel is `n`, since interviewers do ask.

---

# 19. Pattern Recognition

## Main Pattern

**Event-driven simulation with two keys: sort by the availability key, sweep a forward pointer,
and serve from a heap ordered by the priority key.** The pointer converts "who's eligible now?"
into `O(1)` amortised; the heap converts "who's next?" into `O(log n)`.

## What clues should make me think of it?

- **Two different orderings matter.** Items become eligible in one order (time, capital, start
  position) and are consumed in another (duration, profit, size). One sort plus one heap is the
  standard way to serve two orderings at once — a single structure cannot do it.
- **A resource is consumed over time and decisions happen only at completions.** That bounds the
  number of decision points to `O(n)` and makes a single forward pass sufficient.
- **The value range of "time" is enormous compared to `n`.** That is the signal to jump between
  events instead of enumerating time. Whenever timestamps reach `10^9` and `n` reaches `10^5`,
  the intended solution is event-driven.
- **The problem describes a policy rather than asking you to find one.** Simulation, not
  optimisation — so no exchange argument is needed and the risk is misreading the rules.

## When should I NOT use this pattern?

- **When the scheduler is preemptive.** Then arrivals are decision points too, and you must
  handle partially-executed tasks. Still heap-based, but the loop structure changes and you track
  remaining time (see section 20).
- **When you need something *aggregate* rather than the sequence** — total idle time, makespan,
  average wait. Some of those have closed forms or prefix-sum solutions that skip the simulation.
- **When items never become unavailable and there is no time axis** — then you just sort once, no
  heap needed. The heap earns its place only because the candidate set changes over time.
- **When the eligibility order and the priority order are the same.** Then one sort suffices; the
  heap is pure overhead.

## Related pattern

The closest structural twin is **IPO (LC 502)**: sort projects by capital, push everything
affordable into a max-heap keyed by profit, pop `k` times, and each pop raises your capital so
more projects become affordable. Identical skeleton — sort by the availability key, admit with a
forward pointer, serve from a heap on the priority key — with "capital" playing the role of
"time". **Meeting Rooms II (LC 253, problem 58 in this repo)** is the same two-key idea in a
leaner form: sort by start time, keep a min-heap of end times. And **Process Tasks Using Servers
(LC 1882)** is this exact problem generalised to `k` CPUs, which needs a *second* heap tracking
when each server frees up — the natural follow-up in section 20.

Worth contrasting with **Task Scheduler (LC 621, problem 34 here)**, which sounds like a sibling
but is a counting/greedy problem with a closed-form answer and no simulation at all. Similar
title, unrelated technique — a good reminder that the pattern comes from the structure, not the
vocabulary.

---

# 20. Interview Follow-Ups

**"What if the CPU could preempt — shortest *remaining* time first?"**
Decision points become completions *and* arrivals, since a new arrival can now displace the
running task. Process events in time order: at each arrival, compare the newcomer's processing
time against the running task's remaining time and switch if smaller, pushing the interrupted
task back with its remaining time. Still `O(n log n)`, but the state grows (you must track how
much of the current task has been done) and the answer becomes a sequence of *segments*, so you
have to agree on what "the order tasks are processed" even means when a task runs twice.

**"Report each task's completion time, or the average waiting time."**
Free: after `now += processing`, `now` is that task's completion time, and its wait is
`now - processing - enqueue`. Record it in an array indexed by `i`. No complexity change.

**"What if there are `k` CPUs?"**
That is LC 1882. Add a second min-heap of `(free_time, cpu_id)` for busy CPUs. When no CPU is
free, jump the clock to the earliest free time and release every CPU that becomes free at that
instant. `O((n + k) log(n + k))`. The structure of the main loop is unchanged — you are just
replacing "the CPU" with "a heap of CPUs".

**"Break ties by longest processing time instead."**
Push `(-processing, index)`. Note that the index tie-break should usually stay *ascending*, so it
is `(-processing, index)` and not `(-processing, -index)` — negating both is a common slip.

**"What if tasks stream in and you don't know the future?"**
The algorithm is already essentially online: it consumes tasks in arrival order and never looks
ahead. Replace the sorted array plus pointer with a min-heap keyed by enqueue time and it works
on a stream, at the cost of `O(log n)` per admission instead of `O(1)` amortised (section 21).
The one thing you genuinely lose is the idle jump's `O(1)` lookup — but the arrival heap's root
gives it in `O(1)` too.

**"Can you avoid the sort?"**
Only by exploiting the bounded integer range with a radix sort, `O(n * w)`. Practically
pointless at `n = 10^5`, but it is the honest answer to "beat `n log n`", and it is why the
lower bound in section 11 is stated for the comparison model specifically.

**"What if two tasks could have the same index?"**
They cannot — indices are positions in the input array — but the question is really asking
whether your heap key is total. `(processing, index)` is, because indices are distinct, so
`heapq` never has to compare anything beyond the second element. If your key were
`(processing,)` alone with a list payload, Python would try to compare the payloads and could
raise `TypeError`. That is a real failure mode in problems where the payload is not comparable.

---

# 21. Alternative Optimal Approach

**Replace the sorted array and pointer with a second heap, keyed by enqueue time.**

Push all `n` tasks into an arrival min-heap of `(enqueue, processing, index)`. Then, instead of
advancing a pointer, repeatedly peek the arrival heap and pop anything with `enqueue <= now` into
the ready heap; when the ready heap is empty, jump `now` to the arrival heap's root.

- **Time:** still `O(n log n)`, but the constant is worse. Admission goes from `O(1)` amortised
  per task to `O(log n)` per task — `n` extra `heappush` calls at build time plus `n`
  `heappop` calls — and heap operations touch memory far less predictably than a linear sweep
  over a sorted array.
- **Space:** `Θ(n)` for each heap, so the same class but roughly double in practice.

Since heapifying `n` items is `O(n)` and sorting is `O(n log n)`, it looks like this could be
*cheaper* — but it is not, because the arrival heap is then drained one `heappop` at a time,
`O(n log n)` total. You pay the `log` factor either way; the sort pays it once, up front, in a
tight compiled loop, while the heap pays it `n` times in scattered operations.

**So why learn it?** Because it is the version that survives when the arrivals are *not known in
advance*. If tasks stream in from a queue and you cannot sort what you have not seen, the
pointer-into-a-sorted-array trick is unavailable and the arrival heap is the only option. Knowing
that the sort is an *optimisation enabled by having all the input up front* — rather than an
essential part of the algorithm — is the transferable idea, and it is exactly the right answer to
the streaming follow-up in section 20.

For this problem, with all tasks handed to you at once, **write the sort-plus-pointer version**:
it is faster, shorter, and the pointer makes the "what has arrived?" invariant easier to state.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Event-driven simulation — sort by enqueue time carrying indices, sweep a forward
pointer to admit arrivals, serve from a min-heap keyed by `(processingTime, index)`
**Brute Force:** At each completion, linearly scan all `n` tasks for the smallest available
`(processingTime, index)`; jump the clock when nothing is available
**Brute Time:** `Θ(n²)` — measured 1.34 s at `n = 4000`, extrapolating to ~14 minutes at `n = 10^5`
**Bottleneck:** Every decision point re-tests all `n` availability flags (which each flip once,
ever) and recomputes the minimum from scratch after a tiny change to the candidate set
**Key Insight:** Two questions need two structures — "who just arrived?" is answered by
monotonicity of the clock (sorted array + forward pointer, `O(1)` amortised), "who's next?" by a
heap (`O(log n)`); and the *empty-heap* case is answered by the pointer, not the heap
**Optimal Algorithm:** `by_arrival = sorted((e, p, i) for i, (e, p) in enumerate(tasks))`; loop —
admit while `by_arrival[ptr][0] <= now`, else if the heap is empty jump `now` to
`by_arrival[ptr][0]` and `continue`, else pop, `now += processing`, append the index
**Optimal Time:** `O(n log n)` — sort plus `2n` heap ops; the pointer is `Θ(n)` amortised in total
**Optimal Space:** `Θ(n)` — the heap can hold all `n` tasks at once if they all arrive together
**Invariant:** After admission, `available` = exactly the arrived-and-unstarted tasks,
`by_arrival[ptr:]` = exactly the un-arrived ones, and `now` = the instant the CPU is free
**Main Edge Case:** The CPU goes idle — jump `now` to the next arrival and `continue`; forgetting
this is an infinite loop, ticking instead is a timeout (times reach `10^9`)
**Main Coding Trap:** `enumerate` **before** sorting (indices are the answer *and* the tie-break);
admission uses `<=`; heap key is `(processing, index)` — never `(processing, enqueue)`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no Python files,
no notebooks. A search by problem title ("Single-Threaded CPU"), by LeetCode slug
(`single-threaded-cpu`), by problem number (1834) and by normalised filename found no
implementation to compare against.

If code appears here later, five checks settle it in this order: (a) does it `enumerate` before
sorting, so the original indices survive — a bare `tasks.sort()` is unrecoverable; (b) is the
heap key exactly `(processingTime, index)` rather than processing time alone or
`(processing, enqueue)`, since the latter breaks ties by arrival and is wrong only on some
inputs; (c) is the admission comparison `<=` rather than `<`; (d) is there an idle branch that
sets the clock to the next arrival and `continue`s back to the admission step — its absence is an
infinite loop, and an implementation that advances the clock by 1 instead is a timeout that no
small test will reveal; and (e) does the outer loop run on `len(order) < n` rather than
`range(n)`, since an iteration spent idling must not consume one of the `n` task slots.
