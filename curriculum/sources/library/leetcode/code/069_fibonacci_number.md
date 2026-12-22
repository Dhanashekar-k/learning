# Fibonacci Number

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/fibonacci-number
**Topics:** Math, Dynamic Programming, Recursion, Memoization
**Main Pattern:** Linear DP with a constant-size rolling state (recursion → memoise → tabulate → compress)
**CSV Position:** 69
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an integer `n` and must return `F(n)`, where the sequence is defined by exactly
three rules:

- `F(0) = 0`
- `F(1) = 1`
- `F(n) = F(n - 1) + F(n - 2)` for `n > 1`

That is the whole specification. There is no hidden requirement, no ambiguity, and no
alternative interpretation — the recurrence is handed to you in closed form.

Details that matter:

- **The base cases are 0 and 1, in that order.** Some textbooks start the sequence at
  `F(1) = F(2) = 1`. LeetCode does not. `F(0) = 0` and `F(2) = 1`, so the answers here are
  shifted relative to the "1, 1, 2, 3" convention you may have memorised. Get this wrong and
  every single answer is off by one position.
- **`n = 0` is a legal input.** `0 <= n <= 30`. This one value breaks more submissions than
  anything else in the problem, because the natural loop-based implementations want to start
  from `F(1)` and assume there is at least one step to take.
- Constraints: `0 <= n <= 30`, so `F(n) <= F(30) = 832040` — a 20-bit number. Everything fits
  in a machine word; no overflow concerns even in C++/Java (`int` is fine).

What makes it worth studying: **nothing about the answer, everything about how you get it.**
This is the smallest problem in existence where the difference between an exponential and a
linear algorithm is visible in four lines of code, which is why it is the standard vehicle for
teaching how dynamic programming is *discovered* rather than recalled. Section 6 is the
reason this file exists.

---

# 2. What Should I Say First in an Interview?

The trap in this problem is social, not technical. Everyone knows the answer. If you blurt out
"iterative with two variables, O(n), done", you have skipped the only thing being assessed —
whether you can see the repeated subproblem and name the transformation that removes it. Walk
the ladder out loud, quickly, and let the interviewer stop you when they have seen enough.

Something you could actually say:

> "The definition is recursive, so the honest starting point is the direct translation:
> `fib(n) = fib(n-1) + fib(n-2)` with base cases 0 and 1. That's correct, but it's
> exponential — the call tree re-derives the same values over and over. Let me sketch
> `fib(5)` and count: `fib(3)` gets computed twice, `fib(2)` three times, `fib(1)` five times.
> The important part is that `fib(3)` is the *same question* every time — the function is pure,
> so the answer can't change. That's the signal to cache. Once I cache, each of the `n+1`
> distinct values is computed once and the whole thing collapses to linear. And once it's
> linear top-down, I can notice that the subproblems are solved in the order 0, 1, 2, …, n
> anyway, so I don't need recursion at all — I can just fill a table. And once it's a table, I
> can notice each row only reads the two rows before it, so I don't need the table either —
> two variables suffice. That last version is O(n) time, O(1) space, and I'll write that one."

Then note the constraint honestly: "`n` is at most 30, so even the exponential version would
pass here — about 2.7 million calls, roughly 100 ms. I'd still write the linear one, and I can
say why if that's useful."

---

# 3. Clarifying Questions

Most of this problem is pinned down. The genuinely open ones:

- **Which indexing convention — is `F(0) = 0` or `F(1) = 1` the start?** The statement says
  `F(0) = 0`, but confirming it out loud shows you know the two conventions exist and that the
  answer differs by a position.
- **Will `fib` be called many times, or once?** If it is called repeatedly with different `n`,
  a cache that persists across calls turns the amortised cost per query into O(1), and that
  changes the design. If it is called once, a persistent cache is just a memory leak.
- **How large can `n` get, really?** `n <= 30` here, but the follow-up "now make it `10^18`
  mod `10^9 + 7`" is standard and changes the algorithm to fast doubling.
- **Should I return the exact integer, or is a modulus applied?** Exact here; a modulus would
  keep everything word-sized and make the O(log n) approach clearly worthwhile.

**Which constraints actually decide the algorithm:** `n <= 30` is small enough that *every*
approach on this page passes, including the exponential one — so the constraint does **not**
pick the algorithm here, which is unusual and worth noticing explicitly. `F(30) = 832040` fits
in 20 bits, so we can treat every addition as O(1) and ignore big-integer costs; that
assumption quietly stops being true in the "what if `n = 10^6`" follow-up, where the numbers
themselves grow to hundreds of thousands of bits. The only constraint that actually forces
code to change is `n >= 0` — that lower bound is what makes `n = 0` a case you must handle.

---

# 4. What Should I Notice?

### The problem hands you a recurrence, not an array

There is no input to scan, no structure to exploit, no data to search. The input is a single
number and the output is defined by a rule that refers to itself. When the *specification is a
recurrence*, the first correct solution is always the literal transcription of that recurrence
— and the interesting question is immediately "what does that transcription cost?"

### `F(n)` depends on exactly two earlier values, and on nothing else

Not on `n` itself, not on how you arrived at `F(n)`, not on any path or choice. The recurrence
has:

- **fixed, small arity** — two predecessors, always;
- **a fixed offset** — always `n-1` and `n-2`, never a variable distance.

Those two properties together are what let the state be compressed to two variables at the
end. If the recurrence were `F(n) = sum of all F(k) for k < n`, the arity would be `n` and you
would need prefix sums; if the offsets were data-dependent (`F(n) = F(n - a[n]) + …`), you
would need the whole table. Recognising *which* of these you have is the skill.

### The same subproblem is reachable by many different paths

`fib(5)` calls `fib(4)` and `fib(3)`; `fib(4)` also calls `fib(3)`. So `fib(3)` is reached two
different ways. This is the definition of **overlapping subproblems**, and it is the single
clue that separates "recursion" from "dynamic programming". A recursion whose subproblems are
all distinct (merge sort, binary search) gains nothing from a cache. One where they collide
gains everything.

### The subproblem index only ever decreases

Every recursive call goes from `k` to `k-1` or `k-2`. There are no cycles, and the natural
ordering of subproblems is just the integers `0, 1, 2, …, n`. That is what makes a bottom-up
loop possible at all — you can enumerate subproblems in dependency order without discovering
that order at runtime. In a graph DP you would have to topologically sort; here the sort is
free.

### `n <= 30` is small enough that the naive version passes

Notice this, and then notice that it does not matter. The constraint is a property of this
platform's test data, not of the algorithm. Section 5 quantifies exactly how fast that
"passes" turns into "hangs".

---

# 5. Brute-Force Approach

## Intuition

Transcribe the definition. If `n` is 0 or 1, return `n` — that covers both base cases in one
expression, since `F(0) = 0` and `F(1) = 1`. Otherwise return the sum of the two recursive
calls. This is not a strawman; it is the most defensible *first* answer, because it is
manifestly correct by construction and you can write it in ten seconds.

## Algorithm

1. If `n < 2`, return `n`.
2. Otherwise return `fib(n - 1) + fib(n - 2)`.

## Python Code

```python
class Solution:
    def fib(self, n: int) -> int:
        if n < 2:
            return n
        return self.fib(n - 1) + self.fib(n - 2)
```

## Time Complexity

Let `T(n)` be the number of calls made to compute `F(n)`. Then `T(0) = T(1) = 1` and
`T(n) = 1 + T(n-1) + T(n-2)`. Solving that recurrence gives a closed form:

> **`T(n) = 2·F(n + 1) − 1`**

(verified programmatically for every `n` from 0 to 25, and at `n = 30`, where it gives exactly
**2,692,537** calls). Since `F(n)` grows like `φⁿ / √5` with `φ = (1 + √5)/2 ≈ 1.618`, the
running time is **Θ(φⁿ)** — exponential, with base 1.618 rather than 2.

The exponential base is directly observable. Measured on this machine:
`n = 25` → 10.1 ms, `n = 28` → 42.6 ms, `n = 30` → 112.3 ms, `n = 32` → 288.2 ms. Each step of
+2 in `n` multiplies the time by about 2.6, and `φ² ≈ 2.618`. That is the growth constant
showing up in a wall clock.

A second way to see it: the recursion tree's **leaves** are exactly the calls that return 0 or
1, and the returned value `F(n)` is the sum of those leaf values. So the tree must have at
least `F(n)` leaves — the algorithm literally computes `F(n)` by adding 1 to itself `F(n)`
times. (Measured leaf count: exactly `F(n + 1)`.) You cannot do better than exponential with
this shape, because the shape *is* the number.

## Space Complexity

**O(n).** No data structures are allocated, but the call stack goes as deep as the longest
chain of `n → n-1 → n-2 → …`, which is `n` frames. At `n = 30` that is trivial; the same code
at `n = 10^5` would exceed Python's default recursion limit of 1000 long before it ran out of
time.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste is **the same subproblem being recomputed from scratch on every path that
reaches it.** Expanding `fib(5)`:

```text
fib(5)
├── fib(4)
│   ├── fib(3)
│   │   ├── fib(2) → fib(1), fib(0)
│   │   └── fib(1)
│   └── fib(2) → fib(1), fib(0)
└── fib(3)
    ├── fib(2) → fib(1), fib(0)
    └── fib(1)
```

Call counts: `fib(5)`×1, `fib(4)`×1, `fib(3)`×2, `fib(2)`×3, `fib(1)`×5, `fib(0)`×3 — fifteen
calls in total, matching `2·F(6) − 1 = 15`. Note that the counts `1, 1, 2, 3, 5` are themselves
Fibonacci numbers: the call count of `fib(n − j)` is `F(j + 1)` for `j ≥ 1`. The redundancy is
not incidental, it is exponential by construction.

At `n = 30`: **2,692,537 calls to answer 31 distinct questions.** Every one of those calls
recomputes something an earlier call already knew.

**The honest note about this specific problem.** With `n <= 30`, this code **passes on
LeetCode** — about 112 ms, comfortably inside any time limit. It is not a wrong answer. So why
will an interviewer still refuse it?

1. **Producing the number is not the deliverable.** Fibonacci exists as an interview question
   precisely because the transformation from exponential to linear is the thing being tested.
   Handing back a correct answer via the naive tree is like sorting with bubble sort and saying
   "the array is sorted, isn't it?" — technically responsive, entirely off the point.
2. **It does not degrade, it falls off a cliff.** Extrapolating from the measured call rate:
   `n = 40` is roughly **14 seconds**; `n = 50` is roughly **28 minutes**. The interviewer's
   next sentence is "now suppose `n` can be 10⁵", and there is no small fix — you have to throw
   the approach away and start over. A solution that survives exactly one follow-up question is
   not a solution.
3. **The exact same shape is the whole DP section of any interview loop.** *Climbing Stairs*,
   *House Robber*, *Decode Ways*, *Unique Paths*, *Min Cost Climbing Stairs* — all are this
   recurrence with a different combining rule. Fibonacci is where you are supposed to learn the
   move, on the cheapest possible example. Not learning it here means relearning it under
   pressure on a harder one.
4. **It burns O(n) stack for nothing.** Recursion depth is a real failure mode in Python and a
   real stack-overflow risk in C++ at scale.

---

# 6. The Key Interview Step: Brute Force → Optimal

This is the section worth memorising as a *process*, because it is the same four moves for
every DP problem you will ever see: **recurse → memoise → tabulate → compress the state.**

## What work is being repeated?

Everything except `n + 1` values.

The naive recursion makes `2·F(n+1) − 1` calls, but there are only `n + 1` distinct arguments
it could ever be called with: `0, 1, 2, …, n`. At `n = 30` that is 2,692,537 calls covering 31
distinct questions — a redundancy factor of roughly **87,000×**, growing exponentially with
`n`.

The crucial observation is *why* this repetition is pure waste. `fib` is a **pure function of
its argument**: `fib(3)` does not depend on whether it was reached via `fib(5) → fib(4) →
fib(3)` or via `fib(5) → fib(3)`. There is no context, no accumulated state, no path
dependence. The answer to "what is `F(3)`?" is 2 the first time and 2 the ten-thousandth time.

That purity is the licence to cache. Without it — if the answer depended on the caller — a
cache keyed on `n` alone would be wrong, and you would need a richer key. Half of getting DP
right is asking "what is the *full* set of things my answer depends on?" and making that the
cache key. Here it is a single integer.

## What information do I wish I had?

> "When I'm asked for `F(k)` and I have already answered that exact question before, I wish I
> could just hand back the previous answer instead of rebuilding the whole subtree beneath it."

That wish is the definition of **memoisation**. And notice the wish is only useful *because*
the question recurs — which is exactly the **overlapping subproblems** property. Merge sort's
recursion never asks the same question twice, so caching it would buy nothing but memory. The
diagnostic question to ask of any recursion is: *do two different branches ever call me with
identical arguments?* If yes, cache. If no, don't bother.

The second property DP needs is already visible: **optimal substructure** — the answer to a
problem is assembled from the answers to strictly smaller subproblems by a fixed rule
(`a + b`). Fibonacci is the minimal example where both properties are visible in one picture,
which is exactly why it is the teaching example.

## What data structure or technique provides that?

**Step 1 — a cache keyed by the subproblem (top-down memoisation).**

A dictionary (or an array of size `n + 1`) from `k` to `F(k)`. Before doing any work, look up;
after doing work, store.

```python
class Solution:
    def fib(self, n: int) -> int:
        cache = {0: 0, 1: 1}

        def solve(k: int) -> int:
            if k not in cache:
                cache[k] = solve(k - 1) + solve(k - 2)
            return cache[k]

        return solve(n)
```

Seeding the cache with both base cases removes the need for a separate `if k < 2` branch — the
base cases *are* cache entries, which is a nice way to see that base cases and memo entries are
the same kind of object.

Why this is linear, stated precisely: think of the recursion not as a tree but as a **directed
acyclic graph**, where node `k` has edges to `k-1` and `k-2`. That DAG has `n + 1` nodes and at
most `2n` edges. With the cache, each node's body executes **at most once** (the first time it
is requested), and each edge is traversed at most once (a cache hit is O(1) and expands
nothing). Total work is `Θ(nodes + edges) = Θ(n)`.

The exponential blow-up was never in the *problem*. It was in the *traversal*: we were
re-expanding a DAG as though it were a tree, and the tree is exponentially larger than the DAG
it unrolls.

The Python shorthand for this is `@functools.lru_cache(maxsize=None)` (or `@cache` on 3.9+) on
a plain recursive function. It is the same mechanism. Write the explicit dictionary in an
interview anyway — it proves you know what the decorator does, and it keeps the cache's
lifetime obvious.

**Step 2 — notice the recursion is no longer doing anything useful (bottom-up tabulation).**

With the cache in place, ask what order the subproblems actually get solved in. `solve(n)`
descends to `solve(n-1)`, which descends to `solve(n-2)`, all the way to the base cases, and
then the values are filled in on the way back up: `F(2)`, then `F(3)`, then `F(4)`, … The
recursion's only job was to *discover* the order `0, 1, 2, …, n`.

But we already know that order. Every edge in the DAG points from a larger index to a smaller
one, so the integers in increasing order are a valid topological sort — available for free,
without running anything. So drop the recursion and fill a table directly:

```python
class Solution:
    def fib(self, n: int) -> int:
        if n < 2:
            return n

        table = [0] * (n + 1)
        table[1] = 1
        for k in range(2, n + 1):
            table[k] = table[k - 1] + table[k - 2]

        return table[n]
```

Same Θ(n) time, and three things improve:

- **No call stack.** The memoised version still recurses `n` deep before the first cache write.
  Measured: under Python's default recursion limit of 1000, the memoised version above dies
  with `RecursionError` at exactly **`n = 999`**; the loop version has no such ceiling and
  computes `F(20000)` without complaint.
- **No hashing.** Array indexing beats dictionary lookup by a solid constant factor.
- **The dependency order is explicit in the code**, which makes the invariant easy to state and
  easy to check.

The `if n < 2` guard is not decoration: without it, `table[1] = 1` raises `IndexError` when
`n == 0`, because `table` has length 1. (Verified — the guardless version really does throw.)
That is the `n = 0` edge case biting for the first time.

**Step 3 — notice most of the table is dead (state compression).**

Look at what the loop reads: computing `table[k]` touches `table[k-1]` and `table[k-2]` and
nothing else. Once `k` has moved past an entry by two positions, that entry is never read
again — but we are still paying `Θ(n)` memory to keep all of it alive.

So keep a **sliding window of exactly two values**:

```python
prev, curr = 0, 1
for _ in range(n):
    prev, curr = curr, prev + curr
return prev
```

Space drops from Θ(n) to **Θ(1)**, and the table disappears entirely. This is the general move:
*if the recurrence reaches back at most `d` positions, you need at most `d` slots of state, not
`n`.* It is what turns the O(m·n) DP table for edit distance into two rows, and the 2-D
knapsack table into one row.

**When you must not compress:** if the problem asks you to *reconstruct* the path — "which
choices produced this answer?" — you need the full table to walk backwards through. Compression
throws away exactly the information a reconstruction needs. Here we only want the final number,
so it is free.

## What complexity does that remove?

| Stage | Time | Space | What changed |
| ----- | ---- | ----- | ------------ |
| Naive recursion | Θ(φⁿ) ≈ Θ(1.618ⁿ) | O(n) stack | — |
| + memoisation | Θ(n) | O(n) cache + O(n) stack | Each of `n+1` subproblems solved once |
| + tabulation | Θ(n) | O(n) table, no stack | Recursion replaced by the known topological order |
| + state compression | Θ(n) | **Θ(1)** | Only two live values are ever read |

The first arrow is the one that matters: **exponential to linear**, removing a factor of about
87,000 at `n = 30` and turning an estimated 28 minutes at `n = 50` into a few microseconds. The
next two arrows are polish — same time class, better constants and better space — but they are
polish you should be able to perform on demand, because a great many "hard DP" problems are
solved by exactly this ladder applied to a slightly bigger recurrence.

---

# 7. Optimal Approach

## Core Idea

Walk the sequence forward from the base pair, keeping only the two most recent values. Start
holding `(F(0), F(1)) = (0, 1)`. Each iteration slides the window one step: the new pair is
`(F(k+1), F(k+2)) = (curr, prev + curr)`. Do that `n` times and the left element of the pair is
`F(n)`.

## Why This Works

The recurrence needs precisely two predecessors, so a two-element window is exactly sufficient
and exactly necessary. Sliding it forward one position per iteration reproduces the sequence
term by term, in the same order the definition builds it, with each term computed by one
addition.

Iterating `n` times starting from index 0 lands on index `n` — and it does so with zero special
cases. `n = 0` performs no iterations and returns the initial `prev`, which is `F(0) = 0`. The
base cases are handled by the *initial value of the state*, not by a branch. That is why this
formulation is preferable to the common `if n < 2: return n` + `for k in range(2, n + 1)`
alternative: it has one less thing to get wrong.

## Invariant

**After `k` iterations of the loop, `(prev, curr) == (F(k), F(k + 1))`.**

- *Base*: before any iteration, `k = 0` and `(prev, curr) = (0, 1) = (F(0), F(1))`. ✓
- *Step*: assume it holds after `k` iterations. The next iteration computes, simultaneously,
  `prev' = curr = F(k+1)` and `curr' = prev + curr = F(k) + F(k+1) = F(k+2)` by the recurrence.
  So `(prev', curr') = (F(k+1), F(k+2))`, which is the invariant with `k+1`. ✓
- *Termination*: the loop runs exactly `n` times, so on exit `(prev, curr) = (F(n), F(n+1))`
  and `return prev` returns `F(n)`. ✓

The word **simultaneously** in the step is load-bearing, and it is where the classic bug lives.
See section 16.

---

# 8. Step-by-Step Optimal Algorithm

1. Initialise `prev = 0` and `curr = 1`. These are `F(0)` and `F(1)`. Do **not** add a base-case
   branch — the initial values are the base cases.
2. Repeat `n` times (`for _ in range(n)`), ignoring the loop counter; only the number of
   iterations matters, not its value:
3. &nbsp;&nbsp;Simultaneously set `prev = curr` and `curr = prev + curr`, using the **old**
   `prev` in the sum. In Python this is the single statement
   `prev, curr = curr, prev + curr`, which evaluates the entire right-hand side into a tuple
   before assigning either name.
4. After the loop, return `prev`, which now holds `F(n)`.

Reading the loop as "slide the window forward one term" rather than "compute `F(k)`" is what
makes the off-by-one impossible to get wrong: you slide `n` times, so you end up `n` terms
along from where you started, which was term 0.

---

# 9. Optimal Python Solution

```python
class Solution:
    def fib(self, n: int) -> int:
        # After k iterations, (prev, curr) == (F(k), F(k + 1)).
        prev, curr = 0, 1

        for _ in range(n):
            prev, curr = curr, prev + curr

        return prev
```

---

# 10. Optimal Complexity

## Time Complexity

**Θ(n)**, under the standard assumption that an addition costs O(1).

Derivation: the loop body executes exactly `n` times — not "at most", exactly, since `range(n)`
is fixed and nothing breaks early. Each body is one tuple construction, one addition and two
name rebindings, all constant-time. There is no recursion, no allocation that grows, and no
data structure to search. Total: `n × Θ(1) = Θ(n)`, i.e. exactly `n` additions to produce
`F(n)` — one addition per term of the sequence, which is the minimum for a term-by-term method.

The O(1)-per-addition assumption is genuinely valid at these constraints: `F(30) = 832040`
occupies 20 bits, well inside a machine word. It stops being valid for large `n`, and section 11
says what that costs.

## Space Complexity

**Θ(1).** Two integer variables and a loop counter, regardless of `n`. No table, no cache, no
call stack — the iterative form is what removes the recursion depth, which is why this version
computes `F(20000)` while the memoised recursive version raises `RecursionError` at `n = 999`.

At these constraints the values themselves are word-sized, so "Θ(1) space" is literally true.
For very large `n` the two integers each occupy `Θ(n)` bits, so the honest statement becomes
"Θ(1) *machine words* under the unit-cost model, Θ(n) bits under bit complexity" — a
distinction worth one sentence if the interviewer pushes on large inputs.

---

# 11. Why Is This Optimal?

Careful here, because the tempting answer is wrong. **The Θ(n) loop is the standard
interview-optimal solution, not the asymptotic optimum.** Two different models give two
different verdicts, and knowing both is the point:

**Under the unit-cost model** (each addition is O(1), which is correct for `n <= 30`):
Θ(n) is *not* optimal. Fast doubling (section 21) computes `F(n)` in **Θ(log n)** arithmetic
operations, using the identities `F(2m) = F(m)·(2F(m+1) − F(m))` and
`F(2m+1) = F(m)² + F(m+1)²` to halve `n` at each step. Matrix exponentiation of
`[[1,1],[1,0]]` achieves the same bound. So the loop is beaten, and by an exponential factor
in the size of the *input encoding* (`n` written in binary is `log n` bits, so Θ(n) is actually
exponential in the input length).

**Under bit complexity** (the honest model for large `n`, where big-integer arithmetic is not
free): `F(n)` has `⌈n · log₂φ⌉ ≈ 0.694n` bits — measured: `F(10000)` has 6942 bits, a ratio of
0.6942. Simply *writing down the answer* therefore requires Ω(n) bit operations, so no
algorithm of any kind can be sub-linear in `n` bit-wise. The iterative loop performs `n`
additions on numbers of up to 0.694n bits, giving **Θ(n²)** bit operations; fast doubling
performs Θ(log n) multiplications of numbers with up to Θ(n) bits, giving Θ(M(n)) — around
Θ(n log n) with a fast multiplication algorithm. So fast doubling wins in this model too, but
neither reaches the Ω(n) floor except asymptotically.

**So why write the loop?** Because at `n <= 30` the difference is 30 additions versus 5
recursive steps — unmeasurable — while the loop is four lines, has no base-case subtleties, and
can be narrated and debugged live. The tradeoff is explicit: you are giving up an asymptotic
improvement that is worth nothing at this input size in exchange for an implementation that
cannot go wrong. Say that out loud, mention fast doubling exists and when it starts mattering
(large `n`, or `n` up to 10¹⁸ under a modulus), and you have covered both.

---

# 12. Correctness Reasoning

**The base cases are produced without a branch.** For `n = 0`, `range(0)` is empty, the loop
body never runs, and `prev` still holds its initial `0 = F(0)`. For `n = 1`, one iteration
gives `(prev, curr) = (1, 0 + 1) = (1, 1) = (F(1), F(2))`, and `prev = 1 = F(1)`. Both required
base cases fall out of the initial state and the loop count, which is why no `if n < 2` guard
appears anywhere in the optimal code.

**The recurrence is applied exactly.** By the invariant of section 7, the state after `k`
iterations is `(F(k), F(k+1))`, and the update sets the new second component to
`prev + curr = F(k) + F(k+1)`, which is `F(k+2)` **by the problem's own definition** for
`k + 2 > 1` — always true, since `k >= 0`. No step ever applies the recurrence to an index
below 2, so the definition is never used outside its stated domain.

**The count is right.** The invariant is indexed by the number of completed iterations, and the
loop completes exactly `n` of them (`range(n)` yields `n` values and there is no `break`,
`continue` or mutation of the loop variable). Therefore the final state is `(F(n), F(n+1))` and
the returned `prev` is `F(n)`.

**The simultaneous assignment is essential, not stylistic.** `prev, curr = curr, prev + curr`
builds the tuple `(curr, prev + curr)` from the *current* values first, then unpacks. Splitting
it into `prev = curr` followed by `curr = prev + curr` destroys `prev` before it is read, so
the second statement computes `curr + curr`. That variant returns `2^(n-1)` instead of `F(n)`
for all `n >= 2` — verified across `n` from 2 to 19, with the first divergence at `n = 2`
(returns 2, should be 1). It is not a rounding error, it is a different sequence.

**It terminates.** A bounded `for` loop over a fixed range, with no recursion and no back edges.

**Cross-checks performed.** All five implementations on this page (naive, memoised, tabulated,
rolling pair, fast doubling) were run against an independent oracle for every `n` in the legal
range `0…30`, and the three non-exponential ones agree for 400 random `n` up to 3000. The
returned values were additionally checked to satisfy `F(n) = F(n-1) + F(n-2)` directly for
`2 <= n <= 30`, and the base cases `F(0) = 0`, `F(1) = 1`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `n = 0` — the single most-failed input | `fib(0)` → `0` | Table version raises `IndexError` on `table[1] = 1` when the array has length 1; loops starting at `k = 2` return the wrong seed | Zero iterations; returns the initial `prev = 0` |
| `n = 1` | `fib(1)` → `1` | Returning 0 because the loop was written to stop one term short | One iteration → `(1, 1)`; returns `1` |
| `n = 2` — first time the recurrence fires | `fib(2)` → `1` | Confusing the `F(1)=F(2)=1` convention and returning 2 | `(0,1) → (1,1) → (1,2)`; returns `prev = 1` |
| `F(5) = 5` coincidence | `fib(5)` → `5` | A stub that just does `return n` passes this test *and* `n = 0, 1` | Genuinely computed; a `return n` stub fails at `n = 2`, 3, 4, 6 |
| Sequential instead of simultaneous update | `fib(5)` | `prev = curr` then `curr = prev + curr` yields `2^(n-1)` = 16 | Single tuple assignment evaluates the RHS before rebinding |
| Maximum constraint | `fib(30)` → `832040` | None for the loop; the naive recursion needs 2,692,537 calls (~112 ms) | 30 iterations, ~30 additions |
| Recursion depth (for the top-down variants) | memoised `fib(20000)` | `RecursionError` at `n = 999` under the default limit of 1000 | Iterative form has no stack at all |
| Cache reused across calls | `def fib(self, n, memo={})` | Mutable default persists between test cases | No cache exists; each call is independent |

Two of these deserve the extra sentence.

**`F(5) = 5` is a genuinely dangerous coincidence.** The fixed points of `F` are `n = 0, 1, 5`,
so a broken implementation that returns `n` unchanged passes at three of the values you are
most likely to test by hand. Always include an `n` that is neither a base case nor 5 — `n = 6`
→ 8 is the cheapest good check.

**The persistent-cache habit.** `def fib(self, n, memo={})` and a class-level `@lru_cache` both
keep the cache alive between calls. For Fibonacci that is *harmless and even beneficial* —
`fib` is a pure function of `n`, so a stale entry is still correct, and repeated queries get
faster. But the habit is wrong: apply it to a function whose answer depends on anything else
(a grid, a graph, a `self` field) and you will silently return the previous test case's answer.
`@lru_cache` on a **method** also keeps `self` referenced forever, which is a genuine memory
leak in long-lived code. Define the cache inside the call, as the section 6 version does.

---

# 14. Dry Run the Optimal Solution

`n = 6`, expected `F(6) = 8`.

Start: `prev, curr = 0, 1`, which is `(F(0), F(1))`.

| Iterations done `k` | `prev` | `curr` | Means | Next update computes |
| ------------------: | -----: | -----: | ----- | -------------------- |
| 0 (before the loop) | 0 | 1 | `(F(0), F(1))` | `(1, 0+1)` |
| 1 | 1 | 1 | `(F(1), F(2))` | `(1, 1+1)` |
| 2 | 1 | 2 | `(F(2), F(3))` | `(2, 1+2)` |
| 3 | 2 | 3 | `(F(3), F(4))` | `(3, 2+3)` |
| 4 | 3 | 5 | `(F(4), F(5))` | `(5, 3+5)` |
| 5 | 5 | 8 | `(F(5), F(6))` | `(8, 5+8)` |
| 6 | 8 | 13 | `(F(6), F(7))` | loop ends |

`range(6)` is exhausted, so we return `prev = 8` = `F(6)`. ✓

Two things to read off this table. First, `curr` runs one term ahead of the answer the whole
way — that is the invariant made visible, and it is why the return is `prev` and not `curr`.
Second, trace `n = 0`: the loop never runs, the table stops at its first row, and `prev = 0` is
returned. The base case needed no code.

---

# 15. How I Would Explain This While Coding

> "I'll start from the definition itself, because that's the honest baseline: `fib(n-1) +
> fib(n-2)` with `n < 2` returning `n`. That's exponential — `2·F(n+1) − 1` calls, about 2.7
> million at `n = 30` — because `fib(3)` and everything below it gets rebuilt on every path
> that reaches it. The fix is that `fib` is a pure function of `n`, so the answer to a repeated
> question can't have changed; I can cache it. With a cache, each of the `n+1` distinct
> subproblems is solved once and the whole thing is linear.
>
> Then I'd notice the recursion isn't earning its keep any more. Its only job was to figure out
> the order to solve subproblems in, and that order is just 0 up to `n`, which I already know.
> So I fill a table left to right instead — same complexity, no stack.
>
> And then the last squeeze: each table entry only ever reads the two before it, so I don't
> need the table, just two variables. I'll write that. `prev, curr = 0, 1`, loop `n` times,
> `prev, curr = curr, prev + curr`, return `prev`. Starting at `(F(0), F(1))` and sliding `n`
> times lands me on `F(n)`, and it handles `n = 0` for free because the loop just doesn't run.
> The one thing I want to be careful about is that the swap has to be simultaneous — if I write
> it as two separate statements I clobber `prev` and end up computing powers of two."

---

# 16. How I Should Code It in an Interview

1. Write `prev, curr = 0, 1` and **say what they mean**: "these are `F(0)` and `F(1)`". Naming
   the invariant as you initialise it is what makes the rest of the code obviously correct.
2. Write `for _ in range(n):` — underscore, because the counter's *value* is never used, only
   the iteration count. That signals to the reader that the loop is a repetition, not an
   indexing walk, and it removes any temptation to write `nums[i]`-style off-by-one arithmetic.
3. Write the update as **one** statement: `prev, curr = curr, prev + curr`.
4. Return `prev`.
5. Sanity-check `n = 0` and `n = 2` out loud before saying done. Those two take five seconds and
   catch the two real bugs.

Order-of-operations traps that actually bite here:

> **The update must be simultaneous.** `prev, curr = curr, prev + curr` builds the whole
> right-hand tuple from the old values, then rebinds both names. Written as two lines —
> `prev = curr` then `curr = prev + curr` — the second line uses the *new* `prev`, so it
> computes `curr + curr` and the sequence becomes `1, 2, 4, 8, …`. Verified: that variant
> returns `2^(n-1)` for every `n >= 2`. It still passes `n = 0` and `n = 1`, so a quick
> two-case sanity check will not catch it. If you must use separate statements, save the old
> value first: `temp = prev + curr; prev = curr; curr = temp`.

> **Loop `n` times and return `prev`; don't loop to `n` and return `curr`.** The alternative
> formulation (`if n < 2: return n` then `for k in range(2, n + 1)`) is also correct, but it
> needs an explicit base-case branch, and forgetting that branch is the `n = 0` `IndexError` in
> the table version. Prefer the formulation whose base cases live in the initial state.

> **If you go bottom-up with an array, guard `n < 2` before touching `table[1]`.** `[0] * (n+1)`
> has length 1 when `n = 0`, so `table[1] = 1` raises `IndexError`. This is the exact failure
> mode confirmed in testing.

> **If you memoise, create the cache inside the call.** Not as a mutable default argument, not
> as a class attribute, not as `@lru_cache` on a method. Correct here by luck; a bad reflex
> everywhere else.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
n = 0
Expected: 0
The single most-failed input. Catches a loop that assumes at least one step, and catches the
bottom-up table version that writes table[1] into a length-1 array (IndexError).
```

```text
n = 1
Expected: 1
The other base case. Catches an implementation that returns F(n-1) — off-by-one in the number
of iterations, or returning `prev` when the loop was written to run n-1 times.
```

```text
n = 2
Expected: 1
The first n where the recurrence actually fires, and the first divergence point for the
sequential-swap bug (which returns 2). Also catches the F(1)=F(2)=1 indexing convention mix-up.
```

```text
n = 6
Expected: 8
Neither a base case nor a fixed point. Catches a `return n` stub, which passes n = 0, 1 and 5.
```

```text
n = 30
Expected: 832040
Maximum constraint. Confirms the loop bound reaches all the way, and is the input where the
naive recursion's 2,692,537 calls (~112 ms) show up as a measurable difference.
```

```text
for n in 2..30: assert fib(n) == fib(n-1) + fib(n-2)
Expected: all pass
A property test rather than a value test. Catches any implementation that is internally
consistent but shifted by a position — the most likely remaining failure mode once the
individual values look plausible.
```

---

# 18. Common Interview Mistakes

- **Shipping the naive recursion because it passes.** It does pass at `n <= 30`. It is still the
  wrong answer to the question actually being asked, and it collapses at `n = 40`.
- **Splitting the tuple swap into two statements**, silently computing `2^(n-1)`. The most
  common *implementation* bug in this problem, and one that survives testing `n = 0` and `n = 1`.
- **Mishandling `n = 0`.** Either an `IndexError` from a pre-sized table, or a loop that runs at
  least once and returns `F(1)`. Test it first, every time.
- **Using the `F(1) = F(2) = 1` convention** from mathematics textbooks. LeetCode defines
  `F(0) = 0`, so every answer would be shifted by one index.
- **Reaching for Binet's closed form**, `round(φⁿ / √5)`. It is exact for small `n` but it is a
  floating-point computation: measured, it is correct for every `n` from 0 to 70 and **first
  gives the wrong answer at `n = 71`**. It happens to be safe at `n <= 30`, but presenting an
  approximation as an exact-integer algorithm invites exactly the follow-up you do not want.
- **Claiming O(1) time for the closed form.** `φⁿ` is a power, not a constant-time operation,
  and the result needs Θ(n) bits regardless.
- **Making the cache persist across calls** via a mutable default argument or class attribute.
  Harmless here, wrong in general, and interviewers who spot it will ask about the case where
  it is not harmless.
- **Not being able to say which properties license the DP.** "Overlapping subproblems" plus
  "optimal substructure" — being able to point at both in this specific recursion is what makes
  the answer transferable to the DP problems that are actually hard.

---

# 19. Pattern Recognition

## Main Pattern

**Linear DP with a constant-size rolling state**, reached by the standard four-step ladder:
recursion → memoisation (top-down) → tabulation (bottom-up) → state compression.

## What clues should make me think of it?

- **The problem statement *is* a recurrence**, or trivially becomes one ("in how many ways can
  you reach step `n` if you can climb 1 or 2 at a time?" is this exact recurrence in disguise).
- **The recursion tree has colliding branches** — two different call paths arrive at the same
  argument. That collision is the entire signal for memoisation. If nothing collides, caching
  buys nothing.
- **Each state depends on a fixed, small number of previous states at fixed offsets.** Two
  predecessors at `k-1` and `k-2` here. That fixed-offset property is what makes the final
  compression to O(1) space legal.
- **Subproblem indices strictly decrease**, so the dependency graph is acyclic with an obvious
  topological order — you can go bottom-up without a real topological sort.
- **The answer is a single value, not a reconstruction.** If you needed the sequence of choices,
  you would keep the table.

## When should I NOT use this pattern?

- **When subproblems don't overlap.** Merge sort and binary search recurse but never repeat an
  argument; memoising them adds memory and buys zero time.
- **When the state depends on the whole prefix**, e.g. `F(n) = Σ F(k) for k < n`. The window
  trick fails; you need a running prefix sum (which is a different, also-linear technique) or the
  full table.
- **When you need to reconstruct the path.** Compressing to two variables destroys the
  information required to walk backwards through the choices — keep the table and pay the O(n).
- **When `n` is enormous and the recurrence is linear with constant coefficients.** Then this
  pattern's Θ(n) is beaten by matrix exponentiation / fast doubling in Θ(log n) — see section 21.
  That is the specific escape hatch for "n up to 10¹⁸, answer mod 10⁹+7".
- **When the state space is genuinely exponential** (subset DP, TSP). Memoisation still helps,
  but "linear DP" is the wrong mental model and O(2ⁿ·n) is the target.

## Related pattern

***Climbing Stairs*** is this problem with the answers relabelled: the number of ways to reach
step `n` taking 1 or 2 steps at a time is `F(n + 1)`. ***House Robber*** is the same skeleton
with `max` instead of `+` and a skip constraint; ***Min Cost Climbing Stairs*** adds weights.
All four are solved by the identical ladder and all four compress to O(1) space, so once you
can perform the ladder on Fibonacci you can perform it on the whole family. The generalisation
in the other direction is **any linear recurrence with constant coefficients**, for which the
companion-matrix power gives Θ(log n) — Fibonacci is just the 2×2 case.

---

# 20. Interview Follow-Ups

**"What if `n` can be 10⁶?"**
The iterative loop still works and needs no changes, but the unit-cost assumption dies:
`F(10⁶)` has about 694,000 bits, so each of the million additions is on huge integers and the
real cost is Θ(n²) bit operations — a few seconds in Python, not microseconds. Recursion of any
kind is out (stack depth). If only the value mod some `m` is needed, everything stays word-sized
and the loop is genuinely Θ(n).

**"What if `n` can be 10¹⁸, answer mod 10⁹+7?"**
Fast doubling or matrix exponentiation, with every operation taken mod `m` — Θ(log n)
multiplications, about 60 steps. This is the standard competitive-programming form. (If `m` is
fixed and small, the **Pisano period** — the period of Fibonacci mod `m` — lets you reduce `n`
first, but computing that period is usually more trouble than the log-time algorithm.)

**"The function will be called a million times with different `n`. Optimise for that."**
Precompute a table of all `F(k)` for `k <= max n` once, then answer each query in O(1) by index.
Amortised O(1) per query, Θ(max n) memory. This is the one situation where the *persistent*
cache is the right design rather than a bad habit — and note it flips the decision made in
section 13, which is why "how often is this called?" is a real clarifying question.

**"Do it with O(1) space and no loop."**
Binet's formula, `F(n) = round(φⁿ / √5)`. Push back honestly: it is floating point, and measured
against exact values it is correct for `n <= 70` and **wrong from `n = 71` onward** in IEEE
double precision. It is not an exact algorithm, and `φⁿ` is not a constant-time operation.

**"What about negative `n`?"**
Out of constraints here, but the sequence extends: `F(−n) = (−1)^(n+1) · F(n)`. Worth knowing
that the recurrence runs backwards as `F(k−2) = F(k) − F(k−1)`.

**"Prove your loop is correct."**
Give the section 7 invariant — `(prev, curr) == (F(k), F(k+1))` after `k` iterations — with the
base case and the inductive step. Being able to produce a two-line induction on demand is a
notably stronger answer than tracing an example.

---

# 21. Alternative Optimal Approach

**Fast doubling — Θ(log n) arithmetic operations.**

Built from two identities, both derivable from the matrix form `[[1,1],[1,0]]ⁿ`:

- `F(2m)     = F(m) · (2·F(m+1) − F(m))`
- `F(2m + 1) = F(m)² + F(m+1)²`

Each recursive step halves `n`, so the recursion depth is `⌊log₂ n⌋ + 1` and each level does a
constant number of multiplications. Returning the **pair** `(F(k), F(k+1))` rather than a single
value is what makes it work — both identities need two consecutive terms, so a single-value
recursion would have to recompute the partner.

```python
class Solution:
    def fib(self, n: int) -> int:
        def pair(k: int) -> tuple:
            """Return (F(k), F(k + 1))."""
            if k == 0:
                return (0, 1)

            a, b = pair(k >> 1)          # a = F(m), b = F(m + 1) with m = k // 2
            lower = a * (2 * b - a)      # F(2m)
            upper = a * a + b * b        # F(2m + 1)

            if k & 1:
                return (upper, lower + upper)
            return (lower, upper)

        return pair(n)[0]
```

The final branch is the part to reason about slowly: with `m = k >> 1`, an **even** `k = 2m`
wants `(F(2m), F(2m+1)) = (lower, upper)`; an **odd** `k = 2m+1` wants
`(F(2m+1), F(2m+2)) = (upper, lower + upper)`, using `F(2m+2) = F(2m) + F(2m+1)`.

- **Time:** Θ(log n) multiplications — verified to agree with the loop for every `n` up to 3000
  and at `n = 10⁴` and `n = 10⁵`.
- **Space:** Θ(log n) recursion frames (a matrix-power loop makes it Θ(1) frames).

**Which to bring to an interview.** For this problem, the two-variable loop, without hesitation:
at `n <= 30` fast doubling saves 25 additions and costs you four lines of index-parity reasoning
that are easy to get wrong under pressure. Fast doubling is worth *knowing* because it is the
correct answer to the "n up to 10¹⁸ mod 10⁹+7" follow-up, and because the same
matrix-exponentiation idea generalises to **any** linear recurrence with constant coefficients —
which is a real competitive-programming tool, not a Fibonacci trick.

The other alternative, Binet's closed form, is **not** worth bringing: it is approximate, and it
starts returning wrong integers at `n = 71`.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Linear DP, constant-size rolling state — recurse → memoise → tabulate → compress
**Brute Force:** Direct transcription of the recurrence, `fib(n-1) + fib(n-2)`, base `n < 2`
**Brute Time:** Θ(φⁿ) ≈ Θ(1.618ⁿ) — exactly `2·F(n+1) − 1` calls; 2,692,537 at `n = 30`
**Bottleneck:** The same `n+1` distinct subproblems are rebuilt on every path that reaches them
— a tree re-expansion of what is really a DAG with `n+1` nodes
**Key Insight:** `fib` is a pure function of `n`, so a repeated question has a repeated answer →
cache it; then the solve order is just `0…n`, so drop the recursion; then each term reads only
the two before it, so drop the table
**Optimal Algorithm:** `prev, curr = 0, 1`; repeat `n` times `prev, curr = curr, prev + curr`;
return `prev`
**Optimal Time:** Θ(n) — exactly `n` additions
**Optimal Space:** Θ(1) — two variables, no stack
**Invariant:** After `k` iterations, `(prev, curr) == (F(k), F(k + 1))`
**Main Edge Case:** `n = 0` → 0; the loop runs zero times, so the base case needs no branch
(the bottom-up table version *does* need `if n < 2`, or `table[1] = 1` raises `IndexError`)
**Main Coding Trap:** The swap must be one simultaneous tuple assignment — split into two
statements it computes `2^(n-1)`, and still passes `n = 0` and `n = 1`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no Python
files, no notebooks. A search by problem title, LeetCode slug (`fibonacci-number`), normalised
filename and folder name found no implementation to compare against.

If code appears here later, check it in this order: (a) does `fib(0)` return 0 without raising
— the pre-sized-table version throws `IndexError` here; (b) is the two-variable update a single
tuple assignment rather than two sequential statements, which would silently produce `2^(n-1)`;
and (c) if it memoises, is the cache created per call rather than as a mutable default argument
or class attribute — correct for Fibonacci by luck, but the wrong habit to leave in a repo you
will copy from later.
