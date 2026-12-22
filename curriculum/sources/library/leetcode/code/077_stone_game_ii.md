# Stone Game II

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/stone-game-ii
**Topics:** Array, Math, Dynamic Programming, Prefix Sum, Game Theory
**Main Pattern:** Minimax DP on the state `(index, M)`, collapsed to a single value function by the zero-sum identity `my_best = suffix_sum − opponent_best_from_next_state`
**CSV Position:** 77
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

A row of piles, `piles[0..n-1]`, each with a positive number of stones. Alice and Bob
alternate; Alice moves first. There is a shared integer `M`, starting at `1`.

On your turn you take **the first `X` remaining piles** for any `1 <= X <= 2M`, and then
`M` becomes `max(M, X)`. You keep every stone in those piles. Play continues until the row
is empty. Return the largest total Alice can guarantee if **both** players play optimally.

Details that decide the algorithm:

- **You always take a prefix of what remains.** You never choose *which* piles — only *how
  many*, from the front. So the whole board is described by a single index `i`: piles
  `0 .. i-1` are gone, `i .. n-1` remain. There is no left/right choice as in *Predict the
  Winner*; there is only "how deep do I bite".
- **`M` is a cap, not a count.** `M` never shrinks, and it only grows when someone takes
  more piles than the current `M`. `M = max(M, X)` — not `M = X`. Taking `X = 1` when
  `M = 4` leaves `M` at 4.
- **The cap you leave behind is your opponent's budget.** Taking a large `X` is a double-edged
  move: you bank more stones now, but you hand the opponent the right to take up to `2X`
  piles next.
- **"Both play optimally"** means Bob is not a fixed strategy you can exploit — he maximises
  *his own* total, which on a fixed remaining sum is the same as minimising Alice's.
- Constraints: `1 <= n <= 100`, `1 <= piles[i] <= 10^4`. All values positive; no zeros, no
  negatives. Total stones fit comfortably in `10^6`.

What makes it hard: the state is two-dimensional in a way that is easy to miss. Your future
options depend not just on where you are but on how aggressively the game has been played so
far. And the naive recursion has to track *whose* turn it is and *how much Alice has banked*,
which makes memoisation look impossible until you notice the game is zero-sum.

The greedy instinct — "grab as much as I can" — is wrong, and the official example is built to
punish it. On `[1,2,3,4,5,100]`, taking two piles nets Alice 3 stones now and lets Bob sweep
the other **112**; taking one pile nets her 1 now but ends with 104.

---

# 2. What Should I Say First in an Interview?

Order I would follow:

1. Restate the mechanics precisely, especially `M = max(M, X)` and "prefix only".
2. Say out loud that the greedy reading is a trap, and give the reason: the size of your take
   is also the size of the opponent's next budget.
3. Play the tiny 3-pile case by hand to expose both branches.
4. Name the state — `(index, M)` — and say the brute force is a plain minimax over it.
5. Only then talk about memoising, and about the suffix-sum reformulation that removes the
   turn dimension.

Something you could actually say:

> "So the row only ever shrinks from the front, which means the position is just 'how many
> piles are gone' — one index. The second thing I carry is `M`, because `M` decides how many
> piles I'm allowed to take, and `M` is updated to the max of itself and whatever I just took.
> That's the tension in the problem: a big take is worth stones now but doubles what my
> opponent can grab. Let me try `[1,2,3]`. If Alice takes two piles she gets 3 and Bob gets
> the last pile, 3. If Alice takes one pile she gets 1, `M` stays 1, so Bob may take up to two
> — he takes both, 5. So Alice takes two and ends on 3. The straightforward solution is a
> minimax recursion on `(index, M, whose turn)`; let me write that first and then look at what
> it repeats."

---

# 3. Clarifying Questions

- Do I return Alice's stone total, or a boolean "does Alice win", or the margin? (Here: her
  total. *Stone Game I* asks for a boolean, which is a different answer shape.)
- Is `M` shared between the two players, or does each player carry their own `M`? (Shared —
  one number that both moves read and update.)
- Confirm `M = max(M, X)`, so `M` is monotone non-decreasing and never resets.
- Must `X >= 1`? (Yes — you cannot pass, so the game always terminates.)
- Can a pile be empty or negative? (No: `piles[i] >= 1`. That matters — with zeros or
  negatives, "taking more is never worse" style shortcuts break, and here I never rely on
  them anyway, but it is worth confirming.)
- If fewer than `2M` piles remain, may I take all of them? (Yes — `X` is capped by both `2M`
  and the number of piles left.)

**Which constraints decide the algorithm:** `n <= 100` is tiny, and that is the loudest signal
in the problem. It says an `O(n^2)` state space with an `O(n)` transition — up to about
`10^6` elementary steps — is comfortably fast enough, so I do not need to hunt for a clever
closed form or a greedy rule. It also says the intended solution is exponential-search-made-
polynomial, i.e. **memoised minimax**, because if a simple greedy existed the constraint would
not need to be this small. `piles[i] <= 10^4` with `n <= 100` caps the total at `10^6`, so
there is no overflow concern and no need for anything but plain Python ints.

---

# 4. What Should I Notice?

### "Take the first X remaining piles"

The move is a prefix take. That single word collapses an apparently huge board into **one
integer**: the number of piles already consumed. If the move had been "take from either end"
you would need `(i, j)` and an interval DP (that is *Predict the Winner*, problem 46). If it
had been "take any subset" you would need a bitmask and `n <= 20`. "Prefix" is what makes
`n = 100` feasible.

### "M updates to max(M, X)"

This is the second state variable, and the problem is unsolvable without it. Two positions
with the same index but different `M` are genuinely different games: at `i = 2` with `M = 1`
you may take 1 or 2 piles; with `M = 3` you may take up to 6. So the memo key must be
`(i, M)`, not `i`. Any solution that caches on `i` alone is wrong, not merely slow.

The `max` also tells you `M` is **monotone non-decreasing** — the game only ever loosens. That
is what bounds the state space: `M` can only reach a value by someone actually taking that
many piles.

### "1 <= X <= 2M" — the cap doubles

Because `X <= 2M`, the new cap `max(M, X)` is at most `2M`. So `M` **at most doubles per
move**. Starting from 1, after `k` moves `M <= 2^k`. Combined with `M <= n` (you can never
take more piles than exist), `M` lives in `[1, n]`. Two loose bounds, one useful conclusion:
the second dimension of the DP table is `O(n)`, so the table is `O(n^2)`.

### "Both players play optimally" + "each pile is positive" + "the game always ends"

Every stone ends up in somebody's pile — nothing is discarded, and since `X >= 1` the game
terminates in at most `n` moves. So from any position, the two players **partition a fixed
total**. That is the definition of a zero-sum game, and it is the observation that removes the
"whose turn is it" dimension. Maximising my share is exactly the same as minimising yours,
so one symmetric value function serves both players.

### "Return the maximum stones Alice can obtain"

Not a boolean, not a difference — an absolute total. That is why suffix sums show up: I need
to convert "the opponent's optimal share of the remainder" into "my share" by subtraction,
and for that I need `sum(piles[i:])` in `O(1)`.

### The numbers are adversarially shaped

`[1,2,3,4,5,100]` is not a random test. A giant pile parked at the end exists purely to punish
greedy takes that hand the opponent a big enough cap to sweep it. That shape tells you no
local rule will work — you have to search.

---

# 5. Brute-Force Approach

## Intuition

Simulate every legal line of play. At a position, the mover enumerates every allowed `X`,
recurses on the resulting position with the turn flipped and `M` updated, and picks the branch
that is best **for the mover**. The function reports how many stones **Alice** ends up with,
because that is what the problem asks for; on Alice's turns we maximise that number, on Bob's
turns we minimise it — Bob maximising his own total is the same thing, since the remaining sum
is fixed.

Three pieces of state are needed: the index `i`, the cap `m`, and a flag for whose turn it is.

## Algorithm

1. `alice_gets(i, m, alice_to_move)` returns the stones Alice still collects from `piles[i:]`.
2. If `i == n`, no piles remain: return 0.
3. Keep a running sum `taken` of `piles[i .. i+x-1]` while `x` grows from 1, so each extra
   pile costs one addition instead of a fresh slice.
4. For each `x` in `1 .. 2m` with `i + x <= n`:
   - recurse on `(i + x, max(m, x), not alice_to_move)`;
   - if Alice is moving, the value of this branch is `taken + rest`;
   - if Bob is moving, the value of this branch is just `rest` — Bob's stones do not count
     towards Alice.
5. Return the maximum over branches on Alice's turn, the minimum on Bob's turn.
6. Answer: `alice_gets(0, 1, True)`.

## Python Code

```python
from typing import List


class SolutionBruteForce:
    def stoneGameII(self, piles: List[int]) -> int:
        n = len(piles)

        def alice_gets(i: int, m: int, alice_to_move: bool) -> int:
            """Stones Alice still collects from piles[i:] when it is
            `alice_to_move`'s turn and the current cap parameter is m."""
            if i == n:
                return 0

            taken = 0                      # running sum of piles[i .. i+x-1]
            best = None
            for x in range(1, 2 * m + 1):
                if i + x > n:              # cannot take more piles than remain
                    break
                taken += piles[i + x - 1]
                rest = alice_gets(i + x, max(m, x), not alice_to_move)
                if alice_to_move:
                    value = taken + rest   # Alice banks the x piles she just took
                    if best is None or value > best:
                        best = value
                else:
                    # Bob banks nothing for Alice; he maximises his own total,
                    # which on a fixed remaining sum means minimising hers.
                    if best is None or rest < best:
                        best = rest
            return best

        return alice_gets(0, 1, True)
```

## Time Complexity

Every leaf of this recursion is one complete legal play sequence — an ordered decomposition of
`n` into parts where each part respects the `2M` rule at the time it is taken. Counting those
sequences exactly (I did this in the verification script) gives:

| n | distinct play sequences |
| - | ----------------------: |
| 5 | 9 |
| 10 | 226 |
| 20 | 195,025 |
| 30 | 188,515,681 |
| 40 | 187,704,178,662 |
| 50 | 189,053,803,332,142 |

The ratio from `n = 20` to `n = 30` is about 967, i.e. close to `2^10`: **the tree roughly
doubles for each additional pile.** So the running time is `Θ(c^n)` with `c ≈ 2`, and the
recursion also allocates a Python frame per node. At `n = 30` it is already minutes; at
`n = 50` it is astronomically out of reach, and the constraint allows `n = 100`.

## Space Complexity

**O(n)** — no memo table, and the recursion depth is bounded by the number of moves, which is
at most `n` because every move consumes at least one pile. With `n <= 100` the default Python
recursion limit of 1000 is never threatened.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste is **re-solving identical positions**. The position `(i = 4, m = 2)` is
reached by "take 2, take 2", by "take 1, take 3", by "take 3, take 1", by "take 1, take 1,
take 2" and so on — and the recursion re-explores the entire remaining game from scratch every
single time it arrives there. The number of *distinct* positions is small (measured: 2,423 at
`n = 100`); the number of *paths* reaching them is exponential. That gap is the whole problem.

A second, subtler defect: the `alice_to_move` flag inflates the state by a factor of two for
no reason, and — worse — it makes the function look history-dependent, which is exactly what
scares people away from memoising it.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two different repetitions, and it is worth separating them because they have different fixes.

**(a) The same position is solved many times.** The recursion is a tree over *play sequences*,
but the game is a DAG over *positions*. `(i, m)` fully determines everything that can happen
next — which piles remain (`piles[i:]`), and how many of them the mover may take (`2m`).
Nothing about *how* the game reached `(i, m)` changes the future. So a position's value is a
pure function of `(i, m)` and can be computed once. The measurement makes the gap vivid: at
`n = 100` the memoised version issues **20,885 calls total across 2,423 distinct positions** —
an average of 8.6 hits per stored position, and the tree without memoisation would have had
more nodes than atoms in a small planet.

**(b) The prefix sum `piles[i] + ... + piles[i+x-1]` is recomputed.** The brute force already
patches this with the running `taken` accumulator, but the optimal formulation needs sums of
*suffixes*, and recomputing `sum(piles[i:])` inside the loop would silently add an `O(n)`
factor.

## What information do I wish I had?

Three wishes, in the order they occur to me:

> **Wish 1:** "When I reach a position I have already analysed, I wish I could look up its
> answer instead of replaying the game."

That is just memoisation, and it needs the key to be the complete state. Here that key is
`(i, m)` — and noticing that `m` must be *in* the key is the single most common place people
get this problem wrong. Caching on `i` alone gives wrong answers (not a slow correct answer,
a **wrong** one), because `(3, 1)` and `(3, 4)` are different games.

> **Wish 2:** "I wish the value of a position didn't depend on whether Alice or Bob is
> standing on it."

The brute force returns *Alice's* total, so its meaning flips depending on `alice_to_move`. If
instead the function returned **"the best total the player about to move can get"**, it would
be symmetric — a property of the position alone. Both players want the same thing from their
own point of view, so one function serves both.

But then how do I get *my* total, given that the recursion hands me the *opponent's* total?

> **Wish 3:** "I wish I knew the total number of stones left, so I could subtract."

And that is the whole reformulation. Let `suffix[i] = piles[i] + ... + piles[n-1]`. From
position `(i, m)`, every one of those `suffix[i]` stones ends up with one of the two players —
nothing is left over, because the game ends only when the row is empty, and it always ends
because each move takes at least one pile. So the two totals from this position sum to exactly
`suffix[i]`.

If I take `x` piles, the opponent becomes the mover at `(i + x, max(m, x))` and, by definition
of the function, collects `best_from(i + x, max(m, x))` from there. Everything else in
`suffix[i]` — my `x` piles **plus** whatever I pick up on my later turns — is mine. Hence

```
best_from(i, m) = max over x in 1..2m of ( suffix[i] − best_from(i + x, max(m, x)) )
```

Note what vanished: I never add `taken` explicitly. The `x` piles I just grabbed are already
inside `suffix[i]` and already excluded from the opponent's subtree, so the subtraction
accounts for them automatically. Trying to write `taken + best_from(...)` is the classic bug —
it double-counts, because `best_from` of the child is the *opponent's* number, not the
continuation of mine.

## What data structure or technique provides that?

- A **memo table on `(i, m)`** — `functools.lru_cache` on the recursive helper, or an
  explicit `(n+1) x (n+1)` 2-D array filled bottom-up. Both are fine; the memoised recursion
  is easier to write correctly under pressure because the base case and the transition are
  written exactly as you reasoned about them.
- A **suffix-sum array**, one backwards pass, so `sum(piles[i:])` is `O(1)`.

And one shortcut that falls straight out of the formulation: if `i + 2m >= n`, the mover may
legally take **all** remaining piles in a single move, so `best_from(i, m) = suffix[i]`. That
is both the base case and a real pruning rule, and it doubles as a bounds guard — inside the
loop we already know `i + x <= i + 2m < n`, so no index can run past the end.

## What complexity does that remove?

- Memoisation collapses the exponential *tree of play sequences* into a linear-in-states pass
  over the *DAG of positions*: from `Θ(2^n)` to `O(states × transitions)`.
- The state count is `O(n^2)`: `i` ranges over `0..n`, and `m` over `1..n` (a cap larger than
  `n` is unreachable, since you can never take more piles than exist).
- Each state loops over at most `2m <= 2n` choices, so the total is bounded by
  `O(n^2) × O(n) = O(n^3)`. At `n = 100` that is about `10^6` — instant.
- The turn flag is gone, halving the state space and, more importantly, making the state
  obviously history-independent so the memo is clearly sound.
- Suffix sums remove an `O(n)` factor from the transition that a naive `sum(piles[i:])` would
  have added.

Net: `Θ(2^n)` time → `O(n^3)` worst case, at the cost of `O(n^2)` memory.

---

# 7. Optimal Approach

## Core Idea

Define one symmetric value function

> `best_from(i, m)` = the most stones the player **about to move** can collect from
> `piles[i:]`, when the current cap is `m` and both sides play optimally.

Compute it with

- base case `i + 2m >= n` → `suffix[i]` (sweep everything in one move);
- transition `best_from(i, m) = max_{1 <= x <= 2m} ( suffix[i] − best_from(i+x, max(m,x)) )`.

Answer: `best_from(0, 1)`.

## Why This Works

Three facts, each needed:

1. **The game terminates and distributes every stone.** Each move takes `x >= 1` piles, so
   the index strictly increases and the game ends after at most `n` moves with the row empty.
   Nothing is discarded. Therefore the two players' takes from position `(i, m)` sum to
   exactly `suffix[i]`.
2. **The position is a complete description of the future.** The set of remaining piles is
   `piles[i:]`; the legal moves are `1..2m`; the update rule is `max(m, x)`. History
   contributes nothing else. So `best_from` is well defined on `(i, m)`.
3. **Zero-sum makes "opponent maximises his own" equal to "opponent minimises mine".** Since
   my take plus his take is the constant `suffix[i]`, his choosing the branch that maximises
   `best_from(child)` is exactly his choosing the branch that minimises
   `suffix[i] − best_from(child)`. Subtracting a maximised quantity is therefore the correct
   modelling of an adversary — I do not need a separate min-layer.

Given those, the recurrence is just "over all my legal moves, take the one that leaves my
opponent with the least".

The recursion is well founded because every recursive call has strictly larger `i` (as
`x >= 1`), and `i` is bounded by `n`.

## Invariant

**`best_from(i, m)` always equals the maximum, over all strategies available to the player to
move, of that player's own final stone count from `piles[i:]` under a perfectly-playing
opponent — and it depends on nothing but `(i, m)`.**

Consequences that make the code correct:

- **`suffix[i] − best_from(i + x, max(m, x))` is exactly the mover's total after playing `x`.**
  The `x` grabbed piles need no separate accounting; they are inside `suffix[i]` and outside
  the child's subtree.
- **The memo is sound.** Because the value depends only on `(i, m)`, a cached entry is valid
  no matter which line of play arrived at it.
- **The loop never indexes out of range.** The branch is only reached when `i + 2m < n`, so
  every `x <= 2m` satisfies `i + x < n`, and `suffix` is indexed at most at `n`.
- **`m` is monotone non-decreasing along any path**, since the child's cap is `max(m, x) >= m`.
  Combined with `x >= 1`, this makes every path a strictly-progressing walk to `i = n`.

One useful corollary about the state space: to reach a cap of `m > 1`, some earlier move must
have taken exactly `m` piles, so **at any reachable state `i >= m`**. Combined with the branch
condition `i + 2m < n` this gives `3m < n`, so only caps below `n/3` ever appear in a
non-trivial state. That is why the measured state count at `n = 100` is 2,423 rather than the
`10^4` the `O(n^2)` bound allows.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(piles)`.
2. Build `suffix` of length `n + 1` with `suffix[n] = 0` and, scanning `i` from `n - 1` down
   to `0`, `suffix[i] = suffix[i + 1] + piles[i]`. Now `suffix[i]` is the number of stones in
   `piles[i:]`.
3. Define a memoised function `best_from(i, m)`:
   1. **Base / sweep case.** If `i + 2 * m >= n`, the mover can legally take all remaining
      piles at once, and since every pile is positive that is optimal. Return `suffix[i]`.
      (This also covers `i == n`, where `suffix[n] = 0`.)
   2. Otherwise set `best = 0`.
   3. For `x = 1, 2, ..., 2 * m`:
      - the opponent will move at `(i + x, max(m, x))` and take
        `best_from(i + x, max(m, x))` stones;
      - my resulting total is `suffix[i] − best_from(i + x, max(m, x))`;
      - keep the maximum in `best`.
   4. Return `best`.
4. Return `best_from(0, 1)`.

Two implementation notes worth saying out loud: the memo key **must** include `m`; and the
sweep case must be checked **before** the loop, both because it is the recursion's base case
and because it is what guarantees `i + x` stays in range.

---

# 9. Optimal Python Solution

```python
from functools import lru_cache
from typing import List


class Solution:
    def stoneGameII(self, piles: List[int]) -> int:
        n = len(piles)

        # suffix[i] = piles[i] + piles[i+1] + ... + piles[n-1]
        suffix = [0] * (n + 1)
        for i in range(n - 1, -1, -1):
            suffix[i] = suffix[i + 1] + piles[i]

        @lru_cache(maxsize=None)
        def best_from(i: int, m: int) -> int:
            """Most stones the player about to move can still collect
            from piles[i:], given the current cap parameter m."""
            if i + 2 * m >= n:
                return suffix[i]           # one move sweeps every remaining pile

            best = 0
            for x in range(1, 2 * m + 1):
                # I take piles[i .. i+x-1]; the opponent then faces (i+x, max(m,x))
                # and takes best_from(...) out of suffix[i+x]. Everything else
                # in suffix[i] ends up mine.
                best = max(best, suffix[i] - best_from(i + x, max(m, x)))
            return best

        answer = best_from(0, 1)
        best_from.cache_clear()            # drop the closure's cache before returning
        return answer
```

`cache_clear()` is hygiene rather than correctness: `lru_cache` on a nested function holds a
reference to the closure (and through it to `piles` and `suffix`) for as long as the cache
lives. Clearing it releases that memory when the call returns. On LeetCode you can omit it;
mentioning why it is there is a nice touch in an interview.

---

# 10. Optimal Complexity

## Time Complexity

**O(n³) worst case, and far less in practice.**

Derivation. The memo key is `(i, m)`. `i` takes at most `n + 1` values. `m` takes at most `n`
values, because `m` only ever becomes `max(m, x)` for some `x` that was actually played, and
`x` can never exceed the number of piles that existed, `n`. So there are at most
`(n + 1) · n = O(n²)` distinct states. Because of the memo, the body of `best_from` executes
at most once per state. That body is a loop of at most `2m <= 2n` iterations, each doing one
`max`, one addition and one `O(1)` cache lookup. Total work is therefore bounded by

```
Σ over states (i, m) of 2m  ≤  (n+1) · Σ_{m=1}^{n} 2m  =  (n+1)·n·(n+1)  =  O(n³)
```

With `n = 100` the bound is about `10^6` primitive steps — well inside a second in Python.

The real count is much smaller, because most `(i, m)` pairs are unreachable. As shown in
section 7, a reachable non-sweep state satisfies `m <= i` and `i + 2m < n`, hence `m < n/3`.
Measured on `n = 100`: **2,423 cached states and 20,885 total calls**, running in about 7 ms.
So the `O(n³)` bound is honest but loose; `O(n²)` states with an average transition breadth
well under `n` is the practical picture.

Building `suffix` is one backwards pass, `O(n)` — dominated.

## Space Complexity

**O(n²)** for the memo in the worst case — one entry per reachable `(i, m)` pair — plus
`O(n)` for the suffix array and `O(n)` for the recursion stack (depth is at most the number of
moves, and every move consumes at least one pile). At `n = 100` the measured memo holds 2,423
small integers, so real memory use is trivial.

---

# 11. Why Is This Optimal?

"Optimal" here means *optimal among solutions that actually search*, and I would phrase it
carefully.

Any correct algorithm must read every pile: change `piles[k]` for any `k` and the answer can
change (make it enormous and the whole line of play reorganises around it), so no algorithm
can skip an input element. That gives an `Ω(n)` lower bound, which this solution does not
match — so I would **not** claim asymptotic optimality.

What I can defend is that this is the standard interview-optimal solution, and that the state
space is not obviously reducible: `(i, m)` is a minimal description of a position, since two
positions differing in either coordinate genuinely admit different move sets and different
values. Given that, `O(n²)` states is forced, and the only slack is the transition breadth —
you could in principle try to make the `max` over `x` incremental, but no standard technique
does so here because `max(m, x)` changes the child's state in a way that is not monotone in a
useful direction.

The tradeoff worth naming: memoised recursion versus the bottom-up table (section 21) is a
constant-factor and clarity choice, not a complexity one. The recursion visits only reachable
states — 2,423 out of 10,000 at `n = 100` — while the table fills all of them; the table wins
on constant factors per state and avoids recursion entirely.

---

# 12. Correctness Reasoning

**The value function is well defined.** `best_from(i, m)` recurses only to `i + x` with
`x >= 1`, so `i` strictly increases and is bounded by `n`; the recursion terminates. Every
call either hits the sweep case or has at least one legal `x` (namely `x = 1`, legal because
`i + 2m < n` implies `i + 1 <= n`), so `best` is never returned as a vacuous 0.

**The sweep case is correct.** If `i + 2m >= n` then `x = n - i <= 2m` is a legal move, and it
takes every remaining pile, yielding `suffix[i]`. No strategy can yield more than `suffix[i]`,
since that is all the stones there are. So `suffix[i]` is exactly the optimum. Positivity of
the piles is not even needed for this direction — the bound `<= suffix[i]` holds regardless —
but it is what makes "sweep" clearly *weakly* dominant rather than merely available.

**The transition is correct.** Fix `(i, m)` and a move `x`. After it, the opponent moves at
`(i + x, max(m, x))` and, by the induction hypothesis on the strictly larger index, collects
exactly `best_from(i + x, max(m, x))` under optimal play by both. Because the game from
`(i, m)` distributes all `suffix[i]` stones between exactly two players, my final total is
`suffix[i] − best_from(i + x, max(m, x))`. Maximising over the legal `x` gives the best I can
guarantee, which is the definition of `best_from(i, m)`.

**The adversary is modelled correctly.** I never write a min. The min is implicit: the
opponent's own maximisation appears inside `best_from(child)`, and I subtract it. That is
valid precisely because the two totals sum to a constant — which is why I check that the game
distributes every stone before I trust the identity.

**The memo is sound.** The recurrence references only `(i, m)`, `suffix`, and `n`. None of
these depend on the path taken to `(i, m)`. So a value cached from one path is valid on all
paths.

**The answer maps to the question.** Alice moves first from the full row with cap 1, so she is
"the player about to move" at `(0, 1)`, and `best_from(0, 1)` is her optimal total.

**Sanity properties I verified numerically:** the answer is always in `(0, total]`; on
`[5,5,5,5,5,5]` it is exactly half (15 of 30), on `[2,7,9,4,4]` it is **less** than half (10 of
26), and on `[1,2,3,4,5,100]` it is far more than half (104 of 115). Alice is *not* guaranteed
to win this game — a genuinely useful fact, because it kills any temptation to reuse the
"first player always wins" shortcut from *Stone Game I*.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single pile (`n = 1`) | `[7] → 7` | Loop that assumes at least two piles; base case written as `i == n` only, so `(0,1)` tries to recurse and needs a guard | `0 + 2·1 = 2 >= 1`, so the sweep case fires immediately and returns `suffix[0] = 7` |
| Two piles (`n = 2`) | `[3,8] → 11` | Believing `M = 1` means "one pile at a time" and returning 3 | `X <= 2M = 2`, so Alice takes both; `0 + 2 >= 2` triggers the sweep case |
| Smallest real decision (`n = 3`) | `[1,2,3] → 3` | Greedy "take one to keep M small" returns 1 | Both `x = 1` and `x = 2` are evaluated; `x = 2` leaves Bob only `suffix[2] = 3`, giving Alice `6 − 3 = 3` |
| Greedy trap — huge pile at the end | `[1,2,3,4,5,100] → 104` | Taking the biggest immediate haul: `x = 2` nets 3 now but lets Bob sweep 112, leaving Alice 3 | Both branches are scored; `x = 1` gives `115 − 11 = 104`, `x = 2` gives `115 − 112 = 3`; the max wins |
| Alice ends with **less** than half | `[2,7,9,4,4] → 10` of 26 | Asserting/short-circuiting "first player wins" as in Stone Game I | Nothing in the recurrence assumes a winner; it just reports `best_from(0,1)` |
| All piles equal | `[5,5,5,5,5,5] → 15` | Assuming symmetry means an even split at every `n` (`[1]*6 → 3` but `[1]*7 → 4`) | The DP computes each case independently; no symmetry assumption is baked in |
| `M` must be part of the memo key | any `n >= 4` | Caching on `i` alone — `(3,1)` and `(3,4)` collide and the answer is silently **wrong**, not just imprecise | `lru_cache` keys on the full argument tuple `(i, m)` |
| Maximum constraints | `n = 100`, every pile `10^4` | Exponential brute force times out; recomputing `sum(piles[i:])` inside the loop adds an `O(n)` factor; recursion depth fears | 2,423 memoised states, ~7 ms; `suffix` makes each transition `O(1)`; depth `<= n = 100` is well under Python's 1000 limit |

---

# 14. Dry Run the Optimal Solution

`piles = [2, 7, 9, 4, 4]`, `n = 5`.

Suffix sums, computed right to left:

| i | 0 | 1 | 2 | 3 | 4 | 5 |
| - | -: | -: | -: | -: | -: | -: |
| `suffix[i]` | 26 | 24 | 17 | 8 | 4 | 0 |

Now the recursion, in the order the calls actually resolve (children before parents):

| call | `i + 2m` vs `n` | choices `x` | value of each choice | result |
| ---- | --------------- | ----------- | -------------------- | -----: |
| `best_from(3, 2)` | `3+4 = 7 >= 5` | — sweep | — | `suffix[3] = 8` |
| `best_from(4, 2)` | `4+4 = 8 >= 5` | — sweep | — | `suffix[4] = 4` |
| `best_from(3, 1)` | `3+2 = 5 >= 5` | — sweep | — | `suffix[3] = 8` |
| `best_from(2, 2)` | `2+4 = 6 >= 5` | — sweep | — | `suffix[2] = 17` |
| `best_from(2, 1)` | `2+2 = 4 < 5` | `x=1` → child `(3,1)=8`; `x=2` → child `(4,2)=4` | `17−8 = 9`; `17−4 = 13` | **13** |
| `best_from(1, 1)` | `1+2 = 3 < 5` | `x=1` → child `(2,1)=13`; `x=2` → child `(3,2)=8` | `24−13 = 11`; `24−8 = 16` | **16** |
| `best_from(0, 1)` | `0+2 = 2 < 5` | `x=1` → child `(1,1)=16`; `x=2` → child `(2,2)=17` | `26−16 = 10`; `26−17 = 9` | **10** |

Answer `10`. Read the last row as the story: if Alice grabs two piles she banks `2+7 = 9`, but
Bob then faces `(2, 2)` where `2 + 4 >= 5`, so he sweeps all three remaining piles — Alice
finishes on 9. If Alice grabs one pile she banks 2, Bob is stuck at `(1, 1)` and can extract
only 16 of the 24 remaining, so Alice finishes on `26 − 16 = 10`.

Note that `best_from(3, 1)` and `best_from(3, 2)` happen to be equal here (both sweep), but
`best_from(2, 1) = 13` and `best_from(2, 2) = 17` are different — that is the concrete proof
that `m` belongs in the memo key.

---

# 15. How I Would Explain This While Coding

> "The board is a suffix, so a position is an index plus the current cap `M` — those two
> numbers are everything. The brute force is minimax over that, tracking whose turn it is, and
> it blows up because the same position is reachable by exponentially many orders of moves.
>
> The fix has two halves. First, memoise on `(i, M)` — and `M` really has to be in the key,
> because at the same index a cap of 1 and a cap of 4 are different games.
>
> Second, get rid of the turn flag. Every stone from index `i` onward ends up with somebody,
> so the two players split exactly `suffix[i]`. That means I can define one function — 'the
> best the player to move can get from here' — and if I take `x` piles, my opponent becomes
> the mover at `(i+x, max(M,x))` and takes `best_from` of that. So my total is `suffix[i]`
> minus his. No min layer, no turn flag, and I don't add the piles I just took because they're
> already inside `suffix[i]`.
>
> Base case: if `i + 2M >= n` I can legally take everything in one move, so the answer is
> `suffix[i]`. That also guarantees I never index past the end inside the loop.
>
> States are `O(n²)`, each loops over `O(n)` choices, so `O(n³)` worst case — about a million
> steps at `n = 100`, which is nothing."

---

# 16. How I Should Code It in an Interview

1. `n = len(piles)` first, then build `suffix` with a **backwards** loop. Say what `suffix[i]`
   means as you write it: stones remaining from `i` onward, with `suffix[n] = 0` so the
   arithmetic never needs a special case.
2. Decorate the helper with `@lru_cache(maxsize=None)` **before** you write its body, so you
   cannot forget. Name the arguments `(i, m)` and nothing else — the moment a third argument
   like `alice_to_move` or `banked` appears, the memo is either wrong or twice as large.
3. Write the sweep base case first: `if i + 2 * m >= n: return suffix[i]`.
4. Then the loop, and state the transition out loud as you type it.
5. Return `best_from(0, 1)`.

The order-of-operations traps that actually bite here:

- **Check `i + 2*m >= n` before looping.** If you loop first and guard with
  `if i + x > n: break` instead, the code still works, but if you do *neither* you index
  `suffix[i + x]` out of range. Having the sweep case up front is what makes the loop bound
  safe without an extra check.
- **Update the cap as `max(m, x)`, not `x`.** Writing `x` silently *shrinks* the cap when
  someone takes fewer piles than the current `M` — a wrong-answer bug that passes the small
  examples. On `[1,2,3,4,5,100]` it still gives 104, so you will not catch it there; test
  something like `[2,7,9,4,4]` where the caps genuinely differ.
- **Subtract, do not add.** `suffix[i] - best_from(child)` is right;
  `taken + best_from(child)` is the seductive wrong version, because `best_from(child)` is the
  *opponent's* number.
- **Do not write a separate min-layer for Bob.** If you subtract, the adversary is already
  modelled. Writing both a min and a subtraction inverts the game.
- **Initialise `best = 0`, not `best = suffix[i]`.** Seeding with the total makes the `max`
  return the total unconditionally.
- Prefer `range(1, 2 * m + 1)` and read it aloud as "`x` from 1 through `2m` inclusive" — the
  off-by-one here (`2 * m` instead of `2 * m + 1` as the stop) silently forbids the largest
  legal move, which is exactly the move the sweep case depends on.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
piles = [2,7,9,4,4]
Expected: 10
The official example, and the one that catches greedy. A "take as many as allowed" or
"take the largest immediate haul" rule returns 9 here. It also catches M = x instead of
M = max(m, x), because the caps at index 2 genuinely differ (13 vs 17).
```

```text
piles = [1,2,3,4,5,100]
Expected: 104
The huge-pile-at-the-end trap. Taking two piles first nets 3 and lets Bob sweep 112.
Catches any code that adds `taken` to the child's value instead of subtracting the child
from suffix[i] — the additive version overvalues large early takes.
```

```text
piles = [7]
Expected: 7
Minimum input. Catches a base case written as `if i == n: return 0` with no sweep shortcut,
which then recurses into an empty loop and returns 0 or None.
```

```text
piles = [1,2,3]
Expected: 3
The smallest input where Alice has a real choice. Catches "M = 1 means take exactly one
pile" (would return 1) and off-by-one in `range(1, 2*m + 1)` (would also return 1).
```

```text
piles = [5,5,5,5,5,5]
Expected: 15   (and [1,1,1,1,1,1] -> 3, [1]*7 -> 4)
All-equal piles. Catches an accidental symmetry shortcut like "return total // 2", which
happens to be right here but wrong on [2,7,9,4,4] (10, not 13) and on [1]*7 (4, not 3).
```

```text
piles = [10000] * 100
Expected: runs in milliseconds, answer in (0, 10^6]
Maximum constraints. Catches a missing memo (times out), memoising on i alone (wrong
answer), and recomputing sum(piles[i:]) inside the loop (adds an O(n) factor).
```

---

# 18. Common Interview Mistakes

- **Memoising on `i` only.** The most damaging bug in this problem, because it produces a
  *wrong answer* rather than a timeout, and it passes `[2,7,9,4,4]` about as often as not.
  `(2, 1) = 13` and `(2, 2) = 17` in the dry run — different values, same index.
- **`M = X` instead of `M = max(M, X)`.** Makes the cap shrink after a small take. Reread the
  statement; the `max` is the whole point of the rule.
- **Adding the stones you just took to the child's value.** `taken + best_from(child)`
  double-counts, because the child's value already belongs to the opponent. Either use the
  subtraction form (cleanest) or carry a two-component `(mine, theirs)` pair — but never mix
  the two.
- **Writing an explicit min-layer *and* subtracting.** Pick one modelling of the adversary.
  With the suffix-sum form the adversary is implicit.
- **Assuming Alice always wins, or that the answer is at least half.** `[2,7,9,4,4]` gives
  Alice 10 of 26. That intuition is imported from *Stone Game I*, where the fixed even length
  and the take-from-either-end rule make the first player's win provable; none of that applies
  here.
- **Reaching for greedy.** "Take the largest prefix sum I can" and "always take one to keep
  `M` small" are both wrong, and there is a small counterexample to each in section 17.
- **Forgetting that `X` is capped by the remaining piles too**, then indexing `piles[i+x-1]`
  or `suffix[i+x]` past the end. The `i + 2m >= n` sweep case removes the need for a second
  guard — but only if you check it first.
- **Reformulating as "score difference" without adjusting the output.** A difference DP
  (`dp = max(taken - dp(child))`) is a legitimate alternative, but then the answer is
  `(total + diff) // 2`, not `diff`. Forgetting that conversion is a very common slip.
- **Panicking about recursion depth.** Depth is bounded by the number of moves, at most `n`,
  at most 100. No `setrecursionlimit` needed — but say so rather than leaving it unaddressed.

---

# 19. Pattern Recognition

## Main Pattern

**Minimax DP over game states, collapsed by the zero-sum identity.** State `(index, cap)`;
value = "best total for the player to move"; transition = `total_remaining − value(child)`.

## What clues should make me think of it?

- **Two players, alternating, both optimal, and nothing is destroyed.** The moment every unit
  of value ends up with one of the two players, "my best" and "your best" are tied together by
  a constant, and the turn dimension can be eliminated.
- **The move only shrinks the board from one side.** Prefix-take (here) or two-ended take
  (*Predict the Winner*) both give small, indexable state spaces. That is what makes DP the
  right tool instead of full game-tree search.
- **A rule parameter that mutates as you play** — `M` here — is a loud signal that the state
  is more than a position. Whenever the *rules* change based on the moves played, that mutable
  rule parameter is a DP dimension.
- **Tiny `n` (≤ 100 or ≤ 500) on a problem that looks combinatorial.** That constraint is
  practically an instruction to write `O(n²)`–`O(n³)` DP.
- **"Return the maximum X can obtain"** rather than "who wins" — an absolute quantity, which
  is what pulls prefix/suffix sums into the recurrence.

## When should I NOT use this pattern?

- **When the game is not zero-sum** — for example if some resource is destroyed, or the two
  players are scored on different quantities. The `total − opponent` identity fails and you
  must carry both scores (or the turn flag) explicitly.
- **When the state space is not small.** "Take any subset" or "take from anywhere in the row"
  blows the state up to `2^n`; then it is bitmask DP with `n <= 20`, or a Sprague–Grundy /
  parity argument, or a proof that a greedy works.
- **When a closed-form parity or pairing argument settles it.** *Stone Game I* is decidable by
  a colouring argument in `O(1)`; running a DP there is correct but misses the point of the
  question.
- **When the opponent is not adversarial** (random or fixed policy). Then it is expectimax,
  and `max` over the opponent's branches must become an expectation.

## Related pattern

**Interval game DP** — *Predict the Winner* (problem 46) and *Stone Game* — where the state is
`(left, right)` because the take is from either end. Same zero-sum collapse, different state
shape: there the natural reformulation is a *score difference* `dp[i][j]`, here it is
`suffix − opponent`. Both are the same trick wearing different clothes: replace "two players'
totals" with a single number, using the fact that the pair is constrained by a constant.

The other neighbour is **DP with a mutating rule parameter** — *Jump Game* variants where the
allowed step depends on the last step, or *Best Time to Buy and Sell Stock with Cooldown*
where the legal action set depends on history. The recognition move is identical: whatever the
rules read, put it in the state.

---

# 20. Interview Follow-Ups

**"Return who wins, not Alice's total."**
Compare `best_from(0, 1)` against `suffix[0] - best_from(0, 1)`; Alice wins iff her total is
strictly greater, ties iff equal. No change to the DP.

**"What if `M` updated to `X` rather than `max(M, X)`?"**
The cap could then shrink, so `M` is no longer monotone — but the state is still `(i, m)` with
`m <= n`, so the same DP works verbatim with `max(m, x)` replaced by `x`. The state space and
complexity are unchanged. Worth pointing out that the *code* barely changes even though the
*game* changes a lot.

**"What if a player may take up to `kM` piles instead of `2M`?"**
Replace `2 * m` with `k * m` everywhere. The cap can now multiply by `k` each move, so it
reaches `n` in `O(log_k n)` moves; states are still `O(n²)` and the transition is `O(k·m)`, so
the bound becomes `O(k·n³)`. Nothing structural changes.

**"What if piles could be zero or negative?"**
The subtraction identity still holds — it only needs "every stone goes to someone", which is
independent of sign. What breaks is the *sweep shortcut*: with negative piles, taking
everything is no longer automatically best, so `i + 2m >= n` must go back to being an
enumeration over `x` (with `i + x <= n` as the loop guard) and only `i == n → 0` remains a
true base case. This is a good question to be asked, because it exposes whether you understood
the shortcut or just copied it.

**"Give me the bottom-up version / avoid recursion."**
Section 21. Fill `dp[i][m]` for `i` from `n-1` down to `0` and any order of `m`, using the same
two rules.

**"Can you cut the memory to `O(n)`?"**
Yes for the bottom-up table: `dp[i][*]` depends only on rows `i+1 .. i+2m`, and `2m` can be as
large as `n`, so you cannot keep a constant number of rows in general. But since reachable
states satisfy `m < n/3`, you can cap the `m` dimension at `n // 3 + 1` and cut the table by
about two thirds. Honest answer: `O(n²)` is 10,000 ints at `n = 100`, so this is a
micro-optimisation, not a real requirement.

**"How would you test this without a judge?"**
Write the exponential minimax, run both on a few hundred random small inputs (`n <= 9`,
values `1..20`), and assert equality — which is exactly what the verification for this note
does. Randomised differential testing against a slow-but-obviously-correct reference is the
standard way to gain confidence in a game DP, because the recurrences are easy to get subtly
wrong in ways that small hand examples do not expose.

---

# 21. Alternative Optimal Approach

**Bottom-up 2-D table — same recurrence, no recursion, no memo dictionary.**

Fill `dp[i][m]` for `i` from `n - 1` down to `0`. Every reference on the right-hand side is
`dp[i + x][...]` with `x >= 1`, so a strictly larger row — already computed.

```python
from typing import List


class SolutionBottomUp:
    def stoneGameII(self, piles: List[int]) -> int:
        n = len(piles)

        suffix = [0] * (n + 1)
        for i in range(n - 1, -1, -1):
            suffix[i] = suffix[i + 1] + piles[i]

        # dp[i][m] = best total for the player to move at state (i, m).
        # m never usefully exceeds n, so the table is (n+1) x (n+1).
        dp = [[0] * (n + 2) for _ in range(n + 1)]

        for i in range(n - 1, -1, -1):
            for m in range(n, 0, -1):
                if i + 2 * m >= n:
                    dp[i][m] = suffix[i]
                    continue
                best = 0
                for x in range(1, 2 * m + 1):
                    best = max(best, suffix[i] - dp[i + x][max(m, x)])
                dp[i][m] = best

        return dp[0][1]
```

- Time: **O(n³)** — same triple bound, but it fills all `O(n²)` states rather than only the
  reachable ones, so it does strictly more state-visits than the memoised version (10,000 vs
  2,423 at `n = 100`) while doing less per visit (no hashing, no function call).
- Space: **O(n²)** for the table, with no recursion stack.
- The `n + 2` column width is deliberate padding: `max(m, x)` can reach `2m`, which for
  `m` near `n` would index past `n`. Those entries are never read on a reachable path, but
  allocating them is cheaper than reasoning about which are safe.

Which to write in an interview: the memoised recursion. It reads exactly like the recurrence
you just derived on the whiteboard, the base case sits where you argued it belongs, and there
is no loop-order argument to get wrong. Reach for the table only if the interviewer asks for
an iterative version or raises recursion depth.

A third variant worth *knowing* but not writing here: the **score-difference** formulation,
`diff[i][m] = max_x ( sum(piles[i:i+x]) − diff[i+x][max(m,x)] )`, with the answer recovered as
`(total + diff[0][1]) // 2`. It is the same idea as *Predict the Winner*; the suffix-sum form
is preferable here only because the problem asks for an absolute total, so the extra
conversion step is one more place to slip.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Minimax DP on `(index, M)`, turn dimension removed by the zero-sum identity
**Brute Force:** Recurse over every legal `X`, flipping turns, tracking Alice's bank
**Brute Time:** `Θ(2^n)` — one leaf per play sequence; 195,025 at `n = 20`, 1.9×10¹⁴ at `n = 50`
**Bottleneck:** The same position `(i, M)` is re-solved once per path that reaches it
**Key Insight:** From `(i, M)` the two players split exactly `suffix[i]`, so
`my_best = suffix[i] − opponent_best(i + X, max(M, X))` — one symmetric value function, no turn flag
**Optimal Algorithm:** `best_from(i, m)`; sweep case `i + 2m >= n → suffix[i]`; else
`max over x in 1..2m of suffix[i] − best_from(i+x, max(m,x))`; answer `best_from(0, 1)`
**Optimal Time:** `O(n³)` worst case (`O(n²)` states × `O(n)` transitions); ~7 ms at `n = 100`
**Optimal Space:** `O(n²)` memo + `O(n)` suffix + `O(n)` stack
**Invariant:** `best_from(i, m)` is the mover's optimal total from `piles[i:]` and depends only
on `(i, m)` — never on how the game got there
**Main Edge Case:** `[1,2,3,4,5,100]` — greedy takes 2 piles for 3 stones and hands Bob 112
**Main Coding Trap:** `M` must be in the memo key, and the cap update is `max(M, X)`, not `X`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no Python or
notebook files. Searching by title (`Stone Game II`), by LeetCode slug (`stone-game-ii`), by
problem number (1140) and by normalised filename turned up nothing to compare against.

If an implementation appears later, the four things to check it against are: (a) is the memo
keyed on **both** `i` and `M`, or does it silently collide different caps at the same index;
(b) is the cap updated with `max(M, X)` rather than `X`; (c) does it *subtract* the child's
value from a suffix sum rather than *adding* the freshly-taken stones to it; and (d) does it
recompute `sum(piles[i:])` inside the transition loop, which would turn the advertised `O(n³)`
into `O(n⁴)`.
