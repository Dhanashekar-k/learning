# Maximum Points You Can Obtain from Cards

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/maximum-points-you-can-obtain-from-cards
**Topics:** Array, Sliding Window, Prefix Sum
**Main Pattern:** Fixed-size sliding window on the complement ("minimise what you leave behind")
**CSV Position:** 151
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

A row of cards, `cardPoints[i]` points each. You make exactly `k` moves; on each move you take
the leftmost or the rightmost card still on the table. Your score is the sum of what you took.
Return the largest score achievable.

Details that matter:

- **You can only take from the two ends.** The middle is unreachable until enough cards around
  it have been removed. That is the constraint that makes the problem look harder than it is.
- **Exactly `k` cards, not "at most `k`".** With all points `>= 1` this is a distinction without
  a difference — more cards is always at least as good — but it is worth registering, because
  the algorithm we build does not depend on positivity at all, and would still be correct if
  zeros or negatives were allowed.
- **`k` can equal `n`.** Then you take every card and the answer is the total. This is not a
  curiosity; it is the case that breaks the natural implementation, because the thing we end up
  minimising over becomes empty.
- **Nobody is playing against you.** No opponent takes cards in between your moves. Every card
  you take is yours to keep. This sounds obvious, but "take from either end" is the exact
  phrasing of the two-player stone-game family, and mis-filing this problem there costs you an
  O(n²) interval DP for no reason.

Constraints: `1 <= len(cardPoints) <= 10^5`, `1 <= cardPoints[i] <= 10^4`, `1 <= k <= n`.
So the maximum possible answer is `10^5 × 10^4 = 10^9` — comfortable in Python, and it does fit
in a signed 32-bit integer (`2.147 × 10^9`), though not with much room to spare.

What actually makes this hard is that the obvious model of the problem — a sequence of `k`
decisions, each with two options — is the wrong model. The number of *decision sequences* is
`2^k`, but the number of *outcomes* is only `k + 1`. Seeing that gap is the whole problem.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and immediately say the thing that classifies it: **there is no opponent.** That
   rules out game DP and sets the expectation that this should be linear.
2. Say what a final selection actually looks like: some cards from the front, some from the
   back, and nothing from the middle.
3. Point out that the *order* of the takes cannot matter, only how many came from each side.
4. Then name the brute force (`2^k` sequences) and immediately name the collapse (`k + 1`
   outcomes), because the collapse is the interesting half.

Something you could actually say:

> "So I take `k` cards, always from one end or the other, and I keep all of them — there's no
> second player, which is worth saying because the phrasing sounds like *Predict the Winner*
> and that one needs interval DP. Here it doesn't.
>
> Whatever I end up with is some prefix of the row plus some suffix of the row, and since I'm
> just summing them, the order I picked them in is irrelevant. So the only real decision is a
> single number: how many did I take from the front? Call it `i`, and the rest, `k - i`, comes
> from the back. That's `k + 1` possible outcomes, not `2^k`.
>
> Brute force is the `2^k` recursion — let me write that first so we agree on correctness — and
> then I want to evaluate all `k + 1` outcomes in linear time total."

---

# 3. Clarifying Questions

- **Is there an opponent, or do I take all `k` cards myself?** The single most important
  clarification here. If cards alternated between two players it is a completely different
  problem.
- **Exactly `k`, or at most `k`?** (Exactly. Ask anyway, and note that with strictly positive
  points the two coincide — showing you know *why* it does not matter is better than not
  noticing.)
- **Can points be zero or negative?** (Not under these constraints. If they could, "at most `k`"
  and "exactly `k`" would diverge, and I would want to know which one is meant.)
- **Is `k <= n` guaranteed?** (Yes, and it means `k == n` is a legal input I have to handle.)
- **Do I need the actual cards taken, or just the score?** (Just the score — which is what lets
  me throw away the order entirely.)

**Which constraints actually decide the algorithm:** `n <= 10^5` is the number that does the
work. It rules out `O(2^k)` instantly, and it also rules out the natural second attempt,
`O(k²)` — evaluating each of the `k + 1` splits with its own `O(k)` summation is `10^10`
operations at the top end. So the target is `O(n)` or `O(n log n)`, and since there is nothing
here to sort, `O(n)` it is. `k <= n` guarantees the split `i + (k - i) = k` never asks for more
cards than exist, which is why every one of the `k + 1` splits is legal. And `k == n` being
allowed is what forces an explicit branch in the final code.

---

# 4. What Should I Notice?

### "Take one card from the beginning or the end of the row" — with no second player

Compare with problem 46, *Predict the Winner*, where the same "either end" mechanic appears.
There, an opponent moves between your moves, so what you can reach later depends on choices you
do not control — which is exactly why it needs an interval DP over `O(n²)` states. Here the
mechanic is identical but the adversary is gone, so *you* control the whole sequence, and a
sequence you fully control can be reordered at will. Spotting that one structural difference is
what separates a linear solution from a quadratic one.

### The final selection is always "a prefix plus a suffix"

Whatever sequence of moves you make, the cards you removed from the left form a contiguous run
starting at index 0, and the ones you removed from the right form a contiguous run ending at
index `n - 1`. There is no way to end up holding an interior card while leaving its neighbours.

### Addition is commutative, so only the counts matter

If you take 2 from the front and 1 from the back, it does not matter whether you went
front-front-back or back-front-front — the same three cards end up in your hand and the sum is
identical. So the `2^k` decision sequences collapse into `k + 1` distinct outcomes indexed by a
single number `i` = how many came from the front.

That collapse is a specific, nameable phenomenon: **the search space is over sequences, but the
objective depends only on a summary of the sequence.** Whenever you notice that, the exponential
search is an illusion and you should be counting *summaries*, not paths.

### `k` can equal `n`

Then "how many did I leave behind" is zero, and any formulation that talks about the cards you
did not take has to cope with an empty collection. Flag it now; it is the one input that will
crash an otherwise correct implementation.

### What you take is two separate blocks; what you leave is one

You take a prefix and a suffix — two pieces, at opposite ends, with a gap between them.
Everything you did *not* take sits in that gap, in one unbroken run. Two pieces are awkward to
slide; one piece is the most standard object in array algorithms. This asymmetry is the hinge of
the whole problem, and section 6 turns it into the algorithm.

---

# 5. Brute-Force Approach

## Intuition

Model the problem exactly as stated: at each of the `k` moves you have two options. Recurse on
both, add the point value of the card you took, and keep the better branch. The state is the
untouched block `cardPoints[left..right]` plus how many moves remain.

This is worth writing even though it is exponential, because it is unarguably correct — it is a
literal transcription of the rules — and because its inefficiency is the thing we are going to
diagnose.

## Algorithm

1. Define `best(left, right, remaining)`: the most points obtainable from the block
   `cardPoints[left..right]` using `remaining` moves.
2. If `remaining == 0`, return 0.
3. Otherwise return the max of:
   - `cardPoints[left] + best(left + 1, right, remaining - 1)` — take the front card;
   - `cardPoints[right] + best(left, right - 1, remaining - 1)` — take the back card.
4. Answer: `best(0, n - 1, k)`.

## Python Code

```python
from typing import List


class SolutionBruteForce:
    def maxScore(self, cardPoints: List[int], k: int) -> int:

        def best(left: int, right: int, remaining: int) -> int:
            # cardPoints[left..right] is what is still on the table.
            if remaining == 0:
                return 0
            take_front = cardPoints[left] + best(left + 1, right, remaining - 1)
            take_back = cardPoints[right] + best(left, right - 1, remaining - 1)
            return max(take_front, take_back)

        return best(0, len(cardPoints) - 1, k)
```

## Time Complexity

**O(2^k).** The recursion tree branches two ways at every level and has depth exactly `k`, so it
has `2^k` leaves and `2^(k+1) - 1` nodes; each node does O(1) work. Note the bound is in terms
of `k`, not `n` — the array length only sets how deep `k` is allowed to go, and in the worst
case `k = n = 10^5`, which is `2^100000`. That is not "slow", it is "will not finish before the
heat death of the sun".

Even at a modest `k = 30` it is about `10^9` calls.

## Space Complexity

**O(k)** for the recursion stack — the depth is `k`, with one frame per pending move. In Python
this is also a hard correctness problem, not just a memory cost: the default recursion limit is
1000 frames, so any input with `k >= 1000` raises `RecursionError` long before the time limit
is reached.

## Why This Approach Is Too Slow / Not Ideal

The waste is exact and easy to name: **the recursion explores orderings, but the score does not
depend on the ordering.**

Every leaf of the tree is a sequence of `k` letters over `{front, back}`. Two leaves that
contain the same *number* of `front`s take the same set of cards and therefore score the same.
There are `C(k, i)` distinct sequences with exactly `i` fronts, and all `C(k, i)` of them are
explored separately, recomputing the same sum from scratch each time. Summing over `i`:

```
C(k,0) + C(k,1) + ... + C(k,k) = 2^k     sequences
                                 k + 1   distinct outcomes
```

So the recursion does `2^k` work to distinguish `k + 1` answers. At `k = 20` that is a million
paths producing 21 different numbers.

A second, smaller waste rides along: each root-to-leaf path re-adds the same prefix sums. The
path `front, front, front` adds `cardPoints[0] + cardPoints[1] + cardPoints[2]`, and so does
every one of the many paths that begins with three fronts.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two layers of repetition, and it pays to remove them one at a time rather than jumping to the
answer.

**Layer 1 — the same state, reached many ways.** The recursion's state is really the pair
"how many taken from the front (`i`), how many taken from the back (`j`)", since
`left = i`, `right = n - 1 - j` and `remaining = k - i - j`. There are only
`O(k²)` such pairs but `2^k` paths reaching them. Memoising on `(i, j)` collapses the tree to
its distinct states, giving `O(k²)` time. That is a real improvement — and it is still far too
slow: with `k = 10^5` it is `10^10` states.

So memoisation is not the fix here. That is a useful thing to feel, because the reflex on seeing
an exponential recursion is "add a cache", and here the cache is not enough.

**Layer 2 — the states themselves are redundant.** Look at what `best` actually returns. Once
you fix `i` (cards taken from the front) the whole outcome is determined: you take
`cardPoints[0..i-1]` and `cardPoints[n-(k-i)..n-1]`, and the score is their sum. The `j`
dimension is not free — `j = k - i` at the end — so the answer is a function of **one** variable:

```
score(i) = sum(cardPoints[0 .. i-1]) + sum(cardPoints[n-(k-i) .. n-1]),   0 <= i <= k
answer   = max over i of score(i)
```

`k + 1` candidates. Computing each one by summing costs `O(k)`, so this is `O(k²)` — the same
`10^10` wall as memoisation. The remaining question is how to get from one candidate to the
next in **O(1)**.

## What information do I wish I had?

> "I wish I could evaluate all `k + 1` candidates without recomputing any sums — ideally by
> turning this into a plain contiguous-subarray problem, because I already know how to sweep
> one of those in a single pass."

The obstacle is the *shape* of the thing being summed. `score(i)` sums two blocks at opposite
ends of the array with a gap between them. Sliding `i` to `i + 1` grows the left block and
shrinks the right block simultaneously — workable, but it is a bespoke two-ended object, not a
standard window.

So push on the wish: **is there a single contiguous object hiding in this problem?**

## What data structure or technique provides that?

There is, and finding it is the whole problem. Stop describing the cards you take and describe
the cards you **leave**.

If you take `i` from the front and `k - i` from the back, then the untouched cards are exactly

```
cardPoints[i .. i + (n - k) - 1]
```

— indices `i` through `i + (n-k) - 1`. That is **one contiguous block, of fixed length `n - k`,
starting at `i`.**

Picture it with `n = 7`, `k = 3`, so the leftover block has length 4:

```
i = 0:  [ leave leave leave leave |  take  take  take ]
i = 1:  [ take | leave leave leave leave |  take  take ]
i = 2:  [ take  take | leave leave leave leave |  take ]
i = 3:  [ take  take  take | leave leave leave leave ]
```

The four-card block just slides right, one position per increment of `i`. And that is the entire
inversion:

- The taken cards are two blocks that move in opposite directions — awkward.
- The left-behind cards are **one fixed-size window** that slides in one direction — standard.

The correspondence is a **bijection**. Every `i` in `0..k` gives a distinct window of length
`n - k`, and every window of length `n - k` in an array of length `n` starts at some index in
`0..n-(n-k) = 0..k`. Count check: there are `n - (n-k) + 1 = k + 1` such windows, and there are
`k + 1` splits. They are the same set of choices, described from opposite sides.

Now convert the objective. The cards are partitioned into "taken" and "left", so

```
score(i) = total - sum(window starting at i)
```

where `total = sum(cardPoints)` is a constant that does not depend on `i`. Maximising the left
side is therefore *exactly* minimising the window sum:

> **Maximise what you take  ⟺  minimise what you leave.**

And "minimum sum over all fixed-size contiguous windows" is the most standard sliding-window
problem there is: hold a running `window_sum`, and to move one step right, add the element
entering on the right and subtract the element leaving on the left. **O(1) per step.**

## What complexity does that remove?

- `2^k` orderings collapse to `k + 1` outcomes: the entire combinatorial explosion, gone,
  because the objective only depends on a summary of the decision sequence.
- Each outcome's sum drops from `O(k)` to `O(1)` via the slide: `O(k²) → O(k)` for the sweep.
- No prefix-sum array is needed, because the running window sum carries all the state we need:
  `O(n)` space → **O(1)** space.

Total: **O(2^k) time and O(k) stack → O(n) time and O(1) space.** Concretely, `10^5` additions
for the total plus about `10^5` more for the sweep, versus a number with 30,000 digits.

*The road not taken:* the other way to make each candidate `O(1)` is a prefix-sum array —
precompute `prefix[t] = sum(cardPoints[:t])`, then
`score(i) = prefix[i] + (prefix[n] - prefix[n-(k-i)])` for each `i`. That is also `O(n)` time,
but `O(n)` space, and it is easier to get an index wrong in. It is a perfectly good answer and
worth mentioning; the window version is tidier and needs no array.

---

# 7. Optimal Approach

## Core Idea

Let `m = n - k` be the number of cards you must leave on the table.

1. Compute `total = sum(cardPoints)`.
2. If `m == 0`, you take everything: return `total`.
3. Otherwise slide a window of exactly `m` cards from the far left to the far right, tracking
   its running sum, and record the smallest sum seen.
4. Return `total - min_window`.

## Why This Works

The set of achievable scores is exactly `{ total - sum(W) : W is a contiguous block of length m }`.
That equality holds in both directions — every legal play leaves such a block, and every such
block is left by some legal play — so taking the maximum over achievable scores is the same as
taking `total` minus the minimum over block sums. Since `total` is a constant, the two
optimisations are the same optimisation.

The window sweep is correct because it visits every start index from `0` to `n - m = k`, which
is every window of that size, and each visit's `window_sum` is maintained exactly by the
add-one/subtract-one update.

Nothing in this argument uses the sign of the values. It works unchanged for zeros and
negatives — the positivity constraint is a red herring for this algorithm (though it *would*
matter if the problem said "at most `k`").

## Invariant

**After the loop body runs for index `right`, `window_sum` equals
`sum(cardPoints[right - m + 1 .. right])`, and `min_window` equals the smallest sum among all
length-`m` windows whose last index is `<= right`.**

The invariant is established before the loop by summing `cardPoints[0..m-1]` directly and
setting `min_window` to it (that is the window ending at index `m - 1`). It is maintained by the
update `window_sum += cardPoints[right] - cardPoints[right - m]`: the element entering at
`right` is added and the element that has just fallen off the left end, at index `right - m`, is
subtracted. When the loop finishes with `right = n - 1`, `min_window` is the minimum over every
length-`m` window in the array.

The `m == 0` branch exists precisely because that invariant is vacuous when there are no windows
— there is no "first window" to initialise from, and a minimum over an empty set is undefined.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(cardPoints)` and `total = sum(cardPoints)`.
2. Let `window_size = n - k` — the number of cards left on the table.
3. If `window_size == 0`, return `total`. (You are forced to take every card; there is no window
   to minimise over.)
4. Set `window_sum = sum(cardPoints[0 : window_size])`, the leftmost window.
5. Set `min_window = window_sum`.
6. For `right` from `window_size` to `n - 1`:
7. &nbsp;&nbsp;`window_sum += cardPoints[right]` — the card entering on the right.
8. &nbsp;&nbsp;`window_sum -= cardPoints[right - window_size]` — the card leaving on the left.
9. &nbsp;&nbsp;If `window_sum < min_window`, update `min_window`.
10. Return `total - min_window`.

Step 8 is where the off-by-one lives. After adding `cardPoints[right]` the window spans
`right - window_size + 1 .. right`, so the index that just dropped out is `right - window_size`
— one *before* the new left edge, not the new left edge itself.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def maxScore(self, cardPoints: List[int], k: int) -> int:
        n = len(cardPoints)
        total = sum(cardPoints)

        window_size = n - k
        if window_size == 0:      # we are forced to take every card
            return total

        # Sum of the first window, then slide it one position at a time.
        window_sum = sum(cardPoints[:window_size])
        min_window = window_sum

        for right in range(window_size, n):
            window_sum += cardPoints[right] - cardPoints[right - window_size]
            if window_sum < min_window:
                min_window = window_sum

        return total - min_window
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** Three linear pieces, none nested:

- `sum(cardPoints)` touches all `n` elements once.
- `sum(cardPoints[:window_size])` touches `m = n - k` elements once (and copies that slice, see
  the space note).
- The loop runs from `window_size` to `n - 1`, i.e. exactly `n - m = k` iterations, each doing
  one addition, one subtraction and one comparison.

Total elementary operations: about `n + m + 3k = n + (n - k) + 3k = 2n + 2k <= 4n`. So it is
linear with a small constant, and — importantly — every element is touched a bounded number of
times, so there is no amortisation argument to make: the bound is direct.

## Space Complexity

**O(1) auxiliary**, with one Python-specific caveat: `cardPoints[:window_size]` materialises a
slice of `m` elements before summing it, so the code as written peaks at `O(n)` transient
memory. If that matters, replace it with `sum(cardPoints[i] for i in range(window_size))` or an
explicit loop; the algorithm itself needs only the four scalars `total`, `window_size`,
`window_sum` and `min_window`.

No recursion, so no stack cost — which is exactly what the brute force could not say.

---

# 11. Why Is This Optimal?

This is the standard interview-optimal solution, and it is linear — but it is worth being
precise, because **`O(n)` is not actually the lower bound for this problem.**

Only the first `k` and the last `k` cards can ever be taken: with `k` moves you can reach at
most `k` deep from either end. Every card strictly between index `k - 1` and index `n - k` is
untouchable, and its value cannot affect the answer. So an algorithm only needs to read
`min(2k, n)` values.

The lower bound matches that: if an algorithm never reads some card among the first `k` or last
`k`, an adversary can raise that card's value enough to change the optimal score without the
algorithm noticing. So **Ω(min(2k, n))** reads are necessary, and any correct algorithm must do
at least that much.

Our solution reads all `n` cards, because `total = sum(cardPoints)` needs them. When
`k = Θ(n)` that is optimal. When `k` is small — say `k = 5` with `n = 10^5` — it does `10^5`
work where `10` would do. The variant in section 21 sweeps only the `2k` reachable cards and
runs in **O(k)** time, which *is* asymptotically optimal.

Both are far inside the limits here, so the choice is about clarity rather than speed. The
complement-window version is the one to reach for because the inversion it is built on
(`maximise taken = minimise left behind`) is a reusable idea, and because the fixed-size sliding
window is a pattern the interviewer will recognise instantly. But claiming it is *the* optimal
algorithm would be overclaiming, and saying so unprompted is a good signal.

Space is optimal: `O(1)` is the floor and we are at it.

---

# 12. Correctness Reasoning

**Step 1 — every play leaves a contiguous block of length `m = n - k`.**
By induction on the moves. Initially the untaken cards are `cardPoints[0..n-1]`, contiguous.
Each move removes the current leftmost or rightmost element of the untaken block, which leaves a
contiguous block one shorter. After `k` moves the untaken cards form a contiguous block of length
`n - k`. Its start index equals the number of moves that took from the left, so if that count is
`i`, the block is `cardPoints[i .. i + m - 1]`.

**Step 2 — every contiguous block of length `m` is left by some legal play.**
Given a start index `i` with `0 <= i <= n - m = k`, take the front card `i` times and then the
back card `k - i` times. Both counts are non-negative and sum to `k`, and the prefix
`0..i-1` and suffix `i+m..n-1` are disjoint because the block between them has length `m >= 0`.
So the play is legal and leaves exactly that block.

Steps 1 and 2 together give a bijection between legal plays' outcomes and length-`m` windows.

**Step 3 — the objective transforms exactly.**
For a play leaving window `W`, the taken cards are the complement of `W`, so
`score = total - sum(W)`. Since `total` is fixed,
`max over plays of score = total - min over windows of sum(W)`. No inequality is lost: it is an
identity, applied to a finite non-empty set (there are `k + 1 >= 1` windows whenever `m >= 1`).

**Step 4 — the sweep finds that minimum.**
The pre-loop initialisation gives the window starting at 0. Each iteration's update maintains
the invariant from section 7 (the entering index is `right`, the leaving index is
`right - m`, and those are the only two elements whose membership changed). The loop runs
`right` over `m .. n-1`, so the window's start index runs over `1 .. n-m`, which together with
the initial window covers every start index `0 .. k`. `min_window` is updated after every
window, so it ends as the global minimum.

**Step 5 — the `m == 0` case.**
Then `k == n`, every card must be taken, and the score is `total`. The code returns `total`
before any window logic executes. Without that branch, `sum(cardPoints[:0])` would be `0` and
`min_window` would be `0`, so `total - 0 = total` — which happens to be right, but only by
accident of `sum([]) == 0`; the loop would then also run over all `n` indices maintaining a
meaningless "window" of size zero whose sum stays `0`. Making the case explicit is what turns an
accident into an argument.

**Order-independence, stated plainly.** Nothing above ever mentions the order of the moves. That
is the point: the score is a sum over a set, and the set is determined by the two counts alone.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `k == n` (take everything) | `[9,7,7,9,7,7,9], k = 7` → `55` | `min_window` never assigned, or a `min()` over an empty sequence raising `ValueError`; loop over zero windows leaving `min_window = inf` and returning `-inf` | Explicit `window_size == 0` branch returns `total` before any window code runs |
| `n == 1, k == 1` | `[5], k = 1` → `5` | Off-by-one in `range(window_size, n)` when the window is empty | Same branch: `window_size = 0`, return `total = 5` |
| `k == 1` | `[1,2], k = 1` → `2` | Assuming you always take the front, or the back | Window size `n - 1 = 1`; the sweep finds the smaller single card to leave, i.e. keeps the larger |
| `k == n - 1` | `[1,2,3,4,5,6,1], k = 6` → `21` | A sweep that never enters the loop because it starts at the wrong index | `window_size = 1`, initial window is `[1]`, loop runs `n - 1` times over every single card, min is `1` |
| Optimum is entirely at one end | `[5,4,1,1,1], k = 2` → `9` | A "balanced" heuristic that insists on taking from both sides | `i = 2` corresponds to the window starting at index 2, which the sweep visits like any other |
| Optimum is a genuine mix | `[100,40,17,9,73,75], k = 3` → `248` (1 front, 2 back) | Only ever comparing "all front" against "all back" | Every start index `0..k` is visited, so all `k + 1` splits are compared |
| Greedy trap | `[1,100,100,1,2,2], k = 3` → `201` | "Always take the bigger end" scores `5` here — it takes `2`, `2`, then `1` and never reaches the hundreds | The algorithm never makes local choices; it evaluates all `k + 1` complete outcomes |
| All values equal | `[2,2,2], k = 2` → `4` | Tie-breaking logic that loops forever or mis-tracks the minimum | Every window sum is equal; the first one is kept and the answer is the same either way |
| Maximum size | `n = 10^5`, `k = 10^5` | `O(k²)` split enumeration is `10^10`; the `2^k` recursion raises `RecursionError` past depth 1000 | Two linear passes, no recursion |

---

# 14. Dry Run the Optimal Solution

`cardPoints = [8, 4, 2, 6, 9, 1, 5, 3, 7, 2]`, `k = 6`.

`n = 10`, `total = 47`, `window_size = m = n - k = 4`. We must leave 4 cards behind, so we look
for the cheapest run of 4 consecutive cards.

| right | entering `cardPoints[right]` | leaving `cardPoints[right-4]` | window indices | window_sum | min_window |
| ----: | ---------------------------: | ----------------------------: | -------------- | ---------: | ---------: |
| — (init) | — | — | 0–3 `[8,4,2,6]` | 20 | 20 |
| 4 | 9 | 8 (index 0) | 1–4 `[4,2,6,9]` | 21 | 20 |
| 5 | 1 | 4 (index 1) | 2–5 `[2,6,9,1]` | 18 | **18** |
| 6 | 5 | 2 (index 2) | 3–6 `[6,9,1,5]` | 21 | 18 |
| 7 | 3 | 6 (index 3) | 4–7 `[9,1,5,3]` | 18 | 18 |
| 8 | 7 | 9 (index 4) | 5–8 `[1,5,3,7]` | 16 | **16** |
| 9 | 2 | 1 (index 5) | 6–9 `[5,3,7,2]` | 17 | 16 |

Answer: `total - min_window = 47 - 16 = 31`.

Read it back in the original language to check it means something: the cheapest window is
indices 5–8, so `i = 5` — take the first 5 cards `[8,4,2,6,9] = 29` from the front and
`k - i = 1` card `[2]` from the back, for `29 + 2 = 31`, using exactly `5 + 1 = 6 = k` moves.

Notice the "leaving" column is always `cardPoints[right - 4]`, i.e. the index *before* the new
left edge. At `right = 4` the new window is 1–4 and the card that dropped out was index 0, not
index 1. That is the off-by-one this problem is built to punish.

---

# 15. How I Would Explain This While Coding

> "There's no opponent, so I keep everything I take, and that means the order of my picks can't
> matter — only how many came from the front. That turns `2^k` decision sequences into `k + 1`
> outcomes.
>
> Now the trick. Instead of describing the cards I take, which are a prefix and a suffix — two
> blocks at opposite ends, annoying to slide — I'll describe the cards I leave. If I take `i`
> from the front and `k - i` from the back, what's left is exactly the cards from index `i`
> through `i + (n - k) - 1`: one contiguous block, always the same length `n - k`, and as `i`
> increases it just slides right. So the set of things I can leave behind is precisely the set of
> fixed-size windows.
>
> And since the cards split into 'taken' and 'left', my score is `total − sum(left)`. `total` is
> a constant, so maximising my score is the same as minimising the window sum. That's a plain
> fixed-size sliding window: initialise on the first `n − k` cards, then for each step add the
> entering card and subtract the one falling off the left, tracking the minimum.
>
> The one case I have to handle separately is `k == n`, where the window has size zero — there's
> nothing to minimise over, and the answer is just the total.
>
> Two linear passes and four scalars: O(n) time, O(1) space."

---

# 16. How I Should Code It in an Interview

1. `n = len(cardPoints)` and `total = sum(cardPoints)` first, before anything else. Compute the
   total up front so you never have to think about it again.
2. `window_size = n - k`, and give it that name rather than `m` — you will read this line back
   three times while debugging the indices.
3. **`if window_size == 0: return total`**, immediately after. Do not leave it to the end and do
   not rely on `sum([])` being `0`.
4. `window_sum = sum(cardPoints[:window_size])` and `min_window = window_sum`. Seed the minimum
   with a real window, not with `float('inf')` — one less thing to get wrong, and it documents
   that at least one window exists.
5. `for right in range(window_size, n):` — the loop starts where the first window *ends plus
   one*, not at 0.
6. `window_sum += cardPoints[right] - cardPoints[right - window_size]`, then compare and update.
7. `return total - min_window`.

Order-of-operations traps that actually bite in this problem:

> **Subtract the element at `right - window_size`, not `right - window_size + 1`.** After adding
> `cardPoints[right]` the window momentarily holds `window_size + 1` cards spanning
> `right - window_size .. right`; the one to evict is the oldest, at `right - window_size`. Get
> this wrong and you will pass `k = n` and `k = n - 1` and fail everything in between.

> **Handle `window_size == 0` before the loop, not after.** If you seed `min_window` with
> `float('inf')` and the loop never runs, you return `total - inf`. Even if you seed it with a
> real window, the branch is what makes your reasoning explicit rather than accidental.

> **Return `total - min_window`, not `min_window`.** Obvious written down; genuinely easy to do
> when you have spent the last two minutes thinking about minimising. Say "I'm minimising what
> I leave, so I subtract" out loud as you type the return.

> **Do not sort, and do not take the `k` largest values.** You cannot reach the middle. This is
> worth one sentence of narration because it is the first thing an interviewer will probe.

If asked to avoid the `O(n)` transient slice, replace step 4 with an explicit accumulation loop;
if asked to avoid reading the untouchable middle entirely, switch to the `O(k)` version in
section 21.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
cardPoints = [1,2,3,4,5,6,1], k = 3
Expected: 12
The official example, where the answer takes all three from the back. Catches a sweep that
only ever considers the leftmost window, and catches returning min_window instead of
total - min_window (which would give 10).
```

```text
cardPoints = [9,7,7,9,7,7,9], k = 7
Expected: 55
k == n. Catches a min() over an empty sequence, a min_window left at infinity, and any loop
whose range is negative when window_size is 0.
```

```text
cardPoints = [1,100,100,1,2,2], k = 3
Expected: 201
The greedy killer. "Always take the bigger end" takes 2, then 2, then 1 for a score of 5,
under either tie-break rule. Only a full evaluation of all k+1 splits finds 1+100+100.
```

```text
cardPoints = [100,40,17,9,73,75], k = 3
Expected: 248
The optimum is a mix — 1 card from the front and 2 from the back — while both "all front"
(157) and "all back" (157) are worse. Catches an implementation that only compares the two
extreme splits.
```

```text
cardPoints = [5], k = 1
Expected: 5
Minimum input, also k == n. Catches index errors in cardPoints[:window_size] and in
range(window_size, n) when n is 1.
```

```text
cardPoints = [1,2,3,4,5,6,1], k = 6
Expected: 21
k == n - 1, so the window has size 1 and the sweep must visit every single card to find the
cheapest one to leave (the trailing 1). Catches the off-by-one in the evicted index, which
survives the k == n and k == 1 tests.
```

---

# 18. Common Interview Mistakes

- **Greedily taking the larger end each move.** It is the first idea everyone has and it is
  wrong: on `[1,100,100,1,2,2]` with `k = 3` it scores 5 against an optimum of 201, because a
  small card can guard a large one. Have this counterexample ready; producing it on demand is
  worth more than the solution itself.
- **Reaching for interval DP** because "take from either end" pattern-matches to *Predict the
  Winner* / *Stone Game*. Those have an adversary; this does not. The `O(n²)` DP is correct here
  but is `10^10` operations at `n = 10^5`.
- **Adding memoisation to the recursion and stopping there.** It does collapse `2^k` paths to
  `O(k²)` states — a real improvement, and still `10^10` at the top of the constraints. Knowing
  when a cache is *not* the answer is the point of this problem.
- **Forgetting `k == n`.** The window has size zero and there is nothing to minimise. This is the
  single most common runtime failure on this problem.
- **The evicted-index off-by-one.** `cardPoints[right - window_size + 1]` instead of
  `cardPoints[right - window_size]`. It survives the two easiest tests, so run `k = n - 1`.
- **Sorting the array, or taking the `k` largest values.** You cannot reach the middle; the
  positions are the constraint.
- **Building a prefix-sum array when you do not need one.** Not wrong — it is a legitimate `O(n)`
  solution — but it costs `O(n)` space and doubles the number of index expressions you have to
  get right. If you do use it, `score(i) = prefix[i] + prefix[n] - prefix[n-(k-i)]` is the line
  to be careful with.
- **Claiming the answer needs the values to be positive.** It does not. The complement identity
  `score = total - sum(window)` is arithmetic, not an inequality argument. Being able to say that
  cleanly is a good answer to the "what if points could be negative?" follow-up.
- **Returning the minimum window sum** instead of `total` minus it — the mirror-image slip after
  spending the whole derivation thinking about minimisation.

---

# 19. Pattern Recognition

## Main Pattern

**Fixed-size sliding window applied to the complement of the selection** — "maximise what you
take" rewritten as "minimise what you leave".

## What clues should make me think of it?

- **You choose from the ends, and what remains is contiguous.** Any time a selection rule leaves
  behind an unbroken run, the complement is the object to sweep. The same move turns "remove `k`
  from the ends" into "keep a window of `n - k`".
- **The objective is a sum, and the total is fixed.** `sum(taken) = total - sum(left)` only helps
  when the whole array's sum is a constant of the problem. If the objective were a max, a
  product, or something order-sensitive, the inversion would not transfer.
- **The number of decisions is exponential but the objective depends on a summary.** Here the
  summary is "how many from the front". When the objective ignores ordering, `2^k` sequences
  collapse to a linear number of outcomes and you should count outcomes.
- **A fixed count `k` appears in the statement**, which gives a *fixed* window size `n - k`. Fixed
  size means the simple add-one/subtract-one sweep; a size that depends on the data would mean a
  variable-size window with a shrink loop instead.

## When should I NOT use this pattern?

- **When there is an opponent** who moves between your moves (*Predict the Winner*, *Stone
  Game*). Then you do not control the sequence, the outcome is not a function of counts alone,
  and you need an interval DP over `[left, right]`.
- **When the complement is not contiguous.** If you could take from anywhere in the row, the
  leftover is an arbitrary subset and there is no window to slide — that problem is "take the `k`
  largest", solved by a heap or quickselect.
- **When there are separate limits per side** ("at most 3 from the front"). The bijection with
  windows survives but only over a restricted range of `i`, so you sweep a sub-range rather than
  all `k + 1` windows.
- **When "at most `k`" is allowed and values can be negative.** Then the window size is no longer
  fixed and the inversion loses its footing; you are back to a maximum-subarray-style problem.
- **When the objective is not additive** — largest element taken, or a product — because
  `total - sum(window)` has no analogue.

## Related pattern

The nearest neighbours in this list are problem 43, *Maximum Average Subarray I*, and problem 29,
*Fruit Into Baskets*. The first is the same fixed-size window sweep with the complement step
removed — it is what this problem becomes after the inversion, which is exactly why the inversion
is worth doing. The second is the variable-size cousin, where the window grows and shrinks based
on a condition rather than a fixed count.

The complement trick itself generalises well beyond windows: "minimise the elements you delete"
↔ "maximise the subsequence you keep" is the standard reframing behind longest-increasing-
subsequence-based deletion problems, and "minimise the subarray you remove to make the rest
sorted" is the same move again.

---

# 20. Interview Follow-Ups

**"What if you may take *at most* `k` cards?"**
With all values `>= 1`, nothing changes — taking fewer is never better, so the answer is
identical. If zeros or negatives were allowed you would take the best over all counts
`0 <= t <= k`, which means minimising `total - score` over windows of *every* size `>= n - k`.
That is a different sweep, and the cleanest formulation is over prefix sums rather than a single
fixed window.

**"Now a second player alternates with you, and both play optimally."**
That is problem 46, *Predict the Winner*. The counts no longer determine the outcome, so you need
`dp[left][right]` = the best margin the player to move can achieve on `cardPoints[left..right]`,
filled by interval length. `O(n²)` time and space. Worth naming the difference explicitly: the
adversary is what destroys order-independence.

**"Many queries with different `k` on the same array."**
Precompute prefix sums once in `O(n)`. Each query then costs `O(k)` by enumerating splits, or you
can precompute, for every window size, the minimum window sum — that is `O(n²)` preprocessing, so
usually prefix sums plus a per-query sweep is the right trade.

**"The row is circular."**
Then "prefix plus suffix" is just "any contiguous run of `k` cards" on the circle, and the answer
is the maximum sum over circular windows of size `k` — a single sweep over a doubled array, or
`total` minus the minimum window of size `n - k` again, which is the same identity applied to a
circle.

**"Can you do it without reading the middle of the array?"**
Yes — see section 21. Sweep only the first `k` and last `k` cards, in `O(k)` time. This is the
follow-up that rewards having noticed the `Ω(min(2k, n))` lower bound.

**"What if points can be negative?"**
The algorithm is unchanged and still correct, because `score = total - sum(window)` is an
identity that does not care about signs. Only the "at most `k`" variant would need rethinking.

---

# 21. Alternative Optimal Approach

**Roll the selection directly: start with the last `k` cards, then trade one back card for one
front card at a time.**

This works the front/back split without the complement inversion, and it never touches the
untouchable middle — so it runs in `O(k)` rather than `O(n)`.

```python
class SolutionRolling:
    def maxScore(self, cardPoints: List[int], k: int) -> int:
        n = len(cardPoints)

        # Start from "take the last k cards".
        current = sum(cardPoints[n - k:])
        best = current

        # Then hand back one card from the right and take one more from the left.
        for taken_from_front in range(1, k + 1):
            current += cardPoints[taken_from_front - 1]
            current -= cardPoints[n - k + taken_from_front - 1]
            if current > best:
                best = current

        return best
```

After `t` iterations, `current` is the score for "take `t` from the front and `k - t` from the
back". Moving from `t - 1` to `t` adds `cardPoints[t-1]` (the next front card) and removes
`cardPoints[n-k+t-1]` (the back card that is no longer taken). At `t = k` it holds the sum of
the first `k` cards, so all `k + 1` splits are covered.

- Time: **O(k)** — one `k`-element sum plus `k` constant-time updates. Asymptotically optimal by
  the `Ω(min(2k, n))` argument in section 11.
- Space: **O(1)** auxiliary (the slice `cardPoints[n-k:]` is an `O(k)` transient, removable with
  a loop).
- No `k == n` special case is needed: the initial sum is the whole array and every update is
  in range.

Why the complement version is still the one to present first: the inversion it teaches
("maximise taken ⟺ minimise left behind") transfers to a whole family of problems, and a
fixed-size sliding window is a pattern an interviewer recognises in one glance. This rolling
version is the better answer to "can you avoid reading the middle?", and the two together make a
strong close — one shows the reusable idea, the other shows you know where its cost is.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Fixed-size sliding window over the complement of the selection
**Brute Force:** Recurse on "take front or take back" for each of the `k` moves
**Brute Time:** O(2^k) — and `RecursionError` past depth 1000 in Python
**Bottleneck:** `2^k` orderings produce only `k + 1` distinct outcomes; `C(k,i)` different move
sequences take the identical set of cards. Memoising still leaves `O(k²)` states = `10^10`
**Key Insight:** Take `i` from the front and `k − i` from the back ⟹ what you **leave** is
exactly one contiguous block of length `n − k` starting at `i`. Score `= total − sum(block)`, so
maximising the score is minimising a fixed-size window sum
**Optimal Algorithm:** `total = sum(cards)`; if `n − k == 0` return `total`; sum the first
`n − k` cards, slide the window adding `cards[right]` and subtracting `cards[right − (n−k)]`,
track the minimum; return `total − min_window`
**Optimal Time:** O(n) — about `2n + 2k` elementary operations, no nesting
**Optimal Space:** O(1) (four scalars; the initial slice is an avoidable transient)
**Invariant:** After processing `right`, `window_sum = sum(cards[right−m+1 .. right])` with
`m = n − k`, and `min_window` is the smallest sum among windows ending at or before `right`
**Main Edge Case:** `k == n` → window size 0, nothing to minimise over, answer is `total`
**Main Coding Trap:** The evicted index is `right − window_size` (not `+ 1`), and the return is
`total − min_window` (not `min_window`)

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories and no Python,
Java, C++ or notebook files. Searching by problem title, by the LeetCode slug
`maximum-points-you-can-obtain-from-cards`, and by the normalised filename
`151_maximum_points_you_can_obtain_from_cards` found nothing to audit.

If an implementation turns up here later, four checks decide whether it is right: (a) is
`k == n` handled explicitly rather than relying on `sum([]) == 0`; (b) is the evicted index
`right - window_size` rather than one past it — test with `k = n - 1`, which is where that bug
shows; (c) does it return `total - min_window` rather than the window sum; and (d) is it a linear
sweep rather than a greedy "take the bigger end" heuristic, which fails on
`[1,100,100,1,2,2], k = 3` with 5 instead of 201.
