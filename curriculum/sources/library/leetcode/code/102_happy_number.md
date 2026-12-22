# Happy Number

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/happy-number
**Topics:** Hash Table, Math, Two Pointers, Floyd's Cycle Finding Algorithm
**Main Pattern:** Cycle detection on an implicit functional graph (Floyd's tortoise and hare)
**CSV Position:** 102
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed a positive integer `n` and a rule for producing the next number: **replace the
number with the sum of the squares of its digits.** Apply that rule over and over. If the
sequence ever hits `1`, `n` is *happy* and we return `True`. If it never hits `1`, we return
`False`.

The wording that actually determines the algorithm:

- **"loops endlessly in a cycle which does not include 1."** The statement itself tells us the
  only two possible fates: reach 1, or repeat forever. That is a very strong hint — it is
  telling us the process is *eventually periodic*, and it is asking us to detect which period
  we landed in. Half the work of this problem is believing that claim; the other half is
  exploiting it.
- **`1` is a fixed point.** `1**2 == 1`, so once the sequence touches 1 it stays at 1 forever.
  "Reaches 1" and "cycles at 1" are the same statement. This is what makes cycle detection a
  complete answer rather than half of one.
- **Constraints: `1 <= n <= 2**31 - 1`.** No zero, no negatives — so we never have to define
  the rule for a non-positive input. The upper bound matters for a different reason: it caps
  `n` at ten digits, and ten digits is what makes the whole sequence provably bounded.
- The output is a boolean. We are never asked *how many steps* it took or *what* cycle it
  entered.

What makes it hard is not the digit arithmetic — that is a five-line helper. It is the
termination question: **how do you write a loop when you cannot see, from the code, that the
loop ends?** A naive "keep going until you reach 1" hangs forever on `n = 2`. Everything
interesting in this problem is about proving, and then detecting, that the process must repeat.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the transformation and confirm it with one worked example, digits and all.
2. Immediately name the termination problem: a plain `while n != 1` loop never returns for an
   unhappy number.
3. Argue that the sequence is *bounded*, so the set of reachable values is finite, so a repeat
   is forced.
4. Name the "remember what I've seen" baseline, then say you suspect there is an O(1)-space
   version because this is structurally a cycle-detection problem.

Something you could actually say:

> "Let me make sure I have the rule. From 19, I square each digit and add: 1 plus 81 is 82.
> From 82: 64 plus 4 is 68. From 68: 36 plus 64 is 100. From 100: 1 plus 0 plus 0 is 1. So 19
> is happy. Now the thing I'm worried about is 2: 2 goes to 4, 4 to 16, 16 to 37, and if I just
> loop until I see 1 I'll never stop. So the first thing I want to convince myself of is that
> the sequence can't run off to infinity. A ten-digit number maps to at most ten times 81, which
> is 810 — so after one step I'm under a thousand, and anything under a thousand has at most
> three digits and maps to at most 243. So from step two onward I'm stuck inside a few hundred
> values forever. Finite state space, deterministic rule — so I must eventually revisit a value,
> and at that point I'm in a cycle. The straightforward solution is to record every value I've
> seen and stop when I see a repeat. Let me write that, and then I'd like to get the memory
> down to constant, because this is the same shape as detecting a cycle in a linked list."

---

# 3. Clarifying Questions

Genuinely open here:

- Is `1` itself happy? (Yes — the sequence is already at 1, zero steps needed. Worth confirming
  because it is the loop's degenerate case.)
- Should I return a boolean, or does the interviewer also want the cycle it fell into / the
  number of steps? (Changes whether Floyd's second phase is needed.)
- Base 10 is assumed — would you ever want another base? (Changes the numeric bound, not the
  structure.)
- Is `n` guaranteed to fit in a machine word, or should I plan for arbitrary precision? (Only
  affects the cost of the very first digit-sum.)

Do **not** ask whether `n` can be zero or negative — the constraints already say `1 <= n`.

**Which constraints actually decide the algorithm:** `n <= 2**31 - 1` means `n` has at most ten
digits, and that single fact is load-bearing. It gives `nextValue(n) <= 10 * 81 = 810`, which
puts the entire tail of the sequence inside `[1, 810]` — a set of fewer than a thousand values.
Once the state space is provably finite, the pigeonhole principle guarantees a repeat within a
bounded number of steps, which is what makes *any* termination argument possible. It also means
the sequence length is bounded by a constant, so this problem is not about asymptotics in the
usual sense — the interesting resource is **space**, which is why Floyd's algorithm is listed in
the topic tags.

---

# 4. What Should I Notice?

### "loops endlessly in a cycle" is the statement handing you the structure

Think of it as a graph: every positive integer is a node, and each node has exactly **one**
outgoing edge, to `nextValue(x)`. A graph where every node has out-degree exactly 1 is a
*functional graph*, and walking it from any start produces the classic **rho shape** — a
straight tail that runs into a loop, like the shape of the Greek letter ρ. There is no branching,
no choice, no search. The only question a walk can answer is *which loop did I land in?*

Once you see the rho shape, the entire problem library for it opens up: mark-and-detect with a
set, or two pointers at different speeds.

### The sequence cannot grow without bound

This is the observation that makes everything else legal, and it is worth deriving out loud
rather than asserting. A number with `d` digits is at least `10**(d-1)`, but the largest digit
square sum it can produce is `81 * d`. For `d = 4` that is `324`, far below `1000`. So any
number with four or more digits gets **strictly smaller**. Concretely, under this problem's cap
of ten digits:

| digits `d` | largest input with `d` digits | largest possible `nextValue` |
| ---------: | ----------------------------: | ---------------------------: |
| 10 | 9,999,999,999 | 810 |
| 4 | 9,999 | 324 |
| 3 | 999 | 243 |
| 2 | 99 | 162 |
| 1 | 9 | 81 |

After one step we are at or below 810; after that, every value has at most three digits and maps
to at most 243. The trajectory is trapped in `[1, 810]` forever. (Verified: `nextValue` of the
worst possible ten-digit number really is 810, and `nextValue(x) <= 243` for every
`x` in `1..999`.)

### Finite state space + deterministic rule = forced repetition

A deterministic function on a finite set, iterated forever, must revisit a value — there are
only finitely many values and infinitely many steps. So the sequence is **eventually periodic**,
full stop. That is a proof, not a hope, and it is what lets you write a loop whose termination
you can defend.

### `1` is a fixed point, so "happy" is a statement about *which* cycle

`nextValue(1) == 1`. So the self-loop at 1 is itself one of the cycles. "Reaches 1" therefore
means "the cycle this trajectory falls into is the one-element cycle `{1}`". This collapses the
question to: *detect the cycle, then check whether its value is 1.* Cycle detection is a solved
problem with two standard tools, one costing memory and one not.

### Detecting a repeat is a membership question

"Have I been here before?" is exactly what a hash set answers in O(1). That is the first
solution. Realising that you can answer it *without* storing anything — by racing a second
pointer — is the second, and it is the one the topic tags are pointing at.

---

# 5. Brute-Force Approach

## Intuition

Simulate the process and remember every number we have produced. If we reach `1`, return `True`.
If we produce a number we have already produced, we have closed a loop that does not contain 1
(because we would have stopped at 1), so return `False`.

The *most* naive version of this — remember nothing, just `while n != 1` — is not a baseline at
all, it is an infinite loop on `n = 2`. So the honest brute force is "remember everything, and
check by scanning", using the simplest container that supports both: a **list**, with a linear
`in` scan.

## Algorithm

1. Start with an empty list `seen`.
2. While `n != 1`:
3. &nbsp;&nbsp;If `n` is already in `seen` (scan the list), we have found a repeat with no `1`
   in it — return `False`.
4. &nbsp;&nbsp;Append `n` to `seen`.
5. &nbsp;&nbsp;Replace `n` with the sum of the squares of its digits.
6. If the loop exits, `n == 1`, so return `True`.

## Python Code

```python
class Solution:
    def isHappy(self, n: int) -> bool:
        seen = []  # every value the sequence has produced so far

        while n != 1:
            if n in seen:  # linear scan over everything remembered
                return False
            seen.append(n)
            n = self.nextValue(n)

        return True

    def nextValue(self, number: int) -> int:
        total = 0
        while number > 0:
            number, digit = divmod(number, 10)
            total += digit * digit
        return total
```

## Time Complexity

Let `k` be the number of steps taken before the sequence either reaches 1 or repeats a value.
Step `t` performs a linear scan over `t - 1` stored values, so the scans cost
`0 + 1 + 2 + ... + (k-1) = k(k-1)/2` comparisons — **O(k²)**. On top of that, each step calls
`nextValue`, which costs one division per digit: `O(log n)` for the first call and `O(1)` for
every call afterwards, since all later values are below 1000. Total: **O(k² + log n)**.

By section 4, `k` is bounded by the size of the reachable set, `810 + 1` values, so `k` is
bounded by a constant — but the `k²` term is real work, and it is what we are about to remove.

## Space Complexity

**O(k)** — one list entry per distinct value produced. Bounded by ~812 entries under these
constraints, but it grows with the trajectory length and is proportional to it.

## Why This Approach Is Too Slow / Not Ideal

It is **not too slow to pass**, and I should say so rather than manufacture urgency: `k` never
exceeds a few hundred here (the longest run of distinct values starting anywhere in `1..999` is
19), so `k²` is a few hundred comparisons. It submits fine.

The concrete objections:

- **The membership test is a linear scan.** Every step re-walks the whole history to answer one
  yes/no question. That is `k(k-1)/2` comparisons to extract `k` bits of information. The same
  mistake in a problem where the state space is millions of nodes instead of 810 is fatal, so
  the habit matters more than this instance.
- **It stores the entire trajectory.** We keep `k` integers alive purely to answer "have I been
  here?". Nothing about the *answer* requires remembering the path — we only need to know
  whether a repeat happened, not which values were involved.
- **The `in` on a list hides its cost.** Written as `if n in seen`, it looks like O(1). It is
  O(k). A candidate who claims "this is linear in the number of steps" while using a list is
  wrong by a factor of `k`, and that is exactly the kind of hidden cost interviewers probe.

---

# 6. The Key Interview Step: Brute Force → Optimal

There are **two** separate improvements here, and they attack different resources. Doing them in
order is what makes the derivation feel inevitable rather than magical.

## What work is being repeated?

*First bottleneck (time).* The inner `n in seen` re-examines every previously stored value on
every step. After 15 steps we have compared against value #1 fifteen times, value #2 fourteen
times, and so on — pure repetition, since none of those values changed.

*Second bottleneck (space).* Even with a perfect O(1) membership test, we are still storing the
entire history. But look at what we actually do with that history: nothing except ask "is the
current value in it?". We never read a stored value, never sort them, never report them. We are
paying `O(k)` memory to compute a single boolean.

## What information do I wish I had?

Two wishes, one per bottleneck.

> **Wish 1:** "At each step I wish I could ask, in O(1), *have I produced this exact value
> before?*"

> **Wish 2:** "I wish I could detect that I am going round in circles **without remembering
> anything at all** — using only a constant number of variables."

Wish 2 sounds impossible on first hearing, which is exactly why it is the interesting one. The
way in is to stop thinking about *values* and start thinking about *positions on a track*. If I
am walking a closed loop and you are walking the same loop at twice my speed, you will lap me —
and the moment we are standing on the same spot, I know the track is closed. Detecting the loop
never required a map of where I had been; it required a second walker.

## What data structure or technique provides that?

**For wish 1: a hash set.** Swap `seen = []` for `seen = set()` and `in` becomes an expected-O(1)
hash probe instead of a scan. One character of change, `O(k²) → O(k)`. Nothing else about the
algorithm moves.

**For wish 2: Floyd's cycle-finding algorithm — the tortoise and the hare.** Run two cursors over
the same sequence:

- `slow` advances one step per iteration: `slow = nextValue(slow)`.
- `fast` advances two steps per iteration: `fast = nextValue(nextValue(fast))`.

Why this is guaranteed to work, and why it needs no memory: once **both** cursors are inside the
cycle (which happens after at most `tail_length` iterations, since `fast` is strictly ahead of
`slow` and both are pulled into the cycle), consider the gap between them measured *along* the
cycle. Each iteration, `fast` gains exactly one position on `slow`. A quantity that increases by
exactly 1 each step, inside a cycle of length `L`, must hit a multiple of `L` within `L` steps —
and gap ≡ 0 (mod L) means the two cursors are on the same node. So they meet, in at most
`tail + L` iterations, using two integer variables.

The problem-specific twist: because `1` is a **fixed point**, the "cycle" for a happy number is
a self-loop of length 1. So we do not even need the cursors to meet in that case — `fast` will
land on 1 and stay there, and `fast == 1` is a cheaper and earlier exit condition. That gives
the loop two exit conditions, and each one carries a definite verdict:

- exits because `fast == 1` → happy;
- exits because `slow == fast` (and `fast != 1`) → stuck in a cycle that is not `{1}` → unhappy.

## What complexity does that remove?

- Wish 1 removes the quadratic scan: **O(k²) → O(k)** time.
- Wish 2 removes the storage entirely: **O(k) → O(1)** space, with the time bound unchanged.
  The hare does roughly 3× the digit-sum work per iteration (two calls versus one, plus the
  tortoise's one), so we pay a small constant factor in time to eliminate all of the memory.

Total: from `O(k²)` time and `O(k)` space down to `O(k)` time and `O(1)` space — and since the
dominant remaining cost is the very first digit-sum on the ten-digit input, the honest overall
bound is **O(log n) time, O(1) space**.

---

# 7. Optimal Approach

## Core Idea

Never store the trajectory. Run two cursors over the same sequence at speeds 1 and 2, starting
the hare one step ahead of the tortoise. Stop when the hare reaches the fixed point `1`, or when
the two cursors collide. The exit condition tells you the answer.

## Why This Works

Three facts, stacked:

1. **The sequence is eventually periodic.** From section 4: after one step every value is at
   most 810, so the trajectory lives in a finite set and a deterministic map on a finite set must
   repeat.
2. **A tortoise-and-hare pair always meets inside the cycle.** Once both are in the cycle, the
   hare closes the gap by exactly one node per iteration, so the gap reaches `0 mod L` within
   `L` iterations. Neither cursor can "jump over" the other in a way that matters, because the
   gap is measured modulo the cycle length and decreases by exactly one each step.
3. **Happy ⟺ the cycle is `{1}`.** `nextValue(1) == 1`, so if the trajectory ever touches 1 it
   is trapped at 1. So checking `fast == 1` is a complete test for happiness — no other cycle
   can contain 1, because 1's only outgoing edge points at itself.

Fact 3 is why we may exit early on `fast == 1` rather than waiting for a collision: the hare
reaches 1 no later than the tortoise would, and once it is there it never leaves.

There is one subtlety worth stating because it is where a hand-wave could hide: **can the
cursors collide at a value other than 1 on a trajectory that is actually happy?** No. A collision
means `slow` and `fast` occupy the same node, which (as in fact 2) can only happen once both are
inside the cycle. If the trajectory is happy, its cycle is `{1}`, so the collision value *is* 1 —
and in that case the `fast != 1` test would already have ended the loop. Either exit reports
`True`. The two conditions cannot disagree.

## Invariant

**At the top of every iteration, `slow` is the value of the sequence after `t` steps from `n`
and `fast` is the value after `2t + 1` steps, for the iteration counter `t = 0, 1, 2, …`; and
neither has yet satisfied an exit condition (`fast != 1` and `slow != fast`).**

Two consequences fall out:

- `fast` is always strictly ahead of `slow` in step count (`2t + 1 > t` for all `t >= 0`), which
  is why the hare must be initialised **one step ahead**, not equal. If both start at `n`, the
  invariant is violated at `t = 0`: `slow == fast` immediately, the loop body never runs, and
  the function returns `n == 1` for every input.
- The difference in step counts is `t + 1`, which grows by exactly one per iteration — this is
  the "gap closes by one per step" fact that guarantees a meeting.

---

# 8. Step-by-Step Optimal Algorithm

1. Write a helper `nextValue(number)` that returns the sum of the squares of the decimal digits:
   repeatedly `divmod(number, 10)` to peel off the last digit, accumulate `digit * digit`, and
   stop when the remaining number is 0.
2. Set `slow = n`.
3. Set `fast = nextValue(n)` — **one step ahead**, not equal to `slow`.
4. Loop while both of these hold: `fast != 1` **and** `slow != fast`.
5. &nbsp;&nbsp;Advance the tortoise one step: `slow = nextValue(slow)`.
6. &nbsp;&nbsp;Advance the hare two steps: `fast = nextValue(nextValue(fast))`.
7. When the loop exits, return `fast == 1`.

Step 7 must test **`fast`**, not `slow`. If the loop ended because the hare hit the fixed point,
the tortoise is still somewhere back in the tail — for `n = 19` it is sitting on 68 — so
`slow == 1` would return `False` on a happy number. This is the single easiest way to get this
solution wrong.

---

# 9. Optimal Python Solution

```python
class Solution:
    def isHappy(self, n: int) -> bool:
        slow = n
        fast = self.nextValue(n)

        # Stop as soon as the fast runner lands on 1 (which is a fixed point) or
        # the two runners meet, which can only happen inside a cycle.
        while fast != 1 and slow != fast:
            slow = self.nextValue(slow)
            fast = self.nextValue(self.nextValue(fast))

        return fast == 1

    def nextValue(self, number: int) -> int:
        total = 0
        while number > 0:
            number, digit = divmod(number, 10)
            total += digit * digit
        return total
```

---

# 10. Optimal Complexity

## Time Complexity

**O(log n).** The derivation has two distinct pieces, and they are dominated by different things:

*Cost per `nextValue` call.* It runs one `divmod` per decimal digit, so it is `O(d)` where
`d = floor(log10(number)) + 1`. For the initial `n` that is `O(log n)` — at most 10 iterations
here. For every value produced afterwards, the number is at most 810, i.e. at most three digits,
so each later call is **O(1)**.

*Number of iterations.* By section 4, from step two onward the sequence lives inside `[1, 810]`.
The loop ends when the two cursors collide, which takes at most `tail + L` iterations where
`tail + L` cannot exceed the number of distinct reachable values, `< 811`. So the iteration count
is bounded by a constant. (Measured: across every start in `1..100000`, the loop body executes at
most **15** times.)

Multiplying out: one `O(log n)` call to seed `fast`, plus a constant number of iterations each
doing three `O(1)` calls. **O(log n)** overall, where the `log n` is entirely the cost of reading
the digits of the original input.

## Space Complexity

**O(1).** Two integer cursors and a couple of accumulator variables in the helper. Nothing is
stored per step, there is no recursion, and — unlike the set-based version — memory does not grow
with the trajectory length. This is the entire reason to prefer Floyd's here.

---

# 11. Why Is This Optimal?

Yes, with a defensible argument for both resources.

**Time.** Any correct algorithm must read all `d` digits of `n`. If it skipped a digit, an
adversary could change that digit and flip the answer — for example `n = 19` is happy while
`n = 18` (1 + 64 = 65 → 61 → 37 → …) is not, and they differ only in the last digit. So
`Ω(log n)` digit reads are necessary, and this algorithm is `O(log n)`. Optimal up to constants.

**Space.** O(1) auxiliary is the floor; you cannot use less than a constant. So Floyd's is
space-optimal, and it is the *only* one of the three approaches here that is.

**The honest caveat.** Because the state space is capped at a few hundred values, the constants
matter more than the asymptotics in practice, and by that yardstick the hash-set version can be
*faster* on the wall clock — the hare evaluates `nextValue` twice per iteration, so Floyd does
roughly three digit-sums per step where the set version does one, in exchange for a set probe.
So the precise claim is: **Floyd's is the interview-optimal answer because it is the only
O(1)-space one**, not because it is the fastest. If the interviewer's stated priority is
readability rather than memory, the hash set is the better submission and you should say so.

---

# 12. Correctness Reasoning

**Setup.** Let `s(0) = n` and `s(t+1) = nextValue(s(t))`. The algorithm maintains
`slow = s(t)` and `fast = s(2t + 1)` at the top of iteration `t`, starting from `t = 0` where
`slow = s(0) = n` and `fast = s(1) = nextValue(n)`. Each iteration advances `slow` by one and
`fast` by two, so the relationship is preserved.

**The loop terminates.** From section 4, `s(t) <= 810` for all `t >= 1`, so all but the first
value live in a finite set `S` with `|S| < 811`. The map is deterministic, so the sequence is
eventually periodic: there is a tail of length `T` and a cycle of length `L` with
`T + L <= |S| + 1`. Once `t >= T`, both `slow` and `fast` are inside the cycle (because
`2t + 1 > t >= T`). From then on their separation along the cycle, `(2t + 1) - t = t + 1` taken
modulo `L`, increases by exactly 1 each iteration, so within `L` further iterations it is
`0 mod L` and the two cursors are on the same node — at which point `slow == fast` and the loop
exits. The loop therefore runs at most `T + L` times.

**A `True` answer is correct.** The loop returns `True` only when `fast == 1`, which means
`s(2t + 1) == 1` for some `t`. So the sequence does reach 1, and `n` is happy by definition.

**A `False` answer is correct.** The loop returns `False` only when it exited with `fast != 1`,
which means it exited on `slow == fast`, i.e. `s(t) == s(2t + 1)` with that common value not
equal to 1. Equality of two entries at different indices means the sequence is periodic from
index `t` onward with period dividing `t + 1`; in particular the value `s(t)` recurs forever, so
the trajectory is confined from index `t` onward to the finite cycle through `s(t)`. Could `1`
still appear later in that cycle? No: if `1` were in the cycle then the sequence would revisit 1
infinitely often, but `nextValue(1) == 1`, so once at 1 the sequence is constant at 1 — meaning
the whole cycle is `{1}` and the collision value would have been 1, contradicting `fast != 1`.
So 1 never appears and `n` is unhappy. ∎

**No happy number is misclassified by an early collision.** As shown above, a collision at a
value `v != 1` proves the cycle is not `{1}`. And a collision at `v == 1` cannot reach the
`return` with a wrong answer, because `fast == 1` would already have stopped the loop and
`fast == 1` returns `True`.

**The `n == 1` case.** `slow = 1`, `fast = nextValue(1) = 1`, the loop guard `fast != 1` is
false immediately, and we return `1 == 1 → True` without executing the body. Correct, and it
confirms the loop is a `while`, not a `do-while`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, already happy | `n = 1` | A `do-while` shape that takes one step before checking, moving 1 → 1 forever or reporting the wrong verdict | `fast` is initialised to `nextValue(1) = 1`, the guard fails immediately, `return fast == 1 → True` |
| Smallest unhappy number | `n = 2` | No cycle detection at all → infinite loop | Cursors collide at 42 after 7 iterations, `fast != 1`, returns `False` |
| Head of the unhappy cycle | `n = 4` | Off-by-one in Floyd's start position, or checking `slow == fast` before advancing on the very first iteration | The hare starts one step ahead at 16, so the collision only happens for a genuine cycle |
| Value containing zero digits | `n = 10`, `n = 100`, `n = 1000000000` | A digit loop written `while number:` on a value that is already 0, or `//` and `%` swapped, so zeros are mishandled | `divmod` peels digits until the number is 0; a `0` digit contributes `0*0 = 0` and is simply skipped |
| Happy but with a long tail | `n = 7` (7 → 49 → 97 → 130 → 10 → 1) | Returning `slow == 1` instead of `fast == 1` — the tortoise is still at 97 when the hare hits 1 | The return tests `fast`, which is the cursor that reached the fixed point |
| Maximum constraint | `n = 2147483647` | Fear of overflow, or a digit helper that mutates the caller's `n`; the first step is `→ 260`, then `40 → 16 → 37 …` | The first `nextValue` collapses ten digits to 260 in one call; `number` is a local parameter, so `n` is never clobbered |
| All digits equal / repunit | `n = 1111111111` | Assuming large inputs must be unhappy | Ten 1s sum to 10, then 10 → 1 → happy |
| Value that maps to itself | `n = 1` is the only such value | Believing there are other fixed points and special-casing them | The algorithm derives the fixed point from the walk; nothing is special-cased |

---

# 14. Dry Run the Optimal Solution

**Happy case: `n = 19`.** `slow` starts at 19, `fast` starts one step ahead at
`nextValue(19) = 1 + 81 = 82`.

| iteration `t` | `slow` (at `s(t)`) | `fast` (at `s(2t+1)`) | guard `fast != 1 and slow != fast` | action |
| ------------: | -----------------: | --------------------: | ---------------------------------- | ------ |
| 0 | 19 | 82 | true, true → continue | `slow → 82`, `fast → nextValue(nextValue(82)) = nextValue(68) = 100` |
| 1 | 82 | 100 | true, true → continue | `slow → 68`, `fast → nextValue(nextValue(100)) = nextValue(1) = 1` |
| 2 | 68 | **1** | `fast != 1` is **false** → exit | `return fast == 1` → **True** |

Note row 2: the tortoise is on 68 when the loop ends. Testing `slow == 1` there would answer
`False` for a happy number — this table is the proof of why the return statement checks `fast`.

**Unhappy case: `n = 2`.** The underlying sequence is
`2 → 4 → 16 → 37 → 58 → 89 → 145 → 42 → 20 → 4 → …`, whose cycle is the eight values
`4, 16, 37, 58, 89, 145, 42, 20`.

| iteration `t` | `slow` | `fast` | guard | action |
| ------------: | -----: | -----: | ----- | ------ |
| 0 | 2 | 4 | continue | `slow → 4`, `fast → 37` |
| 1 | 4 | 37 | continue | `slow → 16`, `fast → 89` |
| 2 | 16 | 89 | continue | `slow → 37`, `fast → 42` |
| 3 | 37 | 42 | continue | `slow → 58`, `fast → 4` |
| 4 | 58 | 4 | continue | `slow → 89`, `fast → 37` |
| 5 | 89 | 37 | continue | `slow → 145`, `fast → 89` |
| 6 | 145 | 89 | continue | `slow → 42`, `fast → 42` |
| 7 | 42 | **42** | `slow != fast` is **false** → exit | `return fast == 1` → **False** |

Seven iterations, two integers of memory, no history stored. The gap in step count between the
cursors grows 1, 2, 3, … and the collision lands exactly when that gap becomes a multiple of the
cycle length 8.

---

# 15. How I Would Explain This While Coding

> "First the helper, because everything depends on it: `nextValue` peels digits off with
> `divmod` by 10 and accumulates the square of each one. `divmod` gives me the quotient and the
> remainder in one call, and I loop while the number is still positive, so a trailing zero digit
> just contributes nothing.
>
> Now the main routine. I said earlier that the sequence has to become periodic, because after
> one step everything is under 810 and there are only finitely many values down there. And 1 is
> a fixed point, so 'happy' just means the loop I fall into is the one-element loop at 1. That's
> a cycle-detection problem, and the memory-free way to detect a cycle is two runners at
> different speeds.
>
> `slow` starts at `n`, `fast` starts at `nextValue(n)` — deliberately one step ahead, because
> if I start them equal the loop condition `slow != fast` is false immediately and I never take
> a step. Then each round the tortoise takes one step and the hare takes two, and I stop when
> the hare hits 1 or the two of them land on the same value. If it's the hare hitting 1, that's
> happy. If it's a collision at anything else, they're going round a loop that doesn't contain 1,
> so it's unhappy. Either way, `return fast == 1` — and it has to be `fast`, because when the
> hare reaches 1 the tortoise is still back in the tail somewhere.
>
> Time is dominated by that first digit-sum on the ten-digit input, so O(log n); space is two
> integers, so O(1)."

---

# 16. How I Should Code It in an Interview

1. **Write `nextValue` first and test it out loud** on 19 → 82 and 100 → 1. Everything else is
   built on it, and a `//` / `%` swap here is invisible later.
2. In the helper, loop `while number > 0`, not `while number != 0` on a value you might have
   made negative, and accumulate into a fresh local `total`. Take the number as a **parameter**
   so you cannot accidentally clobber the caller's `n`.
3. Initialise `slow = n` and `fast = self.nextValue(n)`.
4. Write the guard as `while fast != 1 and slow != fast:`.
5. Advance `slow` by one call and `fast` by two **nested** calls, in that order.
6. Return `fast == 1`.

Order-of-operations traps that actually bite here:

> **Start the hare one step ahead.** If you write `slow = fast = n`, then `slow != fast` is false
> before the first iteration, the body never executes, and the function silently returns
> `n == 1` — `True` only for the single input 1, `False` for everything else including 19. If
> you prefer starting both at `n`, you must restructure into a `while True:` that advances both
> cursors *before* testing them.

> **Return `fast == 1`, never `slow == 1`.** The loop can exit with the hare on 1 while the
> tortoise is still in the tail. For `n = 19` the tortoise is on 68 at that moment. This is the
> most common wrong version of the correct algorithm.

> **Check `fast != 1` before `slow != fast` — or at least understand why the order is safe
> here.** Both exit conditions are evaluated every round, and when a happy trajectory collides
> it collides *at* 1, so the two conditions agree. But putting `fast != 1` first makes the happy
> case exit at the earliest possible moment and makes the `return` statement obviously correct.

> **Advance the hare with two separate calls, not one call on a doubled value.**
> `nextValue(nextValue(fast))` is two steps of the sequence. `nextValue(fast * 2)` or
> `nextValue(fast) * 2` are different functions entirely and will silently produce garbage.

If you cannot recall Floyd's under pressure, write the hash-set version first — it is four lines
and unambiguously correct — say "this is O(k) space, and I can get it to O(1) with a
tortoise-and-hare because this is really a cycle in a functional graph", and then write the
second version. A correct set solution plus a clear statement of the improvement beats a
half-remembered Floyd's that starts both cursors in the wrong place.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
n = 1
Expected: true
The degenerate input. Catches a do-while structure that takes a step before checking,
and catches an implementation that starts the hare at n (which would return true here
by accident and false for every other happy number, hiding the bug).
```

```text
n = 19
Expected: true
The official happy example, 19 -> 82 -> 68 -> 100 -> 1. This is the test that catches
"return slow == 1": the tortoise is sitting on 68 when the loop exits.
```

```text
n = 2
Expected: false
The official unhappy example. Catches the absence of any cycle detection — without it
this test hangs forever rather than failing, which is the loudest possible signal.
```

```text
n = 4
Expected: false
The head of the unhappy cycle itself, so the tail length is zero. Catches an off-by-one
in Floyd's initialisation that only shows up when the cycle starts immediately.
```

```text
n = 1000000000
Expected: true
Ten digits, nine of them zero. Catches a digit-extraction helper that mishandles zero
digits or terminates on the wrong condition, and confirms the first step collapses a
huge input straight down to 1.
```

```text
n = 2147483647
Expected: false
The maximum constraint. First step is 260, then 40 -> 16 and into the cycle. Catches a
helper that mutates the caller's value, and confirms nothing overflows or slows down at
the top of the range.
```

---

# 18. Common Interview Mistakes

- **Writing `while n != 1` with no repeat detection.** On `n = 2` this never returns. It is not a
  wrong answer, it is a hang — and in an interview it looks like you did not think about
  termination at all, which is the one thing this problem is about.
- **Returning `slow == 1` instead of `fast == 1`.** Passes `n = 1` and `n = 2`, fails `n = 19`.
  Nasty because the two easy tests both pass.
- **Initialising `slow` and `fast` to the same value** with a `while slow != fast` guard. The
  loop body never runs.
- **Using a list instead of a set** in the memoised version and then claiming linear time. `in`
  on a list is O(k), so the real cost is O(k²).
- **Hard-coding `if n == 4: return False`** (or the whole eight-element cycle) with no
  justification. It is *correct* — those really are the only unhappy values that recur — but
  presenting a memorised constant as your primary answer tells the interviewer nothing about
  whether you can reason. Derive the bound first; then offer the constant as a micro-optimisation
  if you like.
- **Assuming the sequence might run off to infinity** and therefore adding an arbitrary
  iteration cap like `for _ in range(1000)`. It happens to pass, and it is unjustifiable: you
  cannot say what the right cap is without doing the boundedness argument, and once you have
  done that argument you do not need the cap.
- **Getting `divmod` backwards.** `divmod(n, 10)` returns `(quotient, remainder)` — the *digit*
  is the second element. Swapping them produces a completely different sequence that still
  terminates, so the bug shows up as a wrong answer rather than a crash.
- **Mutating the input inside the helper** by writing the digit loop over `self.n` or over the
  outer `n`, so the main loop's cursor is destroyed mid-flight.
- **Skipping the boundedness argument.** Even with a correct hash set, "why does this terminate?"
  is the question the interviewer is going to ask. "Because the values are eventually under 810,
  so the state space is finite" is the answer that earns the problem.

---

# 19. Pattern Recognition

## Main Pattern

**Cycle detection on an implicit functional graph — Floyd's tortoise and hare.**

The graph is never built. Each node is a value, each node has exactly one successor given by a
pure function, and we walk it with two cursors at speeds 1 and 2. The `next` pointer of a linked
list and `nextValue(x)` here are the same abstraction.

## What clues should make me think of it?

- **"Repeat this transformation until…"** with a deterministic, single-valued step function.
  One outgoing edge per state is the signature of a functional graph, and every walk in one has
  the rho shape: tail, then cycle.
- **The statement itself mentions looping forever, repeating, or never terminating.** That is
  the problem telling you the state space is finite and periodic behaviour is on the table.
- **Values are provably bounded**, or drawn from a fixed finite range (`1..n`, digits, states of
  a small machine). Bounded state + deterministic transition = guaranteed repetition.
- **A follow-up asks for O(1) space** on something you solved with a hash set. That is almost
  always a request for two pointers at different speeds.

## When should I NOT use this pattern?

- **When a node can have more than one successor.** Floyd's needs a *function*, not a relation.
  Cycle detection in a general directed graph is DFS with a recursion-stack colouring (that is
  *Course Schedule*, problem 13), not two pointers.
- **When you need the actual set of visited states** — for counting distinct values, reporting
  the path, or answering "was value `v` ever produced?". Floyd's deliberately forgets everything;
  a hash set is the right tool when the history is the deliverable.
- **When the state is expensive to recompute.** The hare evaluates the transition twice per
  iteration, so if a single step is costly (a network call, a heavy hash), storing states is
  cheaper than recomputing them.
- **When the state space is small and readability wins.** Here the reachable set is under a
  thousand values; the set version is shorter, easier to defend, and fast enough. Use Floyd's
  when memory is genuinely the constraint, or when the interviewer asks for it.

## Related pattern

**Linked List Cycle / Linked List Cycle II** is the same algorithm with `next` pointers instead
of `nextValue`, and its part II adds Floyd's second phase: after the meeting, reset one cursor
to the start and advance both at speed 1 — they meet at the cycle entrance. **Find the Duplicate
Number** is the sneakiest member of the family: it turns an array into a functional graph via
`i → nums[i]` and finds the duplicate as the cycle entrance, in O(1) space without modifying the
array. Brent's algorithm is a variant that finds the cycle with fewer transition evaluations —
worth naming if the interviewer pushes on the hare's 2× cost.

---

# 20. Interview Follow-Ups

**"Prove there is only one unhappy cycle."**
Every trajectory falls below 811 within one step, so it suffices to check the 810 starting values
`1..810` — for each, walk until a value repeats and record the cycle. Doing that yields exactly
two attractors: the fixed point `{1}` and the eight-cycle
`4 → 16 → 37 → 58 → 89 → 145 → 42 → 20 → 4`. That is a finite verification, not a hand-wave, and
it is the justification for the hard-coded variant in section 21.

**"Can you do it in O(1) space?"**
That is the shipped solution. Say the word "functional graph" and the reason writes itself.

**"What if the rule were the sum of the *cubes* of the digits?"**
The structural argument is untouched: a `d`-digit number maps to at most `729 * d`, which still
shrinks anything with five or more digits, so the state space is still finite and everything is
still eventually periodic. Both the set version and Floyd's work **verbatim** — only the helper
changes. What breaks is the hard-coded shortcut: cubes have several fixed points (153, 370, 371,
407 — the three-digit Armstrong numbers) and several cycles, so a memorised constant is worthless
while the derived algorithm is not. This is the cleanest argument for not memorising the cycle.

**"What about a different base?"**
Replace 10 with `b` in the helper. The bound becomes `(b-1)**2 * d`, which still eventually
shrinks the number, so the same finiteness argument holds — only the constants move.

**"Find the length of the cycle, or the first repeated value."**
Both are Floyd's phase two. For the cycle length, after the meeting keep one cursor fixed and
walk the other until it returns, counting steps. For the entrance (the first repeated value),
reset one cursor to `n` and advance both at speed 1; they meet at the entrance. Neither needs
extra memory.

**"How many happy numbers are there below 100?"**
Twenty: 1, 7, 10, 13, 19, 23, 28, 31, 32, 44, 49, 68, 70, 79, 82, 86, 91, 94, 97, 100. The
useful engineering answer is that if you are asked for *many* results, stop running the walk
per query and instead precompute the verdict for `1..810` once, then answer any query with one
digit-sum plus a table lookup.

**"What if `n` were arbitrary precision — thousands of digits?"**
Nothing structural changes; the first `nextValue` costs `O(d)` and immediately collapses the
value to at most `81 * d`, and one more step brings it under 811. The complexity is still
dominated by that first read of the input.

---

# 21. Alternative Optimal Approach

**The hash set — and honestly, the one to write first in an interview.**

```python
class Solution:
    def isHappy(self, n: int) -> bool:
        seen = set()

        while n != 1 and n not in seen:
            seen.add(n)
            n = self.nextValue(n)

        return n == 1

    def nextValue(self, number: int) -> int:
        total = 0
        while number > 0:
            number, digit = divmod(number, 10)
            total += digit * digit
        return total
```

- Time: **O(log n)** — same bound as Floyd's, and with a *smaller* constant, because it computes
  one digit-sum per step instead of three.
- Space: bounded by the number of distinct values in the trajectory. Since everything after the
  first step lies in `[1, 810]`, the set never exceeds ~812 entries, so under these constraints
  it is genuinely **O(1)** — though it is commonly quoted as O(log n), which is the honest bound
  if you decline to lean on the numeric cap. Either way it is asymptotically worse than Floyd's
  only in the sense that its memory tracks the trajectory rather than being a fixed two words.
- The loop condition does the whole job: exit on `n == 1` (happy) or on a repeat (unhappy), and
  the single `return n == 1` distinguishes them. Note the check `n not in seen` must be evaluated
  **before** `seen.add(n)`, which the `while` guard arranges for free.

**The memorised-cycle version**, worth knowing but not worth leading with:

```python
class Solution:
    UNHAPPY_CYCLE = {4, 16, 37, 58, 89, 145, 42, 20}

    def isHappy(self, n: int) -> bool:
        while n != 1 and n not in self.UNHAPPY_CYCLE:
            n = self.nextValue(n)
        return n == 1

    def nextValue(self, number: int) -> int:
        total = 0
        while number > 0:
            number, digit = divmod(number, 10)
            total += digit * digit
        return total
```

O(1) space, fewest operations of the three, and completely dependent on the exhaustive
verification in the first follow-up above. It is a fine *optimisation* to mention after you have
derived a general solution, and a bad *answer* to give first — it demonstrates recall, not
reasoning, and it evaporates the moment the transformation changes.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Cycle detection on an implicit functional graph (tortoise and hare)
**Brute Force:** Append every value seen to a list, scan the list each step for a repeat
**Brute Time:** O(k² + log n) — `k(k−1)/2` comparisons from the linear `in` scans
**Bottleneck:** The membership test is a linear scan (time), and the whole trajectory is stored
purely to compute one boolean (space)
**Key Insight:** A `d`-digit number maps to at most `81·d`, so after one step every value is
≤ 810 — the state space is finite, so the sequence must repeat; and since `nextValue(1) == 1`,
"happy" just means the cycle it falls into is `{1}`
**Optimal Algorithm:** `slow = n`, `fast = nextValue(n)`; advance 1 and 2 steps per round; stop
on `fast == 1` or `slow == fast`; `return fast == 1`
**Optimal Time:** O(log n) — dominated by the first digit-sum on the ten-digit input
**Optimal Space:** O(1) — two cursors, nothing stored
**Invariant:** At the top of iteration `t`, `slow == s(t)` and `fast == s(2t+1)`, so the hare is
always strictly ahead and its lead grows by exactly one per round
**Main Edge Case:** `n = 1` (loop body must never run) and `n = 2` (the only fate is the
8-cycle `4→16→37→58→89→145→42→20`)
**Main Coding Trap:** Start the hare **one step ahead**, and return `fast == 1`, never
`slow == 1` — on `n = 19` the tortoise is still on 68 when the loop exits

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no
`.py`/`.java`/`.cpp` files, no notebooks. Searching by title ("Happy Number"), by LeetCode slug
(`happy-number`), by problem number (202) and by normalised filename turned up nothing, so there
is no prior implementation to review.

If an implementation appears here later, four checks decide whether it is right: (a) does it
detect repetition at all, or does it hang on `n = 2`; (b) if it uses Floyd's, does the hare start
one step ahead of the tortoise and does the final comparison test `fast`, not `slow`; (c) if it
memoises, is the container a `set` rather than a `list`, so the membership test is genuinely
O(1); and (d) does the digit helper take its value as a parameter rather than mutating shared
state, and loop on `while number > 0` so that zero digits are handled.
