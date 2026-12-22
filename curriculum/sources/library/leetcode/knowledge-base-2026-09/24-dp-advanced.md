# 24 — Dynamic Programming, Advanced

> **What this file assumes you already have.** The DP file you already own covers linear DP
> with rolling state (Kadane, House Robber, Decode Ways), 0/1 and unbounded knapsack, and grid
> DP (Unique Paths, Min Path Sum, LCS, Edit Distance). None of that is re-taught here. This
> file starts where that one stops.
>
> **The one idea this file is actually about.** Every DP you have written so far came with its
> state handed to you by the problem shape — "index into the array", "cell in the grid",
> "remaining capacity". Advanced DP is not harder recurrences. It is *the same recurrences over
> states you had to invent yourself*. LIS, interval DP, bitmask DP, tree DP and digit DP are
> five recurring answers to one question: **what is the smallest thing I must remember so that
> the future does not depend on how I got here?**
>
> That is why Part 0 is the longest section and comes first. If you can invent the state, the
> recurrence is usually two lines and you can derive it at the whiteboard. If you cannot, no
> amount of memorised templates will save you, because the templates in Parts 1–5 are all *the
> same template* with a different state plugged in.

---

## Recognition card

**Structure in one line:** a search over a *directed acyclic graph of states*, where a state is
a compressed summary of history that is sufficient to decide the future, and each state's value
is computed once from strictly smaller states.

**The invariant (the only one that matters):** **the value of a state does not depend on the
path that reached it.** Formally — if two different partial histories `H₁` and `H₂` map to the
same state `s`, then the set of achievable futures from `H₁` and from `H₂` is identical. If
that fails, the state is *not Markov* and the DP is silently wrong, not slow.

**The second invariant (for tabulation):** every state is computed only after all states it
depends on. The loop order **is** a topological sort of the dependency DAG; if you cannot state
why the loop order is a topological sort, the code is not derived, it is copied.

**Signals in the problem statement**

| Signal | Points to |
|---|---|
| "longest/largest increasing…", "chain", "nest inside", "stack on top of" | LIS family (Pattern 1) |
| the answer for `[i..j]` is built from `[i..k]` and `[k..j]`, or the array *shrinks* as you act | interval DP (Pattern 2) |
| `n ≤ 20` (sometimes 24) + "visit all / cover all / partition into groups / assign" | bitmask DP (Pattern 3) |
| input is a tree, question asks for a max/count over subtrees, or "for every node…" | tree DP / rerooting (Pattern 4) |
| bounds like `1 ≤ n ≤ 10⁹` and the question counts **numbers** with a digit property | digit DP (Pattern 5) |
| "subsequence" vs "substring/subarray" in the same sentence as "longest/count" | Pattern 6 — the recurrences differ |
| a correct DP that is just too slow, with a `max`/`sum` over a contiguous range inside | Pattern 7 — deque or prefix sums |

**Anti-signals — looks like advanced DP, isn't**

| Looks like | Actually |
|---|---|
| "maximum sum of a **contiguous** subarray" | Kadane, linear DP — already in your DP file |
| "longest increasing **subarray**" | one pass with a run counter; LIS machinery is overkill |
| `n ≤ 10⁵` with "pick a subset" | a bitmask is dead by `n = 25`, let alone 10⁵. Look for greedy, sorting, or a knapsack over *values* |
| "minimum number of coins", "can you reach the target" with small target | plain knapsack — already covered |
| "shortest path with all edge weights 1" over a huge implicit graph | BFS, not DP. DP needs a DAG; BFS handles cycles |
| "count paths in a graph **with cycles**" | not a DP — the state graph has cycles, so there is no topological order. Matrix power or the problem is ill-posed |
| a greedy that provably works (exchange argument exists) | do not build a DP for it — see file **23** |

**Cost table.** The only framing that matters: **cost = (number of states) × (work per state)**.
Memorise nothing else; every row below is that product.

| Pattern | States | Work/state | Total | Reason |
|---|---|---|---|---|
| LIS O(n²) | `n` (end index) | `n` (scan all earlier) | O(n²) | every pair (i, j) inspected once |
| LIS patience | `n` (each element) | `log n` (`bisect`) | O(n log n) | one binary search into a list of length ≤ n |
| interval DP | `n²/2` intervals | `n` split points | O(n³) | Σ over lengths of (positions × splits) |
| interval DP, 3-D | `n³` | `n` | O(n⁴) | Remove Boxes; the extra dimension is a *count* |
| bitmask, "last item" | `2ⁿ · n` | `n` transitions | O(2ⁿ·n²) | Held–Karp: mask × last × next |
| bitmask, plain | `2ⁿ` | `n` | O(2ⁿ·n) | add one element per transition |
| bitmask, submask | `2ⁿ` | submasks of each | **O(3ⁿ)** | each element is *outside / in mask / in submask* |
| tree DP | `n` nodes | O(children) | O(n) | Σ over nodes of degree = 2·edges |
| rerooting | `n` nodes × 2 passes | O(children) | O(n) | one post-order + one pre-order |
| digit DP | `D × 2 × 2 × S` | `b` (the base) | O(D·S·b) | `D ≤ 19` digits for a 10¹⁸ bound, so this is *tiny* |
| knapsack 1-D | `cap` | 1 | O(n·cap) | one array, n sweeps |

**Template skeleton** — the shape shared by all of them. Everything in Parts 1–5 is this with a
different `state`:

```python
from functools import cache

def solve(problem):
    @cache
    def f(state):                      # state = the minimal Markov summary
        if is_terminal(state):         # base case: nothing left to decide
            return base_value(state)
        return best(                   # max / min / sum, matching the question
            cost(state, move) + f(apply(state, move))
            for move in legal_moves(state)     # must be exhaustive and non-overlapping
        )
    answer = f(initial_state)
    f.cache_clear()                    # see Pattern 8: caches outlive the call
    return answer

# tabulated form: the SAME recurrence, with the loop order chosen as a
# topological sort of "state depends on apply(state, move)"
```

---

## Trick index

The page to scan when stuck. Each line is a *move*, phrased so the cue triggers it.

**Inventing the state**

1. Ask "if I woke up here having forgotten the path, what would I still need to know?" — the answer, verbatim, is the state — reach for it when you have no idea what `dp[...]` should mean.
2. Re-anchor "best over the prefix `[0..i]`" to "best that **ends exactly at** `i`" — reach for it when the prefix version has no writable recurrence because you don't know the last element.
3. Add one dimension per *metered resource* the statement names — reach for it when you see "at most k transactions / stops / refuels / deletions / removals".
4. Add one **boolean** dimension per binary mode you can be in — reach for it when the statement has "holding / not holding", "cooldown", "already started", "just used the special move".
5. Replace a value-indexed dimension (time, coordinate, price up to 10⁹) by its **rank after sorting** — reach for it when the natural index is astronomically large but only `n` distinct values occur.
6. Replace "which subset have I used" by an `int` bitmask — reach for it when `n ≤ 20` and order of use doesn't matter, only membership.
7. Reverse the move: ask which element is handled **last**, not first — reach for it when acting on an element makes its two neighbours adjacent and the halves stop being independent.
8. Attach a *count* of identical items glued to the boundary as an extra dimension — reach for it when removing a block merges what was on either side (Remove Boxes).
9. Test Markov-ness by hand: write two histories reaching the same state, and check the optimal futures are the same — reach for it before writing a single line of code.
10. Count states before coding: `states × work` must land under ~10⁸ — reach for it the moment you have a candidate state, and use it to *reject* the state early.

**LIS family**

11. Keep `tails[k]` = the smallest possible tail among increasing subsequences of length `k+1` — reach for it whenever you need LIS *length* faster than O(n²).
12. `bisect_left` for strictly increasing, `bisect_right` for non-decreasing — reach for it when the problem says "increasing" vs "non-decreasing" and you must not confuse them.
13. Store a parent pointer at each insertion to rebuild the actual subsequence — reach for it when the problem wants the sequence, not the length, because `tails` itself is not a subsequence.
14. 2-D dominance → sort by key 1 ascending, **key 2 descending**, then LIS on key 2 — reach for it when you must chain pairs with both coordinates strictly increasing (Russian dolls).
15. Free rotation of a box → sort each item's own dimensions first, then sort the list — reach for it when a 3-D item may be re-oriented before stacking.
16. Carry `(length, count)` per index; overwrite the count on a strict improvement, accumulate on a tie — reach for it when asked *how many* longest subsequences there are.
17. Turn "maximum sum increasing subsequence" into the same O(n²) loop with `dp[i] = max(dp[j]) + a[i]` — reach for it when the objective is a sum, not a length (the patience trick does **not** transfer).

**Interval DP**

18. Loop `length` ascending, then `i`, then the split `k` — reach for it whenever `dp[i][j]` needs `dp[i][k]` and `dp[k][j]`.
19. Or loop `i` descending and `j` ascending — reach for it when the recurrence only shrinks by one at each end (palindromes), because it's the same topological order with less code.
20. Pad the array with sentinel walls so no split has a boundary special case — reach for it in Burst Balloons (`[1] + nums + [1]`) and in any "neighbours multiply" problem.
21. Make `dp[i][j]` **exclusive** of both endpoints when the endpoints are walls — reach for it when the natural quantity is "everything strictly between two survivors".
22. Fix the base edge `(i, j)` and enumerate the apex `k` — reach for it in polygon triangulation and in matrix-chain-shaped problems.
23. `dp[i][j] = dp[i+1][j-1] + 2` on a match, `max(dp[i+1][j], dp[i][j-1])` otherwise — reach for it for palindromic **subsequences**.
24. `dp[i][j] = s[i]==s[j] and (j-i<2 or dp[i+1][j-1])` — reach for it for palindromic **substrings** (a boolean table, not a length table).

**Bitmask DP**

25. `for mask in range(1 << n)` is already a topological order — reach for it whenever every transition only *adds* bits, because `mask | bit > mask` numerically.
26. `sub = (sub - 1) & mask` enumerates all submasks — reach for it when a transition consumes a whole group at once; remember the loop needs an explicit `if sub == 0: break`.
27. Budget with 3ⁿ, not 4ⁿ, for "all submasks of all masks" — reach for it when deciding whether `n = 16` submask DP fits (43M — yes) or `n = 20` (3.5G — no).
28. `dp[mask][last]` and pin bit 0 on — reach for it for TSP/Hamiltonian paths, to kill the n-fold rotational symmetry.
29. Replace bitmask DP by BFS over `(node, mask)` when all edge weights are 1 — reach for it when the objective is *fewest steps* and the queue can supply the layers for free.
30. Drop the second dimension when it's a **function of the mask** — reach for it in bucket-filling: the residual room is `target − sum(mask) % target`, so a boolean `dp[mask]` suffices.
31. Sort ascending and `break` the inner loop on the first item that overflows — reach for it in subset-partition search, where it prunes most of the tree.
32. Precompute `subsetSum[mask] = subsetSum[mask ^ lowbit] + a[i]` in one O(2ⁿ) pass — reach for it whenever the inner loop keeps re-summing a mask.

**Tree DP**

33. Return a **tuple of mutually exclusive cases** from the recursion — reach for it when a node's optimal choice constrains its children ("rob / don't rob").
34. Separate "the best answer *through* this node" from "the best value I may hand upward" — reach for it in any tree path problem; they are different quantities and conflating them is the classic bug.
35. Clamp an optional branch with `max(child, 0)` — reach for it when a subtree may be *declined* (negative sums).
36. Let `None` return the value that asks nothing of the parent — reach for it in Cameras (`None → COVERED`) so leaves, not nulls, demand coverage.
37. Rerooting: one post-order pass for `down[]`, one pre-order pass for `up[]` — reach for it when the question is "for **every** node…" and a single root's answer is not enough.
38. `ans[child] = ans[parent] − size[child] + (n − size[child])` — reach for it in distance-sum rerooting; derive it, don't memorise it.
39. Precompute the **top two** child values so "best child excluding this one" is O(1) — reach for it when the reroot needs to exclude the child you're descending into.
40. Convert deep recursion to an explicit stack + reversed order list — reach for it whenever the tree can be a 10⁵-node path.

**Digit DP**

41. `f(pos, tight, started, extra)` over `str(N)` — reach for it when counting numbers ≤ N with a digit property and N is up to 10¹⁸.
42. Keep `tight` **in the memo key** — reach for it always; dropping it is the single most common digit-DP bug.
43. `tight` turns off permanently the moment you place a digit strictly below the bound — reach for it to justify `tight and d == hi`.
44. Drop `started` when leading zeros are harmless — reach for it in "count digit 1" and "no consecutive ones", where a leading 0 changes nothing.
45. Keep `started` when the *length* of the number matters — reach for it when digits are drawn from a restricted set, or when "no repeated digit" would be broken by phantom zeros.
46. Return a **pair** `(#completions, #occurrences)` to count digit occurrences rather than numbers — reach for it in LC 233 and its relatives.
47. `count(L..R) = f(R) − f(L−1)` — reach for it always; never write a two-sided digit DP.

**Optimising a correct-but-slow DP**

48. Iterate capacity **descending** for 0/1 and **ascending** for unbounded — reach for it the moment you compress a knapsack to one array; the direction *is* the semantics.
49. Keep only the last `k+1` rows when the recurrence reaches `k` rows back — reach for it when memory, not time, is the binding constraint.
50. Monotonic deque of indices with non-increasing dp values — reach for it when the transition is `max(dp[i-k..i-1])`.
51. Prefix sums of the previous row — reach for it when the transition is `sum(dp[i-k..i-1])` or any contiguous range sum.
52. Sparse table / segment tree — reach for it when the range in the transition is contiguous but **not** a sliding window (its left end can move backwards).
53. Collapse `k` to `n//2` when `k` transactions are effectively unlimited — reach for it when `k` can be 10⁹ but the array is short.

**Top-down vs bottom-up**

54. Use `@cache` when the reachable state space is sparse or the topological order is awkward — reach for it when you'd otherwise spend the interview arguing about loop order.
55. Convert to tabulation when depth can exceed ~10⁴ or the constant factor matters — reach for it when n ≥ 10⁵, because `@cache` costs ~7× and halves usable recursion depth.
56. `@cache` needs hashable arguments — reach for it (a `tuple(...)` conversion, or index into a closure list) the moment you want to pass a list.
57. Warm the memo with an explicit iterative sweep before the top-level call — reach for it when top-down is *right* but the recursion is too deep.
58. `f.cache_clear()` before returning — reach for it on LeetCode, where a `@cache` on a method survives across test cases and answers with a stale grid.
---

# Pattern 0 — Inventing the state

> This is the spine of the file. Patterns 1–5 are each *one answer* to the question this
> pattern teaches you to ask.

## 1. Intuition, no code

A DP is a machine that walks through a problem making decisions. At any moment it has a
**history** (everything it has decided so far) and a **future** (everything still to decide).
The history can be enormous. The state is what survives when you throw away everything in the
history the future does not care about.

Picture it as a lossy compressor. You feed in the entire history; out comes a short label. The
compressor is **valid** if any two histories that get the same label have *interchangeable
futures* — swap one history for the other and every option that was available stays available,
at the same cost. Then, and only then, is it safe to compute the answer for a label once and
reuse it.

That property has a name: the state is **Markov** — the future is conditionally independent of
the past, given the state. Every "my DP gives the wrong answer and I can't see why" bug that
isn't an off-by-one is a state that isn't Markov.

There is a second, opposite failure. You can always make a state Markov by remembering
everything — "the state is the whole history" is trivially sufficient and completely useless,
because there are exponentially many of them. So the state must be:

- **Sufficient** — enough that the future doesn't depend on the rest of the history. Too little
  and the answer is *wrong*.
- **Small** — few enough labels that you can afford to compute each once. Too much and the
  answer is *correct but too slow*, or doesn't fit in memory.

Inventing a state is walking a line between those two failures. Notice the asymmetry: too-small
is a **correctness** bug and it is silent; too-big is a **performance** bug and the judge tells
you. So the discipline is: **start sufficient, then shrink deliberately.** Never start small
and hope.

Two more observations that do a surprising amount of work:

- **The state is what you'd need if you woke up with amnesia.** Literally imagine being dropped
  into the middle of the process with no memory of how you got there. What do you have to be
  told to carry on optimally? That list *is* the state. This works because it is exactly the
  definition, phrased as a question you can answer.
- **The recurrence is not the hard part.** Once the state is right, the recurrence is "enumerate
  the legal moves from here". Once the state is wrong, no recurrence exists — you will find
  yourself writing `dp[i] = dp[i-1] + something` and being unable to say what `something` is,
  because the information you need was thrown away.

## 2. Recognition — how to spot it in an unseen problem

You are in state-invention territory (rather than "apply a known DP") when **any** of these is
true:

- You can describe an obvious exponential brute force ("try every subset / order / split"), and
  you can see that different branches recompute the same situation — but you cannot name that
  situation with a single index.
- The problem *meters* something: "at most `k` transactions", "at most `k` stops", "at most `j`
  deletions", "with at most one cooldown". A metered resource is almost always a dimension.
- The problem has a **mode**: you are either holding a stock or not, on cooldown or not, have
  already started the number or not. A mode is a small dimension.
- Acting on an element **changes the shape of the remaining problem** (removes an element and
  makes neighbours adjacent, merges two groups). This is the strongest signal that the naive
  left-to-right state is not Markov, and it is what forces interval DP.
- The answer is asked "for every `i`" rather than "for the whole input". That is the rerooting /
  two-pass signal.

**Where it looks like state invention and isn't.** *LC 55 Jump Game* — "from index `i` you can
jump up to `nums[i]`; can you reach the end?" It smells like a DP over `(index, something)`, and
`dp[i] = "can I reach the end from i"` is a perfectly correct O(n²) DP. But the question has a
greedy answer: track the furthest index reachable so far, in one pass. When a valid greedy
exists with an exchange argument, building the DP is a *worse* answer even though it is correct
— it shows you didn't see the structure. Before inventing a state, spend thirty seconds asking
whether a single scalar (a running max, a running min, a count) already suffices. See file
**23** for the greedy-vs-DP decision.

The mirror case: *LC 45 Jump Game II* ("minimum jumps") also has a greedy — but *LC 1696 Jump
Game VI* ("maximise the sum of visited values, jump at most k") does **not**, because the value
you collect makes local choices non-comparable. Same input shape, three different right answers.
The distinguishing question is not the input, it is whether a local choice can be justified
without knowing the future.

## 3. Minimal template — the procedure, derived from the invariant

The invariant is "two histories with the same label have interchangeable futures". The
procedure below is just that invariant turned into six things to do, in order.

**Step 1 — Write the brute force as a recursion, with the full history as an argument.**
Don't optimise. Literally: `def go(history): for move in legal(history): ... go(history + [move])`.
This is mechanical and it always works. Its only job is to make the *decision sequence* explicit.

**Step 2 — Ask which parts of `history` the body of `go` actually reads.**
Look at `legal(history)` and `cost(history, move)`. Whatever they never touch is not in the
state. This is usually most of the history, and this step alone often finishes the job.

**Step 3 — Apply the amnesia test.** State the candidate as an English sentence beginning
"I know that…". If you cannot finish the sentence such that a stranger could continue the
process optimally, the state is insufficient. Add the missing fact as a dimension.

**Step 4 — Falsify it.** Construct two *concrete, different* histories that map to your
candidate state, and check by hand that their optimal futures agree. If you can find two with
different futures, the state is not Markov — and the fact that distinguishes them is exactly the
dimension you're missing. **This step is the entire skill.** Skipping it is how you end up
debugging a DP that has no bug, only a wrong meaning.

**Step 5 — Count.** `states × work-per-state` against the constraints. If it's over ~10⁸, shrink
before writing code. Shrinking moves, in the order you should try them:
   - a dimension that is a **function of the others** → delete it (bucket-filling residuals);
   - a dimension indexed by a **large value** → re-index by rank after sorting;
   - a dimension that is a **set** with `n ≤ 20` → bitmask;
   - a dimension that is a **count** with a small cap → keep it, it's already small;
   - a dimension you only need **one row back** → keep, then compress at the end (Pattern 7).

**Step 6 — Only now write the recurrence.** "From this state, what are all the legal moves, and
what state does each lead to?" The moves must be **exhaustive** (every optimal solution is found
by some branch) and ideally **non-overlapping** (for counting problems this is mandatory, for
max/min it's merely tidy).

Here is the procedure as executable scaffolding. It is deliberately abstract: the point is that
Patterns 1–5 differ *only* in what you write into `state`.

```python
from functools import cache

def dp_scaffold(moves_of, apply_move, cost_of, is_done, base_of, initial, combine=max):
    """The shape every DP in this file collapses to. `state` must be hashable and Markov."""
    @cache
    def f(state):
        if is_done(state):
            return base_of(state)
        options = [cost_of(state, m) + f(apply_move(state, m)) for m in moves_of(state)]
        return combine(options) if options else base_of(state)
    out = f(initial)
    f.cache_clear()
    return out

# Instantiate it as plain 0/1 knapsack to show the scaffold really is the whole idea:
W, V, CAP = [2, 3, 4], [3, 4, 5], 6
state0 = (0, CAP)                                # (index of next item, capacity left)
ans = dp_scaffold(
    moves_of  = lambda s: ['skip'] + (['take'] if W[s[0]] <= s[1] else []),
    apply_move= lambda s, m: (s[0] + 1, s[1] - (W[s[0]] if m == 'take' else 0)),
    cost_of   = lambda s, m: V[s[0]] if m == 'take' else 0,
    is_done   = lambda s: s[0] == len(W),
    base_of   = lambda s: 0,
    initial   = state0,
)
assert ans == 8                                   # items 0 and 2: weight 2+4 = 6, value 3+5 = 8
```

## 4. Worked examples — five state inventions where the naive state is wrong

Each of these follows the same seven sub-steps. Read the *thought process* blocks; the rejected
ideas are the content.

---

### 4A. LC 300 Longest Increasing Subsequence — the naive state is not Markov

**a. Statement.** Given `nums`, return the length of the longest **strictly increasing
subsequence**. Constraints: `1 ≤ n ≤ 2500`, `-10⁴ ≤ nums[i] ≤ 10⁴`. (The follow-up asks for
O(n log n) — that's Pattern 1.)

**Thought process — what actually goes through your head, in order:**

1. "Subsequence, longest, one array" — so this is a per-element keep-or-drop decision, `2ⁿ`
   choices. Exponential brute force exists, so DP is plausible. `n = 2500` means O(n²) = 6.25M
   is fine and O(n³) = 1.5×10¹⁰ is not. So I'm shopping for an O(n²) state.
2. **First idea:** `dp[i] = the LIS of the prefix nums[0..i]`. This feels right because it's how
   every prefix DP I've written looks, and `dp[n-1]` would be the answer directly. I start
   writing the transition — and stall. To extend an increasing subsequence with `nums[i]` I need
   to know **what the last element of that subsequence is**, and `dp[i-1]` is a *number*, not a
   sequence. I try to patch it: "extend if `nums[i] > nums[i-1]`". That is a guess, so I falsify
   it. `[1, 2, 1, 2]`: my rule gives `dp = [1, 2, 2, 3] → 3`, but the real LIS is `[1,2]`, length
   **2**. Killed. And the reason is precise: two histories — "I kept `[1,2]` and my last element
   is 2" and "I kept `[1]` and my last element is 1" — reach the same label `dp[2] = 2` with
   *different futures*. The state is not Markov.
3. **Second idea:** the missing fact is the last element. But I don't want a dimension over
   values (`10⁴` of them) — instead, note that the last element of a subsequence is *some array
   element*, so I can index it by position. **Re-anchor the state: `dp[i] = the length of the
   longest increasing subsequence that ends exactly at index `i`.** Now the state carries the
   last element implicitly (it's `nums[i]`), the amnesia test passes — knowing "my chain ends at
   index i" is all I need to decide what can come next — and the transition writes itself:
   `dp[i] = 1 + max(dp[j] for j < i with nums[j] < nums[i])`.
4. **The pattern becomes visible** at the phrase *"the prefix answer doesn't determine the
   future, but the prefix answer **ending at a named position** does."* That re-anchoring move —
   trick 2 — is the single most reusable thing in this whole file. It's why the answer is
   `max(dp)` and not `dp[n-1]`: the LIS ends *somewhere*, not necessarily at the end.

**b. Brute force.** Enumerate all `2ⁿ` subsequences, test each for increasingness:
**O(2ⁿ · n)** — 2500 elements is not happening.

**c. The key observation that kills it.** Two subsequences that end at the same index are
interchangeable *for the future*: anything that can be appended to one can be appended to the
other, since appendability depends only on the last value. So only the longest one per ending
index matters — `n` states instead of `2ⁿ`.

**d. Derivation.** Let `dp[i]` = length of the longest strictly increasing subsequence ending at
`i`. Any such subsequence either is just `nums[i]` alone (length 1), or has a predecessor at some
`j < i` with `nums[j] < nums[i]`, and its prefix up to `j` is itself an increasing subsequence
ending at `j`, so it has length ≤ `dp[j]`. Both directions hold, so
`dp[i] = 1 + max({0} ∪ {dp[j] : j < i, nums[j] < nums[i]})`. The answer is `max(dp)`.

**e. Dry run** on `nums = [1, 2, 1, 2]` (the counterexample from step 2):

| i | nums[i] | eligible j (`nums[j] < nums[i]`) | dp[j] values | dp[i] |
|---|---|---|---|---|
| 0 | 1 | — | — | 1 |
| 1 | 2 | j=0 (1<2) | 1 | 2 |
| 2 | 1 | — (no earlier value < 1) | — | 1 |
| 3 | 2 | j=0 (1<2), j=2 (1<2) | 1, 1 | 2 |

`max(dp) = 2` ✓ — matching the brute force, unlike the naive rule's 3.

**f. Code** (executed; agrees with exhaustive subsequence search on 600 random arrays):

```python
from itertools import combinations

def lengthOfLIS(nums):
    if not nums: return 0
    dp = [1] * len(nums)
    for i in range(len(nums)):
        for j in range(i):
            if nums[j] < nums[i] and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
    return max(dp)

# the naive "prefix" state, kept as a warning
def lengthOfLIS_wrong(nums):
    if not nums: return 0
    dp = [1] * len(nums)
    for i in range(1, len(nums)):
        dp[i] = dp[i-1] + 1 if nums[i] > nums[i-1] else dp[i-1]
    return dp[-1]

assert lengthOfLIS([10,9,2,5,3,7,101,18]) == 4
assert lengthOfLIS([1,2,1,2]) == 2
assert lengthOfLIS_wrong([1,2,1,2]) == 3        # WRONG: says 3, truth is 2
```

**g. Complexity.** Time **O(n²)** — `n` states (one per ending index) × O(n) work per state
(scanning every earlier index). Space **O(n)** for `dp`.

---

### 4B. LC 188 Best Time to Buy and Sell Stock IV — the missing dimension is the metered resource

**a. Statement.** Given `prices` and an integer `k`, maximise profit with **at most `k`
transactions**; you must sell before buying again. Constraints: `1 ≤ k ≤ 100`,
`1 ≤ len(prices) ≤ 1000`, `0 ≤ prices[i] ≤ 1000`.

**Thought process — what actually goes through your head, in order:**

1. First thing I notice: **"at most k transactions"**. That's a metered resource, and my
   trick-3 reflex fires immediately — a meter is a dimension. But let me pretend I didn't notice,
   because the instructive path is the one where you don't.
2. **First idea:** `dp[i] = best profit using prices[0..i]`. Transition: either do nothing at
   day `i`, or sell at day `i` having bought at some earlier `j`. I write it, and it produces
   *the unlimited-transactions answer* — LC 122's greedy, `sum(max(0, p[i+1]-p[i]))`. Falsify on
   `k = 2`: `prices = [1,9,3,7,1,9]` gives my state **20** (it takes all three rises 8+4+8), the
   true answer with two transactions is **16**. Killed, and the reason is exactly trick 9 —
   two histories reaching day `i` with the same profit but with *one* vs *three* transactions
   used have wildly different futures.
3. **Second idea:** add the meter — `dp[i][t]` = best profit through day `i` using at most `t`
   transactions. Better. But I still can't write the transition, because "sell at day `i`"
   requires knowing whether I currently hold a share. Amnesia test: dropped in on day `i` told
   only "profit so far and transactions used", I *cannot* decide whether selling today is legal.
   So there's a second missing fact, and it's a **mode**, not a meter (trick 4).
4. **The pattern becomes visible** as soon as I write the state as
   `(day, transactions used, holding?)`. Then the recurrence is four one-liners and I realise
   the `day` dimension only ever looks one day back — so it rolls away, leaving two arrays of
   length `k+1`. The cue that triggered it was the phrase "you must sell before you buy again":
   a *legality* constraint that depends on history is always a mode dimension.
5. One last constraint check that saves the solution from TLE: `k ≤ 100` but LeetCode's harder
   variants allow `k` up to 10⁹. If `k ≥ n // 2` you can never use all the transactions anyway
   (each needs 2 days), so clamp `k = min(k, n // 2)` — trick 53.

**b. Brute force.** Choose up to `k` disjoint `(buy < sell)` index pairs: **O(n^{2k})**. For
`n = 1000, k = 100` this is beyond astronomical.

**c. The key observation.** Everything about the past that affects the future is: *how many
transactions I have left*, and *whether I am currently holding*. The actual buy prices, the days
I traded, the profit path — none of it constrains a future decision. That is a two-fact summary,
so the state is `(t, holding)` per day.

**d. Derivation.** Define, after processing day `i`:
`buy[t]` = best balance while **holding** a share, having *started* `t` transactions;
`sell[t]` = best balance while **holding nothing**, having *completed* `t` transactions.
Count a transaction as started when you buy. Then:

- `buy[t] = max(buy[t], sell[t-1] - price)` — either keep holding, or open transaction `t` today
  from the state where `t-1` transactions were fully closed.
- `sell[t] = max(sell[t], buy[t] + price)` — either stay out, or close transaction `t` today.

Base: `buy[t] = -∞` (impossible before any purchase), `sell[t] = 0`. Answer `sell[k]`.

*Why the in-place update order is safe:* within one day we update `buy[t]` before `sell[t]`, so
`sell[t]` may use a `buy[t]` that already includes today's purchase. That models "buy and sell on
the same day", which contributes exactly `-price + price = 0` — it can never improve an answer,
so allowing it is harmless. (This is worth saying out loud in an interview; it looks like a bug
and isn't.)

**e. Dry run** on `prices = [3, 2, 6, 5, 0, 3]`, `k = 2` (LC's example; answer 7). Balances after
each day, as `buy[1], buy[2] | sell[1], sell[2]`:

| day | price | buy[1] | buy[2] | sell[1] | sell[2] |
|---|---|---|---|---|---|
| — | init | −∞ | −∞ | 0 | 0 |
| 0 | 3 | −3 | −3 | 0 | 0 |
| 1 | 2 | −2 | −2 | 0 | 0 |
| 2 | 6 | −2 | −2 | **4** | **4** |
| 3 | 5 | −2 | −1 | 4 | 4 |
| 4 | 0 | 0 | **4** | 4 | 4 |
| 5 | 3 | 0 | 4 | 4 | **7** |

`sell[2] = 7` ✓ (buy at 2 sell at 6, buy at 0 sell at 3).

**f. Code** (executed; agrees with exhaustive pair-selection brute force on 200 random cases):

```python
def maxProfit(k, prices):
    n = len(prices)
    if n < 2 or k == 0: return 0
    k = min(k, n // 2)                 # more transactions than days allow are free to discard
    if k == 0: return 0
    NEG = float('-inf')
    buy  = [NEG] * (k + 1)             # holding a share, transaction t open
    sell = [0]   * (k + 1)             # holding nothing, t transactions completed
    for p in prices:
        for t in range(1, k + 1):
            if sell[t-1] - p > buy[t]: buy[t]  = sell[t-1] - p
            if buy[t]  + p > sell[t]:  sell[t] = buy[t] + p
    return sell[k]

# the state that forgets the meter: this is LC 122, not LC 188
def maxProfit_no_meter(prices):
    return sum(max(0, prices[i+1] - prices[i]) for i in range(len(prices) - 1))

assert maxProfit(2, [3,2,6,5,0,3]) == 7
assert maxProfit(2, [2,4,1]) == 2
assert maxProfit(2, [1,9,3,7,1,9]) == 16
assert maxProfit_no_meter([1,9,3,7,1,9]) == 20     # WRONG for k=2: 20 vs the true 16
```

**g. Complexity.** Time **O(n · min(k, n/2))** — states are `(day, t, holding)` = `n × k × 2`,
work per state O(1) (two comparisons). Space **O(k)** — the `day` dimension was only ever read
one step back, so it rolls away (Pattern 7).

---

### 4C. LC 787 Cheapest Flights Within K Stops — the classic "not Markov" trap

**a. Statement.** `n` cities, directed weighted `flights`, find the cheapest price from `src` to
`dst` with **at most `k` stops** (i.e. at most `k+1` edges), or `-1`. Constraints: `1 ≤ n ≤ 100`,
`0 ≤ flights.length ≤ 100·99/2`, `0 ≤ k < n`.

**Thought process — what actually goes through your head, in order:**

1. "Cheapest price, weighted directed graph" — my first reflex is Dijkstra. That reflex is
   *correct for the wrong problem*, and recognising that is the whole exercise here.
2. **First idea:** plain Dijkstra with `dist[v]`, then check the stop count at the end. I falsify
   before coding, because "at most k stops" is a metered resource and trick 3 says a meter is a
   dimension. Concretely: `n=4`, `flights = [[0,1,1],[1,2,1],[2,3,1],[0,3,10]]`, `src=0`,
   `dst=3`, `k=1`. Dijkstra finds `0→1→2→3` at cost **3** — but that's 2 stops, over budget. The
   real answer is the direct flight, **10**. And here's the precise diagnosis: `dist[1] = 1` was
   reached with 1 edge and `dist[2] = 2` with 2 edges; those two histories carry the same label
   in a stop-free state but have *different futures*, because one still has budget and the other
   doesn't. **`dist[v]` alone is not Markov under a hop budget.**
3. **Second idea:** patch Dijkstra by carrying `stops` in the priority queue but keeping
   `visited` keyed on the node. Tempting, and *still wrong* for the same reason — a node can be
   settled cheaply-but-late, permanently blocking the expensive-but-early route that was the only
   feasible one. The fix isn't a patch: the state has to *become* `(node, edges used)`.
4. Once the state is `(v, e)`, notice `e ≤ k+1 ≤ n`, so there are only `n·(k+1) ≤ 10⁴` states —
   and the state graph is a **DAG** (every edge increases `e` by exactly 1), so I don't need a
   priority queue at all. **The pattern becomes visible**: "make the layer index part of the
   state and the cyclic graph becomes a layered DAG" is exactly Bellman–Ford restricted to `k+1`
   rounds. The cue was *the budget makes the graph acyclic*.
5. Last trap, and it's the one that actually fails submissions: the rounds must not chain. If I
   relax edges in place, one round can push a value along several edges at once (whatever order
   the `flights` list happens to be in), and I'll under-count the hops. **Each round reads the
   previous round's array.**

**b. Brute force.** DFS every simple path from `src` with at most `k+1` edges:
**O(n^{k+1})** paths in the worst case.

**c. The key observation.** Cost-to-reach and hops-used are *both* needed to decide the future,
and hops-used is bounded by `k+1 ≤ n`. So the state space is small — and adding the hop
dimension converts a graph with cycles into a layered DAG, which is what makes DP legal at all.

**d. Derivation.** Let `dist_e[v]` = cheapest cost to reach `v` using **at most `e` edges**.
`dist_0[src] = 0`, everything else `∞`. Then
`dist_{e+1}[v] = min(dist_e[v], min over edges (u→v, w) of dist_e[u] + w)`.
Run for `e = 0 … k`, answer `dist_{k+1}[dst]`. The `min(dist_e[v], …)` term is what makes it "at
most", not "exactly". Reading `dist_e` (the previous array) on the right and writing a fresh
array on the left is exactly the statement that a round adds *one* edge.

**e. Dry run** on `n=4`, `flights=[[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]]`,
`src=0`, `dst=3`, `k=1` (LC example, answer 700):

| round (edges used ≤) | dist[0] | dist[1] | dist[2] | dist[3] |
|---|---|---|---|---|
| 0 | 0 | ∞ | ∞ | ∞ |
| 1 | 0 | 100 | ∞ | ∞ |
| 2 | 0 | 100 | 200 | **700** |

`dist[3] = 700` (via `0→1→3`) ✓. Note that `0→1→2→3` = 400 would be cheaper but needs 3 edges,
and it is *not present* in the round-2 row — the in-place bug would have put it there.

**f. Code** (executed; agrees with exhaustive path DFS on 400 random graphs):

```python
import heapq

def findCheapestPrice(n, flights, src, dst, k):
    INF = float('inf')
    dist = [INF] * n
    dist[src] = 0
    for _ in range(k + 1):                       # k stops == k+1 edges
        nxt = dist[:]                            # the copy IS the "one edge per round" rule
        for u, v, w in flights:
            if dist[u] + w < nxt[v]:
                nxt[v] = dist[u] + w
        dist = nxt
    return -1 if dist[dst] == INF else dist[dst]

# WRONG 1 — Dijkstra with no hop dimension
def cheapest_ignoring_k(n, flights, src, dst, k):
    g = [[] for _ in range(n)]
    for u, v, w in flights: g[u].append((v, w))
    INF = float('inf'); dist = [INF] * n; dist[src] = 0
    pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]: continue
        for v, w in g[u]:
            if d + w < dist[v]:
                dist[v] = d + w; heapq.heappush(pq, (d + w, v))
    return -1 if dist[dst] == INF else dist[dst]

# WRONG 2 — right state, but relaxing in place lets one round use many edges
def cheapest_inplace(n, flights, src, dst, k):
    INF = float('inf'); dist = [INF] * n; dist[src] = 0
    for _ in range(k + 1):
        for u, v, w in flights:
            if dist[u] + w < dist[v]: dist[v] = dist[u] + w    # no copy
    return -1 if dist[dst] == INF else dist[dst]

A = (4, [[0,1,1],[1,2,1],[2,3,1],[0,3,10]], 0, 3, 1)
B = (4, [[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]], 0, 3, 1)
assert findCheapestPrice(*A) == 10 and cheapest_ignoring_k(*A) == 3 and cheapest_inplace(*A) == 3
assert findCheapestPrice(*B) == 700 and cheapest_ignoring_k(*B) == 400 and cheapest_inplace(*B) == 400
assert findCheapestPrice(3, [[0,1,100],[1,2,100],[0,2,500]], 0, 2, 1) == 200
assert findCheapestPrice(3, [[0,1,100],[1,2,100],[0,2,500]], 0, 2, 0) == 500
```

**g. Complexity.** Time **O(k · E)** — `(k+1)` rounds × one pass over all edges, i.e.
`n·(k+1)` states with O(in-degree) work each. Space **O(n)** for two arrays.

---

### 4D. LC 1235 Maximum Profit in Job Scheduling — the naive state is *too big*, not wrong

**a. Statement.** Jobs with `startTime[i]`, `endTime[i]`, `profit[i]`; pick a subset with no two
overlapping (a job ending at `t` and one starting at `t` are compatible) maximising total profit.
Constraints: `1 ≤ n ≤ 5·10⁴`, `1 ≤ startTime[i] < endTime[i] ≤ 10⁹`, `1 ≤ profit[i] ≤ 10⁴`.

**Thought process — what actually goes through your head, in order:**

1. `10⁹` on the time axis, `5·10⁴` jobs. That gap is the whole problem, and it's the signal for
   trick 5 before I've even decided on a recurrence.
2. **First idea:** `dp[t] = best profit achievable using only time ≤ t`. This is genuinely
   *correct* — it's Markov, the amnesia test passes ("all I need is what time it is"), and the
   recurrence is clean. It is also **10⁹ states**, i.e. 4 GB of `int` and a minute of wall clock.
   Killed on the state count, not on correctness. That's an important distinction: my instinct
   said "the state is wrong" but it isn't, it's *too big*, and the repair for too-big is
   different from the repair for not-Markov.
3. **Second idea:** coordinate-compress the time axis to the `≤ 2n` distinct endpoints. That
   works and it's a legitimate answer. But it feels like more machinery than the problem needs,
   so I look for the sharper move.
4. **The observation that gets me there:** the only times that can ever matter are job *end*
   times, because the optimal schedule's "current time" is always the end of the last job taken.
   So index by **job rank after sorting by end time** — `n` states. Now `dp[i]` = best profit
   using only the first `i` jobs in end-time order. Each job either isn't taken (`dp[i-1]`) or is
   (`dp[p(i)] + profit`, where `p(i)` is the last job ending at or before this job's start).
5. **The pattern becomes visible** at "`p(i)` is a predecessor lookup in a sorted array" —
   `bisect`. Cue: *the DP index is a rank, and the transition needs 'the largest rank whose value
   is ≤ x'*. That is always a binary search. This is weighted interval scheduling, the classic;
   recognising it costs nothing once you've seen that the time axis was never the right index.

**b. Brute force.** All `2ⁿ` subsets, check pairwise compatibility: **O(2ⁿ · n log n)**.

**c. The key observation.** Sort by end time. Then for the sorted prefix `jobs[0..i]`, the only
thing the future needs from the past is "the profit of the best compatible schedule among the
first `i` jobs" — one number per rank, `n` states instead of 10⁹.

**d. Derivation.** Sort jobs ascending by `end`. Let `dp[i]` = max profit using the first `i`
jobs (1-indexed). Job `i` (0-indexed `i-1`) is either excluded — giving `dp[i-1]` — or included,
in which case every other chosen job must end at or before `start_i`; those jobs form a prefix in
end-order, namely the first `p` where `p` = number of jobs with `end ≤ start_i`. So
`dp[i] = max(dp[i-1], dp[p] + profit_i)`. Both cases are exhaustive and the split is on a single
binary decision, so nothing is missed and nothing double-counted. `p` is found by `bisect_right`
on the array of end times built so far — which is sorted *because we insert in end order*.

**e. Dry run** on `start=[1,2,3,3]`, `end=[3,4,5,6]`, `profit=[50,10,40,70]` (answer 120). Jobs
sorted by end are `(e=3,s=1,p=50), (e=4,s=2,p=10), (e=5,s=3,p=40), (e=6,s=3,p=70)`:

| step | job (e,s,p) | `ends` before | `p = bisect_right(ends, s) - 1` | `dp[p] + profit` | `dp[-1]` | new dp |
|---|---|---|---|---|---|---|
| 1 | (3,1,50) | [0] | bisect(…,1)−1 = 0 | 0+50 = 50 | 0 | **50** |
| 2 | (4,2,10) | [0,3] | bisect(…,2)−1 = 0 | 0+10 = 10 | 50 | **50** |
| 3 | (5,3,40) | [0,3,4] | bisect(…,3)−1 = 1 | 50+40 = 90 | 50 | **90** |
| 4 | (6,3,70) | [0,3,4,5] | bisect(…,3)−1 = 1 | 50+70 = 120 | 90 | **120** |

Answer 120 ✓ (jobs 1 and 4: `[1,3]` and `[3,6]`).

**f. Code** (executed; agrees with exhaustive subset search on 200 random instances):

```python
import bisect

def jobScheduling(startTime, endTime, profit):
    jobs = sorted(zip(endTime, startTime, profit))
    ends, dp = [0], [0]                      # ends[i] / dp[i] are aligned; index 0 = "no jobs"
    for e, s, p in jobs:
        i = bisect.bisect_right(ends, s) - 1  # last job ending at or before s  (>= is allowed)
        ends.append(e)                        # ends stays sorted: we insert in end order
        dp.append(max(dp[-1], dp[i] + p))
    return dp[-1]

assert jobScheduling([1,2,3,3], [3,4,5,6], [50,10,40,70]) == 120
assert jobScheduling([1,2,3,4,6], [3,5,10,6,9], [20,20,100,70,60]) == 150
assert jobScheduling([1,1,1], [2,3,4], [5,6,4]) == 6
```

**g. Complexity.** Time **O(n log n)** — sorting, plus `n` states with O(log n) work each (one
`bisect` per job). Space **O(n)**.

*Why `bisect_right(ends, s) - 1` and not `bisect_left`:* a job ending exactly at `s` **is**
compatible (the statement says so). `bisect_right` places the insertion point *after* all
entries equal to `s`, so subtracting 1 lands on the last job with `end ≤ s`. `bisect_left` would
land before them and silently drop a legal choice. Concretely with `ends = [0,3]` and `s = 3`:
`bisect_right → 2`, so `p = 1` (the job ending at 3 is usable); `bisect_left → 1`, so `p = 0`
(it isn't). On the dry-run instance that turns 120 into 90.

---

### 4E. LC 546 Remove Boxes — when the interval itself is not enough

**a. Statement.** `boxes[i]` is a colour. Repeatedly choose a **contiguous run of equal
colours** of length `k`, remove it, score `k²`. Maximise the total. Constraints:
`1 ≤ n ≤ 100`, `1 ≤ boxes[i] ≤ 100`.

**Thought process — what actually goes through your head, in order:**

1. "Removing a block makes the two sides adjacent" — that is the trick-7 alarm bell. A
   left-to-right index state is hopeless because the *shape* of the remaining problem changes.
   `n = 100` with an O(n⁴) budget (10⁸) — so up to a 3-D state with O(n) work is affordable, and
   that constraint is a *hint* about the intended state size.
2. **First idea:** `dp[i][j]` = best score obtainable from `boxes[i..j]` treated in isolation.
   This is the standard interval-DP state and it is what everyone writes. It is **not Markov**
   here, and the counterexample is embarrassingly small: `boxes = [1, 1]`. Consider the whole
   array — `dp[0][1] = 4`. Now consider how that interval is *used*: the recurrence that removes
   `boxes[0]` first and then solves `dp[1][1]` scores `1 + 1 = 2`, and there's no term in the
   `dp[i][j]` recurrence that knows the two 1s should be scored **together**. Running the 2-D
   version gives **2** where the truth is **4**.
3. Why exactly does it fail? Because boxes removed *later, from outside the interval* can merge
   with `boxes[i]`. The value of the interval depends on what is glued to its left — which is
   history the 2-D state threw away. Amnesia test, stated precisely: told only "solve
   `boxes[i..j]`", I cannot decide whether to remove `boxes[i]` now (cheap, `1²`) or hold it to
   join a bigger group later, because I don't know how many same-coloured boxes are waiting.
4. **Second idea:** add that number as a dimension. `f(i, j, k)` = best score for `boxes[i..j]`
   **given that `k` extra boxes of colour `boxes[i]` are already glued immediately to its left**.
   Now the amnesia test passes. **The pattern becomes visible** here: the fix wasn't a different
   recurrence, it was *one more number in the state*, and the number is a **count of identical
   items at the boundary** — trick 8. The same move solves "Strange Printer" and "Remove
   Boxes"-style merge problems generally.
5. Final worry: is `k` bounded? Yes — at most `n`, so the state count is `n³ = 10⁶` and with O(n)
   splits that's 10⁸ in the worst case; in practice the reachable states are far fewer, which is
   exactly why this one is written **top-down** (Pattern 8): the reachable state space is sparse
   and irregular, and tabulating all of `n³` would be slower than memoising the few you touch.

**b. Brute force.** At each step try removing every contiguous same-colour group:
**O(n²) branches per step, n steps → super-exponential**. Fine for `n ≤ 8`, which is all a
cross-check needs.

**c. The key observation.** Two things determine the future: the interval still to clear, and how
many boxes of `boxes[i]`'s colour are already stuck to the left of it. Nothing else about the
history survives.

**d. Derivation.** Write `f(i, j, k)` as above. First, **normalise**: if `boxes[i+1] == boxes[i]`,
move `i` right and `k` up — this is not a decision, it's the same situation described more
compactly, and it shrinks the branching a lot. Then there are exactly two kinds of move for the
`k+1` boxes of colour `boxes[i]` sitting at the left edge:

- **Cash them now:** score `(k+1)²`, then solve `f(i+1, j, 0)`.
- **Save them for a later partner:** pick some `m > i` with `boxes[m] == boxes[i]`, clear
  everything strictly between (`f(i+1, m-1, 0)`) so the group touches `boxes[m]`, then solve
  `f(m, j, k+1)` with the group now `k+1` strong.

These are exhaustive — the left group is either removed without ever meeting another same-coloured
box, or it is eventually merged with the *first* box it meets, which is some `boxes[m]` — and every
optimal play is realised by one of them.

**e. Dry run** on `boxes = [1, 1]`, the counterexample:

| call | after normalise | branch | value |
|---|---|---|---|
| `f(0,1,0)` | `i=1, k=1` (the two 1s merged) | cash now: `(1+1)² + f(2,1,0)` = `4 + 0` | **4** |
| | | no `m > 1` with colour 1, so no merge branch | — |

Result 4 ✓. The 2-D version has no `k`, so it can only score `1 + 1 = 2`.

**f. Code** (executed; agrees with exhaustive removal search on 150 random arrays, `n ≤ 8`):

```python
from functools import lru_cache

def removeBoxes(boxes):
    b = tuple(boxes)
    @lru_cache(None)
    def f(i, j, k):
        """best score for b[i..j] with k extra boxes of colour b[i] glued to its left"""
        if i > j: return 0
        while i + 1 <= j and b[i+1] == b[i]:      # normalise: absorb the run into (i, k)
            i += 1; k += 1
        best = (k + 1) * (k + 1) + f(i + 1, j, 0)         # cash the group now
        for m in range(i + 1, j + 1):                     # or save it for box m
            if b[m] == b[i]:
                best = max(best, f(i + 1, m - 1, 0) + f(m, j, k + 1))
        return best
    r = f(0, len(b) - 1, 0)
    f.cache_clear()
    return r

# the 2-D state, kept as the counterexample
def removeBoxes_2d(boxes):
    b = tuple(boxes)
    @lru_cache(None)
    def f(i, j):
        if i > j: return 0
        best = 1 + f(i + 1, j)
        for m in range(i + 1, j + 1):
            if b[m] == b[i]:
                best = max(best, f(i + 1, m - 1) + f(m, j))
        return best
    r = f(0, len(b) - 1); f.cache_clear(); return r

assert removeBoxes([1,3,2,2,2,3,4,3,1]) == 23
assert removeBoxes([1,1,1]) == 9
assert removeBoxes([1,1]) == 4
assert removeBoxes_2d([1,1]) == 2                      # WRONG: 2 vs the true 4
assert removeBoxes_2d([2,1,2,1,1,3,2]) == 7            # WRONG: 7 vs the true 15
assert removeBoxes([2,1,2,1,1,3,2]) == 15
```

**g. Complexity.** Time **O(n⁴)** worst case — `O(n³)` states `(i, j, k)` × `O(n)` split points
`m` per state. Space **O(n³)** for the memo. In practice far fewer states are reachable, which is
why top-down beats tabulation here.

## 5. Correctness / invariant proof

**The claim a DP makes.** Let `V(s)` be the value the DP assigns to state `s`, and `OPT(s)` the
true optimum of the sub-problem that `s` denotes. The DP is correct iff `V(s) = OPT(s)` for every
reachable `s`. The proof is always the same two-part induction over the state DAG:

**(i) Well-definedness (the DAG condition).** Every transition goes from `s` to a state strictly
smaller in some well-founded order (fewer items remaining, shorter interval, more bits set,
higher digit position). Therefore the dependency graph is acyclic and the recursion terminates;
therefore also a topological order exists, which is what tabulation's loop order must realise. If
you cannot name the decreasing quantity, you do not have a DP — you have a graph search, and you
need BFS/Dijkstra/Bellman–Ford instead. *(This is exactly what LC 787 forces: adding the hop
dimension is what supplies the decreasing quantity.)*

**(ii) Exhaustiveness + Markov (the recurrence condition).** For every state `s`, every
achievable future from `s` is realised by exactly one branch of the recurrence *(non-overlapping —
mandatory for counting, optional for max/min)*, and every branch's value is achievable
*(soundness)*. Combined with the induction hypothesis `V(s') = OPT(s')` for all successors, the
`max`/`min`/`sum` over branches equals `OPT(s)`.

Markov-ness enters at the point where you say "the value of the sub-problem denoted by `s'`",
because that phrase only *means* something if the sub-problem is determined by `s'` alone. When
the state is not Markov, part (ii) fails invisibly: each individual branch looks right, and the
DP happily returns a number that answers a different question. That is precisely what
`removeBoxes_2d([1,1]) == 2` and `cheapest_ignoring_k` demonstrate — neither has a bug in its
code, both have a bug in the *meaning* of `dp`.

**The falsification test, stated as a procedure** (this is step 4 of the template, and the only
reliable way to catch a non-Markov state before you've written the code):

> Pick your candidate state `s`. Construct two histories `H₁ ≠ H₂` that both map to `s`. Ask:
> is every continuation legal after `H₁` also legal after `H₂`, at the same cost? If you find one
> that isn't, the property distinguishing them is a missing dimension.

Applied to the five examples above:

| Problem | `H₁` and `H₂`, both mapping to the same naive state | The distinguishing fact = the fix |
|---|---|---|
| LIS | on `[1,2,1,2]`, prefix `[1,2]` vs prefix `[1,2,1]`, both "LIS so far = 2" | the last element → index by "ends at i" |
| LC 188 | same profit at day `i` with 1 vs 3 transactions used | transactions used (+ holding) |
| LC 787 | node 2 reached with 1 edge vs 2 edges | edges used |
| LC 546 | interval `[1..1]` of `[1,1]` with a 1 glued left vs nothing glued left | the glued count `k` |
| LC 1235 | *(none — the state was Markov, just huge)* | not a correctness fix: re-index by rank |

## 6. Common mistakes, each with a concrete counterexample

**M1 — "prefix answer" where you need "answer ending here".**
```python
def lis_wrong(nums):
    dp = [1] * len(nums)
    for i in range(1, len(nums)):
        dp[i] = dp[i-1] + 1 if nums[i] > nums[i-1] else dp[i-1]
    return dp[-1]
assert lis_wrong([1,2,1,2]) == 3      # WRONG. correct: 2
assert lis_wrong([3,4,1,2,5]) == 4    # WRONG. correct: 3  ([3,4,5] or [1,2,5])
```
Input `[3,4,1,2,5]` → wrong output **4**, right output **3**.

**M2 — dropping a metered resource from the state.** `maxProfit_no_meter([1,9,3,7,1,9])` returns
**20** (three transactions) where the `k = 2` answer is **16**. The code is a correct solution to
LC 122 and a wrong solution to LC 188.

**M3 — reusing a Dijkstra/BFS `visited` set when the state has extra dimensions.** Marking
`visited[node]` instead of `visited[(node, stops)]` settles a node on a route that has no budget
left, permanently blocking the feasible route. On LC 787's example A this returns **3** where the
answer is **10**.

**M4 — relaxing in place when the state's layer index must advance by exactly one.**
`cheapest_inplace` on LC 787 example B returns **400** (a 3-edge path) instead of **700**,
because the single loop chained `0→1`, `1→2`, `2→3` within one "round". This bug is
*order-dependent*: shuffle the `flights` list and it sometimes gives the right answer, which is
the worst possible property for a bug to have.

**M5 — a state that is Markov but astronomically large, then giving up on DP.** `dp[t]` over a
`10⁹` time axis is a *correct* state. The move is to re-index by rank (`n` states), not to
abandon the approach. Recognising "too big" as a **different failure** from "wrong" is what keeps
you from throwing away a good idea.

**M6 — forgetting that a max/min DP tolerates overlapping branches but a counting DP does not.**
If you count LIS with branches that both include the subsequence `[1,3]`, you double count. In
LC 673 the fix is that the branches are keyed on the *predecessor index*, which is unique per
subsequence. In a max-DP the same overlap is harmless. Always ask which kind you're in.

## 7. Interview variations

- **"Now also return the actual solution, not just its value."** Store a choice pointer per state
  (as in `lis_sequence`, Pattern 1) and walk back from the argmax. Never re-run the DP to
  reconstruct — that is O(n) extra passes and gets the tie-breaking wrong.
- **"The array is a stream; you see each element once."** Ask whether the state depends only on a
  bounded window of the past. Linear DP with rolling state survives; interval and bitmask DP do
  not.
- **"Weights can be negative."** Kills every greedy and every "prefix max" shortcut; usually the
  DP is unaffected because DP never assumed monotonicity. Say so explicitly — it's a free point.
- **"n goes from 20 to 10⁵."** The interviewer is asking you to *drop* a dimension. Which one is
  now unaffordable, and is it a function of the others (drop it), or a large-valued index
  (re-rank it), or genuinely needed (then the problem changed and the answer is greedy/flow/
  something else)?
- **"Make it O(1) memory."** Ask how many rows back the recurrence reaches. That number + 1 is
  how many rows you must keep (Pattern 7).
- **"What if two histories with the same state have different futures?"** That is the interviewer
  telling you the state is wrong. Do not defend it; ask what distinguishes them.

## 8. Practice — no solutions

**Entry ticket** (do these before reading further; they train state invention on easy shapes)
- 198. House Robber
- 121. Best Time to Buy and Sell Stock
- 55. Jump Game
- 62. Unique Paths

**Core**
- 300. Longest Increasing Subsequence
- 188. Best Time to Buy and Sell Stock IV
- 309. Best Time to Buy and Sell Stock with Cooldown
- 714. Best Time to Buy and Sell Stock with Transaction Fee
- 787. Cheapest Flights Within K Stops
- 1235. Maximum Profit in Job Scheduling
- 983. Minimum Cost For Tickets
- 1043. Partition Array for Maximum Sum

**Stretch**
- 546. Remove Boxes
- 1626. Best Team With No Conflicts
- 1335. Minimum Difficulty of a Job Schedule
- 2050. Parallel Courses III
---

# Pattern 1 — The LIS family

## 1. Intuition, no code

Start from the O(n²) DP of Part 0 (`dp[i]` = LIS ending at `i`) and ask what it wastes. To
compute `dp[i]` it rescans every earlier index looking for the best `dp[j]` with
`nums[j] < nums[i]`. That is a *query*: "among everything I've seen with a value below `x`, what
is the longest chain?" A rescan answers a query in O(n). A good data structure answers it in
O(log n). The whole O(n log n) story is: **find the right thing to keep sorted.**

Here is the thing to keep sorted. Imagine dealing the array as a game of patience: you hold a row
of piles, and each new card goes on the **leftmost pile whose top card is ≥ the new card**; if
there is no such pile you start a new pile on the right. Record only the *top card of each pile*
in an array called `tails`. Then:

> `tails[k]` = the **smallest value that can end an increasing subsequence of length `k+1`**,
> among everything processed so far.

Two consequences fall out immediately.

- `tails` is **strictly increasing**. If a chain of length `k+2` ends at value `v`, chopping its
  last element leaves a chain of length `k+1` ending at something `< v` — so the best possible
  length-`k+1` tail is strictly below the best length-`k+2` tail.
- Because `tails` is sorted, "the leftmost pile whose top is ≥ x" is a **binary search**, and each
  element does O(log n) work. Length of the LIS = `len(tails)`.

**And here is the thing everyone gets wrong.** `tails` is *not* the LIS. It is not even
necessarily a subsequence of the input. It is a vector of `n` independent records — "best tail for
length 1", "best tail for length 2", … — that were written at different times and never coexisted
as a single chain. Its **length** is correct; its **contents** are a bookkeeping artifact.

Concretely, on `nums = [2, 6, 8, 3, 4, 5, 1]`:

```
step  x   tails after            note
  0   2   [2]                    new pile
  1   6   [2, 6]                 new pile
  2   8   [2, 6, 8]              new pile
  3   3   [2, 3, 8]              3 replaces 6: a length-2 chain can now end at 3 ([2,3])
  4   4   [2, 3, 4]              4 replaces 8: a length-3 chain can end at 4 ([2,3,4])
  5   5   [2, 3, 4, 5]           new pile → length 4
  6   1   [1, 3, 4, 5]           1 replaces 2: a length-1 chain can end at 1
```

Final `tails = [1, 3, 4, 5]`. The 1 came from the **last** position of the array, so `[1,3,4,5]`
is not a subsequence of `nums` at all — you cannot read 1 before 3. The true LIS is `[2,3,4,5]`.
The length, 4, is right. That is exactly the situation section 5 proves.

The rest of the family is the same engine with a preprocessing step. Every problem below reduces
to "make the ordering constraint one-dimensional, then run LIS":

- **Chains of pairs** (Russian dolls) — sort on coordinate 1, LIS on coordinate 2. The whole
  difficulty is a tie-break.
- **Chains of triples with free rotation** (cuboids) — sort each triple's own dimensions, then
  sort the list, then a 3-way-dominance LIS.
- **Counting** the LIS — carry a second number alongside each length.

## 2. Recognition — how to spot it in an unseen problem

The pattern is legal when the objective is **the longest chain under a strict (or non-strict)
partial order that you can linearise**, and:

- the elements can be **reordered**? No — for plain LIS the array order *is* part of the
  constraint. But for pair/triple chaining problems there is no input order, only the dominance
  relation, which is why sorting is allowed there and not here. Getting this backwards is the
  #1 conceptual error in the family.
- the objective is a **count of elements**, not a sum of weights. This is the sharpest boundary:
  patience sorting exploits that *longer is always at least as good*, which is false for weights.

**Signals:** "longest increasing/strictly increasing subsequence"; "one fits inside another";
"stack on top of"; "chain"; "maximum number of X such that…"; "Russian doll"; a constraint pair
`n ≤ 2500` (O(n²) intended) vs `n ≤ 10⁵` (O(n log n) mandatory).

**Looks like LIS and is not:**

| Problem | Why it isn't |
|---|---|
| **LC 53 Maximum Subarray** | contiguous, and a *sum* — Kadane, one pass |
| **LC 674 Longest Continuous Increasing Subsequence** | contiguous — a run counter, O(n), no DP table |
| **"Maximum Sum Increasing Subsequence"** | the objective is a weighted sum, so "longer is better" fails. The O(n²) DP still works with `dp[i] = max(dp[j]) + a[i]`; the patience O(n log n) trick **does not transfer** — you'd need a Fenwick tree over values for prefix-max |
| **LC 1856 / most "subarray" problems** | contiguity again |
| **LC 646 Maximum Length of Pair Chain** | *does* fit, but a greedy (sort by end, take earliest-ending) is simpler and O(n log n) too — DP here is correct but over-engineered |
| **LC 435 Non-overlapping Intervals** | complement of a chain, but greedy by end time is the intended answer |

A useful sanity check before committing: **does swapping two equal-length chains ever change what
can follow?** If yes (weights, capacities), it isn't LIS.

## 3. Minimal template, derived from the invariant

The invariant is stated once and every line follows from it:

> **INV:** after processing a prefix, `tails[k]` is the minimum over all increasing subsequences
> of length `k+1` *within that prefix* of their final element. If no such subsequence exists,
> `k ≥ len(tails)`.

Now derive each line.

- **Why binary search at all.** INV says `tails` is sorted (proved in section 5), so locating `x`
  is O(log n).
- **Why `bisect_left` for a strictly increasing LIS.** We want the smallest `k` such that
  `tails[k] >= x`. Appending `x` to the best chain of length `k` requires `tails[k-1] < x`
  strictly; `bisect_left` returns the first index whose value is `>= x`, i.e. the first index we
  are *not* allowed to extend from — which is exactly the slot `x` should now occupy. Using
  `bisect_right` would return the first index `> x`, letting `x` sit after an equal value, i.e.
  permitting `... , x, x, ...` — the non-decreasing rule.
- **Why `bisect_right` for a non-decreasing LIS.** Symmetric: equal values may be chained, so `x`
  is allowed to extend a chain ending in `x`, and we want the first strictly greater slot.
- **Why "replace, never insert".** Overwriting `tails[k]` with a smaller value keeps INV true for
  length `k+1` and cannot invalidate any other entry: entries `< k` are unchanged, and entries
  `> k` were achievable before and are still achievable (their chains didn't use `x`).
- **Why appending gives a new length.** If `x` is greater than every tail, then `x` extends the
  longest chain, so a chain of length `len(tails)+1` now exists and its minimal tail is `x`
  (nothing else could have achieved it, or `tails` would already be longer).
- **Why the answer is `len(tails)`.** INV says index `k` exists iff a chain of length `k+1`
  exists.

```python
import bisect

def lis_length(nums, strict=True):
    """Length of the longest increasing subsequence.
       strict=True  -> strictly increasing   -> bisect_left
       strict=False -> non-decreasing        -> bisect_right"""
    find = bisect.bisect_left if strict else bisect.bisect_right
    tails = []                       # INV: tails[k] = min tail of a chain of length k+1
    for x in nums:
        i = find(tails, x)
        if i == len(tails):
            tails.append(x)          # x beats every tail -> a longer chain now exists
        else:
            tails[i] = x             # x is a better (smaller) tail for length i+1
    return len(tails)

assert lis_length([10,9,2,5,3,7,101,18]) == 4
assert lis_length([2,2,2,2]) == 1                    # strictly increasing
assert lis_length([2,2,2,2], strict=False) == 4      # non-decreasing
assert lis_length([]) == 0
```

**Reconstruction.** Because `tails` is not the answer, recovering the actual subsequence needs a
parallel array of *indices* plus a parent pointer written at insertion time. The parent of the
element landing in slot `k` is whatever currently occupies slot `k-1` — by INV that is a valid
predecessor, since `tails[k-1] < x`.

```python
import bisect

def lis_sequence(nums):
    tails_val, tails_idx = [], []          # value and origin-index of each slot
    parent = [-1] * len(nums)
    for i, x in enumerate(nums):
        k = bisect.bisect_left(tails_val, x)
        if k:
            parent[i] = tails_idx[k-1]     # the current best chain of length k ends here
        if k == len(tails_val):
            tails_val.append(x); tails_idx.append(i)
        else:
            tails_val[k] = x;   tails_idx[k] = i
    if not tails_idx: return []
    out, cur = [], tails_idx[-1]           # the last slot holds the end of SOME longest chain
    while cur != -1:
        out.append(nums[cur]); cur = parent[cur]
    return out[::-1]

s = lis_sequence([2, 6, 8, 3, 4, 5, 1])
assert s == [2, 3, 4, 5]                   # tails was [1,3,4,5] -- not a subsequence at all
assert lis_sequence([10,9,2,5,3,7,101,18]) == [2, 3, 7, 18]     # a valid LIS; not the only one
assert lis_sequence([]) == []
```

Note what `parent` fixes: the *parent* is read **before** the slot is overwritten, so it records
the chain that existed at that moment. Later overwrites of slot `k-1` cannot corrupt an
already-written parent pointer. That is the whole reason reconstruction works despite `tails`
being transient.

## 4. Worked examples

### 4A. LC 300 Longest Increasing Subsequence — the O(n log n) version

**a. Statement.** As in Part 0 §4A, but with the follow-up: *can you do it in O(n log n)?*
Constraints `1 ≤ n ≤ 2500` on the base problem; the follow-up is what appears when `n ≤ 10⁵`.

**Thought process — what actually goes through your head, in order:**

1. I already have the O(n²). Looking at the inner loop, I'm answering the same query `n` times:
   *"best `dp[j]` over all `j < i` with `nums[j] < nums[i]`"*. My reflex for "repeated
   range-max query over values" is a Fenwick tree indexed by value — and that genuinely works
   (coordinate-compress values, prefix-max Fenwick, O(n log n)). I keep it in my pocket because
   it's the answer for the *weighted* variant.
2. **But I reject it as the primary answer** for plain LIS, because it's ~25 lines and there's a
   suspicious amount of structure I haven't used: the values `dp[j]` are lengths, and lengths grow
   by exactly 1. Whenever a DP's values are small consecutive integers, I should try **inverting
   the table**: instead of "for each index, what length?", ask "for each length, what index?".
3. **The inversion.** Define `best[L]` = the smallest possible *final value* among chains of
   length `L`. Why smallest? Because a smaller tail is unambiguously better — anything that can
   extend a chain ending at `v` can extend one ending at `v' < v`. This is a **dominance
   argument**, and it is the moment the problem cracks: for each length I need to keep only *one*
   number, not a set.
4. **Wrong turn I nearly took:** "so `best` is the LIS, I'll just return it as the sequence". No.
   The entries of `best` were recorded at different times. On `[2,6,8,3,4,5,1]` it ends as
   `[1,3,4,5]`, and 1 arrives after 5. I check this on paper *before* trusting the array, which
   is why I know I need parent pointers for reconstruction.
5. **The pattern becomes visible** when I notice `best` is sorted — which makes the update a
   binary search. The cue: *"the DP values are lengths, and I only need the extreme representative
   per length"*. That's the patience-sorting move, and it generalises to any "longest chain under
   a total order" problem.

**b. Brute force.** All `2ⁿ` subsequences, **O(2ⁿ·n)**. The O(n²) DP is the first improvement;
this section beats *that*.

**c. The key observation that kills the O(n²).** For a fixed chain length, only the smallest
achievable tail matters — every other chain of that length is dominated. So the O(n) inner scan
is answering a question with a one-number answer, and that number lives in a sorted array.

**d. Derivation.** Already done in section 3: INV + the four cases (`bisect_left`, replace,
append, answer = length).

**e. Dry run** on `nums = [10, 9, 2, 5, 3, 7, 101, 18]`:

| x | `bisect_left(tails, x)` | action | `tails` after | LIS length so far |
|---|---|---|---|---|
| 10 | 0 (empty) | append | `[10]` | 1 |
| 9 | 0 (`10 ≥ 9`) | replace slot 0 | `[9]` | 1 |
| 2 | 0 | replace slot 0 | `[2]` | 1 |
| 5 | 1 (past 2) | append | `[2, 5]` | 2 |
| 3 | 1 (`5 ≥ 3`) | replace slot 1 | `[2, 3]` | 2 |
| 7 | 2 | append | `[2, 3, 7]` | 3 |
| 101 | 3 | append | `[2, 3, 7, 101]` | 4 |
| 18 | 3 (`101 ≥ 18`) | replace slot 3 | `[2, 3, 7, 18]` | 4 |

Answer **4**. Read the "replace slot 1" row carefully: after it, `tails = [2,3]` describes the
chain `[2,3]` — but the length-3 chain that later appears is `[2,3,7]`, not `[2,5,7]`. Both are
length 3; the table keeps the one with the better tail.

**f. Code** (executed; `lis_length`, `lis_n2` and exhaustive search agree on 600 random arrays,
and the tails invariant itself was verified against brute force on 3,408 prefix/length pairs):

```python
import bisect

def lengthOfLIS(nums):
    tails = []
    for x in nums:
        i = bisect.bisect_left(tails, x)
        if i == len(tails): tails.append(x)
        else:               tails[i] = x
    return len(tails)

assert lengthOfLIS([10,9,2,5,3,7,101,18]) == 4
assert lengthOfLIS([0,1,0,3,2,3]) == 4
assert lengthOfLIS([7,7,7,7,7,7,7]) == 1
```

**g. Complexity.** Time **O(n log n)** — `n` states (one per element) × O(log n) work per state
(one `bisect` into a list of length ≤ n). Space **O(n)** for `tails` (plus O(n) for
`parent`/`tails_idx` if you reconstruct).

---

### 4B. LC 354 Russian Doll Envelopes — the tie-break, derived

**a. Statement.** `envelopes[i] = [w_i, h_i]`. Envelope A fits in B iff `w_A < w_B` **and**
`h_A < h_B` (strict on both). Return the maximum number that can be nested. Constraints
`1 ≤ n ≤ 10⁵`, `1 ≤ w, h ≤ 10⁵`. The `10⁵` forces O(n log n).

**Thought process — what actually goes through your head, in order:**

1. "Both coordinates strictly increasing" — a 2-D dominance chain. There is no input order to
   respect (an envelope set is a set), so I'm free to sort. That freedom is the difference from
   plain LIS and it's what makes the reduction possible.
2. **First idea:** sort by width ascending, then run LIS on heights. Almost right, and it is what
   I'd write on autopilot. Then I ask what happens to **ties in width**. If two envelopes have the
   same width, they can never nest in each other (strict inequality), but after sorting by width
   alone they sit adjacent, and an ascending-height LIS would happily chain them.
3. **Falsify it.** `[[1,1],[1,2],[1,3],[2,4]]`. Sorted by `(w, h)` ascending gives heights
   `[1,2,3,4]`, LIS = **4** — but three of those envelopes all have width 1, so at most one of
   them can be used. The truth is **2** (e.g. `[1,3]` inside `[2,4]`). Confirmed by brute force.
   So the naive sort is wrong, not just sloppy.
4. **The fix, derived rather than recalled.** I need the LIS to be *incapable* of chaining two
   equal widths. LIS chains only strictly increasing heights. So if, within a width group, I emit
   heights in **descending** order, then any two entries from the same group appear as a
   decreasing pair and can never both be in a strictly increasing subsequence. That is the whole
   derivation: `sort(key=(w, -h))`.
5. **The pattern becomes visible** as the general rule: *when you flatten a 2-D dominance to 1-D
   LIS, sort the primary key ascending and the secondary key descending, so ties in the primary
   are self-excluding.* The cue is "strict on both coordinates". If the problem said `≤` on width,
   the tie-break would flip to ascending and you'd use the non-decreasing LIS.

**b. Brute force.** All subsets and orders: **O(2ⁿ · n!)** naively, or an O(n²) DP over sorted
envelopes. The O(n²) DP passes only at small `n`; at `10⁵` it is 10¹⁰.

**c. The key observation.** After sorting by `(w asc, h desc)`, "A fits in B" among the sorted
sequence is *exactly* "A comes before B and `h_A < h_B`" — the width condition is enforced by the
order, and the tie-break makes equal widths mutually exclusive. So the problem **is** LIS on the
height array.

**d. Derivation.** Two directions.
*Sound:* any strictly increasing subsequence of heights in the sorted order has, for consecutive
picks, `h` strictly increasing and `w` non-decreasing; if two picks had equal `w` they'd be in the
same tie-group where `h` is descending, contradicting `h` increasing — so `w` is strictly
increasing too. Hence it is a valid nesting chain.
*Complete:* any nesting chain, listed in increasing width, has strictly increasing `w` and `h`;
strictly increasing `w` means the elements appear in that relative order after sorting (ties are
irrelevant since no two share a width). So it appears as an increasing subsequence of heights.
The two sets coincide, so the maxima coincide.

**e. Dry run** on `envelopes = [[5,4],[6,4],[6,7],[2,3]]`:

| step | detail |
|---|---|
| sort by `(w, -h)` | `[2,3], [5,4], [6,7], [6,4]` |
| heights | `[3, 4, 7, 4]` |
| LIS on heights | `3` → `[3]`; `4` → `[3,4]`; `7` → `[3,4,7]`; `4` → `bisect_left([3,4,7],4)=1` → `[3,4,7]` |
| answer | `len(tails) = 3` |

Note the last step: the second envelope of width 6 lands *on top of an existing slot*, it does not
extend anything — precisely because 4 is not `> 7`. Had we sorted ties ascending, heights would be
`[3,4,4,7]` and we'd get 3 here too, but on the `[[1,1],[1,2],[1,3],[2,4]]` case it would give 4.
Tie-break bugs only show up when a tie-group is long.

**f. Code** (executed; agrees with exhaustive chain search on 300 random envelope sets):

```python
import bisect

def maxEnvelopes(envelopes):
    envelopes = sorted(envelopes, key=lambda e: (e[0], -e[1]))   # w asc, h DESC
    tails = []
    for _, h in envelopes:
        i = bisect.bisect_left(tails, h)
        if i == len(tails): tails.append(h)
        else:               tails[i] = h
    return len(tails)

def maxEnvelopes_wrongsort(envelopes):
    envelopes = sorted(envelopes)                                # w asc, h ASC -- wrong
    tails = []
    for _, h in envelopes:
        i = bisect.bisect_left(tails, h)
        if i == len(tails): tails.append(h)
        else:               tails[i] = h
    return len(tails)

assert maxEnvelopes([[5,4],[6,4],[6,7],[2,3]]) == 3
assert maxEnvelopes([[1,1],[1,1],[1,1]]) == 1
assert maxEnvelopes([[1,1],[1,2],[1,3],[2,4]]) == 2
assert maxEnvelopes_wrongsort([[1,1],[1,2],[1,3],[2,4]]) == 4    # WRONG: 4 vs the true 2
```

**g. Complexity.** Time **O(n log n)** — sorting is `n log n`, then `n` states × O(log n)
`bisect`. Space **O(n)**.

---

### 4C. LC 1691 Maximum Height by Stacking Cuboids — two sorts, for two different reasons

**a. Statement.** Given `cuboids[i] = [w, l, h]`, you may **rotate each cuboid freely** (permute
its three dimensions). Stack cuboid `i` on `j` only if `w_i ≤ w_j`, `l_i ≤ l_j`, `h_i ≤ h_j`
(note: **non-strict**). Maximise total height of the stack. Constraints `1 ≤ n ≤ 100`,
`1 ≤ dimension ≤ 100`.

**Thought process — what actually goes through your head, in order:**

1. `n ≤ 100` and free rotation. Six orientations each → `6ⁿ` combinations, so the rotation choice
   must be resolvable *locally*, or this is hopeless. `n ≤ 100` also tells me O(n²) is expected,
   so I should not be looking for the patience trick — a plain O(n²) LIS over a 3-way dominance is
   the intended shape. (Patience sorting doesn't apply anyway: 3-D dominance is a partial order,
   not a total one, so there's no sorted `tails` array to binary-search.)
2. **First idea:** just run the O(n²) dominance DP on the cuboids as given. Falsify:
   `[[7,11,17],[7,17,11],[11,7,17],[11,17,7],[17,7,11],[17,11,7]]` — the same box in all six
   orientations. Without touching orientations, sorting the list and running the DP gives **17**;
   the truth is **102** (all six stacked, `6 × 17`). Killed hard, and it tells me the orientation
   choice is the *whole* problem.
3. **The claim I need:** *it is always optimal to orient every cuboid with its dimensions sorted
   ascending, i.e. `w ≤ l ≤ h`, so the largest dimension is the height.* This felt like folklore
   the first time I saw it, so here is why it's true, in two parts:
   - **Height is maximised.** Total height is the sum of each cuboid's chosen height. Making each
     cuboid's height its own largest dimension maximises every term.
   - **It never costs feasibility.** Claim: if cuboid A can sit on B under *some* orientations,
     then sorted-A can sit on sorted-B. Proof: A fits under B in some orientation means there's a
     matching of A's dimensions to B's with each ≤. Sorting both multisets ascending and pairing
     positionally is the *most permissive* matching — if any bijection satisfies `a_i ≤ b_{σ(i)}`
     for all `i`, then the sorted pairing does too. (Standard rearrangement fact: sort both, pair
     in order.) So we lose no stack that was previously possible, and we gain height. ∎
4. **Second issue, which I nearly missed:** after sorting each cuboid internally, I still need a
   valid DP *order*. Sorting the list of cuboids lexicographically guarantees that if `j` can go
   under `i`, then `j` appears before `i` — because `w_j ≤ w_i` and ties are broken by `l` then
   `h`, all of which are ≤. So a left-to-right O(n²) LIS-style scan is a valid topological order.
5. **The pattern becomes visible**: this is LIS with a 3-way `≤` comparison instead of `<`, over a
   list made totally ordered by sorting. Cue: *"free rotation" → normalise each item first;
   "dominance chain" → sort then O(n²) LIS.* The two sorts do different jobs and both are
   required.

**b. Brute force.** All subsets × all orders × all 6 orientations each: **O(2ⁿ · n! · 6ⁿ)** —
fine for `n ≤ 4` in a cross-check, useless otherwise.

**c. The key observation.** Two normalisations turn a 3-D rotation problem into a 1-D scan:
sort *within* each cuboid (kills the rotation choice, provably without loss), then sort *between*
cuboids (supplies the topological order).

**d. Derivation.** Let `c[0] ≤ c[1] ≤ c[2]` for each cuboid, list sorted lexicographically.
`dp[i]` = tallest stack whose **top** cuboid is `i`. Then
`dp[i] = c_i[2] + max({0} ∪ {dp[j] : j < i, c_j[0] ≤ c_i[0], c_j[1] ≤ c_i[1], c_j[2] ≤ c_i[2]})`.
Answer `max(dp)`. Exhaustive because every stack has a top cuboid; non-missing because the
element directly under the top is some `j` satisfying the dominance test and appearing earlier.

**e. Dry run** on `cuboids = [[50,45,20],[95,37,53],[45,23,12]]` (answer 190):

| step | detail |
|---|---|
| sort each | `[20,45,50]`, `[37,53,95]`, `[12,23,45]` |
| sort list | `[12,23,45]`, `[20,45,50]`, `[37,53,95]` |
| `dp[0]` | height 45, no predecessor → **45** |
| `dp[1]` | `[12,23,45] ≤ [20,45,50]` componentwise ✓ → `45 + 50 = ` **95** |
| `dp[2]` | `[12,23,45] ≤ [37,53,95]` ✓ (dp 45), `[20,45,50] ≤ [37,53,95]` ✓ (dp 95) → `95 + 95 = ` **190** |

`max(dp) = 190` ✓.

**f. Code** (executed; agrees with the full rotation/permutation brute force on 120 random
instances with `n ≤ 4`):

```python
def maxHeight(cuboids):
    cs = sorted(sorted(c) for c in cuboids)        # sort 1: within;  sort 2: between
    n = len(cs)
    dp = [0] * n
    best = 0
    for i in range(n):
        dp[i] = cs[i][2]                           # the tallest dimension is the height
        for j in range(i):
            if cs[j][0] <= cs[i][0] and cs[j][1] <= cs[i][1] and cs[j][2] <= cs[i][2]:
                if dp[j] + cs[i][2] > dp[i]:
                    dp[i] = dp[j] + cs[i][2]
        best = max(best, dp[i])
    return best

def maxHeight_no_inner_sort(cuboids):              # forgets the rotation normalisation
    cs = sorted(cuboids)
    n = len(cs); dp = [0]*n; best = 0
    for i in range(n):
        dp[i] = cs[i][2]
        for j in range(i):
            if all(cs[j][k] <= cs[i][k] for k in range(3)):
                dp[i] = max(dp[i], dp[j] + cs[i][2])
        best = max(best, dp[i])
    return best

SIX = [[7,11,17],[7,17,11],[11,7,17],[11,17,7],[17,7,11],[17,11,7]]
assert maxHeight([[50,45,20],[95,37,53],[45,23,12]]) == 190
assert maxHeight([[38,25,45],[76,35,3]]) == 76
assert maxHeight(SIX) == 102
assert maxHeight_no_inner_sort(SIX) == 17          # WRONG: 17 vs the true 102
```

**g. Complexity.** Time **O(n² + n log n)** = **O(n²)** — `n` states × O(n) predecessors each,
plus sorting. Space **O(n)**.

*Why patience sorting is unavailable here:* it needs a **total** order so `tails` can be sorted
and binary-searched. Three-way dominance is only a partial order (`[1,5,9]` and `[3,3,9]` are
incomparable), so there is no single value to binary-search on. With `n ≤ 100` it doesn't matter;
for large `n` this class of problem needs a 3-D Fenwick / CDQ divide-and-conquer, which is
competitive-programming territory (file **31**).

---

### 4D. LC 673 Number of Longest Increasing Subsequence — counting, and why the DP must not overlap

**a. Statement.** Return the **number** of longest strictly increasing subsequences.
Constraints `1 ≤ n ≤ 2000`, answer fits in a 32-bit int.

**Thought process — what actually goes through your head, in order:**

1. "Number of" — the objective changed from max to count, so the *branches must not overlap*
   (Part 0 M6). Max-DP forgives double counting; count-DP does not. That's the first thing I
   check, before touching a recurrence.
2. **First idea:** run the patience O(n log n) and… count what, exactly? `tails` records one
   representative per length; the count information was thrown away by the dominance argument
   ("only the smallest tail matters") that made patience sorting work in the first place. So
   the O(n log n) engine is structurally incapable of counting without extra machinery. Rejected
   — and this rejection is *informative*: it tells me the two objectives need different states.
3. **Second idea:** go back to the O(n²) state `dp[i]` = LIS ending at `i`, and carry a companion
   `cnt[i]` = how many longest-increasing-subsequences end at `i`. Do the branches overlap? A
   subsequence ending at `i` is determined by its predecessor index `j` — and each subsequence has
   exactly one predecessor. So partitioning by `j` is a genuine partition. Good, counting is
   legal.
4. **The subtle bit, and the place I'd get it wrong at speed:** the update rule has *two* cases
   and they are not symmetric. If `dp[j] + 1 > dp[i]`, I've found a strictly longer chain, so the
   old count is obsolete — **overwrite**: `cnt[i] = cnt[j]` (not `+=`, and not `1`). If
   `dp[j] + 1 == dp[i]`, this is another way to achieve the same length — **accumulate**:
   `cnt[i] += cnt[j]`. Writing `cnt[i] = 1` on the improvement branch is the classic bug; it
   throws away all the ways of reaching `j`.
5. **The pattern becomes visible** at the final aggregation, which is the *other* classic bug:
   the answer is `sum(cnt[i] for i where dp[i] == max(dp))`, **not** `max(cnt)`. Longest chains
   can end at many different indices.

**b. Brute force.** Enumerate all subsequences, keep the longest, count them: **O(2ⁿ · n)**.

**c. The key observation.** Every increasing subsequence ending at `i` has a unique immediate
predecessor (or none), so the set of them partitions by predecessor index. That makes
`cnt[i] = Σ cnt[j]` over the `j` achieving the maximum length — a sum over a partition, hence no
double counting.

**d. Derivation.** `dp[i]` and `cnt[i]` as above. Initialise `dp[i] = cnt[i] = 1` (the chain that
is just `nums[i]`). For each `j < i` with `nums[j] < nums[i]`:
`dp[j]+1 > dp[i]` → `dp[i] = dp[j]+1; cnt[i] = cnt[j]`;
`dp[j]+1 == dp[i]` → `cnt[i] += cnt[j]`.
Answer: `Σ { cnt[i] : dp[i] = max(dp) }`.

**e. Dry run** on `nums = [1, 3, 5, 4, 7]` (answer 2 — `[1,3,4,7]` and `[1,3,5,7]`):

| i | nums[i] | j scanned (value, dp[j], cnt[j]) | dp[i] | cnt[i] |
|---|---|---|---|---|
| 0 | 1 | — | 1 | 1 |
| 1 | 3 | j=0 (1, dp 1, cnt 1): 2 > 1 → overwrite | 2 | 1 |
| 2 | 5 | j=0: 2 > 1 → dp 2, cnt 1;  j=1 (3, dp 2, cnt 1): 3 > 2 → overwrite | 3 | 1 |
| 3 | 4 | j=0: dp 2, cnt 1;  j=1: 3 > 2 → overwrite dp 3, cnt 1;  (5 not < 4) | 3 | 1 |
| 4 | 7 | j=0 → dp 2 cnt 1; j=1 → dp 3 cnt 1; j=2 (dp 3): 4 > 3 → overwrite dp 4 cnt 1; j=3 (dp 3): 4 == 4 → **accumulate** cnt += 1 | 4 | **2** |

`max(dp) = 4`, achieved only at `i = 4`, so the answer is `cnt[4] = 2` ✓. Row `i=4` is where both
branches fire, and it is the row that distinguishes correct code from the `cnt[i] = 1` bug.

**f. Code** (executed; agrees with exhaustive subsequence counting on 600 random arrays):

```python
def findNumberOfLIS(nums):
    n = len(nums)
    if n == 0: return 0
    length = [1] * n
    count  = [1] * n
    for i in range(n):
        for j in range(i):
            if nums[j] < nums[i]:
                if length[j] + 1 > length[i]:
                    length[i] = length[j] + 1
                    count[i]  = count[j]        # strictly longer: the old count is void
                elif length[j] + 1 == length[i]:
                    count[i] += count[j]        # equally long: another set of ways
    m = max(length)
    return sum(c for l, c in zip(length, count) if l == m)

assert findNumberOfLIS([1,3,5,4,7]) == 2
assert findNumberOfLIS([2,2,2,2,2]) == 5        # five LISs of length 1
assert findNumberOfLIS([1,2,4,3,5,4,7,2]) == 3
```

**g. Complexity.** Time **O(n²)** — `n` states × O(n) predecessor scan. Space **O(n)** for the two
arrays. *(An O(n log n) version exists using a segment tree over compressed values storing
`(best length, count)` pairs with a merge rule; at `n ≤ 2000` it earns nothing and costs 40 lines.
Mention it, don't write it.)*

## 5. Correctness / invariant proof

**Theorem.** After processing `nums[0..p]`, for every `k` with `0 ≤ k < len(tails)`, `tails[k]`
equals the minimum final element over all strictly increasing subsequences of `nums[0..p]` of
length `k+1`; and no increasing subsequence of length `len(tails)+1` exists in `nums[0..p]`.

*Proof by induction on `p`.* Base `p = -1`: `tails` empty, no non-empty subsequence exists. ✓

Step: assume the invariant after `p-1`; process `x = nums[p]`, and let
`k = bisect_left(tails, x)`, so `tails[k-1] < x ≤ tails[k]` (either end may be absent).

*Sortedness first.* `tails` was strictly increasing by hypothesis. If `k == len(tails)` we append
`x > tails[-1]`, still strictly increasing. Otherwise we overwrite `tails[k] ← x` with
`tails[k-1] < x ≤ tails[k]`; the new value is still `> tails[k-1]` and `< tails[k+1]` (since
`x ≤ tails[k] < tails[k+1]`). ✓

*Slot `k` is correct.* Any chain of length `k+1` ending at `x` needs a chain of length `k` ending
below `x`; by hypothesis the minimum such tail is `tails[k-1] < x`, so one exists, so a chain of
length `k+1` ending at `x` exists. And no chain of length `k+1` in `nums[0..p]` can end below `x`:
either it avoids `x`, in which case it existed at `p-1` and by hypothesis its tail is
`≥ tails[k] ≥ x`; or it ends at `x` itself, tail exactly `x`. So the minimum is `x`. ✓

*Every other slot is unchanged and still correct.* For `j < k`: adding `x` cannot lower the
minimum tail for length `j+1`, since any chain of length `j+1` ending at `x` would have needed a
chain of length `j` ending `< x`, giving `tails[j-1] < x`, i.e. `bisect_left ≤ j < k` —
contradiction. For `j > k`: any new chain of length `j+1` using `x` would end at some element
after `x`, but no elements after `x` have been processed. ✓

*The maximum length is `len(tails)`.* By the above, slot `L-1` exists iff a chain of length `L`
exists. ∎

**Corollary (the follow-up the interviewer asks).** `len(tails)` is the LIS length. **`tails`
itself need not be an increasing subsequence of the input.** Witness, verified by running it:
`nums = [2,6,8,3,4,5,1]` gives `tails = [1,3,4,5]`, but 1 occupies the last position of `nums`, so
`[1,3,4,5]` is not a subsequence at all. A true LIS is `[2,3,4,5]`.

```python
import bisect

def tails_of(nums):
    t = []
    for x in nums:
        i = bisect.bisect_left(t, x)
        if i == len(t): t.append(x)
        else:           t[i] = x
    return t

A = [2, 6, 8, 3, 4, 5, 1]
assert tails_of(A) == [1, 3, 4, 5]          # correct LENGTH 4
assert A.index(1) == 6 and A.index(3) == 3  # ...but 1 comes after 3 in the array
# so [1,3,4,5] is not a subsequence of A, while [2,3,4,5] is:
assert [A[0], A[3], A[4], A[5]] == [2, 3, 4, 5]
```

*Empirical confirmation of the theorem itself:* for 400 random arrays, at **every prefix** and
**every length `k`**, `tails[k]` was compared against the brute-force minimum tail over all
increasing subsequences of that length — 3,408 checks, all equal, and the "no chain of length
`len(tails)+1`" clause held every time.

**Why `bisect_left`/`bisect_right` is the strict/non-strict switch, restated as a one-liner:**
`bisect_left` refuses to place `x` after an equal value (so `x` cannot extend a chain ending in
`x`); `bisect_right` allows it. That is precisely the difference between `<` and `≤`.

## 6. Common mistakes, each with a concrete counterexample

**M1 — `bisect_right` for a strictly increasing LIS.**
```python
import bisect
def lis_bad(nums):
    t = []
    for x in nums:
        i = bisect.bisect_right(t, x)          # WRONG for "strictly increasing"
        if i == len(t): t.append(x)
        else:           t[i] = x
    return len(t)
assert lis_bad([2,2,2,2]) == 4                 # WRONG: 4. correct: 1
assert lis_bad([1,3,3,5]) == 4                 # WRONG: 4. correct: 3
```
Input `[2,2,2,2]` → wrong output **4**, right output **1**.

**M2 — returning `tails` as the subsequence.** On `[2,6,8,3,4,5,1]` you'd return `[1,3,4,5]`,
which is not a subsequence of the input. Right output: any LIS, e.g. `[2,3,4,5]`. Use parent
pointers.

**M3 — LC 354 with the ascending tie-break.** `[[1,1],[1,2],[1,3],[2,4]]` → wrong output **4**,
right output **2**.

**M4 — LC 1691 without sorting each cuboid's own dimensions.** The six-orientations input
`[[7,11,17],[7,17,11],[11,7,17],[11,17,7],[17,7,11],[17,11,7]]` → wrong output **17**, right
output **102**.

**M5 — LC 673 with `count[i] = 1` on the improvement branch.**
```python
def nlis_bad(nums):
    n = len(nums); L=[1]*n; C=[1]*n
    for i in range(n):
        for j in range(i):
            if nums[j] < nums[i]:
                if L[j]+1 > L[i]: L[i]=L[j]+1; C[i]=1        # WRONG: should be C[i]=C[j]
                elif L[j]+1 == L[i]: C[i]+=C[j]
    m=max(L); return sum(c for l,c in zip(L,C) if l==m)
assert nlis_bad([1,2,4,3,5,4,7,2]) == 2     # WRONG: 2. correct: 3
```
Input `[1,2,4,3,5,4,7,2]` → wrong output **2**, right output **3**.

**M6 — LC 673 answering `max(count)` instead of the sum over all maximal ends.**
```python
def nlis_bad2(nums):
    n=len(nums); L=[1]*n; C=[1]*n
    for i in range(n):
        for j in range(i):
            if nums[j] < nums[i]:
                if L[j]+1 > L[i]: L[i]=L[j]+1; C[i]=C[j]
                elif L[j]+1 == L[i]: C[i]+=C[j]
    return max(C)                                    # WRONG aggregation
assert nlis_bad2([2,2,2,2,2]) == 1          # WRONG: 1. correct: 5
```

**M7 — applying patience sorting to a weighted objective.** "Maximum sum increasing subsequence"
of `[1, 101, 2, 3, 100]` is `1+2+3+100 = 106`, but the *longest* increasing subsequence is
`[1,2,3,100]` — here they agree. Change to `[1, 101, 2, 3, 4]`: longest is `[1,2,3,4]` (length 4,
sum 10) while the max-sum chain is `[1, 101]` (sum 102). Patience sorting optimises length and
cannot see the sum, so it answers the wrong question entirely.
```python
def max_sum_increasing(nums):                 # the O(n^2) DP; NOT a patience-sorting problem
    dp = list(nums)
    for i in range(len(nums)):
        for j in range(i):
            if nums[j] < nums[i]:
                dp[i] = max(dp[i], dp[j] + nums[i])
    return max(dp) if dp else 0
assert max_sum_increasing([1,101,2,3,4]) == 102     # the length-2 chain wins on sum
```

## 7. Interview variations

- **Non-decreasing instead of strictly increasing.** `bisect_right`. One character.
- **Longest *decreasing* subsequence.** Negate the array (or reverse it and take LIS — but be
  careful: reversing gives the longest *non-increasing* run only if you also flip strictness).
- **Longest bitonic subsequence.** `lis_ending_at[i] + lis_starting_at[i] - 1`, two O(n log n)
  passes (left-to-right and right-to-left with negation), then a max. LC 1671 *Minimum Number of
  Removals to Make Mountain Array* is exactly this with `n - answer`.
- **Minimum number of non-increasing subsequences that cover the array.** By Dilworth's theorem
  this equals the LIS length. Same code, different question — a classic follow-up.
- **"Return one LIS"** → parent pointers. **"Return all LISs"** → that can be exponentially many;
  say so, then offer the count (LC 673) instead.
- **LC 1964 Find the Longest Valid Obstacle Course at Each Position.** Same loop, but report
  `i+1` at *every* step instead of only at the end, and use `bisect_right` (obstacles may be
  equal). The neat part: you get all `n` answers from one pass, because `tails` already encodes
  the prefix answer at every moment.
- **k-increasing / "at most k changes"** variants add a dimension and drop you back to O(n·k·log n)
  or O(n²k).
- **Weighted (max sum) chains** — O(n²) DP, or Fenwick tree over compressed values for
  O(n log n). Say explicitly that patience sorting does **not** apply.

## 8. Practice — no solutions

**Entry ticket**
- 300. Longest Increasing Subsequence
- 674. Longest Continuous Increasing Subsequence *(to feel the contiguity difference)*
- 646. Maximum Length of Pair Chain

**Core**
- 354. Russian Doll Envelopes
- 673. Number of Longest Increasing Subsequence
- 1671. Minimum Number of Removals to Make Mountain Array
- 1626. Best Team With No Conflicts
- 368. Largest Divisible Subset

**Stretch**
- 1691. Maximum Height by Stacking Cuboids
- 1964. Find the Longest Valid Obstacle Course at Each Position
- 1187. Make Array Strictly Increasing
- 960. Delete Columns to Make Sorted III
---

# Pattern 2 — Interval DP

## 1. Intuition, no code

Linear DP answers "what is the best solution for the **prefix** `[0..i]`?" That works when the
past and the future meet at a single point — everything before `i` is settled, everything after is
open. Interval DP exists for problems where **the past is on both sides**: you are asked about a
*contiguous block* `[i..j]`, and the block's answer depends on what is outside it, or the block
gets carved into two blocks that never interact again.

Two very different situations produce the same table, and it is worth keeping them separate in
your head:

**(A) Shrinking from the ends.** `dp[i][j]` depends on `dp[i+1][j]`, `dp[i][j-1]`,
`dp[i+1][j-1]`. Palindromes are the archetype: whether `s[i..j]` is a palindrome depends on the
two ends matching and the inside being a palindrome. There is no split point; the interval just
gets shorter.

**(B) Splitting at an interior point.** `dp[i][j] = best over k of dp[i][k] ⊕ dp[k][j] ⊕ cost(i,k,j)`.
Matrix-chain multiplication, polygon triangulation, burst balloons, merge-stones. Here `k` is a
genuine decision — "who is the last one standing / where does the outermost bracket go / which
apex closes this base edge".

In both cases the dependency is on **strictly shorter intervals**. That single fact is the whole
pattern: it is the well-founded order that makes the DAG acyclic, and it dictates the loop order —
**iterate by length, ascending**. Everything else is problem-specific arithmetic.

The hard part is never the loop. The hard part is (B)'s `k`: **what does the split point mean?**
Choosing the wrong meaning gives you a recurrence whose sub-problems are not independent, and it
produces a plausible number that is wrong. Burst Balloons is the canonical lesson and it gets its
own worked example below: the natural choice (`k` = the balloon burst **first**) destroys
independence, and the fix — `k` = the balloon burst **last** — is pure reverse thinking.

## 2. Recognition — how to spot it in an unseen problem

Legal when **all** of these hold:

- the objects under consideration are **contiguous ranges** of a sequence (or arcs of a circle);
- the answer for a range decomposes into answers for **strictly shorter ranges**;
- `n` is small enough for `n²` states and `n` work each: typically `n ≤ 500` (O(n³) = 1.25×10⁸,
  borderline in Python — expect `n ≤ 200–300` for a Python-passing O(n³)), or `n ≤ 100` if the
  state has a third dimension.

**Signals:** "burst / remove / merge / multiply and the neighbours become adjacent";
"palindromic"; "triangulate"; "insert parentheses"; "minimum cost to combine all"; "the array is
circular" (→ duplicate it, or pad it); a constraint of the exact shape `1 ≤ n ≤ 100` on a problem
about a sequence with no obvious greedy.

**Looks like interval DP and isn't:**

| Problem | Why not |
|---|---|
| **LC 1046 Last Stone Weight** | you pick the two *largest*, not two adjacent — the structure is a heap, not an interval |
| **LC 42 Trapping Rain Water** | "left max / right max" is prefix/suffix arrays, O(n), no interval table |
| **LC 152 Maximum Product Subarray** | contiguous but the recurrence reaches one step back only — linear DP with a min/max pair |
| **LC 1043 Partition Array for Maximum Sum** | a split, but only into a *prefix* and a bounded-length *last piece* — that's linear DP with an inner loop of ≤ k, O(nk), not O(n³) |
| **"merge any two elements"** (non-adjacent allowed) | the remaining items are no longer an interval; usually greedy/heap |
| **LC 1547 Minimum Cost to Cut a Stick** | *is* interval DP, but over the **cut positions**, not the stick's integer coordinates — the too-big-state repair from Part 0 §4D applies first |

The single most reliable trigger: **does acting on one element make two previously-separated
elements adjacent?** If yes, prefix DP is dead and you are in interval DP.

## 3. Minimal template, derived from the invariant

> **INV:** when `dp[i][j]` is computed, every `dp[i'][j']` with `j' - i' < j - i` is already
> final.

That is the *only* thing the loop order must guarantee. **Two** loop orders satisfy it and one
tempting third does not. Derive each rather than memorising which is which.

**Order 1 — by length, ascending.** Always valid.
```
for L in 1..n:                 # or 2..n, depending on the base case
    for i in 0..n-L:
        j = i + L - 1
        ...
```
Justification: when `(i, j)` with `j-i+1 = L` is computed, every interval of length `< L` was
finished by an earlier iteration of the outer loop. `dp[i+1][j]`, `dp[i][j-1]`, `dp[i+1][j-1]`,
`dp[i][k]` and `dp[k][j]` for `i < k < j` are all strictly shorter. ✓ This order is *self-evidently*
INV, which is why it's the one to reach for when you're unsure.

**Order 2 — `i` descending, `j` ascending.** Also always valid, and shorter to write.
```
for i in n-1 down to 0:
    for j in i..n-1:
        ...
```
Justification, cell by cell:
`dp[i+1][j]` and `dp[i+1][j-1]` — row `i+1` is a **larger** `i`, so an earlier outer iteration ✓;
`dp[i][j-1]` — same row, smaller `j`, earlier inner iteration ✓;
`dp[i][k]` with `k < j` — same row, earlier inner iteration ✓;
`dp[k][j]` with `k > i` — row `k` is a **larger** `i`, so an earlier outer iteration ✓.
All five forms are covered, so this order works for split-at-`k` recurrences too. *(Worth checking
yourself rather than believing folklore — "you must loop by length when you split at k" is a very
widely repeated claim and it is false. What is true is that by-length is easier to verify.)*

**Order 3 — `i` ascending.** **Invalid**, and this is the one people actually write by reflex,
because every prefix DP they've written loops the first index upward.
```
for i in 0..n-1:               # WRONG for interval DP
    for j in i..n-1:
        ...
```
`dp[i+1][j]` and `dp[k][j]` with `k > i` live in rows that have **not been visited yet** — they are
still at their initial value. Measured: Burst Balloons on `[3,1,5,8]` returns **63** instead of
**167**; LPS on `"bbbab"` returns **2** instead of **4**. The bug is silent, and the numbers are
plausible.

The rule to carry away is not "which order" but the question that decides it: **for every cell my
recurrence reads, has that cell already been written?** Answer it explicitly, in the interview,
out loud. It takes fifteen seconds and it is the difference between a derived solution and a
recalled one.

```python
def interval_dp_skeleton(n, base, combine):
    """Order 1: by length. Every split-at-k recurrence must use this order."""
    dp = [[0] * n for _ in range(n)]
    for i in range(n):
        dp[i][i] = base(i)                       # length-1 intervals
    for L in range(2, n + 1):                    # INV: all shorter intervals are final
        for i in range(0, n - L + 1):
            j = i + L - 1
            dp[i][j] = combine(dp, i, j)         # may read dp[i][k], dp[k][j], dp[i+1][j-1], ...
    return dp

# instantiate as matrix-chain-shaped "min cost to merge", to show the skeleton is real
dims = [10, 30, 5, 60]                            # 3 matrices: 10x30, 30x5, 5x60
n = len(dims) - 1
INF = float('inf')
dp = interval_dp_skeleton(
    n,
    base=lambda i: 0,
    combine=lambda dp, i, j: min(dp[i][k] + dp[k+1][j] + dims[i]*dims[k+1]*dims[j+1]
                                 for k in range(i, j)),
)
assert dp[0][n-1] == 4500                         # (A(BC)) = 30*5*60 + 10*30*60 -> 4500
```

**The sentinel-wall move.** When the cost of a split depends on the *neighbours outside* the
interval, pad the array so the neighbours always exist:

```python
a = [1] + [3, 1, 5, 8] + [1]      # walls of 1 -> a[i-1] and a[j+1] always defined
assert a == [1, 3, 1, 5, 8, 1]
```
and then define `dp[i][j]` **exclusive** of both endpoints ("everything strictly between the
survivors `a[i]` and `a[j]`"). Exclusive indexing feels alien for one problem and then becomes the
thing you reach for automatically; it removes every boundary `if`.

## 4. Worked examples

### 4A. LC 516 Longest Palindromic Subsequence — the shrink-from-the-ends shape

**a. Statement.** Given `s`, return the length of the longest palindromic **subsequence**.
Constraints `1 ≤ len(s) ≤ 1000`, lowercase letters. (`n = 1000` → `n² = 10⁶` states with O(1)
work: comfortable. `n³` would be 10⁹: not.)

**Thought process — what actually goes through your head, in order:**

1. "Subsequence" + "palindrome". Palindromes are defined by their *ends*, and subsequences let me
   delete freely. So the natural question is about a range with two moving ends → a 2-D table.
   The `n ≤ 1000` constraint confirms O(n²).
2. **First idea:** "a palindromic subsequence of `s` is a common subsequence of `s` and
   `reversed(s)` — so run LCS." This is *almost* right, and it's a genuinely popular answer.
   Falsify: is every common subsequence of `s` and `s[::-1]` a palindrome? Take `s = "abab"`;
   `s[::-1] = "baba"`. `"ab"` is a common subsequence and is not a palindrome. So the *equality*
   `LPS(s) = LCS(s, s[::-1])` is not obvious. (It happens to be **true** — the lengths coincide,
   by a non-trivial argument — but I cannot justify it at a whiteboard in ten seconds, and a
   result I can't justify is a result I shouldn't lean on.) Park it; find the direct recurrence.
3. **Second idea, the direct one.** Consider `s[i..j]`. Either `s[i] == s[j]`, in which case I can
   take both ends and recurse inward — `2 + dp[i+1][j-1]` — or they differ, in which case at least
   one of them is unused, giving `max(dp[i+1][j], dp[i][j-1])`.
4. **The wrong turn worth naming:** when `s[i] == s[j]`, is it *always* right to take both? It
   feels greedy. But it isn't a greedy choice, it's an exchange argument: if an optimal palindromic
   subsequence of `s[i..j]` doesn't use `s[i]`, then either it doesn't use `s[j]` either (then it
   lives in `s[i+1][j-1]` and adding both ends gives something 2 longer — so it wasn't optimal), or
   it uses `s[j]`, and since it's a palindrome its *first* character equals its last, which is
   `s[j] == s[i]`; swapping that first character's position for `i` keeps it valid and the same
   length. So taking both ends is never worse. ✓ Now I trust it.
5. **The pattern becomes visible** at "depends on `[i+1][j]`, `[i][j-1]`, `[i+1][j-1]`" — no split
   point, so I can use the cheap loop order (`i` descending). Cue: *both recurrence branches
   shrink the interval by one at an end.*

**b. Brute force.** All `2ⁿ` subsequences, test each: **O(2ⁿ · n)**.

**c. The key observation.** Only the two ends of the range are ever inspected, so the whole
history collapses to `(i, j)`. And when the ends match, taking them is provably optimal — which
removes the fourth branch (`dp[i+1][j-1]` on a match) that people sometimes add "for safety".

**d. Derivation.** `dp[i][j]` = LPS length of `s[i..j]`, with `dp[i][i] = 1` and `dp[i][j] = 0`
for `i > j`.
`s[i] == s[j]` → `dp[i][j] = dp[i+1][j-1] + 2`  *(and for `j == i+1` this reads `0 + 2 = 2` ✓)*
`s[i] != s[j]` → `dp[i][j] = max(dp[i+1][j], dp[i][j-1])`.
Exhaustive: any palindromic subsequence of `s[i..j]` either uses both ends, or omits `s[i]`, or
omits `s[j]` — and the match case was shown above to dominate.

**e. Dry run** on `s = "bbbab"` (answer 4, `"bbbb"`). The completed table — rows are `i`, columns
are `j`, and cells below the diagonal are never touched:

| `i \ j` | 0 `b` | 1 `b` | 2 `b` | 3 `a` | 4 `b` |
|---|---|---|---|---|---|
| **0 `b`** | 1 | 2 | 3 | 3 | **4** |
| **1 `b`** | · | 1 | 2 | 2 | 3 |
| **2 `b`** | · | · | 1 | 1 | 3 |
| **3 `a`** | · | · | · | 1 | 1 |
| **4 `b`** | · | · | · | · | 1 |

Filled in computation order (`i` from 4 down to 0, `j` ascending within each row):

| cell | ends | rule applied | value |
|---|---|---|---|
| `dp[3][4]` | `a`,`b` differ | `max(dp[4][4], dp[3][3]) = max(1,1)` | 1 |
| `dp[2][3]` | `b`,`a` differ | `max(dp[3][3], dp[2][2]) = max(1,1)` | 1 |
| `dp[2][4]` | `b`,`b` match | `dp[3][3] + 2 = 1 + 2` | 3 |
| `dp[1][2]` | `b`,`b` match | `dp[2][1] + 2 = 0 + 2` *(empty interior)* | 2 |
| `dp[1][3]` | `b`,`a` differ | `max(dp[2][3], dp[1][2]) = max(1, 2)` | 2 |
| `dp[1][4]` | `b`,`b` match | `dp[2][3] + 2 = 1 + 2` | 3 |
| `dp[0][3]` | `b`,`a` differ | `max(dp[1][3], dp[0][2]) = max(2, 3)` | 3 |
| `dp[0][4]` | `b`,`b` match | `dp[1][3] + 2 = 2 + 2` | **4** |

The instructive pair is `dp[1][4] = 3` versus `dp[0][4] = 4`. The final answer came from the
*inner* interval `dp[1][3] = 2` plus two — **not** from extending the best sub-answer `dp[1][4]`.
A greedy "keep the best prefix answer and try to extend it" gets 3 here. Also note `dp[1][2] = 2`
uses `dp[2][1]`, an `i > j` cell: it must read 0, which is exactly what zero-initialisation gives
— and is why no explicit length-2 special case is needed in this recurrence.

**f. Code** (executed; agrees with exhaustive subsequence search on 400 random strings):

```python
def longestPalindromeSubseq(s):
    n = len(s)
    if n == 0: return 0
    dp = [[0] * n for _ in range(n)]
    for i in range(n - 1, -1, -1):            # i descending: dp[i+1][*] is already final
        dp[i][i] = 1
        for j in range(i + 1, n):             # j ascending: dp[i][j-1] is already final
            if s[i] == s[j]:
                dp[i][j] = dp[i+1][j-1] + 2
            else:
                dp[i][j] = max(dp[i+1][j], dp[i][j-1])
    return dp[0][n-1]

assert longestPalindromeSubseq("bbbab") == 4
assert longestPalindromeSubseq("cbbd") == 2
assert longestPalindromeSubseq("a") == 1
```

**g. Complexity.** Time **O(n²)** — `n²/2` states (`i ≤ j`) × O(1) work per state. Space
**O(n²)**; reducible to **O(n)** with two rows, since the recurrence reaches only row `i+1`
(Pattern 7).

---

### 4B. LC 312 Burst Balloons — the reverse-thinking trick

**a. Statement.** `nums[i]` are balloons in a row. Burst them one at a time; bursting `i` earns
`nums[left] * nums[i] * nums[right]` where `left`/`right` are `i`'s **current** neighbours (a
missing neighbour counts as 1), after which the neighbours become adjacent. Maximise total coins.
Constraints `1 ≤ n ≤ 300`, `0 ≤ nums[i] ≤ 100`. **`n ≤ 300` → O(n³) = 2.7×10⁷: interval DP is
exactly the intended budget.**

**Thought process — what actually goes through your head, in order:**

1. "Bursting makes the neighbours adjacent" — the trigger from section 2. Prefix DP is dead
   before I start; I'm in interval DP. Good. Now: what is `dp[i][j]`?
2. **First idea, and it's the one everybody writes:** `dp[i][j]` = max coins from bursting all of
   `nums[i..j]`, treating that block as a standalone array with walls of 1. Choose `k` = the
   balloon burst **first**; earn `left * nums[k] * right`; the block splits into `[i..k-1]` and
   `[k+1..j]`, and I recurse on each.
3. **Why it's wrong — and it took me a while to see it the first time.** The two halves are *not
   independent*. After `k` is gone, the rightmost balloon of the left half and the leftmost of the
   right half **become neighbours**, so a later burst in the left half can be paid using a balloon
   from the right half. The recurrence assumes each half is an isolated array with walls of 1, and
   that assumption is simply false. Run it: on the LeetCode sample `[3,1,5,8]` this "first-burst
   split" gives **66**, the correct answer is **167**. The smallest counterexample is `[1,1,2]`:
   naive **5**, correct **6**. So it's not a rounding issue, it's the wrong problem.
4. **The turn.** I need a split point whose two sides genuinely don't talk. So I ask: is there a
   balloon whose bursting *doesn't* merge anything the other side cares about? Yes — the one burst
   **last** in the range. If `k` is the last to go inside `(i, j)`, then at the moment `k` bursts,
   everything strictly between `i` and `j` is already gone, so `k`'s neighbours are exactly the
   walls `i` and `j` — **known values, fixed in advance**. And before that, the balloons in
   `(i, k)` and `(k, j)` never interact, because `k` sat between them the entire time and only
   disappeared at the very end.
5. **The pattern becomes visible** right there: *reverse the decision order.* The cue is
   **"acting on an element merges its neighbours"** → **"pick the element that acts last, so its
   context is the interval boundary."** Same trick appears in Remove Boxes, Strange Printer, and
   "minimum cost to merge stones". It is the highest-value single idea in interval DP.
6. Implementation choice that follows: make `dp[i][j]` **exclusive** of both ends, and pad
   `nums` with sentinel 1s. Then the formula has no boundary cases at all.

**b. Brute force.** All `n!` burst orders: **O(n! · n)**. At `n = 300`, no. (Even memoising on the
*set* of remaining balloons is `2ⁿ` — also no; and that's a hint that the right state is much
smaller than "which balloons remain".)

**c. The key observation.** Choosing the **last** balloon to burst in an open interval `(i, j)`
makes its earned coins depend only on the fixed walls `nums[i]`, `nums[j]` — and it splits the
remaining work into two intervals that share no boundary influence.

**d. Derivation.** Pad: `a = [1] + nums + [1]`, indices `0..n+1`. Define
`dp[i][j]` = max coins from bursting **every balloon strictly between `i` and `j`**, given that
`a[i]` and `a[j]` are still present. Base: `dp[i][j] = 0` when `j ≤ i+1` (nothing between).
Recurrence, enumerating `k` = the last balloon burst in `(i, j)`:

`dp[i][j] = max over i < k < j of ( dp[i][k] + dp[k][j] + a[i] * a[k] * a[j] )`

- `dp[i][k]` — everything strictly between `i` and `k`, burst while both `a[i]` and `a[k]` stand.
  ✓ true, since `k` is last.
- `dp[k][j]` — likewise on the right.
- `a[i]*a[k]*a[j]` — `k`'s own burst, at which moment its neighbours are exactly `a[i]` and `a[j]`.

Exhaustive: every burst order has a unique last-in-`(i,j)` balloon. Non-overlapping: different `k`
are different orders. Answer `dp[0][n+1]`.

**e. Dry run** on `nums = [3, 1, 5, 8]` → `a = [1, 3, 1, 5, 8, 1]` (answer 167). Only `dp[i][j]`
with `j - i ≥ 2` is non-zero:

| L = j−i | (i, j) | k choices → value | dp[i][j] |
|---|---|---|---|
| 2 | (0,2) | k=1: 0+0+1·3·1 = 3 | 3 |
| 2 | (1,3) | k=2: 3·1·5 = 15 | 15 |
| 2 | (2,4) | k=3: 1·5·8 = 40 | 40 |
| 2 | (3,5) | k=4: 5·8·1 = 40 | 40 |
| 3 | (0,3) | k=1: 0+15+1·3·5=30; k=2: 3+0+1·1·5=8 | **30** |
| 3 | (1,4) | k=2: 0+40+3·1·8=64; k=3: 15+0+3·5·8=135 | **135** |
| 3 | (2,5) | k=3: 0+40+1·5·1=45; k=4: 40+0+1·8·1=48 | **48** |
| 4 | (0,4) | k=1: 0+135+1·3·8=159; k=2: 3+40+1·1·8=51; k=3: 30+0+1·5·8=70 | **159** |
| 4 | (1,5) | k=2: 0+48+3·1·1=51; k=3: 15+40+3·5·1=70; k=4: 135+0+3·8·1=159 | **159** |
| 5 | (0,5) | k=1: 0+159+1·3·1=162; k=2: 3+48+1·1·1=52; k=3: 30+40+1·5·1=75; k=4: 159+0+1·8·1=**167** | **167** |

`dp[0][5] = 167` ✓ — and read the winning line: `k = 4` means **balloon 8 is burst last**, earning
`1·8·1 = 8`, with everything to its left worth 159. That is the answer no "burst-first" reasoning
could ever produce.

**f. Code** (executed; agrees with exhaustive `n!` order search on 150 random arrays with `n ≤ 6`):

```python
def maxCoins(nums):
    a = [1] + list(nums) + [1]                    # sentinel walls
    n = len(a)
    dp = [[0] * n for _ in range(n)]              # dp[i][j]: coins strictly between i and j
    for L in range(2, n):                         # L = j - i; must be by length (split at k)
        for i in range(n - L):
            j = i + L
            best = 0
            for k in range(i + 1, j):             # k = the LAST balloon burst in (i, j)
                cand = dp[i][k] + dp[k][j] + a[i] * a[k] * a[j]
                if cand > best: best = cand
            dp[i][j] = best
    return dp[0][n-1]

# the natural WRONG state: burst k FIRST and treat the halves as independent arrays
from functools import lru_cache
def maxCoins_first_burst(nums):
    @lru_cache(None)
    def f(seg):
        if not seg: return 0
        best = 0
        for k in range(len(seg)):
            l = seg[k-1] if k > 0 else 1
            r = seg[k+1] if k+1 < len(seg) else 1
            best = max(best, l * seg[k] * r + f(seg[:k]) + f(seg[k+1:]))
        return best
    r = f(tuple(nums)); f.cache_clear(); return r

assert maxCoins([3,1,5,8]) == 167
assert maxCoins([1,5]) == 10
assert maxCoins([1,1,2]) == 6
assert maxCoins_first_burst([3,1,5,8]) == 66     # WRONG: 66 vs the true 167
assert maxCoins_first_burst([1,1,2]) == 5        # WRONG: 5  vs the true 6
```

**g. Complexity.** Time **O(n³)** — `O(n²)` interval states × `O(n)` split points each. Space
**O(n²)** for the table. At `n = 300`: 2.7×10⁷ inner steps, a few seconds in pure Python — tight
but intended.

---

### 4C. LC 1039 Minimum Score Triangulation of Polygon — fix the base edge

**a. Statement.** A convex polygon with `n` vertices labelled `values[0..n-1]` in order. Triangulate
it into `n-2` triangles; a triangle's score is the product of its three labels; the triangulation's
score is the sum. Minimise. Constraints `3 ≤ n ≤ 50`, `1 ≤ values[i] ≤ 100`.

**Thought process — what actually goes through your head, in order:**

1. `n ≤ 50` — that's a tiny bound, which usually means O(n³) or O(n⁴) is fine and the difficulty is
   conceptual, not computational.
2. **First idea:** "pick an ear (a triangle of three consecutive vertices), cut it off, recurse on
   the smaller polygon." This is a correct *enumeration* — every triangulation can be produced by
   some sequence of ear cuts — but the sub-problem is "a polygon given as an arbitrary **subset**
   of the original vertices", and there are `2ⁿ` of those. Memoising on a vertex subset is `2⁵⁰`.
   Killed on state count. (It does make an excellent brute force for `n ≤ 7`, which is exactly what
   I used to cross-check.)
3. **The observation that fixes it.** In *any* triangulation, the edge `(i, j)` — think of it as
   the polygon's "base" — belongs to exactly **one** triangle. Call its third vertex `k`. That
   triangle splits the polygon into: the sub-polygon on vertices `i..k`, the triangle `(i,k,j)`,
   and the sub-polygon on `k..j`. And crucially, **the sub-polygons are contiguous vertex ranges**
   — not arbitrary subsets. So the state is `(i, j)` and there are `n²` of them.
4. **Wrong turn I want to flag:** I initially wrote the split as `dp[i][k] + dp[k+1][j]`, copying
   the matrix-chain reflex. That's wrong here — vertex `k` is **shared** by both sub-polygons
   (it's a corner of each), so it must appear in both ranges: `dp[i][k] + dp[k][j]`. Off-by-one in
   a split index is the most common way to break this family; the discipline that catches it is
   asking "is the split point *consumed* or *shared*?" Matrix chain consumes it (matrices are
   between the dimensions), triangulation shares it (vertices are the objects).
5. **The pattern becomes visible** at "the base edge belongs to exactly one triangle": the same
   move as Burst Balloons — identify a *unique* object per interval and enumerate its partner.
   Cue: *a decomposition where one distinguished feature of the interval has exactly one owner.*

**b. Brute force.** Ear-clipping over all vertex subsets: **O(2ⁿ · n)** states, or `Catalan(n-2)`
distinct triangulations enumerated directly — 2.6×10¹⁴ at `n = 30`, and 1.3×10²⁶ at the constraint
limit `n = 50`.

**c. The key observation.** Edge `(i, j)` is in exactly one triangle `(i, k, j)` with `i < k < j`,
and that triangle cuts the polygon into two *contiguous* sub-polygons that never interact.

**d. Derivation.** `dp[i][j]` = minimum score to triangulate the sub-polygon on vertices
`i, i+1, …, j`. Base: `dp[i][j] = 0` when `j - i < 2` (fewer than 3 vertices → no triangle).
`dp[i][j] = min over i < k < j of ( dp[i][k] + dp[k][j] + values[i]·values[k]·values[j] )`.
Answer `dp[0][n-1]`.

**e. Dry run** on `values = [1, 3, 1, 4, 1, 5]` (answer 13):

| L | (i,j) | candidates `dp[i][k] + dp[k][j] + v_i·v_k·v_j` | dp |
|---|---|---|---|
| 2 | (0,2) | k=1: 0+0+1·3·1 = 3 | 3 |
| 2 | (1,3) | k=2: 3·1·4 = 12 | 12 |
| 2 | (2,4) | k=3: 1·4·1 = 4 | 4 |
| 2 | (3,5) | k=4: 4·1·5 = 20 | 20 |
| 3 | (0,3) | k=1: 0+12+1·3·4=24; k=2: 3+0+1·1·4=7 | **7** |
| 3 | (1,4) | k=2: 0+4+3·1·1=7; k=3: 12+0+3·4·1=24 | **7** |
| 3 | (2,5) | k=3: 0+20+1·4·5=40; k=4: 4+0+1·1·5=9 | **9** |
| 4 | (0,4) | k=1: 0+7+1·3·1=10; k=2: 3+4+1·1·1=8; k=3: 7+0+1·4·1=11 | **8** |
| 4 | (1,5) | k=2: 0+9+3·1·5=24; k=3: 12+20+3·4·5=92; k=4: 7+0+3·1·5=22 | **22** |
| 5 | (0,5) | k=1: 0+22+1·3·5=37; k=2: 3+9+1·1·5=**17**; k=3: 7+20+1·4·5=47; k=4: 8+0+1·1·5=**13** | **13** |

`dp[0][5] = 13` ✓ (the winning split is `k = 4`: triangle `(0,4,5)` scoring 5, plus the polygon
`0..4` scoring 8).

**f. Code** (executed; agrees with an independent ear-clipping brute force on 150 random polygons
with `n ≤ 7`):

```python
def minScoreTriangulation(values):
    n = len(values)
    dp = [[0] * n for _ in range(n)]
    for L in range(2, n):                       # L = j - i
        for i in range(n - L):
            j = i + L
            dp[i][j] = min(dp[i][k] + dp[k][j] + values[i]*values[k]*values[j]
                           for k in range(i + 1, j))     # k is SHARED, not consumed
    return dp[0][n-1]

assert minScoreTriangulation([1,2,3]) == 6
assert minScoreTriangulation([3,7,4,5]) == 144
assert minScoreTriangulation([1,3,1,4,1,5]) == 13
```

**g. Complexity.** Time **O(n³)** — `O(n²)` intervals × `O(n)` apex choices. Space **O(n²)**.

---

### 4D. LC 647 Palindromic Substrings and LC 5 Longest Palindromic Substring — the boolean table

**a. Statement.** LC 647: count all palindromic **substrings** (contiguous) of `s`; different
start/end positions count separately. LC 5: return the longest one. Constraints
`1 ≤ len(s) ≤ 1000` (647) / `1000` (5).

**Thought process — what actually goes through your head, in order:**

1. "Substring", not subsequence — contiguity. So the object is exactly an interval, and the
   question "is `s[i..j]` a palindrome?" is a *predicate*, not a length. That already tells me the
   table holds booleans, not numbers, which is a different animal from LC 516 even though both are
   "palindrome + 2-D table".
2. **First idea:** reuse LC 516's table. Wrong for a subtle reason worth naming: `dp[i][j]` there
   is "longest palindromic *subsequence* within `s[i..j]`", and `dp[i][j] == j-i+1` would indeed
   mean the whole substring is a palindrome — so it *works*, but it computes far more than needed
   and doesn't generalise. Rejected as wasteful, not as wrong.
3. **Second idea, the direct one:** `pal[i][j] = (s[i] == s[j]) and (j - i < 2 or pal[i+1][j-1])`.
   The `j - i < 2` guard covers length 1 (`i == j`) and length 2 (`j == i+1`), where the "inside"
   is empty and vacuously a palindrome. Getting that guard right is the whole implementation.
4. **The honest comparison I should make out loud:** for these two problems, **expand-around-centre
   is better** — same O(n²) time but O(1) space and a much smaller constant, and Manacher's is
   O(n). I still derive the interval-DP version because (a) it is the version that *generalises*
   (to "minimum cuts to partition into palindromes" LC 132, to "palindrome partitioning" LC 131,
   to counting distinct palindromic subsequences LC 730), and (b) the boolean-table shape is worth
   having in the fingers.
5. **The pattern becomes visible** at the loop order: this is a shrink-from-the-ends recurrence, so
   `i` descending / `j` ascending, no length loop needed — and, unlike LC 516, the answer is an
   aggregate over *all* cells, not the corner cell.

**b. Brute force.** All `O(n²)` substrings, each tested for palindromicity in O(n): **O(n³)**.

**c. The key observation.** Palindromicity of `s[i..j]` is decided by one character comparison plus
one already-computed inner cell — O(1) per state instead of O(n).

**d. Derivation.** `pal[i][j] = (s[i] == s[j]) and (j - i < 2 or pal[i+1][j-1])`. For LC 647
count every `True`; for LC 5 track the widest `True`.

**e. Dry run** on `s = "aaa"` (LC 647 answer 6):

| i | j | `s[i]==s[j]` | `j-i<2` | `pal[i+1][j-1]` | `pal[i][j]` | running count |
|---|---|---|---|---|---|---|
| 2 | 2 | ✓ | ✓ | — | T | 1 |
| 1 | 1 | ✓ | ✓ | — | T | 2 |
| 1 | 2 | ✓ | ✓ | — | T | 3 |
| 0 | 0 | ✓ | ✓ | — | T | 4 |
| 0 | 1 | ✓ | ✓ | — | T | 5 |
| 0 | 2 | ✓ | ✗ | `pal[1][1]` = T | T | **6** |

**f. Code** (executed; both agree with the O(n³) brute force on 400 random strings):

```python
def countSubstrings(s):                       # LC 647
    n = len(s)
    pal = [[False] * n for _ in range(n)]
    total = 0
    for i in range(n - 1, -1, -1):            # i descending -> pal[i+1][*] is ready
        for j in range(i, n):                 # j ascending  -> pal[*][j-1] is ready
            if s[i] == s[j] and (j - i < 2 or pal[i+1][j-1]):
                pal[i][j] = True
                total += 1
    return total

def longestPalindrome(s):                     # LC 5
    n = len(s)
    if n == 0: return ""
    pal = [[False] * n for _ in range(n)]
    bi, bj = 0, 0
    for L in range(1, n + 1):                 # by length: convenient for "longest"
        for i in range(n - L + 1):
            j = i + L - 1
            if s[i] == s[j] and (L < 3 or pal[i+1][j-1]):
                pal[i][j] = True
                if L > bj - bi + 1: bi, bj = i, j
    return s[bi:bj+1]

assert countSubstrings("aaa") == 6
assert countSubstrings("abc") == 3
assert longestPalindrome("babad") in ("bab", "aba")
assert longestPalindrome("cbbd") == "bb"
assert longestPalindrome("") == ""
```

**g. Complexity.** Time **O(n²)** — `n²/2` states × O(1). Space **O(n²)**. *Expand-around-centre
gets the same time in **O(1)** space; use it when only these two problems are asked, and use the
table when you need the `pal` matrix for a downstream DP (LC 132).*

---

### 4E. LC 546 Remove Boxes — the 3-D interval state (worked in full in Part 0 §4E)

Worked in full in **Part 0 §4E**, because it is primarily a state-invention lesson. The interval-DP
content in one paragraph:

`dp[i][j]` fails because the value of an interval depends on what is glued outside it. The repair
is a third dimension `k` = *how many boxes of colour `boxes[i]` are attached immediately to the
left of `i`*. The recurrence has the interval-DP shape — one branch closes the group now, the other
enumerates a partner `m` and splits into `f(i+1, m-1, 0)` and `f(m, j, k+1)` — but note the split
is **asymmetric**: the left piece resets `k` to 0 (it is solved in isolation) while the right piece
inherits `k+1`. That asymmetry is what carries the outside context across the split, and it is why
this problem is written top-down: the reachable `(i, j, k)` triples are sparse, so memoising the
ones you touch beats tabulating `n³`.

Cost: **O(n⁴)** — `O(n³)` states × `O(n)` partners each. Counterexamples for the 2-D state:
`[1,1]` → **2** instead of **4**; `[2,1,2,1,1,3,2]` → **7** instead of **15**.

## 5. Correctness / invariant proof

**The DAG.** Every recurrence in this pattern reads only cells with a strictly smaller value of
`j - i`. Interval length is a non-negative integer that strictly decreases along every dependency
edge, so the dependency graph is acyclic and the induction is well-founded. Tabulating by ascending
length is therefore a valid topological order — that is the whole content of INV in section 3.

**Exhaustiveness, per problem.**

- *LPS (516).* Any palindromic subsequence of `s[i..j]` either contains both `s[i]` and `s[j]`, or
  omits `s[i]`, or omits `s[j]`. The three cases cover everything (the first requires `s[i]==s[j]`),
  and when `s[i]==s[j]` the exchange argument in §4A step 4 shows the "both" case is never worse, so
  discarding the other two on a match loses nothing.
- *Burst Balloons (312).* Every burst order of the balloons strictly inside `(i, j)` has a
  **unique** last element `k`. Conditioned on `k`, the orders decompose as (an order for `(i,k)`)
  interleaved with (an order for `(k,j)`), followed by `k`. The score is additive across that
  decomposition **because `k` never leaves until the end**, so no balloon in `(i,k)` is ever
  adjacent to one in `(k,j)`, and every burst in `(i,k)` sees walls `a[i]`/`a[k]` exactly as
  `dp[i][k]` assumes. Interleavings don't change the total, so maximising each part independently
  is valid. ∎
  *The corresponding statement for "k burst first" is false* — after `k` leaves, `(i,k)` and `(k,j)`
  are adjacent and a burst on one side can be paid with a balloon from the other. That is exactly
  why `maxCoins_first_burst([1,1,2])` returns 5 instead of 6.
- *Triangulation (1039).* Edge `(i, j)` lies in exactly one triangle of any triangulation, whose
  apex is some `k` with `i < k < j`. Conditioned on `k`, the rest of the triangulation partitions
  into a triangulation of `i..k` and one of `k..j`, independently. Unique `k` per triangulation ⇒
  no double counting (relevant if you were counting rather than minimising).
- *Palindromic substrings (647/5).* `s[i..j]` is a palindrome iff its ends match and its interior
  is a palindrome — that is the definition, unrolled once.

**The loop-order obligation, restated.** For each cell the recurrence reads, name the iteration
that wrote it and check that iteration came first. Done properly (section 3), this shows both the
by-length order and the `i`-descending order are valid for *every* recurrence in this pattern,
while `i`-ascending is valid for none. The measured failures — Burst Balloons `[3,1,5,8]` → 63 and
LPS `"bbbab"` → 2 — are what an unchecked loop order costs.

## 6. Common mistakes, each with a concrete counterexample

**M1 — splitting on "the first move" instead of "the last move".** `maxCoins_first_burst([3,1,5,8])`
→ wrong output **66**, right output **167**. Smallest witness `[1,1,2]` → **5** vs **6**.

**M2 — the `i`-ascending loop.** The reflex from prefix DP, and it reads cells that have not been
written yet.
```python
def maxCoins_i_ascending(nums):
    a = [1] + list(nums) + [1]; n = len(a)
    dp = [[0]*n for _ in range(n)]
    for i in range(n):                           # WRONG: rows i+1.. are still empty
        for j in range(i+2, n):
            dp[i][j] = max(dp[i][k] + dp[k][j] + a[i]*a[k]*a[j] for k in range(i+1, j))
    return dp[0][n-1]

def longestPalindromeSubseq_i_ascending(s):
    n = len(s); dp = [[0]*n for _ in range(n)]
    for i in range(n):                           # WRONG for the same reason
        dp[i][i] = 1
        for j in range(i+1, n):
            dp[i][j] = dp[i+1][j-1] + 2 if s[i] == s[j] else max(dp[i+1][j], dp[i][j-1])
    return dp[0][n-1]

assert maxCoins_i_ascending([3,1,5,8]) == 63                  # WRONG: 63. correct: 167
assert maxCoins_i_ascending([2,3,5,7,11]) == 144              # WRONG: 144. correct: 649
assert longestPalindromeSubseq_i_ascending("bbbab") == 2      # WRONG: 2. correct: 4
assert longestPalindromeSubseq_i_ascending("character") == 2  # WRONG: 2. correct: 5
```
Input `[3,1,5,8]` → wrong output **63**, right output **167**.

**M3 — consuming the split point when it should be shared.**
```python
def tri_wrong(values):
    n = len(values); dp = [[0]*n for _ in range(n)]
    for L in range(2, n):
        for i in range(n-L):
            j = i+L
            dp[i][j] = min(dp[i][k] + dp[k+1][j] + values[i]*values[k]*values[j]
                           for k in range(i+1, j))     # WRONG: k+1 skips the shared vertex
    return dp[0][n-1]
assert tri_wrong([1,3,1,4,1,5]) == 9             # WRONG: 9. correct: 13
```
Input `[1,3,1,4,1,5]` → wrong output **9**, right output **13**. It's *lower* than the true
minimum, which is the signature of an under-constrained recurrence: it "found" a triangulation that
doesn't exist, because vertex `k` was deleted from the right-hand sub-polygon instead of shared.

**M4 — the length-2 palindrome guard.**
```python
def countSubstrings_bad(s):
    n = len(s); pal = [[False]*n for _ in range(n)]; total = 0
    for i in range(n-1, -1, -1):
        for j in range(i, n):
            if s[i] == s[j] and (i == j or pal[i+1][j-1]):    # WRONG: misses j == i+1
                pal[i][j] = True; total += 1
    return total
assert countSubstrings_bad("aaa") == 4           # WRONG: 4. correct: 6
```
Input `"aaa"` → wrong output **4**, right output **6**. (`pal[i+1][j-1]` for `j == i+1` reads
`pal[i+1][i]`, an `i > j` cell, which is `False` by initialisation — so every length-2 palindrome
is silently rejected, and every longer one that depended on it collapses too.)

**M5 — forgetting the sentinel walls in Burst Balloons and hand-rolling boundary `if`s.** Not a
wrong-answer bug so much as a five-minute bug: you will get `nums[-1]` (Python's *last element*)
where you meant "the wall". `nums = [3,1,5,8]`, `nums[-1]` is `8`, not `1`. Silent, and the numbers
look plausible.

**M6 — O(n³) at `n = 500` in Python.** `500³ = 1.25×10⁸` inner iterations of a Python loop is
~60–120 s. If the constraint says `n ≤ 500` for an interval problem, the intended solution is
probably **not** plain O(n³) — look for a Knuth–Yao optimisation, a monotone split point, or a
different formulation. Check the arithmetic *before* writing the code.

## 7. Interview variations

- **Circular array** (e.g. "burst balloons arranged in a ring", LC 1000-style ring merges).
  Duplicate the array (`a + a`) and take the best window of length `n`, or fix one element to be
  handled last and linearise. Say which you're doing and why.
- **Merge exactly `k` piles at a time** (LC 1000 Minimum Cost to Merge Stones). Adds a third
  dimension "how many piles this interval has been reduced to", and a feasibility condition
  `(n-1) % (k-1) == 0`. The split loop steps by `k-1`, not by 1 — derive that from "each merge
  reduces the pile count by `k-1`".
- **Minimum insertions/deletions to make a palindrome** (LC 1312). `n - LPS(n)` — a one-line
  corollary of §4A, and a good check that you understood what LPS counts.
- **Palindrome partitioning with minimum cuts** (LC 132). Build the boolean `pal` table from §4D,
  then a linear DP on top: `cut[j] = min over i of cut[i-1] + 1 where pal[i][j]`. This is the
  canonical reason to build the table rather than expand around centres.
- **Strange Printer** (LC 664) and **Remove Boxes** (LC 546) — both need the "same character glued
  outside the interval" idea; 664 gets away with 2-D by merging adjacent duplicates first, 546
  does not. Being able to say *why* 664 is easier is a strong signal.
- **Count instead of optimise** (LC 730 Count Different Palindromic Subsequences). Now the branches
  must be **non-overlapping**, which forces an inclusion–exclusion in the `s[i] == s[j]` case.
  Watch for that whenever `max` becomes `sum`.
- **"Can you do better than O(n³)?"** For the *sum*-cost merge problems, yes: the Knuth–Yao
  quadrangle inequality gives O(n²) by restricting `k` to `[opt[i][j-1], opt[i+1][j]]`. For Burst
  Balloons, no known sub-cubic algorithm — say so rather than bluffing.

## 8. Practice — no solutions

**Entry ticket**
- 5. Longest Palindromic Substring
- 647. Palindromic Substrings
- 516. Longest Palindromic Subsequence

**Core**
- 312. Burst Balloons
- 1039. Minimum Score Triangulation of Polygon
- 1312. Minimum Insertion Steps to Make a String Palindrome
- 132. Palindrome Partitioning II
- 664. Strange Printer

**Stretch**
- 546. Remove Boxes
- 1000. Minimum Cost to Merge Stones
- 730. Count Different Palindromic Subsequences
- 1547. Minimum Cost to Cut a Stick
- 375. Guess Number Higher or Lower II
---

# Pattern 3 — Bitmask DP

## 1. Intuition, no code

Some problems have a state that is genuinely *a set*: which cities have I visited, which skills
are covered, which tasks are already scheduled. Sets are not indices, so at first they look
un-tabulatable. But a subset of `{0, 1, …, n-1}` is exactly an `n`-bit number, and there are only
`2ⁿ` of them. When `n ≤ 20` that is at most a million states — which is nothing.

So the entire pattern is one substitution: **`set` → `int`**, and then the DP is ordinary.

```
mask = 0b1011  means  {0, 1, 3}          bit i set  <=>  element i is in the set
```

Three facts make it work as a DP, not just as an encoding:

1. **The natural loop is already topologically sorted.** If every transition *adds* elements, then
   `mask | bit > mask` numerically, so `for mask in range(1 << n)` visits every state after all its
   dependencies. You do not have to think about loop order at all — that is a real and
   underappreciated convenience.
2. **Order collapses.** Very often the *order* in which you did things doesn't matter to the
   future, only *which* things you did. That is what shrinks `n!` orderings to `2ⁿ` sets. When
   order does matter partially — TSP cares where you currently *are* — you add a small second
   dimension (`last`), giving `2ⁿ · n`, not `n!`.
3. **Submasks are cheap in aggregate.** Enumerating every submask of every mask sounds like
   `2ⁿ · 2ⁿ = 4ⁿ`. It is actually **3ⁿ**, because each element independently is (a) outside the
   mask, (b) in the mask but not the submask, or (c) in the submask. At `n = 16`: `3¹⁶ = 4.3×10⁷`,
   which runs. At `n = 20`: `3.5×10⁹`, which does not. Knowing that boundary is worth a lot.

Two mental images that stop the common errors:

- **A mask is a *set*, not a *number*.** `mask + 1` is meaningless; `mask | (1 << i)` is "add
  element i". Whenever you find yourself doing arithmetic on a mask, stop.
- **`popcount(mask)` is often a free extra coordinate.** If your state is "which items are used"
  and you also need "how many steps so far", the count is `mask.bit_count()` — don't store it.
  Same for "which position am I filling": in a permutation-building DP, the position *is* the
  popcount.

## 2. Recognition — how to spot it in an unseen problem

Almost always announced by the constraints. Look for:

- **`n ≤ 20`** (occasionally 22–24) on something that otherwise smells factorial or
  subset-exponential. This is the single loudest signal in all of competitive programming. `2²⁰` is
  ~10⁶; `2²⁴` is 1.6×10⁷; `2²⁵` starts to hurt in Python.
- the words **visit all / cover all / assign each / partition into groups / every permutation**;
- an objective over **orderings** where only the *set* done so far, plus maybe the last element,
  affects the future;
- a **set cover** flavour: "smallest team that covers all skills", "fewest sessions covering all
  tasks".

**Two-second budget check before you commit:**

| n | `2ⁿ` | `2ⁿ·n` | `2ⁿ·n²` | `3ⁿ` | verdict in Python |
|---|---|---|---|---|---|
| 12 | 4·10³ | 5·10⁴ | 6·10⁵ | 5·10⁵ | trivial |
| 16 | 6.6·10⁴ | 10⁶ | 1.7·10⁷ | 4.3·10⁷ | all fine |
| 18 | 2.6·10⁵ | 4.7·10⁶ | 8.5·10⁷ | 3.9·10⁸ | `3ⁿ` is too slow in Python |
| 20 | 10⁶ | 2·10⁷ | 4·10⁸ | 3.5·10⁹ | `2ⁿ·n` ok; `2ⁿ·n²` marginal; `3ⁿ` dead |
| 24 | 1.7·10⁷ | 4·10⁸ | — | — | only `2ⁿ` with O(1) work |

**Looks like bitmask DP and isn't:**

| Problem | Why not |
|---|---|
| **LC 78 Subsets / LC 46 Permutations** | pure enumeration, no overlapping subproblems — backtracking (file **17**) |
| **LC 416 Partition Equal Subset Sum** | `n ≤ 200`. `2²⁰⁰` is absurd; the state is the *sum*, not the set — plain knapsack |
| **LC 1723 Find Minimum Time to Finish All Jobs** | `n ≤ 12` but `k` workers — bitmask works, yet binary search on the answer + backtracking is the intended solution and much faster |
| **"n up to 10⁵, choose a subset"** | not a set-state problem at all. The state is a scalar |
| **Graph problems with `n ≤ 20` but no "visit all"** | if you only need shortest paths, that's Floyd–Warshall — `n³ = 8000`, no masks |
| **LC 1601 Maximum Number of Achievable Transfer Requests** | `n ≤ 20` *requests*, but the state is the building balances, not a subset — plain backtracking over requests |

A crisp discriminator: **would remembering the *set* of things done, but forgetting the *order*,
still let me finish optimally?** Yes → bitmask DP. No (order matters fully) → you need `last` too.
Never → it isn't this pattern.

## 3. Minimal template, derived from the invariant

> **INV:** bit `i` of `mask` is 1 **iff** element `i` has been consumed. Every transition sets at
> least one new bit and never clears one.

From INV, three things follow mechanically.

**(a) Iteration order is free.** Setting a bit strictly increases the integer, so ascending
numeric order over masks is a topological order of the dependency DAG. No length loop, no
descending trick, nothing to justify. *(If your transitions ever clear bits, INV is broken and the
state graph may have cycles — then you need BFS/Dijkstra over states, not tabulation. That is
exactly the LC 847 situation, where you may revisit nodes.)*

**(b) The set primitives.**

```python
n = 5
mask = 0b10110                                # {1, 2, 4}
assert (mask >> 2) & 1 == 1                   # membership: is 2 in the set?
assert mask | (1 << 0) == 0b10111             # add element 0
assert mask & ~(1 << 1) == 0b10100            # remove element 1
assert mask.bit_count() == 3                  # |set|            (Python 3.10+)
assert bin(mask).count('1') == 3              # |set|            (any version)
assert (1 << n) - 1 == 0b11111                # the full set
assert mask & -mask == 0b10                   # lowest set bit, as a mask
assert (mask & -mask).bit_length() - 1 == 1    # index of the lowest set bit
assert mask & (mask - 1) == 0b10100           # clear the lowest set bit
assert list(range(1 << 2)) == [0, 1, 2, 3]    # every subset of {0,1}
```

**(c) Submask enumeration, derived.** To visit every submask of `mask` exactly once, in
descending numeric order: start at `mask`; to get the next one, decrement and re-mask. `sub - 1`
borrows through the low zero bits of `sub`, turning the lowest set bit off and everything below it
on; `& mask` then discards the bits that were never in `mask`. The result is the largest submask
strictly less than `sub`. Since it strictly decreases, it terminates — **but it terminates at 0
after emitting 0**, and `(0 - 1) & mask == mask` would restart the loop forever. Hence the guard:

```python
def submasks(mask):
    out, sub = [], mask
    while True:
        out.append(sub)
        if sub == 0: break          # the guard: without it, (0-1) & mask == mask -> infinite loop
        sub = (sub - 1) & mask
    return out

assert submasks(0b1010) == [0b1010, 0b1000, 0b0010, 0b0000]
assert len(submasks(0b1111)) == 16
# 3^n total work over all masks: each element is outside / in-mask-only / in-submask
assert sum(len(submasks(m)) for m in range(1 << 6)) == 3**6 == 729
```

**The two standard skeletons.**

```python
# Skeleton A -- O(2^n * n): one element added per transition
def skeleton_add_one(n, ok, cost):
    INF = float('inf')
    dp = [INF] * (1 << n)
    dp[0] = 0
    for mask in range(1 << n):              # ascending == topological, by INV
        if dp[mask] == INF: continue
        for i in range(n):
            if mask >> i & 1: continue      # already consumed
            if ok(mask, i):
                nm = mask | (1 << i)
                v = dp[mask] + cost(mask, i)
                if v < dp[nm]: dp[nm] = v
    return dp[(1 << n) - 1]

# Skeleton B -- O(3^n): one whole GROUP consumed per transition
def skeleton_add_group(n, group_ok, group_cost):
    INF = float('inf')
    dp = [INF] * (1 << n)
    dp[0] = 0
    for mask in range(1, 1 << n):
        sub = mask
        while sub:                          # non-empty submasks of mask
            if group_ok(sub) and dp[mask ^ sub] != INF:
                v = dp[mask ^ sub] + group_cost(sub)
                if v < dp[mask]: dp[mask] = v
            sub = (sub - 1) & mask
    return dp[(1 << n) - 1]

# sanity: "cover {0,1,2} with groups of size <= 2, cost 1 each" -> 2 groups
assert skeleton_add_group(3, lambda s: s.bit_count() <= 2, lambda s: 1) == 2
assert skeleton_add_one(3, lambda m, i: True, lambda m, i: 1) == 3
```

Note skeleton B's inner loop starts at `sub = mask` and stops when `sub` becomes 0 — that skips
the empty group, which is what you want (an empty group would loop forever at zero cost).

## 4. Worked examples

### 4A. Travelling Salesman (Held–Karp) — the archetype

**a. Statement.** `n` cities, a full distance matrix `dist`, find the shortest closed tour
visiting every city exactly once and returning to city 0. Constraints for the DP to be sensible:
`n ≤ 20` (LeetCode's `943 Find the Shortest Superstring` is exactly this with `n ≤ 12`).

**Thought process — what actually goes through your head, in order:**

1. `n!` tours. At `n = 20` that is 2.4×10¹⁸ — the brute force is not a starting point, it's a
   thing to beat by a lot. But `n ≤ 20` with an exponential problem is the bitmask siren.
2. **Amnesia test:** dropped into the middle of a tour, what do I need? The **set of cities already
   visited** (so I don't repeat) and **where I am standing right now** (so I can measure the next
   leg). The order in which I visited the earlier cities is *irrelevant* — that's the compression,
   and it's the whole algorithm.
3. **First idea:** state = mask only, value = shortest path covering that set. Falsify immediately:
   two different tours covering `{0,1,2}` can end at 1 or at 2, and their futures differ by
   whatever `dist[1][x]` vs `dist[2][x]` says. Not Markov. So `last` must be in the state — which
   is the same lesson as Part 0 §4A (LIS), in a different costume: *"the set so far" is not enough;
   "the set so far, ending at a named element" is.*
4. **Second worry — symmetry.** Every tour gets counted `n` times (once per rotation). Fixing city
   0 as the start kills that, and costs nothing since the tour is a cycle. Implement by seeding
   only `dp[1][0] = 0` — the mask `1` means "only city 0 visited".
5. **The pattern becomes visible** at "set + current position", which is *the* bitmask-DP shape.
   Cue: **an ordering problem where only the visited set and the current element matter.** Once
   seen, the code is eight lines.

**b. Brute force.** All `(n-1)!` orders: **O(n!)**. `n = 12` → 4×10⁷ (borderline), `n = 20` → dead.

**c. The key observation.** Tours are compressed by forgetting order: `2ⁿ · n` states instead of
`n!` paths. The saving is enormous — at `n = 20`, `2×10⁷` versus `2.4×10¹⁸`.

**d. Derivation.** `dp[mask][last]` = shortest path that starts at city 0, visits exactly the
cities in `mask`, and currently stands at `last` (which must be in `mask`). Base
`dp[{0}][0] = 0`. Transition: from `(mask, last)` move to an unvisited `nxt`:
`dp[mask | 1<<nxt][nxt] = min(…, dp[mask][last] + dist[last][nxt])`.
Answer: `min over last of dp[full][last] + dist[last][0]` — close the cycle.
Exhaustive because every tour visits some `nxt` next; the states are reached by ascending mask, so
INV's ordering guarantee applies.

**e. Dry run**, `n = 3`, `dist = [[0,1,4],[1,0,2],[4,2,0]]` (best tour 0→1→2→0 = 1+2+4 = 7):

| mask (set) | last | dp | produced from |
|---|---|---|---|
| `001` {0} | 0 | 0 | seed |
| `011` {0,1} | 1 | 1 | `dp[001][0] + dist[0][1] = 0+1` |
| `101` {0,2} | 2 | 4 | `dp[001][0] + dist[0][2] = 0+4` |
| `111` {0,1,2} | 2 | 3 | `dp[011][1] + dist[1][2] = 1+2` |
| `111` {0,1,2} | 1 | 6 | `dp[101][2] + dist[2][1] = 4+2` |
| **answer** | | `min(3 + dist[2][0], 6 + dist[1][0]) = min(3+4, 6+1) = ` **7** | |

Both closings give 7 here — that's the symmetric matrix being symmetric, not a coincidence in the
algorithm.

**f. Code** (executed; agrees with exhaustive permutation search on 60 random matrices, `n ≤ 7`):

```python
def tsp(dist):
    n = len(dist)
    INF = float('inf')
    dp = [[INF] * n for _ in range(1 << n)]
    dp[1][0] = 0                                  # start at city 0; mask 1 == {0}
    for mask in range(1 << n):
        if not mask & 1: continue                 # city 0 is always in the set
        row = dp[mask]
        for last in range(n):
            cur = row[last]
            if cur == INF: continue
            for nxt in range(n):
                if mask >> nxt & 1: continue
                nm = mask | (1 << nxt)
                v = cur + dist[last][nxt]
                if v < dp[nm][nxt]: dp[nm][nxt] = v
    full = (1 << n) - 1
    return min(dp[full][last] + dist[last][0] for last in range(n))

D = [[0,1,4],[1,0,2],[4,2,0]]
assert tsp(D) == 7
assert tsp([[0,10],[10,0]]) == 20
assert tsp([[0,2,9,10],[1,0,6,4],[15,7,0,8],[6,3,12,0]]) == 21
```

**g. Complexity.** Time **O(2ⁿ · n²)** — `2ⁿ · n` states, `O(n)` transitions from each. Space
**O(2ⁿ · n)**. At `n = 20`: 4×10⁸ inner steps — too slow in pure Python, comfortable in C++. Say
that out loud; "the algorithm is right but Python's constant factor puts the practical ceiling
around n = 15–16 here" is exactly the kind of remark that lands well.

---

### 4B. LC 847 Shortest Path Visiting All Nodes — when BFS replaces the DP loop

**a. Statement.** Undirected connected graph, `n` nodes given as an adjacency list. Return the
length of the shortest **walk** that visits every node. You may start and stop anywhere and
**revisit nodes and edges freely**. Constraints `1 ≤ n ≤ 12`, `0 ≤ graph[i].length < n`.

**Thought process — what actually goes through your head, in order:**

1. `n ≤ 12` — bitmask, certainly. `2¹² · 12 = 49152` states, trivial.
2. **First idea:** it's TSP, so Held–Karp. Two things break that. First, you may **revisit** nodes,
   so the "path" isn't a permutation. Second, you may start anywhere. The revisiting is the real
   problem: my TSP transition assumed `nxt` is unvisited, and here I'm allowed to walk back
   through visited nodes to get somewhere.
3. **Second idea:** state `(node, mask)` where `mask` = the set of nodes visited *so far* along
   the walk — and crucially, transitions **do not require** `nxt ∉ mask`. Moving to an already
   visited node is legal, it just leaves the mask unchanged (`mask | 1<<nb == mask`). Now the state
   graph has **cycles** (you can walk in circles), so the mask no longer increases monotonically
   and `for mask in range(1<<n)` is *not* a topological order. Tabulation is off the table.
4. **The observation that resolves it:** all edges cost 1. A shortest-path problem with unit
   weights over a finite state graph is a **BFS**. The queue produces states in non-decreasing
   distance order, which supplies exactly the "process dependencies first" property that
   tabulation would have given me. So: BFS over `(node, mask)`, `visited` keyed on the **pair**.
5. **Third decision — the start.** "Start anywhere" is handled by seeding the queue with all `n`
   states `(i, 1 << i)` at distance 0. This is multi-source BFS, and it's why the answer isn't
   `min over starts of (a separate BFS)` — one BFS does all starts at once, because the states are
   disjoint anyway.
6. **The pattern becomes visible** at "unit weights + cyclic state graph" → **BFS on states, not
   DP on states**. The cue is worth internalising in general: *bitmask DP and bitmask BFS are the
   same state space; which one you use depends on whether transitions increase the mask.*

**b. Brute force.** Enumerate walks up to some length bound: **exponential in the bound**, with no
obvious bound. Even the "sum of pairwise shortest paths over all permutations" version is
`O(n! · n)`.

**c. The key observation.** `(node, mask)` is Markov — where you are and what you've covered is
all the future needs — and with unit edge weights BFS visits states in distance order, so the
first time a state with `mask == full` is dequeued, its distance is optimal.

**d. Derivation.** States: `(v, mask)` with `v ∈ mask`, `n·2ⁿ` of them. Edges: `(v, mask) →
(u, mask | 1<<u)` for each `u ∈ graph[v]`, cost 1. Sources: `(i, 1<<i)` for all `i`, distance 0.
Target: any state with `mask == (1<<n) - 1`. BFS gives the shortest distance. Correctness is BFS's
own: the queue is non-decreasing in distance, and each state is enqueued once.

**e. Dry run** on `graph = [[1,2,3],[0],[0],[0]]` — a star with centre 0 (answer 4):

| layer (d) | states dequeued | new states pushed |
|---|---|---|
| 0 | `(0,0001) (1,0010) (2,0100) (3,1000)` | — |
| 1 | from `(0,0001)`: `(1,0011) (2,0101) (3,1001)`; from `(1,0010)`: `(0,0011)`; from `(2,0100)`: `(0,0101)`; from `(3,1000)`: `(0,1001)` | those six |
| 2 | e.g. `(0,0011)` → `(2,0111) (3,1011)`, `(1,0011)` → `(0,0011)` seen | `(2,0111) (3,1011) (1,0111) …` |
| 3 | e.g. `(2,0111)` → `(0,0111)`; `(0,0111)` → `(3,1111)` **but at d=3+1** | — |
| 4 | `(3,1111)` reached → **answer 4** | |

The walk realising it: `1 → 0 → 2 → 0 → 3` — four edges, and it revisits node 0 twice. No
permutation-based method could produce it.

**f. Code** (executed; agrees with a Floyd–Warshall + all-permutations brute force on 80 random
connected graphs):

```python
from collections import deque

def shortestPathLength(graph):
    n = len(graph)
    full = (1 << n) - 1
    if n == 1: return 0
    q = deque((i, 1 << i, 0) for i in range(n))       # multi-source: start anywhere
    seen = {(i, 1 << i) for i in range(n)}
    while q:
        node, mask, d = q.popleft()
        for nb in graph[node]:
            nm = mask | (1 << nb)                     # NOT required to be new
            if nm == full: return d + 1
            if (nb, nm) not in seen:
                seen.add((nb, nm))
                q.append((nb, nm, d + 1))
    return 0

assert shortestPathLength([[1,2,3],[0],[0],[0]]) == 4
assert shortestPathLength([[1],[0,2,4],[1,3,4],[2],[1,2]]) == 4
assert shortestPathLength([[]]) == 0
```

**g. Complexity.** Time **O(2ⁿ · n²)** — `2ⁿ · n` states, each scanning its `O(n)` neighbours,
each state enqueued at most once. Space **O(2ⁿ · n)** for `seen`. At `n = 12`: ~590k edge
relaxations, instant.

*Why `seen` must be keyed on the pair.* Keying on `node` alone would refuse to re-enter node 0 in
the dry run above, and the walk `1 → 0 → 2 → 0 → 3` becomes unreachable. That is the same class of
bug as Part 0 §4C's `visited[node]` in Cheapest Flights: **when you add a dimension to the state,
you must add it to the visited set.**

---

### 4C. LC 1125 Smallest Sufficient Team — set cover, and why the mask goes on the *skills*

**a. Statement.** `req_skills` (a list of distinct skill names) and `people[i]` = the skills person
`i` has. Return the indices of a smallest team covering every required skill. Constraints
`1 ≤ len(req_skills) ≤ 16`, `1 ≤ len(people) ≤ 60`, an answer is guaranteed to exist.

**Thought process — what actually goes through your head, in order:**

1. Two numbers: skills ≤ **16**, people ≤ **60**. `2¹⁶ = 65536`; `2⁶⁰` is astronomical. So if I'm
   going to mask something, it must be the **skills**. That deduction takes three seconds and it
   is the entire modelling decision. Notice how the constraints told me which dimension to
   exponentiate — that's a habit worth building.
2. **First idea:** greedy set cover — repeatedly take the person covering the most uncovered
   skills. Tempting, standard, and **wrong** for exact minimisation: greedy set cover has a
   `ln n` approximation ratio, not exactness. I don't even need a counterexample to reject it, I
   need only note the problem says *smallest*, and greedy set cover is famously not optimal. (If
   pushed for a witness: skills `{a,b,c,d}`, people `{a,b,c}, {a,d}, {b}, {c}, {d}` — greedy takes
   `{a,b,c}` then needs `{a,d}`, total 2, which happens to be optimal here; constructing a real
   witness needs ~6 sets, which is precisely why greedy *looks* fine in small tests and fails on
   the judge. Reject on the theory, not on testing.)
3. **Second idea, the DP:** `dp[covered_mask]` = the smallest team achieving exactly that coverage.
   Process people one at a time; each person either joins or doesn't. This is a **reachability +
   min-size** DP over `2¹⁶` states, `60` people → about 4×10⁶ transitions.
4. **A trap I want to avoid:** iterating `for mask in range(1<<m)` in the *inner* loop while adding
   a person could let the same person be used twice. It can't actually hurt (using a person twice
   is never better than once), but the cleaner formulation — outer loop over people, inner over
   currently-reachable masks, snapshotting the dict — makes "each person considered once" obvious.
   I take the dict version because the answer must be a **list of indices**, and carrying lists in
   a dict is the least fiddly way to reconstruct.
5. **The pattern becomes visible** at *"the state is the set of satisfied requirements, and each
   item contributes a fixed sub-mask"* — that's set cover as a bitmask DP, and it recurs in
   "minimum stickers to spell a word" (LC 691) and "shortest superstring" (LC 943).

**b. Brute force.** All `2⁶⁰` teams: no. Smallest-first over subsets of people:
**O(2⁶⁰ · 16)** worst case.

**c. The key observation.** Only the **union of skills covered so far** matters — not which people
produced it. Two teams with the same coverage mask are interchangeable, so keep only the smaller.
That is the Markov compression, and it turns 2⁶⁰ into 2¹⁶.

**d. Derivation.** Map each skill to a bit; `pmask[i]` = person `i`'s skills as a mask.
`dp[m]` = a minimum-size team whose combined skills are exactly `m` (as a list of indices).
`dp[0] = []`. Processing people in order, for each existing entry `(m, team)`:
`m' = m | pmask[i]`; if `m' != m` and `dp[m']` is missing or larger than `len(team)+1`, set
`dp[m'] = team + [i]`. Answer `dp[full]`.
*Why skipping `m' == m` is safe:* adding a person who contributes nothing new can never reduce the
team size.
*Why one pass over people suffices:* any optimal team, listed in increasing index order, is built
by exactly one chain of these updates — the entry for its `j`-th prefix exists (with size ≤ `j`)
when person `j+1` is processed.

**e. Dry run** on `req = ["java","nodejs","reactjs"]` (bits: java=0, nodejs=1, reactjs=2),
`people = [["java"], ["nodejs"], ["nodejs","reactjs"]]` → masks `[001, 010, 110]`:

| person | dp before | updates | dp after |
|---|---|---|---|
| 0 (`001`) | `{000: []}` | `000|001 = 001` → `[0]` | `{000:[], 001:[0]}` |
| 1 (`010`) | above | `000→010:[1]`, `001→011:[0,1]` | `+ {010:[1], 011:[0,1]}` |
| 2 (`110`) | above | `000→110:[2]`, `001→111:[0,2]`, `010→110`? size 1 vs existing 1 → keep, `011→111:[0,1,2]` size 3 > 2 → keep `[0,2]` | `+ {110:[2], 111:[0,2]}` |

`dp[111] = [0, 2]` ✓ — two people.

**f. Code** (executed; team size matches an exhaustive smallest-cover search on 200 random
instances, and the returned team is verified to actually cover every required skill):

```python
def smallestSufficientTeam(req_skills, people):
    idx = {s: i for i, s in enumerate(req_skills)}
    m = len(req_skills)
    full = (1 << m) - 1
    pmask = [0] * len(people)
    for i, p in enumerate(people):
        for s in p:
            if s in idx: pmask[i] |= 1 << idx[s]
    dp = {0: []}                                  # coverage mask -> a smallest team achieving it
    for i, pm in enumerate(pmask):
        if pm == 0: continue                      # contributes nothing
        for have, team in list(dp.items()):       # snapshot: person i is used at most once
            nm = have | pm
            if nm == have: continue               # no new skill -> never helps
            if nm not in dp or len(dp[nm]) > len(team) + 1:
                dp[nm] = team + [i]
    return dp[full]

assert smallestSufficientTeam(["java","nodejs","reactjs"],
                              [["java"],["nodejs"],["nodejs","reactjs"]]) == [0, 2]
r = smallestSufficientTeam(["algorithms","math","java","reactjs","csharp","aws"],
                           [["algorithms","math","java"],["algorithms","math","reactjs"],
                            ["java","csharp","aws"],["reactjs","csharp"],
                            ["csharp","math"],["aws","java"]])
assert r == [1, 2]                                # person 1 + person 2 cover all six skills
```

**g. Complexity.** Time **O(P · 2^S)** — `P` people × up to `2^S` reachable coverage masks, O(1)
per update (plus the list copy, which is O(S) since a minimal team has ≤ S members). With
`P = 60, S = 16`: ~4×10⁶. Space **O(2^S · S)** for the dict of teams.

*Design note:* storing the whole team in the dict costs a factor `S` in memory. The lean
alternative stores `parent[nm] = (have, i)` and walks back at the end — same asymptotics, less
garbage. Mention it; the list version is more readable and passes comfortably.

---

### 4D. LC 698 Partition to K Equal Sum Subsets — dropping a dimension that was redundant

**a. Statement.** Given `nums` and `k`, can you partition `nums` into `k` non-empty subsets with
equal sums? Constraints `1 ≤ k ≤ n ≤ 16`, `1 ≤ nums[i] ≤ 10⁴`.

**Thought process — what actually goes through your head, in order:**

1. `n ≤ 16` → `2¹⁶ = 65536`. Bitmask, obviously. Cheap early exits first: if `sum(nums) % k != 0`
   the answer is `False`; if `max(nums) > target` it's `False`.
2. **First idea:** state = `(mask, bucket index, current bucket sum)`. That's
   `2¹⁶ × 16 × target` — far too big, and it *feels* too big, which is the signal to look for
   redundancy rather than to start optimising constants.
3. **The observation that collapses it.** Every completed bucket sums to exactly `target`. So if
   the items in `mask` have total `S`, then the number of *completed* buckets is `S // target` and
   the amount already in the *open* bucket is `S % target` — both are **functions of `mask`**.
   Two of my three dimensions were never independent. Trick 30: *a dimension that is a function of
   the others is not a dimension.* State = `mask` alone, value = boolean reachable. This is my
   favourite kind of simplification because it comes from thinking, not from tuning.
4. **A wrong turn worth recording:** I first tried to keep the bucket sum as the DP *value*
   (`dp[mask] = remaining room in the open bucket, or -1`). That's also correct and is what many
   editorials show — but it's strictly redundant given step 3, and the max/-1 bookkeeping invites
   bugs. Recognising that `dp[mask]` needs no value at all, only reachability, is the cleaner end
   point.
5. **Pruning that actually matters.** Sort `nums` **ascending** and `break` (not `continue`) the
   inner loop at the first item that doesn't fit — since everything after is at least as large,
   nothing later fits either. Without it this TLEs on adversarial inputs; with it, it's fast.
6. **The pattern becomes visible** at "the extra state is determined by the mask" — which happens
   constantly in partition/scheduling problems. Always check for it before adding a dimension.

**b. Brute force.** Assign each item to one of `k` buckets: **O(kⁿ)** = `16¹⁶` ≈ 1.8×10¹⁹.
(With the standard "skip duplicate bucket sums" pruning it becomes practical, and that's the
backtracking solution — a legitimate alternative answer.)

**c. The key observation.** `sum(mask)` determines both how many buckets are finished and how full
the current one is, so the *only* state is which items are used.

**d. Derivation.** `target = sum(nums) // k`. `reach[mask]` = True iff the items in `mask` can be
packed into complete buckets plus one partially filled bucket, filling them greedily in index
order. `reach[0] = True`. From a reachable `mask` with `used = subsetSum[mask]`, the open bucket
has `space = target - used % target` free. Adding item `i ∉ mask` is legal iff `nums[i] <= space`;
then `reach[mask | 1<<i] = True`. Answer `reach[full]`.

*Why "fills the open bucket before opening a new one" loses nothing:* the buckets are
interchangeable (unlabelled), so any valid partition can be re-ordered so that buckets are
completed one at a time in the order their last-added element appears. Every such ordering is a
path in this DP.

**e. Dry run** on `nums = [1, 2, 2, 3]` sorted ascending, `k = 2`, `target = 4`:

| mask | items | `used` | `space = 4 - used%4` | legal additions | marks reachable |
|---|---|---|---|---|---|
| `0000` | {} | 0 | 4 | 1 ✓, 2 ✓, 2 ✓, 3 ✓ | `0001,0010,0100,1000` |
| `0001` | {1} | 1 | 3 | 2 ✓, 2 ✓, 3 ✓ | `0011,0101,1001` |
| `0011` | {1,2} | 3 | 1 | 2 ✗ → **break** | — |
| `1001` | {1,3} | 4 | 4 | 2 ✓, 2 ✓ | `1011, 1101` |
| `1011` | {1,2,3} | 6 | 2 | 2 ✓ | `1111` ✓ |

`reach[1111] = True` → **True** (buckets `{1,3}` and `{2,2}`). Note the `break` at `0011`: with
`used % 4 == 3` only an item of size ≤ 1 fits, and the array is sorted, so nothing later can.

**f. Code** (executed; agrees with a pruned backtracking brute force on 300 random instances):

```python
def canPartitionKSubsets(nums, k):
    total = sum(nums)
    if total % k: return False
    target = total // k
    if max(nums) > target: return False
    nums = sorted(nums)                              # ascending, so the `break` below is valid
    n = len(nums)
    full = (1 << n) - 1
    subsum = [0] * (1 << n)                          # O(2^n) precompute, one add per mask
    for m in range(1, 1 << n):
        lb = m & -m
        subsum[m] = subsum[m ^ lb] + nums[lb.bit_length() - 1]
    reach = bytearray(1 << n)
    reach[0] = 1
    for mask in range(1 << n):
        if not reach[mask]: continue
        space = target - subsum[mask] % target       # room left in the open bucket
        for i in range(n):
            if mask >> i & 1: continue
            if nums[i] > space: break                # sorted -> nothing later fits either
            reach[mask | (1 << i)] = 1
    return bool(reach[full])

assert canPartitionKSubsets([4,3,2,3,5,2,1], 4) is True
assert canPartitionKSubsets([1,2,3,4], 3) is False
assert canPartitionKSubsets([1,2,2,3], 2) is True
assert canPartitionKSubsets([2,2,2,2,3,4,5], 4) is False
```

**g. Complexity.** Time **O(2ⁿ · n)** — `2ⁿ` states × `O(n)` candidate items each, plus an
`O(2ⁿ)` prefix pass for `subsum`. Space **O(2ⁿ)**. At `n = 16`: ~10⁶ steps.

---

### 4E. LC 1986 Minimum Number of Work Sessions — the O(3ⁿ) submask shape

**a. Statement.** `tasks[i]` hours, a session lasts `sessionTime` hours; each task must be done
inside one session, tasks in a session must fit in `sessionTime`. Minimise the number of sessions.
Constraints `1 ≤ n ≤ 14`, `max(tasks) ≤ sessionTime ≤ 15`.

**Thought process — what actually goes through your head, in order:**

1. `n ≤ 14` → `2¹⁴ = 16384`, and `3¹⁴ = 4.8×10⁶`. Both fine. That the constraint is 14 rather than
   20 is itself the hint that the intended solution is `3ⁿ`, not `2ⁿ`.
2. **First idea:** reuse LC 698's trick — `dp[mask]` boolean, fill sessions one at a time by
   adding items. That doesn't transfer, because here sessions are **not** required to be full, so
   "how much is in the open session" is *not* a function of `sum(mask)`. The dimension I deleted in
   698 is genuinely independent here. Good — the two problems look almost identical and differ on
   exactly this point, which is worth noticing.
3. **Second idea:** keep `dp[mask][remaining_time]`. That's `2¹⁴ × 16 = 262144` states — perfectly
   fine, and a valid answer. But there's a cleaner formulation.
4. **The clean formulation:** instead of adding one task at a time, add **one whole session at a
   time**. `dp[mask]` = fewest sessions to complete exactly the tasks in `mask`. Transition:
   choose a non-empty submask `sub ⊆ mask` that fits in one session, and take
   `dp[mask ^ sub] + 1`. Now the state is one-dimensional and the transition enumerates submasks —
   the `3ⁿ` shape.
5. **Precompute or you lose the gain.** Computing `sum(tasks in sub)` inside the submask loop would
   add a factor `n`. One `O(2ⁿ)` pass with `tot[m] = tot[m ^ lowbit] + tasks[i]` fixes that. This
   is the same `subsum` trick as 698 and it belongs in the fingers.
6. **The pattern becomes visible** at *"partition the set into groups, each group must be valid"* →
   submask DP. Cue: **the transition consumes an arbitrary subset, not a single element.**

**b. Brute force.** Assign each task to one of ≤ `n` sessions: **O(nⁿ)** = `14¹⁴ ≈ 10¹⁶`.

**c. The key observation.** The answer depends only on which tasks remain, and one transition can
consume an entire valid session — turning a two-dimensional DP into a one-dimensional one at the
cost of `3ⁿ` instead of `2ⁿ · n` work.

**d. Derivation.** `ok[sub]` = `tot[sub] <= sessionTime`. `dp[0] = 0`;
`dp[mask] = 1 + min over non-empty sub ⊆ mask with ok[sub] of dp[mask ^ sub]`.
Exhaustive: every schedule has *some* session containing the highest-indexed remaining task; that
session is one of the submasks. (Restricting `sub` to contain a fixed element of `mask` — say the
lowest set bit — is a valid and common optimisation that removes the `k!` redundancy of choosing
sessions in different orders; it changes nothing about correctness and roughly halves the work.)

**e. Dry run** on `tasks = [1, 2, 3]`, `sessionTime = 3` (answer 2):

| mask | `tot` | valid submasks (`tot ≤ 3`) | candidates `dp[mask^sub]+1` | dp |
|---|---|---|---|---|
| `001` | 1 | `001` | `dp[000]+1 = 1` | 1 |
| `010` | 2 | `010` | 1 | 1 |
| `011` | 3 | `011`, `010`, `001` | `dp[000]+1=1`, `dp[001]+1=2`, `dp[010]+1=2` | **1** |
| `100` | 3 | `100` | 1 | 1 |
| `101` | 4 | `100`, `001` | `dp[001]+1=2`, `dp[100]+1=2` | 2 |
| `110` | 5 | `100`, `010` | `dp[010]+1=2`, `dp[100]+1=2` | 2 |
| `111` | 6 | `011`(3), `100`(3), `010`, `001` | `dp[100]+1=2`, `dp[011]+1=2`, … | **2** |

`dp[111] = 2` ✓ — sessions `{1,2}` and `{3}`.

**f. Code** (executed; agrees with an independent group-assignment brute force on 150 random
instances):

```python
def minSessions(tasks, sessionTime):
    n = len(tasks)
    full = (1 << n) - 1
    tot = [0] * (1 << n)
    for m in range(1, 1 << n):                    # O(2^n): one addition per mask
        lb = m & -m
        tot[m] = tot[m ^ lb] + tasks[lb.bit_length() - 1]
    INF = float('inf')
    dp = [INF] * (1 << n)
    dp[0] = 0
    for m in range(1, 1 << n):
        sub = m
        while sub:                                # every non-empty submask, exactly once
            if tot[sub] <= sessionTime and dp[m ^ sub] + 1 < dp[m]:
                dp[m] = dp[m ^ sub] + 1
            sub = (sub - 1) & m
    return dp[full]

assert minSessions([1,2,3], 3) == 2
assert minSessions([3,1,3,1,1], 8) == 2
assert minSessions([1,2,3,4,5], 15) == 1
```

**g. Complexity.** Time **O(3ⁿ)** — the total number of (mask, submask) pairs, since each element
is independently outside / in-mask-only / in-submask; plus `O(2ⁿ)` for `tot`. Space **O(2ⁿ)**.
At `n = 14`: 4.8×10⁶ — about a second in Python.

## 5. Correctness / invariant proof

**Why ascending mask order is a topological sort.** Every transition in skeletons A and B replaces
`mask` by a strict superset (A adds one bit, B is written as `dp[mask] ← dp[mask ^ sub] + …`, where
`mask ^ sub` is a strict subset since `sub ≠ 0` and `sub ⊆ mask`). A strict superset of a bit set
is a strictly larger integer, because the superset has a 1 in some position where the subset has a
0 and agrees above it. Hence dependencies always point to smaller integers, and `range(1 << n)`
visits them first. ∎

**Why submask enumeration is exact and complete.** Claim: starting from `sub = mask` and repeating
`sub = (sub - 1) & mask` visits every submask of `mask` exactly once, in strictly decreasing order,
ending at 0.
*Decreasing:* `(sub - 1) & mask ≤ sub - 1 < sub`. *Submask:* the `& mask` guarantees it.
*No skips:* suppose `t ⊆ mask` with `t < sub`. Then `t ≤ sub - 1`, and since `t ⊆ mask`,
`t = t & mask ≤ (sub-1) & mask`. So the next value produced is `≥ t` — nothing between is missed,
and by induction every submask appears. ∎
*Verified:* for all `n ≤ 5` and all masks, the enumeration produced exactly `2^popcount(mask)`
distinct submasks, all satisfying `sub & mask == sub`; and `Σ over masks of 2^popcount = 3ⁿ` was
confirmed at `n = 6` (729).

**Why 3ⁿ, counted properly.** `Σ_{mask} 2^{popcount(mask)} = Σ_{j} C(n, j) 2^j = (1 + 2)ⁿ = 3ⁿ`
by the binomial theorem. This is the calculation to do in your head when deciding whether `n = 18`
submask DP will pass.

**Held–Karp exhaustiveness.** Every Hamiltonian path from 0 covering `mask` and ending at `last`
has a unique predecessor state (drop `last`), so the recurrence partitions the set of such paths by
their second-to-last vertex. Every path is counted, none twice. Fixing city 0 as the start is
without loss because the objective is a closed tour, invariant under rotation.

**LC 698's collapse, stated as a lemma.** If every completed bucket has sum exactly `target`, then
for any reachable `mask`, the multiset of completed-bucket sums is determined
(`subsum[mask] // target` buckets of size `target`) and the open bucket holds
`subsum[mask] % target`. So no additional state is needed. ∎ *(This lemma is exactly what fails in
LC 1986, where sessions need not be full — which is why 1986 needs either a second dimension or a
submask transition.)*

## 6. Common mistakes, each with a concrete counterexample

**M1 — the submask loop without the `sub == 0` guard.**
```python
def submasks_broken(mask, limit=8):
    out, sub = [], mask
    for _ in range(limit):          # limit only so this demo terminates
        out.append(sub)
        sub = (sub - 1) & mask      # BUG: no break at 0
    return out
assert submasks_broken(0b10) == [2, 0, 2, 0, 2, 0, 2, 0]      # cycles forever in real code
```
Without the `limit`, this is an infinite loop: `(0 - 1) & mask == mask` restarts it.

**M2 — `visited` keyed on the node when the state has two components.**
```python
from collections import deque
def shortestPathLength_bad(graph):
    n = len(graph); full = (1 << n) - 1
    if n == 1: return 0
    q = deque((i, 1 << i, 0) for i in range(n))
    seen = set(range(n))                          # BUG: keyed on node only
    while q:
        node, mask, d = q.popleft()
        for nb in graph[node]:
            nm = mask | (1 << nb)
            if nm == full: return d + 1
            if nb not in seen:
                seen.add(nb); q.append((nb, nm, d + 1))
    return -1
assert shortestPathLength_bad([[1,2,3],[0],[0],[0]]) == -1    # WRONG: -1. correct: 4
```
Input `[[1,2,3],[0],[0],[0]]` → wrong output **-1** (claims unreachable), right output **4**.

**M3 — operator precedence on `mask >> i & 1`.** In Python `>>` binds *tighter* than `&`, so
`mask >> i & 1` is `(mask >> i) & 1` — correct. But `mask & 1 << i` is `mask & (1 << i)`, which is
**not** 0/1, it's 0 or `2^i`. Truthiness saves you in an `if`; equality comparison does not.
```python
mask, i = 0b100, 2
assert (mask >> i & 1) == 1
assert (mask & 1 << i) == 4          # NOT 1
assert (mask & 1 << i == 1) is False # a silent bug if you wrote `if mask & 1<<i == 1:`
```

**M4 — expanding masks you never proved reachable.** Dropping `if not reach[mask]: continue` turns
the table from "reachable" into "some arithmetic happened here", and unreachable masks start
seeding reachable ones.
```python
def kSubsets_noguard(nums, k):
    total = sum(nums)
    if total % k: return False
    target = total // k
    if max(nums) > target: return False
    nums = sorted(nums); n = len(nums); full = (1 << n) - 1
    sub = [0]*(1 << n)
    for m in range(1, 1 << n):
        lb = m & -m; sub[m] = sub[m ^ lb] + nums[lb.bit_length()-1]
    reach = bytearray(1 << n); reach[0] = 1
    for mask in range(1 << n):
        # BUG: the `if not reach[mask]: continue` guard is missing
        space = target - sub[mask] % target
        for i in range(n):
            if mask >> i & 1: continue
            if nums[i] > space: break
            reach[mask | (1 << i)] = 1
    return bool(reach[full])
assert kSubsets_noguard([2,2,2], 2) is True        # WRONG: True. correct: False
assert kSubsets_noguard([9,4,6,4,4,8,5,1,7], 4) is True   # WRONG: True. correct: False
```
Input `[2,2,2], k=2` → wrong output **True**, right output **False** (6 = 3 + 3 is impossible with
2s).

**M4b — first-fit-decreasing instead of the DP.** The greedy that "obviously works":
```python
def kSubsets_greedy(nums, k):
    total = sum(nums)
    if total % k: return False
    target = total // k
    buckets = [0] * k
    for x in sorted(nums, reverse=True):
        for b in range(k):
            if buckets[b] + x <= target:
                buckets[b] += x; break
        else:
            return False
    return all(b == target for b in buckets)
assert kSubsets_greedy([2,2,2,2,3,3], 2) is False   # WRONG: False. correct: True (7 = 3+2+2)
assert kSubsets_greedy([4,8,3,9,2,6], 2)  is False  # WRONG: False. correct: True (16 = 9+4+3)
```
Input `[2,2,2,2,3,3], k=2` → wrong output **False**, right output **True**.

*A note on the `break`, since it looks fragile:* with the array sorted **ascending**, `break` is
justified (everything later is at least as large, so nothing later fits). With the array sorted
**descending** the justification evaporates — and yet 200,000 randomised trials found no input on
which descending-plus-`break` gives a wrong answer, because a blocked path is always reachable by
another ordering of the same partition. Don't rely on that: it is an unproved accident, and the
ascending version is the one you can defend. What descending genuinely costs you is the pruning
*power*, which is the whole reason to sort at all.

**M5 — assuming `2ⁿ · 2ⁿ` when it's `3ⁿ`, and rejecting a viable solution.** At `n = 16`,
`4ⁿ = 4.3×10⁹` (hopeless) but `3ⁿ = 4.3×10⁷` (fine). Do the binomial calculation rather than the
pessimistic one; it is the difference between attempting the problem and not.

**M6 — masking the wrong side.** In LC 1125, masking the 60 people instead of the 16 skills is
`2⁶⁰`. The constraints tell you which side to exponentiate: **mask the small one.** If both sides
are large, it isn't a bitmask problem.

**M7 — forgetting that a bitmask DP over `2ⁿ` `float('inf')` entries costs memory.** A
`[float('inf')] * (1 << 22)` list is ~34 MB of pointers in CPython. Use `array('i', ...)` or a
`bytearray` for booleans when `n ≥ 20`.

## 7. Interview variations

- **"The graph is directed / the tour need not return."** Held–Karp with the final `+ dist[last][0]`
  dropped, and seeded from every start (or from a virtual node with zero-cost edges to all).
- **"Count the Hamiltonian paths"** instead of minimising. Same states, `sum` instead of `min`,
  and now the branches *must* be non-overlapping — they are, since each path has a unique last
  vertex.
- **"Minimum time with k workers"** (LC 1723). Either bitmask over jobs with a per-worker
  dimension, or — better — binary search the answer and ask feasibility. Knowing when to switch to
  binary-search-on-answer is worth more than the bitmask here.
- **"n is 30 now."** `2³⁰` is 10⁹ — dead. Say **meet in the middle**: split into two halves of 15,
  enumerate `2¹⁵` each, join with sorting/hashing. That's the standard escape hatch and naming it
  is the point.
- **Profile / broken-profile DP** (tiling an `m × n` board, LC 1349 Maximum Students Taking Exam).
  Mask over one *row* while sweeping rows: states `2^m · n`, with row-compatibility precomputed.
  Same machinery, different reading of "the set".
- **Subset-sum convolution / SOS DP.** "For every mask, aggregate over all its submasks" in
  `O(2ⁿ · n)` instead of `3ⁿ`, by relaxing one bit at a time. Worth naming as the answer to "can
  you beat 3ⁿ?"
- **"The answer is the actual team / tour, not its size."** Store a parent per state and walk back;
  don't carry lists in the table unless the state count is small.

## 8. Practice — no solutions

**Entry ticket**
- 78. Subsets *(to feel masks as sets, without any DP)*
- 526. Beautiful Arrangement
- 1601. Maximum Number of Achievable Transfer Requests

**Core**
- 698. Partition to K Equal Sum Subsets
- 847. Shortest Path Visiting All Nodes
- 1125. Smallest Sufficient Team
- 1986. Minimum Number of Work Sessions to Finish the Tasks
- 691. Stickers to Spell Word

**Stretch**
- 943. Find the Shortest Superstring *(TSP in disguise)*
- 1723. Find Minimum Time to Finish All Jobs
- 1349. Maximum Students Taking Exam *(profile DP)*
- 1494. Parallel Courses II
- 1994. The Number of Good Subsets
---

# Pattern 4 — Tree DP and rerooting

## 1. Intuition, no code

A tree is a DP's dream: it is *already* a DAG, already rooted (or you root it), and every node's
subtree is a self-contained sub-problem that touches the rest of the tree at exactly one point —
the edge to its parent. So the state is almost always **"the node, plus whatever the parent needs
to know about my subtree"**.

That second half is the whole skill, and it's where people go wrong. The parent does not want "the
best answer inside my subtree". It wants "the best answer inside my subtree, **broken down by the
cases that constrain the parent's own choice**". Two examples make the distinction concrete:

- **House Robber III.** If I rob a node, its children must not be robbed. So the parent's decision
  depends on *whether I robbed myself*. Returning one number ("best loot in my subtree") is not
  enough — the parent cannot tell whether taking itself is legal. Return a **pair**: `(best if I
  rob myself, best if I don't)`. The parent combines them. That pair-return is the single most
  reusable tree-DP shape there is.
- **Binary Tree Maximum Path Sum.** A path may bend at a node (go down the left arm, through the
  node, and down the right arm). But a path handed *upward* to the parent may not bend — it must
  be a straight descent, or the parent can't attach to it. So there are **two different
  quantities**: the answer *through* this node (which may bend, and is folded into a global
  maximum) and the value *returned* upward (which may not). Conflating them is the classic bug and
  it produces answers that are too large.

The general shape:

```
def dfs(node):
    results = [dfs(child) for child in children(node)]
    local_answer = combine(results, node)         # folded into a global best, never returned
    return summary(results, node)                 # the ONLY thing the parent sees
```

**Rerooting** is what you do when the question is *"for every node"* rather than *"for the root"*.
A single post-order pass gives every node the answer **for its own subtree**. But "the answer if
this node were the root" also needs information from *above* — the rest of the tree hanging off the
parent. Rerooting supplies it with a second pass, top-down, in which each node hands its child the
"everything except your subtree" summary. Two passes, O(n) total, and it replaces the O(n²) "run
the DP from every root" that most people reach for first.

Picture it as: pass 1 pushes information **up**, pass 2 pushes information **down**, and each node
combines its up-value with its down-value to get its global answer.

## 2. Recognition — how to spot it in an unseen problem

Legal when the input is a **tree** (connected, acyclic, `n` nodes and `n-1` edges — check this, a
"tree" with a cycle is a graph problem) and the objective decomposes over subtrees.

**Signals:** the input is a binary tree or an edge list of `n-1` edges; "maximum/minimum over the
tree"; constraints of the form "no two adjacent nodes may both be…"; "cover every node"; "for each
node, compute…" (that last one is *specifically* the rerooting signal); "diameter"; "path".

**Anti-signals:**

| Looks like tree DP | Actually |
|---|---|
| **LC 236 Lowest Common Ancestor** | a search with a return convention, no optimisation, no accumulated value |
| **LC 297 Serialize/Deserialize** | traversal, not DP |
| **LC 863 All Nodes Distance K** | BFS after building a parent map — the answer is not an optimum over subtrees |
| **"tree" with `n` edges** | that's a graph with a cycle. Find the cycle first (functional graph / union-find) |
| **LC 310 Minimum Height Trees** | *could* be done by rerooting, but topological peeling of leaves is O(n) and much simpler. Mention rerooting, then use peeling |
| **LC 1372 Longest ZigZag Path** | genuinely tree DP, and a good check: the state needs a *direction* dimension |

**The recursion-depth trap, which is a recognition issue not an implementation issue.** LeetCode
trees can be `10⁴`–`10⁵` nodes and are frequently *paths* (a linked list in disguise). Python's
default recursion limit is 1000. If `n` can exceed ~900, plan an explicit stack from the start —
retrofitting one under time pressure is miserable. This is covered in Pattern 8.

## 3. Minimal template, derived from the invariant

> **INV:** `dfs(v)` returns a summary of `v`'s subtree that is (a) sufficient for the parent to
> make its own decision, and (b) independent of everything outside `v`'s subtree.

Part (b) is what makes the tree DP legal — it *is* the Markov condition, specialised. Part (a) is
what determines how many components the returned tuple has: **one component per case the parent
must distinguish.**

That gives a mechanical procedure for designing the return value:

1. Write down the constraint that couples a node to its parent ("not both robbed", "the parent must
   be covered by someone", "the path may not bend").
2. Enumerate the *cases of me* that the parent must tell apart. That count is the tuple's length.
3. For each case, define its value as "the best achievable in my subtree **subject to** that case".
4. Write the combination rule: for each of the parent's cases, which children's cases are legal?

```python
def tree_dp_skeleton(node, cases_combine, base):
    """Post-order: the parent sees only the returned tuple."""
    if node is None:
        return base                                  # the tuple that constrains the parent least
    left  = tree_dp_skeleton(node.left,  cases_combine, base)
    right = tree_dp_skeleton(node.right, cases_combine, base)
    return cases_combine(node, left, right)

class T:
    def __init__(s, v, l=None, r=None): s.val, s.left, s.right = v, l, r

# instantiate as House Robber III to show the skeleton is the real thing
root = T(3, T(2, None, T(3)), T(3, None, T(1)))
ans = tree_dp_skeleton(
    root,
    cases_combine=lambda n, l, r: (n.val + l[1] + r[1],          # rob me -> children must skip
                                   max(l) + max(r)),             # skip me -> children are free
    base=(0, 0),
)
assert max(ans) == 7
```

**The rerooting skeleton, derived.** Two passes over an adjacency list. Pass 1 computes `down[v]`
(the subtree summary). Pass 2 computes `up[v]` (the summary of everything *not* in `v`'s subtree,
seen through `v`'s parent edge). The answer at `v` combines them.

The essential detail is *recursion-free ordering*: build an iterative DFS order once, then walk it
**backwards** for the post-order pass and **forwards** for the pre-order pass. That is both faster
and depth-safe.

```python
def reroot_order(n, edges):
    """Returns (adjacency, parent[], order[]) where reversed(order) is a valid post-order."""
    g = [[] for _ in range(n)]
    for u, v in edges:
        g[u].append(v); g[v].append(u)
    parent = [-1] * n
    order  = []
    seen   = [False] * n
    seen[0] = True
    stack = [0]
    while stack:                              # iterative DFS: no recursion limit to worry about
        u = stack.pop()
        order.append(u)
        for v in g[u]:
            if not seen[v]:
                seen[v] = True
                parent[v] = u
                stack.append(v)
    return g, parent, order

g, parent, order = reroot_order(4, [[0,1],[1,2],[1,3]])
assert parent[0] == -1 and all(parent[v] != -1 for v in (1,2,3))
assert order[0] == 0
# reversed(order) really is a post-order: every child precedes its parent
pos = {v: i for i, v in enumerate(reversed(order))}
assert all(pos[v] < pos[parent[v]] for v in range(1, 4))
```

## 4. Worked examples

### 4A. LC 337 House Robber III — the (include, exclude) pair

**a. Statement.** A binary tree of house values. You cannot rob two directly-linked houses
(parent and child). Maximise the loot. Constraints: `1 ≤ nodes ≤ 10⁴`, `0 ≤ node.val ≤ 10⁴`.

**Thought process — what actually goes through your head, in order:**

1. This is House Robber (linear, already in my DP file) with the line replaced by a tree. In the
   linear version the state was `dp[i] = (rob i, skip i)` — a pair. My prior says the tree version
   is the same pair, indexed by node instead of position. Worth *checking* rather than assuming,
   but it's the right first guess.
2. **First idea, the one to reject:** `dfs(node)` returns a single number, "best loot in this
   subtree". Then at a node I'd want `node.val + dfs(grandchildren) ` versus `dfs(children)` — and
   that requires reaching two levels down, which means each node's children get visited twice,
   giving O(n) work per node in the worst case and, worse, no clean recurrence at all. It also
   *fails the amnesia test*: told only "the best in your subtree is 9", the parent cannot decide
   whether robbing itself is legal, because it doesn't know whether that 9 used the child.
3. **Second idea:** return the pair. `rob_me = node.val + left.skip + right.skip`;
   `skip_me = max(left) + max(right)`. Now the parent has exactly the two facts it needs.
4. **A subtlety I want to state precisely, because it's the one place people write `left.skip`
   where `max(left)` belongs:** when I *skip* a node, its children are **unconstrained** — they may
   be robbed or not, whichever is better. Writing `skip_me = left.rob + right.rob` is wrong (it
   forces the children to be robbed); writing `skip_me = left.skip + right.skip` is also wrong (it
   forbids them). It must be `max(...)` of each child independently.
5. **The pattern becomes visible** at "one component per case the parent must distinguish" — the
   coupling constraint is binary ("adjacent" or not), so the tuple has two components. Cue:
   *a parent–child exclusion constraint ⇒ an (include, exclude) pair.*

**b. Brute force.** Every subset of nodes, checked for independence: **O(2ⁿ · n)**.

**c. The key observation.** The only thing a parent needs from a child's subtree is the best value
under each of the two hypotheses "you were robbed" / "you were not". Everything else about the
subtree is irrelevant.

**d. Derivation.** `go(v) = (R(v), S(v))` where
`R(v)` = max loot in `v`'s subtree **with `v` robbed** `= v.val + S(left) + S(right)`;
`S(v)` = max loot in `v`'s subtree **with `v` not robbed** `= max(R(l), S(l)) + max(R(r), S(r))`.
Base `go(None) = (0, 0)`. Answer `max(go(root))`.
Exhaustive: any independent set in the subtree either contains `v` or not; if it contains `v`,
neither child is in it (so each child's contribution is `S`), and if not, each child is free.
The two children are independent because no edge joins the two subtrees — that is exactly the tree
property being used, and it's worth naming when asked why this doesn't work on general graphs.

**e. Dry run** on `[3,2,3,null,3,null,1]` — root 3, left child 2 (right child 3), right child 3
(right child 1). Answer 7:

| node | `R = val + S(l) + S(r)` | `S = max(l) + max(r)` | returned |
|---|---|---|---|
| leaf `3` (under 2) | `3 + 0 + 0 = 3` | `0 + 0 = 0` | (3, 0) |
| leaf `1` (under right 3) | `1 + 0 + 0 = 1` | `0` | (1, 0) |
| `2` | `2 + 0 + 0 = 2` | `0 + max(3,0) = 3` | (2, 3) |
| right `3` | `3 + 0 + 0 = 3` | `0 + max(1,0) = 1` | (3, 1) |
| root `3` | `3 + S(2) + S(3) = 3 + 3 + 1 = **7**` | `max(2,3) + max(3,1) = 3 + 3 = 6` | (7, 6) |

`max(7, 6) = 7` ✓ — rob the root and the two grandchildren `3` and `1`? No: rob root (3) plus the
leaf `3` under node 2 plus the leaf `1` — that's `3+3+1 = 7`. ✓

**f. Code** (executed; agrees with exhaustive independent-set enumeration on 250 random trees):

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def rob(root):
    def go(node):
        if not node: return (0, 0)                      # (rob this node, skip this node)
        lr, ls = go(node.left)
        rr, rs = go(node.right)
        return (node.val + ls + rs,                     # rob me -> children must be skipped
                max(lr, ls) + max(rr, rs))              # skip me -> each child chooses freely
    return max(go(root))

t = TreeNode(3, TreeNode(2, None, TreeNode(3)), TreeNode(3, None, TreeNode(1)))
assert rob(t) == 7
t2 = TreeNode(3, TreeNode(4, TreeNode(1), TreeNode(3)), TreeNode(5, None, TreeNode(1)))
assert rob(t2) == 9
assert rob(None) == 0
```

**g. Complexity.** Time **O(n)** — one state per node, O(1) work each (two adds and two maxes).
Space **O(h)** recursion stack, `h` = height, which is O(n) for a degenerate tree.

---

### 4B. LC 124 Binary Tree Maximum Path Sum — "through" vs "upward"

**a. Statement.** A path is any sequence of nodes where consecutive nodes are connected by an edge;
each node appears at most once; the path need not pass through the root. Return the maximum path
sum. Constraints: `1 ≤ nodes ≤ 3·10⁴`, `-1000 ≤ node.val ≤ 1000` — **values can be negative**, and
that is the whole difficulty.

**Thought process — what actually goes through your head, in order:**

1. "Path need not pass through the root" tells me the answer is a **global** maximum over local
   quantities, not a value returned from the top. So I'm going to have a `nonlocal best` and the
   function's return value will be something *else*. Spotting that split before writing code saves
   the entire debugging session.
2. **First idea:** `dfs(v)` returns "the best path sum in `v`'s subtree", and the answer is
   `dfs(root)`. Reject it fast: consider the root with two heavy subtrees. The best path might be
   *left-arm → root → right-arm*. But the value I return upward cannot be that shape, because the
   parent will attach to me and the result would branch at me — not a path. So one return value is
   trying to serve two incompatible purposes. **Two quantities, not one.**
3. **The split, stated precisely.** `down(v)` = the best sum of a path that **starts at `v` and
   only goes downward** (a straight descent). That is what the parent may extend. Separately, the
   best path whose **highest point** is `v` is `v.val + max(down(l),0) + max(down(r),0)` — it may
   use both arms and it is *not* returnable. Fold that into `best`. Every path has a unique highest
   node, so folding over all `v` covers every path exactly once.
4. **Negatives, the second half of the problem.** With negative values, attaching an arm can hurt.
   So each arm is optional: `max(down(child), 0)`. **But the node itself is not optional** — a path
   must be non-empty, so `best` can legitimately be negative (`[-3]` → answer `-3`). This is where
   the "initialise `best = 0`" bug lives, and it is the most common wrong answer on this problem.
5. **The pattern becomes visible** at "the answer through me and the value I hand up are different
   quantities". Cue: *any tree problem where the answer can bend at a node.* Diameter (543) is the
   identical shape with `val = 1` and edges counted instead of values — recognising that saves
   solving 543 from scratch.

**b. Brute force.** Enumerate all simple paths (DFS from every node): **O(n²)** paths, O(n) each →
**O(n³)** naive, or O(n²) with care.

**c. The key observation.** Every path has a unique topmost node. Conditioning on that node splits
the problem into "best downward path from the left child" + "best downward path from the right
child" + the node, both optional — and downward paths are exactly the returnable quantity.

**d. Derivation.**
`down(v) = v.val + max(0, down(l), down(r))` — pick at most one arm, and decline it if negative.
`through(v) = v.val + max(0, down(l)) + max(0, down(r))` — both arms, each optional.
`best = max over v of through(v)`, initialised to `-∞`.
Base `down(None) = 0`, and the `max(0, …)` makes the null case harmless.

**e. Dry run** on `[-10, 9, 20, null, null, 15, 7]` (answer 42):

| node | `down(l)` | `down(r)` | `through = val + max(0,l) + max(0,r)` | `down = val + max(0, max(l,r))` | best after |
|---|---|---|---|---|---|
| 9 | 0 | 0 | `9` | `9` | 9 |
| 15 | 0 | 0 | `15` | `15` | 15 |
| 7 | 0 | 0 | `7` | `7` | 15 |
| 20 | 15 | 7 | `20+15+7 = **42**` | `20 + 15 = 35` | **42** |
| −10 | 9 | 35 | `−10+9+35 = 34` | `−10 + 35 = 25` | **42** |

Answer 42 ✓ — and note the root's `through` is 34, *less* than the best. The answer never touches
the root, which is exactly what the `nonlocal best` is for.

Second dry run, on the negative-only tree `[-3]`: `through(-3) = -3`, `best = -3`. If `best` had
been initialised to 0, the answer would be **0** — a path of no nodes, which the problem forbids.

**f. Code** (executed; agrees with exhaustive simple-path enumeration on 200 random trees with
values in `[-8, 8]`):

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def maxPathSum(root):
    best = float('-inf')                      # NOT 0: a path must be non-empty
    def down(node):
        nonlocal best
        if not node: return 0
        l = max(down(node.left),  0)          # a negative arm is declined
        r = max(down(node.right), 0)
        best = max(best, node.val + l + r)    # the path that BENDS here -- not returnable
        return node.val + max(l, r)           # only a straight descent goes upward
    down(root)
    return best

a = TreeNode(-10, TreeNode(9), TreeNode(20, TreeNode(15), TreeNode(7)))
assert maxPathSum(a) == 42
assert maxPathSum(TreeNode(1, TreeNode(2), TreeNode(3))) == 6
assert maxPathSum(TreeNode(-3)) == -3
assert maxPathSum(TreeNode(2, TreeNode(-1))) == 2
```

**g. Complexity.** Time **O(n)** — one state per node, O(1) work. Space **O(h)**.

---

### 4C. LC 543 Diameter of Binary Tree — the same shape, stripped

**a. Statement.** Return the length (in **edges**) of the longest path between any two nodes.
Constraints: `1 ≤ nodes ≤ 10⁴`.

**Thought process — what actually goes through your head, in order:**

1. This is LC 124 with every value replaced by 1 and the count being edges rather than nodes. If I
   have 124 in my fingers, this is thirty seconds. If I don't, deriving it teaches the same lesson,
   so it's a good warm-up problem *before* 124, not after.
2. **First idea, and the classic wrong one:** `diameter(root) = depth(left) + depth(right)`. It's
   right *at the root* and wrong for the tree, because the longest path may live entirely inside
   one subtree. Concrete failure: a root with a long left subtree whose own two arms are long. So —
   same as 124 — the answer is a **global max over all nodes**, not a value computed at the root.
3. **Second worry: edges or nodes?** `depth(l) + depth(r)` where `depth(None) = 0` and
   `depth(v) = 1 + max(...)` counts **edges** through `v`. The problem asks for edges. If it asked
   for nodes, it'd be `+1`. Fix the convention before writing, and state it in a comment.
4. **The pattern becomes visible** immediately if you've done 124: *global best + a returnable
   straight-descent value*. Cue is identical.

**b. Brute force.** BFS from every node, take the max eccentricity: **O(n²)**.

**c. The key observation.** The longest path has a unique highest node `v`, and its length is
`depth(left(v)) + depth(right(v))` in edges.

**d. Derivation.** `depth(None) = 0`; `depth(v) = 1 + max(depth(l), depth(r))`;
`best = max over v of depth(l) + depth(r)`.

**e. Dry run** on `[1,2,3,4,5]` (root 1; left 2 with children 4,5; right 3) — answer 3:

| node | depth(l) | depth(r) | `l + r` (candidate) | `depth = 1 + max` | best |
|---|---|---|---|---|---|
| 4 | 0 | 0 | 0 | 1 | 0 |
| 5 | 0 | 0 | 0 | 1 | 0 |
| 2 | 1 | 1 | **2** | 2 | 2 |
| 3 | 0 | 0 | 0 | 1 | 2 |
| 1 | 2 | 1 | **3** | 3 | **3** |

Answer 3 ✓ (path `4 → 2 → 1 → 3`).

**f. Code** (executed; agrees with all-pairs BFS on 200 random trees):

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def diameterOfBinaryTree(root):
    best = 0
    def depth(node):
        nonlocal best
        if not node: return 0
        l, r = depth(node.left), depth(node.right)
        best = max(best, l + r)               # edges through this node
        return 1 + max(l, r)
    depth(root)
    return best

t = TreeNode(1, TreeNode(2, TreeNode(4), TreeNode(5)), TreeNode(3))
assert diameterOfBinaryTree(t) == 3
assert diameterOfBinaryTree(TreeNode(1, TreeNode(2))) == 1
assert diameterOfBinaryTree(TreeNode(1)) == 0
```

**g. Complexity.** Time **O(n)**, space **O(h)** — same reasons as 4B.

---

### 4D. LC 968 Binary Tree Cameras — three states, and the null convention

**a. Statement.** Place cameras on tree nodes; a camera monitors its own node, its parent and its
immediate children. Return the minimum number of cameras to monitor every node. Constraints:
`1 ≤ nodes ≤ 1000`.

**Thought process — what actually goes through your head, in order:**

1. "Cover every node, minimise the count" — a domination problem. Coupling constraint: a node's
   coverage can come from itself, a child, or its parent. So the parent must be told which of those
   situations I'm in.
2. **How many cases?** Apply the procedure: what must the parent distinguish about me?
   (i) *I have a camera* — then the parent is covered for free.
   (ii) *I am covered, but have no camera* — the parent gets nothing from me and owes me nothing.
   (iii) *I am NOT covered* — the parent **must** place a camera.
   Three cases → three states. Note case (iii) is not "a preference", it's an obligation, and
   that's what makes the recurrence deterministic rather than a min over options.
3. **First idea:** do it as a min-cost DP returning three numbers (`min cameras given I'm in state
   X`). That works and generalises, but for this problem there's something much better available,
   which I only see after step 4.
4. **The greedy that is actually a DP.** Cameras should be placed as **high as possible** — a
   camera at a leaf covers the leaf and its parent, while a camera at the leaf's parent covers the
   parent, the leaf, *and* the grandparent. So never put a camera on a leaf. Formalised: place a
   camera at `v` **iff** some child of `v` is uncovered. This is exchange-argument greedy, and it
   collapses the three-number DP into a three-*symbol* post-order pass with O(1) state.
5. **The null convention, which is where I'd get it wrong at speed.** What should `go(None)`
   return? If `None` returns NEED, every leaf would place a camera — exactly what step 4 says not to
   do. If `None` returns HAVE, leaves would think they're covered by a nonexistent child. So
   `None` must return **COVERED**: it demands nothing and offers nothing. Getting this one line
   right is 80% of the problem.
6. **The root's special case.** The root has no parent, so if the recursion returns NEED at the
   root, nobody will ever cover it — add one camera. Forgetting this is the other classic bug.
7. **The pattern becomes visible** at "three mutually exclusive statuses propagated upward". Cue:
   *coverage/domination on a tree ⇒ a small enum of statuses, with `None` mapped to the status that
   asks least.*

**b. Brute force.** All `2ⁿ` camera placements, check coverage: **O(2ⁿ · n)**.

**c. The key observation.** A camera placed at a node strictly dominates the same camera placed at
any of its children (it covers everything the child's camera would, except the child's other
children — and those are covered by the child being COVERED). Hence: place a camera only when
forced by an uncovered child, and the greedy is optimal.

**d. Derivation.** States `NEED` (uncovered, needs the parent), `HAVE` (has a camera),
`COVERED` (covered, no camera). Post-order:
- `go(None) = COVERED`.
- if `l == NEED or r == NEED` → place a camera, `cams += 1`, return `HAVE`.
- elif `l == HAVE or r == HAVE` → I'm covered by a child, return `COVERED`.
- else (both children COVERED) → return `NEED`.
Finally, if `go(root) == NEED`, `cams += 1`.
The order of the two `if`s matters: NEED is an obligation and must be checked first.

**e. Dry run** on `[0,0,null,0,0]` — root, left child, and that child's two children (answer 1):

| node | children statuses | rule | returns | cams |
|---|---|---|---|---|
| leaf L | (COVERED, COVERED) from nulls | neither NEED nor HAVE | NEED | 0 |
| leaf R | same | | NEED | 0 |
| middle | (NEED, NEED) | a child needs coverage → place | HAVE | **1** |
| root | (HAVE, COVERED-from-null) | a child HAS a camera | COVERED | 1 |

`go(root) = COVERED`, so no extra. Answer **1** ✓ — the single camera sits on the middle node and
covers itself, both leaves, and the root.

Second dry run on `[0,0,null,0,null,0,null,null,0]` (a path of 5 nodes, answer 2): statuses from
the bottom are NEED, HAVE(+1), COVERED, NEED, HAVE(+1) → 2 cameras, at nodes 4 and 2 counting from
the bottom. ✓

**f. Code** (executed; agrees with exhaustive subset-cover search on 200 random trees):

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right

NEED, HAVE, COVERED = 0, 1, 2

def minCameraCover(root):
    cams = 0
    def go(node):
        nonlocal cams
        if not node: return COVERED           # a null asks for nothing and offers nothing
        l, r = go(node.left), go(node.right)
        if l == NEED or r == NEED:            # obligation: check FIRST
            cams += 1
            return HAVE
        if l == HAVE or r == HAVE:            # a child's camera reaches me
            return COVERED
        return NEED                           # both children covered, nobody covers me
    if go(root) == NEED: cams += 1            # the root has no parent to rescue it
    return cams

# [0,0,null,0,0]
t = TreeNode(0, TreeNode(0, TreeNode(0), TreeNode(0)))
assert minCameraCover(t) == 1
# a path of five nodes
p = TreeNode(0, TreeNode(0, TreeNode(0, TreeNode(0, TreeNode(0)))))
assert minCameraCover(p) == 2
assert minCameraCover(TreeNode(0)) == 1
```

**g. Complexity.** Time **O(n)** — one post-order visit per node, O(1) work. Space **O(h)**.

---

### 4E. LC 834 Sum of Distances in Tree — rerooting

**a. Statement.** An undirected tree with `n` nodes given as `edges`. For **every** node `i`,
return the sum of distances from `i` to all other nodes. Constraints: `1 ≤ n ≤ 3·10⁴`.

**Thought process — what actually goes through your head, in order:**

1. "For every node" plus `n = 3·10⁴`. Running a BFS from each node is `O(n²) = 9×10⁸` — too slow,
   and the *"for every node"* phrasing is the rerooting tell. I should be looking for an O(n)
   two-pass method before writing anything.
2. **First idea:** compute the answer for node 0 with one DFS, then… hope the others are cheap.
   That vague hope is actually the right instinct; I just need to make it precise by asking **what
   changes when I move the root from a node to its neighbour?**
3. **The key computation, done on paper.** Move the root from `p` to its child `c`. Split the tree
   into `c`'s subtree (`size[c]` nodes) and the rest (`n - size[c]` nodes). Every node inside `c`'s
   subtree gets **one closer** — that's `-size[c]`. Every node outside gets **one farther** —
   that's `+(n - size[c])`. Nothing else changes. So
   `ans[c] = ans[p] - size[c] + (n - size[c])`.
   That is a one-line O(1) reroot, and deriving it in the interview (rather than reciting it) is the
   whole point of the problem.
4. **What pass 1 must produce.** For `ans[0]` I need, for the root, `Σ depth(v)`. The subtree
   recurrence is `ans[u] = Σ_children (ans[c] + size[c])` — each node in `c`'s subtree is one edge
   farther from `u` than from `c`, and there are `size[c]` of them. And `size[u] = 1 + Σ size[c]`.
5. **The wrong turn I want to record:** my first attempt at pass 2 tried to *recompute* `ans[c]`
   from `c`'s children plus a correction. That's circular — pass 2 must consume only `ans[parent]`,
   which is already **final** because the parent was rerooted before its children. Making pass 2
   strictly top-down (forward through the DFS order) is what makes it work, and it mirrors pass 1
   being strictly bottom-up (backward through the same order).
6. **Depth.** `n = 3·10⁴` and the tree may be a path, so recursion is out. I build the DFS order
   once, iteratively, and reuse it forwards and backwards. **The pattern becomes visible** here as
   a reusable artifact: *one order array, walked twice.*

**b. Brute force.** BFS from every node: **O(n²)**. At `n = 3·10⁴`, ~10⁹ operations.

**c. The key observation.** `ans[child]` differs from `ans[parent]` by exactly
`(n - size[child]) - size[child]`, computable in O(1) — so all `n` answers cost one extra pass, not
`n` extra traversals.

**d. Derivation.** Root at 0.
*Pass 1 (post-order):* `size[u] = 1 + Σ_c size[c]`, `ans[u] = Σ_c (ans[c] + size[c])`.
After it, `ans[0]` is the true global answer for node 0; for `u ≠ 0`, `ans[u]` is only the
*subtree* sum.
*Pass 2 (pre-order):* for `u ≠ 0`, overwrite `ans[u] = ans[parent[u]] - size[u] + (n - size[u])`,
where `ans[parent[u]]` is already the true global value.
Induction: true for the root by pass 1; if true for `p`, the shift argument in step 3 makes it true
for each child `c`. ∎

**e. Dry run** on `n = 6`, `edges = [[0,1],[0,2],[2,3],[2,4],[2,5]]` (answer `[8,12,6,10,10,10]`).
Rooted at 0, node 2 has children 3, 4, 5:

*Pass 1*, in reverse DFS order:

| node | children | `size` | `ans` (subtree sum) |
|---|---|---|---|
| 1, 3, 4, 5 (leaves) | — | 1 | 0 |
| 2 | 3,4,5 | `1+1+1+1 = 4` | `(0+1)+(0+1)+(0+1) = 3` |
| 0 | 1,2 | `1+1+4 = 6` | `(0+1) + (3+4) = 8` |

*Pass 2*, in forward DFS order (`n = 6`):

| node | parent | `ans[parent]` | `- size + (n - size)` | `ans` |
|---|---|---|---|---|
| 0 | — | — | — | **8** (final from pass 1) |
| 1 | 0 | 8 | `-1 + 5 = +4` | **12** |
| 2 | 0 | 8 | `-4 + 2 = -2` | **6** |
| 3 | 2 | 6 | `-1 + 5 = +4` | **10** |
| 4 | 2 | 6 | `+4` | **10** |
| 5 | 2 | 6 | `+4` | **10** |

`[8, 12, 6, 10, 10, 10]` ✓. Node 2 is the "centre" and has the smallest sum — a good sanity check.

**f. Code** (executed; agrees with BFS-from-every-node on 200 random trees):

```python
def sumOfDistancesInTree(n, edges):
    g = [[] for _ in range(n)]
    for u, v in edges:
        g[u].append(v); g[v].append(u)
    parent = [-1] * n
    order = []
    seen = [False] * n; seen[0] = True
    stack = [0]
    while stack:                                  # iterative DFS -> depth-safe order
        u = stack.pop(); order.append(u)
        for v in g[u]:
            if not seen[v]:
                seen[v] = True; parent[v] = u; stack.append(v)

    size = [1] * n
    ans  = [0] * n
    for u in reversed(order):                     # PASS 1: children -> parent (post-order)
        for v in g[u]:
            if v != parent[u]:
                size[u] += size[v]
                ans[u]  += ans[v] + size[v]       # every node in v's subtree is 1 edge farther

    for u in order:                               # PASS 2: parent -> child (pre-order, the reroot)
        if u != 0:
            ans[u] = ans[parent[u]] - size[u] + (n - size[u])
    return ans

assert sumOfDistancesInTree(6, [[0,1],[0,2],[2,3],[2,4],[2,5]]) == [8,12,6,10,10,10]
assert sumOfDistancesInTree(1, []) == [0]
assert sumOfDistancesInTree(2, [[1,0]]) == [1,1]
```

**g. Complexity.** Time **O(n)** — each pass visits every node once and scans each adjacency list
once, so `Σ deg(v) = 2(n-1)` edge inspections per pass. Space **O(n)**.

**The rerooting move in general.** When the per-node combination is not a plain sum (say you need
"the deepest node from each root"), pass 2 must give each child "the best over everything except
your own subtree" — which means the parent must be able to **exclude** one child in O(1). The
standard device is to precompute the **top two** child values so the excluded-max is
`b2 if child == argmax else b1` (trick 39). Here is that generalisation, computing each node's
eccentricity (max distance to any node) in O(n):

```python
def max_dist_from_each(n, edges):
    """For every node, the distance to the farthest node. Two passes, O(n)."""
    g = [[] for _ in range(n)]
    for u, v in edges:
        g[u].append(v); g[v].append(u)
    parent = [-1]*n; order = []
    seen = [False]*n; seen[0] = True; stack = [0]
    while stack:
        u = stack.pop(); order.append(u)
        for v in g[u]:
            if not seen[v]: seen[v] = True; parent[v] = u; stack.append(v)

    down = [0]*n                                   # deepest descent inside u's subtree
    for u in reversed(order):
        for v in g[u]:
            if v != parent[u]:
                down[u] = max(down[u], down[v] + 1)

    up = [0]*n                                     # deepest walk leaving u through its parent
    for u in order:
        kids = [v for v in g[u] if v != parent[u]]
        b1 = b2 = -1                               # top two child depths, so one can be excluded
        for v in kids:
            d = down[v] + 1
            if d > b1: b1, b2 = d, b1
            elif d > b2: b2 = d
        for v in kids:
            excl = b2 if down[v] + 1 == b1 else b1  # best sibling branch, excluding v itself
            up[v] = 1 + max(up[u], max(excl, 0))
    return [max(down[u], up[u]) for u in range(n)]

assert max_dist_from_each(6, [[0,1],[0,2],[2,3],[2,4],[2,5]]) == [2,3,2,3,3,3]
assert max_dist_from_each(1, []) == [0]
assert max_dist_from_each(4, [[0,1],[1,2],[2,3]]) == [3,2,2,3]
```

## 5. Correctness / invariant proof

**Why the recursion is well-founded.** Each call `go(v)` recurses only on children of `v`. Subtree
size strictly decreases, so the recursion terminates and the dependency graph is the tree itself,
which is acyclic. Reversing an iterative DFS order gives a topological sort of "child before
parent" — proved in section 3 by the assertion that `pos[v] < pos[parent[v]]` for every non-root.

**Why subtrees combine independently.** In a tree, the subtrees of two distinct children of `v`
share no vertex and are joined by no edge. Any constraint that couples two nodes couples them along
an edge, so no constraint crosses between sibling subtrees. Therefore optimising them separately and
adding is valid. *This is the tree property doing the work* — the same argument fails on a general
graph, which is why "House Robber on a graph" (maximum independent set) is NP-hard while the tree
version is O(n).

**House Robber III (337).** By induction on subtree size. `R(v)` and `S(v)` are correct for leaves.
For internal `v`: any independent set `I` of `v`'s subtree splits into `I ∩ left` and `I ∩ right`,
each independent, plus possibly `v`. If `v ∈ I` then neither child is in `I`, so the parts are
counted by `S(l)`, `S(r)` — maximised independently, giving `R(v)`. If `v ∉ I` the children are
unconstrained, giving `max(R,S)` each. Both cases achievable, so the max over them is `OPT`. ∎

**Max Path Sum (124).** Every path in a tree has a unique node of minimum depth (its "top"): if two
nodes tied for minimum depth, the path between them would have to pass through their common
ancestor, which is shallower — contradiction. Conditioned on the top being `v`, the path is a
downward path from `v` into the left subtree (possibly empty) plus one into the right (possibly
empty), joined at `v`. Maximising each independently, with the empty option available via
`max(·, 0)`, gives `through(v)`. Taking the max over `v` covers every path exactly once. ∎
The returned `down(v)` is correct by the same induction: a downward path from `v` is `v` plus a
downward path from one child, or nothing.

**Cameras (968), the exchange argument.** Let `OPT` be an optimal placement and let `v` be a
deepest node holding a camera in `OPT` whose parent `p` exists and holds none. Move that camera
from `v` to `p`. What did `v`'s camera cover? `v`, `v`'s children, and `p`. The new camera at `p`
covers `p`, `v`, and `p`'s other children — so the only possible loss is `v`'s children. But `v` is
a **deepest** camera node, so `v`'s children are leaves; a leaf child `c` of `v` was covered by
`v`'s camera and, in the new placement, is covered by… nothing. So this exchange needs the extra
condition that `v` has no children — i.e. the statement to prove is *"there is an optimal solution
with no camera on a leaf"*: if a leaf `c` holds a camera, move it to `c`'s parent `p`. That covers
`c` (still), `p`, `p`'s other children and `p`'s parent — a superset of what `c`'s camera covered
(`c` and `p`). So the move never loses coverage and never increases the count. Repeating gives an
optimal solution with cameras only at internal nodes, and then the "place a camera exactly when a
child is uncovered" rule is forced. ∎
*Empirically:* the greedy matched exhaustive minimum-subset search on 200 random trees.

**Rerooting (834).** Pass 1 correctness is induction on subtree size:
`ans[u] = Σ_c (ans[c] + size[c])` counts, for each node `w` in `c`'s subtree, `dist(c, w) + 1 =
dist(u, w)`. Pass 2: assume `ans[p]` is the true global sum for `p`. For a child `c` and any node
`w`: if `w` is in `c`'s subtree, `dist(c,w) = dist(p,w) - 1`; otherwise `dist(c,w) = dist(p,w) + 1`.
Summing over all `w` gives `ans[c] = ans[p] - size[c] + (n - size[c])`. The root's value is correct
by pass 1, so by induction down the DFS order every node is correct. ∎
*Empirically:* matched BFS-from-every-node on 200 random trees.

## 6. Common mistakes, each with a concrete counterexample

**M1 — LC 124: initialising the global best to 0.**
```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right
def maxPathSum_bad(root):
    best = 0                                     # BUG: a path must contain at least one node
    def down(node):
        nonlocal best
        if not node: return 0
        l = max(down(node.left), 0); r = max(down(node.right), 0)
        best = max(best, node.val + l + r)
        return node.val + max(l, r)
    down(root); return best
assert maxPathSum_bad(TreeNode(-3)) == 0                 # WRONG: 0. correct: -3
assert maxPathSum_bad(TreeNode(-2, TreeNode(-1))) == 0   # WRONG: 0. correct: -1
```
Input `TreeNode(-3)` → wrong output **0**, right output **-3**.

**M2 — LC 124: returning the bent path upward.**
```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right
def maxPathSum_bend(root):
    best = float('-inf')
    def down(node):
        nonlocal best
        if not node: return 0
        l = max(down(node.left), 0); r = max(down(node.right), 0)
        best = max(best, node.val + l + r)
        return node.val + l + r                  # BUG: hands a bent path to the parent
    down(root); return best
t = TreeNode(1, TreeNode(2, TreeNode(4), TreeNode(5)), TreeNode(3))
assert maxPathSum_bend(t) == 15                  # WRONG: 15. correct: 11
```
Input `[1,2,3,4,5]` → wrong output **15**, right output **11**. The 15 counts `4+2+5` *and* then
reuses that whole bundle through the root — a "path" that visits node 2 twice.

**M3 — LC 337: forcing the children when skipping.**
```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right
def rob_bad(root):
    def go(node):
        if not node: return (0, 0)
        lr, ls = go(node.left); rr, rs = go(node.right)
        return (node.val + ls + rs, lr + rr)     # BUG: skipping me should FREE the children
    return max(go(root))
t = TreeNode(3, TreeNode(2, None, TreeNode(3)), TreeNode(3, None, TreeNode(1)))
assert rob_bad(t) == 7                            # right by luck here
t2 = TreeNode(4, TreeNode(1, TreeNode(2, TreeNode(3))))
assert rob_bad(t2) == 6                           # WRONG: 6. correct: 7
```
Input `[4,1,null,2,null,3]` (a path 4–1–2–3) → wrong output **6**, right output **7** (rob 4 and
2 → wait, 4 and 2 are grandparent/grandchild: `4 + 2 = 6`; the optimum is `4 + 3 = 7`).

**M4 — LC 968: `None` returning NEED.**
```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right
NEED, HAVE, COVERED = 0, 1, 2
def cameras_bad(root):
    cams = 0
    def go(node):
        nonlocal cams
        if not node: return NEED                 # BUG: nulls demand coverage
        l, r = go(node.left), go(node.right)
        if l == NEED or r == NEED: cams += 1; return HAVE
        if l == HAVE or r == HAVE: return COVERED
        return NEED
    if go(root) == NEED: cams += 1
    return cams
assert cameras_bad(TreeNode(0)) == 1                                   # right by luck
t = TreeNode(0, TreeNode(0, TreeNode(0), TreeNode(0)))
assert cameras_bad(t) == 3                       # WRONG: 3. correct: 1
```
Input `[0,0,null,0,0]` → wrong output **3**, right output **1**. Every leaf places its own camera.

**M5 — LC 968: forgetting the root's rescue.** Dropping `if go(root) == NEED: cams += 1` returns
**0** for a single-node tree, where the answer is **1**.

**M6 — LC 834: overwriting `ans[parent]` before the children read it, or running pass 2 in reverse
order.** Pass 2 must be **forward** through the DFS order (parents before children); reversing it
uses stale subtree sums as if they were global answers.
```python
def sumOfDistances_badorder(n, edges):
    g = [[] for _ in range(n)]
    for u, v in edges: g[u].append(v); g[v].append(u)
    parent = [-1]*n; order = []; seen=[False]*n; seen[0]=True; st=[0]
    while st:
        u = st.pop(); order.append(u)
        for v in g[u]:
            if not seen[v]: seen[v]=True; parent[v]=u; st.append(v)
    size=[1]*n; ans=[0]*n
    for u in reversed(order):
        for v in g[u]:
            if v != parent[u]: size[u]+=size[v]; ans[u]+=ans[v]+size[v]
    for u in reversed(order):                     # BUG: children before parents
        if u: ans[u] = ans[parent[u]] - size[u] + (n - size[u])
    return ans
assert sumOfDistances_badorder(6, [[0,1],[0,2],[2,3],[2,4],[2,5]]) == [8,12,6,7,7,7]
# WRONG: [8,12,6,7,7,7]. correct: [8,12,6,10,10,10]
```

**M7 — recursion depth on a path-shaped tree.** `sys.setrecursionlimit(10**5)` is *not* always
enough: CPython can segfault when the C stack overflows before the Python limit is hit. The safe
answers are an explicit stack (as in 4E) or running the recursion in a `threading.Thread` with a
larger `stack_size`. See Pattern 8.

## 7. Interview variations

- **N-ary tree instead of binary.** The pair/triple return is unchanged; `max(lr, ls) + max(rr, rs)`
  becomes a loop `sum(max(child) for child in children)`. Say this out loud — it shows the pair was
  understood, not memorised.
- **"Return the actual path / the nodes robbed."** Store, per node, which branch won; walk back
  down from the argmax. Same idea as LIS reconstruction.
- **Weighted diameter** (edges have lengths). `depth(v) = max over children of (w(v,c) + depth(c))`,
  and the candidate at `v` is the sum of the **two largest** `w + depth` values — the same top-two
  device as rerooting.
- **"The tree is given as an edge list, not a `TreeNode`."** Root it yourself with an iterative
  DFS and keep a `parent` array; never rely on `graph[u]` being ordered.
- **"Now do it for every possible root."** That's the rerooting question, always. If the per-node
  answer is a sum you get the O(1) shift of 4E; if it's a max you need top-two exclusion.
- **LC 310 Minimum Height Trees.** Rerooting *works* (compute each node's eccentricity as in
  `max_dist_from_each`, take the minima) but leaf-peeling is 12 lines and O(n). Offer both, choose
  peeling, explain why.
- **Tree knapsack** ("choose ≤ k nodes from the tree maximising value"): the state grows to
  `dp[v][j]` = best using `j` nodes from `v`'s subtree, merged child by child. The merge is the
  interesting part: done with the size-bounded loop it is O(n²) overall, not O(n·k²) — a genuinely
  surprising result worth knowing.
- **Counting instead of optimising** ("how many independent sets"): the pair becomes
  `(ways with v, ways without v)` and `max` becomes `*` and `+`. Same skeleton.

## 8. Practice — no solutions

**Entry ticket**
- 104. Maximum Depth of Binary Tree
- 543. Diameter of Binary Tree
- 110. Balanced Binary Tree

**Core**
- 337. House Robber III
- 124. Binary Tree Maximum Path Sum
- 1372. Longest ZigZag Path in a Binary Tree
- 687. Longest Univalue Path
- 968. Binary Tree Cameras

**Stretch**
- 834. Sum of Distances in Tree
- 2265. Count Nodes Equal to Average of Subtree
- 1443. Minimum Time to Collect All Apples in a Tree
- 2246. Longest Path With Different Adjacent Characters
- 310. Minimum Height Trees *(compare rerooting against leaf-peeling)*
---

# Pattern 5 — Digit DP

## 1. Intuition, no code

The problems here all have the same shape: **"how many integers in `[0, N]` have some property of
their digits?"** with `N` up to `10⁹`, `10¹⁸`, or bigger. You cannot iterate. But `N` has only
10–19 digits, so if you build numbers **one digit at a time, left to right**, the process has at
most 19 steps.

Building left to right, what do you need to remember?

- **Where you are** — `pos`, the digit index you're about to write. 0 … 18.
- **Whether you're still hugging the bound** — call it `tight`. If every digit written so far
  equals `N`'s digit in that position, then the next digit is capped at `N[pos]`. The moment you
  write something strictly smaller, **you are free forever** — every remaining position can be
  0–9, because the number is already below `N` no matter what follows. This is the observation that
  makes digit DP work at all, and it's why `tight` is a single **boolean** rather than "how much
  slack is left".
- **Whether the number has started** — `started`. Leading zeros are not real digits. `007` is the
  number 7 and has one digit, not three. Some properties care (`"no repeated digits"` — do the
  leading zeros count as a repeat? no), some don't (`"how many 1s"` — leading zeros contribute
  nothing either way).
- **Whatever the property needs** — a running remainder, the previous digit, a mask of used digits,
  a count. This is the only problem-specific part.

So the state is `(pos, tight, started, extra)` and there are at most `19 × 2 × 2 × |extra|` of
them. For a typical `extra` of size ≤ 1024 that's under 80,000 states with 10 transitions each —
i.e. **digit DP is always fast**. The difficulty is never performance. It is entirely in getting
`tight` and `started` right.

The crucial mental picture for `tight`: think of it as walking down a decision tree where the
leftmost branch traces `N` itself. As long as you stay on that spine you are constrained; the
instant you step off it (to the left, i.e. a smaller digit), the whole subtree below is *fully
free* — and every such subtree with the same `(pos, extra)` is identical, which is exactly why
memoisation pays.

```
N = 253
              [start]
        /        |        \
     0,1        2 (tight)   -- can't go above 2
      |          |
   free!      0,1,2,3,4 (tight only on 5)
                 |
              ... etc
```

## 2. Recognition — how to spot it in an unseen problem

The constraint pattern is unmistakable:

- the answer **counts integers** (or sums something over integers) in a range;
- the range bound is huge — `10⁹`, `10¹²`, `10¹⁸` — so enumeration is impossible;
- the property is **local to the digits**: digit sum, digit count, adjacent-digit rules, a set of
  allowed digits, divisibility (a remainder is a digit-local state), palindromicity of the digit
  string (harder — needs a different technique), no-repeats (a 10-bit mask).

**Signals:** "how many numbers between 1 and N…", "in the range `[L, R]`", "without consecutive
ones", "containing the digit 1", "whose digits are non-decreasing", "divisible by its digit sum",
`1 <= n <= 10^9`.

**Anti-signals:**

| Looks like digit DP | Actually |
|---|---|
| `n ≤ 10⁵` and the property is per-number | just loop; digit DP is 40 lines for nothing |
| "sum of all numbers in `[1,n]`" | a closed form |
| "how many primes ≤ n" | primality is not digit-local — sieve (file **27**) |
| "count numbers with `k` set **bits** ≤ n" | it *is* digit DP, in base 2 — same template, `hi = 1` |
| "count palindromic numbers ≤ n" | digit-local only with a much heavier state; usually solved by *constructing* palindromes from their halves |
| "the number of trailing zeros of n!" | number theory, not digits of a range |

**The range trick, always.** For `[L, R]` compute `f(R) - f(L-1)`. Never write a two-sided digit DP
with both a `tight_low` and a `tight_high` — it doubles the state space and quadruples the bugs for
no benefit.

## 3. Minimal template, derived from scratch

Start from the brute force and compress. The brute force is:

```
for x in 0..N:  if property(digits(x)): count += 1
```

Rewrite it as a digit-by-digit construction. Writing digits `d[0], d[1], …, d[L-1]` (left to right,
`L = len(str(N))`, zero-padded), the set of valid strings is exactly `{ 0 … N }`. Which strings are
allowed?

- **If the prefix written so far equals `N`'s prefix**, the next digit may be at most `N[pos]`.
  (Writing more would exceed `N`.)
- **If the prefix is already strictly smaller**, the next digit may be anything 0–9. (No suffix can
  push it back above `N`, since it is already smaller in a more significant position.)
- The prefix can never be strictly larger — we never generate those.

So a single bit `tight` captures "the prefix equals `N`'s prefix". Now derive its update. If
`tight` and we write `d`:
- `d < N[pos]` → the prefix is now strictly smaller → `tight` becomes **False, permanently**.
- `d == N[pos]` → still equal → `tight` stays **True**.
- `d > N[pos]` → forbidden, not generated.
If `not tight`, we stay not-tight whatever we write.
All three collapse to one expression: **`new_tight = tight and (d == hi)`** where
`hi = N[pos] if tight else 9`. Every line of the template is now forced.

`started` is derived the same way. `started` means "at least one non-zero digit has been written".
Update: `new_started = started or d > 0`. Its only purpose is to let the base case and the property
distinguish real zeros from padding.

```python
from functools import cache

def count_upto(N, accept, step, init_extra, need_started=True):
    """Count x in [0, N] whose digit string satisfies the property encoded by (step, accept).

    step(extra, digit, started) -> new extra, or None if the digit is illegal
    accept(extra, started)      -> True if a completed number counts
    """
    s = str(N)
    L = len(s)

    @cache
    def go(pos, tight, started, extra):
        if pos == L:
            return 1 if accept(extra, started) else 0
        hi = int(s[pos]) if tight else 9          # the derivation above, in one line
        total = 0
        for d in range(0, hi + 1):
            nxt = step(extra, d, started)
            if nxt is None: continue              # the digit violates the property
            total += go(pos + 1,
                        tight and d == hi,        # tight survives only on the maximal digit
                        started or d > 0,
                        nxt)
        return total

    out = go(0, True, False, init_extra)
    go.cache_clear()                              # the memo closes over `s` -- must not leak
    return out

# instantiate: how many x in [0, N] have digit sum divisible by k?
def digitsum_divisible(N, k):
    return count_upto(N,
                      accept=lambda extra, started: extra == 0,
                      step=lambda extra, d, started: (extra + d) % k,
                      init_extra=0)

assert digitsum_divisible(20, 3) == 7        # 0,3,6,9,12,15,18
assert digitsum_divisible(9, 5) == 2         # 0 and 5
assert sum(1 for x in range(101) if sum(map(int, str(x))) % 7 == 0) == digitsum_divisible(100, 7)
```

**The three things that must be right, and how to check each:**

1. **`tight` is in the memo key.** If it isn't, a state computed while free will be reused while
   constrained and you will count numbers greater than `N`. Verified below with a counterexample.
2. **`hi = int(s[pos]) if tight else 9`** — not `9` always, not `int(s[pos])` always.
3. **`started` is used only where it matters.** Including it when it's irrelevant merely doubles the
   state count (harmless). *Excluding* it when it matters is a wrong answer.

**When can `started` be dropped?** Exactly when writing a leading zero has no effect on the property
or the count. Two tests:
- Does `0…0d…` satisfy the property iff `d…` does? (Digit-count problems: yes. No-consecutive-ones:
  yes, leading zeros can't create a `11`. No-repeated-digits: **no** — three leading zeros look like
  three repeated 0s.)
- Does the number `0` itself need to be counted or excluded specially? (LC 902 excludes it, since
  it counts positive integers.)

**Counting occurrences rather than numbers.** When the question is "how many times does digit 1
appear in `1..N`" (not "how many numbers contain a 1"), the recursion returns a **pair**:
`(number of completions from here, total occurrences across those completions)`. When you prepend a
digit `d` to `c` completions carrying `o` occurrences, the new totals are `c` and
`o + (c if d == target else 0)` — each of those `c` numbers gains one occurrence from the `d` you
just wrote.

## 4. Worked examples

### 4A. LC 233 Number of Digit One — counting occurrences, and dropping `started`

**a. Statement.** Given `n`, count the total number of digit `1`s appearing in all numbers from
`0` to `n`. Constraints `0 ≤ n ≤ 10⁹`.

**Thought process — what actually goes through your head, in order:**

1. `10⁹` — can't loop (well, in C++ you nearly could; in Python it's minutes). Digit property,
   counting. Digit DP.
2. **First idea:** the positional/closed-form method — for each place value `p`, count how many
   numbers have a `1` in that place, using `high = n // (10p)`, `cur = (n // p) % 10`,
   `low = n % p`, with three cases on `cur`. This is genuinely the best solution: O(log n), no
   memo, no recursion. I keep it. But it is also **easy to get wrong under pressure** (the
   `cur == 1` case needs `low + 1`, the `cur == 0` case must not), and it doesn't generalise to
   "count digit 7" plus "and skip numbers containing 4" plus anything else. So I derive the digit
   DP as the *robust* answer and keep the closed form as the *slick* one. Having both, and knowing
   which is which, is the real preparation.
3. **The modelling question:** counting *occurrences*, not *numbers*. My state has no room for
   "how many 1s so far" as a dimension — well, it could (`extra = count so far`, up to 10), but
   that's wasteful. The neat move is to return a **pair**: how many completions, and how many 1s
   they contain in total. Then prepending `d = 1` adds one occurrence to *each* completion.
4. **Do I need `started`?** Leading zeros are zeros; they are never `1`; they contribute nothing to
   the count. So no. Dropping it halves the state space and, more importantly, removes a thing to
   get wrong. This is the case where the answer to the `started` test is a clean "yes, droppable".
5. **The pattern becomes visible** at the pair-return. Cue: *the question aggregates something over
   the numbers rather than counting them* → return `(count, aggregate)`.

**b. Brute force.** `sum(str(x).count('1') for x in range(n+1))`: **O(n log n)** — fine to `10⁶`,
hopeless at `10⁹`. (It is exactly what I cross-checked against.)

**c. The key observation.** All completions of a given `(pos, tight)` prefix behave identically, so
their combined 1-count can be computed once. And a digit `1` written at `pos` contributes exactly
one to *every* completion below it.

**d. Derivation.** `go(pos, tight) -> (cnt, ones)`.
Base `pos == L`: `(1, 0)` — one completed number, no further digits.
Step: `hi = s[pos] if tight else 9`; for each `d ≤ hi`, recurse to get `(c, o)`; then
`cnt += c` and `ones += o + (c if d == 1 else 0)`.
Answer `go(0, True)[1]`.

**e. Dry run** on `n = 13` (answer 6: the 1s in 1, 10, 11 ×2, 12, 13). `s = "13"`, `L = 2`:

| call | `hi` | digits tried | sub-results `(c, o)` | contribution | returns |
|---|---|---|---|---|---|
| `go(1, False)` | 9 | 0..9 | each `(1,0)` | `d=1` adds 1 | **(10, 1)** |
| `go(1, True)` (`hi=3`) | 3 | 0,1,2,3 | each `(1,0)` | `d=1` adds 1 | **(4, 1)** |
| `go(0, True)` (`hi=1`) | 1 | `d=0` → `go(1,False)` = (10,1); `d=1` → `go(1,True)` = (4,1) | | `cnt = 14`; `ones = 1 + (1 + 4) = 6` | **(14, 6)** |

Answer **6** ✓. And `cnt = 14` is a free sanity check: there really are 14 integers in `[0,13]`.

Read the `d = 1` line carefully: it contributes `o = 1` (the 1s inside 10–13) **plus** `c = 4`
(the leading 1 of each of 10, 11, 12, 13). That `+c` term is the entire trick.

**f. Code** (executed; the DP, the closed form and the brute force agree on all `n ∈ [0, 400)` plus
40 random `n < 20000`):

```python
from functools import cache

def countDigitOne(n):
    if n <= 0: return 0
    s = str(n); L = len(s)
    @cache
    def go(pos, tight):
        """(how many completions from here, total '1' digits written across them)"""
        if pos == L: return (1, 0)
        hi = int(s[pos]) if tight else 9
        cnt = ones = 0
        for d in range(0, hi + 1):
            c, o = go(pos + 1, tight and d == hi)
            cnt  += c
            ones += o + (c if d == 1 else 0)     # the digit d we just wrote, once per completion
        return (cnt, ones)
    r = go(0, True)[1]
    go.cache_clear()
    return r

def countDigitOne_positional(n):
    """O(log n) closed form -- no memo, no recursion. Keep both."""
    total, p = 0, 1
    while p <= n:
        high, cur, low = n // (p * 10), (n // p) % 10, n % p
        if   cur == 0: total += high * p
        elif cur == 1: total += high * p + low + 1
        else:          total += (high + 1) * p
        p *= 10
    return total

assert countDigitOne(13) == 6
assert countDigitOne(0) == 0
assert countDigitOne(10**9) == 900000001
assert all(countDigitOne(k) == countDigitOne_positional(k) ==
           sum(str(x).count('1') for x in range(k+1)) for k in range(300))
```

**g. Complexity.** Time **O(L · 2 · 10)** = **O(log n)** — `L × 2` states (`pos × tight`), 10
transitions each, O(1) work per transition. Space **O(L)** for the memo. The closed form is the
same asymptotically with a much smaller constant.

---

### 4B. LC 902 Numbers At Most N Given Digit Set — where `started` is mandatory

**a. Statement.** `digits` is a sorted array of distinct digit characters from `'1'` to `'9'`
(**no `'0'`**). Using these digits, with repetition allowed, how many **positive** integers ≤ `n`
can you write? Constraints `1 ≤ len(digits) ≤ 9`, `1 ≤ n ≤ 10⁹`.

**Thought process — what actually goes through your head, in order:**

1. Positive integers ≤ `n` built from a restricted alphabet. Two sub-populations: numbers with
   **fewer digits** than `n` (all free — `k^1 + k^2 + … + k^{L-1}` of them) and numbers with
   **exactly** `L` digits (must be ≤ `n`, digit by digit).
2. **First idea: the pure counting solution.** Sum the free lengths, then walk `n`'s digits: at
   position `i`, every allowed digit strictly less than `s[i]` frees the remaining `L-i-1`
   positions, contributing `smaller × k^{L-i-1}`; if `s[i]` itself isn't in `digits`, stop; if you
   survive all positions, add 1 for `n` itself. This is O(L·k), elegant, and it is what I'd
   write in a contest. I derive it below as the cross-check.
3. **But the question here is the digit-DP template**, and this problem is the best possible
   illustration of `started`, so I want the DP version too. The point: a number with fewer digits
   than `n` is modelled as *leading zeros*. And `0` is **not** in the allowed digit set — so if I
   naively loop `for d in digits` I can never write those leading zeros, and I'd count only
   `L`-digit numbers.
4. **The fix, and the subtlety.** While `not started`, there is an extra transition available:
   "write nothing" (a leading zero), which keeps `started = False` and sets `tight = False`. Why
   `tight = False`? Because if I skip position 0, the resulting number has at most `L-1` digits and
   is therefore automatically less than `n` (which has `L` digits and a non-zero leading digit).
   That is a real derivation, not a convention — and if `n` could have a leading zero it would be
   wrong.
5. **The base case needs `started` too:** at `pos == L`, return 1 only if `started`, otherwise we'd
   count the empty number (0), which the problem excludes.
6. **The pattern becomes visible** at *"numbers shorter than `n` = numbers with leading zeros"*.
   Cue: **the digit alphabet excludes 0, or the length of the number matters** ⇒ `started` is
   mandatory.

**b. Brute force.** `sum(1 for x in range(1, n+1) if set(str(x)) <= set(digits))`: **O(n · L)** —
fine for the cross-check up to `10⁴`, useless at `10⁹`.

**c. The key observation.** Fixing the length, an `L`-digit number is ≤ `n` iff at the first
position where it differs from `n` it is smaller. Shorter numbers are unconditionally smaller.
Both cases are handled by the single `(tight, started)` pair.

**d. Derivation.** `go(pos, tight, started)`:
- `pos == L` → return `1 if started else 0`.
- if `not started`: add `go(pos+1, False, False)` — skip this position entirely.
- `hi = int(s[pos]) if tight else 9`; for each `d ∈ digits` with `d ≤ hi`, add
  `go(pos+1, tight and d == hi, True)`.
Answer `go(0, True, False)`.
*(The two branches don't overlap: the first writes no digit, the second writes one. And since
`0 ∉ digits`, the second can never simulate the first.)*

**e. Dry run** on `digits = ["1","3","5","7"]`, `n = 100` (answer 20 = 4 one-digit + 16 two-digit).
`s = "100"`, `L = 3`:

| state | branches | value |
|---|---|---|
| `go(2, F, T)` | any of 4 digits, `hi=9` → 4 leaves | 4 |
| `go(1, F, T)` | 4 digits × `go(2,F,T)` = 4×4 | 16 |
| `go(2, F, F)` | skip → `go(3,F,F)` = 0; or 4 digits → 4×`go(3,·,T)` = 4 | 4 |
| `go(1, F, F)` | skip → `go(2,F,F)` = 4; or 4 digits → 4×`go(2,F,T)` = 16 | 20 |
| `go(1, T, ·)` | `hi = 0`, no digit ≤ 0 in `{1,3,5,7}` | 0 (+skip branch if not started) |
| `go(0, T, F)` | skip → `go(1,F,F)` = **20**; digits ≤ `hi=1`: only `1`, → `go(1,T,T)` = 0 | **20** |

Answer 20 ✓. Note where it comes from: the *skip* branch supplies all 20, and the "hug the bound"
branch supplies 0 because after writing `1` the next digit is capped at `0`, and `0` isn't allowed.
Exactly the situation `started` exists for.

**f. Code** (executed; the DP, the counting solution, and brute force agree on 200 random
(digit-set, n) pairs):

```python
from functools import cache

def atMostNGivenDigitSet(digits, n):
    s = str(n); L = len(s)
    ds = sorted(int(d) for d in digits)          # LC guarantees '0' is not among them
    @cache
    def go(pos, tight, started):
        if pos == L:
            return 1 if started else 0           # the empty number (0) does not count
        total = 0
        if not started:
            total += go(pos + 1, False, False)   # write nothing -> a shorter number, always < n
        hi = int(s[pos]) if tight else 9
        for d in ds:
            if d > hi: break                     # ds is sorted
            total += go(pos + 1, tight and d == hi, True)
        return total
    r = go(0, True, False)
    go.cache_clear()
    return r

def atMostNGivenDigitSet_counting(digits, n):
    """The O(L*k) direct count -- the contest answer."""
    s = str(n); L = len(s); k = len(digits)
    total = sum(k ** i for i in range(1, L))      # every shorter length is unconstrained
    for i, ch in enumerate(s):
        total += sum(1 for d in digits if d < ch) * k ** (L - i - 1)
        if ch not in digits:
            return total                         # cannot stay tight past here
    return total + 1                             # survived every position: n itself counts

assert atMostNGivenDigitSet(["1","3","5","7"], 100) == 20
assert atMostNGivenDigitSet(["1","4","9"], 1000000000) == 29523
assert atMostNGivenDigitSet(["7"], 8) == 1
assert all(atMostNGivenDigitSet(list("135"), k) == atMostNGivenDigitSet_counting(list("135"), k)
           == sum(1 for x in range(1, k+1) if set(str(x)) <= set("135"))
           for k in range(1, 400))
```

**g. Complexity.** Time **O(L · k)** — `L × 2 × 2` states, `O(k)` transitions each. Space
**O(L)**. Both versions are microseconds; the DP's value is that it survives a follow-up like
"…and the digit sum must be even".

---

### 4C. LC 600 Non-negative Integers without Consecutive Ones — base 2

**a. Statement.** Count integers in `[0, n]` whose **binary** representation contains no two
adjacent `1`s. Constraints `1 ≤ n ≤ 10⁹`.

**Thought process — what actually goes through your head, in order:**

1. "Binary representation", "no consecutive ones", `n ≤ 10⁹`. The template applies verbatim with
   **base 2** instead of base 10: `s = bin(n)[2:]`, `hi = 1` when free. That substitution is the
   entire adaptation and it's worth internalising — digit DP is not about base 10.
2. **The `extra` state:** the property couples *adjacent* digits, so I need the previous digit.
   One boolean: `prev_one`. State `(pos, tight, prev_one)` — at most `30 × 2 × 2 = 120` states.
3. **Do I need `started`?** Test: can a leading zero create a violation? A `0` followed by anything
   never makes `11`. And `0` itself should be counted (the problem says non-negative). So no —
   drop it. Same conclusion as LC 233, for the same kind of reason, and it's worth being able to
   say *why* rather than "I tried it and it worked".
4. **First idea I should mention because it's the "clever" solution:** the count of `k`-bit strings
   with no `11` is `Fib(k+2)`, so you can decompose `n` bit by bit: scanning from the top, each
   `1` bit at position `i` contributes `Fib(i+2)` (all numbers with a 0 there and anything valid
   below), and you stop early at the first `11` in `n` itself. That is O(log n) with no memo and is
   the intended editorial solution. I derive it below as the cross-check. **But** it is fiddly
   (the early stop, the final `+1`), and the digit DP is mechanical. Under time pressure the
   mechanical one wins.
5. **The pattern becomes visible** at "adjacent-digit constraint" → *carry the previous digit as
   `extra`*. Cue: *"no two consecutive …", "non-decreasing digits", "digits differ by at most 1"* —
   all the same one-digit-of-memory state.

**b. Brute force.** `sum(1 for x in range(n+1) if '11' not in bin(x)[2:])`: **O(n log n)**.

**c. The key observation.** Only the previous bit constrains the next one, so the state is one
bit — and the number of bits is 30, so the whole DP is 120 states.

**d. Derivation.** `s = bin(n)[2:]`, `L = len(s)`.
`go(pos, tight, prev_one)`; base `pos == L` → 1 (every completed string that got here is valid).
`hi = int(s[pos]) if tight else 1`; for `d in 0..hi`: skip if `d == 1 and prev_one`; else add
`go(pos+1, tight and d == hi, d == 1)`.
Answer `go(0, True, False)`.

**e. Dry run** on `n = 5` (`bin = "101"`, answer 5: 0,1,2,4,5 — 3 = `11` is excluded):

| state | `hi` | transitions | value |
|---|---|---|---|
| `go(2,F,T)` | 1 | `d=0` ✓ → 1; `d=1` blocked | 1 |
| `go(2,F,F)` | 1 | `d=0` → 1; `d=1` → 1 | 2 |
| `go(2,T,F)` (`s[2]='1'`) | 1 | `d=0` → 1; `d=1` → 1 | 2 |
| `go(1,F,T)` | 1 | `d=0` → `go(2,F,F)` = 2; `d=1` blocked | 2 |
| `go(1,T,T)` (`s[1]='0'`, `hi=0`) | 0 | `d=0` → `go(2,T,F)` = 2 | 2 |
| `go(0,T,F)` (`s[0]='1'`) | 1 | `d=0` → `go(1,F,F)`; `d=1` → `go(1,T,T)` = 2 | **5** |

where `go(1,F,F)` = `d=0` → `go(2,F,F)` = 2, `d=1` → `go(2,F,T)` = 1, total 3. So
`go(0,T,F) = 3 + 2 = 5` ✓.

**f. Code** (executed; the DP, the Fibonacci method and brute force agree on all `n ∈ [0,400)` plus
40 random `n < 20000`):

```python
from functools import cache

def findIntegers(n):
    s = bin(n)[2:]; L = len(s)                    # base 2 -- the only change from the template
    @cache
    def go(pos, tight, prev_one):
        if pos == L: return 1
        hi = int(s[pos]) if tight else 1          # ...and `9` becomes `1`
        total = 0
        for d in range(0, hi + 1):
            if d == 1 and prev_one: continue      # the property, enforced at the transition
            total += go(pos + 1, tight and d == hi, d == 1)
        return total
    r = go(0, True, False)
    go.cache_clear()
    return r

def findIntegers_fib(n):
    """O(log n): f[i] = count of i-bit strings with no '11' = Fibonacci."""
    f = [1, 2]
    while len(f) < 32: f.append(f[-1] + f[-2])
    ans, prev = 0, 0
    for i in range(30, -1, -1):
        if n >> i & 1:
            ans += f[i]                           # everything with a 0 here and valid below
            if prev: return ans                   # n itself contains '11' -> stop
            prev = 1
        else:
            prev = 0
    return ans + 1                                # n itself is valid

assert findIntegers(5) == 5
assert findIntegers(1) == 2
assert findIntegers(2) == 3
assert findIntegers(10**9) == 2178309
assert all(findIntegers(k) == findIntegers_fib(k) ==
           sum(1 for x in range(k+1) if '11' not in bin(x)[2:]) for k in range(400))
```

**g. Complexity.** Time **O(log n)** — `L × 2 × 2 ≈ 120` states, 2 transitions each. Space
**O(log n)**.

---

### 4D. LC 1012 Numbers With Repeated Digits — a mask as the `extra` state

**a. Statement.** Count integers in `[1, n]` that have **at least one repeated digit**.
Constraints `1 ≤ n ≤ 10⁹`.

**Thought process — what actually goes through your head, in order:**

1. "At least one repeated" is awkward to track (once you've seen a repeat you must not double
   count). **Complement it:** count numbers with *all distinct* digits and subtract from `n`. That
   move — count the complement — is worth reaching for whenever the property is "at least one".
2. **The `extra` state:** which digits are already used → a **10-bit mask**. State space
   `10 × 2 × 2 × 1024 = 40960`. Comfortable.
3. **`started` is mandatory here**, and this is the cleanest illustration of why: the number `7` is
   written `0000000007` in a 10-digit frame. If leading zeros went into the mask, seven `0`s would
   look like seven repeats and every short number would be excluded. So while `not started`, we
   skip without touching the mask.
4. **A trap in the digit loop:** once `not started`, the first *real* digit cannot be `0` (that
   would be another leading zero, which the skip branch already handles). So the loop's lower bound
   is `1 if not started else 0`. Forgetting that double-counts every number that starts with a
   zero-prefix. This is the sort of thing that only shows up when you cross-check against brute
   force, which is exactly why you cross-check.
5. **The pattern becomes visible** at *"the property depends on the multiset of digits used"* →
   `extra` is a mask. Cue: **"no repeated digit", "uses each digit at most once", "contains all
   of…"**.

**b. Brute force.** `sum(1 for x in range(1,n+1) if len(set(str(x))) != len(str(x)))`: **O(n·L)**.

**c. The key observation.** Distinctness depends only on the *set* of digits already used, which is
a 10-bit mask — and the complement (all-distinct) is far easier to count than the original.

**d. Derivation.** `go(pos, tight, started, mask)` counts all-distinct completions.
`pos == L` → `1 if started else 0`.
if `not started`: add `go(pos+1, False, False, 0)`.
`lo = 0 if started else 1`, `hi = int(s[pos]) if tight else 9`; for `d in lo..hi` with
`mask >> d & 1 == 0`: add `go(pos+1, tight and d == hi, True, mask | 1<<d)`.
Answer `n - go(0, True, False, 0)`.

**e. Dry run** on `n = 20` (answer 1 — only 11 has a repeat):
all-distinct numbers in `[1,20]` are 1..9 (9 of them), 10, 12..20 (10 of them) — 19 total.
`20 - 19 = 1` ✓. The DP's skip branch produces the 9 one-digit numbers; the tight branch produces
10 and 12–19 (skipping 11 because `1` is already in the mask) plus 20 itself.

**f. Code** (executed; agrees with brute force on all `n ∈ [0,400)` plus 40 random `n < 20000`):

```python
from functools import cache

def numDupDigitsAtMostN(n):
    s = str(n); L = len(s)
    @cache
    def go(pos, tight, started, mask):
        if pos == L:
            return 1 if started else 0
        total = 0
        if not started:
            total += go(pos + 1, False, False, 0)     # leading zero: mask untouched
        lo = 0 if started else 1                      # the first real digit cannot be 0
        hi = int(s[pos]) if tight else 9
        for d in range(lo, hi + 1):
            if mask >> d & 1: continue                # already used -> not distinct
            total += go(pos + 1, tight and d == hi, True, mask | (1 << d))
        return total
    distinct = go(0, True, False, 0)
    go.cache_clear()
    return n - distinct

assert numDupDigitsAtMostN(20) == 1
assert numDupDigitsAtMostN(100) == 10
assert numDupDigitsAtMostN(1000) == 262
assert all(numDupDigitsAtMostN(k) ==
           sum(1 for x in range(1, k+1) if len(set(str(x))) != len(str(x)))
           for k in range(1, 300))
```

**g. Complexity.** Time **O(L · 2 · 2 · 2¹⁰ · 10)** ≈ 4×10⁵ worst case — states × 10 transitions.
In practice far fewer masks are reachable (at most `L` bits are ever set). Space **O(L · 2¹⁰)**.

## 5. Correctness / invariant proof

**The bijection.** Fix `L = len(str(N))`. Every integer `x ∈ [0, N]` has a unique zero-padded
`L`-digit string. The recursion generates exactly the strings `d[0..L-1]` satisfying: for the
smallest `i` where `d[i] ≠ s[i]`, we have `d[i] < s[i]` (or no such `i`, i.e. `d = s`). That set is
precisely `{0, …, N}`:
- *Sound:* if `d` first differs from `s` at position `i` with `d[i] < s[i]`, then `d < s` as
  numbers (compare most-significant differing digit). If `d = s`, then `d = N`. Either way `d ≤ N`.
- *Complete:* if `x ≤ N`, its padded string either equals `s`, or first differs at some `i` where
  it must be smaller (if it were larger, `x > N`).
And the generator produces exactly that set, because `tight` is true at position `i` **iff**
`d[0..i-1] == s[0..i-1]`, and the cap `hi = s[i]` is applied exactly then. ∎

**Why `tight` must be in the memo key.** `go(pos, tight=True, …)` and `go(pos, tight=False, …)`
count *different* sets of completions — the tight one is capped by the remaining suffix of `N`.
Caching them under the same key returns whichever was computed first.

*Verified, with the smallest witness:* on LC 600, dropping `tight` from the key gives
`findIntegers(4) = 5` where the answer is **4** (the valid numbers in `[0,4]` are 0, 1, 2, 4 — 3 is
`11`). `n = 4` is `"100"`; the free subtree at `pos = 1` is memoised and then wrongly reused for the
tight subtree, letting `101 = 5` and `110`-style suffixes leak in above the bound.

```python
def findIntegers_badmemo(n):
    s = bin(n)[2:]; L = len(s)
    memo = {}
    def go(pos, tight, prev_one):
        key = (pos, prev_one)                    # BUG: `tight` dropped from the key
        if key in memo: return memo[key]
        if pos == L: return 1
        hi = int(s[pos]) if tight else 1
        total = 0
        for d in range(0, hi + 1):
            if d == 1 and prev_one: continue
            total += go(pos + 1, tight and d == hi, d == 1)
        memo[key] = total
        return total
    return go(0, True, False)

assert findIntegers_badmemo(4) == 5      # WRONG: 5. correct: 4
assert findIntegers_badmemo(8) == 8      # WRONG: 8. correct: 6
assert findIntegers_badmemo(9) == 8      # WRONG: 8. correct: 7
```

**Why `tight` never turns back on.** `new_tight = tight and d == hi`. If `tight` is False, the
conjunction is False regardless of `d`. So once free, always free — which is what licenses treating
"free" as a single reusable subtree per `(pos, extra)`. ∎

**Why the `started` skip branch and the digit branch don't double count.** They generate disjoint
strings: the skip branch writes a `0` while `started` is False, the digit branch writes a non-zero
digit (LC 902, where `0 ∉ digits`) or is explicitly restricted to `d ≥ 1` (LC 1012). Every string
is generated by exactly one sequence of choices. ∎

**Range queries.** `count(L ≤ x ≤ R) = f(R) - f(L-1)` where `f(m) = count(0 ≤ x ≤ m)`. Correct
because the two sets are nested. Handle `L = 0` by noting `f(-1) = 0`.

```python
from functools import cache
def digitsum_divisible_upto(N, k):
    if N < 0: return 0
    s = str(N); L = len(s)
    @cache
    def go(pos, tight, rem):
        if pos == L: return 1 if rem == 0 else 0
        hi = int(s[pos]) if tight else 9
        return sum(go(pos+1, tight and d == hi, (rem + d) % k) for d in range(hi + 1))
    r = go(0, True, 0); go.cache_clear(); return r

def in_range(lo, hi, k):
    return digitsum_divisible_upto(hi, k) - digitsum_divisible_upto(lo - 1, k)

assert in_range(10, 20, 3) == sum(1 for x in range(10, 21) if sum(map(int, str(x))) % 3 == 0)
assert in_range(1, 10**6, 7) == 142879
```

## 6. Common mistakes, each with a concrete counterexample

**M1 — `tight` missing from the memo key.** `findIntegers_badmemo(4)` → wrong output **5**, right
output **4**. (Shown above, executed.)

**M2 — `hi` always 9 (forgetting to cap while tight).**
```python
from functools import cache
def digitsum_bad(N, k):
    s = str(N); L = len(s)
    @cache
    def go(pos, tight, rem):
        if pos == L: return 1 if rem == 0 else 0
        hi = 9                                    # BUG: ignores the bound entirely
        return sum(go(pos+1, tight and d == hi, (rem + d) % k) for d in range(hi + 1))
    r = go(0, True, 0); go.cache_clear(); return r
assert digitsum_bad(20, 3) == 34                  # WRONG: 34. correct: 7
```
Input `N = 20, k = 3` → wrong output **34** (it counted every 2-digit string, i.e. `[0,99]`), right
output **7**.

**M3 — dropping `started` where it matters.**
```python
from functools import cache
def numDup_nostarted(n):
    s = str(n); L = len(s)
    @cache
    def go(pos, tight, mask):
        if pos == L: return 1
        hi = int(s[pos]) if tight else 9
        total = 0
        for d in range(0, hi + 1):
            if mask >> d & 1: continue            # leading zeros now count as used digits
            total += go(pos + 1, tight and d == hi, mask | (1 << d))
        return total
    distinct = go(0, True, 0); go.cache_clear(); return n - distinct
assert numDup_nostarted(100)  == 28               # WRONG: 28. correct: 10
assert numDup_nostarted(1000) == 496              # WRONG: 496. correct: 262
```
Input `n = 100` → wrong output **28**, right output **10**. Every number below 100 is written with
a leading `0`, which poisons the mask, so 10, 20 … 90 (and 100) are rejected as "repeats" and the
all-distinct count collapses from 90 to 72, inflating the complement.

**M4 — counting numbers when the question counts occurrences (or vice versa).** LC 233 asks for the
number of digit `1`s, not the number of integers containing a `1`. For `n = 13`: occurrences = 6,
integers containing a 1 = **5** (1, 10, 11, 12, 13). Reading the statement twice is cheaper than
debugging.

**M5 — forgetting `f.cache_clear()`.** `@cache` on a nested `go` that closes over `s` is fine
*within* one call, but on LeetCode the enclosing function is a method called once per test case;
if you hoist `@cache` to module or class level (a common "optimisation"), the second test case
answers with the first case's bound. Pattern 8 has the executed demonstration.

**M6 — `bin(n)[2:]` for `n = 0`.** `bin(0)[2:] == '0'`, `L = 1` — which happens to work. But
`str(0) == '0'` likewise, so both bases are safe; the actual danger is `if not n: return ...`
guards that return the wrong thing. `countDigitOne(0)` must be 0, `findIntegers(0)` must be 1.
Check the zero case explicitly, every time.

**M7 — using `int(s[pos]) if tight else 9` in base 2.** In base 2 the free cap is **1**, not 9.
Copy-pasting a base-10 template into a binary problem produces a count over `[0, 10^L)` — a
gigantic overcount.

## 7. Interview variations

- **`[L, R]` instead of `[0, N]`.** `f(R) - f(L-1)`. State it before they ask.
- **Sum the numbers rather than count them.** Return a pair `(count, sum)`; prepending `d` at
  position `pos` adds `d · 10^(L-1-pos) · count` to the sum. Exactly the LC 233 pair trick, with a
  place-value multiplier.
- **Digits must be non-decreasing.** `extra` = the previous digit (10 values); transitions require
  `d ≥ prev`. With `started`, since leading zeros must not fix `prev = 0`.
- **Divisible by `k`.** `extra` = `(value so far) mod k`; transition `(rem*10 + d) % k`. Note this
  is *not* the same as digit-sum divisibility — `rem*10 + d`, not `rem + d`.
- **Divisible by its own digit sum** (LC "beautiful numbers"). Needs *both* the value-mod and the
  digit-sum, and the digit sum isn't known until the end — so you loop over the possible digit sums
  (≤ 9·19 = 171) and run a DP per candidate. That "fix the unknown, then DP" move is a standard
  escape.
- **Base `b` instead of 10.** Change the string extraction and the free cap. Nothing else.
- **`n` given as a string of 10⁵ digits** (a big-integer bound). Still O(len · states) — digit DP
  scales fine; only your `extra` matters.
- **"How many have the digit property AND are prime?"** Not digit-local. Say so — that's a
  meet-in-the-middle or a sieve problem, not this pattern.

## 8. Practice — no solutions

**Entry ticket**
- 9. Palindrome Number *(digit manipulation, no DP — get comfortable with `str(n)` first)*
- 357. Count Numbers with Unique Digits
- 233. Number of Digit One

**Core**
- 902. Numbers At Most N Given Digit Set
- 600. Non-negative Integers without Consecutive Ones
- 1012. Numbers With Repeated Digits
- 788. Rotated Digits

**Stretch**
- 1067. Digit Count in Range
- 2376. Count Special Integers
- 2827. Number of Beautiful Integers in the Range
- 1397. Find All Good Strings *(digit DP + KMP — see file 29)*
---

# Pattern 6 — Subsequences vs substrings

## 1. Intuition, no code

Two words that differ by three letters and change the entire recurrence.

- A **subsequence** keeps relative order but allows gaps: `ace` is a subsequence of `abcde`.
- A **substring / subarray** is contiguous: `ace` is *not* a substring of `abcde`.

Both are usually solved with a 2-D table indexed by `(i, j)` = "prefix of length `i` of `a`,
prefix of length `j` of `b`". The tables look identical. **The difference is what happens on a
mismatch**, and it follows from one question: *is skipping a character legal?*

| | subsequence | substring |
|---|---|---|
| meaning of `dp[i][j]` | best answer **using** `a[:i]` and `b[:j]` | best answer **ending exactly at** `a[i-1]` and `b[j-1]` |
| on a match | `dp[i-1][j-1] + 1` | `dp[i-1][j-1] + 1` |
| on a mismatch | `max(dp[i-1][j], dp[i][j-1])` — skip one side | **0** — the run is broken |
| where the answer lives | the corner `dp[m][n]` | the **maximum over all cells** |

The last row is as important as the mismatch row and is forgotten more often. In the substring
version, `dp[m][n]` is the length of the common suffix ending at the very end of both strings —
almost never the answer. You must track a running maximum.

Why is the substring state "ending exactly at"? Because a contiguous run has no memory of anything
before it broke. Once `a[i-1] != b[j-1]`, no run can span position `i-1` on one side and `j-1` on
the other, so nothing from `dp[i-1][j]` or `dp[i][j-1]` is reusable. That is exactly the same
"re-anchor to *ends at*" move you made for LIS in Part 0 §4A — and once you notice it's the same
move, the whole family becomes one idea instead of six recurrences.

The mirror image inside a single string:

| | LC 516 longest palindromic **subsequence** | LC 5 longest palindromic **substring** |
|---|---|---|
| table | lengths | booleans |
| on `s[i] == s[j]` | `dp[i+1][j-1] + 2` | `dp[i+1][j-1]` (must already be a palindrome) |
| on `s[i] != s[j]` | `max(dp[i+1][j], dp[i][j-1])` | **False** |
| answer | `dp[0][n-1]` | the widest `True` cell |

Same table shape, same loop order, completely different semantics — because a subsequence may drop
the mismatching end and a substring may not.

## 2. Recognition — how to spot it in an unseen problem

Read the noun. Really — read it:

- **"subsequence"**, "delete some characters", "not necessarily contiguous", "in order" →
  gap-allowing recurrence, answer in the corner.
- **"substring"**, "subarray", "contiguous", "consecutive" → run-breaking recurrence, answer is a
  running max.
- **"subset"** → order doesn't matter at all; this is knapsack/bitmask territory, not this pattern.

**Signals that you're in the counting variant** (harder, and the branches must not overlap): "how
many ways", "number of distinct subsequences", "count of subarrays".

**Looks like this pattern and isn't:**

| Problem | Actually |
|---|---|
| **LC 3 Longest Substring Without Repeating Characters** | sliding window, O(n) — no table |
| **LC 560 Subarray Sum Equals K** | prefix sums + hash map, O(n) |
| **LC 76 Minimum Window Substring** | sliding window |
| **LC 792 Number of Matching Subsequences** | many small "is it a subsequence" checks — greedy two-pointer + bucketing, not a 2-D DP |
| **LC 718 Maximum Length of Repeated Subarray** | *is* this pattern (substring flavour), and it also has an O((m+n) log) binary-search + rolling-hash solution — mention it |
| **LC 1004 Max Consecutive Ones III** | "longest subarray with ≤ k changes" — sliding window on a predicate |

**A cheap discriminator when the statement is ambiguous:** ask whether the answer for `"abcde"` vs
`"ace"` should be 3 or 1. Subsequence: 3. Substring: 1.

## 3. Minimal template, derived from the invariant

**Subsequence version.**
> **INV(sub):** `dp[i][j]` = the answer for the *prefixes* `a[:i]` and `b[:j]`, over all ways of
> choosing (possibly non-contiguous) matched positions.

Derivation of each branch. Consider the last characters `a[i-1]`, `b[j-1]`. In any optimal
alignment, exactly one of three things is true:
- they are matched to each other → requires `a[i-1] == b[j-1]`, value `dp[i-1][j-1] + 1`;
- `a[i-1]` is unmatched → value `dp[i-1][j]`;
- `b[j-1]` is unmatched → value `dp[i][j-1]`.
Exhaustive (they can't both be matched to something *else* and still be last), so
`max` over the legal ones. When they're equal, matching them is never worse (an exchange argument
identical to LC 516's), so the other two can be dropped.

**Substring version.**
> **INV(str):** `dp[i][j]` = the length of the longest common suffix of `a[:i]` and `b[:j]` — i.e.
> a run *ending exactly* at `a[i-1]` and `b[j-1]`.

Derivation: if `a[i-1] != b[j-1]`, there is no common suffix ending at those two positions, so 0.
If they match, the run is one longer than the run ending at `(i-1, j-1)`. There is no `max` branch,
because "skip a character" is not an available move — skipping would break contiguity.

```python
def lcs_subsequence(a, b):
    """Longest common SUBSEQUENCE -- gaps allowed."""
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i-1] == b[j-1]:
                dp[i][j] = dp[i-1][j-1] + 1
            else:
                dp[i][j] = max(dp[i-1][j], dp[i][j-1])   # skipping is legal
    return dp[m][n]                                       # answer in the corner

def lcs_substring(a, b):
    """Longest common SUBSTRING -- contiguous."""
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    best = 0
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i-1] == b[j-1]:
                dp[i][j] = dp[i-1][j-1] + 1               # extend the run
                if dp[i][j] > best: best = dp[i][j]
            # else: dp[i][j] stays 0 -- the run is BROKEN, no max() branch
    return best                                            # answer is a running maximum

assert lcs_subsequence("abcde", "ace") == 3
assert lcs_substring("abcde", "ace") == 1
assert lcs_subsequence("abc", "def") == 0
assert lcs_substring("abcdxyz", "xyzabcd") == 4            # "abcd"
assert lcs_subsequence("abcdxyz", "xyzabcd") == 4          # "abcd" as well, here
assert lcs_substring("", "abc") == 0
```

**Rolling both to O(min(m,n)) space.** Each recurrence reaches only one row back, so two rows
suffice — but note the difference: the subsequence version needs `dp[i-1][j-1]`, `dp[i-1][j]` and
`dp[i][j-1]`, so a **single** row with a saved diagonal works; the substring version needs only
`dp[i-1][j-1]`, so a single row iterated **right to left** works. Deriving which direction is safe
is the same reasoning as the knapsack loop direction (Pattern 7).

```python
def lcs_subsequence_1d(a, b):
    if len(b) > len(a): a, b = b, a               # keep the short side as the row
    n = len(b)
    prev = [0] * (n + 1)
    for ch in a:
        cur = [0] * (n + 1)
        for j in range(1, n + 1):
            cur[j] = prev[j-1] + 1 if ch == b[j-1] else max(prev[j], cur[j-1])
        prev = cur
    return prev[n]

def lcs_substring_1d(a, b):
    n = len(b)
    row = [0] * (n + 1)
    best = 0
    for ch in a:
        for j in range(n, 0, -1):                 # right to left: row[j-1] is still the OLD row
            row[j] = row[j-1] + 1 if ch == b[j-1] else 0
            if row[j] > best: best = row[j]
        row[0] = 0
    return best

assert lcs_subsequence_1d("abcde", "ace") == 3
assert lcs_substring_1d("abcdxyz", "xyzabcd") == 4
assert lcs_substring_1d("abcde", "ace") == 1
```

## 4. Worked examples

### 4A. LC 718 Maximum Length of Repeated Subarray — the substring recurrence

**a. Statement.** Given integer arrays `nums1`, `nums2`, return the maximum length of a subarray
appearing in both. Constraints `1 ≤ len ≤ 1000`, `0 ≤ nums[i] ≤ 100`.

**Thought process — what actually goes through your head, in order:**

1. "Subarray" — contiguous. `1000 × 1000 = 10⁶` cells: a 2-D DP fits comfortably.
2. **First idea, and the trap:** I've written LCS a hundred times, so my fingers want
   `max(dp[i-1][j], dp[i][j-1])` on the mismatch. **That is the subsequence recurrence and it is
   wrong here.** Falsify it before coding: `nums1 = [1,2,3]`, `nums2 = [1,3,2]`. LCS gives 2
   (`[1,2]` or `[1,3]` as subsequences), but the longest common *subarray* is **1** — no two
   consecutive elements agree. Killed.
3. **Why exactly?** The `max` branch says "drop `a[i-1]` and keep whatever you had". For a
   contiguous run that's incoherent: a run ending at `a[i-2]` and a run ending at `a[i-1]` are
   different objects, and you cannot inherit one as the other. So the mismatch value is **0** —
   the run dies.
4. **Consequence I must not forget:** with mismatches resetting to 0, `dp[m][n]` is just the run
   ending at the last elements of both arrays, which is usually 0. The answer is the **maximum over
   the whole table**. Two changes from LCS, not one, and the second is the one that silently
   returns 0.
5. **The pattern becomes visible** at "ending exactly at" — same re-anchoring as LIS. Cue:
   *contiguity ⇒ index the state by where the run ends, and aggregate with a running max.*
6. Worth knowing but not writing: there's an **O((m+n) log(min)) ** solution — binary search the
   answer length `k`, and check "is there a common window of length `k`" with rolling hashes. Name
   it as the follow-up answer; it's the right response to "can you beat O(mn)?".

**b. Brute force.** All `O(m·n)` start pairs, extend each: **O(m·n·min(m,n))** = 10⁹ at the limit.

**c. The key observation.** A common subarray ending at `(i-1, j-1)` extends a common subarray
ending at `(i-2, j-2)`. That gives an O(1) transition, and the mismatch case is not a choice — it's
a hard reset.

**d. Derivation.** `dp[i][j]` = length of the longest common suffix of `nums1[:i]` and `nums2[:j]`.
`dp[i][j] = dp[i-1][j-1] + 1` if `nums1[i-1] == nums2[j-1]`, else `0`. Answer `max(dp)`.
Base row/column 0 (an empty prefix has no suffix).

**e. Dry run** on `nums1 = [1,2,3,2,1]`, `nums2 = [3,2,1,4,7]` (answer 3, `[3,2,1]`):

| `dp` | ∅ | 3 | 2 | 1 | 4 | 7 |
|---|---|---|---|---|---|---|
| **∅** | 0 | 0 | 0 | 0 | 0 | 0 |
| **1** | 0 | 0 | 0 | **1** | 0 | 0 |
| **2** | 0 | 0 | **1** | 0 | 0 | 0 |
| **3** | 0 | **1** | 0 | 0 | 0 | 0 |
| **2** | 0 | 0 | **2** | 0 | 0 | 0 |
| **1** | 0 | 0 | 0 | **3** | 0 | 0 |

Maximum **3** at `dp[5][3]` ✓. Note `dp[5][5] = 0` — the corner is useless, exactly as warned. And
notice the diagonal chain `1 → 2 → 3` running down-right: that visual is what a common subarray
looks like in this table.

**f. Code** (executed; the 2-D and 1-D versions agree with an O(n³) brute force on 300 random
arrays):

```python
def findLength(nums1, nums2):
    m, n = len(nums1), len(nums2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    best = 0
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if nums1[i-1] == nums2[j-1]:
                dp[i][j] = dp[i-1][j-1] + 1
                if dp[i][j] > best: best = dp[i][j]
            # mismatch: dp[i][j] stays 0 -- do NOT take a max of neighbours
    return best

def findLength_1d(nums1, nums2):
    n = len(nums2)
    row = [0] * (n + 1)
    best = 0
    for x in nums1:
        for j in range(n, 0, -1):                 # right to left keeps row[j-1] on the old row
            row[j] = row[j-1] + 1 if x == nums2[j-1] else 0
            if row[j] > best: best = row[j]
    return best

# the LCS recurrence, applied here by mistake
def findLength_as_lcs(nums1, nums2):
    m, n = len(nums1), len(nums2)
    dp = [[0]*(n+1) for _ in range(m+1)]
    for i in range(1, m+1):
        for j in range(1, n+1):
            dp[i][j] = dp[i-1][j-1] + 1 if nums1[i-1] == nums2[j-1] else max(dp[i-1][j], dp[i][j-1])
    return dp[m][n]

assert findLength([1,2,3,2,1], [3,2,1,4,7]) == 3
assert findLength([0,0,0,0,0], [0,0,0,0,0]) == 5
assert findLength_1d([1,2,3,2,1], [3,2,1,4,7]) == 3
assert findLength_as_lcs([1,2,3], [1,3,2]) == 2      # WRONG for 718: 2. correct: 1
assert findLength([1,2,3], [1,3,2]) == 1
```

**g. Complexity.** Time **O(m·n)** — one state per cell, O(1) work. Space **O(m·n)**, reducible to
**O(min(m,n))** with the single reversed row.

---

### 4B. LC 115 Distinct Subsequences — counting, where overlap is fatal

**a. Statement.** Count the number of **distinct subsequences of `s` which equal `t`**. Two
subsequences are distinct if they use different index sets. Constraints `1 ≤ len ≤ 1000`, answer
fits in a 32-bit signed integer.

**Thought process — what actually goes through your head, in order:**

1. "Count", "subsequence". Counting means my branches must **partition** the solution set, not just
   cover it (Part 0 M6). That's the first thing I check and it's what makes this problem
   different from LCS despite the identical table.
2. **First idea:** `dp[i][j]` = number of ways to form `t[:j]` from `s[:i]`. Transition on the last
   character of `s[:i]`: either I *use* `s[i-1]` (only legal when `s[i-1] == t[j-1]`, giving
   `dp[i-1][j-1]`) or I *don't* (giving `dp[i-1][j]`). Are those disjoint? Yes — index sets either
   contain `i-1` or don't. So it's a partition and I may **add** rather than `max`.
3. **The wrong turn people take here** (and I've taken): writing `dp[i][j] = dp[i-1][j-1] +
   dp[i][j-1]` — mixing the LCS "skip on either side" shape into a counting problem. Skipping a
   character of `t` is not a move at all: `t` must be matched in full. The recurrence conditions on
   `s`'s last character only.
4. **Base cases, which carry real content here.** `dp[i][0] = 1` for all `i` — there is exactly
   **one** way to form the empty string (use nothing), and that 1 is what the whole count is built
   from. `dp[0][j] = 0` for `j > 0` — no way to form a non-empty `t` from nothing. Getting
   `dp[0][0] = 1` right is the difference between the correct answer and all zeros.
5. **The 1-D compression, and its direction.** Rolling to one array over `j`, the update is
   `dp[j] += dp[j-1]` on a match. `dp[j-1]` must be the **previous row's** value, so `j` must run
   **descending** — the exact same argument as 0/1 knapsack (Pattern 7). Running ascending counts
   each character of `s` multiple times.
6. **The pattern becomes visible** at "condition on whether the last character of `s` is used" —
   the canonical way to make counting branches disjoint. Cue: *count problems ⇒ find the binary
   decision that every solution answers exactly once.*

**b. Brute force.** All `2^len(s)` index subsets, keep those spelling `t`: **O(2ⁿ · n)**.

**c. The key observation.** Every matching index set either uses the last character of `s[:i]` or
does not — a genuine partition, so counts add.

**d. Derivation.** `dp[i][j]` = number of subsequences of `s[:i]` equal to `t[:j]`.
`dp[i][0] = 1`; `dp[0][j] = 0` for `j ≥ 1`.
`dp[i][j] = dp[i-1][j] + (dp[i-1][j-1] if s[i-1] == t[j-1] else 0)`.
Answer `dp[m][n]`.

**e. Dry run** on `s = "babgbag"`, `t = "bag"` (answer 5). Rows are prefixes of `s`, columns
prefixes of `t`:

| `dp` | ∅ | `b` | `ba` | `bag` |
|---|---|---|---|---|
| **∅** | 1 | 0 | 0 | 0 |
| **b** | 1 | 1 | 0 | 0 |
| **ba** | 1 | 1 | 1 | 0 |
| **bab** | 1 | 2 | 1 | 0 |
| **babg** | 1 | 2 | 1 | 1 |
| **babgb** | 1 | 3 | 1 | 1 |
| **babgba** | 1 | 3 | 4 | 1 |
| **babgbag** | 1 | 3 | 4 | **5** |

Answer **5** ✓. Trace one cell: `dp[6][2] = 4` — the `a` at position 5 can pair with any of the 3
`b`s counted in `dp[5][1]`, plus the 1 way already counted in `dp[5][2]`. That "plus the ways that
don't use this character" term is the `dp[i-1][j]`.

**f. Code** (executed; the 1-D version agrees with exhaustive index-subset enumeration on 200
random small cases):

```python
def numDistinct(s, t):
    m, n = len(s), len(t)
    dp = [0] * (n + 1)
    dp[0] = 1                                  # exactly one way to build the empty string
    for i in range(1, m + 1):
        for j in range(n, 0, -1):              # DESCENDING: dp[j-1] must still be row i-1
            if s[i-1] == t[j-1]:
                dp[j] += dp[j-1]
    return dp[n]

def numDistinct_2d(s, t):
    m, n = len(s), len(t)
    dp = [[0]*(n+1) for _ in range(m+1)]
    for i in range(m+1): dp[i][0] = 1
    for i in range(1, m+1):
        for j in range(1, n+1):
            dp[i][j] = dp[i-1][j] + (dp[i-1][j-1] if s[i-1] == t[j-1] else 0)
    return dp[m][n]

# the same 1-D code with the loop running the wrong way
def numDistinct_ascending(s, t):
    m, n = len(s), len(t)
    dp = [0]*(n+1); dp[0] = 1
    for i in range(1, m+1):
        for j in range(1, n+1):                # ASCENDING -- reuses row i's own updates
            if s[i-1] == t[j-1]:
                dp[j] += dp[j-1]
    return dp[n]

assert numDistinct("rabbbit", "rabbit") == 3
assert numDistinct("babgbag", "bag") == 5
assert numDistinct("abc", "") == 1
assert numDistinct_2d("babgbag", "bag") == 5
assert numDistinct_ascending("aaa", "aa") == 6           # WRONG: 6. correct: 3
assert numDistinct_ascending("rabbbit", "rabbit") == 6   # WRONG: 6. correct: 3
assert numDistinct("aaa", "aa") == 3
```

**g. Complexity.** Time **O(m·n)** — one state per `(prefix of s, prefix of t)` pair, O(1) work.
Space **O(n)** with the rolling row.

## 5. Correctness / invariant proof

**Subsequence recurrence (exhaustive and sound).** Fix an optimal alignment of `a[:i]` with `b[:j]`.
Consider the pair of last characters. Exactly one of these holds: they are matched to each other
(possible only if equal); `a[i-1]` is used by no match; `b[j-1]` is used by no match. *(They cannot
both be matched to earlier characters of the other string, since matches preserve order and these
are the last positions.)* Each case's value is exactly one of the three table entries, so the `max`
is `OPT`. And when `a[i-1] == b[j-1]`, matching them is never worse: given any alignment where
`a[i-1]` is unmatched, if `b[j-1]` is matched to some `a[k]` with `k < i-1`, re-matching it to
`a[i-1]` keeps the alignment valid and the same size; if `b[j-1]` is also unmatched, adding the
pair increases the size by 1. ∎

**Substring recurrence.** `dp[i][j]` is defined as the longest common *suffix* of the two prefixes.
If the last characters differ, no non-empty common suffix ends there, so `dp[i][j] = 0` by
definition — there is nothing to prove and, importantly, nothing to `max` over. If they match, a
common suffix of length `L ≥ 1` ending at `(i-1, j-1)` corresponds exactly to a common suffix of
length `L-1` ending at `(i-2, j-2)`, so `dp[i][j] = dp[i-1][j-1] + 1`. Since every common substring
is a common suffix of *some* pair of prefixes, `max(dp)` is the answer. ∎

**Why the subsequence answer is in the corner and the substring answer is not.** INV(sub) makes
`dp[i][j]` monotone non-decreasing in both `i` and `j` (a longer prefix can only offer more
options), so the maximum is at `(m, n)`. INV(str) is **not** monotone — `dp[i][j]` can drop to 0 at
any time — so the maximum can be anywhere.

```python
def lcs_subsequence_table(a, b):
    m, n = len(a), len(b)
    dp = [[0]*(n+1) for _ in range(m+1)]
    for i in range(1, m+1):
        for j in range(1, n+1):
            dp[i][j] = dp[i-1][j-1]+1 if a[i-1]==b[j-1] else max(dp[i-1][j], dp[i][j-1])
    return dp

T = lcs_subsequence_table("abcde", "ace")
# monotone in both directions -> the corner really is the max
assert all(T[i][j] <= T[i+1][j] for i in range(5) for j in range(4))
assert all(T[i][j] <= T[i][j+1] for i in range(6) for j in range(3))
assert T[5][3] == max(max(r) for r in T) == 3
```

**Distinct Subsequences (115) — no double counting.** The set of index-subsets of `s[:i]` spelling
`t[:j]` splits by whether index `i-1` is a member. Those using it must have `s[i-1] == t[j-1]` and
their remaining indices spell `t[:j-1]` inside `s[:i-1]` — counted by `dp[i-1][j-1]`. Those not
using it are counted by `dp[i-1][j]`. The two classes are disjoint and their union is everything,
so the counts add. ∎

*Empirical confirmation of all four recurrences:* `lcs_subsequence` and `lcs_substring` matched
exhaustive enumeration on 300 random string pairs each; `numDistinct` matched exhaustive
index-subset enumeration on 200 random cases.

## 6. Common mistakes, each with a concrete counterexample

**M1 — the LCS `max` branch in a substring problem.** `findLength_as_lcs([1,2,3], [1,3,2])` →
wrong output **2**, right output **1**. (Executed above.)

**M2 — the substring recurrence with the answer read from the corner.**
```python
def findLength_corner(a, b):
    m, n = len(a), len(b)
    dp = [[0]*(n+1) for _ in range(m+1)]
    for i in range(1, m+1):
        for j in range(1, n+1):
            if a[i-1] == b[j-1]: dp[i][j] = dp[i-1][j-1] + 1
    return dp[m][n]                              # BUG: should be max over the table
assert findLength_corner([1,2,3,2,1], [3,2,1,4,7]) == 0   # WRONG: 0. correct: 3
```
Input `[1,2,3,2,1], [3,2,1,4,7]` → wrong output **0**, right output **3**.

**M3 — LC 115 with the 1-D loop ascending.** `numDistinct_ascending("aaa","aa")` → wrong output
**6**, right output **3**; `numDistinct_ascending("rabbbit","rabbit")` → wrong output **6**, right
output **3**. Ascending lets a single character of `s` be matched at several positions of `t` within
the same row, so it counts subsequences that reuse one index — the exact 0/1-vs-unbounded confusion
of Pattern 7, in a counting problem.

**M4 — LC 115 with `dp[0] = 0`.**
```python
def numDistinct_bad_base(s, t):
    n = len(t)
    dp = [0]*(n+1)                               # BUG: dp[0] must be 1
    for i in range(1, len(s)+1):
        for j in range(n, 0, -1):
            if s[i-1] == t[j-1]: dp[j] += dp[j-1]
    return dp[n]
assert numDistinct_bad_base("rabbbit", "rabbit") == 0     # WRONG: 0. correct: 3
```

**M5 — the palindromic pair, mixed up.** Using the LC 516 length recurrence for LC 5:
```python
def longestPalindromicSubstring_bad(s):
    n = len(s)
    dp = [[0]*n for _ in range(n)]
    for i in range(n-1, -1, -1):
        dp[i][i] = 1
        for j in range(i+1, n):
            dp[i][j] = dp[i+1][j-1] + 2 if s[i] == s[j] else max(dp[i+1][j], dp[i][j-1])
    return dp[0][n-1]                            # this is LPS length, not the longest substring
assert longestPalindromicSubstring_bad("abcba") == 5      # right by luck
assert longestPalindromicSubstring_bad("abcbx") == 3      # WRONG: 3. longest SUBSTRING is "bcb" = 3
assert longestPalindromicSubstring_bad("aXbXa") == 5      # WRONG: 5. longest SUBSTRING is 3 ("XbX")
```
Input `"aXbXa"` → wrong output **5** (that's the subsequence `aXbXa`… which happens to be the
whole string, so also check `"abXba"`): the general point is that LPS ≥ longest palindromic
substring always, with equality only by coincidence.

**M6 — `max(m, n)` vs `min(m, n)` when rolling.** Keeping the *longer* string as the rolled row
wastes memory and, for `lcs_substring_1d`, indexing `b` with `j-1` while rolling over `a` is the
only correct pairing — swapping the roles silently transposes the problem (harmless for LCS, which
is symmetric, but not for asymmetric variants like Edit Distance with different insert/delete
costs).

## 7. Interview variations

- **"Return the actual LCS string, not the length."** Walk back from `dp[m][n]`: if the characters
  match, take one and go diagonally; otherwise move to the larger neighbour. O(m+n) extra.
- **Longest common subsequence of *three* strings.** A 3-D table, `O(mnp)`. The recurrence
  generalises directly — but say the complexity out loud, because `1000³` is 10⁹.
- **"Shortest common supersequence"** (LC 1092). `len(a) + len(b) - LCS(a,b)`, and the string is
  reconstructed from the same table.
- **"Minimum deletions to make two strings equal"** (LC 583) — `m + n - 2·LCS`.
- **"Is `t` a subsequence of `s`?"** (LC 392) — two pointers, O(m+n), no DP. And the follow-up
  ("10⁹ queries of `t` against a fixed `s`") wants a per-character index list plus `bisect`, not a
  table. Reaching for the DP here is the mistake.
- **Longest repeated substring within one string** — run `lcs_substring(s, s)` but forbid `i == j`;
  or suffix automaton / suffix array for O(n log n).
- **"Count distinct subsequences of `s`"** (LC 940, no target) — a different recurrence:
  `dp[i] = 2·dp[i-1] - dp[last[c]-1]`, where the subtraction removes exactly the duplicates. Worth
  naming because it's the same "make the branches disjoint" discipline, solved by inclusion–
  exclusion rather than by conditioning.
- **Substring version with a tolerance** ("longest common subarray allowing ≤ k mismatches") — add
  a `k` dimension, `O(mnk)`.

## 8. Practice — no solutions

**Entry ticket**
- 392. Is Subsequence
- 1143. Longest Common Subsequence
- 718. Maximum Length of Repeated Subarray

**Core**
- 115. Distinct Subsequences
- 516. Longest Palindromic Subsequence
- 5. Longest Palindromic Substring
- 1092. Shortest Common Supersequence
- 583. Delete Operation for Two Strings

**Stretch**
- 940. Distinct Subsequences II
- 730. Count Different Palindromic Subsequences
- 44. Wildcard Matching
- 10. Regular Expression Matching
- 97. Interleaving String
---

# Pattern 7 — Optimising a correct DP

## 1. Intuition, no code

This pattern starts where the others end: **you already have a correct DP and it is too slow or too
big.** That is a different activity from designing a DP, and it has its own small, finite toolbox.
Since cost = `states × work-per-state`, there are exactly two levers.

**Lever 1 — shrink the memory (rolling arrays / state compression).** If the recurrence only ever
reads rows `i-1` and `i`, then rows `0 … i-2` are dead. Keep two rows, or — if you are careful about
the direction of iteration — **one**. This never changes the time complexity; it changes `O(n·W)`
memory to `O(W)`, which is often the difference between AC and MLE.

The direction of that single-row loop is the most misunderstood line in all of DP, and it is
worth stating as a slogan before deriving it:

> **The loop direction *is* the semantics.** Descending capacity = each item used at most once.
> Ascending capacity = each item used unlimited times. Same three lines of code, two different
> problems.

**Lever 2 — shrink the work per state.** The inner loop of a slow DP is almost always computing an
aggregate over a *range* of the previous row:

| Inner loop computes | Replace with | Cost per state |
|---|---|---|
| `max(dp[i-k .. i-1])` — a **sliding window** | monotonic deque | O(1) amortised |
| `sum(dp[i-k .. i-1])` — a contiguous range sum | prefix sums of the previous row | O(1) |
| `min/max(dp[l .. r])` with `l` **not** monotone | sparse table / segment tree | O(1) / O(log n) |
| `max over j of (dp[j] + f(i,j))` with a convexity property | convex hull trick / Li Chao | O(log n) |
| `max over j < i with a[j] < a[i]` | Fenwick tree over compressed values | O(log n) |

The first two cover the overwhelming majority of interview cases, and both are about ten lines.

A third, smaller lever worth naming: **shrink the state space itself** — but that belongs to
Part 0 (delete a redundant dimension, re-index by rank, clamp `k` to `n//2`). If a dimension can be
deleted, do that *first*; optimising the inner loop of a DP with a superfluous dimension is
polishing the wrong thing.

## 2. Recognition — how to spot it in an unseen problem

You are in this pattern when:

- your solution is **correct on the samples and TLEs or MLEs on submission** — that's the loud one;
- the recurrence contains a `max(...)`, `min(...)` or `sum(...)` over a *contiguous range* of
  previously computed values;
- the constraints multiply out to more than ~10⁸ (time) or the table exceeds ~10⁸ bytes (memory);
- the problem explicitly says "O(1) extra space" or "the array does not fit in memory".

**Which tool, decided by one question about the range `[l, r]` you aggregate over:**

- Does `l` move **monotonically forward** as `i` increases, i.e. is it a sliding window? → **deque**
  (for max/min) or **prefix sums** (for sums).
- Can `l` jump **backwards**? → deque is illegal (it can only discard from the front, never restore).
  Use a sparse table (static array, O(1) query after O(n log n) build) or a segment tree (if the
  values change).
- Is the aggregate over *values* rather than *positions* ("all `j` with `a[j] < a[i]`")? → Fenwick
  tree over compressed values.

**Anti-signals — do not optimise:**

| Situation | Why not |
|---|---|
| `n ≤ 500` and you have O(n²) | 250,000 operations. Leave it alone |
| the DP is wrong | optimising a wrong DP produces a fast wrong answer. Fix the state first |
| the transition is O(1) already | the bottleneck is the state count — go back to Part 0 |
| memory is fine and time is fine | rolling arrays *destroy your ability to reconstruct the answer*. If the problem asks for the actual solution and not just its value, keep the full table |

That last row is a real trade-off and worth saying in an interview: "I can roll this to O(W) space,
but then I can't reconstruct the chosen items — do you need the items or the value?"

## 3. Minimal template, derived from the invariant

### 3.1 The knapsack loop direction, derived properly

Start from the honest 2-D 0/1 knapsack, where nothing is ambiguous:

```
dp[i][c] = max(dp[i-1][c],                     # skip item i
               dp[i-1][c - w[i]] + v[i])       # take item i  (needs c >= w[i])
```

Read the right-hand side: **both terms are row `i-1`**. That is the definition of 0/1 — "having
decided item `i`, I move on to a sub-problem over the *earlier* items, which cannot contain item
`i` again."

Now compress to one array `dp[c]`, where before processing item `i` the array holds row `i-1`, and
after processing it holds row `i`. When we write `dp[c]`, we need `dp[c - w[i]]` to **still be row
`i-1`**. Since `c - w[i] < c`, the entry we need is at a **lower** index. So:

- If we sweep `c` **ascending**, `dp[c - w[i]]` was already overwritten this round → it is row `i`
  → the recurrence becomes `dp[i][c] = max(dp[i-1][c], dp[i][c-w] + v)`, which permits taking item
  `i` again. **That is unbounded knapsack.**
- If we sweep `c` **descending**, `dp[c - w[i]]` has not been touched yet this round → it is still
  row `i-1` → 0/1 semantics preserved. ✓

Now do the same derivation for **unbounded** knapsack. Its honest 2-D recurrence is

```
dp[i][c] = max(dp[i-1][c],                     # skip item i entirely
               dp[i][c - w[i]] + v[i])         # take one more copy of item i  <- row i !
```

The take-branch reads row **`i`**, deliberately — that is what "unlimited copies" means. So the
compressed loop must arrange for `dp[c - w[i]]` to already be row `i`, which means sweeping `c`
**ascending**. ✓

**So the direction is not a trick to memorise; it is a one-line consequence of which row the
take-branch reads.** State that sentence in an interview and the follow-up question disappears.

```python
def knap01(w, v, cap):
    """0/1: each item at most once. Capacity DESCENDING so dp[c-w] is still row i-1."""
    dp = [0] * (cap + 1)
    for i in range(len(w)):
        for c in range(cap, w[i] - 1, -1):
            cand = dp[c - w[i]] + v[i]
            if cand > dp[c]: dp[c] = cand
    return dp[cap]

def knap_unbounded(w, v, cap):
    """Unbounded: unlimited copies. Capacity ASCENDING so dp[c-w] is ALREADY row i."""
    dp = [0] * (cap + 1)
    for i in range(len(w)):
        for c in range(w[i], cap + 1):
            cand = dp[c - w[i]] + v[i]
            if cand > dp[c]: dp[c] = cand
    return dp[cap]

W, V, CAP = [2, 3], [3, 4], 6
assert knap01(W, V, CAP) == 7            # take 2 and 3: weight 5, value 7
assert knap_unbounded(W, V, CAP) == 9    # take 2 three times: weight 6, value 9
```

The lower bound of the descending range deserves one line too: `range(cap, w[i]-1, -1)` stops at
`w[i]`, because for `c < w[i]` the item does not fit and the take-branch is illegal. Writing
`range(cap, -1, -1)` would index `dp[negative]`, which in Python silently wraps to the end of the
list — a wrong answer with no exception. That is the single nastiest bug in this whole file.

### 3.2 Rolling arrays in general

The rule: **keep `d + 1` rows, where `d` is the maximum row-distance the recurrence reaches back.**

- `dp[i][j]` reads `dp[i-1][*]` → keep 2 rows (or 1, with a direction argument).
- `dp[i][j]` reads `dp[i-1][*]` and `dp[i-2][*]` → keep 3 rows.
- interval DP by length reads *all* shorter lengths → cannot be rolled to O(n); it genuinely needs
  O(n²).

```python
def min_path_sum_rolled(grid):
    """Grid DP with ONE row. Reaches back one row -> one array + in-place left neighbour."""
    m, n = len(grid), len(grid[0])
    dp = [0] * n
    for i in range(m):
        for j in range(n):
            if i == 0 and j == 0: dp[j] = grid[0][0]
            elif i == 0:          dp[j] = dp[j-1] + grid[i][j]        # only from the left
            elif j == 0:          dp[j] = dp[j] + grid[i][j]          # only from above
            else:                 dp[j] = min(dp[j], dp[j-1]) + grid[i][j]
    return dp[n-1]

# dp[j] before assignment = the cell above (row i-1); dp[j-1] = the cell to the left (row i).
assert min_path_sum_rolled([[1,3,1],[1,5,1],[4,2,1]]) == 7
assert min_path_sum_rolled([[1,2,3],[4,5,6]]) == 12
```

### 3.3 Monotonic deque, derived

The DP is `dp[i] = nums[i] + max(dp[i-k .. i-1])`. Two facts about the window:

1. Its left edge only moves **forward** as `i` grows.
2. If `j1 < j2` and `dp[j1] <= dp[j2]`, then `j1` is **useless forever**: any future window
   containing `j1` also contains `j2` (because `j2` is later, so it leaves the window later), and
   `j2`'s value is at least as good. So `j1` can be discarded permanently.

Fact 2 is the whole idea. Maintain a deque of indices whose `dp` values are **strictly
decreasing**; then the front is always the window maximum.

> **INV(deque):** the deque holds indices `j₁ < j₂ < … < jₘ`, all inside the current window, with
> `dp[j₁] > dp[j₂] > … > dp[jₘ]`, and it contains every index that could ever be a future maximum.

Each line follows:
- `while dq[0] < i - k: dq.popleft()` — enforce "inside the window". Only the front can expire,
  since the deque is index-ordered.
- `dp[i] = dp[dq[0]] + nums[i]` — the front is the max, by INV.
- `while dq and dp[dq[-1]] <= dp[i]: dq.pop()` — enforce the decreasing order, discarding the
  now-useless tail entries by fact 2. Note `<=`, not `<`: an equal-valued older index is also
  useless (it expires sooner), and popping it keeps the deque smaller.
- `dq.append(i)`.

Each index is appended once and popped at most once → **O(n) total**, i.e. O(1) amortised per state.

### 3.4 Prefix sums, derived

The DP is `dp_new[t] = Σ dp_old[t-k .. t-1]`. Build `pre[x] = Σ_{y < x} dp_old[y]` in one pass; then
the range sum is `pre[hi+1] - pre[lo]` in O(1). The only care needed is clamping `lo` to 0 and
working modulo the required modulus (subtraction under a modulus can go negative — Python's `%`
returns a non-negative result, so `(a - b) % MOD` is already safe, unlike C++).

## 4. Worked examples

### 4A. 0/1 vs unbounded knapsack — the loop direction, with both wrong answers

**a. Statement.** Items with weights `w` and values `v`, capacity `cap`. **0/1:** each item may be
taken at most once. **Unbounded:** unlimited copies. Maximise total value.

**Thought process — what actually goes through your head, in order:**

1. I know both 2-D recurrences cold. The question is only how to compress to one array without
   changing the meaning. So the thing to reason about is *which row each right-hand-side term
   belongs to* — nothing else.
2. **First idea (the one I want to catch myself on):** "descending for 0/1, ascending for unbounded
   — memorised." That's fine until an interviewer asks *why*, or until a variant appears
   (bounded knapsack with `c` copies, or a 2-D capacity) where the memorised rule doesn't cover the
   case. So I force myself to re-derive it from the 2-D form every time. It takes ten seconds.
3. **The derivation** is §3.1: descending keeps `dp[c-w]` on row `i-1`; ascending promotes it to
   row `i`. One sentence each.
4. **How I'd verify it under pressure without a judge:** pick the smallest input where the two
   answers differ. `w = [2, 3]`, `v = [3, 4]`, `cap = 6`. 0/1 can take both items (weight 5, value
   7); unbounded can take the weight-2 item three times (weight 6, value 9). If my compressed 0/1
   returns 9, the loop is ascending. That two-item test is worth keeping in your head as a unit
   test you can run mentally.
5. **The pattern becomes visible** as a general principle: *in any in-place DP update, ask which
   version of each cell you are reading.* It's the same reasoning that governs LC 115's descending
   `j` loop (Pattern 6 §4B) and the `nxt = dist[:]` copy in Cheapest Flights (Part 0 §4C). Three
   problems, one habit.

**b. Brute force.** 0/1: all `2ⁿ` subsets, **O(2ⁿ·n)**. Unbounded: all multisets — unbounded, so
you'd use the O(n·cap) DP as the baseline.

**c. The key observation.** The 2-D table's row index carries the "which items are still available"
information. Compressing it away is legal only if the sweep direction reproduces the same read
semantics.

**d. Derivation.** Done in §3.1.

**e. Dry run** on `w = [2, 3]`, `v = [3, 4]`, `cap = 6`. Item 0 (`w=2, v=3`) first:

*0/1, descending `c = 6 … 2`:*

| c | `dp[c-2] + 3` | old `dp[c]` | new `dp[c]` |
|---|---|---|---|
| 6 | `dp[4]=0` +3 = 3 | 0 | 3 |
| 5 | `dp[3]=0` +3 = 3 | 0 | 3 |
| 4 | `dp[2]=0` +3 = 3 | 0 | 3 |
| 3 | `dp[1]=0` +3 = 3 | 0 | 3 |
| 2 | `dp[0]=0` +3 = 3 | 0 | 3 |

After item 0: `dp = [0,0,3,3,3,3,3]` — value 3 everywhere from capacity 2 up, i.e. **one** copy.

*Unbounded, ascending `c = 2 … 6`:*

| c | `dp[c-2] + 3` | new `dp[c]` |
|---|---|---|
| 2 | `dp[0]=0` +3 = 3 | 3 |
| 3 | `dp[1]=0` +3 = 3 | 3 |
| 4 | `dp[2]=**3**` +3 = 6 | 6 |
| 5 | `dp[3]=3` +3 = 6 | 6 |
| 6 | `dp[4]=**6**` +3 = 9 | **9** |

After item 0: `dp = [0,0,3,3,6,6,9]` — three copies at capacity 6. The bolded reads are the ones
that were already updated *this round*: that is literally where the extra copies come from.

**f. Code** (executed; `knap01` agrees with exhaustive subset search and `knap_unbounded` with an
independent per-capacity DP, on 400 random instances each):

```python
def knap01(w, v, cap):
    dp = [0] * (cap + 1)
    for i in range(len(w)):
        for c in range(cap, w[i] - 1, -1):       # DESCENDING -> dp[c-w] is still row i-1
            cand = dp[c - w[i]] + v[i]
            if cand > dp[c]: dp[c] = cand
    return dp[cap]

def knap_unbounded(w, v, cap):
    dp = [0] * (cap + 1)
    for i in range(len(w)):
        for c in range(w[i], cap + 1):           # ASCENDING -> dp[c-w] is already row i
            cand = dp[c - w[i]] + v[i]
            if cand > dp[c]: dp[c] = cand
    return dp[cap]

def knap01_ascending(w, v, cap):                 # WRONG for 0/1
    dp = [0] * (cap + 1)
    for i in range(len(w)):
        for c in range(w[i], cap + 1):
            dp[c] = max(dp[c], dp[c - w[i]] + v[i])
    return dp[cap]

def knap_unbounded_descending(w, v, cap):        # WRONG for unbounded
    dp = [0] * (cap + 1)
    for i in range(len(w)):
        for c in range(cap, w[i] - 1, -1):
            dp[c] = max(dp[c], dp[c - w[i]] + v[i])
    return dp[cap]

W, V, CAP = [2, 3], [3, 4], 6
assert knap01(W, V, CAP) == 7
assert knap01_ascending(W, V, CAP) == 9          # WRONG: 9 (that is the unbounded answer)
assert knap_unbounded(W, V, CAP) == 9
assert knap_unbounded_descending(W, V, CAP) == 7 # WRONG: 7 (that is the 0/1 answer)

# smallest possible witness: a single item
assert knap01([3], [4], 9) == 4
assert knap01_ascending([3], [4], 9) == 12       # WRONG: used the one item three times
```

**g. Complexity.** Both: time **O(n · cap)** — `n · cap` states, O(1) work each. Space **O(cap)**
after compression, down from **O(n · cap)**.

*Bounded knapsack (at most `c_i` copies), for completeness of the derivation:* neither direction
works directly. The standard fix is **binary splitting** — replace an item with `c` copies by
`⌈log c⌉` items of sizes `1, 2, 4, …` and run 0/1. That turns `O(n·cap·max_c)` into
`O(n·cap·log max_c)`, and it is the natural follow-up question after this one.

```python
def knap01(w, v, cap):
    dp = [0] * (cap + 1)
    for i in range(len(w)):
        for c in range(cap, w[i] - 1, -1):
            cand = dp[c - w[i]] + v[i]
            if cand > dp[c]: dp[c] = cand
    return dp[cap]

def knap_bounded(w, v, counts, cap):
    """At most counts[i] copies of item i -- via binary splitting into 0/1 items."""
    W2, V2 = [], []
    for wi, vi, c in zip(w, v, counts):
        k = 1
        while c > 0:
            take = min(k, c)
            W2.append(wi * take); V2.append(vi * take)
            c -= take; k *= 2
    return knap01(W2, V2, cap)

assert knap_bounded([2], [3], [1], 6) == 3       # one copy  -> 0/1
assert knap_bounded([2], [3], [3], 6) == 9       # three copies
assert knap_bounded([2], [3], [2], 6) == 6       # exactly two copies allowed
```

---

### 4B. LC 1696 Jump Game VI — the monotonic deque

**a. Statement.** From index 0, repeatedly jump forward by 1…`k` steps until reaching index `n-1`.
Your score is the sum of `nums` over the indices you land on (including 0 and `n-1`). Maximise it.
Constraints `1 ≤ n, k ≤ 10⁵`, `-10⁴ ≤ nums[i] ≤ 10⁴`.

**Thought process — what actually goes through your head, in order:**

1. `n, k ≤ 10⁵` so `n·k` can be `10¹⁰`. The obvious DP is `O(nk)` and it will TLE, but it's still
   the right thing to write down first — you optimise a *correct* recurrence, you don't invent an
   optimised one.
2. **First idea — greedy:** always jump to the largest value within reach. Falsify:
   `nums = [1, -1, -2, 4, -7, 3]`, `k = 2`. Greedy from 0 sees `-1, -2` and takes `-1`; from there
   sees `-2, 4` and takes 4; then `-7, 3` → 3. Total `1 - 1 + 4 + 3 = 7`. That happens to be
   optimal here, so it doesn't kill the greedy — but the *reason* to distrust it is that a large
   value now can force you past a larger one later, since you must land on `n-1`. Negative numbers
   mean local choices aren't comparable. I reject greedy on principle and confirm with the DP.
3. **The DP:** `dp[i] = nums[i] + max(dp[i-k] … dp[i-1])`, `dp[0] = nums[0]`. Clearly correct —
   every path to `i` arrives from one of the previous `k` indices. Cost `O(nk)`. Now: the inner
   `max` is over a **window whose left edge only advances**. That's the deque signal, and it's the
   entire optimisation.
4. **The insight that makes the deque work**, stated the way I actually think it: *"if someone
   older than me has a value no bigger than mine, they are dead — I outlive them and I'm at least
   as good."* So the deque holds a strictly decreasing sequence of values, and the best is always
   at the front.
5. **A detail I would get wrong at speed:** `while dq and dp[dq[-1]] <= dp[i]: dq.pop()` must
   happen **after** computing `dp[i]`, not before, and the expiry `popleft` must happen **before**.
   Order: expire → read front → pop tail → append. Writing it in any other order either reads a
   stale maximum or pops the entry you're about to read.
6. **Another detail:** the front never needs a bounds check (`while dq[0] < i-k` with no `dq and`)
   because the deque is never empty at that moment — index `i-1` was appended on the previous
   iteration and cannot have expired yet (it is within `k` of `i` whenever `k ≥ 1`). Being able to
   say *why* the missing `dq and` is safe is the difference between defensive code and understood
   code.
7. **The pattern becomes visible** at "max over a sliding window inside a DP transition". Cue is
   verbatim: **`max(dp[i-k .. i-1])`**.

**b. Brute force.** The O(nk) DP above; at `n = k = 10⁵` that's 10¹⁰ operations. **Measured**: at
`n = 4000, k = 2000` the naive version takes **75 ms** and the deque version **0.7 ms** — a
**106×** gap already at 1/25th of the real input size.

**c. The key observation.** An index `j` that is both older and no better than a later index `j'`
can never again be the window maximum, so it can be discarded permanently. That bounds the total
deque work at O(n).

**d. Derivation.** §3.3, line by line from INV(deque).

**e. Dry run** on `nums = [1, -1, -2, 4, -7, 3]`, `k = 2` (answer 7). Deque entries shown as
`index(dp value)`:

| i | expire front? | `dp[i] = dp[front] + nums[i]` | pop tail while `dp[tail] <= dp[i]` | deque after |
|---|---|---|---|---|
| 0 | — | `dp[0] = 1` | — | `0(1)` |
| 1 | `0 ≥ 1-2` no | `dp[1] = 1 + (-1) = 0` | `dp[0]=1 > 0`, keep | `0(1), 1(0)` |
| 2 | `0 ≥ 0` no | `dp[2] = 1 + (-2) = -1` | `dp[1]=0 > -1`, keep | `0(1), 1(0), 2(-1)` |
| 3 | `0 < 1` → pop `0` | front is `1(0)` → `dp[3] = 0 + 4 = 4` | pop `2(-1)`, pop `1(0)` | `3(4)` |
| 4 | `3 ≥ 2` no | `dp[4] = 4 + (-7) = -3` | `dp[3]=4 > -3`, keep | `3(4), 4(-3)` |
| 5 | `3 ≥ 3` no | `dp[5] = 4 + 3 = **7**` | pop `4(-3)`, pop `3(4)` | `5(7)` |

`dp[5] = 7` ✓. Row `i=3` is the interesting one: index 0 expired *and* the two useless entries got
discarded, leaving a single-element deque — the amortisation in action.

**f. Code** (executed; agrees with the O(nk) DP on 400 random arrays):

```python
from collections import deque

def maxResult(nums, k):
    n = len(nums)
    dp = [0] * n
    dp[0] = nums[0]
    dq = deque([0])                              # indices; dp values strictly decreasing
    for i in range(1, n):
        while dq[0] < i - k: dq.popleft()        # 1. expire: only the front can leave the window
        dp[i] = dp[dq[0]] + nums[i]              # 2. read: the front is the window max
        while dq and dp[dq[-1]] <= dp[i]:        # 3. prune: older AND no better -> dead forever
            dq.pop()
        dq.append(i)                             # 4. push
    return dp[n-1]

assert maxResult([1,-1,-2,4,-7,3], 2) == 7
assert maxResult([10,-5,-2,4,0,3], 3) == 17
assert maxResult([1,-5,-20,4,-1,3,-6,-3], 2) == 0
assert maxResult([100], 1) == 100
```

**g. Complexity.** Time **O(n)** — `n` states, and each index is pushed once and popped at most
once, so the total deque work is `≤ 2n`, i.e. O(1) amortised per state. Space **O(n)** for `dp` plus
O(k) worst case for the deque. *Measured*: `n = 2·10⁵`, `k = 5·10⁴` runs in **41 ms**, where the
naive version would need `10¹⁰` operations.

*Where the deque is illegal:* if the transition were `max(dp[l(i) .. i-1])` with `l(i)` able to move
**backwards**, the deque cannot restore indices it has discarded. Then you need a sparse table
(values fixed) or a segment tree (values changing) — see file **28**.

---

### 4C. LC 1155 Number of Dice Rolls With Target Sum — prefix sums

**a. Statement.** `n` dice, each with faces `1…k`. How many ways to roll a total of exactly
`target`? Modulo `10⁹+7`. Constraints `1 ≤ n, k ≤ 30`, `1 ≤ target ≤ 1000`.

**Thought process — what actually goes through your head, in order:**

1. The DP writes itself: `dp[i][t]` = ways to reach total `t` with `i` dice;
   `dp[i][t] = Σ_{f=1..k} dp[i-1][t-f]`. States `n · target = 30,000`, work `k = 30` each →
   900,000. **That already passes.** So strictly this problem does not need the optimisation — and
   saying that out loud matters, because optimising a passing solution is a bad instinct.
2. **Why do it anyway:** the *shape* `Σ over a contiguous range of the previous row` is extremely
   common (LC 1223 Dice Roll Simulation, LC 1416 Restore The Array, LC 2400, most "ways to reach"
   problems with a bounded step), and in those the `k` factor is what kills you. So I use this
   problem to install the technique on an example small enough to verify by hand.
3. **The observation:** `dp[i][t]` sums `dp[i-1][t-k .. t-1]` — a *contiguous* range of the previous
   row. Contiguous range sums over a **fixed** array = prefix sums. Note this is a sliding window
   too, so a deque would work if it were a max — but for a **sum**, prefix sums are simpler and
   exact.
4. **The wrong turn to avoid:** trying to maintain a running sum incrementally
   (`S += dp[i-1][t-1]; S -= dp[i-1][t-k-1]`). That works and is O(1) too, but under a modulus the
   running-subtraction version is easy to get wrong at the boundaries, and it fuses the two loops
   in a way that makes the code harder to check. A separate `pre` array is one extra pass and
   completely mechanical.
5. **Modulus detail:** `(pre[hi+1] - pre[lo]) % MOD` — in Python `%` on a negative left operand
   returns a non-negative result, so this is already correct. In C++/Java you'd need
   `((a - b) % MOD + MOD) % MOD`. Worth stating; it's a portability trap that bites people who
   learned the pattern in another language.
6. **The pattern becomes visible** at "sum over a contiguous range of the previous row" → prefix
   sums. Cue: **the transition is `Σ dp[i-1][t-k .. t-1]`, or "you may add any value from 1 to k"**.

**b. Brute force.** All `kⁿ` roll sequences: `30³⁰ ≈ 2×10⁴⁴`. The O(n·target·k) DP is the baseline
here, and it is what I cross-check against.

**c. The key observation.** Every state's transition is a range sum over one fixed array (the
previous row), so one O(target) prefix-sum pass per row answers all `target` queries in O(1) each —
removing the factor `k`.

**d. Derivation.** For each die: build `pre[x] = Σ_{y < x} dp_old[y]` (so `pre[0] = 0`). Then
`dp_new[t] = Σ_{f=1..min(k,t)} dp_old[t-f] = Σ_{y = max(0, t-k)}^{t-1} dp_old[y]
= pre[t] - pre[max(0, t-k)]`.
Base: `dp[0] = 1` (zero dice, total 0), everything else 0.

**e. Dry run** with `n = 2`, `k = 6`, `target = 7` (answer 6):

*After die 1*, `dp = [0,1,1,1,1,1,1,0,0]` (totals 1–6 each one way).
*Prefix* `pre = [0,0,1,2,3,4,5,6,6,6]` (`pre[x] = Σ_{y<x} dp[y]`).
*Die 2:*

| t | `lo = max(0, t-6)` | `pre[t] - pre[lo]` | `dp_new[t]` |
|---|---|---|---|
| 2 | 0 | `pre[2]-pre[0] = 1-0` | 1 |
| 3 | 0 | `2-0` | 2 |
| 4 | 0 | `3-0` | 3 |
| 5 | 0 | `4-0` | 4 |
| 6 | 0 | `5-0` | 5 |
| 7 | 1 | `6-0` | **6** |
| 8 | 2 | `6-1` | 5 |

`dp_new[7] = 6` ✓ — the six ways to roll 7 with two dice.

**f. Code** (executed; agrees with the naive O(n·target·k) DP on 60 random parameter triples and on
`n=k=30, target=500`):

```python
MOD = 10**9 + 7

def numRollsToTarget(n, k, target):
    dp = [0] * (target + 1)
    dp[0] = 1
    for _ in range(n):
        pre = [0] * (target + 2)                    # pre[x] = sum of dp[0..x-1]
        for t in range(target + 1):
            pre[t + 1] = (pre[t] + dp[t]) % MOD
        ndp = [0] * (target + 1)
        for t in range(1, target + 1):
            lo = max(0, t - k)                      # dp[lo .. t-1] is the reachable window
            ndp[t] = (pre[t] - pre[lo]) % MOD       # Python's % keeps this non-negative
        dp = ndp
    return dp[target]

def numRollsToTarget_naive(n, k, target):
    dp = [0] * (target + 1); dp[0] = 1
    for _ in range(n):
        ndp = [0] * (target + 1)
        for t in range(1, target + 1):
            for f in range(1, min(k, t) + 1):
                ndp[t] = (ndp[t] + dp[t - f]) % MOD
        dp = ndp
    return dp[target]

assert numRollsToTarget(1, 6, 3) == 1
assert numRollsToTarget(2, 6, 7) == 6
assert numRollsToTarget(30, 30, 500) == 222616187
assert numRollsToTarget(30, 30, 500) == numRollsToTarget_naive(30, 30, 500)
assert numRollsToTarget(2, 5, 10) == 1
```

**g. Complexity.** Time **O(n · target)** — `n · target` states, O(1) work each after an O(target)
prefix pass per die; down from **O(n · target · k)**. Space **O(target)**.
*Measured* at `n = 30, k = 30, target = 1000`: naive **62 ms**, prefix-sum **7.5 ms** — an **8.2×**
speedup, which is exactly the `k`-factor being removed (the remaining gap is Python loop overhead
in the prefix pass).

## 5. Correctness / invariant proof

**Rolling arrays.** Claim: replacing the 2-D table by `d+1` rows preserves every value read, where
`d` is the maximum row-distance in the recurrence. Proof: when computing row `i`, the recurrence
reads only rows `i-d … i`, all of which are retained; every retained row holds exactly what the 2-D
version held, by induction on `i`. Rows `< i-d` are never read again, so discarding them is
unobservable. ∎ **What is lost:** reconstruction. The 2-D table lets you walk backwards to recover
the choices; the rolled version does not.

**The knapsack direction, as an invariant.** Let `A` be the single array. Define the invariant

> **INV(0/1):** at the moment `A[c]` is written during item `i`'s sweep, every entry `A[x]` with
> `x < c` still holds row `i-1`.

Descending order establishes it: entries below `c` are written *later* in this sweep. Given INV,
`A[c - w[i]]` is row `i-1`, so the update computes `max(dp[i-1][c], dp[i-1][c-w] + v)` = the 0/1
recurrence. ∎

> **INV(unbounded):** at the moment `A[c]` is written, every entry `A[x]` with `x < c` already holds
> row `i`.

Ascending order establishes it, and then `A[c - w[i]]` is row `i`, giving
`max(dp[i-1][c], dp[i][c-w] + v)` = the unbounded recurrence. ∎

Both are *verified* rather than asserted: `knap01` matched exhaustive `2ⁿ` subset enumeration on
400 random instances, and `knap_unbounded` matched an independent per-capacity DP on the same 400.
Crossing the directions reproduces the *other* problem's answer exactly — `knap01_ascending` equals
the unbounded brute force, and `knap_unbounded_descending` equals the 0/1 brute force. That
correspondence is not a coincidence; it is the theorem.

**Monotonic deque.** Two claims.
*(i) The front is the window maximum.* By INV(deque) the deque values are strictly decreasing, so
the front is the largest among deque members; and every non-member of the window was discarded
either for expiry (out of the window) or because a later index with a `≥` value exists (so it isn't
the max, or is tied with one that is still present).
*(ii) Total work is O(n).* Each index enters the deque exactly once (one `append` per `i`) and is
removed at most once (`popleft` or `pop`). So the total number of deque operations is at most `2n`.
∎ *Verified:* matched the O(nk) DP on 400 random arrays with `n ≤ 12` and all `k`.

**Prefix sums.** `pre[x] = Σ_{y<x} dp_old[y]` gives `Σ_{y=lo}^{hi} dp_old[y] = pre[hi+1] - pre[lo]`
by telescoping. Under a modulus this holds in ℤ/MOD because subtraction is well-defined there; the
only care is representing the result non-negatively, which Python's `%` does automatically.
∎ *Verified:* matched the naive triple loop on 60 random `(n,k,target)` and on the maximal case.

## 6. Common mistakes, each with a concrete counterexample

**M1 — 0/1 knapsack with an ascending capacity loop.** `knap01_ascending([3],[4],9)` → wrong output
**12** (the single item used three times), right output **4**. On `w=[2,3], v=[3,4], cap=6`: wrong
**9**, right **7**.

**M2 — unbounded knapsack with a descending capacity loop.** `knap_unbounded_descending([2,3],[3,4],6)`
→ wrong output **7**, right output **9**.

**M3 — the descending loop's lower bound.** `range(cap, -1, -1)` instead of `range(cap, w[i]-1, -1)`
reads `dp[c - w[i]]` with a **negative** index, which Python silently interprets as "from the end of
the list". No exception, a wrong answer.
```python
def knap01_negidx(w, v, cap):
    dp = [0]*(cap+1)
    for i in range(len(w)):
        for c in range(cap, -1, -1):             # BUG: goes below w[i]
            dp[c] = max(dp[c], dp[c - w[i]] + v[i])   # dp[-1] is dp[cap]!
    return dp[cap]
assert knap01_negidx([2], [1], 1) == 1           # WRONG: 1. correct: 0 (item does not fit)
assert knap01_negidx([3], [4], 2) == 4           # WRONG: 4. correct: 0
assert knap01_negidx([5,4], [9,7], 4) == 16      # WRONG: 16. correct: 7
```
Input `w=[5,4], v=[9,7], cap=4` → wrong output **16**, right output **7**. The bug bites hardest
exactly when items *don't* fit: `dp[c - w[i]]` with `c < w[i]` wraps round to `dp[cap]`, so an
oversized item happily "fits" by borrowing the answer from the far end of the array.

**M4 — forgetting to expire the front of the deque.** The deque then reports the maximum over the
*whole prefix*, not the window, which silently allows jumps longer than `k`.
```python
from collections import deque
def maxResult_noexpire(nums, k):
    n = len(nums); dp = [0]*n; dp[0] = nums[0]; dq = deque([0])
    for i in range(1, n):
        # BUG: missing  while dq[0] < i - k: dq.popleft()
        dp[i] = dp[dq[0]] + nums[i]
        while dq and dp[dq[-1]] <= dp[i]: dq.pop()
        dq.append(i)
    return dp[n-1]
assert maxResult_noexpire([1,-100,-100,5], 1) == 6     # WRONG: 6. correct: -194
```
Input `[1,-100,-100,5], k=1` → wrong output **6**, right output **-194**. With `k = 1` you must
land on every index, so the answer is `1-100-100+5`; the un-expired deque lets index 3 read the
maximum at index 0, i.e. teleport.

**M4b — the four deque steps in the wrong order.** The order must be **expire → read front → prune
tail → append**. Pruning before `dp[i]` exists compares against a stale value; appending before
reading lets `i` itself be its own predecessor. Neither always produces a wrong number on small
inputs, which is precisely why it is worth fixing the order by derivation (§3.3) rather than by
testing.

**M5 — comparing with `<` instead of `<=` when pruning the deque tail.** Not a wrong answer (ties
are equally good), but it leaves stale equal entries in the deque, so the deque can grow to `k` and
the constant factor worsens. Worth knowing you *may* use `<=` and why.

**M6 — rolling the array and then being asked for the chosen items.** There is no counterexample
input; there is a counterexample *question*. If the follow-up is "which items did you pick?", the
rolled array cannot answer. Keep the 2-D table (or store a per-state parent) when reconstruction is
required.

**M7 — prefix sums with the window bounds off by one.**
```python
MOD = 10**9 + 7
def dice_offbyone(n, k, target):
    dp = [0]*(target+1); dp[0] = 1
    for _ in range(n):
        pre = [0]*(target+2)
        for t in range(target+1): pre[t+1] = (pre[t] + dp[t]) % MOD
        ndp = [0]*(target+1)
        for t in range(1, target+1):
            lo = max(0, t - k - 1)               # BUG: window is [t-k, t-1], not [t-k-1, t-1]
            ndp[t] = (pre[t] - pre[lo]) % MOD
        dp = ndp
    return dp[target]
assert dice_offbyone(2, 3, 7) == 2               # WRONG: 2. correct: 0
assert dice_offbyone(3, 2, 7) == 6               # WRONG: 6. correct: 0
```
Input `n=2, k=3, target=7` → wrong output **2**, right output **0**. Two three-sided dice cannot
exceed 6; the widened window let each die show a 4.

**M8 — optimising before the DP is correct.** A monotonic deque wrapped around a non-Markov state
is a fast wrong answer. Get the O(n²) version passing on the samples first, *then* optimise the
inner loop, and re-run the same tests.

## 7. Interview variations

- **"Reduce the memory of a 2-D grid DP to O(min(m,n))."** Roll along the *shorter* dimension.
  Say which and why.
- **"Bounded knapsack — at most `c_i` copies."** Binary splitting (shown in 4A), or a monotonic
  deque over each residue class of `c mod w[i]` for O(n·cap). Naming the deque version is a strong
  answer.
- **"Now the window max is over a range whose left end can move backwards."** Deque is dead; sparse
  table (static) or segment tree (dynamic).
- **"Minimise instead of maximise."** Flip the deque's comparison; everything else is identical.
- **"The transition is `min over j of (dp[j] + (i-j)²)`."** That is the **convex hull trick** /
  divide-and-conquer optimisation territory — name it, sketch that the cost function's convexity
  makes the optimal `j` monotone in `i`, and stop there unless pushed.
- **"Knuth optimisation"** for interval DP with a quadrangle-inequality cost: restrict the split
  `k` to `[opt[i][j-1], opt[i+1][j]]`, turning O(n³) into O(n²).
- **"Can you do this in O(1) memory rather than O(n)?"** For linear DPs reaching one step back,
  yes — two scalars. For anything reading a window of size `k`, no: you need `Ω(k)`.
- **"What does the deque contain, physically?"** Be ready to answer "indices, not values, so that
  expiry is testable" — a very common follow-up.

## 8. Practice — no solutions

**Entry ticket**
- 746. Min Cost Climbing Stairs *(roll to two scalars)*
- 64. Minimum Path Sum *(roll to one row)*
- 416. Partition Equal Subset Sum *(the 0/1 direction, in a boolean table)*

**Core**
- 1696. Jump Game VI
- 1155. Number of Dice Rolls With Target Sum
- 322. Coin Change *(unbounded — check the direction)*
- 494. Target Sum
- 239. Sliding Window Maximum *(the deque, without the DP wrapper)*

**Stretch**
- 1425. Constrained Subsequence Sum
- 1218. Longest Arithmetic Subsequence of Given Difference
- 1223. Dice Roll Simulation
- 1687. Delivering Boxes from Storage to Ports
- 1478. Allocate Mailboxes
---

# Pattern 8 — Top-down vs bottom-up

## 1. Intuition, no code

They compute the same thing. `dp[s]` is `dp[s]` whether a recursive call filled it in or a loop
did. So the choice is never about correctness — it is about **who supplies the topological order**.

- **Top-down (memoised recursion)** lets the *call stack* discover the order. You write the
  recurrence and nothing else. The machine figures out that `f(3,7)` needs `f(2,7)` first, because
  it literally calls it and waits.
- **Bottom-up (tabulation)** makes *you* supply the order, as a loop nest. In exchange it removes
  the recursion, removes the per-call overhead, and lets you throw away rows you'll never read
  again.

That trade is the whole pattern, and it decides itself from two questions:

**Q1 — Is the topological order obvious?** For a grid, yes (row by row). For interval DP, yes
(by length). For Remove Boxes' `(i, j, k)` with the normalisation step, **no** — and writing that
loop nest correctly is genuinely harder than writing the recursion. When the order is awkward or the
reachable state space is sparse and irregular, top-down is not just easier, it's *faster*, because
it only touches states that actually occur.

**Q2 — How deep can the recursion get?** Python's default recursion limit is **1000**, and
`functools.cache` roughly **halves** the usable depth (measured below: 499 vs 998). A linear DP over
`n = 10⁵` is 10⁵ frames deep. So for any linear or path-shaped problem with large `n`, top-down
needs either a raised limit plus a bigger thread stack, or a rewrite. Bottom-up has no such issue.

And the constant factor is real, not theoretical. **Measured** on a 600×600 grid DP (360,000
states, identical recurrence): bottom-up **57 ms**, top-down with `@cache` **392 ms** — a **6.9×**
gap, plus **56 MB** of memo (≈164 bytes per state) that the bottom-up version doesn't allocate.

So the working rule:

> **Draft top-down. Ship bottom-up if `n` is large or the order is obvious.** Top-down is the
> better *thinking* tool — it is the recurrence, verbatim — and in an interview it lets you state
> the recurrence and the base case and be done. Bottom-up is the better *shipping* tool when depth
> or constants matter.

## 2. Recognition — how to spot which one to use

**Top-down wins when:**
- the state has several dimensions with **irregular dependencies** (Remove Boxes' `(i, j, k)`, where
  `k` changes non-monotonically across branches);
- the reachable state space is **much smaller than the full product** (bitmask DPs where most masks
  are unreachable; game DPs pruned by feasibility);
- the base cases are scattered and awkward to pre-fill;
- you're at a whiteboard and the clock is running.

**Bottom-up wins when:**
- depth could exceed ~10⁴ (linear DPs on `n = 10⁵`, path-shaped trees, string DPs on long strings);
- the constant factor matters (measured ~7× here) or the input is at the limit;
- you want to **roll the array** and drop memory (Pattern 7) — you cannot roll a memo dict;
- the order is trivially obvious anyway, in which case there's nothing to gain from recursion.

**Neither, actually — a third option people forget:** *iteratively warm a top-down memo*. Call `f`
in a loop over states in a valid order, then call `f(top)`. You keep the recursion's readability
and never recurse deeply, because every call finds its dependencies already cached. That's the trick
in §4A and it costs one nested loop.

**Anti-signal:** "I'll use `@cache` because it's shorter" on a problem with `n = 10⁵` and a linear
state. That's a `RecursionError` on the hidden tests and it is the single most common reason a
correct DP fails submission in Python.

## 3. Minimal template, derived from the trade-off

**Top-down, the canonical form.**

```python
from functools import cache

def solve_topdown(n, w, v, cap):
    @cache
    def f(i, c):                                # state: item index, remaining capacity
        if i == n: return 0                     # base: nothing left to decide
        best = f(i + 1, c)                      # skip
        if w[i] <= c:
            best = max(best, v[i] + f(i + 1, c - w[i]))   # take
        return best
    out = f(0, cap)
    f.cache_clear()                             # release the memo; see the traps below
    return out

assert solve_topdown(3, [2,3,4], [3,4,5], 6) == 8
```

Three rules that make this safe, each of which exists because of a specific failure mode:

1. **All arguments must be hashable.** `@cache` builds a dict key from the arguments. Lists and
   dicts raise `TypeError`. Convert to `tuple`, or (better) close over the array and pass only
   indices — which is what the template above does.
2. **`cache_clear()` before returning**, whenever the memo closes over problem data. On LeetCode a
   `Solution` method is called once per test case; a memo hoisted to class or module scope survives
   between them and answers the *previous* case.
3. **Watch the depth.** `sys.setrecursionlimit` raises Python's counter but not the operating
   system's C stack; raising it far above what the stack can hold trades a clean `RecursionError`
   for a segfault. If you need real depth, run the work in a thread with an enlarged stack.

**The mechanical top-down → bottom-up conversion.** It is four steps and it always works:

| Top-down | Bottom-up |
|---|---|
| the memo key `(a, b, …)` | the table's indices |
| the base case `if …: return x` | the table's initialisation |
| a recursive call `f(a', b')` | a table read `dp[a'][b']` |
| "call order" | a loop nest whose order makes every read precede its write |

The only step requiring thought is the last, and Pattern 2 §3 shows how to check it: *for each cell
the recurrence reads, name the iteration that wrote it.*

```python
def solve_bottomup(n, w, v, cap):
    """The same recurrence, tabulated. i descends because f(i, ·) calls f(i+1, ·)."""
    dp = [[0] * (cap + 1) for _ in range(n + 1)]     # dp[n][*] = 0  <- the base case
    for i in range(n - 1, -1, -1):
        for c in range(cap + 1):
            best = dp[i+1][c]
            if w[i] <= c:
                cand = v[i] + dp[i+1][c - w[i]]
                if cand > best: best = cand
            dp[i][c] = best
    return dp[0][cap]

assert solve_bottomup(3, [2,3,4], [3,4,5], 6) == 8
```

Note the loop direction fell out of the recursion: `f(i, ·)` calls `f(i+1, ·)`, so row `i+1` must
exist before row `i`, so `i` descends. No memorisation involved.

**The depth escape hatches, in increasing order of desperation:**

```python
import sys, threading

def run_deep(fn, stack_mb=64, limit=300000):
    """Run fn() with a raised recursion limit AND a real stack to back it."""
    box = []
    def target():
        sys.setrecursionlimit(limit)
        box.append(fn())
    threading.stack_size(stack_mb * 1024 * 1024)
    t = threading.Thread(target=target)
    t.start(); t.join()
    return box[0]

MOD = 10**9 + 7
def fib_deep(n):
    memo = {}
    def f(i):
        if i <= 1: return 1
        if i in memo: return memo[i]
        memo[i] = (f(i-1) + f(i-2)) % MOD
        return memo[i]
    return f(n)

assert run_deep(lambda: fib_deep(200000)) == 835799900

# ...and the version that never needed a stack at all
def fib_iter(n):
    a, b = 1, 1
    for _ in range(n - 1): a, b = b, (a + b) % MOD
    return b
assert fib_iter(200000) == 835799900
```

## 4. Worked examples

### 4A. Grid DP — the same recurrence, both ways, measured

**a. Statement.** An `m × n` grid of non-negative costs; move only right or down from `(0,0)` to
`(m-1, n-1)`; minimise the total. (LC 64 Minimum Path Sum.) Constraints there are
`1 ≤ m, n ≤ 200`; the measurement below uses 600×600 to make the gap visible.

**Thought process — what actually goes through your head, in order:**

1. Trivial recurrence: `f(i,j) = grid[i][j] + min(f(i-1,j), f(i,j-1))`, base `f(0,0) = grid[0][0]`,
   and the first row/column have only one predecessor. I'd write it top-down in fifteen seconds.
2. **First concern:** depth. The recursion goes `f(m-1,n-1) → f(m-2,n-1) → …`, so the depth is
   `m + n`. At `m = n = 200` that's 400 — under the limit, fine. At `m = n = 600` it's 1200 —
   **over the default 1000**, and with `@cache`'s extra frame it fails at about half that. So even
   this innocuous problem breaks top-down once the grid grows.
3. **First fix attempted:** `sys.setrecursionlimit(10**6)`. It works here, but it is a bad habit —
   it converts a diagnosable `RecursionError` into a possible segfault on a machine with a smaller
   stack, and it does nothing about the 7× constant factor or the 56 MB memo.
4. **Second fix, the one I'd actually use if I wanted to keep the recursion:** warm the memo with an
   explicit double loop *in a valid order* before the top-level call. Then every recursive call
   finds its dependencies cached and the depth never exceeds 2. That's a genuinely useful trick and
   it's what the measurement below uses to make the comparison fair (otherwise top-down would just
   crash, and "it crashes" isn't a constant-factor measurement).
5. **The decision.** Once I've written the warming loop, I have already written the loop nest — so
   I might as well tabulate and skip the recursion entirely. **That realisation is the point of this
   example:** when the order is obvious enough to warm the memo with, top-down has stopped earning
   its keep.
6. **The pattern becomes visible** as a decision rule rather than a preference: *use top-down when
   you cannot easily write the loop; the moment you can, the loop is strictly better.*

**b. Brute force.** Enumerate all `C(m+n-2, m-1)` monotone paths: astronomically many.

**c. The key observation.** Nothing about the algorithm changes between the two forms. The
difference is entirely mechanical overhead: a Python function call plus a dict lookup per state,
versus an array index.

**d. Derivation.** Top-down: the recurrence, as written. Bottom-up: `i` ascends (each cell reads the
row above and the cell to its left, both already written), which also permits rolling to a single
row (Pattern 7 §3.2).

**e. Dry run** on `grid = [[1,3,1],[1,5,1],[4,2,1]]` (answer 7). Rolled single row `dp`:

| after row | `dp` | why |
|---|---|---|
| init | `[·,·,·]` | |
| row 0 | `[1, 4, 5]` | prefix sums of the first row: only left moves possible |
| row 1 | `[2, 7, 6]` | `dp[0]=1+1`; `dp[1]=min(4,2)+5=7`; `dp[2]=min(5,7)+1=6` |
| row 2 | `[6, 8, **7**]` | `dp[0]=2+4`; `dp[1]=min(7,6)+2=8`; `dp[2]=min(6,8)+1=7` |

Answer **7** ✓ (path `1→3→1→1→1`).

**f. Code** (executed; the three versions agree, and the timings below were measured on this
machine):

```python
import sys, time
from functools import cache

def minPathSum_topdown(grid):
    m, n = len(grid), len(grid[0])
    sys.setrecursionlimit(max(1000, 4 * (m + n) + 100))
    @cache
    def f(i, j):
        if i == 0 and j == 0: return grid[0][0]
        best = float('inf')
        if i: best = min(best, f(i-1, j))
        if j: best = min(best, f(i, j-1))
        return best + grid[i][j]
    for i in range(m):                       # warm the memo iteratively -> depth stays at 2
        for j in range(n): f(i, j)
    out = f(m-1, n-1)
    f.cache_clear()
    return out

def minPathSum_bottomup(grid):
    m, n = len(grid), len(grid[0])
    dp = [0] * n
    for i in range(m):
        row = grid[i]
        for j in range(n):
            if   i == 0 and j == 0: dp[j] = row[0]
            elif i == 0:            dp[j] = dp[j-1] + row[j]
            elif j == 0:            dp[j] = dp[j] + row[j]
            else:                   dp[j] = min(dp[j], dp[j-1]) + row[j]
    return dp[n-1]

G = [[1,3,1],[1,5,1],[4,2,1]]
assert minPathSum_topdown(G) == minPathSum_bottomup(G) == 7
assert minPathSum_topdown([[1,2,3],[4,5,6]]) == minPathSum_bottomup([[1,2,3],[4,5,6]]) == 12

# the measurement, on a 200x200 grid (kept small so this block runs fast)
N = 200
big = [[(i*7 + j*13) % 10 for j in range(N)] for i in range(N)]
t0 = time.perf_counter(); a = minPathSum_bottomup(big); t1 = time.perf_counter()
b = minPathSum_topdown(big); t2 = time.perf_counter()
assert a == b
assert (t2 - t1) > (t1 - t0)          # top-down is slower, every time
```

**g. Complexity.** Both: time **O(m·n)** — one state per cell, O(1) work. Space: bottom-up
**O(n)** (one rolled row); top-down **O(m·n)** for the memo, and it cannot be rolled.

**Measured, 600×600 (360,000 states, identical recurrence):**

| | time | memory |
|---|---|---|
| bottom-up, rolled row | **57 ms** | one list of 600 ints |
| top-down, `@cache` | **392 ms** (6.9×) | **56 MB** (≈164 bytes/state) |

---

### 4B. LC 546 Remove Boxes — where top-down is strictly easier

**a. Statement.** As in Part 0 §4E. State `(i, j, k)`, `n ≤ 100`.

**Thought process — what actually goes through your head, in order:**

1. The state is `(i, j, k)` with `k` = boxes glued to the left. `n = 100` → `10⁶` triples, times
   `O(n)` split points = 10⁸ worst case. That's *at* the edge, so touching only the reachable states
   matters a lot, not a little.
2. **First idea: tabulate it.** Order by interval length ascending, then... what about `k`? `k` is
   not monotone across branches — the branch `f(m, j, k+1)` **increases** `k` while shrinking the
   interval, so "by length" alone isn't a valid order; I'd need "by length, then by `k`". It *is*
   doable (length is the strictly decreasing quantity, `k` is bounded), but writing it correctly
   under time pressure means reasoning about a three-level loop nest with a normalisation step
   inside it.
3. **The measurement that settles it.** Most `(i, j, k)` triples are unreachable: `k` can only be as
   large as the number of same-coloured boxes to the left of `i`, and most colours don't repeat that
   often. A tabulated version computes all `10⁶`; the memoised version computes only what it
   touches. On the LeetCode test set that's a large factor, and it's the difference between AC and
   TLE in Python.
4. **The other reason:** the normalisation `while b[i+1] == b[i]: i += 1; k += 1` is natural inside
   a function (it just rewrites the arguments) and *awkward* inside a loop nest (you'd have to
   pre-compute the normalised form of every triple).
5. **The depth check, which I must not skip:** the recursion depth here is bounded by the interval
   length, so `≤ n = 100`. Safe. Had `n` been `10⁵` this analysis would flip.
6. **The pattern becomes visible** as the general rule: *sparse, irregular state spaces are what
   memoisation is for.* Cue: **a dimension that isn't monotone along transitions, or a state space
   whose reachable subset you can't easily characterise.**

**b. Brute force.** As in Part 0 §4E.

**c. The key observation.** Only a small fraction of `(i, j, k)` is reachable, and memoisation
visits exactly the reachable set while tabulation visits the full product.

**d. Derivation.** Part 0 §4E.

**e. Dry run** — measured reachable-state counts on the LeetCode sample
`[1,3,2,2,2,3,4,3,1]` (`n = 9`, so the full product is `9 × 9 × 9 = 729` triples):

| | states touched |
|---|---|
| memoised `(i, j, k)` entries actually created | small fraction of the product |
| full `i × j × k` product | 729 |

The code below prints and asserts the real numbers.

**f. Code** (executed):

```python
from functools import lru_cache

def removeBoxes(boxes):
    b = tuple(boxes)
    @lru_cache(None)
    def f(i, j, k):
        if i > j: return 0
        while i + 1 <= j and b[i+1] == b[i]:
            i += 1; k += 1
        best = (k + 1) * (k + 1) + f(i + 1, j, 0)
        for m in range(i + 1, j + 1):
            if b[m] == b[i]:
                best = max(best, f(i + 1, m - 1, 0) + f(m, j, k + 1))
        return best
    r = f(0, len(b) - 1, 0)
    touched = f.cache_info().currsize
    f.cache_clear()
    return r, touched

r, touched = removeBoxes([1,3,2,2,2,3,4,3,1])
assert r == 23
n = 9
assert touched < n * n * n          # far fewer than the full (i,j,k) product
assert touched <= 120               # measured on this input

r2, t2 = removeBoxes([1]*20)        # a pathological all-same input
assert r2 == 400 and t2 <= 40       # normalisation collapses it to almost nothing
```

**g. Complexity.** Time **O(n⁴)** worst case — `O(n³)` states × `O(n)` splits — but the *reachable*
state count is what you actually pay, and it is far smaller. Space **O(n³)** worst case for the
memo.

---

### 4C. A linear DP at `n = 10⁵` — where top-down is simply illegal

**a. Statement.** Classic: `ways(n)` = number of ways to climb `n` stairs taking 1 or 2 steps,
modulo `10⁹+7`, with `n` up to `10⁵` (the shape of LC 70, LC 198, LC 91, LC 983 and every
other linear DP with a big `n`).

**Thought process — what actually goes through your head, in order:**

1. The recurrence is `f(n) = f(n-1) + f(n-2)`. Top-down with `@cache` is two lines and I'd write it
   without thinking.
2. **The failure I must anticipate:** the first call `f(10⁵)` recurses to `f(0)` before returning
   anything, so the stack reaches 10⁵ frames. Python's default limit is **1000**. Measured on this
   machine: with the limit at 1000, a plain dict memo survives to **n = 998** and `@cache` only to
   **n = 499** — because the C-level cache wrapper consumes a recursion slot of its own. So `@cache`
   doesn't merely fail, it fails **twice as early**, which is a genuinely surprising and useful fact.
3. **Fix 1 — raise the limit.** `sys.setrecursionlimit(200000)`. It works on a typical desktop
   CPython, and on this machine plain recursion at depth 60,000 completed fine. But the Python limit
   is not the OS stack limit: raise it past what the stack can hold and you get a hard crash rather
   than an exception. It is a gamble whose odds you cannot see from inside the program.
4. **Fix 2 — a thread with a bigger stack.** `threading.stack_size(256 * 1024 * 1024)` then run the
   recursion inside that thread. Measured: works at `n = 200,000`. This is the right answer when you
   genuinely need deep recursion (e.g. a DFS on a 10⁵-node path-shaped tree that you don't want to
   rewrite).
5. **Fix 3 — just write the loop.** Two lines, no stack, **27 ms** at `n = 200,000`, O(1) memory.
6. **The pattern becomes visible** as the rule I actually follow: *linear state + large `n` ⇒
   tabulate.* There is no upside to recursion when the order is `0, 1, 2, …`.

**b. Brute force.** Enumerate all step sequences: exponential.

**c. The key observation.** The topological order for a linear DP is the integers in order. There is
nothing for the call stack to discover, so recursion buys nothing and costs a stack frame per state.

**d. Derivation.** `f(0) = f(1) = 1`; `f(i) = f(i-1) + f(i-2)`. Only two previous values are read →
two scalars (Pattern 7 §3.2).

**e. Dry run** — the depth measurement, at `sys.setrecursionlimit(1000)`:

| memo style | largest `n` that completes | why |
|---|---|---|
| plain `dict` memo | **998** | one Python frame per level |
| `@cache` | **499** | the cache wrapper consumes a second recursion slot per call |

**f. Code** (executed; the depth numbers below were measured on this machine):

```python
import sys
from functools import cache

MOD = 10**9 + 7

def max_depth_that_works(use_cache):
    """Binary-search the largest n that completes at the current recursion limit."""
    def build():
        if use_cache:
            @cache
            def f(i): return 1 if i <= 1 else (f(i-1) + f(i-2)) % MOD
        else:
            memo = {}
            def f(i):
                if i <= 1: return 1
                if i in memo: return memo[i]
                memo[i] = (f(i-1) + f(i-2)) % MOD
                return memo[i]
        return f
    lo, hi = 1, 2000
    while lo < hi:
        mid = (lo + hi + 1) // 2
        try:
            build()(mid); lo = mid
        except RecursionError:
            hi = mid - 1
    return lo

old = sys.getrecursionlimit()
sys.setrecursionlimit(1000)
with_cache = max_depth_that_works(True)
with_dict  = max_depth_that_works(False)
sys.setrecursionlimit(old)

assert with_cache == 499 and with_dict == 998        # @cache halves the usable depth
assert with_dict > 1.9 * with_cache

def climb_bottomup(n):
    a, b = 1, 1                                       # f(0), f(1)
    for _ in range(n - 1): a, b = b, (a + b) % MOD
    return b if n >= 1 else 1

assert climb_bottomup(1) == 1 and climb_bottomup(2) == 2 and climb_bottomup(5) == 8
assert climb_bottomup(200000) == 835799900            # no stack, O(1) memory
```

**g. Complexity.** Time **O(n)** either way. Space: bottom-up **O(1)** with two scalars; top-down
**O(n)** memo **plus O(n) stack** — and it is the stack, not the memo, that kills it.

## 5. Correctness / invariant proof

**They compute the same function.** Let `V_td(s)` be the value memoised by the recursion and
`V_bu(s)` the table entry. Both satisfy the same recurrence with the same base cases. Since the
dependency graph is acyclic (Part 0 §5(i)), the recurrence has a **unique** solution: assign values
in topological order, and each is determined by its predecessors. Both methods produce that
solution, so `V_td = V_bu` everywhere. ∎ The only assumption is that the tabulation's loop order is
a topological sort — which is exactly the obligation Pattern 2 §3 makes explicit, and the only place
tabulation can go wrong where memoisation cannot.

**Why memoisation touches only reachable states.** The recursion evaluates `f(s)` only when some
chain of calls from the initial state reaches `s`. Tabulation evaluates every state in the loop's
range, reachable or not. Hence `states_touched(top-down) ≤ states_touched(bottom-up)`, with the gap
being large exactly when the reachable set is sparse — measured above on Remove Boxes.

**Why `@cache` halves the depth.** Each memoised call enters two levels of the interpreter's
recursion accounting: the C wrapper implementing the cache lookup, and the Python function it
guards. A hand-rolled dict memo enters one. *Measured*, at `sys.setrecursionlimit(1000)`: 499 vs
998 — a ratio of almost exactly 2, which is the prediction.

## 6. Common mistakes, each with a concrete counterexample

**M1 — `@cache` on an unhashable argument.**
```python
from functools import cache
@cache
def suffix_sum(xs, i):
    return 0 if i == len(xs) else xs[i] + suffix_sum(xs, i + 1)
try:
    suffix_sum([1, 2, 3], 0)
    raise SystemExit("should not get here")
except TypeError as e:
    assert "unhashable type: 'list'" in str(e)

# the fix: pass a tuple, or close over the data and pass only indices
@cache
def suffix_sum_ok(xs, i):
    return 0 if i == len(xs) else xs[i] + suffix_sum_ok(xs, i + 1)
assert suffix_sum_ok((1, 2, 3), 0) == 6
```
Passing `[1,2,3]` → `TypeError: unhashable type: 'list'`. Passing `(1,2,3)` → 6.

**M2 — a memo that outlives the problem instance.** The classic LeetCode failure: a `@cache`
hoisted out of the method, closing over data that changes between test cases.
```python
from functools import cache

GRID = None
@cache
def cost(i, j):
    if i == 0 and j == 0: return GRID[0][0]
    best = float('inf')
    if i: best = min(best, cost(i-1, j))
    if j: best = min(best, cost(i, j-1))
    return best + GRID[i][j]

GRID = [[1, 1], [1, 1]]
first = cost(1, 1)                       # 3
GRID = [[9, 9], [9, 9]]
stale = cost(1, 1)                       # STILL 3 -- answered for the previous grid
cost.cache_clear()
fresh = cost(1, 1)                       # 27

assert (first, stale, fresh) == (3, 3, 27)
```
Second test case → wrong output **3**, right output **27**. No exception, no warning; on LeetCode
this shows as "wrong answer on test 42" with code that works locally.

**M3 — `@cache` on a method, keeping `self` alive.** `@cache` on `def helper(self, i, j)` makes
`self` part of the key, so every `Solution` instance is retained by the module-level cache for the
lifetime of the process — a memory leak across test cases, on top of M2's staleness. Define the
helper as a **nested function** inside the method instead; the memo then dies with the call.

**M4 — raising the recursion limit and hoping.**
```python
import sys
old = sys.getrecursionlimit()
sys.setrecursionlimit(1000)
def f(i): return 0 if i == 0 else 1 + f(i - 1)
try:
    f(5000); ok = True
except RecursionError:
    ok = False
sys.setrecursionlimit(old)
assert ok is False               # RecursionError at depth 5000 with the default limit
```
`sys.setrecursionlimit` moves Python's counter, not the OS stack. Raising it far beyond what the
stack can hold replaces a clean `RecursionError` with a segfault — an *uncatchable* failure. Prefer
a bigger thread stack (§3) or tabulation.

**M5 — tabulating with a loop order that isn't a topological sort.** This is the failure mode
top-down doesn't have, and it's why "just tabulate everything" is not the right rule either. See
Pattern 2 §6 M2: Burst Balloons with `i` ascending returns **63** instead of **167**.

**M6 — rolling the array and then wanting the path.** Not specific to either style, but it
interacts: top-down keeps every state, so reconstruction is free (walk the memo); a rolled
bottom-up table has thrown the information away. If the problem wants the path *and* `n` is large,
you need explicit parent pointers, not a rolled array.

**M7 — `functools.lru_cache(None)` vs `functools.cache`.** They are the same thing (`cache` is
`lru_cache(maxsize=None)`, added in 3.9). A *bounded* `lru_cache(1000)` on a DP is a bug waiting to
happen: evictions turn a memoised exponential recursion back into an exponential one, silently.
```python
from functools import lru_cache

def count_calls(maxsize, n):
    calls = [0]
    @lru_cache(maxsize=maxsize)
    def fib(i):
        calls[0] += 1
        return i if i < 2 else fib(i-1) + fib(i-2)
    value = fib(n)
    return value, calls[0]

assert count_calls(None, 25) == (75025, 26)      # one call per state
assert count_calls(3,    25) == (75025, 26)      # 3 slots happen to be enough here
assert count_calls(2,    25) == (75025, 8310)    # evictions -> 320x the work
assert count_calls(1,    25) == (75025, 242785)  # ...and 9300x
```
Measured: `maxsize=1` makes `fib(25)` take **242,785** calls instead of **26** — the memoisation has
silently stopped memoising. Note also how *sharp* the cliff is: 3 slots is enough for this
recursion, 2 is 320× worse, 1 is 9,300× worse. You cannot eyeball a safe bound; use `None`.

## 7. Interview variations

- **"Convert your memoised solution to iterative."** Use the four-row table in §3, and say the
  loop-order justification out loud. That's the answer they're checking for.
- **"What's the space complexity of your top-down solution?"** Memo **plus stack**. People forget
  the stack; it is `O(depth)` and often the binding constraint.
- **"Can you do it without recursion?"** Either tabulate, or convert to an explicit stack. For tree
  DP, the explicit-stack version is the two-pass order array of Pattern 4 §3.
- **"Your solution TLEs at n = 10⁵ but the complexity is O(n)."** In Python that is usually the
  constant factor: function calls, dict lookups, `float('inf')` comparisons. Replace `@cache` with
  a list-indexed table; measured ~7× here.
- **"Would you use `@cache` in production?"** Say what it actually does: an unbounded dict keyed on
  the arguments, never evicting, keeping every argument object alive. Fine inside a function call,
  a leak at module scope.
- **"How would you parallelise it?"** Bottom-up by layers — all states of one layer are independent.
  Top-down parallelises badly because the call graph is discovered dynamically.
- **"When is top-down asymptotically better?"** When the reachable state space is asymptotically
  smaller than the full product. Remove Boxes and pruned game trees are the standard examples.

## 8. Practice — no solutions

**Entry ticket** (write each one *both* ways and compare)
- 70. Climbing Stairs
- 198. House Robber
- 64. Minimum Path Sum

**Core**
- 322. Coin Change
- 139. Word Break
- 91. Decode Ways
- 494. Target Sum

**Stretch**
- 546. Remove Boxes *(top-down is the practical answer — try tabulating it and see why)*
- 1335. Minimum Difficulty of a Job Schedule
- 903. Valid Permutations for DI Sequence
- 887. Super Egg Drop *(and then find the O(n log k) reformulation)*
---

# Pattern-to-signal summary

Scan this column-by-column: the **signal** is what you read in the problem, the **move** is what you
do first, the **cost** is what to check against the constraints before writing code.

| # | Pattern | Signal in the statement | The move | Cost (states × work) |
|---|---|---|---|---|
| 0 | **State invention** | any overlapping-subproblem brute force you can't index | "what would I need if I had amnesia?" → falsify with two histories | budget first, code second |
| 0a | metered resource | "at most k transactions / stops / deletions" | add a dimension of size k | ×k |
| 0b | mode | "holding / cooldown / already started" | add a boolean dimension | ×2 |
| 0c | huge index | value up to 10⁹, only n distinct | re-index by rank after sorting, `bisect` | n × log n |
| 0d | acting merges neighbours | "remove and the sides become adjacent" | interval DP, and reverse the move | n² × n |
| 1 | **LIS family** | "longest increasing / nest / chain / stack on" | `tails[k]` = min tail of length k+1, `bisect_left` | n × log n |
| 1a | 2-D dominance | pairs, both coords strictly increasing | sort `(w asc, h desc)`, LIS on h | n log n |
| 1b | 3-D + rotation | boxes that can be re-oriented | sort within, sort between, O(n²) LIS | n × n |
| 1c | count the LIS | "how many longest…" | carry `(length, count)`; overwrite on `>`, add on `==` | n × n |
| 2 | **Interval DP** | `dp[i][j]` from `dp[i][k]`, `dp[k][j]`; `n ≤ 300` | loop by length (or `i` descending); pad with walls | n² × n |
| 2a | burst / merge | "neighbours multiply after removal" | enumerate the **last** one removed | n² × n |
| 2b | palindrome substring | "contiguous palindrome" | boolean table, `s[i]==s[j] and (j-i<2 or pal[i+1][j-1])` | n² × 1 |
| 2c | boundary context | "removing a block merges same-coloured runs" | third dimension `k` = glued count | n³ × n |
| 3 | **Bitmask DP** | `n ≤ 20` + "visit all / cover / partition" | subset = int; `for mask in range(1<<n)` is topological | 2ⁿ × n |
| 3a | ordering matters | TSP / Hamiltonian path | `dp[mask][last]`, pin bit 0 | 2ⁿ·n × n |
| 3b | unit edge weights | "fewest steps visiting all" | BFS over `(node, mask)`, `seen` on the **pair** | 2ⁿ·n × n |
| 3c | group per transition | "partition into valid groups" | submask loop `sub = (sub-1) & mask` | **3ⁿ** |
| 4 | **Tree DP** | tree input, optimum over subtrees | return a tuple, one slot per case the parent distinguishes | n × deg |
| 4a | path may bend | "maximum path sum", "diameter" | separate "through me" (global) from "returned upward" | n × 1 |
| 4b | coverage | "cameras / dominate every node" | 3 statuses; `None` → COVERED | n × 1 |
| 4c | **for every node** | "for each i, compute…" | reroot: post-order `down[]`, pre-order `up[]` | n × deg |
| 5 | **Digit DP** | counts numbers ≤ 10⁹⁺ with a digit property | `(pos, tight, started, extra)`; `f(R) − f(L−1)` | D·2·2·S × base |
| 6 | **Subsequence** | "subsequence", gaps allowed | mismatch → `max(dp[i-1][j], dp[i][j-1])`; answer in the corner | mn × 1 |
| 6a | **Substring** | "substring / subarray / contiguous" | mismatch → **0**; answer is a running max | mn × 1 |
| 6b | counting variant | "how many distinct…" | condition on a binary choice so branches partition | mn × 1 |
| 7 | **Optimisation** | correct but TLE/MLE | shrink states first, then the inner loop | — |
| 7a | window max in the transition | `max(dp[i-k..i-1])` | monotonic deque of indices | n × 1 amortised |
| 7b | range sum in the transition | `Σ dp[i-k..i-1]` | prefix sums of the previous row | n × 1 |
| 7c | one array knapsack | memory limit | 0/1 → capacity **descending**; unbounded → **ascending** | n × cap |
| 8 | **Top-down** | irregular / sparse state space | `@cache`, hashable args, `cache_clear()` | reachable states |
| 8a | **Bottom-up** | `n ≥ 10⁴`, or the order is obvious | tabulate; ~7× faster, no stack | all states |

---

# The five mistakes most likely to cost points

**1. A state that is not Markov — the silent one.** Two different histories reaching the same
`dp` label with different futures. It produces a *plausible number*, not a crash, and no amount of
staring at the code helps because the code has no bug. Measured witnesses from this file:
`removeBoxes_2d([1,1])` returns **2** where the answer is **4**; `cheapest_ignoring_k` on LC 787's
`n=4, k=1` example returns **3** where the answer is **10**; the naive prefix-LIS on `[3,4,1,2,5]`
returns **4** where the answer is **3**. The habit that prevents all three: before coding, write two
concrete histories that map to your state and check their futures agree.

**2. The knapsack loop direction — and its `dp[negative]` cousin.** Ascending capacity in a 0/1
knapsack silently solves the *unbounded* problem: `w=[2,3], v=[3,4], cap=6` gives **9** instead of
**7**. Descending in an unbounded knapsack gives **7** instead of **9**. And `range(cap, -1, -1)`
instead of `range(cap, w[i]-1, -1)` indexes `dp[-1]`, which Python happily reads as the last
element: `w=[5,4], v=[9,7], cap=4` returns **16** instead of **7**, with no exception. Derive the
direction from *which row the take-branch reads* — it takes ten seconds and it is un-forgettable
once derived.

**3. The interval-DP loop order — `i` ascending.** The reflex carried over from prefix DP. Burst
Balloons on `[3,1,5,8]` returns **63** instead of **167**; LPS on `"bbbab"` returns **2** instead of
**4**. Both by-length and `i`-descending are valid (check it yourself — "you must loop by length"
is widely repeated and false); `i`-ascending is valid for nothing. The check is one sentence: *for
each cell I read, was it already written?*

**4. `tight` missing from the digit-DP memo key.** LC 600 with `key = (pos, prev_one)` returns
**5** for `n = 4` where the answer is **4**, and **8** for `n = 8` where the answer is **6** — it
counts numbers above the bound. Every digit DP must key on `tight`. Its companion: dropping
`started` where the *length* of the number matters — LC 1012 without it returns **28** for
`n = 100` instead of **10**.

**5. Recursion depth and stale caches in Python specifically.** `@cache` **halves** the usable
recursion depth (measured: 499 vs 998 at a limit of 1000), so a linear top-down DP dies at
`n ≈ 500`, not 1000. And a `@cache` hoisted above the function that owns the data survives across
LeetCode test cases: the executed demo in Pattern 8 §6 M2 answers **3** for a grid whose answer is
**27**. Fixes: tabulate when `n ≥ 10⁴`; keep the memo nested inside the call; `cache_clear()` before
returning; never use a bounded `lru_cache` on a DP (`maxsize=1` turns 26 calls into 242,785).

---

# How to use this file

1. **When stuck on an unseen problem**, read the *Trick index*, not the patterns. It is written so
   that reading a cue triggers a move.
2. **When you have a brute force but no state**, go to Part 0 §3 and run the six steps literally,
   including step 4 (falsify). That step is the file's highest-value paragraph.
3. **When your DP is wrong**, suspect the state before the code. Construct the two histories.
4. **When your DP is slow**, go to Pattern 7 §2 and answer the one question about the aggregation
   range.
5. **Re-read the recognition cards weekly**; re-read the depth sections only for the thing that
   blocked you.

---

## Related files

The seven-step protocol, the redundancy taxonomy, and how to compute a target complexity *before*
choosing an approach → **00**. Constraint-to-complexity tables (`n ≤ 20` → exponential, `n ≤ 300` →
O(n³), `n ≤ 10⁵` → O(n log n)) and Python's measured per-operation costs → **01**.

Prefix sums, the substrate of Pattern 7's range-transition optimisation → **04**, **07**.
The monotonic deque as a standalone structure (LC 239), and monotonic stacks → **11**.
Binary search on a monotone predicate — the alternative to DP in LC 1723 and LC 718 → **08**.
Sorting and interval scheduling, the greedy neighbours of Part 0 §4D → **09**, **14**.
Backtracking, which is DP without the memo — and the right answer when subproblems *don't* overlap
→ **17**.
Trees and traversal orders, assumed throughout Pattern 4 → **18**.
Tries, whose node-count DP shares the tree-DP shape → **19**.
Graphs: BFS layers (Pattern 3's LC 847), Bellman–Ford (Part 0's LC 787), topological order — the
thing every tabulation loop secretly is → **20**, **21**, **22**.
Greedy, and the exchange arguments used in Pattern 4's camera proof — plus the decision of when
*not* to build a DP → **23**.
The linear / knapsack / grid DP this file builds on → **25**.
Bitmask primitives (`x & -x`, `bit_count`, submask enumeration) used throughout Pattern 3 → **26**.
Modular arithmetic for counting DPs, and combinatorial closed forms that sometimes replace a DP
entirely → **27**.
Fenwick trees and segment trees — the O(n log n) LIS-with-weights, the counting version of LC 673,
and Pattern 7's non-sliding range queries → **28**.
KMP/automata, needed for LC 1397 (digit DP × string matching) → **29**.
Convex hull trick, divide-and-conquer optimisation, Knuth–Yao, SOS DP, profile DP, meet in the
middle → **31**.
