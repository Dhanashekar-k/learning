# Separate Black and White Balls

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/separate-black-and-white-balls
**Topics:** Two Pointers, String, Greedy
**Main Pattern:** Inversion counting on a two-symbol alphabet — one running counter, one pass
**CSV Position:** 144
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We have a row of balls described by a binary string `s`: `'1'` is a black ball, `'0'` is a white
ball. One move swaps **two adjacent balls**. We must return the **minimum number of moves** to
reach a configuration where every white ball is to the left of every black ball.

The wording details that decide the algorithm:

- **Adjacent only.** If arbitrary swaps were allowed the problem would be trivially different
  (you would just pair up each misplaced black with a misplaced white). "Adjacent" is what makes
  distance matter, and it is what makes this an inversion-counting problem.
- **The target configuration is forced.** With `z` whites and `b` blacks, the goal string is
  `'0' * z + '1' * b`. There is no choice of target to optimise over — this is a *distance to a
  fixed configuration* question, not a search.
- **Balls of the same colour are interchangeable.** We never have to decide which black ball
  ends up in which black slot. Any assignment that preserves relative order is as good as any
  other, and relative order among same-coloured balls can never need changing (swapping two
  identical characters is a wasted move).
- We return **a count**, not the sequence of moves. That matters more than it looks: the count
  can be about `2.5 × 10^9`, so producing the moves would be far more expensive than counting
  them.

Constraints: `1 <= n <= 10^5`, and every character is `'0'` or `'1'`.

What makes it hard: nothing about the *statement* is hard; the trap is that the obvious approach
is to simulate the swaps, and the answer can be quadratic in `n`, so any simulation is doomed
before it starts. The real task is to count the moves without making them.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, stressing **adjacent** and **minimum**.
2. Point out that the final arrangement is completely determined by the counts, so there is no
   target to search for.
3. Do a two-line example by hand to fix the mechanics.
4. Say "minimum adjacent swaps to sort" out loud — that phrase has a standard answer, and naming
   it early shows you recognise the family rather than pattern-matching by accident.
5. Give the brute force and immediately give the reason it cannot work: its runtime is at least
   the size of the answer.

Something you could actually say:

> "So I can only swap neighbours, and I want all the zeros first. The end state isn't a choice —
> if there are three zeros and two ones, the answer state is `00011`, full stop. So this is
> 'what's the distance from here to there', where the metric is adjacent swaps.
>
> Take `100`: the black ball has to cross both whites, so two swaps. Take `0111`: already done,
> zero.
>
> 'Minimum adjacent swaps to sort' is bubble sort's swap count, which is the number of
> inversions. Here an inversion is a black-before-white pair. So I think the answer is exactly
> the number of `(i, j)` pairs with `i < j`, `s[i] = '1'`, `s[j] = '0'` — and I'd like to prove
> that rather than assert it.
>
> The brute force is to actually run bubble sort, which is `O(n²)`. Worse, it performs one
> operation per swap, and the answer itself can be around `n²/4 = 2.5 × 10^9` for `n = 10^5`, so
> *any* simulation is hopeless regardless of how clever the scanning is. I need to count without
> moving anything."

---

# 3. Clarifying Questions

- **Do I return just the count, or the actual sequence of swaps?** This is genuinely
  load-bearing: the count is `O(n)` work, but emitting the sequence is `Θ(answer)`, and the
  answer can be ~2.5 billion. If they want the moves, the answer has to be a generator.
- **How large can the answer get — do I need a 64-bit accumulator?** For `n = 10^5` split as
  half black then half white, the answer is `50000 × 50000 = 2.5 × 10^9`, which overflows a
  signed 32-bit integer. Python does not care; Java/C++ absolutely do.
- **Are balls of the same colour distinguishable — does it matter which black ends up where?**
  The answer is no, and confirming it is what licenses the greedy. If they were labelled and had
  target positions, this would become a much harder assignment problem.
- **Can I mutate the input, and is there a space budget?** Worth asking because the brute force
  needs a mutable copy while the optimal needs `O(1)`.
- **Is the string guaranteed to contain at least one of each colour?** Nothing in the constraints
  says so; all-zeros and all-ones are legal and must return 0.

**Which constraints actually decide the algorithm:** `n` up to `10^5` rules out `O(n²)`
(`10^10` character operations), so bubble-sort simulation is out — and it also rules out any
approach that touches each pair. The alphabet having exactly **two** symbols is the reason we do
not need a merge sort or a Fenwick tree for the inversion count: with two symbols, "number of
`'1'`s before position `j`" is a single running integer. Finally, the answer magnitude
(~`2.5 × 10^9`) is a constraint on the *output*, and it rules out a 32-bit accumulator in a
fixed-width language.

---

# 4. What Should I Notice?

### "minimum number of steps... swapping two adjacent balls"

This is the signature phrase of **inversion counting**. The minimum number of adjacent
transpositions taking one arrangement to another equals the number of pairs that are in the
wrong relative order. Whenever a problem says "adjacent swaps" and "minimum", stop and ask what
counts as an inversion here, because the answer is going to be *that number*.

Section 6 proves it rather than assuming it — that proof is the actual content of this problem.

### The alphabet has exactly two symbols

General inversion counting costs `O(n log n)` (merge sort, or a Fenwick tree over values).
Here, a pair is an inversion exactly when a `'1'` precedes a `'0'`. So the number of inversions
with right endpoint `j` is just *the number of `'1'`s in `s[0..j-1]`* — one integer, maintained
incrementally. The whole `O(n log n)` machinery collapses to a counter.

This is worth saying explicitly in an interview: "the general tool here is merge-sort inversion
counting, but the binary alphabet degenerates it to a running count."

### The target is forced by the counts

There is nothing to optimise *over*. Contrast with problems like *Minimum Cost to Make Array
Equal*, where the target value is unknown and you must search. Here the target is `'0'*z +
'1'*b` and the only question is distance. That is why a greedy single pass is even plausible —
no exchange argument over competing targets is needed.

### Same-coloured balls are interchangeable

Two `'1'`s never need to swap with each other; swapping identical characters is a no-op that
cannot reduce the number of inversions. So the optimal solution never wastes a move, and we can
reason purely about black/white *relative order*, not about individual identities.

### `n` up to `10^5`, answer up to ~`2.5 × 10^9`

The answer being superlinear in `n` is the tell that you must not simulate. If an algorithm
performs one unit of work per swap, its runtime is bounded below by the answer — so the very
existence of a quadratic answer forbids simulation. This is a different and stronger argument
than "the loop is `O(n²)`".

---

# 5. Brute-Force Approach

## Intuition

Do exactly what the problem describes: repeatedly find an adjacent pair that is out of order
(a `'1'` immediately followed by a `'0'`) and swap it, counting as you go. Sweep left to right,
repeat the sweep until a full pass makes no swap. That is bubble sort, specialised to two
symbols.

It is obviously *legal* (every operation it performs is an allowed move), and it obviously
*terminates* in the goal state. Whether it is *minimal* is a separate question, taken up in
section 6 — and this is exactly the kind of gap an interviewer will probe, so do not paper over
it.

## Algorithm

1. Copy `s` into a mutable list `balls`.
2. Repeat up to `n` times:
   1. Set `swapped_this_pass = False`.
   2. For `i` from `0` to `n - 2`: if `balls[i] == '1'` and `balls[i+1] == '0'`, swap them,
      increment the counter, and set `swapped_this_pass = True`.
   3. If no swap happened in the pass, the string is sorted — break.
3. Return the counter.

## Python Code

```python
class SolutionBrute:
    def minimumSteps(self, s: str) -> int:
        balls = list(s)
        n = len(balls)
        swaps = 0

        for _ in range(n):
            swapped_this_pass = False
            for i in range(n - 1):
                if balls[i] == '1' and balls[i + 1] == '0':
                    balls[i], balls[i + 1] = balls[i + 1], balls[i]
                    swaps += 1
                    swapped_this_pass = True
            if not swapped_this_pass:
                break

        return swaps
```

## Time Complexity

Each pass is a full scan of `n - 1` positions, so `O(n)` per pass. The number of passes needed
is the number of passes until nothing moves. One left-to-right pass carries a `'1'` all the way
to the right until it hits another `'1'`, so each pass "resolves" the leftmost black ball; with
`k` leading black balls you need about `k + 1` passes, and `k` can be `n/2`. So the worst case is
`Θ(n)` passes of `Θ(n)` work each: **O(n²)**.

For `n = 10^5` that is `10^10` character comparisons — minutes to hours in Python.

## Space Complexity

**O(n)** — the mutable `list(s)` copy. Everything else is a handful of integers. (Strings are
immutable in Python, so the copy is unavoidable for a simulation.)

## Why This Approach Is Too Slow / Not Ideal

Two distinct problems, and the second is the fatal one.

**First, the scan is wasteful.** Each pass re-reads all `n` characters to rediscover facts about
the string that did not change since the previous pass. Most positions in most passes are
`'0','0'` or `'1','1'` — inspected, found boring, and inspected again next pass.

**Second, and decisively: the algorithm performs one operation per swap, so its runtime is at
least the answer.** The answer for `'1'*50000 + '0'*50000` is `2.5 × 10^9`. No amount of
cleverness in *how we find* the next swap can help, because we are executing 2.5 billion swaps.
Any approach that materialises the move sequence inherits this floor.

That is the observation to build on: we must produce the number without ever performing a move.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two layers.

The shallow layer: repeated full scans that re-derive unchanged structure. That alone would take
us from `O(n²)` to something better but would not fix anything fundamental.

The deep layer: **we are enumerating the answer one unit at a time.** Every swap is an
individual event we execute and tally. Since the answer is `Θ(n²)` in the worst case, an
enumerating algorithm is `Ω(n²)` no matter what. The only escape is a *formula* — something we
can evaluate in aggregate rather than by counting events one by one.

## What information do I wish I had?

> "For each ball, I wish I knew **how many swaps it is personally responsible for**, computable
> from a running summary of what I have already scanned — so I can add up the total in one pass
> instead of watching 2.5 billion swaps happen."

## What data structure or technique provides that?

Not a data structure — a **theorem**, followed by a counter.

**Define an inversion** as a pair of positions `(i, j)` with `i < j`, `s[i] = '1'` and
`s[j] = '0'`: a black ball sitting to the left of a white ball. Let `inv(s)` be the number of
such pairs. The goal string has `inv = 0` (no black precedes any white), and conversely
`inv(s) = 0` means every black is after every white, i.e. `s` is already in the goal shape.

**Claim: the minimum number of adjacent swaps equals `inv(s)`.** Two halves:

**Lower bound — every move changes `inv` by exactly ±1.** Consider swapping positions `k` and
`k+1`. Any pair not involving `k` or `k+1` keeps both its members and their relative order, so
its inversion status is untouched. Any pair with exactly one member in `{k, k+1}` and the other
at some position `m`: since `m < k` or `m > k+1`, the *relative order* of that pair is unchanged
by the swap, so its status is untouched too. That leaves exactly one pair — `(k, k+1)` itself:

- If `s[k] = s[k+1]`, the swap changes nothing at all (a wasted move, `Δinv = 0`).
- If `s[k] = '1', s[k+1] = '0'`, that pair was an inversion and is not one afterwards:
  `Δinv = -1`.
- If `s[k] = '0', s[k+1] = '1'`, the swap *creates* an inversion: `Δinv = +1`.

So a single move can reduce `inv` by at most 1. Starting at `inv(s)` and needing to reach 0
therefore requires **at least `inv(s)` moves**.

**Upper bound — bubble sort achieves it.** The brute force only ever swaps a `'1','0'` pair, so
every one of its swaps reduces `inv` by exactly 1, and it stops precisely when no `'1','0'` pair
remains, i.e. when `inv = 0`. Hence it performs exactly `inv(s)` swaps: **at most `inv(s)` moves
suffice.**

Lower bound = upper bound, so the answer is exactly `inv(s)`. (This also retroactively proves
the brute force was optimal, which is why it was a legitimate reference implementation and not
just a heuristic.)

**Now compute `inv(s)` cheaply.** Group the inversions by their *right* endpoint:

```
inv(s) = Σ over positions j with s[j] = '0' of  (number of '1's in s[0..j-1])
```

With two symbols, "number of `'1'`s so far" is a single integer updated in `O(1)` as we scan.
So the whole count is one left-to-right pass with one counter and one accumulator.

For a general alphabet this same grouping needs "how many earlier elements are greater than
`s[j]`", which is what merge sort or a Fenwick tree answers in `O(log n)` per element — hence
`O(n log n)`. The binary alphabet is what removes the `log`.

## What complexity does that remove?

- **Time: `O(n²)` → `O(n)`.** We stop enumerating individual swaps and evaluate a sum instead,
  so the runtime detaches completely from the answer's magnitude. A 2.5-billion answer is
  produced in 10⁵ steps.
- **Space: `O(n)` → `O(1)`.** No mutable copy is needed, because nothing is ever mutated.

Notice the structure of the win: it is not a faster search. It is refusing to simulate.

---

# 7. Optimal Approach

## Core Idea

Scan the string once, left to right, maintaining `black_seen` = the number of `'1'`s passed so
far. Every time we land on a `'0'`, that white ball must end up to the left of every black ball,
so it must cross each of the `black_seen` black balls currently to its left — and crossing costs
exactly one adjacent swap each. Add `black_seen` to the running total.

Blacks contribute nothing directly; they only raise the toll for the whites that follow.

## Why This Works

The sum computed is literally `Σ_{j : s[j]='0'} |{i < j : s[i] = '1'}|`, which is `inv(s)`
partitioned by right endpoint — every inversion `(i, j)` is counted exactly once, at the moment
the scan reaches its right endpoint `j`. And section 6 proved `inv(s)` is exactly the minimum
number of adjacent swaps.

The intuitive story ("each white pays for the blacks it must cross") and the formal one
(inversion counting) are the same sum, which is a good sign: the greedy is not a heuristic that
happens to work, it is the closed form of the count.

## Invariant

**Before processing index `i`:**

- `black_seen` equals the number of `'1'`s in `s[0 .. i-1]`;
- `swaps` equals the number of inversion pairs `(a, b)` with `a < b < i` — that is, every
  inversion whose **right endpoint has already been scanned** has been counted, and no other.

At the end of the scan (`i = n`) the second clause says `swaps` counts every inversion of `s`,
since every pair has its right endpoint below `n`.

---

# 8. Step-by-Step Optimal Algorithm

1. Initialise `swaps = 0` and `black_seen = 0`.
2. For each character `ball` in `s`, left to right:
   1. If `ball == '1'`: increment `black_seen`. Contribute nothing to `swaps` — a black ball
      does not pay, it charges.
   2. Otherwise (`ball == '0'`): add `black_seen` to `swaps`. This white ball must cross every
      black ball already to its left, one adjacent swap per crossing.
3. Return `swaps`.

That is the entire algorithm. There is no second pass, no data structure, and nothing is
mutated. If it feels too small for a Medium, remember that the content is the proof in section
6, not the code.

---

# 9. Optimal Python Solution

```python
class Solution:
    def minimumSteps(self, s: str) -> int:
        swaps = 0
        black_seen = 0      # number of '1's strictly to the left of the cursor

        for ball in s:
            if ball == '1':
                black_seen += 1
            else:
                # This white ball must cross every black ball already passed.
                swaps += black_seen

        return swaps
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n)**, where `n = len(s)`.

Derivation: the loop body executes exactly once per character — `n` times, with no nested loop,
no back-tracking and no early exit. Each body is one character comparison plus one integer
addition, both `O(1)`. So total work is `n` constant-time steps.

The important point to make out loud: **the runtime does not depend on the answer.** The
worst-case answer is about `n²/4 ≈ 2.5 × 10^9`, and we still take `10^5` steps to produce it.
That is the entire gain over the simulation.

(Strictly, the additions are on integers up to ~`2.5 × 10^9`, which is one machine word, so
`O(1)` is honest. In Python those are fixed-size ints internally for this range.)

## Space Complexity

**O(1)** auxiliary. Two integers, plus the loop variable. The input string is never copied and
never mutated — the brute force's `list(s)` is gone because there is nothing to simulate.

---

# 11. Why Is This Optimal?

**Yes, and the argument is airtight in both directions.**

*Time lower bound:* any correct algorithm must read every character, so `Ω(n)` reads are
necessary. Suppose an algorithm never inspected position `k`; then it must return the same
answer for two inputs that differ only there, and such a pair always exists:

- For `k < n - 1`: the all-zeros string has answer 0, while the same string with `s[k] = '1'`
  has answer `n - 1 - k` (that black crosses every white after it), which is nonzero.
- For `k = n - 1`: `'1' + '0'*(n-1)` has answer `n - 1`, while flipping the last character to
  `'1'` gives answer `n - 2`.

Either way the algorithm returns one number for two inputs with different answers, so it is
wrong. This algorithm performs exactly `n` reads, so time is optimal up to constant factors.

*Space lower bound:* `O(1)` cannot be beaten; we hold only two accumulators, and the output
itself needs one word.

*Answer correctness:* the count is exact, not an approximation — section 6 proved the minimum
equals `inv(s)` with matching lower and upper bounds, and the loop computes `inv(s)` exactly.

So this is optimal in the strong sense: linear time, constant space, exact answer. There is no
tradeoff being made and nothing left on the table.

---

# 12. Correctness Reasoning

Three separate claims, each of which should be stated separately in an interview because they
are independently attackable.

**(1) The goal configuration is unique and is `'0'*z + '1'*b`.** The problem requires all blacks
grouped on the right; with `z` whites and `b` blacks and a row of fixed length, that pins every
position. Adjacent swaps preserve the multiset of characters, so the counts `z` and `b` are
invariant and this goal is always reachable.

**(2) The minimum number of adjacent swaps equals `inv(s)`.** Proved in section 6: each swap
changes `inv` by at most 1 in the helpful direction (lower bound `≥ inv(s)`), and bubble sort
performs exactly `inv(s)` swaps to reach `inv = 0` (upper bound `≤ inv(s)`).

**(3) The loop computes `inv(s)`.** By the invariant in section 7, `black_seen` at the moment we
process index `j` is `|{i < j : s[i] = '1'}|`. Each `'0'` at index `j` adds precisely the number
of inversions whose right endpoint is `j`; each `'1'` adds none, correctly, since an inversion's
right endpoint is always a `'0'`. Summing over `j` partitions the inversion set by right
endpoint, so every inversion is counted exactly once and nothing else is counted.

**Termination and totality.** A bounded `for` over `n` characters with no back-jumps. Every
input, including `'0'`, `'1'`, all-zeros and all-ones, returns a value.

**Independent audit.** Beyond reasoning, I verified claim (2) empirically rather than trusting
it: for every binary string of length ≤ 9 (1022 strings), a breadth-first search over the *whole*
string state space — where each edge is one adjacent swap and no assumption about bubble sort or
inversions is made — returns exactly the same number as this one-pass count. For every string of
length ≤ 12 the count also matches a direct `O(n²)` inversion enumeration and the bubble-sort
simulation.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, one ball | `"0"` → 0, `"1"` → 0 | Off-by-one loop bounds; assuming both colours exist | The loop runs once; `"1"` only increments `black_seen`, `"0"` adds 0 |
| All white | `"0000"` → 0 | Dividing by the number of blacks, or assuming a black exists | `black_seen` stays 0, so each `'0'` adds 0 |
| All black | `"1111"` → 0 | Charging blacks instead of whites | The `else` branch never runs, so `swaps` stays 0 |
| Already in the goal shape | `"000111"` → 0 | Counting *any* black-white pair instead of only out-of-order ones | Every `'0'` is seen before any `'1'`, so `black_seen` is 0 whenever a `'0'` is charged |
| Exactly reversed | `"111000"` → 9 | Reporting 3 (the number of misplaced balls) instead of 9 (the number of crossings) | Each of the 3 whites is charged 3, total `3 × 3 = 9` |
| Single black at the far left | `"1" + "0"*999` → 999 | Assuming the answer is bounded by the number of misplaced balls | The lone black is charged once per white that follows: 999 |
| Maximum size, worst mix | `"1"*50000 + "0"*50000` → 2 500 000 000 | 32-bit overflow in Java/C++; any simulation timing out | One pass, `O(1)` space; Python integers are unbounded, but say "use `long`" if asked about Java |
| Alternating | `"1010"` → 3 | Mixing up which colour to charge (see below) | `black_seen` is 1 at the first `'0'` and 2 at the second: `1 + 2 = 3` |

The "mixing up which colour to charge" bug deserves a note, because it is the one people
actually make. Counting *whites seen so far and charging each black* is the mirrored formula —
it answers "group all blacks on the **left**". On `"100"` it returns 0 while the true answer is
2. Both formulas look equally plausible on the whiteboard; only one matches the required target
configuration, and `"100"` separates them in two seconds.

---

# 14. Dry Run the Optimal Solution

`s = "10010"` — expected answer 4.

| `i` | `s[i]` | branch taken | `black_seen` after | `swaps` after | reasoning |
| --- | ------ | ------------ | -----------------: | ------------: | --------- |
| 0 | `'1'` | black | 1 | 0 | a black ball charges but never pays |
| 1 | `'0'` | white | 1 | 1 | must cross the black at index 0 |
| 2 | `'0'` | white | 1 | 2 | must also cross that same black |
| 3 | `'1'` | black | 2 | 2 | a second black now stands to the left of anything further right |
| 4 | `'0'` | white | 2 | 4 | must cross **both** blacks |

Result: **4**.

Cross-check by listing inversions directly: the `'1'` at index 0 precedes `'0'`s at 1, 2, 4 →
3 pairs; the `'1'` at index 3 precedes the `'0'` at 4 → 1 pair. Total 4. ✔

Cross-check by simulation: `10010 → 01010 → 00110 → 00101 → 00011`. Four adjacent swaps, and the
result is `00011` as required. ✔

---

# 15. How I Would Explain This While Coding

> "The end state is fixed — zeros then ones — so this is just a distance question, and with
> adjacent swaps the distance is the inversion count. An inversion here is a black before a
> white.
>
> Why the inversion count and not something else: every adjacent swap changes the number of
> inversions by exactly one, because the only pair whose relative order changes is the pair being
> swapped. So I need at least `inv` swaps. And bubble sort, which only ever swaps a `1` followed
> by a `0`, removes exactly one inversion per swap and stops at zero — so `inv` swaps are enough.
> Matching bounds, so the answer is exactly `inv`.
>
> Now, counting inversions in general is `O(n log n)` with merge sort, but with only two symbols
> it collapses: the inversions ending at position `j` are just the number of `1`s before `j`. So
> I keep one counter.
>
> I walk the string. On a `1` I bump `black_seen`. On a `0` I add `black_seen` to the total —
> that white ball has to cross every black ball currently to its left, one swap per crossing.
>
> One pass, two integers: `O(n)` time, `O(1)` space. And note the total can be around
> `2.5 × 10^9` on the worst input, so in Java I'd accumulate into a `long`. The point is that I
> never perform a swap — a simulation would need 2.5 billion operations just to emit the answer."

---

# 16. How I Should Code It in an Interview

1. Declare `swaps = 0` and `black_seen = 0`, and say what each one means as you write it —
   `black_seen` is "how many `'1'`s are strictly to my left".
2. Iterate over the **characters**, not the indices: `for ball in s:`. You do not need `i`, and
   asking for it invites index bugs.
3. Branch on `'1'` first and increment; put the charge in the `else`. Writing it in this order
   makes the asymmetry explicit: blacks accumulate, whites pay.
4. Return `swaps`.

Order-of-operations traps that actually bite here:

- **Charge the whites, not the blacks.** The mirrored version — count `'0'`s so far and add that
  to each `'1'` — solves the opposite problem (blacks on the left). It is a one-word difference
  and it passes `"101"` by coincidence (both give 1). Test `"100"`: correct answer 2, mirrored
  version 0.
- **The `if`/`else` must be exclusive.** A character is either `'1'` or `'0'`, so there is no
  self-charging hazard — but if you write two separate `if`s and forget the `else`, an
  accidental `black_seen += 1` before the charge would make each black pay for itself.
- **Do not call `s.count('1')` inside the loop.** `str.count` is `O(n)`, so this quietly makes
  your `O(n)` claim false and the code `O(n²)` — the exact mistake the whole problem is about.
- **Do not build a list.** `list(s)` is `O(n)` space for no benefit; the optimal never mutates.
- **Accumulate in a 64-bit type** in any fixed-width language. `50000 × 50000 = 2.5 × 10^9`
  overflows a signed `int`, and it overflows *silently*.
- **Do not sort.** `sorted(s)` gives you the target string, which you did not need — you needed
  the distance to it, and sorting throws away exactly the information (positions) that encodes
  the distance.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "100"
Expected: 2
The single most valuable test. It separates the correct formula (count blacks
seen, charge each white) from the mirrored one (count whites seen, charge each
black), which returns 0 here. "101" does NOT separate them — both give 1.
```

```text
s = "111000"
Expected: 9
Every black crosses every white. Catches returning the number of misplaced
balls (3) or the number of blacks (3) instead of the number of crossings.
```

```text
s = "1111"   and   s = "0000"   and   s = "1"
Expected: 0, 0, 0
Single-colour and single-character inputs. Catches a loop that assumes both
colours are present, and catches off-by-one bounds on a length-1 string.
```

```text
s = "0111"
Expected: 0
Already in the goal shape but with both colours present. Catches counting all
black-white pairs rather than only out-of-order ones — a solution that returns
3 here is counting pairs, not inversions.
```

```text
s = "1" * 50000 + "0" * 50000    (n = 100000)
Expected: 2500000000
Maximum size, maximum answer. Catches any O(n^2) simulation (it will not finish)
and catches a 32-bit accumulator (2.5e9 > 2^31 - 1 wraps to a negative number).
```

---

# 18. Common Interview Mistakes

- **Simulating the swaps.** Even a smart simulation is bounded below by the answer, which is
  quadratic. This is the mistake the problem is designed to catch, and "it's `O(n²)`" is a weaker
  diagnosis than "its runtime is at least the answer".
- **Charging the wrong colour** — counting whites seen so far and adding to each black. Solves
  the mirror-image problem. Passes `"101"`, fails `"100"`.
- **Returning the number of misplaced balls** instead of the number of crossings. On `"111000"`
  that gives 3 instead of 9. Distance is not a count of who is wrong; it is a count of pairs.
- **Reaching for merge-sort inversion counting or a Fenwick tree.** Both are correct and both are
  `O(n log n)` with real code volume. With a two-symbol alphabet they are strictly worse than a
  counter. Recognising *when the general tool degenerates* is part of the answer.
- **Asserting "adjacent swaps = inversions" without proof.** It is true, but an interviewer will
  ask why, and "each swap changes the inversion count by exactly one, and bubble sort only ever
  makes helpful swaps" is a 15-second proof. Not having it makes the solution look memorised.
- **Using a 32-bit accumulator** in Java/C++. Silent wraparound to a negative number on the
  maximal input.
- **Sorting the string** to get the target and then trying to diff it. The target tells you
  nothing you did not already know from the counts; the answer is about positions.
- **Handling `'0'` and `'1'` as integers via `int(ch)` and summing** — harmless but noisy; the
  branch is clearer and avoids a per-character conversion.

---

# 19. Pattern Recognition

## Main Pattern

**Inversion counting via a single running counter, on a two-symbol alphabet.**

The generic shape: *minimum adjacent swaps to reach a target ordering* → *count inversions
relative to that ordering* → *if the alphabet is tiny, replace the `O(n log n)` inversion
machinery with `O(1)`-per-element running counts.*

## What clues should make me think of it?

- The words **"adjacent"** and **"minimum"** in the same sentence. Adjacent-swap distance is
  inversion count; that is a theorem, not a heuristic.
- The **target arrangement is forced** by the input (sorted order, or grouped by category), so
  there is nothing to optimise over — only a distance to measure.
- The **answer can be superlinear** in `n` while `n` is large. That combination is a direct
  instruction not to simulate.
- The values come from a **tiny alphabet** (binary here), which is the signal that the general
  `O(n log n)` inversion count degenerates to counters.

## When should I NOT use this pattern?

- When swaps are **not restricted to adjacent positions**. With arbitrary swaps the minimum is a
  permutation-cycle count (`n - #cycles`), a completely different formula — for a binary string
  it is just "the number of `'1'`s sitting in the white zone".
- When the target is **not fixed** and you must choose it (e.g. *Minimum Swaps to Group All 1's
  Together* — there you slide a window over every possible black block position, because the
  block can go anywhere).
- When elements are **distinguishable and have individual target positions**. Then it is an
  assignment problem, not an inversion count.
- When the alphabet is large: the running-counter shortcut evaporates and you need merge sort or
  a Fenwick tree — still `O(n log n)`, still inversion counting, just with real machinery.

## Related pattern

The direct generalisation is **merge-sort / BIT inversion counting** (*Count of Smaller Numbers
After Self*, *Reverse Pairs*, *Global and Local Inversions*), where the same theorem applies but
the counting needs `O(log n)` per element. The sibling in the other direction is
**prefix-count greedy** — the family where one running integer summarising everything to the
left is enough to charge the current element, which is also the engine behind *Count Number of
Nice Subarrays* (problem 129) and *Product of Array Except Self* (problem 31).

---

# 20. Interview Follow-Ups

**"What if you wanted all the blacks on the left instead?"**
Mirror the roles: count `'0'`s seen so far and add that to the total on each `'1'`. Same `O(n)`.
It is worth noticing that the two answers are not equal and generally not related by any simple
formula — they are distances to two different targets.

**"What if there were three colours with a required order?"**
Still inversion counting: charge each element the number of already-seen elements whose colour
must come *after* it. With `k` colours you keep `k` counters and each element does `O(k)` work,
giving `O(nk)`. Still linear for constant `k`.

**"What if the balls were arbitrary integers and you wanted them sorted?"**
The theorem is unchanged — minimum adjacent swaps is still the inversion count — but computing it
needs merge sort or a Fenwick tree over compressed values: `O(n log n)` time, `O(n)` space.

**"What if arbitrary (non-adjacent) swaps were allowed?"**
The answer collapses. Let `z` be the number of whites; count how many `'1'`s sit in the first `z`
positions — call it `m`. Each such black can be swapped directly with one of the `m` whites
stranded in the right zone, so `m` swaps suffice and are clearly necessary. `O(n)`, but a
completely different formula — which is why "adjacent" was worth reading carefully.

**"Can you output the actual swap sequence?"**
Only lazily. The sequence has length equal to the answer, which can be `2.5 × 10^9`, so you must
yield moves from a generator rather than build a list. The bubble-sort order is one valid
sequence; so is "repeatedly move the leftmost misplaced white left to its slot".

**"The string arrives as a stream and you cannot store it."**
No change at all — the algorithm is already a single forward pass with two integers of state.
That is a nice property to point out, since it means the solution works unchanged for a string
that does not fit in memory.

**"What if some swaps are forbidden (say, position `p` is glued)?"**
Then the row splits into independent segments and the balls cannot cross the barrier at all, so
the goal may be unreachable; if it is reachable, solve each segment independently. Worth naming
because it shows the inversion argument depends on *every* adjacent swap being available.

---

# 21. Alternative Optimal Approach

**Charge each white ball the distance it must travel to its final slot.**

Different derivation, identical cost. The `k`-th white ball (0-indexed) must end up at position
`k`, because the goal string is all whites then all blacks. So if that white ball currently sits
at index `i`, it must move left by `i - k` positions, and each position costs one adjacent swap.
Track `next_white_slot` as `k` and sum the distances.

```python
class SolutionSlot:
    def minimumSteps(self, s: str) -> int:
        swaps = 0
        next_white_slot = 0     # where the next '0' has to end up

        for i, ball in enumerate(s):
            if ball == '0':
                swaps += i - next_white_slot
                next_white_slot += 1

        return swaps
```

- **Time: O(n)**, one pass. **Space: O(1)**.
- The two formulas are the same number, and seeing why is a good sanity check:
  `next_white_slot` is exactly the count of `'0'`s before index `i`, so
  `i - next_white_slot` = (positions before `i`) − (whites before `i`) = **blacks before `i`** =
  `black_seen`. Identical term by term, not merely identical in total.

**Which to write?** The `black_seen` version, for two reasons: it needs no `enumerate`, and it
states the reason directly ("this ball must cross those balls") rather than via a slot
computation that needs a second sentence to justify. But the slot formulation is worth knowing
because it generalises to problems where the target positions are *not* a simple prefix — for
instance *Minimum Swaps to Group All 1's Together II*, where you slide the target block around
the array and need per-position travel distances.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Inversion counting with one running counter (binary alphabet)
**Brute Force:** Bubble sort — repeatedly swap any `'1'` immediately followed by a `'0'`
**Brute Time:** O(n²), and worse, its runtime is bounded below by the answer itself
**Bottleneck:** Enumerating the answer one swap at a time, when the answer can be ~`n²/4`
**Key Insight:** Each adjacent swap changes the inversion count by exactly ±1, and bubble sort
only ever removes one — so min swaps = `inv(s)` exactly; with two symbols
`inv(s) = Σ_{'0' at j} (#'1's before j)`
**Optimal Algorithm:** One pass; `black_seen += 1` on `'1'`, `swaps += black_seen` on `'0'`
**Optimal Time:** O(n) — independent of the answer's magnitude
**Optimal Space:** O(1) — two integers, input never copied or mutated
**Invariant:** Before index `i`, `black_seen` = `'1'`s in `s[0..i-1]` and `swaps` = all
inversions whose right endpoint is below `i`
**Main Edge Case:** `"1"*50000 + "0"*50000` → 2 500 000 000, which overflows a signed 32-bit int
**Main Coding Trap:** Charge the **whites** for the blacks to their left — the mirrored version
answers "blacks on the left" and returns 0 on `"100"`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no Python files, no
notebooks. Searching by problem title, by the LeetCode slug `separate-black-and-white-balls`, by
problem number `2938`, and by the normalised filename `144_separate_black_and_white_balls`
returned nothing.

If an implementation turns up later, the three things to check it against are: (a) run it on
`"100"` — a solution that returns 0 has the colours mirrored and is solving "blacks on the left";
(b) run it on `"111000"` — a solution that returns 3 is counting misplaced balls rather than
crossings; and (c) confirm there is no `str.count`, `list(s)` or nested loop inside the scan,
since any of those silently breaks the `O(n)` / `O(1)` claim that is the whole point of the
solution.
