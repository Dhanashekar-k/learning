# 00 — The Universal Problem-Solving Framework

> The one file to re-read before every practice session. Everything else in this
> knowledge base is a *branch* of the decision made here.

---

## Recognition card

**What this file is:** a decision procedure that turns "I've read the problem and I have
no idea" into "I know which of ~12 machines applies and why."

**The core claim:** you almost never invent an algorithm. You write the brute force,
identify *what it recomputes*, and select the machine that removes that specific
recomputation. Pattern selection is therefore not recall — it is **diagnosis of
redundancy**.

**The protocol, in seven steps:**

```
1. Read the CONSTRAINTS before the story.
2. Restate as an input → output contract. Write the signature.
3. State a brute force out loud. Give its complexity.
4. Compute the TARGET complexity from the constraints.
5. Name what the brute force RECOMPUTES.  ← the whole game is here
6. Pick the machine that removes that recomputation. State its invariant.
7. Derive the loop from the invariant. Then attack it with adversarial inputs.
```

**If you are stuck, you are stuck at exactly one of these steps.** Find out which. Being
stuck at step 3 (no brute force) is a comprehension problem. Being stuck at step 5 is the
real algorithmic difficulty. Being stuck at step 7 is an implementation problem. They have
completely different fixes and confusing them is why "practice more" sometimes doesn't help.

---

# Part 1 — The seven steps, in detail

## Step 1. Read the constraints before the story

Constraints are the strongest signal in the problem and the most-ignored. `1 <= n <= 20`
and `1 <= n <= 10^5` are *different problems* even with identical text. The first is
asking for exponential search over subsets; the second forbids it.

Read, in this order:

- **`n` bounds** → the target complexity (Part 2).
- **Value bounds** → whether counting-sort / bitmask / bucket tricks are legal, and whether
  values can be negative (kills many sliding-window and greedy arguments).
- **Alphabet / character set** → "lowercase English letters" means a 26-length array
  instead of a dict, and makes `O(26·n)` count as `O(n)`.
- **"Sorted"** → binary search or two pointers is almost certainly intended.
- **"Non-negative" / "positive"** → sliding window becomes legal (monotone growth).
- **"Distinct"** → removes the duplicate-handling case you would otherwise have to write.
- **Return type** → "return the count" is often much easier than "return the list";
  "return any valid answer" is much easier than "return the lexicographically smallest".

## Step 2. Restate as a contract

Write the signature and one sentence: what comes in, what goes out, what's guaranteed.

```python
def longest_valid(nums: list[int], k: int) -> int:
    """nums: 1 <= len <= 1e5, values may be negative. k >= 0.
       Return: length of the longest contiguous subarray whose sum <= k.
       Guarantee: none — answer may be 0."""
```

This is not ceremony. Two things fall out of it immediately: **contiguous vs
subsequence** (completely different toolsets), and **what "empty" should return**. Both
are common silent failures.

**The single most useful distinction in all of DSA:**

| | Contiguous (subarray / substring) | Non-contiguous (subsequence / subset) |
|---|---|---|
| Count for size n | n(n+1)/2 ≈ n² | 2ⁿ |
| Typical tools | sliding window, two pointers, prefix sums, monotonic stack | DP, backtracking, bitmask, greedy+sort |
| Typical target | O(n) or O(n log n) | O(n²) DP or O(2ⁿ) search |

If you have misread which one it is, every subsequent decision is wrong. Check it
explicitly, every time.

## Step 3. State a brute force

Always. Even when you can see the answer. Three reasons:

1. It proves you understood the problem.
2. It is the object you optimise — you cannot remove redundancy you haven't written down.
3. In an interview it buys you a correct-but-slow baseline on the board, which is worth
   real points if you run out of time.

The brute force is usually one of:
- try all pairs → O(n²)
- try all subarrays → O(n²) windows × O(n) to evaluate = O(n³), or O(n²) with a running sum
- try all subsets → O(2ⁿ)
- try all permutations → O(n!)
- simulate the process literally as described

## Step 4. Compute the target complexity

See the table in Part 2. This gives you the **budget**. The budget tells you the shape of
the solution before you know the solution:

- Budget O(n log n), brute force O(n²) → the `log n` is a sort, a heap, or a binary search.
  Ask which.
- Budget O(n), brute force O(n²) → a single pass with O(1) amortised work per element.
  That means hash lookup, or a pointer that never moves backwards, or a stack where each
  element is pushed and popped once.
- Budget O(log n) with n up to 10⁹ → you are not allowed to *build* anything of size n.
  Binary search on the answer, or closed-form math.
- Budget O(2ⁿ) with n ≤ 20 → you're allowed to enumerate subsets. Bitmask DP.

## Step 5. Name the redundancy — the whole game

This is the step worth practising deliberately. **Part 3 is the taxonomy.** Say it in one
sentence of the form:

> "The brute force recomputes ______ for every ______."

Examples:
- Two-sum: "recomputes *a search for the complement* for every element." → the machine that
  makes search O(1) is a hash set.
- Max subarray sum: "recomputes *the sum of a prefix* for every start point." → prefix sums,
  or Kadane's running state.
- Longest substring without repeats: "rescans *a region that only ever moves right* for
  every start." → sliding window.
- Next greater element: "rescans *the elements to the right* for every element, discarding
  the ordering information it just learned." → monotonic stack.
- Fibonacci / grid paths: "recomputes *the same subproblem* along different branches." → memo.

## Step 6. Pick the machine; state its invariant

Every machine is *defined* by an invariant — a property true before and after every
iteration. If you can state the invariant, you can rebuild the code. If you can only
recall the code, you will get the boundary conditions wrong under pressure.

| Machine | Invariant |
|---|---|
| Two pointers (converging) | The answer, if it exists, lies within `[lo, hi]` |
| Sliding window | `[l, r]` is the *largest* window ending at `r` that satisfies P |
| Binary search on index | The answer is in `[lo, hi]`; everything outside is eliminated |
| Binary search on answer | `f` is monotone: `f(x)` true ⟹ `f(x+1)` true |
| Monotonic stack | The stack holds, bottom→top, the elements still "waiting" for their answer, in sorted order |
| Heap | The root is the extremum of the live set |
| Prefix sums | `pre[i]` = sum of the first `i` elements, always |
| Union-Find | Each element points to a representative of its component |
| DP | `dp[state]` is the optimal value for that state, computed from strictly smaller states |
| Backtracking | The partial candidate on the path is always valid; the undo restores exact prior state |

## Step 7. Derive, then attack

Derive the loop from the invariant (Part 5 shows this being done twice, in full). Then run
the adversarial input set from Part 6 *in your head, on paper* before you run it on a
machine. In an interview you have no machine.

---

# Part 2 — Constraints → target complexity

`n` is the primary input size. Assume roughly 10⁸ simple operations per second as the
budget for a 1-second limit — LeetCode is more forgiving than that, competitive judges
less so, but the *ranking* below is what matters.

| Constraint on n | Budget | What that means | Typical tools |
|---|---|---|---|
| n ≤ 10–12 | O(n!) | full permutations | backtracking, TSP brute force |
| n ≤ 20–24 | O(2ⁿ), O(2ⁿ·n) | enumerate all subsets | bitmask DP, meet-in-the-middle |
| n ≤ 100 | O(n³) | triple loop | Floyd–Warshall, interval DP |
| n ≤ 1,000–5,000 | O(n²) | double loop | 2-D DP (LCS, edit distance), all pairs |
| n ≤ 10⁵–10⁶ | O(n log n) | sort / heap / binary search / segment tree | most mediums |
| n ≤ 10⁶–10⁷ | O(n) | one pass, O(1) amortised per element | hashing, two pointers, sliding window, monotonic stack, Kadane |
| n ≤ 10⁹–10¹⁸ | O(log n), O(√n) | cannot even build the array | binary search on answer, matrix power, number theory |
| n ≤ 10¹⁸ with digits | O(digits × states) | digit DP | file 24 |

**Reading the table backwards is the trick.** You are told `n ≤ 10^5` and your brute force
is O(n²). The table says the target is O(n log n). Now ask: *where would a log come from
here?* Sorting the input? A heap of size k? Binary searching on the answer? That question
is far more tractable than "what is the algorithm?", and it usually has only two or three
candidate answers.

Two specific inferences worth memorising as *inferences*, not facts:

- **n ≤ 20 is a screaming signal for bitmask.** Nothing else explains why the bound is
  that small. If you see `n <= 20` and you're not thinking about subsets, re-read.
- **Huge value ranges with small n** (`n <= 1000` but `values <= 10^9`) means the values
  must be **coordinate-compressed** or **binary-searched over**, not indexed into.

---

# Part 3 — The redundancy taxonomy

Every efficient algorithm you will meet in an interview is one of these eight moves. This
table is the actual content of "pattern recognition."

### 1. Recomputing a membership test or lookup
*Brute force:* for each element, scan the rest to find a partner / a duplicate / a match.
*Machine:* **hash set / dict** — turn O(n) search into O(1).
*Cost:* O(n) extra space, and you lose ordering.
*Files:* 04.
*Signals:* "two elements that sum to", "contains duplicate", "anagram", "seen before", "frequency".

### 2. Recomputing an aggregate over a range
*Brute force:* for each (i, j), sum/count/min the elements between them.
*Machine:* **prefix sums** (static array, O(1) query), **difference array** (many range
updates, one final read), **Fenwick / segment tree** (updates interleaved with queries).
*Files:* 07, 28.
*Signals:* "sum of subarray", "range query", "number of subarrays with sum k", "add v to
every element in [l, r]".
*The key identity:* `sum(i..j) = pre[j+1] - pre[i]`. Combined with a hash map of previously
seen prefix values, "count subarrays with sum k" becomes a one-pass O(n) problem — that
single combination (redundancy 1 + redundancy 2) accounts for a startling number of mediums.

### 3. Rescanning a region whose boundaries only move forward
*Brute force:* for each start `i`, extend `j` from `i` until the condition breaks.
*Machine:* **sliding window** (variable size, on a predicate) or **two pointers**
(converging, on sorted data).
*Precondition — check this, it is the most common error:* the predicate must be **monotone**
in the window. Growing the window must only ever make it "more invalid"; shrinking only
ever "more valid". Sum-based windows require **non-negative** values; with negatives, the
window is not monotone and you must use prefix sums + hash map instead.
*Files:* 05, 06.
*Signals:* "longest/shortest subarray such that", "at most k distinct", "contiguous".

### 4. Rescanning a monotone search space
*Brute force:* try every candidate answer from smallest to largest.
*Machine:* **binary search** — on an index in a sorted array, or, much more powerfully,
**on the answer itself** when there is a monotone feasibility predicate `f(x)`.
*Files:* 08.
*Signals:* "minimum largest ...", "maximum minimum ...", "smallest capacity such that",
"k-th smallest", "sorted array", "rotated sorted array".
*The reframe that unlocks half of hard binary search:* stop looking for the answer; write a
predicate `can(x)` = "is x achievable?", verify it is monotone (false…false, true…true),
then binary search for the boundary. `can` is usually a trivial O(n) greedy simulation.

### 5. Recomputing an extremum over a moving set
*Brute force:* for each window/step, scan for the max or min.
*Machine:* **heap** (arbitrary insertions and deletions, O(log n)) or **monotonic deque**
(a fixed-width sliding window, O(1) amortised).
*Files:* 12, 13.
*Signals:* "k largest", "median of a stream", "maximum in every window of size k",
"merge k sorted", "schedule by earliest deadline".
*Choosing between them:* deque only works when the set is a contiguous window that moves
forward. Anything else — arbitrary removals, top-k, streaming medians — is a heap.

### 6. Recomputing "the nearest element on my left/right satisfying an order relation"
*Brute force:* for each i, walk outward until you find a bigger/smaller element.
*Machine:* **monotonic stack**.
*Files:* 11.
*Signals:* "next greater element", "previous smaller", "largest rectangle in histogram",
"daily temperatures", "trapping rain water", "stock span", "remove k digits to make the
smallest number".
*Why it's O(n):* each index is pushed exactly once and popped at most once, so the total
work across the whole run is 2n even though a single step can pop many items. This
amortised argument is the thing to be able to say out loud.

### 7. Recomputing overlapping subproblems
*Brute force:* recursion that re-solves the same state on different branches.
*Machine:* **memoisation** (top-down) or **tabulation** (bottom-up DP).
*Files:* 23, 24.
*Signals:* "in how many ways", "minimum cost to", "can you reach", "longest increasing",
optimal substructure, or a recursion tree where you can see the same argument twice.
*The diagnostic:* draw two levels of the recursion tree. If any node appears twice, memoise.
*The real skill is state definition,* not the recurrence: pick the smallest set of variables
that makes the future independent of how you got there.

### 8. Recomputing connectivity or reachability
*Brute force:* re-run a search from scratch after each change.
*Machine:* **BFS/DFS** for one-shot reachability, **union-find** for incremental merging,
**topological sort** for dependency order, **Dijkstra/Bellman-Ford** for weighted shortest paths.
*Files:* 20, 21, 22.
*Signals:* "connected components", "islands", "can finish all courses", "redundant
connection", "number of provinces", "shortest path", "cycle detection".

---

# Part 4 — Signal → pattern lookup

Literal phrases, and where they point. Use this only *after* steps 1–5; it is a
cross-check, not a substitute for diagnosis.

| Phrase in the statement | First hypothesis | File |
|---|---|---|
| "sorted array" | binary search, or two pointers | 05, 08 |
| "rotated sorted array" | modified binary search | 08 |
| "contiguous subarray" + non-negative values | sliding window | 06 |
| "contiguous subarray" + may be negative | prefix sums + hash map | 07 |
| "subarray sum equals k" | prefix sums + hash map | 07 |
| "at most k distinct" / "longest without repeating" | sliding window + counts | 06 |
| "pair that sums to" | hash set, or two pointers if sorted | 04, 05 |
| "in-place, O(1) extra space" | two pointers, or index-as-hash-slot | 05, 02 |
| "next greater / previous smaller" | monotonic stack | 11 |
| "maximum of every window of size k" | monotonic deque | 12 |
| "k largest / k closest / median of stream" | heap | 13 |
| "merge k sorted lists" | heap | 13 |
| "minimum largest X" / "maximum minimum X" | binary search on the answer | 08 |
| "smallest capacity/speed/days such that" | binary search on the answer | 08 |
| "all permutations / combinations / subsets" | backtracking | 17 |
| "n ≤ 20" with subsets | bitmask DP | 24 |
| "number of ways" / "minimum cost" / "can reach" | DP | 23 |
| "longest increasing subsequence" | DP, then patience sorting for O(n log n) | 24 |
| "intervals", "merge", "overlap", "meeting rooms" | sort by start, sweep | 14 |
| "grid" / "islands" / "flood fill" | BFS/DFS on a grid | 15, 20 |
| "shortest path, unweighted" | BFS | 20 |
| "shortest path, weighted, non-negative" | Dijkstra | 21 |
| "prerequisites" / "ordering" / "cycle in directed graph" | topological sort | 20 |
| "connected components with incremental unions" | union-find | 22 |
| "prefix" / "autocomplete" / "word search with dictionary" | trie | 19 |
| "palindrome" | expand-around-centre, or interval DP | 03, 24 |
| "XOR" / "single number" / "count set bits" | bit manipulation | 26 |
| "design a cache / iterator / rate limiter" | hash map + linked list / OOD | 32 |
| "cycle in a linked list" / "find the duplicate" | Floyd's tortoise & hare | 10 |

**Anti-signal warning.** The word "subarray" with negative numbers allowed is the single
most common trap: it *looks* like sliding window and it is not, because the sum is no
longer monotone in the window size.

**Verified counterexample.** `nums = [5, -10, 5]`, `k = 3`, asking for the longest
contiguous subarray with sum ≤ k. The standard window (`expand r; while sum > k: shrink l`)
sees `[5]` with sum 5 > 3, shrinks it away, and can never recover the window that starts at
index 0 — it returns **2**. But `[5, -10, 5]` has sum 0 ≤ 3, so the correct answer is **3**.
Growing an *invalid* window made it valid, which the shrink rule assumes is impossible. Use
prefix sums plus a monotonic structure instead.

---

# Part 5 — The invariant-first method, demonstrated

The rule for this whole knowledge base: **no memorised templates.** Here is what deriving
instead of memorising actually looks like, twice.

## Derivation A — two pointers on a sorted array (2-sum)

**Problem.** `nums` sorted ascending, find indices of two numbers summing to `target`.
Exactly one solution exists.

**Brute force.** All pairs, O(n²).

**Redundancy.** "Recomputes a search for the complement for every element." With a hash
set that's O(n) time and O(n) space. But the array is *sorted* — can we get O(1) space?

**Setup.** Put `lo = 0`, `hi = n-1`. Consider `s = nums[lo] + nums[hi]`.

**The invariant we want to hold:** *if a valid pair exists, it lies entirely within
`[lo, hi]`.* It is true initially, trivially.

**Now the only real question: which pointer moves, and why is moving it safe?**

Suppose `s > target`. I claim `hi` can be discarded. Why? Consider every pair that uses
index `hi`: those are `(lo, hi), (lo+1, hi), …, (hi-1, hi)`. Since the array is sorted
ascending, `nums[i] >= nums[lo]` for all `i >= lo`, so every one of those pairs has sum
`>= nums[lo] + nums[hi] = s > target`. **Every pair involving `hi` overshoots.** So `hi`
participates in no solution, and `hi -= 1` preserves the invariant.

Symmetrically, if `s < target`, every pair involving `lo` has sum
`<= nums[lo] + nums[hi] = s < target`, so `lo += 1` is safe.

If `s == target` we are done.

**Termination and loop condition.** Each step shrinks `hi - lo` by exactly 1, so the loop
terminates. We need `lo < hi` (not `<=`) because a pair requires two *distinct* indices;
`lo == hi` would let an element pair with itself.

The code is now forced — there is nothing left to choose:

```python
def two_sum_sorted(nums: list[int], target: int) -> tuple[int, int] | None:
    lo, hi = 0, len(nums) - 1
    while lo < hi:                      # < : a pair needs two distinct indices
        s = nums[lo] + nums[hi]
        if s == target:
            return (lo, hi)
        if s > target:
            hi -= 1                     # every pair using hi overshoots
        else:
            lo += 1                     # every pair using lo undershoots
    return None
```

**Note what just happened.** The `<` vs `<=`, and which pointer moves, were not recalled.
They were *forced* by the discard argument. That is the difference between knowing two
pointers and having seen two pointers.

**Now check you own it:** the identical argument fails on an unsorted array. Where exactly?
At the sentence "since the array is sorted ascending, `nums[i] >= nums[lo]`". Without
sortedness there is no reason a pair involving `hi` must overshoot, so nothing can be
discarded. This is why the precondition is *sortedness*, not "the problem mentions pairs."

## Derivation B — binary search boundaries, without memorising a template

Everyone memorises `while lo <= hi` vs `while lo < hi` and gets it wrong under pressure.
Derive it instead. There is exactly one thing to decide: **what does the surviving range
mean?**

**Convention (use this one always): `[lo, hi)` — `lo` inclusive, `hi` exclusive.**

Invariant: *every index `< lo` fails the predicate; every index `>= hi` satisfies it. The
boundary is in `[lo, hi]`.*

- Initialise `lo, hi = 0, n`. The invariant holds vacuously: nothing is `< 0`, and nothing
  is `>= n`.
- Loop while `lo < hi` — because when `lo == hi` the range is empty and the boundary is
  pinned at that value.
- `mid = (lo + hi) // 2`. This floors, so `lo <= mid < hi` whenever `lo < hi`; `mid` is
  always a real index and always strictly less than `hi`.
- If `pred(mid)` is true, everything from `mid` rightward is true, so the boundary is
  `<= mid`: set `hi = mid`. (Not `mid - 1` — `mid` itself is still a candidate.)
- Else `mid` fails, so the boundary is `> mid`: set `lo = mid + 1`. (`mid` is excluded, so
  `+1` is correct here and would be wrong above.)
- Each branch strictly shrinks the range, so it terminates. At exit `lo == hi` is the first
  true index, or `n` if none.

```python
def first_true(n: int, pred) -> int:
    """Smallest i in [0, n) with pred(i) true, assuming pred is
    monotone (F...F T...T). Returns n if no such i."""
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi) // 2
        if pred(mid):
            hi = mid          # mid is still a candidate
        else:
            lo = mid + 1      # mid is eliminated
    return lo
```

**This one function covers essentially every binary search you will write**, including
binary search on the answer — you supply the predicate. `bisect_left(a, x)` is
`first_true(len(a), lambda i: a[i] >= x)`; `bisect_right` is `a[i] > x`. "Minimum capacity
to ship in D days" is `first_true(sum(w)+1, lambda c: days_needed(c) <= D)`. Learn the
invariant once; stop maintaining four templates.

---

# Part 6 — The debugging protocol

When the code is wrong, do not re-read it hoping to see the bug. Run the adversarial set.

**The standing adversarial input set** — for any array/string problem:

1. `[]` — empty
2. `[x]` — single element
3. `[x, x]` — two identical
4. `[1, 2, 3, 4]` — strictly increasing
5. `[4, 3, 2, 1]` — strictly decreasing
6. `[2, 2, 1, 2]` — duplicates, not adjacent
7. `[-3, 0, 5]` — negatives and zero (kills bad sliding windows and bad greedy)
8. answer at index 0, and answer at index n-1 (kills off-by-one)
9. no valid answer exists (kills missing return / wrong sentinel)
10. maximum size (kills recursion-depth and O(n²)-in-disguise)

For trees: empty, single node, a left-only chain, a right-only chain, a perfect tree,
duplicate values.
For graphs: disconnected, self-loop, a 2-cycle, a single node, a complete graph.
For linked lists: empty, one node, two nodes, cycle at head, cycle at tail.

**The three questions when a test fails:**

1. **Is the invariant broken, or is the invariant wrong?** Print the state at each step and
   check the invariant literally, at every iteration. If the invariant holds and the answer
   is still wrong, your *algorithm* is wrong, not your code — go back to step 5.
2. **Off-by-one:** did I use `<` where I need `<=`? Re-derive it from what the range means
   (Part 5, Derivation B), never by trying both.
3. **Aliasing / mutation:** did I mutate a list while iterating it, or share a nested list
   via `[[0]*n]*m`? (That last one creates `m` references to *the same* row.)

**Python-specific traps that account for a large share of wrong answers:**

```python
grid = [[0] * 3] * 2      # WRONG: two references to ONE row
grid[0][0] = 1            # -> [[1,0,0], [1,0,0]]

grid = [[0] * 3 for _ in range(2)]   # RIGHT: two independent rows
```

- `-7 // 2 == -4` in Python (floors toward −∞), not `-3`. Use `int(-7/2)` or
  `math.trunc` when you need truncation — this silently breaks ported C++ midpoint code.
- `sorted()` returns a new list; `.sort()` returns `None`. `x = nums.sort()` sets `x = None`.
- Default recursion limit is 1000. A 10⁵-node linked list or a path-shaped tree will hit
  `RecursionError`. Convert to iteration, or `sys.setrecursionlimit(10**6)` and accept the
  stack risk.
- `dict` preserves insertion order (guaranteed since 3.7); `set` does not.
- Slicing copies: `nums[i:]` inside a loop turns an O(n) algorithm into O(n²). This is the
  most common accidental blowup in otherwise-correct Python solutions.
- String concatenation in a loop is O(n²); build a list and `''.join(parts)`.

---

# Part 7 — The interview talk track

The framework doubles as the thing you say out loud. Interviewers score communication
separately from correctness, and this ordering makes the reasoning legible.

1. **Restate + clarify** (30s): "So: given an array of up to 10⁵ ints, possibly negative,
   return the length of the longest contiguous subarray summing to at most k. Can values be
   negative? Is the array sorted? Should I return 0 if none exists?"
2. **Brute force + complexity** (30s): "The obvious approach is every subarray, O(n²) with a
   running sum. With n = 10⁵ that's 10¹⁰ — too slow."
3. **Target from constraints** (15s): "10⁵ suggests O(n log n) or O(n)."
4. **Name the redundancy** (30s): "The brute force recomputes prefix sums for every start
   point."
5. **Propose + justify** (1m): "Since values may be negative, a sliding window is unsound —
   growing the window doesn't monotonically increase the sum. So: prefix sums plus a
   monotonic structure over them."
6. **State the invariant, then code** (10m).
7. **Dry run on a small input** (2m) — do this *before* they ask.
8. **Edge cases + complexity** (1m).

**Say step 5's failure out loud even when you discard it.** "Sliding window doesn't work
here because of negatives" is a stronger signal of understanding than silently writing the
right thing. Rejections at this level are frequently about not showing the reasoning, not
about the final code.

---

# Part 8 — Are you actually learning?

A file you have read is not a skill you have. Test yourself with these, honestly:

- **Cold start (the only test that counts):** unseen medium, no hints, 25 minutes. Did you
  reach a correct approach in the first 10?
- **Explain the invariant** for the pattern you used, without looking. If you can only
  reproduce code, you have memorised, and you will fail the variant.
- **Break it deliberately:** state the input on which the pattern would be *wrong*, and
  why. If you can't, you don't know the precondition.
- **The one-week test:** re-solve a problem you solved a week ago. Recognition decays much
  faster than recall of an invariant — this is precisely the gap this file exists to close.

**Failure modes and their actual fixes:**

| Symptom | Real cause | Fix |
|---|---|---|
| "I understood the solution when I read it, but I couldn't start" | Recognition without recall | Attempt *before* reading; retrieval practice, not more reading |
| "I get the approach but the code has bugs" | Memorising templates instead of deriving | Part 5 — derive boundaries from the invariant, every time |
| "I solve it in 45 minutes, not 25" | Skipping steps 4–5 and pattern-matching by vibe | Force yourself to write the target complexity and the redundancy sentence before coding |
| "I can do arrays but freeze on DP/graphs" | Missing the state-definition and recursion-contract skills | Files 16, 23 — those are the prerequisites, not the topics themselves |
| "I solved 300 problems and still fail interviews" | Volume without spaced review, and no talk track | Fewer problems, revisit at 1 day / 1 week / 1 month, rehearse Part 7 aloud |

---

## Related files

Complexity in depth → **01**. The four workhorse scanning patterns → **05, 06, 07, 08**.
Recursion contract before trees/graphs/DP → **16**. State definition → **23**.
