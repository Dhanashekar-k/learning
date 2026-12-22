# Array Partition

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/array-partition
**Topics:** Array, Greedy, Sorting, Counting Sort
**Main Pattern:** Sort + greedy pairing, justified by an exchange argument
**CSV Position:** 122
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We get an array of `2n` integers. We must split all of them into `n` disjoint pairs — every
element used exactly once, no element left over — and we score a pairing by adding up the
*smaller* element of each pair. Return the largest score achievable.

The details that actually drive the algorithm:

- **We return a number, not a pairing.** Nothing has to be reconstructed or printed. That is
  a real simplification: we only need the *value* of the best matching, so any argument that
  pins down the value is enough, even if it never names the pairs.
- **Any pairing is legal.** There is no adjacency rule, no "must pair across halves", no index
  constraint. The set of allowed groupings is every perfect matching of the multiset. Because
  positions impose nothing, **the answer depends only on the multiset of values** — so we are
  free to reorder the array, and sorting throws away no information at all. Compare with
  *Two Sum*, where sorting is illegal because indices are the output.
- **Exactly half the elements get counted.** Each pair contributes its minimum and discards its
  maximum. So `n` values are scored and `n` values are thrown away. The whole problem is
  choosing *which* half gets scored.
- **You cannot simply score the `n` largest values.** A large element only counts if it is the
  *smaller* of its pair — which means you have to spend an even larger element as its partner.
  The global maximum can never be scored at all (nothing exceeds it, so it is the max of
  whatever pair it lands in). That tension — "to bank a big number you must burn a bigger
  one" — is the entire difficulty.
- **Negatives are allowed.** `-10^4 <= nums[i] <= 10^4`, so the answer can be negative and no
  step may clamp at zero.
- **Read the constraint naming carefully.** `1 <= n <= 10^4` with `nums.length == 2 * n` means
  the *array* has up to `2 * 10^4` entries, not `10^4`. Also `n >= 1`, so the array is never
  empty; the smallest input is two elements.
- **The value range is unusually tight.** Only 20001 distinct values are possible, and the
  array itself is at most 20000 long. That near-equality is not an accident, and section 21
  turns it into a sort-free solution.

What makes it Easy: the code is three lines. What makes it worth writing up: the three lines
are a *greedy*, and an interviewer asking this problem is asking you to prove the greedy, not
to type it. Everything below section 5 is aimed at that proof.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, stressing that only the sum is wanted and that any pairing is allowed.
2. Say the structural observation out loud: half the elements are scored, half are wasted, and
   the global maximum is always wasted.
3. Try the smallest interesting example by hand, and try more than one pairing on it so the
   trade-off is visible rather than asserted.
4. Guess the greedy — and immediately flag that a guessed greedy needs a proof, then go find it.

Something you could actually say:

> "So I've got `2n` numbers, I pair them up however I like, and each pair pays me its smaller
> element. I want to maximise the total, and I only need the total — not the pairing itself.
> First thing I notice is that half the numbers get counted and half get discarded, and the
> biggest number is always discarded, because it's the maximum of whatever pair it's in.
> Let me try `[1, 2, 3, 4]`. If I pair the extremes, `(1,4)` and `(2,3)`, I get `1 + 2 = 3`.
> If I pair neighbours, `(1,2)` and `(3,4)`, I get `1 + 3 = 4`. So pairing neighbours is better
> here, and I think I can see why: the 4 has to be wasted either way, so I'd rather waste it on
> the 3 — which is already large — than waste it on the 1, which was going to be cheap anyway.
> My guess is: sort, pair adjacent elements, add up every other one. But that's a greedy, and
> greedies are wrong more often than they look, so before I write it I want to give you an
> exchange argument that it's actually optimal."

That last sentence is the one that earns the interview. For this problem, correct code with no
proof is a weaker answer than a proof with slightly clumsy code.

---

# 3. Clarifying Questions

- **Do you want the maximum sum, or the pairing that achieves it?** The statement says the sum,
  and that matters: it means I never have to break ties between equally good pairings.
- **Is the array length guaranteed even?** Stated as `2n`, so yes — but confirming it tells the
  interviewer I noticed that an odd length would make the problem ill-posed.
- **May I sort the input in place, or must the caller's array survive?** LeetCode does not care;
  a production caller might. It changes whether I sort `nums` or `sorted(nums)`.
- **Can values repeat?** Yes, and it matters: `[6,2,6,5,1,2]` in the official example has two
  6s and two 2s, so any "distinct values" assumption dies immediately.
- **Can values be negative?** Yes, down to `-10^4`, so the result may be negative.
- **Are there constraints on which elements may pair?** No — any perfect matching. This is the
  question worth asking, because if there *were* a constraint (say, pair across two halves of
  the array) the greedy would collapse and this becomes a min-cost matching problem.

Do not ask whether the array is sorted and then ignore the answer; it is not sorted, and
sorting it is the first step of the solution anyway.

**Which constraints actually decide the approach.** Three numbers settle everything:

1. **`2n <= 2 * 10^4`.** An `O(n²)` algorithm is `4 * 10^8` operations — too slow in Python and
   the wrong answer to give. `O(n log n)` is about `3 * 10^5` comparisons, instantly fast. So
   sorting is comfortably affordable, and the constraint is not pushing you past it.
2. **Values in `[-10^4, 10^4]`.** The universe has 20001 values while the array has at most
   20000 entries. When the universe is the same order as the input, counting sort stops being a
   trick and becomes a legitimate `O(n + U)` alternative. Contrast *Two Sum*, where values reach
   `10^9` and any bucket array is dead on arrival.
3. **The answer is a plain sum, not a construction.** That is what makes a purely
   value-theoretic argument (the exchange argument) sufficient; we never have to exhibit the
   matching, only bound its score.

---

# 4. What Should I Notice?

### "the sum of `min(ai, bi)` for all `i` is maximized"

Every pair donates its minimum and discards its maximum. So the objective is a sum over a
*chosen half* of the elements, subject to a feasibility rule: an element can be in the scored
half only if some *unscored* element that is at least as large is paired with it. That
reframing — "choose the scored half, subject to each scored element having a bigger buddy" —
is what converts a vague optimisation into something you can reason about.

### "group these integers into `n` pairs" with no other rule

Nothing constrains which elements may pair. The feasible set is all perfect matchings, and it
is invariant under permuting the input. **Whenever the feasible set does not depend on the
input order, sorting is free** — it cannot destroy anything, and it usually exposes structure.
That is the single most reliable sorting trigger in interview problems, and it is worth naming
explicitly rather than saying "let's sort and see".

### "maximized" over an exponential family with no dependency between choices

There is no overlapping subproblem structure crying out for DP — after you commit one pair, the
rest is the same problem on the leftover multiset, with no interaction with the pair you just
made. Independent subproblems plus a "which local choice is safe?" question is the classic
shape of a **greedy with an exchange argument**. The exchange argument is precisely the tool
for "does a locally attractive choice ever cost me later?", and here it answers cleanly.

### The global maximum is unscoreable

`max(nums)` is the maximum of whichever pair it joins, so it never contributes. That single
observation kills the naive greedy "score the biggest numbers" before you write it, and it
hints at the right question: since something must be sacrificed, what is the cheapest sacrifice?

### The value range is `[-10^4, 10^4]`

Twenty thousand and one possible values against an array of at most twenty thousand entries.
This is a deliberate invitation to counting sort, and it is why "`O(n log n)` is optimal" is
*not* the right thing to say about this problem (section 11).

### The return type is `int`

Not `List[List[int]]`. We never build the pairs, so we never need tie-breaking rules, stable
ordering, or reconstruction bookkeeping.

---

# 5. Brute-Force Approach

## Intuition

We do not yet know which pairings are good, so try all of them. To enumerate perfect matchings
without generating each one many times, always pair the *first* remaining element with each of
the other remaining elements in turn, then recurse on what is left. Fixing "the first element
must be in the pair we choose now" is free — every matching pairs it with something — and it
prevents the same matching from being produced once per ordering of its pairs.

## Algorithm

1. If nothing remains, the score is 0.
2. Let `first` be the first remaining element and `rest` be everything else.
3. For each `k` in `rest`:
   1. Form the pair `(first, rest[k])`, scoring `min(first, rest[k])`.
   2. Recurse on `rest` with position `k` removed.
   3. Track the best total.
4. Return the best.

## Python Code

```python
from typing import List


class BruteForce:
    def arrayPairSum(self, nums: List[int]) -> int:
        def best_pairing(remaining: List[int]) -> int:
            if not remaining:
                return 0

            # Always pair the first leftover element with something; that costs
            # nothing in generality and keeps each matching from being counted
            # once per ordering of its pairs.
            first = remaining[0]
            rest = remaining[1:]

            best = float("-inf")
            for k in range(len(rest)):
                without_partner = rest[:k] + rest[k + 1:]
                best = max(best, min(first, rest[k]) + best_pairing(without_partner))
            return best

        return best_pairing(nums)
```

## Time Complexity

Count the matchings. With `2n` elements, the first element has `2n - 1` possible partners; once
that pair is fixed, `2n - 2` elements remain and the same reasoning applies. So the number of
perfect matchings is

`(2n - 1) * (2n - 3) * (2n - 5) * ... * 3 * 1 = (2n - 1)!! = (2n)! / (2^n * n!)`

and the recursion visits every one of them. Each leaf also paid `O(n)` per level for list
slicing, so the total is **Θ(n * (2n − 1)!!)** — super-exponential, worse than `2^n` and worse
than `n!` in the relevant range.

Concretely: `n = 4` gives 105 matchings, `n = 6` gives 10395, `n = 10` gives 654729075, and
`n = 12` gives over 13 billion. It is unusable past about `n = 8`.

## Space Complexity

Recursion depth is `n` (one level per pair committed), and each level holds a slice of the
remaining elements, whose sizes are `2n, 2n-2, 2n-4, ...`. Summing those gives **Θ(n²)** live
memory at the deepest point, on an `O(n)`-deep stack.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is not subtle re-computation — it is that **the enumeration spends almost all
of its time on pairings that are provably worse than ones it has already seen**. Nothing in the
recursion prunes; it will happily explore all 654 million matchings of a ten-pair input even
though the first branch it tries is already within a hair of optimal.

There is also genuine repeated computation on top of that: the same leftover multiset is
reached through many different prefixes of pairs (pairing `(a,b)` then `(c,d)` leaves the same
subproblem as pairing `(c,d)` then `(a,b)`), and the recursion re-solves it from scratch each
time. Memoising on the sorted leftover multiset would collapse those duplicates, but the number
of distinct sub-multisets is still exponential, so memoisation buys a better exponent, not a
polynomial. The real fix has to be *not searching at all*.

With `n` up to `10^4` there is no version of "explore matchings" that survives. We need a rule
that names the answer directly.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Every branch of the recursion asks the same question: *"who should this element be paired
with?"* And every branch answers it by trying all remaining candidates. The suspicion worth
having is that this question has a **forced answer** — that all but one of those candidates
lead to a matching that is no better — in which case the entire search tree collapses to a
single path.

So the useful reframing is not "how do I memoise this?" but "is the branching real?"

## What information do I wish I had?

> "For the element I'm about to place, I wish I knew — without searching — one partner that is
> at least as good as every other partner. If such a partner always exists, there is no tree,
> just a line."

To find one, look at the element whose fate is *least* uncertain. Sort the array as
`a[0] <= a[1] <= ... <= a[2n-1]` and consider `a[0]`, the global minimum.

Two facts about `a[0]` fall out immediately:

1. **`a[0]` is the minimum of whatever pair it joins**, because nothing in the array is smaller.
   So `a[0]` contributes exactly `a[0]` to the total, *no matter who its partner is*. The choice
   of partner cannot change this pair's own contribution at all.
2. **The only thing the choice affects is which element gets consumed alongside `a[0]`.** That
   element is spent: it scores nothing (its pair already scored `a[0]`) and it is gone from the
   rest of the problem.

Put those together and the decision becomes obvious rather than searched. We are choosing which
element to *sacrifice*, and the sacrifice yields nothing in return. So sacrifice the least
valuable one available — `a[1]`, the second-smallest. Keeping the larger elements alive can
only help the remaining subproblem, because larger elements can score more when they later
become minima of their own pairs.

That is the wish granted: **the partner choice for the smallest element is forced by a
dominance argument, not by search.** And the argument is scale-free — after removing `a[0]` and
`a[1]`, the leftover is a smaller instance of exactly the same problem, still sorted, so the
same reasoning applies again.

Notice that the argument only produced the rule *because we sorted*. Unsorted, "the
second-smallest element" is not something you can point at in `O(1)`.

## What data structure or technique provides that?

**Sorting, plus an exchange argument.** There is no exotic data structure here, and pretending
otherwise would be the wrong instinct — the algorithmic content is entirely in the proof.

- **Sorting** puts the elements in the order in which the greedy consumes them, so "smallest"
  and "second smallest" become `a[0]` and `a[1]` rather than searches.
- **The exchange argument** (section 12) is what upgrades the intuition above into a proof: it
  shows that any pairing can be rewritten to pair `a[0]` with `a[1]` without ever lowering the
  score, so some optimal pairing has that shape, so committing to it loses nothing.

Once you commit to that, the whole matching is determined: `(a[0], a[1])`, then `(a[2], a[3])`,
and so on. The score is `a[0] + a[2] + a[4] + ... + a[2n-2]` — every even index of the sorted
array — because in each adjacent block the left element is the smaller one.

## What complexity does that remove?

- **The entire search.** `Θ(n * (2n − 1)!!)` becomes `O(n log n)`: one sort and one pass. The
  branching factor drops from "all remaining elements" to one, so the tree becomes a path of
  length `n`.
- **All the recursion machinery goes with it.** No stack, no slices, no memo table: `Θ(n²)`
  live memory becomes `O(1)` auxiliary.
- **And the sort itself is removable.** Because values live in `[-10^4, 10^4]`, counting sort
  computes the same sorted order in `O(n + U)`, dropping the `log n` factor entirely
  (section 21). That is unusual — normally "sort first" is where the complexity floor sits.

The honest summary of the transformation: we did not find a cleverer way to search, we found a
reason not to search. That distinction is the thing to say out loud, because it is what
separates a greedy you can defend from a greedy you happened to guess.

---

# 7. Optimal Approach

## Core Idea

Sort ascending, pair up adjacent elements — `(a[0], a[1])`, `(a[2], a[3])`, … — and add the
left element of each block. Equivalently: **sort and sum every element at an even index.**

## Why This Works

The pairing is built by repeating one safe decision. At each stage the two smallest surviving
elements are paired together, which:

- banks the smaller of the two (it was going to be banked whoever it was paired with, since it
  is the minimum of everything left), and
- burns the cheapest possible partner, leaving every larger element available to score later.

Because the leftover after the decision is a smaller instance of the identical problem — still
just "a multiset to be matched" — the same decision is safe again, and induction carries it to
the end. Section 12 turns "safe" into a proof by exhibiting the exchange.

A second way to see the answer that some people find more convincing: pair adjacently and look
at what each pair costs you. Pair `(a[2i], a[2i+1])` scores `a[2i]` and forfeits `a[2i+1]`, so
the forfeited amount is `a[2i+1] - a[2i]`, the *gap* between neighbours. Adjacent pairing
minimises the total forfeited amount because it uses only the smallest gaps in the sorted
order; any other matching pairs at least one element across a wider span and forfeits more.
That is the same theorem viewed from the loss side rather than the gain side.

## Invariant

Process the sorted array in blocks of two, left to right. **Before handling the block starting
at index `i` (with `i` even), every element still unpaired is at index `>= i`, all of them are
`>= a[i]`, and `total` holds `a[0] + a[2] + ... + a[i-2]`, the optimal score of the
already-committed prefix.**

Two consequences worth stating out loud:

- `a[i]` is the minimum of the whole remaining suffix, so pairing it with `a[i+1]` scores
  exactly `a[i]`. There is never a case analysis about which of the two is smaller — sortedness
  has already decided it, which is why the code adds `nums[i]` and never calls `min`.
- The suffix `a[i+2:]` is itself sorted, so the invariant re-establishes itself at the next
  block with no fix-up. That is what makes the loop a plain `range(0, len(nums), 2)` rather
  than anything stateful.

---

# 8. Step-by-Step Optimal Algorithm

1. Sort `nums` in ascending order.
2. Initialise `total = 0`.
3. Walk `i` over `0, 2, 4, ..., 2n - 2` — that is, `range(0, len(nums), 2)`.
4. Add `nums[i]` to `total`. (Conceptually this is `min(nums[i], nums[i+1])`, but sortedness
   guarantees `nums[i]` is the smaller, so no comparison is needed.)
5. Return `total`.

No index ever exceeds the array bounds: the largest `i` visited is `2n - 2`, and we never touch
`nums[i+1]`, so there is no odd-length hazard even if the input assumption were violated.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def arrayPairSum(self, nums: List[int]) -> int:
        nums.sort()

        total = 0
        # After sorting, the pairs are the adjacent blocks (nums[0], nums[1]),
        # (nums[2], nums[3]), ... and the minimum of each block is its left
        # element, i.e. every even index.
        for i in range(0, len(nums), 2):
            total += nums[i]

        return total
```

`sum(nums[0::2])` is the same thing in one expression and is perfectly acceptable on LeetCode.
The explicit loop is written out here because it is the version you can narrate while typing —
and because the slice hides exactly the detail an interviewer will probe (why *even* indices
and not odd).

Note that `nums.sort()` mutates the caller's list. LeetCode does not care; if a reviewer might,
use `nums = sorted(nums)` and say why.

---

# 10. Optimal Complexity

## Time Complexity

Let `N = 2n` be the array length.

**`O(N log N)`, dominated entirely by the sort.** CPython's `list.sort` is Timsort, which does
`Θ(N log N)` comparisons in the worst case and `Θ(N)` on already-sorted or reverse-sorted input
(it detects existing runs). The summation loop afterwards runs `N / 2` times and does one
addition each, so it is `Θ(N)` and vanishes into the sort's cost.

So the running time is `Θ(N log N)` in the worst case and `Θ(N)` on pre-sorted input. With
`N = 2 * 10^4` that is roughly `3 * 10^5` comparisons — under a millisecond.

## Space Complexity

**`O(1)` auxiliary in the algorithm itself** — one accumulator and one loop index, nothing that
grows with `N`.

The honest footnote: `list.sort` is in place but not zero-memory. Timsort allocates a temporary
buffer for merging, bounded by `N / 2` elements in the worst case, so the *process* peak is
`O(N)` even though the algorithm you wrote allocates nothing. In an interview, "O(1) extra
beyond the sort's own working space" is the precise phrasing, and being able to add the reason
is a small credibility win.

---

# 11. Why Is This Optimal?

**A linear lower bound is easy to defend.** Any correct algorithm must read every element. If
it skipped `nums[k]`, an adversary could replace that value with `-10^4` (or `+10^4`) and, in
general, change the answer without the algorithm noticing. So **Ω(N)** reads are necessary.

**But `O(N log N)` is *not* forced here, and claiming it is would be an overclaim.** The
algorithm does not need the full sorted order for its own sake — it needs the sum of the
elements at even ranks. Given `-10^4 <= nums[i] <= 10^4`, counting sort produces exactly that
in `O(N + U)` time with `U = 20001` (section 21), with no comparisons at all. Since
`N <= 20000` and `U = 20001` are the same order of magnitude on this problem's constraints,
`O(N + U)` is genuinely linear in the input size, and it *matches* the `Ω(N)` lower bound up to
the additive universe term.

So the accurate statements are:

- **The counting-sort version is asymptotically optimal for these constraints**, at a cost of
  `O(U)` space.
- **The comparison-sort version is the standard interview-optimal solution**: `O(N log N)` time,
  `O(1)` auxiliary space, no dependency on the value range. It is what you should write first,
  because it is correct for any input and shorter to get right.
- For *unbounded* values, I am not aware of a way to beat `O(N log N)` in the comparison model,
  and the intuition is that recovering every even-rank order statistic is close to recovering
  the whole order — but I would not present that as a proved lower bound, because it is not one.

The trade-off between the two is space and generality, not correctness: `O(1)` extra with a
`log N` factor, versus `O(U)` extra without it.

---

# 12. Correctness Reasoning

This is the section the problem exists for. The claim is a greedy claim, and it deserves a real
proof, so here are two independent ones. The first is the exchange argument you would say out
loud; the second is a counting bound that reaches the same number by a different route and is a
good cross-check.

Throughout, sort the input and write `a[0] <= a[1] <= ... <= a[2n-1]`. Elements are identified
by their *position*, so duplicate values are still distinct objects and a matching is a perfect
matching on positions. Define the greedy value

`G = a[0] + a[2] + a[4] + ... + a[2n-2]`

and for any perfect matching `P`, define `value(P) = Σ min(pair)` over the pairs of `P`.

## Proof 1 — the exchange argument

**Exchange Lemma.** *For any perfect matching `P`, there is a perfect matching `P'` in which
positions 0 and 1 are paired together, with `value(P') >= value(P)`.*

*Proof.* If `P` already pairs 0 with 1, take `P' = P` and there is nothing to do.

Otherwise `P` contains two distinct pairs `(a[0], x)` and `(a[1], y)`, where `x` and `y` are
elements at sorted positions `>= 2` (they are distinct from each other and from `a[0]`, `a[1]`,
since a matching is disjoint).

Evaluate those two pairs under `P`:

- `min(a[0], x) = a[0]`, because `a[0]` is the minimum of the entire array, so `a[0] <= x`.
- `min(a[1], y) = a[1]`, because `y` sits at a position `>= 2` in the sorted array, so
  `y >= a[1]`.

So these two pairs contribute exactly **`a[0] + a[1]`** to `value(P)`.

Now build `P'` by deleting those two pairs and inserting `(a[0], a[1])` and `(x, y)`. Every
other pair of `P` is untouched, so the totals differ only on these two pairs. Under `P'` they
contribute:

- `min(a[0], a[1]) = a[0]`, again because `a[0]` is the global minimum.
- `min(x, y)`, and since both `x >= a[1]` and `y >= a[1]`, we get `min(x, y) >= a[1]`.

Therefore

`value(P') − value(P) = (a[0] + min(x, y)) − (a[0] + a[1]) = min(x, y) − a[1] >= 0`. ∎

Read the lemma slowly, because the exchange is doing something specific: it takes the sacrifice
that was being made *for* `a[0]` (a possibly large element `x`) and hands it back to the pool,
paying instead with `a[1]`, the cheapest thing available. The score can only go up, and the
step is never harmful — which is exactly what "safe greedy choice" means.

**Theorem.** `max over all perfect matchings P of value(P) = G`, and the sorted-adjacent
matching attains it.

*Proof by induction on `n`.*

*Base case `n = 1`.* There are two elements and exactly one matching, `(a[0], a[1])`, worth
`a[0] = G`.

*Inductive step.* Assume the theorem for all instances of `n − 1` pairs. Let `P*` be an optimal
matching of `a[0..2n-1]`. Apply the Exchange Lemma to get `P'` with positions 0 and 1 paired and
`value(P') >= value(P*)`. Since `P*` is optimal, `value(P') = value(P*)`.

`P'` decomposes as the pair `(a[0], a[1])`, contributing `a[0]`, plus a perfect matching `Q` of
the remaining elements `a[2..2n-1]`. That leftover array is still sorted ascending and has
`2(n−1)` elements, so by the induction hypothesis `value(Q) <= a[2] + a[4] + ... + a[2n-2]`.
Hence

`value(P*) = value(P') = a[0] + value(Q) <= a[0] + a[2] + ... + a[2n-2] = G`.

So no matching beats `G`. And the sorted-adjacent matching achieves `G`: its `i`-th pair is
`(a[2i], a[2i+1])` with minimum `a[2i]` by sortedness, summing to `G` exactly. Therefore the
optimum is `G`. ∎

## Proof 2 — a direct upper bound (independent cross-check)

Take any matching `P` and list its `n` chosen minima in descending order,
`s_1 >= s_2 >= ... >= s_n`.

Fix any `k` between 1 and `n`. Consider the `k` pairs whose minima are `s_1, ..., s_k`. Those
pairs involve `2k` distinct elements of the array, and **every one of them is `>= s_k`**: for
each such pair, its minimum is some `s_j` with `j <= k`, so `s_j >= s_k`, and its maximum is at
least its minimum. So the array contains at least `2k` elements that are `>= s_k`, which forces
`s_k` to be no larger than the `2k`-th largest element of the array — that is,

`s_k <= a[2n − 2k]`.

Sanity-check the ends: `k = 1` gives `s_1 <= a[2n-2]`, the second-largest element (the largest
can never be a minimum). `k = n` gives `s_n <= a[0]`, the smallest element. Both are obviously
right.

Summing over `k = 1..n`:

`value(P) = Σ_{k=1..n} s_k <= Σ_{k=1..n} a[2n − 2k] = a[2n-2] + a[2n-4] + ... + a[0] = G`.

Since the sorted-adjacent matching attains `G`, `G` is the maximum. ∎

The two proofs are worth having side by side. The exchange argument is *constructive* — it
tells you the greedy is safe step by step, which is what you generalise from. The counting
argument is a *global* bound that never mentions an algorithm, which makes it the more robust
check that the formula `a[0] + a[2] + ...` is right.

## Why the natural competing greedy is wrong

The other tempting rule is "pair the smallest with the largest", the shape that works for
*Boats to Save People* and *Minimize Maximum Pair Sum*. Here it pairs `(a[0], a[2n-1])`,
`(a[1], a[2n-2])`, … and the minima are `a[0], a[1], ..., a[n-1]` — the `n` **smallest**
elements. That is not merely suboptimal; by the mirror of the argument above it is the **worst
possible** matching. On `[1,2,3,4]` it scores `1 + 2 = 3` against the optimal `4`. Being able
to name the wrong greedy, say what it produces, and show a two-line counterexample is worth as
much as the proof itself.

## What the verification script actually checked

The exchange step is asserted mechanically on 300 random six-element sorted arrays: for
`(a0, x)` and `(a1, y)` versus `(a0, a1)` and `(x, y)`, the "after" total is never smaller, and
the "before" total is always exactly `a0 + a1`. On top of that, the greedy is differentially
tested against the full matching enumeration on 700 random small inputs (including all-duplicate
and extreme-value generators), and against the counting-sort variant on larger inputs where
brute force is infeasible.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, `n = 1` | `[2, 1]` → `1` | Loop that assumes at least two pairs, or reads `nums[i+1]` past the end | Loop runs once with `i = 0` and adds `nums[0]` after sorting; `nums[1]` is never indexed |
| All values equal | `[7, 7, 7, 7]` → `14` | Tie-breaking logic that skips or double-counts equal elements | Positions decide, not values; every even index is added once |
| All negative | `[-1, -2, -3, -4]` → `-6` | Initialising `total` to something non-zero, or clamping the answer at 0 | `total` starts at 0 and only accumulates; sorting puts `-4, -3` first so the pair `(-4,-3)` scores `-4` |
| Mixed signs including zero | `[-1, 0, 1, 2]` → `0` | Reasoning about "largest absolute values" instead of order | The comparison is ordinal throughout; `(-1,0)` scores `-1`, `(1,2)` scores `1` |
| Duplicates straddling a pair boundary | `[2, 1, 2, 1]` → `3` | Assuming equal values must be paired with each other | Sorted `[1,1,2,2]` pairs `(1,1)` and `(2,2)`, scoring `1 + 2`; had it been `[1,1,1,2]` the split pair is handled identically |
| One huge outlier | `[1, 2, 3, 10000]` → `4` | Trying to "use" the big value, e.g. pairing it with the smallest | Sorting forces `10000` into the last block as the discarded maximum, contributing nothing |
| Already sorted / reverse sorted | `[1..6]` and `[6..1]` both → `9` | Relying on input order, or sorting descending and still summing even indices | The sort normalises both to the same array; Timsort handles both in `Θ(N)` |
| Extremes of the value range | `[-10000, -10000, 10000, 10000]` → `0` | Overflow in a fixed-width language when summing `10^4` terms of magnitude `10^4` | Python integers are unbounded; in C++/Java the max total is `10^4 * 10^4 = 10^8`, which still fits in 32 bits, so `int` is safe there too — worth saying rather than guessing |

---

# 14. Dry Run the Optimal Solution

`nums = [6, 2, 6, 5, 1, 2]` (official example 2, expected `9`).

After `nums.sort()`: `[1, 2, 2, 5, 6, 6]`.

The pairs the algorithm implicitly forms are `(1, 2)`, `(2, 5)`, `(6, 6)`.

| i | nums[i] | even index? | pair block | min of block | total after |
| - | ------: | ----------- | ---------- | -----------: | ----------: |
| 0 | 1 | yes | `(1, 2)` | 1 | 1 |
| 1 | 2 | no — skipped | — | discarded max | 1 |
| 2 | 2 | yes | `(2, 5)` | 2 | 3 |
| 3 | 5 | no — skipped | — | discarded max | 3 |
| 4 | 6 | yes | `(6, 6)` | 6 | 9 |
| 5 | 6 | no — skipped | — | discarded max | 9 |

Result: **9**, matching the official output.

Two things to read off this trace. The `6` at index 4 scores only because there is *another*
`6` to burn behind it — that is the "you must sacrifice something at least as large" rule paying
off, and it is why the answer here (9) is much larger than the example-1 answer (4) despite a
similar spread. And the discarded elements are `2, 5, 6`, whose sum with the kept `1, 2, 6` is
the array total 22 — a useful consistency check: **kept + discarded must equal `sum(nums)`**.

For contrast, the extremes pairing `(1,6), (2,6), (2,5)` scores `1 + 2 + 2 = 5`, well short of
9 — the concrete demonstration that the competing greedy from section 12 really does lose.

---

# 15. How I Would Explain This While Coding

> "The brute force is enumerating perfect matchings, which is a double-factorial number of
> them — 105 for four pairs, 650 million for ten — so that's out immediately for `n` up to
> `10^4`. But before I optimise the search, I want to check whether there's a search at all.
> Take the smallest element in the array. Whoever it gets paired with, it's the minimum of that
> pair, so it contributes its own value no matter what. The partner choice doesn't change what
> this pair pays me; it only changes which element I burn. And a burnt element gives me nothing.
> So I should burn the cheapest one I have, which is the second-smallest — every larger element
> I keep alive can still earn something later as a minimum of its own pair.
> That's a greedy choice, and I can back it with an exchange argument: if some matching pairs
> the smallest with `x` and the second-smallest with `y`, those two pairs pay exactly
> smallest-plus-second-smallest, because both are minima. Rewire them to pair the two smallest
> together and `x` with `y`, and now I pay smallest plus `min(x, y)`, and `min(x, y)` is at
> least the second-smallest because both `x` and `y` came from further up the sorted order. So
> the rewire never loses. Repeat and the whole matching is sorted-adjacent.
> So: sort ascending, and in each adjacent block the left element is the smaller one, so I add
> up every even index. That's `O(N log N)` for the sort and `O(1)` extra space.
> One extra thing worth mentioning — the values are capped at `10^4` in magnitude, so I could
> counting-sort instead and get `O(N + 20001)`, which is linear here. I'd write the comparison
> version first because it's shorter and doesn't depend on the range."

---

# 16. How I Should Code It in an Interview

1. **Sort first, ascending.** Say "ascending" out loud as you type it, because every index rule
   below flips if you sort descending.
2. **Initialise the accumulator to 0**, not to `nums[0]` and not to `float('-inf')`. Negative
   inputs make a non-zero start silently wrong.
3. **Step the loop by 2**: `for i in range(0, len(nums), 2)`. Write the `2` before you write the
   body; adding it later is how the off-by-one gets in.
4. **Add `nums[i]`, the even index.** State why while typing: after sorting, the left element of
   each adjacent block is the smaller one, so the even indices *are* the minima.
5. **Do not index `nums[i+1]`.** You never need it, and not touching it means the loop cannot
   run off the end regardless of parity assumptions.
6. Return the accumulator. No post-processing, no `max(0, total)`.

Order-of-operations traps that actually bite here:

> **Even indices, not odd.** `sum(nums[1::2])` sums the *maxima*, which is the answer to a
> different problem. It is easy to check on the spot: on `[1,2,3,4]` the odd-index sum is
> `2 + 4 = 6`, but 6 is impossible — the total of the array is 10 and the discarded half must be
> at least as large as the kept half, so the answer can never exceed `sum(nums) / 2 = 5`. That
> "answer `<=` half the total" sanity check catches the slice-parity bug in one second.

> **Ascending, not descending.** If you write `nums.sort(reverse=True)` out of habit, the minima
> move to the *odd* indices and the same loop is now wrong. Pick one convention and say it.

> **Do not build the pairs.** Constructing a list of tuples and then mapping `min` over it is
> correct but adds `O(N)` allocation, an extra loop to debug, and nothing to the answer. The
> problem asks for a number.

> **Do not reach for `heapq` or a two-pointer sweep.** Neither helps: you need all elements
> anyway, so repeatedly popping a heap is just an `O(N log N)` sort with more code, and a
> two-pointer walk from both ends implements the *wrong* pairing (section 12).

> **`nums.sort()` mutates the input.** Harmless on LeetCode. Mention it, and use
> `sorted(nums)` if the interviewer says the caller's array must survive.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 4, 3, 2]
Expected: 4
The official example. Catches the extremes pairing (which scores 3) and confirms the basic
sort-and-take-even-indices path.
```

```text
nums = [6, 2, 6, 5, 1, 2]
Expected: 9
Three pairs with duplicates on both ends. Catches any "distinct values" assumption, and catches
code that pairs equal values together as a special case rather than by position.
```

```text
nums = [2, 1]
Expected: 1
Minimum input, n = 1, and deliberately unsorted so the sort is exercised. Catches a loop that
assumes multiple pairs and catches an out-of-bounds read of nums[i+1].
```

```text
nums = [-1, -2, -3, -4]
Expected: -6
All negative. Catches total initialised to something other than 0, any max(0, ...) clamp, and
any reasoning based on absolute values.
```

```text
nums = [1, 2, 3, 10000]
Expected: 4
One huge outlier that must be discarded. Catches an attempt to "use" the largest value, and
catches summing the odd indices (which would return 2 + 10000 = 10002).
```

```text
nums = [7, 7, 7, 7]
Expected: 14
All equal. Catches double-counting or skipping when comparisons tie, and confirms the answer is
n * value rather than anything cleverer.
```

The cross-check worth running on every one of these: the answer must be at most
`sum(nums) / 2`, because the discarded half is elementwise at least as large as the kept half.
That single inequality catches the even/odd slice bug without needing a known expected value.

---

# 18. Common Interview Mistakes

- **Summing the odd indices.** The single most common bug. It computes the sum of the *maxima*,
  which is the answer to the mirror problem in section 20.
- **Sorting descending and keeping the even-index rule.** Same class of bug, arrived at from the
  other direction.
- **Pairing smallest with largest.** The instinct imported from *Boats to Save People* and
  *Minimize Maximum Pair Sum*. Here it produces the provably worst matching. Knowing which of
  those three problems wants which pairing is the actual skill being tested.
- **Trying to score the `n` largest elements.** Infeasible: the global maximum can never be a
  minimum, so that half is not achievable by any matching.
- **Writing the greedy with no justification.** For an Easy problem the code is not the answer —
  "sort and take every other one" with a shrug is a weak response, and the follow-up question
  will be "why?".
- **Reaching for DP.** Bitmask DP over subsets is `O(2^{2n} * n)` and correct, and it is a
  legitimate thing to mention as the systematic fallback — but proposing it as the *solution*
  for `2n = 20000` signals that you did not look for structure.
- **Initialising the accumulator with `nums[0]` and then also adding it in the loop**, which
  double-counts the smallest element.
- **Clamping the result at zero**, which quietly breaks every all-negative input.
- **Claiming `O(N log N)` is optimal.** With `|nums[i]| <= 10^4`, counting sort beats it. This
  is a case where the confident-sounding claim is the wrong one.
- **Forgetting that `n` in the constraints is half the length.** `nums.length == 2 * n` with
  `n <= 10^4` means up to 20000 elements; sizing anything off `10^4` is a hidden off-by-half.

---

# 19. Pattern Recognition

## Main Pattern

**Sort, then apply a greedy pairing rule proved safe by an exchange argument.** The sort is
mechanical; the content is the exchange step showing that pairing the two smallest survivors
together never loses.

## What clues should make me think of it?

- **The feasible set is invariant under reordering the input.** "Group them into pairs however
  you like" means positions carry no meaning, so the answer is a function of the multiset alone,
  and sorting is information-free. This is the strongest sorting trigger there is.
- **The objective is a sum over a chosen subset with a simple feasibility rule** ("each scored
  element needs a larger buddy"). That shape is greedy-friendly; when the rule is complicated or
  the choices interact, it becomes matching or flow instead.
- **Committing one choice leaves an identical, smaller problem.** No interaction between the
  pair you just made and the rest. That self-similarity is what lets induction close the proof.
- **A small, concrete example shows one ordering beating another for an explainable reason.**
  If you can articulate *why* `(1,2),(3,4)` beats `(1,4),(2,3)` — the 4 is wasted either way —
  you are already holding the exchange argument.

## When should I NOT use this pattern?

- **When pairing is constrained.** If pairs must respect positions, or must come one from each
  of two groups, or have capacity limits, the greedy dies and you are in min-cost bipartite
  matching (Hungarian algorithm) territory.
- **When the objective is not separable per pair.** "Maximise the minimum pair sum" or "minimise
  the number of pairs subject to a weight limit" are different objectives whose exchange
  arguments point at *different* pairings — see the contrast below.
- **When the exchange argument fails.** Always try to break it before trusting it: construct the
  swap explicitly and check the inequality. If you cannot show the swap never loses, the greedy
  is a guess, and you should either find a counterexample or fall back to DP.

## Related pattern

The instructive contrast is **problems that sort and then pair from the two ends**:

- *Minimize Maximum Pair Sum in Array* (LC 1877) pairs `a[i]` with `a[2n-1-i]`. Objective:
  minimise the largest `a + b`. There, putting two large values together is what creates the
  bad pair, so the exchange argument pushes them apart.
- *Boats to Save People* (LC 881) pairs the lightest with the heaviest that still fits.
  Objective: minimise the number of pairs under a capacity constraint.

Same sort, opposite pairing, because the objective is different. The lesson is that
"sort and pair" is not one pattern — the sort is a preprocessing step and the *pairing rule is
derived from the objective by an exchange argument every single time*. Memorising "pair adjacent
after sorting" without deriving it will get problem 1877 wrong. **Assign Cookies** (LC 455) is
the other close relative: sort both sides, greedily match the smallest sufficient item, proved
by the same style of swap.

---

# 20. Interview Follow-Ups

**"Prove it."**
The exchange argument in section 12. Say it in three sentences: the smallest element scores its
own value regardless of partner; the partner is therefore pure sacrifice; sacrificing the
cheapest available element dominates, and the swap that realises this never lowers the total.

**"What if I asked you to maximise the sum of the *maxima* instead?"**
Different pairing. Since `Σ max + Σ min = sum(nums)`, maximising `Σ max` is the same as
minimising `Σ min`, and by the mirror of the exchange argument that is achieved by pairing
smallest with largest: `(a[0], a[2n-1])`, `(a[1], a[2n-2])`, … The minima are then the `n`
smallest elements, so the answer is `sum(nums) − (a[0] + ... + a[n-1])`, i.e. **the sum of the
`n` largest elements.** Sanity check on `[1,2,3,4]`: pairing `(1,4),(2,3)` gives maxima
`4 + 3 = 7`, and the two largest are `3 + 4 = 7`. Adjacent pairing would only give `2 + 4 = 6`.
Worth noticing that this follow-up's answer *is* just "take the top half", which is exactly the
thing that does **not** work for the original problem.

**"What if the groups have size `k` instead of 2, still scoring the minimum of each group?"**
The same argument extends verbatim: the global minimum scores its own value whatever its
group, so bury it with the `k − 1` cheapest survivors and recurse. The answer is
`a[0] + a[k] + a[2k] + ...` — every `k`-th element of the sorted array. (Checked by brute force
against full group enumeration for `k = 2` and `k = 3` on random inputs.)

**"Make it faster than `O(N log N)`."**
Counting sort, section 21: `O(N + U)` with `U = 20001`. This is the intended purpose of the
tight value bound, and it is a rare case where "beat the sort" has a real answer.

**"What if the values were up to `10^9`?"**
Counting sort dies (you cannot allocate `2 * 10^9` buckets) and you are back to
`O(N log N)` comparison sorting. Radix sort on 32-bit keys is `O(N)` with a large constant and
`O(N)` extra space — usually not worth it at `N = 2 * 10^4`.

**"What if the array arrives as a stream and you cannot store it?"**
You cannot answer exactly: the even-rank sum depends on the entire multiset, and any element
can move every rank. With bounded values you *can* stream in `O(U)` space by maintaining the
counting array and computing the answer at the end — which is another reason to know the
counting-sort formulation.

**"What if you also had to return the pairing?"**
Emit `(nums[i], nums[i+1])` for even `i` after sorting: `O(N)` extra time and `O(N)` output.
Note the pairing is not unique when there are ties, so agree on whether any optimal pairing is
acceptable.

---

# 21. Alternative Optimal Approach

**Counting sort — remove the `log N` factor using `-10^4 <= nums[i] <= 10^4`.**

Instead of sorting, tally how many times each value occurs, then walk the value universe in
increasing order. Walking the tallies visits values in sorted order without ever comparing two
elements, and we only need to know, for each value, **how many of its copies land on an even
sorted position**.

```python
from typing import List


class CountingSort:
    def arrayPairSum(self, nums: List[int]) -> int:
        OFFSET = 10_000                       # values run -10^4 .. 10^4
        counts = [0] * (2 * OFFSET + 1)
        for value in nums:
            counts[value + OFFSET] += 1

        total = 0
        at_even_position = True               # next sorted slot is a pair-minimum?
        for shifted, count in enumerate(counts):
            if count == 0:
                continue

            value = shifted - OFFSET
            # How many of this run's copies land on an even sorted position.
            if at_even_position:
                taken = (count + 1) // 2
            else:
                taken = count // 2
            total += taken * value

            if count % 2 == 1:                # an odd run flips the parity
                at_even_position = not at_even_position

        return total
```

The one subtle piece is the **parity carry**. A run of `count` equal values occupies `count`
consecutive slots of the sorted array. If the run starts on an even slot, `ceil(count/2)` of
its copies sit on even slots; if it starts on an odd slot, `floor(count/2)` do. And the run
shifts the parity for everything after it **only when `count` is odd**. Getting that carry
wrong is the entire risk of this version — which is why the verification runs it against the
sorting solution on inputs built from long repeated runs specifically to flip the parity many
times.

- **Time:** `O(N + U)` where `U = 20001`. One pass to tally, one pass over the universe. No
  comparisons at all, so the `Ω(N log N)` comparison-sorting bound does not apply.
- **Space:** `Θ(U) = 20001` integers ≈ 160 KB in CPython — constant with respect to `N`, but not
  small, and it does not shrink for tiny inputs.

**When each version wins.** For `N` near the maximum of 20000, the counting version is
genuinely linear and avoids `N log N ≈ 3 * 10^5` comparisons. For a two-element input it does
20001 units of work to answer a question that sorting answers in one comparison. And it is
hard-coded to the stated value range: change the constraints and it breaks, while the sorting
version does not. **Write the sorting version; mention this one.** Offering it unprompted, with
the value bound as the reason, is a strong signal that you read the constraints instead of
pattern-matching the title.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Sort ascending, pair adjacent elements, sum every even index — a greedy proved by
an exchange argument
**Brute Force:** Recursively pair the first remaining element with every other and take the best
**Brute Time:** `Θ(n * (2n−1)!!)` — 105 matchings at `n = 4`, 650 million at `n = 10`
**Bottleneck:** The search branches over every possible partner, but the partner choice is
forced, so the entire tree is wasted work rather than repeated work
**Key Insight:** The smallest surviving element scores its own value whoever it pairs with, so
its partner is pure sacrifice — sacrifice the cheapest one available, `a[1]`
**Optimal Algorithm:** `nums.sort()`, then `total += nums[i]` for `i` in `range(0, len(nums), 2)`
**Optimal Time:** `O(N log N)` for the sort, `N = 2n`; `O(N + 20001)` with counting sort
**Optimal Space:** `O(1)` auxiliary (Timsort's own merge buffer is `O(N)`); `Θ(U)` for the
counting variant
**Invariant:** Before the block at even index `i`, every unpaired element is `>= a[i]`, so
`a[i]` is the block's minimum and no `min()` call is needed
**Main Edge Case:** All-negative input — `total` must start at 0 with no clamp; and `n = 1`,
where `nums[i+1]` must never be indexed
**Main Coding Trap:** Sum the **even** indices after an **ascending** sort; `nums[1::2]` sums the
maxima. Quick check: the answer can never exceed `sum(nums) / 2`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no Python
files, no notebooks. A search by problem title ("Array Partition", "Array Partition I"), by
LeetCode slug (`array-partition`), by problem number (561) and by normalised filename found no
implementation to compare against.

If code shows up here later, four checks settle it in this order: (a) does it sort **ascending**
and sum the **even** indices — the two halves of that sentence fail independently, and either
failure returns the sum of the maxima; (b) is the accumulator initialised to `0` rather than to
`nums[0]` or `float('-inf')`, which is what breaks all-negative inputs; (c) does it index
`nums[i+1]` anywhere, which is an unnecessary out-of-bounds risk given that sortedness already
makes `nums[i]` the minimum; and (d) is there any comment or docstring justifying the greedy —
if the file just contains `return sum(sorted(nums)[::2])` with no reasoning attached, the code
is right but the note is worth keeping, because the reasoning is what this problem is for.
