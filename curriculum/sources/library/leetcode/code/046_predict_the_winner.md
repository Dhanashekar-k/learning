# Predict the Winner

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/predict-the-winner
**Topics:** Array, Math, Dynamic Programming, Recursion, Game Theory
**Main Pattern:** Interval DP on a two-player zero-sum game, reformulated as a score **difference** so the "whose turn is it" dimension disappears
**CSV Position:** 46
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Two players share an array `nums`. They alternate turns, player 1 first. On your turn you take
**either the first or the last** remaining element and add it to your score. The game ends when
the array is empty. Both players play optimally. Return `True` if player 1 ends with a score
**greater than or equal to** player 2's.

The details that actually change the code:

- **Only the two ends are ever available.** So the remaining state of the game is always a
  contiguous subarray `nums[i..j]` — never an arbitrary subset. That is a huge restriction and
  it is the reason the state space is O(n²) rather than 2ⁿ. Notice it early.
- **"Both players play optimally"** needs a definition before you can code anything. Here it
  means each player maximises **their own final total**. Because the sum of all elements is a
  constant that both players split between them, maximising your own total is *identical* to
  maximising the gap between your total and your opponent's. That equivalence is what makes
  the whole problem tractable, and it is worth saying out loud in the interview.
- **Ties go to player 1** — the comparison is `>=`, not `>`. A one-character mistake here fails
  every symmetric input like `[1, 1]`.
- **Greedy does not work.** `[1, 5, 233, 7]` is the counterexample the problem ships with:
  taking the larger end (`7`) first loses; taking `1` wins with 234 to 12. Any "take the bigger
  end" heuristic is wrong, and you should demonstrate that rather than assert it.
- Constraints: `1 <= len(nums) <= 20`, `0 <= nums[i] <= 10^7`. So `n` is tiny, values are
  non-negative, the array can be a single element, and the maximum possible total is
  `20 × 10^7 = 2 × 10^8` — comfortably inside 32-bit range, and irrelevant in Python.

What makes it hard is not the search — it is finding the right *state*. The obvious state
carries four things (left index, right index, whose turn, scores so far), and three of those
four turn out to be unnecessary. Stripping them down is the entire exercise.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the rules and immediately pin down that the remaining array is always a contiguous
   range — that is the observation everything else rests on.
2. Ask what "optimally" means and answer your own question: maximise your own score, which,
   because the total is fixed, is the same as maximising the margin.
3. Kill greedy with the provided example before anyone suggests it.
4. Name the plain recursive game tree, give its size, and say what you will do about it.

Something you could actually say:

> "Each turn you take one of the two ends, so whatever is left is always a contiguous slice
> `nums[i..j]`. That's the key structural thing — the state is an interval, not a subset.
>
> Let me pin down 'optimally': I'll assume each player maximises their own final score. Since
> the total of the array is fixed and the two scores add up to it, that's the same as
> maximising your score minus theirs — I'll come back to that because I think it simplifies
> the code a lot.
>
> Greedy is out. On `[1, 5, 233, 7]`, taking the bigger end first means taking 7, and then the
> opponent takes 233 and I've lost. Taking 1 first forces the opponent to choose between 5 and
> 7, and either way I get 233 next. So 234 to 12 — the small move wins.
>
> The straightforward solution is to just play out the game tree: at each state try both moves
> and recurse. That's about 2ⁿ leaves, and with n up to 20 that's a couple of million calls,
> which technically runs — but it's recomputing the same intervals over and over, so let me
> write it, then count how many *distinct* states there really are."

---

# 3. Clarifying Questions

- What exactly does "optimally" mean — maximise own score, or maximise the margin? (They are
  the same here because the total is constant, but confirming shows you know why.)
- Does a tie count as a win for player 1? (Yes — the comparison is `>=`. This genuinely
  changes the returned value on symmetric inputs.)
- Can `nums` contain negative numbers? (Constraints say `0 <= nums[i]`, but the algorithm below
  does not depend on non-negativity — worth mentioning, since it means "a player might want to
  avoid taking something" never arises here.)
- Must both players take a value on their turn — can anyone pass? (No passing; the game runs
  exactly `n` turns.)
- Do I need to return *who* wins and by how much, or just the boolean? (Just the boolean, but
  the DP naturally computes the margin, so the follow-up is free.)
- Can the array be empty? (No — `n >= 1`.)

**Which constraints actually decide the algorithm:** `n <= 20` is the interesting one, and it
cuts both ways. It is small enough that the exponential game tree — `2^(n+1) - 1 = 2,097,151`
calls at `n = 20` — actually *finishes*, so this problem is **not** primarily a
"beat the time limit" exercise. It is a "find the right state" exercise, and the interviewer
picked 20 precisely so that you cannot dismiss the brute force on timing grounds alone and must
argue from redundancy instead. `n <= 20` would also permit a `2^n` bitmask DP over subsets —
but that is the wrong tool here, because the reachable states are only the O(n²) contiguous
intervals, not all `2^n` subsets. Values up to `10^7` with `n <= 20` cap the total at
`2 × 10^8`, which fits a 32-bit signed int, so there is no overflow story in any language —
worth one sentence and no more.

---

# 4. What Should I Notice?

### "Take either the first or the last element"

Only the ends are removable, so the surviving elements are always a **contiguous block**. If
players could take from anywhere, the state would be an arbitrary subset — `2^n` of them, and
`n <= 20` would be a hint to use bitmask DP. The end-only rule collapses that to the
`n(n+1)/2` intervals `[i..j]`. Recognising which restriction shrinks the state space is the
single most valuable habit in DP problems.

### "Both players play optimally"

That phrase is the signature of **minimax / game DP**: define the value of a position, and let
each player pick the move that maximises the value *for them*. It also tells you the answer is
deterministic — there is no probability, no randomness, no "what if the opponent blunders".

### The two players are completely symmetric

Neither player has a different move set, a different scoring rule, or different information.
The game on `nums[i..j]` looks **exactly the same** to whoever is about to move. That symmetry
is the reason the "whose turn is it" flag can be deleted from the state — not by ignoring it,
but by defining the value function **from the mover's point of view**, which is precisely what
the flag was tracking. Any time both players in a game are interchangeable, look for this.

### The total is a constant

`player_one + player_two = sum(nums)`, always. So the two scores are not independent — knowing
one determines the other. Carrying both is redundant, and carrying their **difference** is
enough to answer the question, because `player_one >= player_two` is exactly
`player_one - player_two >= 0`. This is the definition of a **zero-sum** game, and it is what
lets one number per state replace a pair.

### The score accumulated so far does not affect future play

The best move on `nums[i..j]` does not depend on what anyone banked earlier — the remaining
game is completely independent of history. So "score so far" is not part of the state; it is a
value you add *outside* the recursion. Candidates who thread running scores through the
recursion end up with an unmemoizable function, and that is the usual reason a correct
brute force fails to become a correct DP.

### Greedy fails on the shipped example

`[1, 5, 233, 7]` is not decoration — it exists to stop you from proposing "take the bigger
end". When a problem statement includes an example whose whole point is that the obvious
heuristic loses, take the hint: you need search, and therefore you need memoisation.

---

# 5. Brute-Force Approach

## Intuition

Play the game out. At a state `nums[i..j]` the mover has exactly two options. Try both, let the
recursion tell you how the rest of the game goes, and pick whichever leaves the mover better
off. To compare the options you need each player's actual totals, so return **both scores**:
the total for whoever is about to move, and the total for the other player.

The mental model to keep straight is the swap: when I take `nums[i]`, the opponent becomes the
mover on `nums[i+1..j]`, so the recursive call's *first* component is the opponent's total and
its *second* component is mine.

## Algorithm

1. Define `play(i, j)` returning `(mover_total, other_total)` for the subarray `nums[i..j]`
   under optimal play.
2. Base case: if `i > j` the subarray is empty, so return `(0, 0)`.
3. Option A — take the left end. Call `play(i + 1, j)`, which returns `(opponent, mine)` from
   the *opponent's* perspective since they move next. My total for this option is
   `nums[i] + mine`.
4. Option B — take the right end. Call `play(i, j - 1)` and likewise my total is
   `nums[j] + mine`.
5. The mover maximises their own total: pick the larger, and return it paired with the
   corresponding opponent total.
6. Call `play(0, n - 1)` to get player 1's and player 2's totals, and return
   `player_one >= player_two`.

## Python Code

```python
from typing import List, Tuple


class SolutionBruteForce:
    def predictTheWinner(self, nums: List[int]) -> bool:
        def play(i: int, j: int) -> Tuple[int, int]:
            """Both scores for the subarray nums[i..j] under optimal play:
            (total for the player about to move, total for the other player)."""
            if i > j:
                return (0, 0)

            # Take the left end; the opponent then moves on nums[i+1..j].
            opponent_after_left, mine_after_left = play(i + 1, j)
            take_left = nums[i] + mine_after_left

            # Take the right end; the opponent then moves on nums[i..j-1].
            opponent_after_right, mine_after_right = play(i, j - 1)
            take_right = nums[j] + mine_after_right

            # The mover maximises their own total.
            if take_left >= take_right:
                return (take_left, opponent_after_left)
            return (take_right, opponent_after_right)

        player_one, player_two = play(0, len(nums) - 1)
        return player_one >= player_two
```

## Time Complexity

**O(2ⁿ).** Let `N(L)` be the number of calls made for a subarray of length `L`. Each call makes
two recursive calls, each on a subarray one shorter, so `N(L) = 1 + 2·N(L-1)` with `N(0) = 1`.
Solving gives `N(L) = 2^(L+1) - 1`. At `n = 20` that is exactly **2,097,151 calls** — a number
I measured rather than estimated, and it matches the closed form exactly. Each call does O(1)
work plus a tuple allocation.

## Space Complexity

**O(n)** for the recursion stack: the depth is exactly `n + 1`, since every call shrinks the
subarray by one and the base case is the empty interval. No table is allocated. With `n <= 20`
the stack is nowhere near CPython's default limit.

## Why This Approach Is Too Slow / Not Ideal

Here is the honest version, because it matters for how you present this in an interview: at
`n = 20` this **does finish** — about 0.3 seconds locally. So "too slow" is not quite the
objection. The objection is **redundancy**, and it is enormous and easy to quantify.

The function's behaviour depends only on `(i, j)`. The number of distinct `(i, j)` pairs it can
ever be called with is `n(n+1)/2 = 210` non-empty intervals plus `n + 1 = 21` empty ones —
**231 distinct states**. It makes **2,097,151 calls**. That is roughly **9,000 recomputations
of every single state**.

The concrete duplication is easy to point at: `play(1, 18)` is reached both by "take index 0,
then take index 19" and by "take index 19, then take index 0". Those are different move
*orders* leading to the identical remaining game, and the recursion has no idea they are the
same, so it explores the whole subtree twice — and this doubling compounds at every level.
That is precisely why the count is `2^n` while the state count is only `n²`.

The second, subtler problem is the shape of the return value. Carrying a **pair** of scores
makes the function look history-dependent even though it is not, and it obscures the fact that
the two components always sum to `sum(nums[i..j])`. As long as you are returning two numbers,
you will not see that one number suffices.

And the moment the interviewer says "what if `n` were 60?", `2^61` ends the conversation while
`60²= 3600` does not.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Whole subgames, thousands of times each. The measured numbers: 2,097,151 calls across 231
distinct `(i, j)` states at `n = 20`.

The mechanism is *move-order collapse*. Different sequences of moves reach the same interval:
after two turns, "left then right" and "right then left" both leave `nums[i+1..j-1]`. The game
tree keeps them as separate branches; the game *state* does not distinguish them. Every level
of the tree doubles while the set of reachable intervals grows only linearly, so the ratio
between "paths explored" and "states that exist" blows up exponentially.

There is a second kind of waste that is easy to miss: the brute force computes **two numbers**
per state when the two are linearly dependent (`mover + other = sum(nums[i..j])`), and it
implicitly tracks whose turn it is via the recursion's own structure. So the state is
over-specified as well as over-visited.

## What information do I wish I had?

Three wishes, and they peel off in order.

> **Wish 1:** "When I reach an interval I have already solved, I want the answer instantly
> instead of replaying the subgame."

That is memoisation, and it alone takes `2^n` down to `O(n²)`. If the interview ended here you
would have a correct, accepted solution. But it leaves the *shape* of the state ugly, so keep
going.

> **Wish 2:** "I do not want to carry two numbers per state."

Why do I currently need two? Because to evaluate my option I must know what the opponent's
optimal play yields *me*, not just what it yields *them*. But the two are tied together: they
sum to the interval's total. So one number plus a prefix-sum lookup would do — and if I choose
the right one number, I do not even need the prefix sums. The right choice is the
**difference**: `d(i, j) = (mover's score) − (other player's score)` on `nums[i..j]`.

> **Wish 3:** "I do not want a 'whose turn is it' dimension in my table."

And here is the payoff, which is the real insight of this problem. The subgame on `nums[i..j]`
is **identical for both players** — same moves, same rules, same information. So the value of
that subgame *to the person about to move* is one number that does not depend on **who** that
person is. Defining `d` from the mover's perspective is not a trick that hides the turn
information; it is the observation that the turn information was never anything more than "the
perspective we are measuring from", and a perspective is not a state.

That gives the recurrence. Suppose the mover takes `nums[i]`. They gain `nums[i]`. Then the
game continues on `nums[i+1..j]` — but with the **roles swapped**: our mover is now the
*other* player there. The subgame's value `d(i+1, j)` is measured from the new mover's side, so
from our original mover's side the same quantity is its **negation**. Hence:

```
d(i, j) = max( nums[i] - d(i+1, j),      # take the left end
               nums[j] - d(i, j-1) )     # take the right end
d(i, i) = nums[i]
```

The minus sign *is* the turn swap. It is the whole "whose turn is it" dimension, compressed
into one character.

Notice also what happened to the `min` half of minimax. A textbook minimax alternates `max`
and `min` levels, which is where the turn flag usually lives. Here both levels are `max`,
because minimising the opponent's advantage is the same as maximising its negation. One
formula, one table, no parity bookkeeping.

## What data structure or technique provides that?

**Interval DP**: a 2-D table `dp[i][j]` over `0 <= i <= j < n`, filled in order of increasing
interval length so that `dp[i+1][j]` and `dp[i][j-1]` — both strictly shorter — are already
known when `dp[i][j]` is computed. That ordering requirement is why the outer loop is over
`length` rather than over `i` or `j`: neither a plain row-major nor a plain column-major sweep
guarantees both dependencies are ready.

The answer is then `dp[0][n-1] >= 0`, since `dp[0][n-1]` is player 1's score minus player 2's,
and player 1 wins on a tie.

## What complexity does that remove?

Time drops from **O(2ⁿ) to O(n²)**: `n(n+1)/2 = 210` states at `n = 20`, each computed with two
subtractions and a `max`. Measured against the brute force's 2,097,151 calls, that is a factor
of roughly **10,000** — and the gap widens without bound as `n` grows.

Space goes from O(n) stack to **O(n²)** for the table — a genuine cost, but 400 integers at the
maximum constraint. Section 21 shows how to get it back down to O(n) with a rolling row.

The subtler win is conceptual: the state went from `(i, j, turn, my_score, their_score)` to
`(i, j)`. Three of the five components turned out to be either derivable (`their_score`),
irrelevant to future play (`my_score`), or a matter of perspective rather than state (`turn`).
That reduction — not the memo table — is what the interviewer is actually testing.

---

# 7. Optimal Approach

## Core Idea

Define one number per interval: `dp[i][j]` is the **best score difference the player about to
move can guarantee** on `nums[i..j]`, i.e. their final score minus the other player's, counting
only the points still on the table. A single element gives the mover that element and the
opponent nothing, so `dp[i][i] = nums[i]`. For longer intervals the mover picks the end that
maximises `their immediate gain minus whatever the opponent can then guarantee`, where the
opponent's guarantee is negated because it is measured from the other side of the table. Fill
the table by increasing interval length; the answer is `dp[0][n-1] >= 0`.

## Why This Works

Because the game is zero-sum with a fixed total, a difference is a complete summary of a
subgame: from `dp[i][j]` and `sum(nums[i..j])` you can recover both players' scores exactly, so
nothing is lost by storing one number instead of two. And because both players face identical
rules, one function serves both — the sign flip converts the opponent's optimum into our cost
without needing a separate "min" case or a turn flag.

The `max` is legitimate for both players for the same reason: whoever is to move on
`nums[i..j]` faces exactly the two options in the recurrence and wants the larger value of
"points I take now, minus what the other side then guarantees against me".

## Invariant

**When the algorithm is about to compute `dp[i][j]`, every entry `dp[a][b]` with
`b - a < j - i` is already final and equals the optimal score difference, from the mover's
point of view, of the game played on `nums[a..b]`.**

The `length`-ordered loops establish exactly this: the base case fills all intervals of length
1, and the pass for `length = L` reads only `dp[i+1][j]` and `dp[i][j-1]`, both of which have
length `L - 1` and were therefore filled in the previous pass.

A second invariant worth stating because it is what makes the difference framing sound:
**`dp[i][j]` is measured relative to whoever moves on `nums[i..j]`, never relative to player 1
specifically.** The identity of that player alternates as intervals shrink, which is precisely
why the recurrence negates the sub-result rather than adding it. `dp[0][n-1]` is the one entry
where the mover *is* player 1, which is why the final comparison is against player 1's
perspective with no sign correction.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(nums)`. Allocate an `n × n` table `dp` of zeros. Only the upper triangle
   (`i <= j`) is ever used.
2. Base case: for every `i`, set `dp[i][i] = nums[i]` — with one element left, the mover takes
   it and the opponent scores nothing from this interval, so the difference is `nums[i]`.
3. For `length` from `2` to `n` inclusive:
4. &nbsp;&nbsp;For `i` from `0` to `n - length`:
5. &nbsp;&nbsp;&nbsp;&nbsp;Let `j = i + length - 1` — the right end of the interval of this
   length starting at `i`.
6. &nbsp;&nbsp;&nbsp;&nbsp;Compute `take_left = nums[i] - dp[i + 1][j]`: gain `nums[i]`, then
   concede whatever the opponent guarantees on the rest, which is why it is subtracted.
7. &nbsp;&nbsp;&nbsp;&nbsp;Compute `take_right = nums[j] - dp[i][j - 1]` symmetrically.
8. &nbsp;&nbsp;&nbsp;&nbsp;Set `dp[i][j] = max(take_left, take_right)`.
9. Return `dp[0][n - 1] >= 0`. The `>=` encodes "ties go to player 1".

The loop over `length` — not over `i` or `j` — is the ordering that makes step 6 and step 7
read already-final entries. Say that out loud while writing it.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def predictTheWinner(self, nums: List[int]) -> bool:
        n = len(nums)

        # dp[i][j] = (score of the player to move) - (score of the other player)
        #            on nums[i..j], both playing optimally.
        dp = [[0] * n for _ in range(n)]

        for i in range(n):
            dp[i][i] = nums[i]      # one element left: the mover takes it, opponent gets nothing

        # Grow by subarray length so both smaller subproblems are already filled.
        for length in range(2, n + 1):
            for i in range(n - length + 1):
                j = i + length - 1
                take_left = nums[i] - dp[i + 1][j]
                take_right = nums[j] - dp[i][j - 1]
                dp[i][j] = max(take_left, take_right)

        return dp[0][n - 1] >= 0
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n²).** The table has one entry per interval `i <= j`, which is `n(n+1)/2` entries. The base
loop fills `n` of them in O(1) each. The `length` loop runs from `2` to `n`, and for a given
`length` the inner loop runs `n - length + 1` times, so the total number of inner iterations is
`(n-1) + (n-2) + … + 1 = n(n-1)/2`. Each iteration does two array reads, two subtractions, one
`max` and one write — all O(1) with no allocation. Total work is `Θ(n²)`, and at `n = 20` that
is `190` inner iterations plus `20` base cases: **210 computed entries**, versus 2,097,151
recursive calls for the brute force.

No sorting, no hashing, no amortization — every bound here is worst-case and exact.

## Space Complexity

**O(n²)** for the table: `n²` integers, of which only the upper triangle is used. At `n = 20`
that is 400 Python ints, which is nothing. There is no recursion, so no stack cost.

This is reducible to **O(n)** by keeping a single rolling row — see section 21. The 2-D version
is the one to write first because the indices are self-documenting and it is far easier to
debug by printing the table.

---

# 11. Why Is This Optimal?

This is the **standard interview-optimal** solution, and I want to be precise about what that
does and does not claim.

**The DP itself cannot be improved within its own framing.** Every one of the `n(n+1)/2`
intervals is reachable by some sequence of moves and each contributes to `dp[0][n-1]` through
the recurrence, so any algorithm that computes the exact optimal margin by this decomposition
must evaluate all of them. Each is evaluated once at O(1) cost, so the DP is optimal for what
it computes.

**But the *decision* problem is not known to require Ω(n²), and there is a real shortcut.**
When `n` is **even**, player 1 can always win or tie, so the answer is unconditionally `True`
in O(1). The argument is a parity strategy: colour the indices even and odd. With `n` even,
the two ends of the full array have different parities, so player 1 can take from whichever
colour class they prefer. After player 1 removes an end, the remaining interval has odd length
and **both of its ends have the same parity** — the other colour — so player 2 is forced into
that class. That restores an even-length interval with mixed ends for player 1's next turn.
Repeating, player 1 collects exactly all even-indexed elements or exactly all odd-indexed
elements, whichever they committed to. Since `max(A, B) >= (A + B) / 2` for any two numbers,
player 1 secures at least half the total and therefore never loses. (This argument uses no
assumption about signs, so it holds even outside this problem's non-negative constraints.)

So the honest statement is: **for even `n` the answer is O(1); for odd `n` no sub-quadratic
algorithm is known, and no lower bound above the trivial Ω(n) is known either.** The verify
script for this problem checks the even-length property on 400 random arrays as an independent
cross-check on the DP.

The tradeoff to name: the DP computes the exact **margin**, which the boolean question does not
require but every natural follow-up does. Shortcutting even `n` gains nothing at `n <= 20` and
loses the margin, so it belongs in the discussion, not in the submitted code.

---

# 12. Correctness Reasoning

**The base case is right.** With `i == j` the mover takes `nums[i]`, the array empties, and the
opponent scores nothing from this interval. The difference is `nums[i] - 0 = nums[i]`.

**The recurrence is right, by induction on interval length.** Assume `dp[a][b]` is correct for
every interval shorter than `nums[i..j]`. The mover has exactly two legal moves.

- Taking `nums[i]` banks `nums[i]` and leaves `nums[i+1..j]` with the opponent to move. By the
  induction hypothesis the opponent can guarantee a difference of `dp[i+1][j]` **in their own
  favour**. The same quantity, measured in our mover's favour, is `-dp[i+1][j]`. So this move
  yields a total difference of `nums[i] - dp[i+1][j]`.
- Taking `nums[j]` yields `nums[j] - dp[i][j-1]` by the identical argument.

The mover wants the larger difference and can freely choose, so `dp[i][j]` is the max of the
two. No third option exists — only the ends are removable — so the max is over a complete set
of moves.

**Why negation is exactly the right conversion.** For any completed play of the subgame,
`(opponent's points) - (our points)` and `(our points) - (opponent's points)` are negatives of
each other by definition. Optimal play maximises the first from the opponent's side, which is
the same as minimising the second, which is the same as our side maximising `-` that value.
The sign flip is an identity, not an approximation, so no information about the alternation of
turns is lost.

**The fill order satisfies every dependency.** `dp[i][j]` depends on `dp[i+1][j]` and
`dp[i][j-1]`, both of length `(j - i)`, i.e. exactly one shorter. The `length` loop completes
all intervals of length `L - 1` before starting any of length `L`, so both reads hit final
values. Neither a row-major nor a column-major sweep has this property, which is why the loop
is written over lengths.

**The final answer is read from the right perspective.** `dp[0][n-1]` is the difference for the
mover on the full array, and that mover is player 1 by definition. So `dp[0][n-1] >= 0` says
player 1's score minus player 2's is non-negative, i.e. player 1 wins or ties — and the problem
awards ties to player 1, so `>=` and not `>` is correct.

**The score history is correctly excluded from the state.** Points already banked cannot change
which future moves are available or what they are worth; the remaining game on `nums[i..j]`
depends only on `i` and `j`. This is what makes the function memoizable at all, and it is the
step that a running-score recursion silently breaks.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single element (`n = 1`) | `[5]` → `True` | The `length` loop never runs, so code that only reads `dp` after the loop, or that starts `length` at 1 and indexes `dp[i+1][j]` out of range | Base case sets `dp[0][0] = 5`; the `length` loop body simply does not execute, and `dp[0][0] >= 0` is returned |
| Exact tie | `[2, 2]`, `[1, 1, 1, 1]` → `True` | Writing `> 0` instead of `>= 0` and reporting a loss on every symmetric input | `dp[0][n-1] == 0` and the comparison is `>=` |
| All zeros | `[0, 0, 0]` → `True` | Same `>` vs `>=` bug, plus any code that treats `0` as "no value" | Every difference is `0`, and `0 >= 0` is `True` |
| Greedy trap | `[1, 5, 233, 7]` → `True` | Taking the larger end each turn returns `False` (12 vs 234) | The DP evaluates both branches at every interval; `dp[0][3] = 222` |
| Player 1 genuinely loses | `[1, 5, 2]` → `False` | A solution that always returns `True`, or one that forgets to negate the sub-result | `dp[0][2] = max(1 - 3, 2 - 4) = -2 < 0` |
| Even length is always a win | `[1, 5, 233, 7]`, any even `n` | Nothing breaks — but a "counterexample" you think you found on an even-length array is always your bug, not the algorithm's | Cross-checked as a property on 400 random even-length arrays in the verify script |
| Maximum magnitudes | `[10**7] * 20` → `True` | 32-bit overflow in C++/Java (`2 × 10^8` is safe, but intermediate sums in a naive score-tracking version can surprise you) | Python ints are arbitrary precision; the difference formulation also keeps every intermediate bounded by the array total |
| Large value at an unreachable position | `[2, 9, 3]` → `False` | Assuming the biggest element decides the winner | The `9` is in the middle: whichever end player 1 takes, player 2 takes the `9`, and `dp[0][2] = -4` |

---

# 14. Dry Run the Optimal Solution

`nums = [1, 5, 233, 7]`, so `n = 4`.

Base case (`length = 1`): `dp[0][0] = 1`, `dp[1][1] = 5`, `dp[2][2] = 233`, `dp[3][3] = 7`.

| length | i | j | interval | `take_left = nums[i] - dp[i+1][j]` | `take_right = nums[j] - dp[i][j-1]` | `dp[i][j]` |
| -----: | - | - | -------- | --------------------------------: | ----------------------------------: | ---------: |
| 2 | 0 | 1 | `[1, 5]` | `1 - dp[1][1] = 1 - 5 = -4` | `5 - dp[0][0] = 5 - 1 = 4` | **4** |
| 2 | 1 | 2 | `[5, 233]` | `5 - dp[2][2] = 5 - 233 = -228` | `233 - dp[1][1] = 233 - 5 = 228` | **228** |
| 2 | 2 | 3 | `[233, 7]` | `233 - dp[3][3] = 233 - 7 = 226` | `7 - dp[2][2] = 7 - 233 = -226` | **226** |
| 3 | 0 | 2 | `[1, 5, 233]` | `1 - dp[1][2] = 1 - 228 = -227` | `233 - dp[0][1] = 233 - 4 = 229` | **229** |
| 3 | 1 | 3 | `[5, 233, 7]` | `5 - dp[2][3] = 5 - 226 = -221` | `7 - dp[1][2] = 7 - 228 = -221` | **−221** |
| 4 | 0 | 3 | `[1, 5, 233, 7]` | `1 - dp[1][3] = 1 - (-221) = 222` | `7 - dp[0][2] = 7 - 229 = -222` | **222** |

`dp[0][3] = 222 >= 0` → **`True`**.

Two things to read off this table. First, the winning first move is `take_left` — taking the
`1`, the *smaller* end — which is exactly why greedy fails. Second, `222 = 234 - 12` matches
the official explanation's scores, confirming the difference really is the margin and not some
abstract quantity.

The `dp[1][3] = -221` row is worth a second look: on `[5, 233, 7]` the mover **loses** by 221
however they play, because either end they take hands the `233` to the opponent. That is the
sub-position player 1 forces player 2 into by opening with the `1`.

---

# 15. How I Would Explain This While Coding

> "The state is just the interval that's left, `nums[i..j]`, because you can only take from the
> ends. What I don't want in my state is whose turn it is, and I can get rid of that by
> changing what I store.
>
> Instead of storing 'how much does player 1 get', I'll store `dp[i][j]` = how far ahead the
> player who is *about to move* can end up, on that interval. That's a single number, and it
> doesn't depend on which of the two humans is moving, because the game looks identical to
> both of them. Both players face the same rules, so one function covers both.
>
> Then the recurrence writes itself. If I take the left element I gain `nums[i]`, and then the
> other player is the mover on `nums[i+1..j]`. `dp[i+1][j]` is how far ahead *they* end up, so
> from my side that's minus that. Same for the right end. I take the max of the two, because
> I'm choosing. And notice there's no `min` anywhere — the minus sign already handles the
> alternation. That's the whole trick.
>
> Base case: a single element, the mover takes it, so the difference is `nums[i]`.
>
> Fill order matters. `dp[i][j]` needs `dp[i+1][j]` and `dp[i][j-1]`, which are both one
> shorter, so I loop over interval length from 2 up to n, not over `i` or `j` — a plain
> row-major sweep wouldn't have both ready.
>
> At the end, `dp[0][n-1]` is the margin for the mover on the whole array, and that mover is
> player 1, so I return `dp[0][n-1] >= 0`. Greater-or-equal, because ties go to player 1.
>
> That's `n(n+1)/2` states at O(1) each, so O(n²) time and O(n²) space — and I can drop the
> space to O(n) with a rolling row if you want."

---

# 16. How I Should Code It in an Interview

1. Write the state's meaning as a comment **before** you write the loops:
   `dp[i][j] = mover's score - other player's score on nums[i..j]`. If you cannot write that
   sentence, you are not ready to write the recurrence.
2. `dp = [[0] * n for _ in range(n)]`. Say why the list comprehension and not `[[0] * n] * n`
   — the latter aliases the same row `n` times and silently corrupts everything.
3. Base case loop `dp[i][i] = nums[i]` first, so the table is never read before it is written.
4. `for length in range(2, n + 1)` then `for i in range(n - length + 1)` then
   `j = i + length - 1`. Derive that upper bound out loud: `j <= n - 1` means
   `i + length - 1 <= n - 1`, so `i <= n - length`, so `range(n - length + 1)`.
5. Two named locals `take_left` and `take_right`, then `dp[i][j] = max(...)`. Naming them makes
   the narration trivial and stops you from writing the subtraction backwards.
6. `return dp[0][n - 1] >= 0`.

The order-of-operations traps that actually break submissions here:

> **Subtract the sub-result; do not add it.** `nums[i] + dp[i+1][j]` is the single most common
> error, and it corresponds to forgetting that the sub-result is measured from the *opponent's*
> side of the table. If you find yourself wanting a `min` branch or a `turn` parameter, that is
> the same bug wearing a different hat.

> **Loop over `length`, not over `i` or `j`.** Writing `for i in range(n)` / `for j in
> range(i+1, n)` reads `dp[i+1][j]`, which for that ordering has not been computed yet — it
> silently uses `0` and returns wrong answers on inputs of length 3 or more. This is the bug
> that produces "it works on my two-element test".

> **Fill the diagonal before the length loop.** `dp[i][i]` is read by every length-2 cell.

> **Use `>=`, not `>`.** `[1, 1]` and `[0]` fail immediately with `>`.

> **Do not thread running scores through the recursion.** `play(i, j, my_score, their_score)`
> is correct but has an unbounded state space and cannot be memoized. Points already banked
> never affect future play; keep them out of the state.

> **Do not use `[[0] * n] * n`.** Every row is the same list object; writing `dp[0][0]` writes
> all of `dp[i][0]`.

If you are short on time, write the memoized recursion from section 21 instead — it is fewer
lines, it has no fill-order trap, and at `n <= 20` the recursion depth is trivially safe. Then
say you would convert it to the bottom-up table to drop the stack and the hashing overhead.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 5, 2]
Expected: False
The canonical loss. Catches any solution that always returns True, and catches adding the
sub-result instead of subtracting it (that bug returns True here).
```

```text
nums = [1, 5, 233, 7]
Expected: True
The greedy trap: the winning first move takes the SMALLER end. Catches "take the bigger end"
heuristics, and the margin dp[0][3] = 222 should equal 234 - 12 from the official explanation.
```

```text
nums = [1, 1]
Expected: True
Exact tie. Catches `> 0` instead of `>= 0` — a one-character bug that no asymmetric test finds.
```

```text
nums = [5]
Expected: True
Minimum input size. Catches a `length` loop that starts at 1 and indexes dp[i+1][j] off the
end, and catches any code that assumes at least two elements exist.
```

```text
nums = [0, 0, 0, 0]
Expected: True
All zeros, even length. Catches the `>` bug again in a different shape, and catches any code
that treats a 0 value as "absent".
```

```text
Any random array of EVEN length, e.g. [3, 9, 1, 2]
Expected: True, always
A property test, not a point test: player 1 can pre-commit to all even indices or all odd
indices, so even-length inputs can never return False. If yours returns False on any
even-length array, the bug is yours.
```

---

# 18. Common Interview Mistakes

- **Adding the sub-result instead of subtracting it.** The recurrence is
  `nums[i] - dp[i+1][j]`. Adding it models a game where both players are on the same team.
- **Keeping a `turn` parameter after switching to differences.** If you have `dp[i][j][turn]`
  *and* you are storing a difference, one of the two is redundant — usually a sign that the
  perspective argument has not fully landed. The table doubles for nothing and the two halves
  are exact negatives of each other.
- **Threading accumulated scores into the recursion**, producing a function whose state
  includes two unbounded integers and therefore cannot be memoized. This is the most common
  reason a correct brute force fails to become a DP.
- **Sweeping the table row-major or column-major** so that `dp[i+1][j]` is read before it is
  written. The failure is silent — zeros are read, and the answer is plausible but wrong.
- **Using `>` instead of `>=`**, losing every tie.
- **Believing greedy works** because it happens to be right on `[1, 2, 3]` and `[1, 100]`. It
  is right on many inputs, which is exactly what makes it dangerous.
- **Writing `[[0] * n] * n`**, aliasing all rows to one list.
- **Reaching for bitmask DP** because `n <= 20`. The state is an interval, not a subset;
  `2^n` states is 5000× more than `n²` and the extra states are unreachable.
- **Claiming the brute force is "too slow" without checking.** At `n = 20` it runs in about
  0.3 seconds. The correct objection is that it recomputes 231 distinct states two million
  times, and that it dies instantly if `n` grows. Saying the accurate thing is better than
  saying the expected thing.
- **Not defining "optimally" before coding.** If you do not state that both players maximise
  their own score — equivalently the margin — your recurrence has no justification, and an
  interviewer can legitimately ask why `max` is correct for the second player too.

---

# 19. Pattern Recognition

## Main Pattern

**Interval DP on a zero-sum game, stored as a score difference.** State is the surviving
interval `[i, j]`; value is the best margin for whoever moves there; the recurrence negates
the sub-result to swap perspectives; the table is filled by increasing interval length.

## What clues should make me think of it?

- **Moves only remove from the ends** of a sequence. That is the tell for an interval state
  rather than a subset state, and it is what makes the problem polynomial.
- **"Both players play optimally"** plus **two symmetric players** — same moves, same rules,
  same information. Symmetry is what licenses one value function for both sides.
- **The total is fixed** and split between the players, so scores are not independent. That is
  what makes a *difference* a lossless summary and lets one number replace a pair.
- The naive recursion has **more paths than states** because different move orders reach the
  same position — the standard trigger for memoisation.
- The question asked is a **comparison** (`>=`) rather than an exact score, which is another
  hint that a relative quantity is enough.

## When should I NOT use this pattern?

- When moves can remove elements **from the middle**. The state becomes a subset and you are in
  `2^n` territory — bitmask DP if `n` is small, or nothing.
- When the game is **not zero-sum** — if players score from different sources, or a move can
  create or destroy points, the difference is no longer a complete summary and you must carry
  both scores (or the state of whatever creates the asymmetry).
- When the players are **asymmetric** — different move sets, different objectives, hidden
  information. The single value function collapses and you genuinely need `min`/`max` levels
  and a turn dimension.
- When there is **randomness**. Then you want expectiminimax, and `max` over the opponent's
  choices becomes an expectation over outcomes.
- When you need the **actual sequence of moves** rather than the value. You then have to store
  or re-derive the argmax at each cell, which the compact difference table discards.

## Related pattern

**Stone Game** (LeetCode 877) is literally this problem with the extra promise that `n` is even
and the total is odd — which by the parity argument in section 11 makes the answer
unconditionally `True`, so the "clever" one-line solution there is a special case of the fact
proved here rather than a trick. *Stone Game II / III / IV* keep the interval-DP skeleton and
vary the move rule, so the difference-not-two-scores idea transfers directly. Outside game
theory, the same interval-DP shape — grow by length, read two shorter intervals — drives
*Burst Balloons*, *Longest Palindromic Subsequence*, *Minimum Cost to Cut a Stick*, and
*Matrix Chain Multiplication*. If you can recognise "state is a contiguous range, fill by
length", you have most of that family.

---

# 20. Interview Follow-Ups

**"Return the actual margin, not just who wins."**
Free — it is `dp[0][n-1]`. And player 1's score is `(sum(nums) + dp[0][n-1]) / 2`, since the two
scores sum to the total and differ by `dp[0][n-1]`. Nice way to demonstrate that the difference
really is a lossless encoding of both scores.

**"Return the winning first move, or the whole optimal line of play."**
Store the argmax alongside each cell (or recompute it by comparing `nums[i] - dp[i+1][j]`
against `nums[j] - dp[i][j-1]` at replay time — no extra memory needed) and walk from
`(0, n-1)` inward, alternating players. O(n) to reconstruct after the O(n²) fill.

**"Reduce the space."**
O(n) with a single rolling row — see section 21.

**"What if `n` were 10^5?"**
O(n²) is 10¹⁰ and dies. Say so plainly. For even `n` the answer is still `True` in O(1) by the
parity strategy; for odd `n` there is no known sub-quadratic algorithm, so you would have to
ask what additional structure the input has.

**"What if ties went to player 2?"**
Change `>=` to `>`. Nothing else moves — the DP already computes the exact margin.

**"What if a player could also choose to skip a turn?"**
Add a third option `-dp[i][j]` to the max... which is self-referential and therefore not a
valid interval DP. That is a good thing to notice out loud: skipping does not shrink the state,
so the DAG of subproblems gains a cycle and the recurrence stops being well-founded. You would
need a different formulation (or the rule needs a bound on consecutive skips, which becomes an
extra state dimension).

**"What if there were three players?"**
The zero-sum difference trick breaks — with three scores, one difference is not a complete
summary, and "maximise my score" is no longer equivalent to "minimise everyone else's". You
need a vector of scores per state and a max over the mover's own component, which is larger but
still O(n²) states for the interval version.

**"Prove that even-length arrays are always a win for player 1."**
The parity-class argument in section 11: player 1 pre-commits to all even indices or all odd
indices, whichever sums higher, and the end-removal rule guarantees they can always follow
through. `max(A, B) >= (A + B) / 2` finishes it.

---

# 21. Alternative Optimal Approach

**Top-down memoized recursion on the same difference function.**

This is the version most people can derive under pressure, because it is a direct transcription
of the recurrence with no fill-order reasoning at all.

```python
from functools import lru_cache
from typing import List


class SolutionMemo:
    def predictTheWinner(self, nums: List[int]) -> bool:
        @lru_cache(maxsize=None)
        def best_difference(i: int, j: int) -> int:
            """Best achievable (mover's score - opponent's score) on nums[i..j]."""
            if i == j:
                return nums[i]
            return max(nums[i] - best_difference(i + 1, j),
                       nums[j] - best_difference(i, j - 1))

        answer = best_difference(0, len(nums) - 1) >= 0
        best_difference.cache_clear()       # the closure captures nums; don't leak it
        return answer
```

- Time: **O(n²)** — each of the `n(n+1)/2` states is computed once; cache hits are O(1).
- Space: **O(n²)** for the cache plus **O(n)** for the recursion stack (depth exactly `n`,
  trivially safe at `n <= 20`).
- Tradeoffs: shorter, no fill-order trap, and it only evaluates states that are actually
  reachable. Against it: dictionary hashing has a real constant factor, the stack is a
  liability if `n` ever grows, and defining the memoized function inside the method means the
  cache captures `nums` — hence the explicit `cache_clear()`, without which a long-lived
  `Solution` object keeps every previous input's array alive. That detail is worth mentioning;
  interviewers notice candidates who know why `lru_cache` on a closure can leak.

**Space-optimised bottom-up: one rolling row, O(n) space.**

`dp[i][j]` only ever reads `dp[i+1][j]` (the row below) and `dp[i][j-1]` (the same row, to the
left). So a single array suffices if rows are processed from `i = n-2` down to `0` and columns
left to right: at the moment `dp[j]` is written it still holds the old row's `dp[i+1][j]`, and
`dp[j-1]` was already refreshed to `dp[i][j-1]` earlier in this pass.

```python
from typing import List


class SolutionOneRow:
    def predictTheWinner(self, nums: List[int]) -> bool:
        n = len(nums)
        dp = nums[:]        # dp[j] currently holds dp[i][j] for the row i we are leaving

        for i in range(n - 2, -1, -1):
            dp[i] = nums[i]                 # dp[i][i]
            for j in range(i + 1, n):
                # dp[j] is still dp[i+1][j]; dp[j-1] was already updated to dp[i][j-1].
                dp[j] = max(nums[i] - dp[j], nums[j] - dp[j - 1])

        return dp[n - 1] >= 0
```

- Time: **O(n²)**, identical.
- Space: **O(n)** — one array of `n` integers.
- Tradeoff: the correctness now depends on an unwritten timing argument about which entries
  are stale and which are fresh, which is much harder to debug and much harder to narrate. At
  `n <= 20` the 2-D table costs 400 integers, so this buys nothing here. Know it as the answer
  to "reduce the space", and mention that the same
  "read one row below and one cell left → collapse to 1-D" reduction applies to most interval
  and grid DPs.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Interval DP on a zero-sum game, value stored as a score **difference**
**Brute Force:** Recurse on `(i, j)` returning both players' totals, trying both ends
**Brute Time:** O(2ⁿ) — exactly `2^(n+1) - 1` calls, i.e. 2,097,151 at `n = 20`
**Bottleneck:** Only **231** distinct `(i, j)` states exist, so every state is recomputed ~9,000
times; different move *orders* reach the same *position*
**Key Insight:** Both players face an identical game, and the two scores always sum to a
constant — so store one number, the margin **from the mover's point of view**. The turn
dimension was never state, only perspective, and swapping perspective is just a negation:
`dp[i][j] = max(nums[i] - dp[i+1][j], nums[j] - dp[i][j-1])`. The minus sign replaces the entire
`min` half of minimax
**Optimal Algorithm:** `dp[i][i] = nums[i]`; fill by increasing interval length; answer
`dp[0][n-1] >= 0`
**Optimal Time:** O(n²) — `n(n+1)/2` states, O(1) each
**Optimal Space:** O(n²) for the table, reducible to O(n) with a rolling row
**Invariant:** Before computing `dp[i][j]`, every strictly shorter interval is already final;
and every entry is measured relative to whoever moves on that interval, never to player 1
**Main Edge Case:** Exact ties return `True` (`>=`, not `>`), and `n = 1` must skip the length
loop entirely
**Main Coding Trap:** **Subtract** the sub-result, and loop over interval **length** so
`dp[i+1][j]` and `dp[i][j-1]` are already filled

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files,
no notebooks. Searching by problem title, by LeetCode slug (`predict-the-winner`), by the
normalised filename `046_predict_the_winner`, and by the method name `predictTheWinner` found
nothing to audit.

If an implementation appears here later, the five things to check it against are: (a) does the
recurrence **subtract** the sub-result rather than add it, (b) is the table filled by
increasing interval length (or memoized top-down, which sidesteps the ordering), (c) is the
final comparison `>= 0` rather than `> 0`, (d) does the state consist of `(i, j)` only — any
`turn` flag or accumulated score in the state is either redundant or a correctness bug waiting
to happen, and (e) does it return `True` on every even-length input, which the parity strategy
guarantees and which is the fastest way to spot a sign error.
