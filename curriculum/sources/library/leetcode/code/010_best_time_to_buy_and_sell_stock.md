# Best Time to Buy and Sell Stock

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/best-time-to-buy-and-sell-stock
**Topics:** Array, Dynamic Programming
**Main Pattern:** Single-pass running prefix minimum (O(1)-state DP)
**CSV Position:** 10
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

`prices[i]` is the stock price on day `i`. Pick one day to buy and a **strictly later** day to
sell. Return the largest profit available from that single transaction, or `0` if no transaction
turns a profit.

The wording that changes the algorithm:

- **"a different day in the future"** — the sell index must be strictly greater than the buy
  index. This ordering constraint *is* the problem. Drop it and the answer is just
  `max(prices) - min(prices)`.
- **One transaction only.** Not "as many as you like" (that is problem 122), not "at most two"
  (problem 123). Getting this wrong produces a plausible-looking answer that is too big.
- **"If you cannot achieve any profit, return 0."** The answer is floored at zero — you are never
  forced into a losing trade, so an all-decreasing array answers `0`, not a negative number.
- Constraints: `1 <= prices.length <= 10^5`, `0 <= prices[i] <= 10^4`. Prices can be `0`, are
  never negative, and `n = 1` is legal (answer `0` — there is no second day to sell on).

What makes it more than trivial is exactly the ordering. The naive instinct — subtract the
smallest price from the largest — is wrong whenever the cheapest day comes *after* the dearest
one. On `[3, 10, 1, 2]` that instinct gives `10 - 1 = 9`, a trade you cannot make; the real
answer is `10 - 3 = 7`.

---

# 2. What Should I Say First in an Interview?

1. Restate it and put the weight on "buy before sell".
2. Kill the max-minus-min idea out loud, with a counterexample, before the interviewer wonders
   whether you have spotted it.
3. Confirm one transaction, and that doing nothing is allowed.
4. Name the brute force and its cost.

Something you could actually say:

> "One buy, one sell, and the sell has to be strictly after the buy. My first thought is
> 'largest minus smallest', but that's wrong as soon as the smallest price comes later — on
> `[3,10,1,2]` that gives 9, and I can't sell at 10 and buy at 1 afterwards. The real answer is
> 7. And if every day is worse than the one before, I just don't trade and return 0. The
> straightforward version is to try every ordered pair of days, which is O(n²); with n up to
> 10⁵ that's about 5 × 10⁹ pairs, so I'll need to do better, but let me write it first and see
> what it's wasting."

---

# 3. Clarifying Questions

- **At most one transaction, or exactly one?** In other words, can I decline to trade? The "return
  0" clause answers it, but the distinction is worth naming since the sibling problems flip it —
  if you were *forced* to trade, the answer could be negative and the whole floor-at-zero
  structure would go.
- **Do you want the profit only, or also the buy and sell days?** Reporting the days means
  carrying two indices alongside the running values.
- **Is this a one-shot array, or a live feed where I should be able to answer at any moment?**
  It changes nothing about the algorithm, but it is worth saying that this one is naturally
  online.
- **Are prices always integers?** Here yes; floats would raise no algorithmic issue but would
  invite an exact-comparison discussion.

**Which constraints actually decide the algorithm:** `n <= 10^5` makes `O(n²)` about
`5 × 10^9` pair evaluations, which is hours in Python — so the brute force is genuinely
unusable, not merely inelegant. That points at `O(n)` or `O(n log n)`, and since there is
nothing to sort or search here, `O(n)` in one pass. The value bound `0 <= prices[i] <= 10^4`
does two useful things: it caps the answer at `10^4` so there is no overflow story to tell even
in a fixed-width language, and it guarantees prices are non-negative, which makes initialising
the running minimum from `prices[0]` obviously safe.

---

# 4. What Should I Notice?

### "A single day to buy and a different day in the future to sell"

The answer is a maximum over **ordered** pairs `(i, j)` with `i < j`, not over unordered ones.
That one word — "future" — is the difference between a one-line answer and a real problem, and
it is the first thing to test: `[3, 10, 1, 2]` must return 7, not 9. Any solution that touches
`max(prices)` and `min(prices)` without reference to their positions is wrong, and any solution
that sorts is wrong for the same reason, because sorting destroys the ordering the problem is
about.

### "Maximize profit" over ordered pairs → fix one endpoint

You cannot search a 2D space of pairs in linear time, but you do not have to. **Fix the sell
day.** Once `j` is fixed, the best buy day is determined with no search at all: it is the
cheapest day strictly before `j`. So

```
answer = max over j of ( prices[j] - min of prices[0..j-1] )
```

That rewrite is the whole insight. It converts "search over pairs" into "scan one endpoint while
maintaining an aggregate over everything behind it", and that conversion is the reusable move —
it works for any problem where fixing one endpoint pins the other optimally.

### The aggregate happens to be a minimum, and minima extend in O(1)

`min(prices[0..j]) = min( min(prices[0..j-1]), prices[j] )`. One comparison extends the prefix
minimum by one element. That is what allows a single scalar to replace the entire inner loop and
keeps the space at `O(1)`. Contrast an aggregate like "the median of the prefix", which cannot be
extended in constant time and would force a heap or a balanced structure.

### "Return 0 if you cannot achieve any profit"

The floor at zero is not a special case to handle at the end — it is an *initial value*. Start
the best-profit variable at `0` and it can only rise, so "do nothing" is already encoded as the
default answer and a monotonically falling array needs no branch of its own.

### n up to 10⁵, and the output is a single number

No structure to return, no indices requested, one scalar answer. That combination almost always
means a single linear scan carrying a small amount of running state rather than a table.

---

# 5. Brute-Force Approach

## Intuition

The answer is one ordered pair of days. Enumerate every one of them and keep the best profit
seen. Starting the inner loop at `buy + 1` is what encodes "sell strictly later" — it is the
line that makes the brute force correct rather than the max-minus-min answer in disguise.

## Algorithm

1. Set `best_profit = 0` so "do nothing" is the baseline.
2. For every `buy` index, and every `sell` index greater than it, compute
   `prices[sell] - prices[buy]` and keep it if it beats `best_profit`.
3. Return `best_profit`.

## Python Code

```python
from typing import List


class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        n = len(prices)
        best_profit = 0

        for buy in range(n):
            for sell in range(buy + 1, n):  # sell strictly after buy
                profit = prices[sell] - prices[buy]
                if profit > best_profit:
                    best_profit = profit

        return best_profit
```

## Time Complexity

The outer loop fixes `buy` and runs `n` times; for a given `buy` the inner loop runs
`n - 1 - buy` times. Summing gives `(n-1) + (n-2) + … + 1 + 0 = n(n-1)/2` pairs, each costing one
subtraction and one comparison. So the work grows like `n²/2`: **O(n²)**.

At `n = 10^5` that is about `5 × 10^9` iterations of a Python loop — hours, not seconds. Even at
`n = 10^4` it is `5 × 10^7`, already visibly slow.

## Space Complexity

**O(1)** auxiliary — two loop indices and one accumulator, nothing that grows with `n`.

## Why This Approach Is Too Slow / Not Ideal

Flip the loops in your head so `sell` is the outer variable. Then the inner loop is doing one
thing: **scanning `prices[0..sell-1]` to find the cheapest earlier day.** It performs that scan
once per sell day, from scratch, at `O(n)` each.

And the scans are almost entirely the same work. The prefix for day `j+1` is the prefix for day
`j` with a single element appended, so the minimum for `j+1` is one comparison away from the
minimum for `j` — yet the brute force throws the previous answer away and re-derives it from the
beginning. Day 50 000's scan re-reads the same 49 999 prices day 49 999's scan just read.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Written as `for buy: for sell:` the waste is hidden; written as `for sell: for buy:` it is
obvious. The inner loop is **a prefix-minimum query**: "what is the smallest price strictly
before day `j`?" That query is answered `n` times, each answer costs `O(n)`, and consecutive
answers are computed over nested ranges that differ by exactly one element.

Concretely, at `j = 4` the algorithm examines `prices[0..3]`; at `j = 5` it examines
`prices[0..4]` — four of the five reads are literally repeats, and the result of the previous
query would have determined the new one in a single comparison.

## What information do I wish I had?

> "When I am standing on day `j` thinking about selling, I wish I knew in O(1) the cheapest
> price on any day strictly before `j`."

Note "strictly before". That phrasing is what enforces buy-before-sell, and it is what lets a
single left-to-right pass consider every legal pair: each pair `(i, j)` is evaluated exactly once,
at the moment the scan reaches `j` and looks backwards. Nothing ever needs to look forward.

## What data structure or technique provides that?

No data structure at all — **one scalar variable holding the running minimum.**

This is the part worth pausing on, because the instinct after Two Sum is to reach for a hash map.
The reason nothing more is needed is that the query is an **aggregate**, not a **membership
test**. "Is the value `x` present behind me?" requires remembering every value behind you, hence
`O(n)` space. "What is the smallest value behind me?" requires remembering exactly one number,
because minimum is associative and incrementally updatable: `new_min = min(old_min, today)`.

A heap would also answer the query, at `O(log n)` per step and `O(n)` space, and it would be
strictly worse for information a single comparison already gives. Recognising that the aggregate
collapses to a scalar is the difference between an `O(n)`/`O(1)` answer and an `O(n log n)`/`O(n)`
one.

There is a second, equivalent way to see the same algorithm, and it is worth having because it
generalises: treat it as a **dynamic program with two states**. `best_profit` is "the most I
could have made if I had to be done by today", and `lowest_so_far` is "the best price I could
have bought at by today". Each day updates both in `O(1)` from the previous day's values, so the
DP table collapses from `O(n)` cells to two scalars. That framing is what extends to *at most k
transactions*, where the state becomes `2k` scalars instead of two.

## What complexity does that remove?

The inner loop, entirely. Each of the `n` days now performs one subtraction and two comparisons
instead of an `O(n)` scan: **O(n²) → O(n)**.

And unlike the usual optimisation, **nothing is traded away**. Two Sum bought its linear time
with `O(n)` of hash-map space; here space stays `O(1)`, because the thing being remembered
compresses to a single number. That is a direct consequence of the query being an aggregate
rather than a lookup, and it is why this problem's optimum is tight in both dimensions at once.

---

# 7. Optimal Approach

## Core Idea

Walk the array once from left to right, carrying two numbers: the cheapest price seen so far, and
the best profit achievable so far. On each new day, first ask "what if I sold today?" — that is
today's price minus the cheapest earlier price — and keep it if it beats the record. Then fold
today's price into the running minimum so that tomorrow can use it as a buy candidate.

## Why This Works

Every optimal transaction has some sell day `j*`. When the scan reaches `j*`, `lowest_so_far` is
the minimum over all days strictly before `j*`, which is by definition the best possible buy for
that sell day. So the profit computed at `j*` is at least as good as the optimum — and since
every profit the algorithm computes corresponds to a real, legal pair, it cannot exceed the
optimum either. The two bounds meet.

## Invariant

**Immediately before the loop body runs for index `j` (with `j >= 1`):**

- `lowest_so_far == min(prices[0 .. j-1])` — the cheapest price on any day strictly earlier
  than `j`;
- `best_profit == max(0, the best profit obtainable from any legal pair (i, s) with s < j)` —
  the answer to the whole problem restricted to the first `j` days.

Three consequences:

- Because `lowest_so_far` covers only days `< j`, the profit computed at `j` always uses a buy
  day strictly earlier than the sell day. Buying and selling on the same day is impossible by
  construction, not by a guard.
- `best_profit` never decreases and starts at `0`, so the answer is automatically floored at
  zero and a monotonically falling array returns `0` with no special case.
- When the loop finishes, `j == n`, and the second clause reads: `best_profit` is the best profit
  over all legal pairs in the whole array. That is the answer, so no post-processing is needed.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `lowest_so_far = prices[0]`. This is safe because the constraints guarantee at least one
   price.
2. Set `best_profit = 0`, encoding "make no trade".
3. For `i` from `1` to `len(prices) - 1`:
   1. Let `price = prices[i]`.
   2. **Score today as a sell day:** `best_profit = max(best_profit, price - lowest_so_far)`.
   3. **Then** extend the running minimum: `lowest_so_far = min(lowest_so_far, price)`.
4. Return `best_profit`.

Starting at index 1 rather than 0 is deliberate: day 0 has no earlier day to buy on, so it can
only ever be a buy candidate, which step 1 already handled.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        lowest_so_far = prices[0]
        best_profit = 0

        for i in range(1, len(prices)):
            price = prices[i]
            # Score today as a SELL day first: lowest_so_far still refers to
            # days strictly before today.
            best_profit = max(best_profit, price - lowest_so_far)
            lowest_so_far = min(lowest_so_far, price)

        return best_profit
```

The index loop is not stylistic fussiness. Writing `for price in prices[1:]` reads more nicely
but allocates a copy of `n - 1` elements, which quietly turns an `O(1)`-space solution into an
`O(n)`-space one. If you prefer iterator syntax, `itertools.islice(prices, 1, None)` avoids the
copy.

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** The loop body executes exactly `n - 1` times. Each execution does one list index, one
subtraction, and two two-argument comparisons — all constant-time on machine-sized integers, with
no hidden allocation and no nested loop. Total work is therefore linear in `n`, with a very small
constant: roughly four operations per element, versus the brute force's `n/2` operations per
element.

Nothing here is amortized or expected — there is no hashing, no resizing, no rebalancing. The
bound is exact.

## Space Complexity

**O(1)** auxiliary. Two integer variables plus a loop index, regardless of `n`. The input array
is read but never copied or modified, and there is no recursion, so no stack growth either.

This is the strong version of the claim, and it depends on the index loop noted in section 9: a
`prices[1:]` slice would make it `O(n)`.

---

# 11. Why Is This Optimal?

**Both bounds are tight, which is unusual and worth saying out loud.**

*Time:* any correct algorithm must read every price. Suppose one returned an answer without
reading `prices[k]`. An adversary sets `prices[k]` to `10^4` if `k` is not the first day, creating
a profitable sale the algorithm cannot know about, or to `0` if `k` is early, creating a cheaper
buy. Either way the answer changes and the algorithm does not notice. So `Ω(n)` reads are
necessary, and this algorithm performs exactly `n`.

*Space:* `O(1)` auxiliary is the floor for any algorithm that produces an answer at all.

So this is optimal in time up to constant factors and optimal in space outright. There is no
tradeoff left to make and no follow-up asking "can you do it in less space" — a good thing to
state, because it closes the conversation cleanly instead of leaving the interviewer to probe.

---

# 12. Correctness Reasoning

**Every profit the algorithm considers is legal.** The only value ever compared into
`best_profit` is `prices[i] - lowest_so_far` at some index `i >= 1`. By the invariant,
`lowest_so_far` equals `min(prices[0..i-1])`, so it is `prices[b]` for some `b < i`. The
considered value is therefore `prices[i] - prices[b]` with `b < i`: a real transaction with the
buy strictly before the sell. Hence `best_profit` never exceeds the true optimum.

**Every legal profit is considered — at least implicitly.** Let the optimum be
`prices[j*] - prices[i*]` with `i* < j*` and the value positive. When the loop reaches `i = j*`,
the invariant gives `lowest_so_far = min(prices[0..j*-1]) <= prices[i*]`. Therefore
`prices[j*] - lowest_so_far >= prices[j*] - prices[i*]`, so the `max` at that step pushes
`best_profit` to at least the optimum. Combined with the paragraph above, `best_profit` is
exactly the optimum.

**The invariant is maintained.** Before the first iteration (`j = 1`) it holds by initialisation:
`lowest_so_far = prices[0] = min(prices[0..0])` and `best_profit = 0`, correct since no legal pair
exists within a single day. Each iteration first uses `lowest_so_far` over days `< i` to update
`best_profit`, extending the second clause to include all pairs ending at `i`, and then folds
`prices[i]` in, extending the first clause to `min(prices[0..i])`. Both clauses hold again for
`i + 1`.

**The zero floor is correct.** `best_profit` starts at `0` and is only ever replaced by a larger
value, so it can never go negative. That is exactly the requested behaviour when no trade is
profitable: `[7,6,4,3,1]` computes negative candidates at every step, all of which lose the `max`.

**Single-element input.** With `n = 1`, `range(1, 1)` is empty, the loop body never runs, and the
function returns `0`. `prices[0]` is still safe to read because the constraints guarantee at
least one element.

**Termination.** A bounded `for` over `n - 1` indices with no back-jumps.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single day | `[5]` → 0 | `IndexError` on `prices[1]`, or a loop from 0 that pairs the day with itself | `prices[0]` is safe; `range(1, 1)` is empty; returns the initial 0 |
| Global minimum after the global maximum | `[3,10,1,2]` → 7 | `max(prices) - min(prices)` returns 9, an illegal trade | `lowest_so_far` only ever holds prices from strictly earlier days |
| Monotonically decreasing | `[7,6,4,3,1]` → 0 | Returning a negative profit such as −6 | `best_profit` starts at 0 and only increases |
| All prices identical | `[3,3,3,3]` → 0 | A `<=` in the pair loop, or scoring a same-day trade as a "win" | Every candidate is `3 - 3 = 0`, which never beats the initial 0 |
| Answer at the extreme ends | `[1,9,8,7,6,5]` → 8 | Only comparing against recent history, or resetting the minimum on a downtrend | The running minimum is set on day 0 and survives the entire fall |
| Answer using the final day | `[9,8,7,6,1,9]` → 8 | A loop that stops at `n - 2`, or updating the minimum before scoring in a variant that needs order | The loop's last iteration is index `n - 1` and scores it as a sell day |
| Price of zero | `[0,0,0]` → 0; `[0,10000]` → 10000 | Using `0` as an "unset" sentinel for the running minimum | `lowest_so_far` is initialised from real data, never from a sentinel |
| Maximum constraint size | `n = 10^5`, strictly increasing → `n - 1` | An `O(n²)` scan (≈5×10⁹ ops) | One pass, ~4 operations per element |

---

# 14. Dry Run the Optimal Solution

`prices = [7, 1, 5, 3, 6, 4]` (official example 1, answer 5).

Initialisation: `lowest_so_far = 7`, `best_profit = 0`.

| i | `prices[i]` | `lowest_so_far` on entry | candidate `price − lowest` | `best_profit` after | `lowest_so_far` after |
| - | ----------: | -----------------------: | -------------------------: | ------------------: | --------------------: |
| 1 | 1 | 7 | −6 | 0 | **1** |
| 2 | 5 | 1 | 4 | **4** | 1 |
| 3 | 3 | 1 | 2 | 4 | 1 |
| 4 | 6 | 1 | 5 | **5** | 1 |
| 5 | 4 | 1 | 3 | 5 | 1 |

Returns **5** — buy at 1 on day 1, sell at 6 on day 4. Note row 1: the candidate is negative and
correctly discarded, but the price still becomes the new minimum, which is what makes rows 2–5
possible.

Now the case that breaks the max-minus-min instinct, `prices = [3, 10, 1, 2]`:

| i | `prices[i]` | `lowest_so_far` on entry | candidate | `best_profit` after | `lowest_so_far` after |
| - | ----------: | -----------------------: | --------: | ------------------: | --------------------: |
| 1 | 10 | 3 | 7 | **7** | 3 |
| 2 | 1 | 3 | −2 | 7 | **1** |
| 3 | 2 | 1 | 1 | 7 | 1 |

Returns **7**, not `10 − 1 = 9`. The minimum of `1` arrives *after* the peak, so it can only ever
serve as a buy for days 3 onward — and by then there is nothing above 2 left to sell into.

---

# 15. How I Would Explain This While Coding

> "The brute force is every ordered pair, O(n²). If I flip the loops so the sell day is on the
> outside, the inner loop is just 'find the cheapest price before today' — and I'm recomputing
> that from scratch every single day, even though tomorrow's answer is one comparison away from
> today's.
>
> So I'll keep a running minimum. I start it at `prices[0]` and start the loop at index 1,
> because day 0 has nothing before it to buy from. At each day I do two things in this order:
> first I ask what I'd make selling today, which is today's price minus the cheapest day so far,
> and I keep it if it's a record; then I fold today's price into the minimum so tomorrow can buy
> at it. Doing it in that order means the minimum I use always refers to a strictly earlier day,
> so I can't accidentally buy and sell on the same day.
>
> `best_profit` starts at zero, which handles the 'no profitable trade' case for free — a falling
> array just never beats the initial value. One pass, two scalars: O(n) time, O(1) space. I'm
> using an index loop rather than `prices[1:]` on purpose, since slicing would copy the array and
> cost me the O(1) space."

---

# 16. How I Should Code It in an Interview

1. Initialise `lowest_so_far = prices[0]` and say why it is safe: `n >= 1` is guaranteed. (The
   alternative, `float("inf")` with the loop starting at 0, is equally correct — pick one and say
   which invariant it gives you.)
2. Initialise `best_profit = 0` and say that this *is* the "no profitable trade" case, not
   something to patch up later.
3. Loop `for i in range(1, len(prices))`, starting at 1 because day 0 can only be a buy.
4. **Score today as a sell day, then update the minimum**, in that order.
5. Return `best_profit` — no post-loop adjustment, no `max(0, ...)` wrapper.

Order-of-operations note, stated precisely because most write-ups get this wrong:

> Updating `lowest_so_far` *before* scoring the day would let today's price serve as both buy and
> sell. For **this** problem that is harmless: a same-day trade scores exactly `0`, and
> `best_profit` is already floored at `0`, so the answer is unchanged either way. Do not claim it
> is a bug when an interviewer asks — claim what is true, that it is a latent bug. In any variant
> where you are *forced* to trade (so the floor is `-inf` rather than `0`), the swapped order
> silently reports `0` instead of the correct loss. Score-then-update is the habit that survives
> the follow-ups, so write it that way and be able to explain the distinction.

Two more traps worth naming:

> **Do not write `for price in prices[1:]`.** It is prettier and it allocates an `n - 1` element
> copy, breaking the `O(1)` space claim you are about to make.

> **Do not sort, and do not call `min()` or `max()` on the whole array.** Both discard the day
> ordering that the problem is entirely about.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
prices = [7,1,5,3,6,4]  ->  5
The happy path. Catches an off-by-one in the loop start and a reversed subtraction
(prices[buy] - prices[sell]).
```

```text
prices = [3,10,1,2]  ->  7
The global minimum comes after the global maximum. Catches max(prices) - min(prices),
which answers 9, and any solution that sorts.
```

```text
prices = [7,6,4,3,1]  ->  0
Monotonically decreasing. Catches a best_profit initialised to -inf or to
prices[1] - prices[0], either of which returns -1 or -6.
```

```text
prices = [5]  ->  0
Single day. Catches an IndexError from reading prices[1], and a loop starting at 0
that would pair day 0 with itself.
```

```text
prices = [1,9,8,7,6,5]  ->  8
The buy is the very first day and the sell is the second. Catches any code that
resets the running minimum on a downtrend or only looks at a recent window.
```

```text
prices = [7,1,5,3,6,4]  ->  5, NOT 7
Same input as test 1, checked against the wrong answer specifically: summing every
positive day-to-day delta (4 + 3) gives 7 and solves problem 122, not this one.
```

---

# 18. Common Interview Mistakes

- **Returning `max(prices) - min(prices)`.** The single most common wrong answer. It ignores the
  ordering constraint and gives 9 on `[3,10,1,2]`.
- **Sorting the array first.** Same error wearing a different hat — sorting destroys exactly the
  information the problem is about.
- **Solving problem 122 by accident**, summing every positive consecutive delta. On
  `[7,1,5,3,6,4]` that gives `4 + 3 = 7` rather than 5. It looks right, passes the second example
  (`[7,6,4,3,1]` → 0), and fails the first — which is why you should run example 1 last as well
  as first.
- **Initialising `best_profit` to something other than 0**, e.g. `-inf` or `prices[1] - prices[0]`,
  and then returning a negative profit on a falling market.
- **Updating the running minimum before scoring the day.** Harmless here (see section 16) but a
  real bug in the forced-trade variant, and a sign you have not thought about why the order is
  what it is.
- **Slicing with `prices[1:]`** and then claiming `O(1)` space.
- **Building an `O(n)` DP array.** `dp[i] = max profit ending at day i` is a valid formulation,
  but the recurrence only ever reads `dp[i-1]`, so the array is pure overhead — collapse it to
  scalars and say that you did.
- **Reaching for a heap or a monotonic stack.** Both answer the prefix-minimum query, both are
  strictly heavier than one integer. If your first instinct is a data structure, ask whether the
  query is an aggregate before you build anything.
- **Forgetting `n = 1`.** `prices[0]` is safe, `prices[1]` is not.

---

# 19. Pattern Recognition

## Main Pattern

**Single-pass scan carrying a running prefix aggregate** — equivalently, a dynamic program whose
state collapses to `O(1)` scalars.

## What clues should make me think of it?

- The answer is a **max or min over ordered pairs** `(i, j)` with `i < j`, and fixing one endpoint
  determines the best other endpoint with no search.
- The needed prefix aggregate is **incrementally updatable in O(1)** — min, max, sum, count,
  running XOR, running product.
- The output is a **single scalar**, and no indices or subarrays are requested.
- A "do nothing" option exists, giving you a natural initial value that removes the empty case.

## When should I NOT use this pattern?

- **When the aggregate cannot be extended in O(1)** — a prefix *median* or *k-th smallest* needs a
  heap pair or an order-statistic tree, and the scan alone will not do.
- **When the pair constraint is windowed** rather than "any earlier day", e.g. "sell within `w`
  days of buying". Then old minima must expire and you need a monotonic deque (sliding-window
  minimum), not a scalar.
- **When more than one transaction is allowed.** The state stops being a single number: problem
  122 becomes a greedy sum of positive deltas, and 123/188 become a genuine `2k`-state DP.
- **When you must report the indices and ties matter** — still `O(n)`, but you now carry index
  bookkeeping and need a tie policy.

## Related pattern

**Kadane's algorithm / Maximum Subarray** is the same algorithm in disguise, and section 21 makes
the correspondence exact. **Container With Most Water** (problem 6 in this list) is the two-pointer
cousin: also a max over ordered pairs, but there both endpoints move because the objective depends
on the *distance* between them, which no prefix aggregate captures. The generalisation in the other
direction is the **buy/sell state machine** — 122, 123, 188, 309, 714 — where "cheapest so far"
becomes a vector of hold/free states.

---

# 20. Interview Follow-Ups

**"Return the buy and sell days as well."**
Track `lowest_index` alongside `lowest_so_far`, and when `best_profit` improves, record
`(lowest_index, i)`. Still `O(n)`/`O(1)`. Agree a tie rule first — earliest buy, or largest gap.

**"What if you may make as many transactions as you like?"**
Problem 122. The answer becomes the sum of every positive consecutive delta, because any rising
run can be decomposed into single-day trades with the same total. `O(n)`, `O(1)`, and notably a
*different* answer on the same input — 7 versus 5 on example 1.

**"At most two transactions? At most k?"**
Problems 123 and 188. Keep `2k` scalars — for each transaction number `t`, the best balance after
buying (`hold[t]`) and after selling (`free[t]`) — and update them left to right in `O(nk)` time
and `O(k)` space. When `k >= n/2` it degenerates to the unlimited case, which is the standard
guard that keeps 188 from timing out.

**"Add a cooldown day, or a transaction fee."**
Problems 309 and 714. Same shape, one more state (or a one-day-delayed read of `free`). The
transferable lesson is that all of these are the same DP with a wider state vector.

**"The prices arrive as a live feed — can you answer at any moment?"**
The algorithm is already online: it never looks forward, holds two scalars, updates in `O(1)` per
tick, and `best_profit` is a valid answer after every update. Very few array algorithms have that
property for free, and pointing it out is worth a sentence.

**"What if prices could be negative?"**
Nothing changes — the running minimum is indifferent to sign. Only being *forced* to trade would
matter: then drop the zero floor, initialise `best_profit = -inf`, and the score-before-update
ordering from section 16 becomes load-bearing.

---

# 21. Alternative Optimal Approach

**Kadane's algorithm on the array of daily changes.**

The profit from buying on day `i` and selling on day `j` telescopes:

```
prices[j] - prices[i] = (prices[i+1] - prices[i]) + (prices[i+2] - prices[i+1]) + … + (prices[j] - prices[j-1])
```

That is, every legal transaction is exactly a **contiguous subarray sum** of the difference array
`diff[t] = prices[t] - prices[t-1]`. So "best single transaction" and "maximum subarray sum" are
the same question, and allowing the empty subarray is what supplies the zero floor.

```python
from typing import List


class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        best_profit = 0
        run = 0  # best profit from a transaction that sells on the previous day

        for i in range(1, len(prices)):
            change = prices[i] - prices[i - 1]
            run = max(0, run + change)
            best_profit = max(best_profit, run)

        return best_profit
```

- Time: **O(n)** — one pass, constant work per day, identical to the primary solution.
- Space: **O(1)** — two scalars, and the difference array is computed on the fly rather than
  materialised. Building `diff` as a real list first would be `O(n)` space for no benefit.

Why it is worth knowing: it makes the link to *Maximum Subarray* explicit, so the two problems
stop being separate memories. It is also the version that some interviewers are fishing for when
they say "can you frame this as DP?" — `run` is the classic `dp[i] = max(0, dp[i-1] + diff[i])`
recurrence with the array collapsed to a scalar.

Why the running minimum is still the better primary answer: it talks about prices directly rather
than about a derived array, which makes it easier to narrate and much harder to get wrong. The
Kadane version has two places to slip — resetting `run` to `0` instead of allowing a negative
carry, and confusing `run` with `best_profit` on the final line — and it gains nothing
asymptotically. Lead with the running minimum, offer this one as "the same algorithm seen as
maximum subarray".

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** One-pass running prefix minimum; DP with O(1) state
**Brute Force:** Try every ordered pair `(buy, sell)` with `sell > buy`
**Brute Time:** O(n²) — `n(n−1)/2` pairs; ≈5×10⁹ at `n = 10^5`
**Bottleneck:** With `sell` on the outside, the inner loop is a prefix-minimum query recomputed
from scratch `n` times, over ranges that differ by one element
**Key Insight:** Fixing the sell day determines the buy day exactly — the cheapest strictly
earlier price — and a minimum extends in O(1), so the whole inner loop collapses to one scalar
**Optimal Algorithm:** `lowest = prices[0]`, `best = 0`; for each later day, `best = max(best,
price − lowest)` **then** `lowest = min(lowest, price)`
**Optimal Time:** O(n) — exactly `n − 1` iterations, ~4 constant-time ops each, nothing amortized
**Optimal Space:** O(1) — two integers; use an index loop, since `prices[1:]` copies the array
**Invariant:** Before index `j`, `lowest == min(prices[0..j−1])` and `best` is the answer for the
first `j` days
**Main Edge Case:** `[3,10,1,2]` → 7 — the global minimum comes after the global maximum, so
`max − min` is an illegal trade
**Main Coding Trap:** Score today as a sell day **before** folding it into the minimum (harmless
here since a same-day trade scores 0, but load-bearing in the forced-trade variants)

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files, no
notebooks. Searching by problem title, LeetCode slug (`best-time-to-buy-and-sell-stock`),
numbered filename and topic folder returned nothing to audit against.

If an implementation appears later, four checks settle it: (a) does it respect day ordering, or
does it compute `max(prices) - min(prices)` — run `[3,10,1,2]` and look for 7, not 9; (b) does it
return `0` rather than a negative number on `[7,6,4,3,1]`; (c) does it survive `n = 1` without an
`IndexError`; and (d) does it sum every positive delta, which silently solves problem 122 —
`[7,1,5,3,6,4]` must give 5, not 7. A fifth, cosmetic check: a `prices[1:]` slice invalidates any
`O(1)` space claim in the surrounding comments.
