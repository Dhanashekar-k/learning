# Climbing Stairs

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/climbing-stairs
**Topics:** Math, Dynamic Programming, Memoization
**Main Pattern:** 1-D dynamic programming — counting recurrence with a rolling two-variable state
**CSV Position:** 55
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

A staircase has `n` steps. Each move takes you up either 1 step or 2 steps. Count how many
distinct sequences of moves land you exactly on step `n`.

Constraint: `1 <= n <= 45`.

The wording details that decide everything:

- **"Distinct ways" means the order of the moves matters.** The example makes this explicit:
  for `n = 3` the answer is 3, counting `1+1+1`, `1+2` and `2+1` as different. If order did not
  matter, `1+2` and `2+1` would be the same way and the answer would be 2. So we are counting
  **compositions** of `n` into parts of 1 and 2, not partitions. Getting this backwards changes
  the whole problem, and the `n = 3` example is there precisely to pin it down.
- **You must land exactly on step `n`.** You cannot overshoot from step `n-1` with a 2-step and
  call it done. This is what gives the recursion its "invalid branch" case.
- **Only 1 and 2 are allowed.** Two options per move is what makes the recurrence two-term.

What makes it worth studying is not the answer — it is Fibonacci, and you have probably already
noticed. It is that this is the smallest problem where the full dynamic-programming pipeline is
visible end to end: a natural recursive definition, an exponential blow-up caused by recomputing
the same subproblems, memoisation that collapses it to linear, and finally the observation that
the recurrence has a bounded look-back so the table can be thrown away. That pipeline is the
thing to internalise. The Fibonacci numbers are a coincidence of this particular step set.

A note on the constraint, because it is not arbitrary: `climbStairs(45) = 1836311903`, which is
just under `2^31 - 1 = 2147483647`. `climbStairs(46) = 2971215073` would overflow a signed
32-bit integer. **`n <= 45` is exactly the largest input whose answer fits in an `int`.** Spotting
that tells you the intended solution returns a plain 32-bit integer and does no big-number
arithmetic — and it is the kind of constraint-reading that pays off on harder problems.

---

# 2. What Should I Say First in an Interview?

The trap on this problem is recognising Fibonacci and blurting it out. "It's just Fibonacci" is
true, useless as an explanation, and reads as memorisation. The valuable version is deriving the
recurrence in one sentence from the problem's own structure, and *then* remarking that it happens
to be Fibonacci.

A natural order:

1. Restate, and confirm that order matters by pointing at the `n = 3` example.
2. Compute `n = 1, 2, 3, 4` by hand and write the numbers down.
3. Derive the recurrence by **case-splitting on the last move**.
4. Name the naive recursion, say why it is exponential, then say what fixes it.

Something you could actually say:

> "So I count sequences of 1s and 2s that sum to `n`, and order matters — your `n = 3` example
> lists `1+2` and `2+1` separately, so those are two different ways.
>
> Let me do small cases. `n = 1`: just one way. `n = 2`: `1+1` or `2`, so two. `n = 3`: three.
> `n = 4`: I count five. So 1, 2, 3, 5 — and the reason isn't a coincidence, it falls out of the
> structure. Think about the *last* move I make. It was either a 1-step, in which case I was
> standing on step `n-1` right before it, or it was a 2-step, in which case I was on step `n-2`.
> Those two cases can't both be true of the same sequence, and every sequence falls into one of
> them, so the counts just add: `ways(n) = ways(n-1) + ways(n-2)`.
>
> That's Fibonacci, but I'd rather implement it from the recurrence than from the name. The
> direct recursion is exponential because `ways(n-2)` gets recomputed inside `ways(n-1)`. I'll
> either memoise it or, better, go bottom-up — and since the recurrence only reaches back two
> steps, I don't need a table at all, just two variables."

The phrase **"think about the last move"** is the reusable part. It is how you find the
recurrence for almost every counting DP, and saying it out loud shows you have a method rather
than a memory.

---

# 3. Clarifying Questions

Most of this problem is specified. The genuinely open questions:

- **Does the order of steps matter — is `1+2` different from `2+1`?** The example answers it,
  but stating your reading out loud is worth three seconds because everything depends on it.
- **What should `n = 0` return?** Outside the constraints, but the answer (`1`, the empty
  sequence) is exactly the base case that makes the recurrence work, so it is worth agreeing on
  rather than discovering mid-implementation.
- **Do you want the recursive/memoised shape or the iterative one?** Some interviewers are
  specifically probing whether you can convert top-down to bottom-up. Asking gives them the
  chance to say so.
- **Should I worry about overflow / big integers?** In Python no; if the interviewer is thinking
  in Java or C++ this is a real question, and it is where the `n <= 45` observation lands.

Do not ask whether you can take 3 steps (the statement says 1 or 2), or whether `n` can be
negative (`n >= 1`).

**Which constraints actually decide the algorithm:** `n <= 45` is small enough that *any*
polynomial approach passes — O(n), O(n²), even a precomputed 46-entry lookup table. So the
constraint is not steering you toward a clever complexity. What it rules out is the **exponential**
solution: the naive recursion makes **5,942,430,145 calls at `n = 45`** (that is the exact count,
not an estimate — the call count obeys `calls(n) = 1 + calls(n-1) + calls(n-2)`), which is
minutes to hours in Python. The gap this problem tests is exponential-to-polynomial, not
polynomial-to-better-polynomial. The secondary constraint reading is the one from section 1:
`45` is chosen so the answer fits in 32 bits.

---

# 4. What Should I Notice?

### "In how many distinct ways can you climb to the top?"

The output is a **count**, not a minimum, maximum, or an actual path. That distinction picks the
DP family for you. Optimisation DP combines subproblems with `min`/`max`; counting DP combines
them with `+`. If you find yourself writing `min` here you have misread the problem. It also
means you never need to reconstruct a solution, so no parent pointers and no backtracking — just
numbers.

### "Each time you can climb 1 or 2 steps"

A small, fixed set of moves. That is the signature of a recurrence whose look-back depth equals
the largest move. With moves `{1, 2}` the state at `n` depends on `n-1` and `n-2` and nothing
else. That bounded look-back is what later lets you drop from an O(n) array to O(1) variables —
and if the moves were `{1, 2, 3}` you would keep three variables instead. Notice the connection
between the move set and the memory you need; it generalises directly.

### The `n = 3` example lists `1 step + 2 steps` and `2 steps + 1 step` separately

This single line of the statement settles that we are counting ordered sequences. It is the
difference between the answer being Fibonacci and the answer being `floor(n/2) + 1`. Whenever an
example enumerates what look like duplicates, read it as the problem telling you what "distinct"
means.

### You must land exactly on step `n`

There is no "close enough". In the recursion this becomes the `remaining < 0` branch returning
0 — a path that overshoots is not a way, it is a dead end. Forgetting that guard turns a counting
recursion into an infinite one.

### The answer's growth rate

1, 2, 3, 5, 8, 13 — each roughly 1.618 times the previous. Exponential growth in the *answer*
with linear growth in the *input* is a hint worth registering: it means the naive "enumerate
every way and count them" approach cannot possibly be efficient, because the output count itself
is exponential. You can never enumerate `1.8 × 10^9` sequences at `n = 45`; you can only count
them without listing them. **Recognising that counting must be done without enumeration is the
central move**, and it is exactly what separates DP from brute-force search.

### `1 <= n <= 45`

Tiny. Nothing here needs an asymptotically clever algorithm, and if you find yourself reaching
for matrix exponentiation you have over-engineered it (see section 21, where it is an aside and
labelled as one).

---

# 5. Brute-Force Approach

## Intuition

Directly transcribe the definition. Standing with `remaining` steps left to climb, I may take a
1-step or a 2-step; the total number of ways is the number of ways after each choice, added
together. Recurse until nothing is left.

Two base cases fall out of the definition rather than being invented:

- `remaining == 0`: I am standing exactly on the top. There is exactly **one** way to finish from
  here — take no more steps. Return 1. This is not a hack: in counting problems the empty
  sequence is a legitimate way of doing nothing, and returning 0 here would make every count
  collapse to 0.
- `remaining < 0`: my last move overshot the top. This is not a valid way at all, so it
  contributes **zero** to the count. Return 0.

## Algorithm

1. Define `count_ways(remaining)`.
2. If `remaining == 0`, return 1.
3. If `remaining < 0`, return 0.
4. Otherwise return `count_ways(remaining - 1) + count_ways(remaining - 2)`.
5. Answer is `count_ways(n)`.

## Python Code

```python
class SolutionBrute:
    def climbStairs(self, n: int) -> int:
        def count_ways(remaining: int) -> int:
            if remaining == 0:
                return 1           # exactly one way to finish: take no more steps
            if remaining < 0:
                return 0           # overshot the top, so this path is not a way
            return count_ways(remaining - 1) + count_ways(remaining - 2)

        return count_ways(n)
```

## Time Complexity

Let `T(n)` be the number of calls made by `count_ways(n)`. Every call either hits a base case or
makes exactly two recursive calls, so

```
T(n) = 1 + T(n-1) + T(n-2),    T(0) = T(negative) = 1
```

This is the Fibonacci recurrence with an added constant, so `T(n)` grows at the same rate as the
Fibonacci numbers: **Θ(φⁿ)** where `φ = (1 + √5)/2 ≈ 1.618`. Solving it exactly gives the tidy
identity `T(n) = 2·ways(n + 1) − 1` — verified against the measured counts below — so the call
count is not merely *like* Fibonacci, it is a Fibonacci number scaled by two:

| `n` | calls |
| --: | ----: |
| 10 | 287 |
| 20 | 35,421 |
| 25 | 392,835 |
| 30 | 4,356,617 |
| 40 | 535,828,591 |
| **45** | **5,942,430,145** |

and the ratio between consecutive rows converges to `φ` to six decimal places, which confirms the
exponential rate rather than merely asserting it.

At roughly 10⁷ Python function calls per second, `n = 45` is on the order of **ten minutes**.
That is the whole reason this problem exists.

The reason it is `φⁿ` and not `2ⁿ`, incidentally, is that the two branches are not symmetric —
one subtracts 1 and the other subtracts 2, so the tree is lopsided and shallower on one side than
a full binary tree of depth `n`. `2ⁿ` is a valid upper bound; `φⁿ` is the truth.

## Space Complexity

**O(n)** — not O(1). There is no explicit data structure, but the recursion stack holds one frame
per level, and the deepest path is the all-1-steps path of depth `n`. At `n = 45` that is 45
frames, comfortably inside Python's default recursion limit of 1000, but the cost is real and
should be named. For a variant with `n = 10^5` this alone would raise `RecursionError` before any
timing problem appeared.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is concrete and easy to point at. Expand `count_ways(5)`:

```
                       ways(5)
                 /                \
            ways(4)               ways(3)
           /       \             /       \
      ways(3)    ways(2)    ways(2)    ways(1)
      /     \     /    \     /    \
 ways(2) ways(1) ...   ...  ...   ...
```

`ways(3)` is computed twice, `ways(2)` three times, `ways(1)` five times — and those
multiplicities are themselves Fibonacci numbers: the subproblem `ways(n - k)` is visited exactly
`F(k+1)` times, so the redundancy grows exponentially with distance from the root. At `n = 45`,
`ways(1)` is evaluated **1,134,903,170** times, and it returns the same `1` on every one of them.

**The function is pure — its result depends only on `remaining` — yet we recompute it from
scratch on every visit.** There are only `n + 1` distinct inputs it can ever be called with, and
we are calling it `φⁿ` times. That mismatch between the number of *distinct* subproblems and the
number of *evaluations* is the definition of overlapping subproblems, and it is precisely the
signal that dynamic programming applies.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Entire subtrees. `count_ways(k)` is invoked once for every path from the root down to a node
labelled `k`, and the number of such paths grows exponentially. Concretely, in the call tree for
`ways(n)`, the subproblem `ways(n - k)` is visited `F(k+1)` times — Fibonacci-many times.

The key structural fact: **the function takes one integer argument in `[0, n]`, so there are at
most `n + 1` distinct subproblems, but the recursion evaluates them `Θ(φⁿ)` times.** At `n = 45`
that is 46 distinct questions answered 5,942,430,145 times. Everything after the first evaluation
of each is pure waste.

This is worth checking deliberately whenever you write a recursion: *how many distinct argument
tuples can this function receive?* If that number is polynomial while the call count is
exponential, memoisation converts one into the other, and you have found the DP.

## What information do I wish I had?

> "When I call `count_ways(k)`, I wish I could ask: *have I already computed this exact value,
> and if so, what was it?* — and get the answer in constant time."

That is a pure lookup on a small integer key. Nothing more exotic is needed, because the
subproblem is identified entirely by one number in a known, small range.

## What data structure or technique provides that?

**Memoisation** — a dict (or, since the keys are `0..n`, a plain array) holding each computed
result. On entry, check the table; on exit, store. Each of the `n + 1` subproblems is then
evaluated exactly once, and every subsequent request is an O(1) read.

```python
class SolutionMemo:
    def climbStairs(self, n: int) -> int:
        memo = {0: 1, 1: 1}

        def count_ways(step: int) -> int:
            if step not in memo:
                memo[step] = count_ways(step - 1) + count_ways(step - 2)
            return memo[step]

        return count_ways(n)
```

Note that seeding the table with `{0: 1, 1: 1}` removes the need for a `step < 0` guard: the
recursion never asks for a negative index because it stops at 1. That is a small simplification
the memo version buys you.

That is already O(n) time and O(n) space, and it would pass. But it is not the end, because two
things about it are unsatisfying:

- It still carries **O(n) recursion depth**. Fine at `n = 45`; a `RecursionError` at `n = 10^5`.
- It stores **all `n + 1` results**, when the recurrence only ever reads back two.

## What complexity does that remove?

Memoisation is the big win: **Θ(φⁿ) → Θ(n)**. At `n = 45`, 5.9 billion calls become 46. That is
a factor of roughly 10⁸ — not a constant-factor improvement, a change of complexity class, and it
comes from a single line of bookkeeping.

The second, smaller win comes from reading the recurrence again:

```
ways(i) = ways(i-1) + ways(i-2)
```

The right-hand side mentions only the **two** immediately preceding values. Once `ways(i)` is
computed, `ways(i-2)` can never be needed again — nothing at index `i+1` or beyond reaches back
that far. So the table is a sliding window of width 2 that we have been storing at full length
for no reason.

Turn the recursion around to run bottom-up (`i = 2, 3, …, n`, each value computed after its
dependencies) and keep exactly two variables. That removes the array **and** the recursion stack:

**O(n) space → O(1) space**, with time unchanged at O(n).

The order of these two steps is the part worth rehearsing, because it is the same in every 1-D DP
you will meet: *(1) find the recurrence by case-splitting; (2) memoise to kill the exponential;
(3) reverse the order to bottom-up to kill the stack; (4) shrink the table to the recurrence's
look-back width to kill the space.* Steps 3 and 4 are mechanical once step 1 is right.

---

# 7. Optimal Approach

## Core Idea

Build the answers upward from the base cases, carrying only the last two. Start with
`ways(0) = 1` and `ways(1) = 1`. For each `i` from 2 to `n`, the next value is the sum of the two
carried values; then slide the window forward by one. After the loop, the "one below" variable
holds `ways(n)`.

## Why This Works

The recurrence is derived by **partitioning the set of valid climbs by their last move**, which
is the standard way to find a counting recurrence and the thing to say out loud:

- Every climb that ends exactly on step `n` has a final move, and it is either a 1-step or a
  2-step. There is no third possibility.
- If the final move is a 1-step, the moves before it form a valid climb ending exactly on step
  `n-1`, and *any* such climb can be extended by a 1-step to give a distinct climb to `n`. So
  these are in one-to-one correspondence with the climbs to `n-1`: exactly `ways(n-1)` of them.
- If the final move is a 2-step, the same argument gives `ways(n-2)`.
- The two cases are **disjoint** — a given climb has exactly one final move, so it is counted in
  exactly one case — and together they are **exhaustive**.

Disjoint plus exhaustive means the sum rule applies and the counts add:
`ways(n) = ways(n-1) + ways(n-2)`. Both halves of that justification matter. If the cases
overlapped you would double-count; if they were not exhaustive you would undercount.

Computing bottom-up is valid because `ways(i)` depends only on strictly smaller indices, so by
the time the loop reaches `i` both of its dependencies are already final.

## Invariant

**At the top of the iteration that will produce `ways(i)`:**

- `ways_two_below == ways(i - 2)`
- `ways_one_below == ways(i - 1)`

Both are exact final values, never partial. The pair is initialised to `(ways(0), ways(1)) = (1, 1)`
before the first iteration (`i = 2`), and each iteration re-establishes it by computing
`ways(i) = ways_one_below + ways_two_below` and shifting the window: the old "one below" becomes
the new "two below", and the freshly computed value becomes the new "one below".

**On exit, `ways_one_below == ways(n)`.** Check the boundary against the invariant rather than by
intuition: after the final iteration (`i = n`), "one below" holds `ways(n)`, not `ways(n-1)` —
because the shift happened after the computation. And when `n <= 1` the loop body never executes,
so `ways_one_below` retains its initial value of `ways(1) = 1`, which is correct for both `n = 0`
and `n = 1`. This is exactly where off-by-one errors live, and the invariant answers it without
guessing.

---

# 8. Step-by-Step Optimal Algorithm

1. Initialise `ways_two_below = 1` (this is `ways(0)`) and `ways_one_below = 1` (this is
   `ways(1)`).
2. Loop `i` from 2 to `n` inclusive. The loop variable is never used in the body — only the count
   of iterations matters — so `for _ in range(2, n + 1)` is the honest spelling.
3. In each iteration, simultaneously:
   - the new `ways_two_below` becomes the old `ways_one_below`;
   - the new `ways_one_below` becomes `ways_one_below + ways_two_below`.

   Do this as a single tuple assignment. If you write it as two sequential statements in the
   wrong order you will overwrite a value you still need — see section 16.
4. Return `ways_one_below`.

For `n = 1` the range is empty, the loop does not execute, and step 4 returns the initial `1`.
No special case is required.

---

# 9. Optimal Python Solution

```python
class Solution:
    def climbStairs(self, n: int) -> int:
        # ways_two_below holds ways(i - 2), ways_one_below holds ways(i - 1).
        ways_two_below, ways_one_below = 1, 1      # ways(0) = 1, ways(1) = 1

        for _ in range(2, n + 1):
            ways_two_below, ways_one_below = (
                ways_one_below,
                ways_one_below + ways_two_below,
            )

        return ways_one_below
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** The loop runs `max(0, n - 1)` times — once for each `i` in `[2, n]` — and each iteration
does one addition and one tuple assignment, both constant-time on machine-word integers. There is
no nesting and no recursion, so the total is exactly `n - 1` additions for `n >= 2`.

Two caveats worth having ready:

- **The arithmetic is only O(1) if the numbers fit in a machine word.** Here `ways(45) < 2^31`, so
  they do. If someone asks for `climbStairs(10**6)`, the answer has about 209,000 digits, and
  Python's addition of `d`-digit integers is O(d), making the true cost `O(n²)` in bit operations.
  This is the kind of caveat that costs nothing to state and marks the difference between reciting
  a complexity and understanding it.
- Given `n <= 45`, a **precomputed 46-entry table** would answer every query in O(1) after O(1)
  setup. Mention it as a joke-that-is-half-serious; if the function is called in a hot loop it is
  the right engineering answer.

## Space Complexity

**O(1).** Exactly two integer variables, regardless of `n`. No array, no dictionary, no recursion
stack. This is the improvement over the memoised version (O(n) table plus O(n) stack) and the
reason the two-variable form is the one to write.

---

# 11. Why Is This Optimal?

**Time: O(n) is optimal among the algorithms you should offer in an interview, but it is not the
theoretical floor**, and being precise here is better than the usual reflexive "yes".

The Ω lower bound is weak: the input is a single number `n`, so the algorithm need not read `n`
values — reading `n` itself is one operation. There is no adversary argument forcing `n` steps.
And indeed O(n) is beatable: **matrix exponentiation computes `ways(n)` in `O(log n)` arithmetic
operations** (section 21), and Binet's closed form uses `O(1)` arithmetic operations if you are
willing to accept floating point. So O(n) is *not* asymptotically optimal.

What makes O(n) the right answer anyway:

- At `n <= 45` the difference between 44 additions and 6 matrix multiplications is nothing, and
  the matrix version is ten times the code and ten times the surface area for bugs.
- The `O(log n)` and `O(1)` claims are in the **arithmetic-operation model**, which quietly
  assumes each operation is constant-time. For large `n` the numbers themselves have `Θ(n)` digits,
  so the bit-complexity story is different for all three methods and the `O(1)` closed form is not
  actually `O(1)` in bits.
- The closed form is *wrong* beyond a modest `n` in float64 — measured below.

So the honest statement is: **this is the standard interview-optimal solution.** It is optimal in
space (you cannot use fewer than a constant number of words), it is linear in time when
sub-linear methods exist, and the trade is code simplicity and exactness against an asymptotic
improvement that is worthless at the given constraint. Say exactly that if asked; do not claim a
lower bound that does not exist.

---

# 12. Correctness Reasoning

**The recurrence is correct.** Proved in section 7 by partitioning climbs on their last move into
two disjoint, exhaustive classes and applying the sum rule.

**The base cases are correct.** `ways(1) = 1`: the only sequence summing to 1 with parts in
`{1, 2}` is `(1)`. `ways(0) = 1`: the empty sequence is the unique way to climb zero steps. The
second is a convention, but it is the *forced* convention — plug it into the recurrence and
`ways(2) = ways(1) + ways(0) = 1 + 1 = 2`, which matches the hand count `1+1` and `2`. Setting
`ways(0) = 0` would give `ways(2) = 1`, contradicting the official example. So the base case is
verified against the problem, not assumed.

**The loop computes what the invariant claims.** By induction. Before the first iteration
(`i = 2`) the pair is `(ways(0), ways(1))`, matching the invariant. Assume it holds at the top of
iteration `i`. The tuple assignment evaluates the entire right-hand side before binding anything,
so both components are computed from the *old* values: the new "two below" is the old
`ways(i-1)`, and the new "one below" is `ways(i-1) + ways(i-2) = ways(i)` by the recurrence. That
is exactly the invariant at the top of iteration `i+1`. After the last iteration (`i = n`), the
invariant at `i = n+1` says `ways_one_below == ways(n)`, which is what we return.

**Small `n` is handled without a special case.** For `n <= 1` the loop is empty and the return
value is the initialisation `ways(1) = 1`, correct for `n = 1` and (outside the constraints) for
`n = 0`.

**Independent verification.** Two checks that do not go through the recurrence at all:

1. **Direct enumeration.** Generating every sequence of 1s and 2s summing to `n` and counting the
   distinct ones agrees with the formula for all `n` from 0 to 15. This validates the *counting
   semantics* — that "distinct ways" means ordered sequences — rather than just the arithmetic.
2. **A closed combinatorial form.** A climb using exactly `k` two-steps uses `n - 2k` one-steps,
   so `n - k` moves total, and the number of orderings is `C(n-k, k)`. Summing over all feasible
   `k` gives `ways(n) = Σ_{k=0}^{⌊n/2⌋} C(n-k, k)`. This agrees with the loop for all `n` from 0
   to 39. Two derivations from different directions landing on the same numbers is much stronger
   evidence than either alone.

**Termination.** A bounded `for` over `range(2, n+1)`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input | `n = 1` → `1` | `range(2, n+1)` is empty, so a solution that special-cases small `n` incorrectly, or a dp array declared as `dp = [0] * n` and then indexed at `dp[n]`, breaks here | Loop does not execute; the initial `ways_one_below = 1` is returned, which is the right answer |
| First non-trivial value | `n = 2` → `2` | Base cases set to `(0, 1)` instead of `(1, 1)`, which yields 1 here | One iteration: `(1, 1)` → `(1, 2)`, returns 2 |
| The example that pins "ordered" | `n = 3` → `3` | Counting `1+2` and `2+1` as one way (partitions instead of compositions) gives 2 | The recurrence counts sequences, since it splits on which move came *last* |
| First value not equal to `n` or `n+1` | `n = 4` → `5` | A wrong recurrence such as `ways(n-1) + 1` matches `n = 1, 2, 3` and only diverges here | `3 + 2 = 5` |
| `n = 0` (outside constraints) | `n = 0` → `1` | Returning 0, which then poisons `ways(2)` down to 1 | Loop is empty, returns the initial `1`; and this base case is what makes `ways(2) = 2` |
| Maximum constraint | `n = 45` → `1836311903` | An exponential solution finishes here in minutes, not milliseconds — this is the only input that exposes it | 44 additions; and the result is deliberately the largest that fits in a signed 32-bit int |
| One past the constraint | `n = 46` → `2971215073` | In Java/C++ this silently overflows `int` and returns a negative number | Python integers are unbounded, so it is simply correct — worth *saying* in a C++ interview |
| Deep recursion | `n = 10^5` in a variant | The memoised recursive version raises `RecursionError` at depth ~1000 long before it is slow | The iterative version has no stack at all, so it scales to any `n` the arithmetic allows |

---

# 14. Dry Run the Optimal Solution

`n = 6`. Expected answer 13.

Initial state before the loop: `ways_two_below = 1` (= `ways(0)`), `ways_one_below = 1`
(= `ways(1)`).

| iteration | computing | `ways_two_below` in | `ways_one_below` in | sum | `ways_two_below` out | `ways_one_below` out |
| --------: | --------: | ------------------: | ------------------: | --: | -------------------: | -------------------: |
| 1 | `ways(2)` | 1 | 1 | 2 | 1 | 2 |
| 2 | `ways(3)` | 1 | 2 | 3 | 2 | 3 |
| 3 | `ways(4)` | 2 | 3 | 5 | 3 | 5 |
| 4 | `ways(5)` | 3 | 5 | 8 | 5 | 8 |
| 5 | `ways(6)` | 5 | 8 | 13 | 8 | 13 |

Loop ends (`range(2, 7)` gave 5 iterations). Return `ways_one_below = 13`.

Two things to read off the table. First, the "out" column of `ways_one_below` is exactly the
sequence of answers `ways(2), ways(3), …, ways(6)` = 2, 3, 5, 8, 13 — the loop is walking the
answers upward, not doing anything mysterious. Second, `ways_two_below` out always equals
`ways_one_below` in, which is the window sliding by exactly one position per iteration. If your
implementation ever breaks that relationship, you have written the two assignments sequentially
instead of simultaneously.

Sanity-check `n = 4 = 5` by hand against the table's row 3: `1+1+1+1`, `1+1+2`, `1+2+1`, `2+1+1`,
`2+2`. Five, as computed.

---

# 15. How I Would Explain This While Coding

> "The recurrence comes from looking at the last move. Whatever sequence gets me to step `n`, its
> final move was either a 1 or a 2. If it was a 1, everything before it is a valid way of getting
> to `n-1`; if it was a 2, everything before it gets me to `n-2`. Every sequence falls into
> exactly one of those buckets, so I just add the two counts: `ways(n) = ways(n-1) + ways(n-2)`.
>
> Base cases: `ways(1)` is 1, and `ways(0)` is 1 — one way to climb nothing, namely doing nothing.
> That's not a fudge; if I set it to 0 then `ways(2)` comes out as 1 instead of 2 and contradicts
> the given example.
>
> The direct recursion is exponential — about φ to the n — because `ways(n-2)` gets recomputed
> inside `ways(n-1)`. There are only `n+1` distinct subproblems but I'd be evaluating them
> billions of times at `n = 45`. Memoising fixes that and gives O(n).
>
> But I can do better than a table. The recurrence only reaches back two steps, so once I've
> computed `ways(i)` I never need `ways(i-2)` again. I'll go bottom-up with two variables and
> slide them forward. I'll use a tuple assignment so both updates happen from the old values —
> if I assign sequentially I'd clobber one before reading it.
>
> That's O(n) time and O(1) space. And notice `n` is capped at 45, which is exactly the largest
> input whose answer still fits in a 32-bit int — 1,836,311,903."

---

# 16. How I Should Code It in an Interview

1. Say "let me define `ways(i)` as the number of distinct climbs that land exactly on step `i`"
   **before** writing anything. Naming the state is the step candidates skip, and it is the step
   that prevents off-by-one confusion later.
2. Write the recurrence and the two base cases on the board as a comment. `ways(0) = 1`,
   `ways(1) = 1`, `ways(i) = ways(i-1) + ways(i-2)`.
3. Initialise the two variables with **names that say which index they hold**. `a, b = 1, 1` is
   how you lose track of what you are returning; `ways_two_below, ways_one_below = 1, 1` is how
   you keep it.
4. `for _ in range(2, n + 1):` — underscore because the index is genuinely unused, and
   `n + 1` because the top step must be included.
5. One tuple assignment for the update.
6. `return ways_one_below`, and justify it out loud from the invariant rather than by squinting.

Order-of-operations traps to name explicitly:

> **The two updates must be simultaneous.** Writing
> ```
> ways_two_below = ways_one_below
> ways_one_below = ways_one_below + ways_two_below
> ```
> as two statements destroys `ways_two_below` before the second line reads it — so the second line
> computes `2 * ways_one_below` and you get powers of 2 (1, 2, 4, 8, …) instead of Fibonacci. It
> agrees with the correct answer at `n = 1` and `n = 2` and diverges from `n = 3` onward, so the
> first official example does not catch it. Use the tuple form, or introduce an explicit `next`
> temporary.

> **`range(2, n + 1)`, not `range(2, n)`.** Dropping the `+ 1` runs one iteration too few and
> returns `ways(n-1)`. This is the single most common bug in this problem, and it is invisible at
> `n = 1` and `n = 2` where the loop is empty or nearly so. Test `n = 4` — the answer must be 5,
> and the off-by-one gives 3.

> **Return the right variable.** After the loop, `ways_one_below` is `ways(n)` and
> `ways_two_below` is `ways(n-1)`. Returning the wrong one is an off-by-one that, again, looks
> right for the smallest inputs. The invariant in section 7 settles it; do not settle it by
> intuition under pressure.

If you have time, write the memoised version first, say "this is O(n) time and O(n) space, and I
can drop the space", and then convert. Showing the conversion is worth more than showing the
destination, because the conversion is the transferable skill.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
n = 2
Expected: 2
The first official example. Catches base cases initialised to (0, 1) instead of (1, 1), which
returns 1 here.
```

```text
n = 3
Expected: 3
The second official example, and the one that pins down that order matters. A partition-counting
solution returns 2. Also the first n where the "sequential assignment" bug diverges (it gives 4).
```

```text
n = 4
Expected: 5
The most valuable single test. It is the first n where the answer is not n or n+1, so it kills
wrong recurrences like ways(n-1)+1 that fit the first three cases. It is also where
range(2, n) instead of range(2, n+1) shows up, returning 3.
```

```text
n = 1
Expected: 1
Minimum input, empty loop. Catches a dp array sized [0] * n then indexed at dp[n], and any
solution that assumes at least two iterations.
```

```text
n = 45
Expected: 1836311903
The constraint ceiling. This is the ONLY test that distinguishes the exponential solution from
the linear one — everything smaller finishes fast enough to look fine. Also confirms the answer
sits just under 2**31 - 1, which is why the constraint is 45.
```

---

# 18. Common Interview Mistakes

- **Submitting the naive recursion.** It is correct and it times out, and at `n = 45` it makes
  5.9 billion calls. Recognising the overlap *before* running it is the point of the exercise.
- **Writing the two variable updates as separate statements**, which clobbers the value you still
  need and silently produces powers of two. Correct at `n = 1` and `n = 2`, wrong from `n = 3`.
- **`range(2, n)` instead of `range(2, n + 1)`**, returning `ways(n-1)`. Or the mirror version:
  initialising the pair as `(ways(1), ways(2)) = (1, 2)` and then also looping from 2, which
  double-counts one step.
- **Setting `ways(0) = 0`.** It feels like "zero ways to climb zero steps", but it makes
  `ways(2) = 1`, contradicting the example. The empty sequence is a way.
- **Counting partitions instead of compositions** — treating `1+2` and `2+1` as the same climb.
  Gives `⌊n/2⌋ + 1` instead of Fibonacci. The `n = 3` example exists to catch this.
- **Saying "it's Fibonacci" and stopping.** True but not an explanation. Interviewers on an easy
  problem are grading the derivation, and "I split on the last move" is the derivation. Name the
  Fibonacci connection *after* deriving it, as a check on your work.
- **Reaching for matrix exponentiation unprompted.** At `n <= 45` it is slower in practice, ten
  times the code, and signals poor calibration. Mention it exists; implement it only if asked.
- **Using Binet's closed form and asserting it is exact.** It is not, past a modest `n` — see
  section 21 for the measured breaking point.
- **Using `functools.lru_cache` and then being unable to explain what it does.** The decorator is
  fine, but if you use it, be ready to describe the memo table and to write it by hand, because
  that is what is actually being tested.
- **Claiming O(1) space for the memoised recursive version.** It has an O(n) table *and* an O(n)
  stack. Only the iterative two-variable form is O(1).

---

# 19. Pattern Recognition

## Main Pattern

**1-D counting dynamic programming with a fixed-width look-back**, reduced to rolling variables.
Find the recurrence by case-splitting on the last decision; memoise or iterate to kill the
exponential; shrink the table to the recurrence's depth.

## What clues should make me think of it?

- The question asks **"how many ways"** and the answer is a count, not a path or an optimum. That
  means the combination rule is `+`, not `min`/`max`.
- Each step offers a **small fixed set of choices**, and the choices are made in sequence. That
  is what makes the state one-dimensional and the look-back bounded.
- The answer for size `n` is expressible in terms of the answers for **strictly smaller sizes** —
  optimal substructure — and the same smaller sizes get reached along many different routes —
  overlapping subproblems. Both are needed: overlapping subproblems without substructure is just
  a search, and substructure without overlap is divide-and-conquer, where memoisation buys
  nothing.
- The number of distinct subproblems is **polynomial** while the naive recursion is
  **exponential**. This is the mechanical test: count the distinct argument tuples.

## When should I NOT use this pattern?

- When the recursion tree has **no repeated subproblems** — merge sort, binary search. Memoising
  there adds overhead and no benefit.
- When the state needed to make a decision is **not summarised by a small tuple** — if `ways(i)`
  depended on the whole sequence of prior moves rather than just the position, there would be no
  small table to build.
- When `n` is **astronomically large** (say `10^18`), where even O(n) is impossible and you must
  move to matrix exponentiation or a closed form. That is the one situation where section 21's
  aside becomes the main answer.
- When you actually need to **enumerate** the ways rather than count them. The output is then
  exponential in size and DP cannot help with the output bound; you need backtracking.

## Related pattern

**House Robber** is the closest sibling — same two-term look-back, same rolling-pair trick, but
it combines with `max` instead of `+` because it is an optimisation problem rather than a
counting one. Comparing the two side by side is the cleanest way to feel the difference between
counting and optimising DP. **Min Cost Climbing Stairs** puts a cost on each step and turns this
exact structure into a `min` recurrence. **Decode Ways** is this problem with a validity
condition on the 2-step (the two digits must form a number in 10–26), which is what makes it
Medium rather than Easy. **Coin Change** generalises the step set to arbitrary denominations —
counting combinations there requires being careful about ordering, which is exactly the
composition-vs-partition distinction from section 4. And **Fibonacci Number** / **Tribonacci
Number** are the same recurrence stripped of the story, with three carried variables instead of
two in the Tribonacci case.

---

# 20. Interview Follow-Ups

**"What if you could also take 3 steps?"**
`ways(n) = ways(n-1) + ways(n-2) + ways(n-3)` — Tribonacci — with base cases `ways(0) = 1`,
`ways(1) = 1`, `ways(2) = 2`. Carry three variables instead of two. The look-back width always
equals the largest allowed step, which is the generalisation worth stating.

**"What if the allowed step sizes are an arbitrary set `S`?"**
`ways(i) = Σ_{s in S, s <= i} ways(i - s)`, with a `dp` array of length `n+1`. Time
`O(n · |S|)`, space `O(n)` — or `O(max(S))` with a circular buffer. Note this counts *ordered*
sequences; if the interviewer wants unordered combinations (the *Coin Change 2* variant), you
must loop over the step sizes on the outside and positions on the inside, which is a genuinely
different loop nesting and a classic source of confusion.

**"What if some steps are broken and cannot be used?"**
Set `ways(i) = 0` for every broken step `i` instead of applying the recurrence. Everything else
is unchanged, because a broken step contributes nothing to the steps above it. Worth checking
that step `n` itself is not broken.

**"What if `n` were 10^18?"**
O(n) is dead. Matrix exponentiation gives `O(log n)` multiplications (section 21); combined with
"answer modulo 10^9+7" — which such a problem would certainly ask for — every entry stays a
machine word and the whole thing is genuinely `O(log n)`. The modulus is not incidental: without
it the numbers have `Θ(n)` digits and nothing is fast.

**"Can you return the actual list of ways, not the count?"**
Then DP does not apply to the output, because the output has `ways(n)` entries — 1.8 billion at
`n = 45`. Backtracking is required, and you should say up front that it is exponential *by
necessity*, not by inefficiency. If they want them one at a time, write a generator.

**"How much memory does the memoised version use, really?"**
An `n+1`-entry dict or list, plus `n` stack frames. At `n = 45` it is nothing; the point of the
question is usually to see whether you know the recursion stack counts as space.

---

# 21. Alternative Optimal Approach

Two exist. Both are worth *recognising*; neither is worth *writing* at `n <= 45`.

### Matrix exponentiation — O(log n)

The recurrence is linear, so it can be written as a matrix acting on the state vector:

```
[ ways(i)   ]   [ 1  1 ] [ ways(i-1) ]
[ ways(i-1) ] = [ 1  0 ] [ ways(i-2) ]
```

Applying it `n` times means raising `[[1,1],[1,0]]` to the `n`-th power, and exponentiation by
squaring does that in `O(log n)` matrix multiplications, each a fixed 8 scalar multiplications.
The top-left entry of the result is `F(n+1) = ways(n)`.

```python
class SolutionMatrix:
    def climbStairs(self, n: int) -> int:
        def multiply(a, b):
            return (
                (a[0] * b[0] + a[1] * b[2], a[0] * b[1] + a[1] * b[3]),
                (a[2] * b[0] + a[3] * b[2], a[2] * b[1] + a[3] * b[3]),
            )

        def flatten(m):
            return (m[0][0], m[0][1], m[1][0], m[1][1])

        result = (1, 0, 0, 1)              # identity, stored flat as (a, b, c, d)
        base = (1, 1, 1, 0)                # [[1, 1], [1, 0]]
        exponent = n

        while exponent > 0:
            if exponent & 1:
                result = flatten(multiply(result, base))
            base = flatten(multiply(base, base))
            exponent >>= 1

        # result == [[1,1],[1,0]]^n, whose top-left entry is F(n + 1) = ways(n).
        return result[0]
```

Verified to agree with the two-variable version for every `n` from 0 to 45. At `n = 45` (binary
`101101`) it does 6 squarings plus 4 accumulating multiplies — 10 matrix multiplications, so
**80 scalar multiplications and 40 additions**, against the simple loop's **44 additions**. It is
comfortably *slower* here. It becomes the right answer only when `n` is large enough that
`log n` genuinely beats `n`, which for this problem means the `n = 10^18` follow-up, and there you
would also be working modulo a prime.

### Binet's closed form — O(1) arithmetic operations, and not exact

`ways(n) = F(n+1) = (φ^(n+1) − ψ^(n+1)) / √5` with `φ = (1+√5)/2` and `ψ = (1−√5)/2`. Since
`|ψ| < 1`, the second term is tiny and `ways(n) = round(φ^(n+1) / √5)` suffices.

The honest caveat, and the reason this is an aside rather than a solution: **it is computed in
floating point, and floating point runs out.** A float64 has a 53-bit mantissa, and rounding error
in `φ^(n+1)` accumulates with every multiplication. Measured: the formula first disagrees with the
exact Fibonacci value at **`n = 70`**, where the true answer is `308061521170129`. Note that this
is *earlier* than the point where the answer itself becomes unrepresentable — `2^53 ≈ 9.0 × 10^15`
is not exceeded until around `n = 78` — so the failure comes from accumulated error in `φⁿ`, not
from the magnitude of the result. There is no warning: the function simply returns a number that
is off by one and looks perfectly plausible.

Within this problem's constraints (`n <= 45`) it happens to be exact, so it would pass. Use it as
a talking point about floating-point precision, not as a submission. The right instinct to
articulate: *an exact integer answer should be computed with integer arithmetic*, and a closed
form that requires irrational intermediate values is a precision bug waiting for a larger input.

### Which to actually write

The two-variable loop from section 9. It is four lines, exact, O(1) space, obviously correct, and
at `n <= 45` it is the fastest of the three in wall-clock terms. Bring the other two up only as
answers to "what if `n` were much bigger?" — where the correct answer is matrix exponentiation
with a modulus, not the closed form.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** 1-D counting DP; find the recurrence by splitting on the last move, then roll the
state down to two variables
**Brute Force:** Recurse `count_ways(n-1) + count_ways(n-2)`, base cases `0 → 1` and `< 0 → 0`
**Brute Time:** Θ(φⁿ), φ ≈ 1.618 — exactly 5,942,430,145 calls at `n = 45`
**Bottleneck:** Only `n+1` distinct subproblems exist but they are evaluated exponentially many
times; `ways(n-2)` is recomputed inside `ways(n-1)`
**Key Insight:** The last move was either a 1-step (from `n−1`) or a 2-step (from `n−2`); the
cases are disjoint and exhaustive, so `ways(n) = ways(n−1) + ways(n−2)` — and since the
recurrence looks back only two, the table collapses to two variables
**Optimal Algorithm:** `a, b = 1, 1`; repeat `n−1` times: `a, b = b, a + b`; return `b`
**Optimal Time:** O(n) — exactly `n−1` additions
**Optimal Space:** O(1) — two integers, no array, no stack
**Invariant:** Entering the iteration that produces `ways(i)`, `ways_two_below == ways(i−2)` and
`ways_one_below == ways(i−1)`; on exit `ways_one_below == ways(n)`
**Main Edge Case:** `n = 1` (empty loop, must return the initial 1) and `n = 4` → 5 (first value
that rules out a wrong recurrence)
**Main Coding Trap:** `range(2, n + 1)` not `range(2, n)`; and the two updates must be a single
tuple assignment, or you compute powers of two
**Constraint tell:** `n ≤ 45` because `ways(45) = 1836311903` is the largest answer that fits in
a signed 32-bit int

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`,
`.java` or `.cpp` files, no notebooks. Searching by title (`Climbing Stairs`), by LeetCode slug
(`climbing-stairs`), and by normalised filename (`climbing_stairs`, `055_*`) found no
implementation to compare against.

If one appears here later, the four things to check are: (a) is it memoised or iterative rather
than plain recursion — a bare `f(n-1) + f(n-2)` is a timeout at `n = 45`; (b) is the loop bound
`range(2, n + 1)`, and does `n = 4` return 5; (c) if it uses two rolling variables, are they
updated by a single tuple assignment rather than two sequential statements; and (d) is the base
case `ways(0) = 1` rather than 0, checked by confirming `n = 2` returns 2.
