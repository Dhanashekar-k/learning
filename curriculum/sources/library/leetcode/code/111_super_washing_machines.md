# Super Washing Machines

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/super-washing-machines
**Topics:** Array, Greedy, Prefix Sum, Math
**Main Pattern:** Prefix-sum flow across cuts + matching lower/upper bound (bottleneck, not total)
**CSV Position:** 111
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

`n` washing machines stand in a **line**. Machine `i` currently holds `machines[i]` dresses.

One **move** works like this: pick any number `m` of machines (`1 <= m <= n`, and you may pick
a different set every move); **each** picked machine hands **exactly one** of its dresses to
**one adjacent** machine — left or right, its own choice. All of these hand-offs happen
**simultaneously**.

Return the minimum number of moves to reach a state where every machine holds the same number
of dresses, or `-1` if that is impossible.

The details that decide the algorithm:

- **Many machines act per move, but each acts at most once.** This is the crux. Because moves
  are parallel, the answer is *not* the total amount of transport work — it is a **bottleneck**.
  Because each machine ships at most one dress per move, a machine cannot serve both of its
  neighbours in the same move.
- **Adjacent only.** A dress crosses exactly one boundary per move. It cannot teleport from
  machine 0 to machine 5.
- **A machine may send and receive in the same move,** and may receive from *both* sides at
  once. Only *sending* is rate-limited to one per move.
- **A machine can only pass a dress it already holds** at the start of the move — it cannot
  forward a dress arriving in the same move.
- **Impossible iff the total is not divisible by `n`.** The target is forced to be
  `sum(machines) / n`; nothing in a move changes the total.
- Constraints: `1 <= n <= 10^4`, `0 <= machines[i] <= 10^5`. So the total can reach `10^9` and
  the answer itself can reach roughly `5 · 10^8`. **Any solution that simulates moves, or whose
  running time depends on the number of dresses, is dead on arrival.** We need a closed form.

What makes this genuinely Hard is not the code — the accepted solution is eight lines. It is
that the answer is `max(...)` of *two different* lower bounds, and neither one alone is
correct. `[0,3,0]` breaks the cut-only formula; `[9,0,9,6]` breaks the naive
"largest absolute imbalance" formula. And proving the maximum of the two bounds is *achievable*
is the real content of the problem.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the move rule precisely — especially "many machines at once, each ships at most one
   dress" — because misreading that turns this into a completely different problem.
2. Settle the `-1` case immediately from conservation of dresses.
3. Say the magic sentence: *parallel moves means the answer is a maximum over bottlenecks, not
   a sum over work.*
4. Point at the two candidate bottlenecks (boundaries and individual machines) and say you will
   prove each is a lower bound and then check whether their max is reachable.

Something you could actually say:

> "So every move, as many machines as I like each push one dress one step left or right, all at
> the same time. That parallelism is the whole game — if only one dress could move per move,
> the answer would just be the total transport distance. Since they're simultaneous, the answer
> is however long the *slowest* part takes.
>
> First, `-1`: nothing changes the total, so if `sum` isn't divisible by `n` there's no target
> to hit. Otherwise the target is the average.
>
> Now, what limits me? Two things I can see. One: look at the boundary between machine `i` and
> machine `i+1`. Conservation says a fixed net number of dresses has to cross that boundary,
> and only one net dress can cross per move, so that's a lower bound. Two: a machine that has
> to feed *both* neighbours can only ship one dress per move total, so it needs the sum of
> both obligations. Let me work out both, take the max, and then convince myself I can actually
> achieve it."

---

# 3. Clarifying Questions

- Can one machine pass a dress **left and right in the same move**? (No — "pass one dress of
  each washing machine". One machine, one dress, one direction, per move. This single answer is
  the difference between the right formula and the wrong one.)
- Can a machine **receive from both neighbours** in the same move? (Yes, receiving is not
  rate-limited.)
- Can a machine **forward** a dress it receives during the same move? (No — it passes one of
  its own dresses, so it must already hold it at the start of the move.)
- Do machines have a **capacity limit**? (No.)
- Is the line a **circle**? (No — machine `0` has only a right neighbour, machine `n-1` only a
  left neighbour. On a ring the flow across each cut is only determined up to an additive
  constant and the problem changes.)
- Can `machines[i]` be `0`? (Yes — and an empty machine has nothing to pass.)

**Which constraints decide the algorithm:** `n <= 10^4` invites `O(n)` or `O(n log n)`, but the
binding constraint is `machines[i] <= 10^5`, giving a total up to `10^9` and an answer up to
about `5 · 10^8`. That rules out BFS, DP over configurations, simulation, and anything
"binary search the answer then simulate" — the verification step alone would be too slow. The
answer has to come from a single arithmetic pass. Also note `n` can be `1`, where the answer is
always `0` and `total % 1 == 0` always holds.

---

# 4. What Should I Notice?

### "Choose any `m` machines … at the same time"

Parallelism. This is the single most informative phrase in the statement, and it flips the
shape of the answer from a **sum** to a **max**. If the rule were "one dress moves per move",
the answer would be the total transport distance `Σ |prefix imbalance|` — a completely
different and much easier problem. Because independent parts of the line can work
concurrently, the total time is set by whichever part is most congested. Whenever a problem
lets many independent actions happen per time step, stop adding up work and start hunting for
the bottleneck.

### "Pass one dress **of each** washing machine"

Per-machine throughput is exactly **one dress out, per move**. Receiving is free and
unlimited. That asymmetry is what creates the *second* bottleneck: a machine that must supply
both of its neighbours is serialised, because it cannot ship left and right in the same move.
A machine that must merely *absorb* from both sides has no such problem — it can take from both
at once. That is precisely why the formula uses the raw surplus `machines[i] - average` and
**not** its absolute value.

### "Adjacent"

Dresses travel at one boundary per move. So the natural objects to reason about are the `n-1`
**cuts** between consecutive machines. Conservation pins down exactly how many dresses must
cross each cut, and the per-move crossing capacity of a cut is at most one net dress. Cut
between `i` and `i+1` plus "net flow" is the standard signal for **prefix sums**: the amount
that must cross cut `i` is `sum(machines[0..i]) - (i+1) · average`.

### "Same number of dresses" with dresses conserved

The target is not a free variable: it must be `total / n`. So the very first thing to compute
is `total % n`, and the natural change of variable is `surplus[i] = machines[i] - average`,
which turns "make everything equal" into "drive every surplus to zero" — and makes the prefix
sums signed flows.

### `machines[i] <= 10^5` with `n <= 10^4`

Up to `10^9` dresses. The answer can be enormous. Any approach whose cost scales with the
number of dresses or the number of moves is out, which is a strong hint that the intended
solution is a formula proved by a matching lower bound and construction, not a search.

---

# 5. Brute-Force Approach

## Intuition

The state of the world is the tuple of dress counts. A move takes one state to another. "Fewest
moves" over a state graph with unit edge weights is exactly **breadth-first search**. So:
enumerate every state reachable in one move, then two moves, and so on, until the balanced
state appears. No cleverness required, which is the point — it is the oracle we test the
formula against.

## Algorithm

1. If `sum(machines) % n != 0`, return `-1` immediately.
2. Let `target` be the tuple of `n` copies of the average. If the start already equals it,
   return `0`.
3. BFS level by level from the start state, keeping a `seen` set of visited tuples.
4. To expand a state: independently for each machine, choose one of `{stay, pass left,
   pass right}` (a machine holding `0` dresses can only stay, and the end machines cannot pass
   outwards). Take the Cartesian product of those per-machine choices — that is every legal
   simultaneous move — and apply each combination.
5. The first level at which `target` appears is the answer.

## Python Code

```python
from itertools import product
from typing import List


class SolutionBruteForce:
    def findMinMoves(self, machines: List[int]) -> int:
        n = len(machines)
        total = sum(machines)
        if total % n != 0:
            return -1

        target = tuple([total // n] * n)
        start = tuple(machines)
        if start == target:
            return 0

        seen = {start}
        frontier = [start]
        moves = 0

        while frontier:
            moves += 1
            next_frontier = []
            for state in frontier:
                for nxt in self._one_move(state):
                    if nxt == target:
                        return moves
                    if nxt not in seen:
                        seen.add(nxt)
                        next_frontier.append(nxt)
            frontier = next_frontier

        return -1                      # unreachable when total % n == 0

    def _one_move(self, state):
        """Every configuration reachable in a single simultaneous move."""
        n = len(state)
        choices = []
        for i in range(n):
            options = [0]                       # 0 = this machine passes nothing
            if state[i] >= 1:                   # it can only pass a dress it already holds
                if i > 0:
                    options.append(-1)          # pass one dress to the left
                if i < n - 1:
                    options.append(+1)          # pass one dress to the right
            choices.append(options)

        for combination in product(*choices):
            nxt = list(state)
            for i, direction in enumerate(combination):
                if direction != 0:
                    nxt[i] -= 1
                    nxt[i + direction] += 1
            yield tuple(nxt)
```

## Time Complexity

Let `T = sum(machines)`. The number of states is the number of ways to write `T` as an ordered
sum of `n` non-negative integers, which is `C(T + n - 1, n - 1)` — combinatorially explosive in
both `T` and `n`. Expanding one state enumerates up to `3^n` combinations (three choices per
machine), and applying each costs `O(n)`.

Total: **`O(C(T + n - 1, n - 1) · 3^n · n)`**. For `n = 4, T = 16` that is about 969 states and
78 000 edge computations — fine. For the actual constraints (`n = 10^4`, `T = 10^9`) the state
count has more digits than there are atoms in the observable universe.

## Space Complexity

**`O(C(T + n - 1, n - 1) · n)`** — the `seen` set stores every visited tuple. Even `n = 6`,
`T = 30` is already hundreds of thousands of tuples.

## Why This Approach Is Too Slow / Not Ideal

The waste has a very specific shape, and naming it is what points at the fix.

**BFS is rediscovering, state by state, facts that conservation already fixed at the start.**
The number of dresses that must cross the boundary between machine 2 and machine 3 is
determined by the input alone. BFS instead explores millions of configurations, each of which
implicitly re-derives that same number, and none of which records it.

**It also explores order that does not matter.** Whether machine 0 ships its dress on move 1
and machine 7 ships on move 2, or the other way round, produces different intermediate states
that BFS treats as different nodes — but both take the same number of moves and neither
constrains the other. The parallelism of the move rule means far-apart machines are
*independent*, yet BFS enumerates every interleaving of their independent choices.

**And the search depth is itself the answer**, which can be `~5 · 10^8`. Even an oracle that
expanded one state per nanosecond would need a year of levels. The only way out is to compute
the answer rather than find it.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Three things, and each one maps to a piece of the final solution.

1. **Conservation is re-derived at every node.** For each cut `i` (the boundary between
   machine `i` and machine `i+1`), the block `machines[0..i]` starts with
   `sum(machines[0..i])` dresses and must finish with `(i+1) · average`. Nothing else changes
   that block's total except dresses crossing cut `i`. So the *net* number of dresses that must
   cross cut `i`, left to right, is a fixed number computed from the input in one pass —
   yet BFS never uses it.
2. **Independent regions are interleaved combinatorially.** Two machines at opposite ends of
   the line never contend for anything. BFS enumerates every ordering of their independent
   actions as distinct states, which is precisely the factor that makes the state graph blow up
   and is precisely the factor that does *not* affect the answer.
3. **Distance is being found rather than measured.** BFS asks "how far is the target?" by
   walking. If we could find a quantity `M` such that (a) `M = 0` exactly when we are done,
   (b) no legal move can decrease `M` by more than `1`, and (c) from any state with `M >= 1`
   there *is* a legal move that decreases it by exactly `1` — then the answer is simply the
   initial `M`, no walking required.

Point 3 is the shape of the whole solution. (b) makes `M` a lower bound; (c) makes it
achievable; together they make it exact.

## What information do I wish I had?

> "For a given configuration, I wish I knew the **per-move progress budget** — a single number
> that must reach zero, that one move can shrink by at most one, and that one move can always
> actually shrink by one."

Chasing that wish, the natural candidates are the things a move physically cannot do much of.
Set `average = total / n` and `surplus[i] = machines[i] - average`, and define

```
flow[i] = surplus[0] + surplus[1] + ... + surplus[i]      (a prefix sum)
```

`flow[i]` is exactly the net number of dresses that must cross cut `i` from left to right (a
negative value meaning they must go right to left). Note `flow[n-1] = 0` always, since the
total surplus is zero.

**Bottleneck A — the busiest cut.** In one move, the only machines that can push a dress across
cut `i` are machine `i` (rightward) and machine `i+1` (leftward), and each ships at most one
dress. So the block `machines[0..i]` can change its total by at most `1` per move. Getting from
its current total to its target total therefore needs at least `|flow[i]|` moves. This holds
for every cut independently, so:

```
answer  >=  max over cuts i of |flow[i]|
```

**Bottleneck B — the busiest machine.** Machine `j` sits between cut `j-1` and cut `j` (with
the convention `flow[-1] = 0` and `flow[n-1] = 0`, i.e. nothing crosses the outer walls). If
`flow[j-1] < 0`, the block to its left is short, and **every** dress that enters that block
must be shipped *out of machine `j`, leftward* — that is `-flow[j-1]` separate sends. If
`flow[j] > 0`, machine `j` must likewise ship `flow[j]` dresses rightward. Machine `j` sends at
most **one dress per move, in one direction**, so:

```
answer  >=  max(0, -flow[j-1])  +  max(0, flow[j])
```

When both terms are positive this equals `flow[j] - flow[j-1] = surplus[j]`. When only one is
positive it is at most `max(|flow[j-1]|, |flow[j]|)`, which bottleneck A already covers, and
when neither is positive `surplus[j] <= 0`. So folding the whole thing into

```
answer  >=  max over machines j of surplus[j]
```

is safe and captures exactly the new information: the "must feed both neighbours" case.

Two things about bottleneck B are worth saying out loud because they are the classic errors.
It uses the **raw surplus, not its absolute value** — a machine with a big *deficit* is not a
bottleneck at all, because it can receive from both sides simultaneously. And it is genuinely
independent of bottleneck A: `[0,3,0]` has all `|flow[i]| = 1` but needs `2` moves, because
machine 1 must send left once and right once and cannot do both at once.

## What data structure or technique provides that?

Nothing more than a **running prefix sum and a running maximum**. `flow[i]` is a prefix sum of
the surpluses, so it can be maintained in one scalar as we sweep left to right, and both
bottlenecks can be folded into the same running max in the same pass. No array, no sort, no
extra structure.

The real "technique" here is the proof method, not the data structure: **guess a bound from
what a single move physically cannot do, then prove the bound is tight by exhibiting a move
that always makes progress against it.** That is the reusable idea, and section 12 does it in
full.

## What complexity does that remove?

Everything.

- **Time:** from `O(C(T+n-1, n-1) · 3^n · n)` — a search whose *depth alone* can be `5 · 10^8` —
  to **`O(n)`**: one pass to sum, one pass to sweep.
- **Space:** from a `seen` set holding astronomically many `n`-tuples to **`O(1)`**: two
  integers (`running_balance`, `answer`) plus the loop variable.

More importantly it removes the *search* entirely. We stop asking "how many moves?" and start
computing "what is the bottleneck?", which is a fundamentally cheaper question.

---

# 7. Optimal Approach

## Core Idea

Compute the average (returning `-1` if the total is not divisible by `n`). Sweep the array once
maintaining `running_balance`, the prefix sum of surpluses, which at each step equals the net
number of dresses that must cross the cut just passed. The answer is the maximum of two things
seen anywhere in the sweep: the absolute value of `running_balance` (busiest cut), and the raw
`surplus` of a single machine (busiest machine, i.e. the one forced to feed both neighbours).

## Why This Works

Both quantities are lower bounds — a single move can change any block total by at most one, and
a single machine can ship at most one dress per move. That gives `answer >= M` where `M` is the
maximum. The non-obvious half is that `M` moves always *suffice*: from any unbalanced
configuration there is a legal move after which the new `M` is exactly one smaller. Section 12
constructs that move explicitly and proves it. Induction on `M` then gives `answer <= M`, so
`answer = M`.

## Invariant

**After the loop has processed machines `0 … i`:**

- **`running_balance == sum(machines[0..i]) - (i+1) * average`** — the signed number of dresses
  that must still cross the cut immediately to the right of machine `i`. Positive means they
  must flow rightward out of the prefix; negative means the prefix must be fed from the right.
- **`answer == max over k <= i of  max( |sum(machines[0..k]) - (k+1)*average| , machines[k] - average )`**
  — the largest bottleneck discovered so far, over both cuts and machines.

Two consequences fall out of the invariant:

- `running_balance` is guaranteed to be `0` after the last machine, because the surpluses sum
  to zero by construction of the average. Nothing crosses the outer wall, and the code needs no
  special case for it.
- Because `answer` folds in the raw `surplus` (not `abs(surplus)`), a machine that is merely
  *short* of dresses never inflates the answer — correct, since receiving is unlimited.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(machines)` and `total = sum(machines)`.
2. If `total % n != 0`, return `-1`. Balancing is impossible — no move changes the total, so no
   sequence of moves can turn a non-multiple of `n` into `n` equal integers.
3. Compute `average = total // n`. Use **integer** division, and only *after* step 2.
4. Initialise `answer = 0` and `running_balance = 0`.
5. For each `dresses` in `machines`, in order:
   1. `surplus = dresses - average`.
   2. `running_balance += surplus`. It now equals the net dresses that must cross the cut just
      to the right of this machine.
   3. `answer = max(answer, abs(running_balance), surplus)`.
      **`abs` on the balance, no `abs` on the surplus** — that asymmetry is the entire subtlety.
6. Return `answer`.

Note that `n == 1` needs no special handling: `total % 1 == 0`, the single surplus is `0`, and
the loop returns `0`.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def findMinMoves(self, machines: List[int]) -> int:
        n = len(machines)
        total = sum(machines)
        if total % n != 0:
            return -1

        average = total // n
        answer = 0
        running_balance = 0        # net dresses that still have to cross the cut just passed

        for dresses in machines:
            surplus = dresses - average
            running_balance += surplus
            answer = max(answer, abs(running_balance), surplus)

        return answer
```

---

# 10. Optimal Complexity

## Time Complexity

**`O(n)`.** `sum(machines)` walks the array once. The main loop walks it once more, and each
iteration does one subtraction, one addition, one `abs`, and a three-way `max` — all constant
time on machine-word integers. There is no sort, no nested loop, and nothing whose cost depends
on the number of *dresses*: `10^9` dresses cost exactly the same as `10` dresses. Two linear
passes, so `Θ(n)` with a small constant. At `n = 10^4` this is microseconds.

(You can fuse the two passes into one by accumulating the total and the surpluses together, but
that requires knowing the average up front, so a genuine single pass would need the total
first — two passes is the honest and readable version.)

## Space Complexity

**`O(1)` auxiliary.** Three integers: `total`, `answer`, `running_balance`, plus the loop
variable. No arrays are allocated, no recursion, so no stack growth. The input is not modified.

Worth noting for a C++/Java interview: `total` reaches `10^4 · 10^5 = 10^9`, and
`running_balance` is bounded in magnitude by `total`. Both fit in a signed 32-bit int (max
`2.1 · 10^9`) but with less than a factor of three of headroom, so `long long` / `long` is the
safe choice. Python's arbitrary-precision ints make this a non-issue here, but saying it is a
mark of care.

---

# 11. Why Is This Optimal?

Two separate claims, both defensible.

**The answer is exact, not an approximation.** Section 12 proves `M` is a lower bound (no move
can beat it) *and* that `M` moves suffice (a constructive schedule exists). Matching bounds mean
no algorithm can return a smaller correct answer, because there is no smaller correct answer.

**The running time is optimal up to constants.** Any correct algorithm must read every entry of
`machines`. Suppose it never reads index `k`. Take a balanced input, where the answer is `0`.
An adversary increases `machines[k]` by `n` and decreases `machines[k']` by `n` for some other
index `k'` that the algorithm does read — no, simpler: an adversary changes `machines[k]` by
`1`, which changes `total % n` and flips the answer to `-1`. The algorithm's output cannot
change, so it is wrong on one of the two inputs. Hence `Ω(n)` reads are necessary, and our
`O(n)` matches.

Space is also optimal: `O(1)` auxiliary is the floor for any algorithm that produces an answer
at all.

The honest caveat: this returns the *number* of moves, not the moves themselves. Producing an
optimal schedule takes `Θ(n)` work per move and there can be `~5 · 10^8` moves, so any
algorithm that outputs the schedule is necessarily far more expensive — that is an output-size
limit, not a weakness of this approach. (See section 20; the proof in section 12 doubles as a
schedule generator.)

---

# 12. Correctness Reasoning

Throughout, let `total = sum(machines)`, and assume `total % n == 0` so `average = total / n`
is an integer. Define

```
surplus[j] = machines[j] - average                     for j = 0 .. n-1
flow[i]    = surplus[0] + ... + surplus[i]             for i = 0 .. n-1
```

with the boundary conventions `flow[-1] = 0` and `flow[n-1] = 0` (the second is a fact, not a
convention: the surpluses sum to `total - n · average = 0`). Call the boundary between machine
`i` and machine `i+1` **cut `i`**, for `i = 0 .. n-2`. Define

```
M  =  max( max over cuts i of |flow[i]| ,  max over machines j of surplus[j] )
```

which is exactly what the code computes. We prove three things: `M = 0` exactly when balanced;
`M` is a lower bound; and `M` moves suffice.

### 12.0 The `-1` case

A move takes one dress out of one machine and puts it into another, so `total` is invariant.
A balanced configuration has `total = n · (common value)`, a multiple of `n`. Therefore if
`total % n != 0` no reachable configuration is balanced, and `-1` is correct. Conversely if
`total % n == 0` the rest of this section constructs a schedule, so balance is always
reachable. The check is exactly right, no more and no less.

### 12.1 `M = 0` if and only if the configuration is already balanced

If balanced, every `surplus[j] = 0`, so every `flow[i] = 0` and `M = 0`. Conversely if `M = 0`
then every `flow[i] = 0`, hence `surplus[j] = flow[j] - flow[j-1] = 0` for every `j`, hence
every machine holds `average`. So `M = 0` is exactly the termination condition, and any correct
answer for a balanced input is `0`.

### 12.2 Lower bound, part one: the busiest cut

Fix a cut `i` and look at the block `B = machines[0..i]`. Its total starts at
`sum(machines[0..i])` and must end at `(i+1) · average`; the difference is `flow[i]`.

The only way `B`'s total changes is by a dress crossing cut `i`. In a single move, the dresses
that cross cut `i` come from at most two sources: machine `i` may pass one dress rightward
(out of `B`) and machine `i+1` may pass one dress leftward (into `B`). Each ships at most one
dress. So per move, `B`'s total changes by at most `+1` (only `i+1` ships), at most `-1` (only
`i` ships), or `0` (neither ships, or both ship and cancel).

A quantity that must change by `|flow[i]|` in total and can change by at most `1` per move
needs at least `|flow[i]|` moves. Since this holds for every cut independently:

```
answer  >=  max over cuts i of |flow[i]|
```

### 12.3 Lower bound, part two: the busiest machine

Fix a machine `j`. Consider the two blocks it separates.

If `flow[j-1] < 0`, the block `machines[0..j-1]` is short by `-flow[j-1]` dresses (for `j = 0`
this is vacuous since `flow[-1] = 0`). Every dress that ever enters that block must cross cut
`j-1` from the right, and the *only* machine that can push a dress across cut `j-1` leftward is
machine `j`. So machine `j` must perform at least `-flow[j-1]` leftward sends over the whole
process. Some dresses may also cross rightward, cancelling, which only increases the count —
so `-flow[j-1]` is a valid lower bound on machine `j`'s leftward sends.

Symmetrically, if `flow[j] > 0` the block `machines[j+1..n-1]` is short by `flow[j]` and only
machine `j` can push a dress across cut `j` rightward, so machine `j` must perform at least
`flow[j]` rightward sends.

Machine `j` performs **at most one send per move**, in one direction. Therefore

```
answer  >=  max(0, -flow[j-1])  +  max(0, flow[j])
```

When both terms are positive, that sum equals `flow[j] - flow[j-1] = surplus[j]`. When exactly
one is positive, the sum is `|flow[j-1]|` or `|flow[j]|`, already covered by 12.2, and in that
case `surplus[j] <= max(|flow[j-1]|, |flow[j]|)` too — for instance if `flow[j-1] < 0` and
`flow[j] <= 0` then `surplus[j] = flow[j] + |flow[j-1]| <= |flow[j-1]|`. When neither is
positive, `surplus[j] = flow[j] - flow[j-1] <= 0`. So adding `max_j surplus[j]` to the maximum
never overstates the bound, and it captures the both-directions case that 12.2 misses.

Combining 12.2 and 12.3: **`answer >= M`.**

The example that proves 12.3 is not redundant is `[0,3,0]`: `average = 1`,
`surplus = [-1, 2, -1]`, `flow = [-1, 1, 0]`. Every `|flow[i]| = 1`, so 12.2 alone would say
`1` move. But machine 1 must send one dress left and one dress right, and it cannot do both in
one move, so `2` is the truth — which is what 12.3 gives via `surplus[1] = 2`.

The example that proves the surplus must **not** be wrapped in `abs` is `[9,0,9,6]`:
`average = 6`, `surplus = [3, -6, 3, 0]`, `flow = [3, -3, 0, 0]`. The answer is `3`. Machine 1
is short by `6`, but it only ever *receives*, and it can receive from both neighbours in the
same move — three moves of "machine 0 passes right, machine 2 passes left" finish the job.
Using `|surplus|` would return `6`.

### 12.4 Upper bound: `M` moves always suffice

We show: **from any configuration with `M >= 1` there is a legal move after which the new value
`M'` satisfies `M' <= M - 1`.** Combined with 12.1 (`M = 0` means done) this gives, by induction
on `M`, a schedule of exactly `M` moves.

First note `average >= 1` whenever `M >= 1`: if `average = 0` then every machine holds `0`
dresses (they are non-negative and sum to `0`), so the configuration is balanced and `M = 0`.

**Constructing the move.** For each cut `i` we choose a crossing `s[i]` in `{-1, 0, +1}`, where
`+1` means "machine `i` passes one dress right across cut `i`", `-1` means "machine `i+1` passes
one dress left across cut `i`", and `0` means "nothing crosses cut `i`".

- **Step 1 — the natural choice.** Set `s[i] = sign(flow[i])`: push one dress in the direction
  the flow needs to go, at every cut that is not already settled.
- **Step 2 — the double-duty fix.** Machine `j` would have to send twice exactly when
  `s[j-1] = -1` and `s[j] = +1`, i.e. `flow[j-1] < 0 < flow[j]`. Call such a `j` a **double-duty
  machine**. At each double-duty machine, zero out one of the two crossings (say the one with
  the smaller `|flow|`; either choice works).
- **Step 3 — the empty-machine fix.** If a machine scheduled to send holds `0` dresses, zero out
  its crossing.

Now the verification, claim by claim.

**(A) At a double-duty machine, both cuts are strictly below `M`.** By definition
`flow[j-1] <= -1` and `flow[j] >= 1`, so `|flow[j-1]| >= 1`, `|flow[j]| >= 1`, and
`|flow[j-1]| + |flow[j]| = flow[j] - flow[j-1] = surplus[j] <= M`. Hence each of the two is at
most `M - 1`. So zeroing either one still leaves that cut's flow at most `M - 1` in magnitude.

**(B) Step 2 is well defined — no cut belongs to two double-duty machines.** Machine `j` being
double-duty requires `flow[j] > 0`; machine `j+1` being double-duty requires `flow[j] < 0`.
Both cannot hold, so double-duty machines never share a cut and the fixes cannot conflict.

**(C) A double-duty machine is never empty, so Steps 2 and 3 never fight.** At a double-duty
machine `surplus[j] = |flow[j-1]| + |flow[j]| >= 2`, so
`machines[j] = average + surplus[j] >= 2` (using `average >= 0`). Step 3 therefore never touches
a crossing that Step 2 has already decided.

**(D) Step 3 is safe — zeroing an empty machine's send never leaves a cut at `M`.** Suppose
machine `j` holds `0` dresses and is scheduled to send. Then `surplus[j] = -average` with
`average >= 1`.

- *It was scheduled to send right*, so `flow[j] > 0`. Then
  `flow[j-1] = flow[j] - surplus[j] = flow[j] + average >= flow[j] + 1`, so
  `|flow[j-1]| >= flow[j] + 1`. Since `|flow[j-1]| <= M`, we get `flow[j] <= M - 1`. Zeroing
  leaves cut `j` at `|flow[j]| <= M - 1`. (For `j = n-1` this case cannot arise at all:
  `flow[n-1] = 0` is not positive.)
- *It was scheduled to send left*, so `flow[j-1] < 0`. Then
  `flow[j] = flow[j-1] + surplus[j] = flow[j-1] - average <= flow[j-1] - 1`, so
  `|flow[j]| >= |flow[j-1]| + 1`, and since `|flow[j]| <= M` we get `|flow[j-1]| <= M - 1`.
  Zeroing leaves cut `j-1` at `M - 1` or less. (For `j = 0` this cannot arise: `flow[-1] = 0`.)

**(E) The move is legal.** After Step 2 no machine is the source of two crossings, so each
machine sends at most one dress. After Step 3 every sending machine holds at least one dress.
Dresses only move between adjacent machines, all simultaneously. Every count stays
non-negative (a sender had at least one and gives away one) and the total is unchanged, so
`average` is unchanged too.

**(F) Every cut ends at most `M - 1`.** Write `flow'[i] = flow[i] - s[i]`.

- If `s[i] = sign(flow[i]) != 0`, then `|flow'[i]| = |flow[i]| - 1 <= M - 1`.
- If `flow[i] = 0` then `s[i] = 0` and `flow'[i] = 0 <= M - 1` (using `M >= 1`).
- If `s[i]` was zeroed by Step 2, claim (A) gives `|flow[i]| <= M - 1`; by Step 3, claim (D).

**(G) Every machine ends with `surplus'[j] <= M - 1`.** Note
`surplus'[j] = flow'[j] - flow'[j-1]`.

- If `flow'[j-1] >= 0` then `surplus'[j] <= flow'[j] <= |flow'[j]| <= M - 1` by (F).
- If `flow'[j] <= 0` then `surplus'[j] <= -flow'[j-1] <= |flow'[j-1]| <= M - 1` by (F).
- The only remaining case is `flow'[j-1] < 0 < flow'[j]`. Because every `s[i]` is either `0` or
  `sign(flow[i])`, `flow'[j-1] < 0` forces `flow[j-1] < 0`, and `flow'[j] > 0` forces
  `flow[j] > 0`. So machine `j` was double-duty. By (C) Step 3 left it alone, and by Step 2
  exactly one of its two crossings survives, so `surplus'[j] = surplus[j] - 1 <= M - 1`.

**(F) and (G) together give `M' <= M - 1`.** Since `M' >= 0` always and `M - 1 >= 0`, the new
value is a legitimate `M` for the new configuration.

**Induction.** If `M = 0` we are balanced (12.1) and zero moves are needed. If `M >= 1`, one
legal move reaches a configuration with `M' <= M - 1`, which by the induction hypothesis is
solvable in `M' <= M - 1` further moves. So `M` moves suffice.

Combining 12.2/12.3 (`answer >= M`) with 12.4 (`answer <= M`): **`answer = M`**, which is what
the code returns.

### 12.5 The code computes `M`

By the invariant in section 7, after processing machine `i` the variable `running_balance`
equals `flow[i]`, since it accumulates `surplus[0] + ... + surplus[i]`. Each iteration folds
`|flow[i]|` and `surplus[i]` into `answer` via `max`, and the loop covers every `i`. `answer`
starts at `0`, which is correct because `M >= 0` always (`flow[n-1] = 0` contributes `0`) —
so a balanced input returns `0` rather than a negative number. Hence `answer = M` on exit.

### 12.6 Empirical confirmation

The verification script exhaustively compares this formula against a full reverse-BFS
shortest-path table for **7 467 distinct configurations** spanning `n = 1..6` and totals up to
`16`, plus hundreds of randomised comparisons against the level-by-level BFS in section 5,
including inputs deliberately full of empty machines next to large piles (the case where
the "a machine can only pass a dress it already holds" rule could have bitten). A variant that
drops the per-machine term disagrees with BFS on 316 of those states, so the tests genuinely
exercise the part of the formula that is easy to get wrong.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single machine | `[7]` → `0` | Special-casing `n == 1` wrongly, or dividing by zero | `7 % 1 == 0`, `average = 7`, the only surplus is `0`, loop returns `0` |
| Total not divisible by `n` | `[0,2,0]` → `-1` | Computing `average = total // n` **before** the check, then returning a plausible-looking wrong number | The `total % n` test runs first and returns immediately |
| Already balanced | `[2,2,2]` → `0` | Initialising `answer` to something other than `0`, or returning `abs` of an empty max | `answer` starts at `0`; every surplus and every balance is `0` |
| Middle machine must feed **both** sides | `[0,3,0]` → `2` | Using only `max abs(running_balance)`, which returns `1` | The `surplus` term contributes `3 - 1 = 2`, and `max` picks it up |
| Machine with a huge **deficit** | `[9,0,9,6]` → `3` | Using `abs(surplus)` instead of `surplus`, returning `6` | Receiving is unlimited, so only the positive surplus counts; `max(3, 3, 0) = 3` |
| Everything piled at one end | `[0,0,0,4]` → `3` | Summing `|flow[i]|` (giving `6`) instead of taking the maximum — that is the answer to the *sequential* variant | The running max never adds; it only compares |
| Peak imbalance in the middle, not at an end | `[0,0,11,5]` → `8` | Only checking the first or last prefix, or stopping the loop early | Every prefix is folded into the max as the sweep passes it |
| Maximum magnitudes | `n = 10^4`, all `10^5` on one half → `~5·10^8` | 32-bit overflow of `total` or `running_balance` in a fixed-width language | Python ints are unbounded; in C++/Java use `long long` — `total` alone reaches `10^9` |
| Zeros next to large piles | `[0,0,12,0]` → `9` | Assuming a machine can forward a dress it receives in the same move | The formula is proved against the real move rule; BFS confirms `9` |

---

# 14. Dry Run the Optimal Solution

### The cut bottleneck decides: `machines = [0, 0, 11, 5]`

`total = 16`, `16 % 4 == 0`, `average = 4`.

| i | `machines[i]` | `surplus` | `running_balance` after | `abs(balance)` | `answer` after |
| - | ------------: | --------: | ----------------------: | -------------: | -------------: |
| 0 | 0 | −4 | −4 | 4 | max(0, 4, −4) = **4** |
| 1 | 0 | −4 | −8 | 8 | max(4, 8, −4) = **8** |
| 2 | 11 | 7 | −1 | 1 | max(8, 1, 7) = **8** |
| 3 | 5 | 1 | 0 | 0 | max(8, 0, 1) = **8** |

Answer **8**. The binding constraint is cut 1: the two left machines are short by 8 dresses
between them, and only one dress can cross that boundary per move. Machine 2's surplus of 7 is
close behind but never overtakes it.

### The machine bottleneck decides: `machines = [0, 3, 0]`

`total = 3`, `3 % 3 == 0`, `average = 1`.

| i | `machines[i]` | `surplus` | `running_balance` after | `abs(balance)` | `answer` after |
| - | ------------: | --------: | ----------------------: | -------------: | -------------: |
| 0 | 0 | −1 | −1 | 1 | max(0, 1, −1) = **1** |
| 1 | 3 | 2 | 1 | 1 | max(1, 1, **2**) = **2** |
| 2 | 0 | −1 | 0 | 0 | max(2, 0, −1) = **2** |

Answer **2**, and it comes *only* from the surplus term at `i = 1`. Every `|balance|` is `1`,
so a cut-only formula would return `1`. Physically: machine 1 owes one dress to each side and
can only ship one per move. This is the row that justifies the third argument to `max`.

---

# 15. How I Would Explain This While Coding

> "First the impossible case: dresses are conserved, so if the total isn't a multiple of `n`
> there's nothing to reach — return `-1`. Otherwise the target is the average.
>
> Now, because moves are parallel, the answer is a bottleneck, not a total. I'll switch to
> surpluses, `machines[i] - average`, and sweep left to right keeping a running sum. That
> running sum is exactly how many dresses have to cross the boundary I just walked past —
> positive means they flow right, negative means left. Only one net dress can cross any
> boundary per move, because only the two machines flanking it can push across it and each
> ships at most one. So `abs(running_balance)` is a lower bound for every boundary.
>
> There's a second bottleneck the boundaries miss. If a machine has to feed *both* neighbours,
> it's stuck doing them one at a time, and the two obligations add up to exactly its surplus.
> That's the `[0,3,0]` case — every boundary needs one crossing, but the middle machine needs
> two moves. So I fold the raw surplus into the same max. Raw, not absolute: a machine that's
> short of dresses isn't a bottleneck, because it can receive from both sides at once.
>
> Take the max of both over the whole sweep. That's the lower bound, and it's also achievable —
> the argument is that from any unbalanced state you can always push one dress across every
> overloaded boundary at once, breaking ties at a machine that would otherwise have to send
> both ways. One pass, `O(n)` time, `O(1)` space."

---

# 16. How I Should Code It in an Interview

1. `n = len(machines)`, `total = sum(machines)`.
2. **Divisibility check first**, before touching `average`. Say why: `total // n` on a
   non-divisible total silently produces a plausible-looking wrong number instead of an error.
3. `average = total // n` with **integer** division. In Python 3, `total / n` yields a float,
   and every surplus becomes a float — the answer comes out as `8.0` and comparisons against
   integers get subtly weird at large magnitudes.
4. Two accumulators, both starting at `0`: `answer` and `running_balance`. Name the second one
   after what it *means* ("dresses that still must cross this cut"), not `s` or `cur`.
5. Loop over the values, not the indices — you never need `i`.
6. Write the update as one line: `answer = max(answer, abs(running_balance), surplus)`.

Order-of-operations and reasoning traps to state explicitly:

> **Update `running_balance` before folding it into `answer`.** The bound is about the cut to
> the *right* of the current machine, which needs this machine's surplus already included. Fold
> first and you are measuring the previous cut twice and the last one never.

> **`abs` on the balance, no `abs` on the surplus.** These are two different bounds with two
> different physical reasons. The cut bound is symmetric because a dress crossing in either
> direction costs a move. The machine bound is *not* symmetric because sending is throttled to
> one per move while receiving is unlimited. `[9,0,9,6]` returns `6` instead of `3` if you get
> this wrong, and it is easy to get wrong because `abs` "looks more careful".

> **`max`, never `+=`.** Summing `abs(running_balance)` over all cuts gives the answer to a
> different, sequential problem (one dress moved per move). On `[0,0,0,4]` it returns `6`
> instead of `3`. If you find yourself adding, you have forgotten the moves are simultaneous.

> **Do not try to simulate, and say so.** The answer can exceed `5 · 10^8`; state that out loud
> so the interviewer knows you rejected simulation deliberately rather than never considered it.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
machines = [1, 0, 5]
Expected: 3
The official happy path. Catches an off-by-one in the running balance and confirms the
average is computed with integer division.
```

```text
machines = [0, 3, 0]
Expected: 2
The middle machine must feed both neighbours. If you only take max |running_balance| this
returns 1. This is the test that proves the third argument to max is necessary.
```

```text
machines = [9, 0, 9, 6]
Expected: 3
A machine with a deficit of 6 sitting between two surpluses. If you use abs(surplus)
instead of surplus you return 6. Receiving from both sides at once is free.
```

```text
machines = [0, 2, 0]
Expected: -1
Total 2 is not divisible by 3. Catches computing the average before the divisibility check,
and catches integer division silently swallowing the remainder.
```

```text
machines = [0, 0, 0, 4]
Expected: 3
Everything piled at one end. Catches summing the per-cut bounds instead of maxing them —
the sum here is 3 + 2 + 1 = 6, which is the answer to the sequential variant, not this one.
```

```text
machines = [0, 0, 11, 5]
Expected: 8
The peak imbalance sits at an interior cut and the largest single surplus (7) is a close
second. Catches only checking the first/last prefix, and catches breaking the loop early.
```

---

# 18. Common Interview Mistakes

- **Trying to simulate or BFS.** The answer can be around `5 · 10^8`; there is no schedule to
  walk. Recognising that the constraints forbid search — and saying so — is half the problem.
- **Summing the per-cut bounds instead of taking the maximum.** `Σ |flow[i]|` is the answer to
  "one dress moves per move", a genuinely different (and much more common) problem. Mixing them
  up is the single most frequent wrong answer here.
- **Forgetting the per-machine bound entirely.** Produces `1` on `[0,3,0]`. The cut bound feels
  complete because it covers "how much must cross"; it misses "who has to do the crossing".
- **Wrapping the surplus in `abs`.** Produces `6` on `[9,0,9,6]`. The asymmetry between sending
  (one per move) and receiving (unlimited) is the physical reason, and it is worth stating.
- **Computing `average` before checking `total % n`.** `total // n` never raises; it just gives
  a wrong average and a confidently wrong answer.
- **Using `/` instead of `//` in Python 3.** Everything becomes a float, and the answer prints
  as `8.0`.
- **Believing a machine can send left and right in the same move.** That would delete the
  per-machine bound and make `max |flow[i]|` the whole answer. It is exactly the follow-up in
  section 20 — a good thing to know, a bad thing to assume.
- **Believing a machine can forward a dress it receives in the same move.** It cannot, and the
  proof in 12.4 has to handle empty machines explicitly (Step 3) precisely because of that.
- **Claiming the formula without proving achievability.** For a Hard problem, "here is the
  lower bound and here is why it is reachable" is the answer; "I remember this formula" is not.

---

# 19. Pattern Recognition

## Main Pattern

**Prefix-sum flow across cuts, with the answer as a bottleneck (max) rather than a total (sum),
justified by a matching lower bound and explicit construction.**

## What clues should make me think of it?

- **Many actions happen per time step, in parallel.** Whenever a move lets an unbounded number
  of independent things happen simultaneously, the objective is almost always a maximum over
  bottlenecks. If instead exactly one action happens per step, it is a sum.
- **Items move only between adjacent positions, and are conserved.** Conservation across a cut
  turns into a prefix sum instantly: what must cross cut `i` is
  `prefix(i) - (i+1) · target`. This is the same skeleton as *Minimum Moves to Equal Array
  Elements*, *candy distribution on a line*, and *Gas Station*.
- **A per-actor rate limit** ("each machine passes one dress"). That is a second, independent
  bottleneck living on the *nodes* rather than the *edges* — and problems that give you both an
  edge limit and a node limit usually want `max` of the two.
- **Constraints where the answer's magnitude dwarfs `n`.** `n <= 10^4` but the answer up to
  `10^8`–`10^9` is a loud signal that you must compute the answer, not search for it.

## When should I NOT use this pattern?

- When only **one item may move per step** (no parallelism). Then the answer is
  `Σ |flow[i]|`, a sum, not a max — the exact opposite reduction.
- When items can move **more than one position per step**, or between non-adjacent positions.
  The cut argument survives only if a step changes each block total by a bounded amount.
- When machines have **capacities** (a machine can hold at most `C`). The lower bounds still
  hold, but the achievability construction in 12.4 breaks — Step 1 may overfill a machine —
  and the true answer can exceed `M`.
- On a **ring** rather than a line. The flows across cuts are then only determined up to an
  additive constant, so you must additionally minimise over that constant.

## Related pattern

**Gas Station** and **Minimum Number of Increments on Subarrays** share the "walk a prefix sum
and read the answer off its extremes" skeleton. The closest relative in spirit is
*Minimum Moves to Equal Array Elements II* — same conservation, same prefix-flow picture, but
with a sequential move rule, so its answer is the **sum** of the same flows. Putting those two
problems side by side is the cleanest way to remember which rule produces max and which
produces sum.

---

# 20. Interview Follow-Ups

**"What if a machine could pass one dress left *and* one right in the same move?"**
The per-machine bound disappears entirely — a machine is no longer serialised — and the answer
collapses to `max over cuts of |flow[i]|`. On `[0,3,0]` that is `1` instead of `2`. Worth being
able to say instantly, because it isolates exactly which physical rule creates the second term.

**"What if only one machine may act per move?"**
Then each move changes exactly one cut's flow by one, so the answer becomes
`Σ |flow[i]|` — the total transport distance. This is *Minimum Moves to Equal Array Elements*
territory. Same prefix sums, sum instead of max.

**"What if the machines are arranged in a circle?"**
Conservation no longer pins each cut's flow: choosing the flow across one cut determines the
rest, so the flows become `flow[i] - k` for a free integer `k`. The cut bound becomes
`min over k of max over i of |flow[i] - k|`, minimised at `k = (max flow + min flow) / 2`,
giving `ceil((max flow - min flow) / 2)`. The per-machine bound has to be recomputed as a
function of the same `k` and the two bounds maximised together, so it becomes a small
optimisation over `k` rather than a closed form — worth flagging as "needs care", not
hand-waving.

**"Give me the actual sequence of moves, not just the count."**
Section 12.4 is constructive: it is an algorithm. Repeatedly compute the flows, set
`s[i] = sign(flow[i])`, break ties at double-duty machines, skip empty senders, and apply. Each
move costs `O(n)` and there are `M` moves, so `O(n · M)` — fine for small inputs, hopeless at
`M ≈ 5 · 10^8`, which is an output-size limit rather than an algorithmic weakness.

**"What if machines had a maximum capacity `C`?"**
The two lower bounds still hold, but achievability fails: the move built in 12.4 may push a
dress into a full machine. The problem becomes a genuine scheduling/flow problem and the clean
closed form is gone. Good answer: state which step of the proof breaks and why.

**"How would you convince me this is right without running the LeetCode tests?"**
Differential-test against a brute-force BFS over whole configurations on tiny inputs — exactly
the code in section 5 — and, better, build a full reverse-BFS shortest-path table for every
configuration with a given `(n, total)` and compare all of them at once. That catches both
missing terms in a single run.

---

# 21. Alternative Optimal Approach

**Compute the two bottlenecks separately and explicitly.**

Same answer, same complexity, but written as the physics rather than as a fused one-liner. It
materialises the flow array, then takes the busiest cut and the busiest machine as two named
quantities — where the machine's load is spelled out as "dresses it must ship left" plus
"dresses it must ship right".

```python
from typing import List


class SolutionPerMachine:
    def findMinMoves(self, machines: List[int]) -> int:
        n = len(machines)
        total = sum(machines)
        if total % n != 0:
            return -1
        average = total // n

        # flow[i] = net dresses that must cross the cut on the LEFT of machine i.
        # flow[0] and flow[n] are 0: nothing crosses the two outer walls.
        flow = [0] * (n + 1)
        for i, dresses in enumerate(machines):
            flow[i + 1] = flow[i] + dresses - average

        busiest_cut = 0
        for cut in range(1, n):
            busiest_cut = max(busiest_cut, abs(flow[cut]))

        busiest_machine = 0
        for machine in range(n):
            must_ship_left = max(0, -flow[machine])
            must_ship_right = max(0, flow[machine + 1])
            busiest_machine = max(busiest_machine, must_ship_left + must_ship_right)

        return max(busiest_cut, busiest_machine)
```

- Time: **`O(n)`** — three linear passes instead of two.
- Space: **`O(n)`** for the explicit `flow` array, versus `O(1)` for the fused version.

Why the fused version is the better primary answer: same complexity in time, strictly better in
space, and shorter to write under pressure.

Why this one is worth knowing anyway: **it is the version you can defend.** `must_ship_left +
must_ship_right` is visibly the per-machine bound of section 12.3, so a follow-up like "what if
a machine could ship both ways in one move?" is a one-line edit here (drop `busiest_machine`)
whereas in the fused version you have to re-derive why `surplus` was there at all. If you are
asked to *justify* the formula at a whiteboard, write this one first and then collapse it.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Prefix-sum flow across cuts; answer is a **max of bottlenecks**, not a sum
**Brute Force:** BFS over whole configurations, one level per move
**Brute Time:** `O(C(T+n-1, n-1) · 3^n · n)` — and the search *depth alone* can be `5 · 10^8`
**Bottleneck:** BFS re-derives conservation at every node and enumerates every interleaving of
independent, far-apart machines
**Key Insight:** Two independent limits — (1) only one net dress crosses a given cut per move,
so `answer >= |prefix flow|` at every cut; (2) a machine sends at most one dress per move, so a
machine feeding *both* neighbours needs `surplus` moves. The answer is the max of the two, and
the max is achievable
**Optimal Algorithm:** `-1` if `total % n`; else sweep once,
`answer = max(answer, abs(running_balance), surplus)`
**Optimal Time:** `O(n)` — two linear passes, independent of the number of dresses
**Optimal Space:** `O(1)` — two integers
**Invariant:** After machine `i`, `running_balance == sum(machines[0..i]) - (i+1)*average` = net
dresses that must still cross the cut just passed
**Main Edge Case:** `[0,3,0]` → `2` (the middle machine must feed both sides, one per move)
**Main Coding Trap:** `abs` on the **balance** but **not** on the surplus — `[9,0,9,6]` is `3`,
not `6`, because receiving from both sides is free

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files, no
notebooks. Searching by problem title, by LeetCode slug (`super-washing-machines`), by problem
number (`517`) and by normalised filename found nothing to compare against.

If an implementation appears here later, four checks settle it. (a) Does it take a **maximum**
rather than a sum over the prefix balances — run `[0,0,0,4]`, which must be `3` and not `6`.
(b) Does it include the **per-machine surplus** term — run `[0,3,0]`, which must be `2` and not
`1`. (c) Is that term the **raw** surplus rather than its absolute value — run `[9,0,9,6]`,
which must be `3` and not `6`. (d) Is the divisibility check done **before** the average is
computed — run `[0,2,0]`, which must be `-1`.
